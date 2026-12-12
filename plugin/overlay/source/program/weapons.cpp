#include "weapons.hpp"

#include "clock.hpp"
#include "config.hpp"
#include "drop_rules.hpp"
#include "game.hpp"
#include "notify.hpp"
#include "session.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>

#include <cmath>
#include <cstdio>

namespace coop::weapons {

    namespace {

        /* out = inverse(a) * b, matrices rigides 3x4 (lignes) : b dans le repere de a. */
        void Relative(const float* a, const float* b, float* out) {
            const float t[3] = { b[3] - a[3], b[7] - a[7], b[11] - a[11] };
            for (int r = 0; r < 3; r++) {
                for (int c = 0; c < 3; c++)
                    out[r * 4 + c] = a[0 * 4 + r] * b[0 * 4 + c] + a[1 * 4 + r] * b[1 * 4 + c] + a[2 * 4 + r] * b[2 * 4 + c];
                out[r * 4 + 3] = a[0 * 4 + r] * t[0] + a[1 * 4 + r] * t[1] + a[2 * 4 + r] * t[2];
            }
        }

        /* out = a * b (b exprimee dans le repere de a -> monde). */
        void Compose(const float* a, const float* b, float* out) {
            for (int r = 0; r < 3; r++) {
                for (int c = 0; c < 3; c++)
                    out[r * 4 + c] = a[r * 4 + 0] * b[0 * 4 + c] + a[r * 4 + 1] * b[1 * 4 + c] + a[r * 4 + 2] * b[2 * 4 + c];
                out[r * 4 + 3] = a[r * 4 + 0] * b[3] + a[r * 4 + 1] * b[7] + a[r * 4 + 2] * b[11] + a[r * 4 + 3];
            }
        }

        std::uint32_t Crc32(const char* text) {
            std::uint32_t crc = 0xFFFFFFFFu;
            for (; *text != '\0'; text++) {
                crc ^= static_cast<std::uint8_t>(*text);
                for (int k = 0; k < 8; k++)
                    crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
            }
            return ~crc;
        }

        /* ---- Joueur local ---- */

        constexpr int ScanEvery = 3;         /* 10 releves par seconde a 30 images/s */
        constexpr float MaxFlat = 0.9f;      /* objet porte : a moins de 0,9 m de l'axe de Link... */
        constexpr float MinHeight = 0.30f;   /* ... et a plus de 30 cm au-dessus de ses pieds (un objet au sol est ignore) */
        constexpr float MaxHeight = 2.2f;
        constexpr int MaxNear = 16;

        std::uint64_t s_LocalFrames = 0;
        Pose s_Sent[Slots];
        char s_SentNames[Slots][48];
        int s_FewerScans = 0;
        int s_LocalLogs = 0;

        struct NearCtx {
            float m_Pos[3];
            std::uintptr_t m_Actors[MaxNear];
            int m_Count;
            std::uintptr_t m_Items[MaxNear];  /* materiaux (Item_*) a moins de 3 m */
            int m_ItemCount;
        };

        /*
         * Materiaux tenus : d'apres botw-coop (reverse-engineering.md, inventaire), « Tenir » dans le
         * menu fait apparaitre l'objet dans les mains de Link (~1,1 m au-dessus de ses pieds) a la
         * fermeture du menu ; A le pose. Un Item_* tenu (meme zone que les objets portes) qui quitte
         * les mains est surveille comme une arme lachee. A reverifier en jeu (essai mt1).
         */
        constexpr int MaxHeld = 6;
        std::uintptr_t s_PrevHeld[MaxHeld] = {};
        char s_PrevHeldName[MaxHeld][48] = {};
        int s_PrevHeldCount = 0;

        /*
         * Seuls les Item_* que l'inventaire a deja contenus (materiaux, plats) comptent : un autre
         * acteur Item_* reste pres de Link sans etre un objet tenu (Item_Conductor, vu a 0,84 m, essai
         * mt1). Noms releves dans l'inventaire toutes les 3 s ; la liste ne fait que grandir.
         */
        constexpr int MatMax = 160;
        constexpr std::uint32_t MatTypes = (1u << 7) | (1u << 8);
        coop::game::PouchEntry s_MatRead[MatMax];
        char s_MatNames[MatMax][48] = {};
        int s_MatCount = 0;
        int s_MatScans = 0;

        void RefreshMaterialNames() {
            if (s_MatScans++ % 30 != 0)
                return;
            const int n = coop::game::ReadPouch(s_MatRead, MatMax, MatTypes);
            for (int i = 0; i < n; i++) {
                bool known = false;
                for (int k = 0; k < s_MatCount && !known; k++)
                    known = std::strcmp(s_MatNames[k], s_MatRead[i].m_Name) == 0;
                if (!known && s_MatCount < MatMax)
                    std::memcpy(s_MatNames[s_MatCount++], s_MatRead[i].m_Name, sizeof(s_MatNames[0]));
            }
        }

        /* Journal des quantites de fleches (type 2 de l'inventaire), relues toutes les ~1 s : preuve des collectes
           individuelles (fleches electriques de Vah Ruta) et de leur conservation apres rechargement. Lecture seule. */
        constexpr int ArrowKinds = 8;
        coop::game::PouchEntry s_ArrowRead[ArrowKinds];
        char s_ArrowNames[ArrowKinds][48] = {};
        int s_ArrowCounts[ArrowKinds] = {};
        int s_ArrowKnown = -1; /* -1 : premier releve pas encore fait */
        int s_ArrowScans = 0;
        std::uintptr_t s_ArrowPlayer = 0;

        void LogArrowCounts(std::uintptr_t player) {
            if (s_ArrowScans++ % 10 != 0)
                return;
            const int n = coop::game::ReadPouch(s_ArrowRead, ArrowKinds, 1u << 2);
            if (n < 0)
                return;
            const bool first = s_ArrowKnown < 0 || player != s_ArrowPlayer;
            s_ArrowPlayer = player;
            for (int i = 0; i < n; i++) {
                int k = 0;
                while (k < s_ArrowKnown && std::strcmp(s_ArrowNames[k], s_ArrowRead[i].m_Name) != 0)
                    k++;
                const int before = k < s_ArrowKnown ? s_ArrowCounts[k] : 0;
                if (first || before != s_ArrowRead[i].m_Value)
                    Logging.Log("[botw-coop] fleches : %s %d -> %d%s", s_ArrowRead[i].m_Name, before, s_ArrowRead[i].m_Value,
                        first ? " (releve initial)" : "");
            }
            for (int k = 0; k < s_ArrowKnown; k++) {
                bool still = false;
                for (int i = 0; i < n && !still; i++)
                    still = std::strcmp(s_ArrowNames[k], s_ArrowRead[i].m_Name) == 0;
                if (!still && !first)
                    Logging.Log("[botw-coop] fleches : %s %d -> 0", s_ArrowNames[k], s_ArrowCounts[k]);
            }
            s_ArrowKnown = n;
            for (int i = 0; i < n; i++) {
                std::memcpy(s_ArrowNames[i], s_ArrowRead[i].m_Name, sizeof(s_ArrowNames[0]));
                s_ArrowCounts[i] = s_ArrowRead[i].m_Value;
            }
        }

        bool IsPouchMaterial(const char* name) {
            for (int k = 0; k < s_MatCount; k++)
                if (std::strcmp(s_MatNames[k], name) == 0)
                    return true;
            return false;
        }

        /* ---- Dons ---- */

        constexpr int LetGoScans = 100;    /* surveillee 10 s apres avoir quitte Link */

        struct Held {
            std::uintptr_t m_Actor = 0;
            char m_Name[48] = {};
        };
        Held s_PrevWorn[Slots];
        int s_PrevWornCount = 0;

        constexpr int StillScans = 10;     /* immobile 1 s (une arme maniee bouge) */

        struct LetGo {
            std::uintptr_t m_Actor = 0;
            char m_Name[48] = {};
            int m_Scans = 0;
            float m_Pos[3] = {};
            int m_Still = 0;
            coop::game::WeaponBonus m_Bonus;
            bool m_FromPouch = false;   /* sortie de l'inventaire constatee (arme) */
            std::uint32_t m_Loot = 0;   /* butin : ennemi (hachage) qui l'a lache chez nous, 0 sinon */
        };
        LetGo s_LetGo[Slots];
        int s_GiftLogs = 0;
        /* Butin non partage (partenaires trop loin) : la surveillance du butin ne le reprend pas. Sans cela, l'objet
           revenait comme « nouveau » au releve suivant, sans fin (essai r5 : 6 objets a 160 m des partenaires). */
        constexpr int LootDeclinedSlots = 16;
        std::uintptr_t s_LootDeclined[LootDeclinedSlots] = {};
        int s_LootDeclinedNext = 0;
        bool LootDeclined(std::uintptr_t actor) {
            for (const std::uintptr_t a : s_LootDeclined)
                if (a != 0 && a == actor)
                    return true;
            return false;
        }
        /* Case de butin videe sans partage (trop loin, disparu, delai) : l'objet ne revient pas comme nouveau
           (essai r6 : croc en cours de suppression, etat 3, repris a chaque releve). */
        void ForgetLetGo(LetGo& lg) {
            if (lg.m_Loot != 0 && lg.m_Actor != 0 && !LootDeclined(lg.m_Actor)) {
                s_LootDeclined[s_LootDeclinedNext] = lg.m_Actor;
                s_LootDeclinedNext = (s_LootDeclinedNext + 1) % LootDeclinedSlots;
            }
            lg = LetGo {};
        }

        /*
         * Bonus des armes : l'acteur lache ne dit pas ou il le garde (botw-coop non plus,
         * reverse-engineering.md « Weapon bonuses »). On relit donc les armes de l'inventaire ~3 fois
         * par seconde ; une arme qui en sort est notee (nom, bonus) pendant 15 s. Quand une arme
         * quitte Link, la derniere notee sous ce nom donne son bonus. (L'objet sort de l'inventaire des
         * le choix « Lacher », menu encore ouvert, avant que l'acteur ne quitte Link.)
         */
        constexpr int PouchMax = 64;
        constexpr std::uint32_t WeaponTypes = (1u << 0) | (1u << 1) | (1u << 3); /* epee, arc, bouclier */
        constexpr int PouchEvery = 3;          /* releves : ~3 fois par seconde */
        constexpr int RemovedKeepScans = 150;  /* 15 s */
        coop::game::PouchEntry s_PouchPrev[PouchMax];
        coop::game::PouchEntry s_PouchNow[PouchMax];
        int s_PouchPrevN = -1;
        int s_PouchScans = 0;

        struct Removed {
            char m_Name[48] = {};
            coop::game::WeaponBonus m_Bonus;
            int m_Scan = -1000000;
            bool m_Used = true;
        };
        Removed s_Removed[8];
        int s_RemovedNext = 0;

        bool SameEntry(const coop::game::PouchEntry& a, const coop::game::PouchEntry& b) {
            return std::strcmp(a.m_Name, b.m_Name) == 0 && a.m_Bonus.m_Flags == b.m_Bonus.m_Flags && a.m_Bonus.m_Value == b.m_Bonus.m_Value;
        }

        /* Relit l'inventaire ; note les armes qui en sont sorties depuis la lecture precedente. */
        void RefreshPouch(bool force) {
            if (++s_PouchScans % PouchEvery != 0 && !force)
                return;
            const int now = coop::game::ReadPouch(s_PouchNow, PouchMax, WeaponTypes);
            if (now < 0)
                return;
            if (s_PouchPrevN < 0)
                Logging.Log("[botw-coop] dons : inventaire lu, %d arme(s)", now);
            for (int i = 0; s_PouchPrevN > 0 && i < s_PouchPrevN; i++) {
                /* Combien de copies identiques (nom + bonus) avant / maintenant ; on ne note qu'a la derniere. */
                int before = 0, after = 0, later = 0;
                for (int j = 0; j < s_PouchPrevN; j++) {
                    before += SameEntry(s_PouchPrev[j], s_PouchPrev[i]);
                    later += j > i && SameEntry(s_PouchPrev[j], s_PouchPrev[i]);
                }
                for (int j = 0; j < now; j++)
                    after += SameEntry(s_PouchNow[j], s_PouchPrev[i]);
                if (later < before - after) {
                    Removed& r = s_Removed[s_RemovedNext++ % 8];
                    std::memcpy(r.m_Name, s_PouchPrev[i].m_Name, sizeof(r.m_Name));
                    r.m_Bonus = s_PouchPrev[i].m_Bonus;
                    r.m_Scan = s_PouchScans;
                    r.m_Used = false;
                    if (s_GiftLogs++ < 20)
                        Logging.Log("[botw-coop] dons : %s sorti de l'inventaire (bonus %x/%d)", r.m_Name, r.m_Bonus.m_Flags, r.m_Bonus.m_Value);
                }
            }
            std::memcpy(s_PouchPrev, s_PouchNow, sizeof(s_PouchPrev[0]) * static_cast<std::size_t>(now));
            s_PouchPrevN = now;
        }

        /* Prend la sortie d'inventaire la plus recente de l'arme `name` (15 dernieres secondes, pas
           encore servie) : true et son bonus si elle existe. */
        bool TakeRemoved(const char* name, coop::game::WeaponBonus& bonus) {
            RefreshPouch(true);
            Removed* best = nullptr;
            for (Removed& r : s_Removed)
                if (!r.m_Used && s_PouchScans - r.m_Scan <= RemovedKeepScans && std::strcmp(r.m_Name, name) == 0
                    && (best == nullptr || r.m_Scan > best->m_Scan))
                    best = &r;
            if (best == nullptr)
                return false;
            best->m_Used = true;
            bonus = best->m_Bonus;
            return true;
        }

        /* Une arme de ce nom est sortie de l'inventaire dans les 15 dernieres secondes et n'a pas encore servi. */
        bool RecentlyRemoved(const char* name) {
            for (const Removed& r : s_Removed)
                if (!r.m_Used && s_PouchScans - r.m_Scan <= RemovedKeepScans && std::strcmp(r.m_Name, name) == 0)
                    return true;
            return false;
        }

        /* Libelle d'un don pour les bandeaux, d'apres le nom d'acteur (noms releves : Weapon_Sword_001,
           Weapon_Bow_001, Weapon_Shield_001, Weapon_Spear_001, Item_Fruit_A). Les noms du jeu en clair ne
           sont pas dans la RomFS extraite ; avant, le bandeau montrait le nom interne (essai bw1). */
        const char* GiftLabel(const char* name) {
            if (std::strncmp(name, "Weapon_Bow_", 11) == 0)
                return "un arc";
            if (std::strncmp(name, "Weapon_Shield_", 14) == 0)
                return "un bouclier";
            if (std::strncmp(name, "Weapon_", 7) == 0)
                return "une arme";
            return "un objet";
        }

        bool IsWornRel(const float* rel) {
            const float x = rel[3], y = rel[7], z = rel[11];
            return y >= 0.30f && y <= 2.2f && x * x + z * z <= 0.9f * 0.9f;
        }

        /* ---- Objets au sol partages (NOTES 5.95) ----
         * Un objet lache par un joueur (arme, bouclier, arc, materiau pose) qui s'immobilise au sol est
         * annonce (GDRP) : le partenaire cree le meme acteur au meme endroit, avec la meme durabilite.
         * Les deux copies sont suivies ; celle qui disparait pres de son joueur (ramassee) est annoncee
         * (GPCK) et l'autre est retiree. Le bonus d'une arme n'est pas porte par l'acteur (voir plus
         * haut) : la copie du partenaire n'en a pas. */
        constexpr int MaxDrops = 16;
        constexpr float DropShareRange = 120.0f;  /* partenaire a moins de 120 m : sa zone est chargee */
        constexpr float DropLoadRange = 150.0f;   /* a la reception : on ne cree que pres de soi */
        constexpr float PickRange = 3.5f;         /* disparu a moins de 3,5 m du joueur : ramasse */
        constexpr int DropWaitScans = 100;        /* creation attendue 10 s au plus */
        constexpr int MaxBefore = 8;

        struct Drop {
            std::uintptr_t m_Actor = 0;
            int m_Owner = 0;               /* joueur qui l'a lache */
            std::uint32_t m_Id = 0;        /* numero donne par ce joueur */
            char m_Name[48] = {};
            float m_Pos[3] = {};
            bool m_Pending = false;        /* copie demandee au jeu, pas encore trouvee */
            bool m_Cancelled = false;      /* ramassee chez l'autre avant d'exister ici */
            bool m_Dying = false;          /* destruction demandee : reste exclue tant qu'elle est listee (relecture Codex) */
            int m_Wait = 0;
            int m_Value = 0;
            int m_InPouch = -1;            /* exemplaires de ce nom dans l'inventaire au releve precedent, -1 inconnu */
            int m_GoneScans = 0;           /* releves depuis sa disparition pres de nous, inventaire pas encore change */
            std::uintptr_t m_Before[MaxBefore] = {};  /* acteurs du meme nom deja la avant la demande */
            int m_BeforeN = 0;
            coop::game::WeaponBonus m_Bonus;  /* bonus de l'arme lachee, pose sur l'objet quand on ramasse la copie */
            std::uintptr_t m_Known[32] = {};  /* armes de ce nom dans l'inventaire avant le ramassage (copie d'arme) */
            int m_KnownN = -1;
            int m_PatchTries = 0;
            std::uintptr_t m_PickedItem = 0;  /* arme : objet de l'inventaire arrive au ramassage de la copie */
            bool m_PeerPicked = false;        /* l'autre a annonce le ramassage alors que notre copie venait de
                                                 disparaitre sans etre encore comptee : doublon a regler si elle arrive */
            int m_PeerPickedBy = 0;           /* joueur qui l'a annoncee ramassee (trois ou quatre joueurs) */
        };

        bool IsWeaponCopy(const Drop& d) {
            return d.m_Owner != coop::session::g_LocalId && std::strncmp(d.m_Name, "Weapon_", 7) == 0;
        }
        Drop s_Drops[MaxDrops];
        std::uint32_t s_NextDropId = 1;

        /* Copie d'un objet lache par le partenaire (deja trouvee, ou encore attendue : acteur de ce nom absent
           avant la demande). Jamais prise pour un objet porte par Link : essai gd14, la copie de la hache creee
           a 0,7 m de J2 a ete vue « portee » un releve, annoncee au partenaire puis surveillee comme un don. */
        bool IsPartnerDropCopy(std::uintptr_t actor, const char* name) {
            for (const Drop& d : s_Drops) {
                if (d.m_Owner == coop::session::g_LocalId)
                    continue;
                if (d.m_Actor != 0 && d.m_Actor == actor)
                    return true;
                if (d.m_Pending && name != nullptr && std::strcmp(d.m_Name, name) == 0) {
                    /* Seulement pres du point de creation, comme CollectSameName (relecture Codex : m_Before ne
                       recense que les acteurs a moins de 4 m ; une arme du meme nom portee ailleurs etait exclue). */
                    float p[3];
                    coop::game::GetActorPos(actor, p);
                    const float dx = p[0] - d.m_Pos[0], dy = p[1] - d.m_Pos[1], dz = p[2] - d.m_Pos[2];
                    if (dx * dx + dy * dy + dz * dz > 4.0f * 4.0f)
                        continue;
                    bool before = false;
                    for (int i = 0; i < d.m_BeforeN && i < MaxBefore; i++)
                        before |= d.m_Before[i] == actor;
                    if (!before)
                        return true;
                }
            }
            return false;
        }

        /* Objets partages ramasses ici dans les 5 dernieres secondes : un GPCK de l'autre pour l'un d'eux
           veut dire qu'il a ete ramasse des deux cotes (doublon, journalise). */
        struct Picked {
            int m_Owner = 0;
            std::uint32_t m_Id = 0;
            std::uint64_t m_Scan = 0;
            char m_Name[48] = {};  /* GPCK ne porte pas le nom (relecture Gemini : journal sans nom) */
            std::uintptr_t m_Item = 0;  /* arme : l'objet arrive dans l'inventaire (copie ramassee) */
            bool m_Done = false;        /* doublon deja regle */
        };
        Picked s_Picked[8];
        std::uint32_t s_PickedNext = 0;
        std::uint64_t s_DropScans = 0;
        int s_DropLogs = 0;

        /* Inventaire relu pour confirmer un ramassage (relecture Codex : la seule proximite donnait de faux
           ramassages, objet pose sur une pente a cote de Link). Arme, arc, bouclier : un exemplaire par
           entree ; fleches, materiaux, plats : le nombre de la pile. */
        constexpr int DropPouchMax = 420;  /* l'inventaire entier (420 entrees au plus, relecture Codex) */
        coop::game::PouchEntry s_DropPouch[DropPouchMax];

        int CountInPouch(const char* name, int n) {
            int count = 0;
            for (int i = 0; i < n; i++)
                if (std::strcmp(s_DropPouch[i].m_Name, name) == 0) {
                    const int type = s_DropPouch[i].m_Type;
                    count += (type == 0 || type == 1 || type == 3) ? 1 : s_DropPouch[i].m_Value;
                }
            return count;
        }

        /* Destruction demandee : l'entree garde l'acteur (exclu des recherches) jusqu'a sa disparition. */
        void MarkDying(Drop& d) {
            const std::uintptr_t actor = d.m_Actor;
            d = Drop {};
            d.m_Actor = actor;
            d.m_Dying = true;
        }

        bool DropTracked(std::uintptr_t actor) {
            for (const Drop& d : s_Drops)
                if (actor != 0 && d.m_Actor == actor)
                    return true;
            return false;
        }

        struct SameNameCtx {
            const char* m_Name;
            float m_Pos[3];
            const Drop* m_Skip;   /* demande en cours : ignore ses m_Before et les copies deja suivies */
            std::uintptr_t m_Found[MaxBefore];
            int m_Count;
        };

        bool CollectSameName(const coop::game::ActorInfo& info, void* user) {
            auto& ctx = *static_cast<SameNameCtx*>(user);
            if (std::strcmp(info.m_Name, ctx.m_Name) != 0)
                return false;
            const float dx = info.m_Pos[0] - ctx.m_Pos[0], dy = info.m_Pos[1] - ctx.m_Pos[1], dz = info.m_Pos[2] - ctx.m_Pos[2];
            if (dx * dx + dy * dy + dz * dz > 4.0f * 4.0f)
                return false;
            if (ctx.m_Skip != nullptr) {
                for (int k = 0; k < ctx.m_Skip->m_BeforeN; k++)
                    if (ctx.m_Skip->m_Before[k] == info.m_Actor)
                        return false;
                if (DropTracked(info.m_Actor))
                    return false;
            }
            if (ctx.m_Count < MaxBefore)
                ctx.m_Found[ctx.m_Count++] = info.m_Actor;
            return ctx.m_Count >= MaxBefore;
        }

        Drop* FreeDrop() {
            for (Drop& d : s_Drops)
                if (d.m_Actor == 0 && !d.m_Pending)
                    return &d;
            return nullptr;
        }

        /* Copie d'un objet lache par le partenaire : creee pres de nous seulement. */
        void ReceiveDrop(const Gift& g) {
            coop::game::PlayerState st;
            if (!coop::game::ReadPlayer(st))
                return;
            const float dx = g.m_Pos[0] - st.m_Pos[0], dy = g.m_Pos[1] - st.m_Pos[1], dz = g.m_Pos[2] - st.m_Pos[2];
            const float dist = std::sqrt(dx * dx + dy * dy + dz * dz);
            if (dist > DropLoadRange) {
                if (s_DropLogs++ < 40)
                    Logging.Log("[botw-coop] objet au sol : %s lache par le joueur %d a %.0f m de nous, pas de copie", g.m_Name, g.m_From,
                        static_cast<double>(dist));
                return;
            }
            Drop* d = FreeDrop();
            if (d == nullptr)
                return;
            *d = Drop {};
            d->m_Owner = g.m_Owner;
            d->m_Id = g.m_DropId;
            std::memcpy(d->m_Name, g.m_Name, sizeof(d->m_Name));
            d->m_Name[sizeof(d->m_Name) - 1] = '\0';
            std::memcpy(d->m_Pos, g.m_Pos, sizeof(d->m_Pos));
            d->m_Value = g.m_Value;
            if (std::strncmp(g.m_Name, "Weapon_", 7) == 0)
                d->m_Bonus = coop::game::WeaponBonus { g.m_BonusFlags, g.m_BonusValue };
            SameNameCtx ctx { d->m_Name, { g.m_Pos[0], g.m_Pos[1], g.m_Pos[2] }, nullptr, {}, 0 };
            coop::game::ForEachListedActor(CollectSameName, &ctx);
            std::memcpy(d->m_Before, ctx.m_Found, sizeof(d->m_Before));
            d->m_BeforeN = ctx.m_Count;
            /* 30 cm plus haut : l'objet retombe sur le sol au lieu d'y etre enfonce. */
            const float at[3] = { g.m_Pos[0], g.m_Pos[1] + 0.3f, g.m_Pos[2] };
            d->m_Pending = coop::game::RequestCreateActorAwake(d->m_Name, at);
            Logging.Log("[botw-coop] objet au sol : %s (valeur %d, bonus %x/%d) lache par le joueur %d en (%.1f, %.1f, %.1f), a %.1f m de nous : copie %s",
                d->m_Name, d->m_Value, d->m_Bonus.m_Flags, d->m_Bonus.m_Value, g.m_From, static_cast<double>(g.m_Pos[0]), static_cast<double>(g.m_Pos[1]),
                static_cast<double>(g.m_Pos[2]), static_cast<double>(dist), d->m_Pending ? "demandee" : "REFUSEE");
            if (!d->m_Pending)
                *d = Drop {};
            else if (dist < 40.0f) {
                char msg[96];
                if (const char* item = coop::config::ItemNameFor(Crc32(g.m_Name)))
                    std::snprintf(msg, sizeof(msg), "Joueur %d a lâché : %s", g.m_From, item);
                else
                    std::snprintf(msg, sizeof(msg), "Joueur %d a lâché %s", g.m_From, GiftLabel(g.m_Name));
                coop::notify::Post(msg);
            }
        }

        int PouchNow(int& n);

        /*
         * Ramasse des deux cotes en meme temps (les deux annonces se sont croisees). Regle : celui qui a lache
         * l'objet le garde ; l'autre retire la copie qu'il vient de ramasser de son inventaire
         * (PauseMenuDataMgr::removeItem ; pour une arme, l'objet precis arrive au ramassage). Fil du jeu.
         */
        /* Vrai : nous gardons notre exemplaire (drop_rules.hpp), l'autre retire le sien a reception de notre GPCK. */
        bool ResolveDuplicate(const char* name, std::uintptr_t item, int owner, int from) {
            if (KeepsDuplicate(coop::session::g_LocalId, owner, from)) {
                Logging.Log("[botw-coop] objet au sol : %s (lache par le joueur %d) ramasse aussi par le joueur %d au meme moment : "
                    "DOUBLON, on le garde (%s), l'autre retire le sien", name, owner, from,
                    owner == coop::session::g_LocalId ? "nous l'avions lache" : "plus petit numero");
                return true;
            }
            const bool weapon = std::strncmp(name, "Weapon_", 7) == 0;
            int before = -1, after = -1;
            std::uintptr_t removed = 0;
            /* Arme sans objet precis (introuvable) : on retire quand meme une arme de ce nom (relecture Gemini). */
            const bool ok = coop::game::RemoveInventoryItem(name, weapon ? item : 0, before, after, &removed);
            /* L'echange de valeurs a deplace l'identite de `removed` vers `item` : les autres doublons en attente
               qui visaient `removed` visent maintenant `item` (relecture Codex). */
            if (ok && removed != 0 && removed != item)
                for (Picked& p : s_Picked)
                    if (p.m_Item == removed)
                        p.m_Item = item;
            Logging.Log("[botw-coop] objet au sol : %s ramasse aussi par le joueur %d (qui le garde) au meme moment : DOUBLON, "
                "notre exemplaire %s%s (objets %d -> %d)", name, from, ok ? "retire de l'inventaire" : "NON RETIRE (introuvable)",
                weapon && item == 0 ? " (arme precise inconnue : une de ce nom)" : "", before, after);
            char msg[96];
            if (const char* label = coop::config::ItemNameFor(Crc32(name)))
                std::snprintf(msg, sizeof(msg), "Ramassé en même temps : %s reste au joueur %d", label, from);
            else
                std::snprintf(msg, sizeof(msg), "Ramassé en même temps : l'objet reste au joueur %d", from);
            coop::notify::Post(msg);
            return false;
        }

        /* Le partenaire a ramasse un objet partage : notre copie est retiree. */
        void ReceivePick(const Gift& g) {
            for (Picked& p : s_Picked)
                if (!p.m_Done && p.m_Owner == g.m_Owner && p.m_Id == g.m_DropId && p.m_Scan != 0 && s_DropScans - p.m_Scan <= 50
                    && g.m_Reason != 1) {
                    /* Gagne contre cet emetteur : on reste attentif a l'annonce d'un ramasseur de plus petit numero. */
                    if (!ResolveDuplicate(p.m_Name, p.m_Item, p.m_Owner, g.m_From))
                        p.m_Done = true;
                }
            for (Drop& d : s_Drops) {
                if ((d.m_Actor == 0 && !d.m_Pending) || d.m_Owner != g.m_Owner || d.m_Id != g.m_DropId)
                    continue;
                if (d.m_Pending) {
                    d.m_Cancelled = true;
                    Logging.Log("[botw-coop] objet au sol : %s ramasse par le joueur %d avant que notre copie n'existe", d.m_Name, g.m_From);
                    return;
                }
                const bool alive = coop::game::IsActorListed(d.m_Actor) && coop::game::GetActorState(d.m_Actor) != 3
                    && std::strcmp(coop::game::GetActorName(d.m_Actor), d.m_Name) == 0;
                /* Notre copie a deja disparu et l'inventaire l'a gagnee, mais notre annonce n'est pas encore
                   partie : ramassee des deux cotes en meme temps. */
                if (!alive && g.m_Reason != 1 && d.m_Owner != coop::session::g_LocalId && d.m_InPouch >= 0) {
                    int pouchN = -1;
                    if (CountInPouch(d.m_Name, PouchNow(pouchN)) > d.m_InPouch) {
                        const std::uintptr_t item = IsWeaponCopy(d) && d.m_KnownN >= 0
                            ? coop::game::FindNewPouchWeapon(d.m_Name, d.m_Known, d.m_KnownN) : 0;
                        /* Gardee : notre annonce part au releve suivant et le perdant retire la sienne. */
                        if (!ResolveDuplicate(d.m_Name, item, d.m_Owner, g.m_From))
                            d = Drop {};
                        return;
                    }
                    /* Disparue mais pas encore comptee (l'inventaire peut la montrer jusqu'a 1 s plus tard) : on
                       garde l'entree ; si elle arrive, doublon a regler, sinon on l'oublie (relecture Gemini). */
                    d.m_PeerPicked = true;
                    d.m_PeerPickedBy = g.m_From;
                    Logging.Log("[botw-coop] objet au sol : %s ramasse par le joueur %d pendant que notre copie disparaissait : on attend "
                        "l'inventaire", d.m_Name, g.m_From);
                    return;
                }
                const bool deleted = alive && coop::game::DeleteActor(d.m_Actor);
                Logging.Log("[botw-coop] objet au sol : %s %s par le joueur %d -> notre copie %s", d.m_Name,
                    g.m_Reason == 1 ? "detruit (disparu pres de lui sans entrer dans son inventaire)" : "ramasse", g.m_From,
                    deleted ? "retiree" : (alive ? "NON RETIREE" : "deja absente"));
                if (g.m_Reason != 1) {
                    char msg[96];
                    if (const char* item = coop::config::ItemNameFor(Crc32(d.m_Name)))
                        std::snprintf(msg, sizeof(msg), "Joueur %d a ramassé : %s", g.m_From, item);
                    else
                        std::snprintf(msg, sizeof(msg), "Joueur %d a ramassé %s", g.m_From, GiftLabel(d.m_Name));
                    coop::notify::Post(msg);
                }
                if (deleted)
                    MarkDying(d);
                else
                    d = Drop {};
                return;
            }
        }

        /* Suivi des objets partages (les notres et les copies), 10 fois par seconde. */
        /* Inventaire lu au plus une fois par releve, seulement si un objet partage est a portee. */
        int PouchNow(int& n) {
            if (n < 0)
                n = coop::game::ReadPouch(s_DropPouch, DropPouchMax);
            return n < 0 ? 0 : n;
        }

        /* Releve de reference avant un eventuel ramassage : nombre d'exemplaires et, pour la copie d'une arme,
           les objets deja dans l'inventaire (pour retrouver ensuite celui qui arrive). */
        void NoteBaseline(Drop& d, int& pouchN) {
            /* Jamais a la hausse tant que l'objet est la : au premier ramassage d'un objet, la fiche du jeu le garde
               liste alors que l'inventaire l'a deja (essais r3c, r3d : ramassage classe « detruit (1 -> 1) »). */
            const int count = CountInPouch(d.m_Name, PouchNow(pouchN));
            if (d.m_InPouch >= 0 && count > d.m_InPouch)
                return;
            d.m_InPouch = count;
            if (IsWeaponCopy(d))
                d.m_KnownN = coop::game::ListPouchWeapons(d.m_Name, d.m_Known, 32);
        }

        void UpdateDrops(const float link[12]) {
            const float* me = &link[0];
            int pouchN = -1;
            s_DropScans++;
            for (Drop& d : s_Drops) {
                if (d.m_Dying) {
                    if (!coop::game::IsActorListed(d.m_Actor))
                        d = Drop {};
                    continue;
                }
                if (d.m_Pending) {
                    SameNameCtx ctx { d.m_Name, { d.m_Pos[0], d.m_Pos[1], d.m_Pos[2] }, &d, {}, 0 };
                    coop::game::ForEachListedActor(CollectSameName, &ctx);
                    if (ctx.m_Count > 0) {
                        d.m_Pending = false;
                        d.m_Actor = ctx.m_Found[0];
                        if (d.m_Cancelled) {
                            coop::game::DeleteActor(d.m_Actor);
                            Logging.Log("[botw-coop] objet au sol : copie de %s retiree des sa creation (deja ramasse)", d.m_Name);
                            MarkDying(d);
                            continue;
                        }
                        /* Nombre de reference des maintenant : ramassee avant le releve suivant, elle serait
                           sinon perdue de vue sans annonce (relecture Codex). */
                        NoteBaseline(d, pouchN);
                        int life = 0;
                        const bool weapon = std::strncmp(d.m_Name, "Weapon_", 7) == 0;
                        const bool set = weapon && coop::game::SetActorLifeValue(d.m_Actor, d.m_Value);
                        coop::game::GetActorLifeValue(d.m_Actor, life);
                        Logging.Log("[botw-coop] objet au sol : copie de %s creee (%d releve(s)), durabilite %s -> %d", d.m_Name, d.m_Wait,
                            weapon ? (set ? "ecrite" : "NON ECRITE") : "sans objet", life);
                    } else if (++d.m_Wait > DropWaitScans) {
                        Logging.Log("[botw-coop] objet au sol : copie de %s introuvable apres 10 s, abandon", d.m_Name);
                        d = Drop {};
                    }
                    continue;
                }
                if (d.m_Actor == 0)
                    continue;
                const bool listed = coop::game::IsActorListed(d.m_Actor) && coop::game::GetActorState(d.m_Actor) != 3
                    && std::strcmp(coop::game::GetActorName(d.m_Actor), d.m_Name) == 0;
                bool worn = false;
                if (listed) {
                    float m[12], rel[12];
                    coop::game::GetActorMtx(d.m_Actor, m);
                    Relative(link, m, rel);
                    worn = IsWornRel(rel); /* dans les mains ? a confirmer par l'inventaire */
                    if (!worn) {
                        d.m_Pos[0] = m[3];
                        d.m_Pos[1] = m[7];
                        d.m_Pos[2] = m[11];
                        /* Durabilite actuelle de la copie au sol (une arme en bois qui brule en perd) : c'est elle
                           qu'on reecrit apres le ramassage, pas celle du lacher (relecture Codex). */
                        int life = 0;
                        if (IsWeaponCopy(d) && coop::game::GetActorLifeValue(d.m_Actor, life) && life > 0)
                            d.m_Value = life;
                    }
                }
                const float dx = d.m_Pos[0] - me[3], dy = d.m_Pos[1] - me[7], dz = d.m_Pos[2] - me[11];
                const float dist = std::sqrt(dx * dx + dy * dy + dz * dz);
#if defined(COOP_TEST_DESTROY)
                /* Essai (jamais dans la build a jouer) : la copie d'une arme du partenaire, a portee de main, est
                   detruite 5 s apres sa creation, comme une arme en bois qui brule : verifie l'annonce « detruit ». */
                if (listed && !worn && IsWeaponCopy(d) && dist <= PickRange && ++d.m_Wait == 50) {
                    Logging.Log("[botw-coop] objet au sol : ESSAI, copie de %s detruite pres de nous", d.m_Name);
                    coop::game::DeleteActor(d.m_Actor);
                }
#endif
                if (listed && !worn) {
                    d.m_GoneScans = 0;
                    if (dist < 4.0f) /* a portee de main : releve avant un eventuel ramassage */
                        NoteBaseline(d, pouchN);
                    continue;
                }
                if (dist > PickRange) {
                    if (listed)
                        continue;
                    if (s_DropLogs++ < 40)
                        Logging.Log("[botw-coop] objet au sol : %s disparu a %.0f m de nous (pas ramasse ici), non annonce", d.m_Name,
                            static_cast<double>(dist));
                    d = Drop {};
                    continue;
                }
                /* Disparu (ou dans les mains) pres de nous : ramasse si l'inventaire en a gagne un exemplaire
                   (le jeu peut le compter une image apres : jusqu'a 1 s d'attente). Disparu sans entrer dans
                   l'inventaire (arme en bois brulee...) : detruit, annonce aussi pour que l'autre copie parte. */
                const int now = CountInPouch(d.m_Name, PouchNow(pouchN));
                const bool gained = d.m_InPouch >= 0 && now > d.m_InPouch;
                if (d.m_PeerPicked && (gained || (!listed && d.m_GoneScans >= 10))) {
                    /* L'autre l'a deja annoncee ramassee : si nous l'avons aussi, doublon. Perdu : rien a annoncer.
                       Gagne (trois ou quatre joueurs, plus petit numero) : annonce normale ci-dessous, pour que
                       l'autre retire le sien. */
                    bool kept = false;
                    if (gained) {
                        const std::uintptr_t item = IsWeaponCopy(d) && d.m_KnownN >= 0
                            ? coop::game::FindNewPouchWeapon(d.m_Name, d.m_Known, d.m_KnownN) : 0;
                        kept = ResolveDuplicate(d.m_Name, item, d.m_Owner, d.m_PeerPickedBy != 0 ? d.m_PeerPickedBy : d.m_Owner);
                    }
                    if (!kept) {
                        d = Drop {};
                        continue;
                    }
                    d.m_PeerPicked = false;
                }
                if (!gained && ++d.m_GoneScans <= 10)
                    continue;
                if (!gained && listed) {
                    d.m_GoneScans = 0; /* toujours la (pente a cote de Link) : on continue de la suivre */
                    continue;
                }
                /* Copie d'une arme ramassee : le jeu l'a rangee avec la durabilite de l'acteur et sans bonus ; on
                   lui donne ceux de l'arme lachee, sur l'objet tout juste arrive (absent du releve d'avant). Jusqu'a
                   1 s d'essais (l'inventaire peut le montrer un releve plus tard), puis annonce quand meme. */
                if (gained && IsWeaponCopy(d) && d.m_PatchTries >= 0) {
                    if (d.m_PickedItem == 0 && d.m_KnownN >= 0)
                        d.m_PickedItem = coop::game::FindNewPouchWeapon(d.m_Name, d.m_Known, d.m_KnownN);
                    int oldValue = -1;
                    const bool ok = d.m_KnownN >= 0
                        && coop::game::PatchPouchWeapon(d.m_Name, d.m_Known, d.m_KnownN, d.m_Value, d.m_Bonus, oldValue);
                    if (!ok && ++d.m_PatchTries <= 10)
                        continue;
                    /* Recopie dans les donnees de sauvegarde : sinon le bonus etait perdu au rechargement (gd9). */
                    const bool saved = ok && coop::game::SavePouchToGameData();
                    Logging.Log("[botw-coop] objet au sol : %s ramasse, durabilite %d -> %d et bonus %x/%d %s%s", d.m_Name, oldValue, d.m_Value,
                        d.m_Bonus.m_Flags, d.m_Bonus.m_Value, ok ? "poses sur l'objet de l'inventaire" : "NON POSES (objet arrive introuvable)",
                        ok ? (saved ? ", recopies dans la sauvegarde" : ", PAS recopies dans la sauvegarde") : "");
                    d.m_PatchTries = -1; /* fait (ou abandonne) : pas deux fois si l'annonce doit attendre */
                }
                {
                    Gift pick;
                    pick.m_Kind = Gift::Kind::Pick;
                    pick.m_DropId = d.m_Id;
                    pick.m_Owner = d.m_Owner;
                    pick.m_Reason = gained ? 0 : 1;
                    std::memcpy(pick.m_Name, d.m_Name, sizeof(pick.m_Name));
                    if (!g_GiftOut.Push(pick))
                        continue; /* file pleine : au releve suivant */
                    if (gained) {
                        Logging.Log("[botw-coop] objet au sol : %s (n.%x du joueur %d) ramasse ici, a %.1f m, inventaire %d -> %d -> annonce",
                            d.m_Name, d.m_Id, d.m_Owner, static_cast<double>(dist), d.m_InPouch, now);
                        Picked& p = s_Picked[s_PickedNext++ % 8];
                        p = Picked {};
                        p.m_Owner = d.m_Owner;
                        p.m_Id = d.m_Id;
                        p.m_Scan = s_DropScans;
                        std::memcpy(p.m_Name, d.m_Name, sizeof(p.m_Name));
                        p.m_Item = d.m_PickedItem;
                    } else {
                        Logging.Log("[botw-coop] objet au sol : %s (n.%x du joueur %d) disparu a %.1f m sans entrer dans l'inventaire (%d -> %d) : "
                            "detruit -> annonce", d.m_Name, d.m_Id, d.m_Owner, static_cast<double>(dist), d.m_InPouch, now);
                    }
                }
                d = Drop {};
            }
        }

        /* Dons recus du partenaire : ajoutes a l'inventaire. */
        void ApplyIncomingGifts() {
            if (!coop::game::IsWorldReady())
                return;
            Gift g;
            while (g_GiftIn.Pop(g)) {
                if (g.m_Kind == Gift::Kind::Drop) {
                    const auto stage = coop::game::ReadLoadedStage();
                    /* Trois ou quatre joueurs : la visite de celui qui a lache l'objet, quelle que soit sa place. */
                    if (g.m_DropScope.Matches(coop::session::ScopeOfPeer(g.m_Owner, stage)))
                        ReceiveDrop(g);
                    continue;
                }
                if (g.m_Kind == Gift::Kind::Pick) {
                    ReceivePick(g);
                    continue;
                }
                int before = -1, after = -1;
                coop::game::WeaponBonus bonus { g.m_BonusFlags, g.m_BonusValue };
                const bool ok = coop::game::AddInventoryItem(g.m_Name, g.m_Value, before, after, &bonus);
                Logging.Log("[botw-coop] don : %s (valeur %d, bonus %x/%d) recu du joueur %d -> inventaire %s, objets %d -> %d", g.m_Name,
                    g.m_Value, g.m_BonusFlags, g.m_BonusValue, g.m_From, ok ? "ok" : "ECHEC", before, after);
#if defined(COOP_TEST_BONUS) || defined(COOP_TEST_GIVE)
                /* Essai : relecture de l'objet recu dans l'inventaire (bonus, nombre). */
                const int n = coop::game::ReadPouch(s_MatRead, MatMax, WeaponTypes | MatTypes);
                for (int i = 0; i < n; i++)
                    if (std::strcmp(s_MatRead[i].m_Name, g.m_Name) == 0)
                        Logging.Log("[botw-coop] don : relu dans l'inventaire %s valeur=%d bonus=%x/%d", s_MatRead[i].m_Name,
                            s_MatRead[i].m_Value, s_MatRead[i].m_Bonus.m_Flags, s_MatRead[i].m_Bonus.m_Value);
#endif
                char msg[96];
                if (const char* item = coop::config::ItemNameFor(Crc32(g.m_Name)))
                    std::snprintf(msg, sizeof(msg), "Don du joueur %d : %s", g.m_From, item);
                else
                    std::snprintf(msg, sizeof(msg), "Joueur %d vous a donné %s", g.m_From, GiftLabel(g.m_Name));
                coop::notify::Post(msg);
            }
        }

        /* Armes lachees : donnees au partenaire s'il passe a portee. */
        void HandleLetGo(const float link[12]) {
            /* Partenaires a jour (moins de 2 s) : un objet est partage si l'un d'eux est assez pres (trois ou quatre
               joueurs : n'importe lequel, plus seulement le principal). */
            float partners[coop::session::MaxRemotePlayers][3] = {};
            int partnerCount = 0;
            for (auto& remote : coop::session::g_Remotes) {
                coop::session::Sample prev, last;
                std::uint64_t updates = 0;
                if (remote.Id() > 0 && remote.Snapshot(prev, last, updates) && coop::clock::NowMs() - last.m_TimeMs < 2000) {
                    partners[partnerCount][0] = last.m_Mtx[3];
                    partners[partnerCount][1] = last.m_Mtx[7];
                    partners[partnerCount][2] = last.m_Mtx[11];
                    partnerCount++;
                }
            }
            const bool partner = partnerCount > 0;
            for (LetGo& lg : s_LetGo) {
                if (lg.m_Actor == 0)
                    continue;
                if (++lg.m_Scans > LetGoScans || !coop::game::IsActorListed(lg.m_Actor) || coop::game::GetActorState(lg.m_Actor) == 3
                    || std::strcmp(coop::game::GetActorName(lg.m_Actor), lg.m_Name) != 0) {
                    ForgetLetGo(lg);
                    continue;
                }
                float m[12], rel[12];
                coop::game::GetActorMtx(lg.m_Actor, m);
                Relative(link, m, rel);
                if (IsWornRel(rel)) { /* revenue sur Link (ramassee, ou arme maniee) */
                    ForgetLetGo(lg);
                    continue;
                }
                const float mx = m[3] - lg.m_Pos[0], my = m[7] - lg.m_Pos[1], mz = m[11] - lg.m_Pos[2];
                lg.m_Still = mx * mx + my * my + mz * mz < 0.03f * 0.03f ? lg.m_Still + 1 : 0;
                lg.m_Pos[0] = m[3];
                lg.m_Pos[1] = m[7];
                lg.m_Pos[2] = m[11];
                /* Une arme n'est donnee que si l'inventaire l'a perdue : une arme du decor qui traverse la
                   zone « portee » quand Link passe pres d'elle n'est pas a lui (essai bw4,
                   Weapon_Sword_019 « a quitte Link »). La sortie est vue jusqu'a ~2 s apres le lacher. */
                if (!lg.m_FromPouch && std::strncmp(lg.m_Name, "Weapon_", 7) == 0) {
                    if (!RecentlyRemoved(lg.m_Name))
                        continue;
                    lg.m_FromPouch = TakeRemoved(lg.m_Name, lg.m_Bonus);
                }
                if (!partner || lg.m_Still < StillScans || coop::session::g_LocalId == 0 || DropTracked(lg.m_Actor))
                    continue;
                /* Immobile au sol : partage avec le partenaire s'il est assez pres pour que la zone soit
                   chargee chez lui (avant : retire et donne dans son inventaire a moins de 3 m, NOTES 5.38). */
                float toPartner = 1.0e9f;
                for (int k = 0; k < partnerCount; k++) {
                    const float dx = m[3] - partners[k][0], dy = m[7] - partners[k][1], dz = m[11] - partners[k][2];
                    toPartner = std::fmin(toPartner, std::sqrt(dx * dx + dy * dy + dz * dz));
                }
                if (toPartner > DropShareRange) {
                    if (s_DropLogs++ < 40)
                        Logging.Log("[botw-coop] objet au sol : %s lache a %.0f m du partenaire, non partage", lg.m_Name,
                            static_cast<double>(toPartner));
                    ForgetLetGo(lg);
                    continue;
                }
                Drop* d = FreeDrop();
                if (d == nullptr)
                    continue;
                Gift g;
                g.m_Kind = Gift::Kind::Drop;
                g.m_DropScope = coop::session::PresenceScope(coop::game::ReadLoadedStage());
                if (g.m_DropScope.m_StageRevision == 0)
                    continue;
                std::strncpy(g.m_Name, lg.m_Name, sizeof(g.m_Name) - 1);
                /* Arme : sa durabilite ; materiau : un exemplaire (un acteur = un objet). */
                if (std::strncmp(lg.m_Name, "Weapon_", 7) != 0 || !coop::game::GetActorLifeValue(lg.m_Actor, g.m_Value) || g.m_Value <= 0)
                    g.m_Value = 1;
                g.m_DropId = s_NextDropId;
                g.m_Owner = coop::session::g_LocalId;
                g.m_BonusFlags = lg.m_Bonus.m_Flags; /* repose sur la copie quand le partenaire la ramasse */
                g.m_BonusValue = lg.m_Bonus.m_Value;
                std::memcpy(g.m_Pos, &lg.m_Pos[0], sizeof(g.m_Pos));
                if (!g_GiftOut.Push(g))
                    continue; /* file pleine : on reessaiera au releve suivant */
                s_NextDropId++;
                *d = Drop {};
                d->m_Actor = lg.m_Actor;
                d->m_Owner = g.m_Owner;
                d->m_Id = g.m_DropId;
                std::memcpy(d->m_Name, g.m_Name, sizeof(d->m_Name));
                std::memcpy(d->m_Pos, g.m_Pos, sizeof(d->m_Pos));
                d->m_Value = g.m_Value;
                int pouchN = -1;
                d->m_InPouch = CountInPouch(d->m_Name, PouchNow(pouchN));
                Logging.Log("[botw-coop] objet au sol : %s (valeur %d, bonus %x/%d) lache en (%.1f, %.1f, %.1f), partage n.%x, partenaire a %.1f m",
                    g.m_Name, g.m_Value, lg.m_Bonus.m_Flags, lg.m_Bonus.m_Value, static_cast<double>(g.m_Pos[0]), static_cast<double>(g.m_Pos[1]),
                    static_cast<double>(g.m_Pos[2]), g.m_DropId, static_cast<double>(toPartner));
                lg = LetGo {};
            }
        }

        /* ---- Butin des ennemis tues chez nous ----
         * A la mort, on note les objets deja presents autour de l'ennemi (position comprise). Ensuite, tout Item_* ou
         * Weapon_* nouveau, ou qui a bouge de plus de 30 cm (arme lachee par l'ennemi en tombant), est surveille comme
         * un objet lache (s_LetGo, sortie d'inventaire non exigee) : HandleLetGo le partage une fois immobile. Un
         * objet du decor immobile n'est jamais pris. Le bonus d'une arme d'ennemi n'est pas lu sur l'acteur : sans bonus. */
        constexpr int LootWatches = 4;
        /* 15 s apres la mort (releves a 10 Hz). Essai r3 : a 14 images/s, le jeu tourne a moitie vitesse ;
           la corne d'un Bokoblin parait apres l'animation de mort et la fumee, au-dela de 5 s. */
        constexpr int LootScans = 150;
        constexpr float LootRadius = 6.0f;
        constexpr int LootBaseline = 24;

        struct LootWatch {
            std::uint32_t m_Hash = 0;
            float m_Pos[3] = {};
            int m_Scans = -1;                  /* -1 : libre */
            std::uintptr_t m_Seen[LootBaseline] = {};
            float m_SeenPos[LootBaseline][3] = {};
            int m_SeenN = 0;
            int m_Shared = 0;
            /* Mort simultanee (essai r3b : J1 et J2 portent le dernier coup dans la meme image, chacun voit 1 -> 0
               chez lui et le jeu lache un butin dans les deux mondes). Le plus petit numero garde le sien et le
               partage ; l'autre cede : son butin nouveau est retire, il recoit les copies du premier. */
            bool m_Yield = false;
            bool m_Rebase = false;             /* l'ennemi a bouge : noter les objets deja autour de sa nouvelle place */
            std::uintptr_t m_Gone[8] = {};
            int m_GoneN = 0;
            /* Armes deja retenues pour ce mort : l'arme tenue par l'ennemi est prise pendant la chute du corps,
               puis le jeu la remplace par un autre acteur a 2 m (essai r7 : arc du garde partage deux fois). */
            char m_WeaponName[4][48] = {};
            float m_WeaponPos[4][3] = {};
            int m_WeaponN = 0;
        };
        LootWatch s_Loot[LootWatches];
        int s_LootLogs = 0;

        /* Morts annoncees par les autres joueurs (LIFE avant > 0, apres 0), gardees 10 s : l'annonce peut arriver
           avant que notre propre coup fatal soit releve. */
        struct RemoteKill {
            std::uint32_t m_Hash = 0;
            int m_From = 0;
            std::uint64_t m_AtMs = 0;
        };
        RemoteKill s_RemoteKills[8];
        int s_RemoteKillNext = 0;

        bool YieldsTo(std::uint32_t hash) {
            const std::uint64_t now = coop::clock::NowMs();
            for (const RemoteKill& k : s_RemoteKills)
                if (k.m_Hash == hash && YieldsLoot(coop::session::g_LocalId, k.m_From) && now - k.m_AtMs < 10000)
                    return true;
            return false;
        }

        void Yield(struct LootWatch& w);
        /* Armes portees par notre Link a ce releve : elles bougent avec lui, ce n'est jamais du butin. */
        const std::uintptr_t* s_LootWorn = nullptr;
        int s_LootWornN = 0;

        bool IsLootName(const char* name) {
            /* Seulement ce qu'un ennemi lache : parties (Item_Enemy_*), gemmes des Talus et Molduga (Item_Ore_*),
               armes. Pas la nourriture ni les fruits : la viande d'un camp, presente dans chaque monde, etait
               partagee (essai r3d, Item_Meat_01) ; Item_Conductor, attache a Link, etait pris (essai r3c). */
            return name != nullptr && (std::strncmp(name, "Item_Enemy_", 11) == 0 || std::strncmp(name, "Item_Ore_", 9) == 0
                || (std::strncmp(name, "Weapon_", 7) == 0 && std::strncmp(name, "Weapon_Sheath", 13) != 0
                    && std::strncmp(name, "Weapon_Lsheath", 14) != 0));
        }

        bool NearLoot(const LootWatch& w, const float p[3]) {
            const float dx = p[0] - w.m_Pos[0], dy = p[1] - w.m_Pos[1], dz = p[2] - w.m_Pos[2];
            return dx * dx + dz * dz <= LootRadius * LootRadius && dy > -6.0f && dy < 6.0f;
        }

        /* Rappels de ForEachListedActor : rendre true arrete le parcours ; on rend toujours false. */
        bool CollectLootBaseline(const coop::game::ActorInfo& info, void* user) {
            auto& w = *static_cast<LootWatch*>(user);
            if (w.m_SeenN >= LootBaseline || !IsLootName(info.m_Name))
                return false;
            for (int i = 0; i < w.m_SeenN; i++)
                if (w.m_Seen[i] == info.m_Actor)
                    return false;  /* deja note : sa position d'origine reste la reference */
            float p[3];
            coop::game::GetActorPos(info.m_Actor, p);
            if (NearLoot(w, p)) {
                w.m_Seen[w.m_SeenN] = info.m_Actor;
                std::memcpy(w.m_SeenPos[w.m_SeenN], p, sizeof(p));
                w.m_SeenN++;
            }
            return false;
        }

        bool WatchLootActor(const coop::game::ActorInfo& info, void* user) {
            auto& w = *static_cast<LootWatch*>(user);
            if (w.m_Hash != 0 && info.m_HashId == w.m_Hash) {
                /* Le corps glisse ou tombe (essai r3c : tue en haut de la falaise, corne apparue 67 m plus bas) : la
                   zone suit l'ennemi tant qu'il existe ; les objets deja la autour de sa nouvelle place sont notes. */
                const float dx = info.m_Pos[0] - w.m_Pos[0], dy = info.m_Pos[1] - w.m_Pos[1], dz = info.m_Pos[2] - w.m_Pos[2];
                if (dx * dx + dy * dy + dz * dz > 1.0f) {
                    std::memcpy(w.m_Pos, info.m_Pos, sizeof(w.m_Pos));
                    w.m_Rebase = true;
                }
                return false;
            }
            if (!IsLootName(info.m_Name) || DropTracked(info.m_Actor) || IsPartnerDropCopy(info.m_Actor, info.m_Name)
                || LootDeclined(info.m_Actor) || coop::game::GetActorState(info.m_Actor) == 3)
                return false;
            for (int i = 0; i < s_LootWornN; i++)
                if (s_LootWorn[i] == info.m_Actor)
                    return false;
            float p[3];
            coop::game::GetActorPos(info.m_Actor, p);
            if (!NearLoot(w, p))
                return false;
            for (int i = 0; i < w.m_SeenN; i++)
                if (w.m_Seen[i] == info.m_Actor) {
                    const float dx = p[0] - w.m_SeenPos[i][0], dy = p[1] - w.m_SeenPos[i][1], dz = p[2] - w.m_SeenPos[i][2];
                    if (dx * dx + dy * dy + dz * dz < 0.3f * 0.3f)
                        return false;  /* deja la et immobile : decor */
                }
            for (const LetGo& lg : s_LetGo)
                if (lg.m_Actor == info.m_Actor)
                    return false;
            if (w.m_Yield) {
                /* Nous cedons : ce butin nouveau est retire ici (l'autre monde partage le sien). Jamais un objet
                   qui vient de sortir de notre inventaire. */
                for (int i = 0; i < w.m_GoneN; i++)
                    if (w.m_Gone[i] == info.m_Actor)
                        return false;
                if (RecentlyRemoved(info.m_Name) || w.m_GoneN >= 8)
                    return false;
                const bool deleted = coop::game::DeleteActor(info.m_Actor);
                w.m_Gone[w.m_GoneN++] = info.m_Actor;
                if (s_LootLogs++ < 40)
                    Logging.Log("[botw-coop] butin : %s de l'ennemi %08x retire ici (mort simultanee, un autre joueur garde le sien)%s",
                        info.m_Name, w.m_Hash, deleted ? "" : ", retrait refuse");
                return false;
            }
            const bool weapon = std::strncmp(info.m_Name, "Weapon_", 7) == 0;
            if (weapon)
                for (int i = 0; i < w.m_WeaponN; i++) {
                    const float dx = p[0] - w.m_WeaponPos[i][0], dy = p[1] - w.m_WeaponPos[i][1], dz = p[2] - w.m_WeaponPos[i][2];
                    if (std::strcmp(w.m_WeaponName[i], info.m_Name) == 0 && dx * dx + dy * dy + dz * dz < 3.0f * 3.0f)
                        return false;  /* la meme arme, sous un autre acteur */
                }
            for (LetGo& lg : s_LetGo)
                if (lg.m_Actor == 0) {
                    if (weapon && w.m_WeaponN < 4) {
                        std::strncpy(w.m_WeaponName[w.m_WeaponN], info.m_Name, sizeof(w.m_WeaponName[0]) - 1);
                        std::memcpy(w.m_WeaponPos[w.m_WeaponN], p, sizeof(p));
                        w.m_WeaponN++;
                    }
                    lg = LetGo {};
                    lg.m_Actor = info.m_Actor;
                    std::strncpy(lg.m_Name, info.m_Name, sizeof(lg.m_Name) - 1);
                    std::memcpy(lg.m_Pos, p, sizeof(p));
                    lg.m_FromPouch = true;  /* butin : pas d'inventaire a consulter */
                    lg.m_Loot = w.m_Hash;
                    w.m_Shared++;
                    if (s_LootLogs++ < 40)
                        Logging.Log("[botw-coop] butin : %s pres de l'ennemi %08x, surveille pour partage", lg.m_Name, w.m_Hash);
                    return false;
                }
            return false;
        }

        void UpdateLoot(const std::uintptr_t* worn, int wornN) {
            s_LootWorn = worn;
            s_LootWornN = wornN;
            for (LootWatch& w : s_Loot) {
                if (w.m_Scans < 0)
                    continue;
                if (++w.m_Scans > LootScans) {
                    Logging.Log("[botw-coop] butin : ennemi %08x, %d objet(s) surveille(s) pour partage", w.m_Hash, w.m_Shared);
                    w = LootWatch {};
                    continue;
                }
                coop::game::ForEachListedActor(WatchLootActor, &w);
                if (w.m_Rebase) {
                    w.m_Rebase = false;
                    coop::game::ForEachListedActor(CollectLootBaseline, &w);
                }
            }
        }

        void Yield(LootWatch& w) {
            if (w.m_Yield)
                return;
            w.m_Yield = true;
            int removed = 0;
            for (LetGo& lg : s_LetGo)
                if (lg.m_Actor != 0 && lg.m_Loot == w.m_Hash) {
                    /* Surveille mais pas encore partage (HandleLetGo vide la case au partage). */
                    if (w.m_GoneN < 8)
                        w.m_Gone[w.m_GoneN++] = lg.m_Actor;
                    coop::game::DeleteActor(lg.m_Actor);
                    lg = LetGo {};
                    removed++;
                }
            Logging.Log("[botw-coop] butin : ennemi %08x tue aussi par un joueur de plus petit numero, nous cedons (%d objet(s) surveille(s) retire(s))",
                w.m_Hash, removed);
        }

        bool CollectNear(const coop::game::ActorInfo& info, void* user) {
            auto& ctx = *static_cast<NearCtx*>(user);
            const bool weapon = std::strncmp(info.m_Name, "Weapon_", 7) == 0;
            const bool item = !weapon && std::strncmp(info.m_Name, "Item_", 5) == 0;
            if (!weapon && !item)
                return false;
            const float dx = info.m_Pos[0] - ctx.m_Pos[0], dy = info.m_Pos[1] - ctx.m_Pos[1], dz = info.m_Pos[2] - ctx.m_Pos[2];
            if (dx * dx + dy * dy + dz * dz > 3.0f * 3.0f)
                return false;
            if (weapon && ctx.m_Count < MaxNear)
                ctx.m_Actors[ctx.m_Count++] = info.m_Actor;
            else if (item && ctx.m_ItemCount < MaxNear)
                ctx.m_Items[ctx.m_ItemCount++] = info.m_Actor;
            return false;
        }

        /* ---- Partenaire ---- */

        enum class SlotState { None, Idle, Requested, Alive, Failed, GaveUp };

        struct Shown {
            std::uint32_t m_Crc = 0;
            const char* m_Name = nullptr;
            SlotState m_State = SlotState::None;
            std::uintptr_t m_Actor = 0;
            std::uint64_t m_Since = 0;
            float m_RequestPos[3] = {};
            int m_Failures = 0;
        };

        /* Objets de chaque pantin (une rangee par place de partenaire). */
        constexpr int Owners = coop::session::MaxRemotePlayers;
        Shown s_Shown[Owners][Slots];
        std::uint64_t s_Frames[Owners] = {};
        int s_RemoteLogs = 0;

        /* Suffixe des journaux : rien pour le partenaire principal (journaux identiques a deux joueurs). */
        const char* Tag(int owner) {
            static const char* const tags[] = { "", " (place 1)", " (place 2)" };
            static_assert(sizeof(tags) / sizeof(tags[0]) == Owners);
            return tags[owner];
        }

        /* Acteur deja tenu par un objet d'un pantin : plusieurs partenaires peuvent porter la meme arme,
           FindActor par nom pourrait rendre la copie d'un autre. */
        bool HeldByAnotherObject(std::uintptr_t actor, int owner, int slot) {
            for (int o = 0; o < Owners; o++)
                for (int s = 0; s < Slots; s++)
                    if ((o != owner || s != slot) && s_Shown[o][s].m_Actor == actor)
                        return true;
            return false;
        }

        struct ListedCtx {
            std::uintptr_t m_Actors[Slots];
            bool m_Listed[Slots];
        };

        bool CheckListed(const coop::game::ActorInfo& info, void* user) {
            auto& ctx = *static_cast<ListedCtx*>(user);
            for (int s = 0; s < Slots; s++)
                if (ctx.m_Actors[s] != 0 && ctx.m_Actors[s] == info.m_Actor)
                    ctx.m_Listed[s] = true;
            return false;
        }

        void RefreshListed(int owner, bool listed[Slots]) {
            ListedCtx ctx {};
            for (int s = 0; s < Slots; s++)
                ctx.m_Actors[s] = s_Shown[owner][s].m_Actor;
            coop::game::ForEachListedActor(CheckListed, &ctx);
            for (int s = 0; s < Slots; s++)
                listed[s] = ctx.m_Listed[s] && coop::game::GetActorState(s_Shown[owner][s].m_Actor) != 3;
        }

    }

    void OnFrameLocal() {
        /* Chargement (partie rechargee, sanctuaire, Game Over) : les objets suivis disparaissent sans etre detruits
           chez l'autre ; on les oublie sans rien annoncer. Essai gd9 : apres un rechargement, le Link garde la meme
           adresse et la copie disparue etait annoncee « detruite », ce qui retirait l'original chez l'autre. */
        if (!coop::game::IsWorldReady()) {
            int n = 0;
            for (Drop& d : s_Drops)
                if (d.m_Actor != 0 || d.m_Pending) {
                    n++;
                    d = Drop {};
                }
            /* Historique des ramassages aussi : apres un rechargement, l'inventaire est revenu en arriere ;
               une annonce de l'autre ne doit plus rien retirer (relecture Codex). */
            for (Picked& p : s_Picked)
                p = Picked {};
            if (n > 0)
                Logging.Log("[botw-coop] objet au sol : chargement, %d objet(s) partage(s) oublie(s) sans annonce", n);
        }
        ApplyIncomingGifts();
#ifdef COOP_TEST_REMOVE_EQUIPPED
        {
            static int s_Seen = 0;
            const int n = g_TestRemoveEquipped.load(std::memory_order_acquire);
            if (n != s_Seen && coop::game::IsWorldReady()) {
                s_Seen = n;
                coop::game::DebugRemoveEquippedWeapon();
            }
        }
#endif
        if (++s_LocalFrames % ScanEvery != 0)
            return;
        coop::game::PlayerState st;
        if (!coop::game::IsWorldReady() || !coop::game::ReadPlayer(st) || st.m_PlayerActor == 0)
            return;
        float link[12];
        coop::game::GetActorMtx(st.m_PlayerActor, link);

        /* Nouveau Link (sauvegarde rechargee, Game Over) : les objets suivis ont disparu sans etre detruits chez
           l'autre ; on les oublie sans rien annoncer (relecture Codex : sinon « detruit » retirait sa copie). */
        static std::uintptr_t s_DropPlayer = 0;
        if (st.m_PlayerActor != s_DropPlayer) {
            if (s_DropPlayer != 0) {
                int n = 0;
                for (Drop& d : s_Drops)
                    if (d.m_Actor != 0 || d.m_Pending) {
                        n++;
                        d = Drop {};
                    }
                if (n > 0)
                    Logging.Log("[botw-coop] objet au sol : monde recharge, %d objet(s) partage(s) oublie(s) sans annonce", n);
            }
            s_DropPlayer = st.m_PlayerActor;
        }

        RefreshPouch(false);
        RefreshMaterialNames();
        LogArrowCounts(st.m_PlayerActor);

        NearCtx near {};
        std::memcpy(near.m_Pos, st.m_Pos, sizeof(near.m_Pos));
        coop::game::ForEachListedActor(CollectNear, &near);

        Pose found[Slots];
        char names[Slots][48] = {};
        std::uintptr_t actors[Slots] = {};
        int n = 0;
        for (int i = 0; i < near.m_Count && n < Slots; i++) {
            if (IsPartnerDropCopy(near.m_Actors[i], coop::game::GetActorName(near.m_Actors[i])))
                continue;
            float m[12];
            coop::game::GetActorMtx(near.m_Actors[i], m);
            Pose p;
            Relative(link, m, p.m_Rel);
            const float x = p.m_Rel[3], y = p.m_Rel[7], z = p.m_Rel[11];
            if (y < MinHeight || y > MaxHeight || x * x + z * z > MaxFlat * MaxFlat) {
                /* Lachee depuis le menu, l'arme peut tomber entre deux releves sans jamais etre vue
                   portee (essai bw3 : arc pose a 2,3 m du partenaire, aucun don). Une arme au sol a
                   moins de 3 m dont l'inventaire vient de perdre un exemplaire est donc surveillee aussi. */
                const char* ground = coop::game::GetActorName(near.m_Actors[i]);
                if (RecentlyRemoved(ground)) {
                    bool known = false;
                    for (const LetGo& lg : s_LetGo)
                        known |= lg.m_Actor == near.m_Actors[i];
                    for (LetGo& lg : s_LetGo)
                        if (!known && lg.m_Actor == 0) {
                            lg = LetGo {};
                            lg.m_Actor = near.m_Actors[i];
                            std::strncpy(lg.m_Name, ground, sizeof(lg.m_Name) - 1);
                            lg.m_FromPouch = TakeRemoved(lg.m_Name, lg.m_Bonus);
                            if (s_GiftLogs++ < 20)
                                Logging.Log("[botw-coop] don : %s au sol pres de Link, sortie de l'inventaire, surveillee 10 s (bonus %x/%d)",
                                    lg.m_Name, lg.m_Bonus.m_Flags, lg.m_Bonus.m_Value);
                            break;
                        }
                }
                continue; /* pas porte : au sol, lance, ou ailleurs */
            }
            const char* name = coop::game::GetActorName(near.m_Actors[i]);
#if defined(COOP_TEST_WPN_AS)
            /* Essai (jamais dans la build a jouer) : le bras de Bokoblin porte est annonce au partenaire comme
               bras de Lezalfos (1) ou de Moblin (2), meme pose : verifie leur copie sans passer par le menu. */
            if (std::strcmp(name, "Weapon_Sword_019") == 0)
                name = COOP_TEST_WPN_AS == 1 ? "Weapon_Sword_020" : "Weapon_Lsword_019";
#endif
            p.m_Crc = Crc32(name);
            found[n] = p;
            std::strncpy(names[n], name, sizeof(names[n]) - 1);
            actors[n] = near.m_Actors[i];
            n++;
        }

        /* Dons : une arme portee au releve precedent qui ne l'est plus est surveillee (HandleLetGo). */
        for (int k = 0; k < s_PrevWornCount; k++) {
            bool still = false;
            for (int i = 0; i < n; i++)
                still |= actors[i] == s_PrevWorn[k].m_Actor;
            if (still || std::strncmp(s_PrevWorn[k].m_Name, "Weapon_Sheath", 13) == 0)
                continue;
            bool known = false;
            for (const LetGo& lg : s_LetGo)
                known |= lg.m_Actor == s_PrevWorn[k].m_Actor;
            for (LetGo& lg : s_LetGo)
                if (!known && lg.m_Actor == 0) {
                    lg.m_Actor = s_PrevWorn[k].m_Actor;
                    std::memcpy(lg.m_Name, s_PrevWorn[k].m_Name, sizeof(lg.m_Name));
                    lg.m_Scans = 0;
                    lg.m_Bonus = {};
                    lg.m_FromPouch = TakeRemoved(lg.m_Name, lg.m_Bonus);
                    if (s_GiftLogs++ < 20)
                        Logging.Log("[botw-coop] don : %s a quitte Link, surveillee 10 s (bonus %x/%d)", lg.m_Name,
                            lg.m_Bonus.m_Flags, lg.m_Bonus.m_Value);
                    break;
                }
        }
        s_PrevWornCount = n;
        for (int i = 0; i < n; i++) {
            s_PrevWorn[i].m_Actor = actors[i];
            std::memcpy(s_PrevWorn[i].m_Name, names[i], sizeof(s_PrevWorn[i].m_Name));
        }

        /* Materiaux tenus dans les mains, puis poses : surveilles comme les armes lachees. */
        std::uintptr_t held[MaxHeld] = {};
        char heldName[MaxHeld][48] = {};
        int h = 0;
        for (int i = 0; i < near.m_ItemCount && h < MaxHeld; i++) {
            float m[12], rel[12];
            coop::game::GetActorMtx(near.m_Items[i], m);
            Relative(link, m, rel);
            if (!IsWornRel(rel))
                continue;
            const char* itemName = coop::game::GetActorName(near.m_Items[i]);
            if (!IsPouchMaterial(itemName))
                continue; /* jamais vu dans l'inventaire : pas un objet tenu */
            held[h] = near.m_Items[i];
            std::strncpy(heldName[h], itemName, sizeof(heldName[h]) - 1);
            bool before = false;
            for (int k = 0; k < s_PrevHeldCount; k++)
                before |= s_PrevHeld[k] == held[h];
            if (!before && s_GiftLogs++ < 20)
                Logging.Log("[botw-coop] don : %s tenu par Link (%.2f m au-dessus de ses pieds)", heldName[h], static_cast<double>(rel[7]));
            h++;
        }
        for (int k = 0; k < s_PrevHeldCount; k++) {
            bool still = false;
            for (int i = 0; i < h; i++)
                still |= held[i] == s_PrevHeld[k];
            bool known = false;
            for (const LetGo& lg : s_LetGo)
                known |= lg.m_Actor == s_PrevHeld[k];
            if (still || known)
                continue;
            for (LetGo& lg : s_LetGo)
                if (lg.m_Actor == 0) {
                    lg = LetGo {};
                    lg.m_Actor = s_PrevHeld[k];
                    std::memcpy(lg.m_Name, s_PrevHeldName[k], sizeof(lg.m_Name));
                    if (s_GiftLogs++ < 20)
                        Logging.Log("[botw-coop] don : %s pose ou lance, surveille 10 s", lg.m_Name);
                    break;
                }
        }
        s_PrevHeldCount = h;
        for (int i = 0; i < h; i++) {
            s_PrevHeld[i] = held[i];
            std::memcpy(s_PrevHeldName[i], heldName[i], sizeof(s_PrevHeldName[i]));
        }

        UpdateLoot(actors, n);
        HandleLetGo(link);
        UpdateDrops(link);

        int before = 0;
        for (int k = 0; k < Slots; k++)
            before += s_Sent[k].m_Crc != 0;
        /* Moins d'objets qu'avant : doit tenir 5 releves (0,5 s ; chargement, objet qui passe hors zone). */
        if (n < before && ++s_FewerScans < 5)
            return;
        s_FewerScans = 0;

        /* Emplacements stables : un objet garde le sien, les nouveaux prennent les libres. */
        Pose next[Slots];
        char nextNames[Slots][48] = {};
        bool used[Slots] = {};
        bool placed[Slots] = {};
        for (int i = 0; i < n; i++)
            for (int k = 0; k < Slots; k++)
                if (!used[k] && s_Sent[k].m_Crc == found[i].m_Crc) {
                    next[k] = found[i];
                    std::memcpy(nextNames[k], names[i], sizeof(nextNames[k]));
                    used[k] = placed[i] = true;
                    break;
                }
        for (int i = 0; i < n; i++) {
            if (placed[i])
                continue;
            for (int k = 0; k < Slots; k++)
                if (!used[k] && s_Sent[k].m_Crc == 0) {
                    next[k] = found[i];
                    std::memcpy(nextNames[k], names[i], sizeof(nextNames[k]));
                    used[k] = placed[i] = true;
                    break;
                }
            for (int k = 0; k < Slots && !placed[i]; k++)
                if (!used[k]) {
                    next[k] = found[i];
                    std::memcpy(nextNames[k], names[i], sizeof(nextNames[k]));
                    used[k] = placed[i] = true;
                }
        }

        bool changed = false;
        for (int k = 0; k < Slots; k++) {
            changed |= next[k].m_Crc != s_Sent[k].m_Crc;
            s_Sent[k] = next[k];
            std::memcpy(s_SentNames[k], nextNames[k], sizeof(s_SentNames[k]));
            g_Local[k].Write(next[k]);
#if defined(COOP_TEST_SPAWN)
            /* Essai sans partenaire : le pantin de test porte les objets du joueur local. */
            g_Remote[k].Write(next[k]);
#endif
        }
        if (changed && s_LocalLogs++ < 40) {
            int count = 0;
            for (int k = 0; k < Slots; k++)
                if (s_Sent[k].m_Crc != 0) {
                    count++;
                    Logging.Log("[botw-coop] armes : emplacement %d = %s (%08x), position dans le repere de Link (%.2f, %.2f, %.2f)", k,
                        s_SentNames[k], s_Sent[k].m_Crc, static_cast<double>(s_Sent[k].m_Rel[3]),
                        static_cast<double>(s_Sent[k].m_Rel[7]), static_cast<double>(s_Sent[k].m_Rel[11]));
                }
            if (count == 0)
                Logging.Log("[botw-coop] armes : plus aucun objet porte");
        }
    }

    void NoteEnemyKill(const float pos[3], std::uint32_t hash) {
        if (coop::session::g_LocalId == 0)
            return;
        for (LootWatch& w : s_Loot)
            if (w.m_Scans >= 0 && w.m_Hash == hash)
                return;  /* deja surveille */
        for (LootWatch& w : s_Loot)
            if (w.m_Scans < 0) {
                w = LootWatch {};
                w.m_Hash = hash;
                std::memcpy(w.m_Pos, pos, sizeof(w.m_Pos));
                w.m_Scans = 0;
                coop::game::ForEachListedActor(CollectLootBaseline, &w);
                Logging.Log("[botw-coop] butin : ennemi %08x tue chez nous en (%.1f, %.1f, %.1f), %d objet(s) deja autour", hash,
                    static_cast<double>(pos[0]), static_cast<double>(pos[1]), static_cast<double>(pos[2]), w.m_SeenN);
                if (YieldsTo(hash))
                    Yield(w);
                return;
            }
    }

    void NoteRemoteEnemyKill(std::uint32_t hash, int from) {
        if (from <= 0 || coop::session::g_LocalId == 0 || from == coop::session::g_LocalId)
            return;
        RemoteKill& k = s_RemoteKills[s_RemoteKillNext];
        s_RemoteKillNext = (s_RemoteKillNext + 1) % 8;
        k.m_Hash = hash;
        k.m_From = from;
        k.m_AtMs = coop::clock::NowMs();
        if (YieldsLoot(coop::session::g_LocalId, from))
            for (LootWatch& w : s_Loot)
                if (w.m_Scans >= 0 && w.m_Hash == hash)
                    Yield(w);
    }

    void OnFramePuppet(int owner, const float puppetMtx[12]) {
        if (owner < 0 || owner >= Owners)
            return;
        auto& shown = s_Shown[owner];
        const std::uint64_t frames = ++s_Frames[owner];
        bool listed[Slots];
        RefreshListed(owner, listed);
        const float pos[3] = { puppetMtx[3], puppetMtx[7], puppetMtx[11] };
        bool requestedThisFrame = false;

        for (int s = 0; s < Slots; s++) {
            Shown& sh = shown[s];
            if (sh.m_Actor != 0 && !listed[s]) {
                Logging.Log("[botw-coop] armes du partenaire%s : objet %d (%s) detruit par le jeu, il sera recree", Tag(owner), s, sh.m_Name);
                sh.m_Actor = 0;
                sh.m_State = SlotState::Idle;
            }

            const Pose want = g_RemoteBySlot[owner][s].Read();
            if (want.m_Crc != sh.m_Crc) {
                if (sh.m_Actor != 0) {
                    coop::game::DeleteActor(sh.m_Actor);
                    Logging.Log("[botw-coop] armes du partenaire%s : objet %d (%s) retire", Tag(owner), s, sh.m_Name);
                }
                sh = Shown {};
                sh.m_Crc = want.m_Crc;
                sh.m_Name = want.m_Crc != 0 ? coop::config::WeaponActorFor(want.m_Crc) : nullptr;
                sh.m_State = sh.m_Name != nullptr ? SlotState::Idle : SlotState::None;
                if (want.m_Crc != 0 && sh.m_Name == nullptr && s_RemoteLogs++ < 20)
                    Logging.Log("[botw-coop] armes du partenaire%s : objet %d inconnu (%08x), non montre", Tag(owner), s, want.m_Crc);
            }

            switch (sh.m_State) {
                case SlotState::None:
                case SlotState::GaveUp:
                    break;

                case SlotState::Idle:
                    if (requestedThisFrame)
                        break;
                    if (coop::game::RequestCreateActorAwake(sh.m_Name, pos)) {
                        requestedThisFrame = true;
                        sh.m_State = SlotState::Requested;
                        sh.m_Since = frames;
                        std::memcpy(sh.m_RequestPos, pos, sizeof(pos));
                    } else {
                        sh.m_State = SlotState::GaveUp;
                        Logging.Log("[botw-coop] armes du partenaire%s : le jeu refuse de creer \"%s\"", Tag(owner), sh.m_Name);
                    }
                    break;

                case SlotState::Requested: {
                    if ((frames - sh.m_Since) % 5 != 0)
                        break;
                    std::uintptr_t actor = coop::game::FindActor(sh.m_Name, sh.m_RequestPos, 8.0f);
                    if (actor != 0 && HeldByAnotherObject(actor, owner, s))
                        actor = 0;
                    if (actor != 0) {
                        sh.m_Actor = actor;
                        sh.m_State = SlotState::Alive;
                        Logging.Log("[botw-coop] armes du partenaire%s : \"%s\" CREE apres %lu images (objet %d)", Tag(owner),
                            sh.m_Name, frames - sh.m_Since, s);
                    } else if (frames - sh.m_Since > 600) {
                        sh.m_Failures++;
                        sh.m_State = sh.m_Failures >= 3 ? SlotState::GaveUp : SlotState::Failed;
                        sh.m_Since = frames;
                        Logging.Log("[botw-coop] armes du partenaire%s : \"%s\" introuvable (echec %d/3)", Tag(owner), sh.m_Name, sh.m_Failures);
                    }
                    break;
                }

                case SlotState::Failed:
                    if (frames - sh.m_Since > 300)
                        sh.m_State = SlotState::Idle;
                    break;

                case SlotState::Alive: {
                    float world[12];
                    Compose(puppetMtx, want.m_Rel, world);
                    coop::game::SetActorMtx(sh.m_Actor, world);
                    break;
                }
            }
        }
    }

    void RemoveAll(int owner, bool deleteActors) {
        if (owner < 0 || owner >= Owners)
            return;
        bool listed[Slots] = {};
        if (deleteActors)
            RefreshListed(owner, listed);
        for (int s = 0; s < Slots; s++) {
            Shown& sh = s_Shown[owner][s];
            if (sh.m_Actor != 0 && deleteActors && listed[s])
                coop::game::DeleteActor(sh.m_Actor);
            if (sh.m_Actor != 0)
                Logging.Log("[botw-coop] armes du partenaire%s : objet %d (%s) %s", Tag(owner), s, sh.m_Name,
                    deleteActors && listed[s] ? "retire" : "oublie");
            sh = Shown {};
        }
    }

}
