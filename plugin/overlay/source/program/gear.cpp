#include "gear.hpp"

#include "config.hpp"
#include "game.hpp"
#include "session.hpp"

#include "lib.hpp"
#include <lib/log/logger_mgr.hpp>
#include <lib/util/sys/modules.hpp>

#include <cstdio>
#include <cstring>

namespace coop::gear {

    namespace {

        /* CRC32 standard (polynome 0xEDB88320), celui de tools/build_puppet.py (zlib.crc32). */
        constexpr std::uint32_t Crc32(const char* text) {
            std::uint32_t crc = 0xFFFFFFFFu;
            for (; *text != '\0'; text++) {
                crc ^= static_cast<std::uint8_t>(*text);
                for (int k = 0; k < 8; k++)
                    crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
            }
            return ~crc;
        }

        /* Emplacement d'une piece d'apres la fin de son nom ; -1 si ce n'est pas une piece portable. */
        int SlotOf(const char* name) {
            if (std::strncmp(name, "Armor_", 6) != 0 || std::strncmp(name, "Armor_Default", 13) == 0)
                return -1;
            const std::size_t len = strnlen(name, 64);
            const auto endsWith = [&](const char* tail) {
                const std::size_t n = std::strlen(tail);
                return len > n && std::strcmp(name + len - n, tail) == 0;
            };
            if (endsWith("_Head") || endsWith("_Head_B"))
                return 0;
            if (endsWith("_Upper"))
                return 1;
            if (endsWith("_Lower"))
                return 2;
            return -1;
        }

        /* ---- Joueur local ---- */

        constexpr int ScanEvery = 30;      /* images (1 s a 30 Hz) */
        constexpr int OffSettle = 90;      /* une piece retiree doit l'etre 3 s (chargements) */
        constexpr float WornRadius = 0.5f; /* piece portee : a moins de 0,5 m de l'origine de Link */

        std::uint64_t s_LocalFrames = 0;
        std::uint32_t s_Worn[Slots] = {};
        std::uint64_t s_OffSince[Slots] = {};
        int s_LocalLogs = 0;

        struct ScanCtx {
            float m_Pos[3];
            std::uint32_t m_Found[Slots];
            char m_Names[Slots][48];
        };

        bool ScanActor(const coop::game::ActorInfo& info, void* user) {
            auto& ctx = *static_cast<ScanCtx*>(user);
            const int s = SlotOf(info.m_Name);
            if (s < 0)
                return false;
            const float dx = info.m_Pos[0] - ctx.m_Pos[0], dy = info.m_Pos[1] - ctx.m_Pos[1], dz = info.m_Pos[2] - ctx.m_Pos[2];
            if (dx * dx + dy * dy + dz * dz > WornRadius * WornRadius)
                return false;
            ctx.m_Found[s] = Crc32(info.m_Name);
            std::strncpy(ctx.m_Names[s], info.m_Name, sizeof(ctx.m_Names[s]) - 1);
            return false;
        }

        /* ---- Partenaire ---- */

        enum class PieceState { None, Idle, Requested, Alive, Failed, GaveUp };

        struct Piece {
            std::uint32_t  m_Crc = 0;
            const char*    m_Name = nullptr;
            PieceState     m_State = PieceState::None;
            std::uintptr_t m_Actor = 0;
            std::uint64_t  m_Since = 0;
            float          m_RequestPos[3] = {};
            int            m_Failures = 0;
        };

        /* Pieces de chaque pantin (une rangee par place de partenaire). */
        constexpr int Owners = coop::session::MaxRemotePlayers;
        Piece s_Pieces[Owners][Slots];
        std::uint64_t s_Frames[Owners] = {};
        int s_UnknownLogs = 0;

        /* Suffixe des journaux : rien pour le partenaire principal (journaux identiques a deux joueurs). */
        const char* Tag(int owner) {
            static const char* const tags[] = { "", " (place 1)", " (place 2)" };
            static_assert(sizeof(tags) / sizeof(tags[0]) == Owners);
            return tags[owner];
        }

        /* Acteur deja tenu par une piece d'un pantin : plusieurs partenaires peuvent porter la meme piece,
           FindActor par nom pourrait rendre celle d'un autre. */
        bool HeldByAnotherPiece(std::uintptr_t actor, int owner, int slot) {
            for (int o = 0; o < Owners; o++)
                for (int s = 0; s < Slots; s++)
                    if ((o != owner || s != slot) && s_Pieces[o][s].m_Actor == actor)
                        return true;
            return false;
        }

        constexpr std::uint64_t FindTimeout = 600; /* images sans trouver l'acteur demande */
        constexpr std::uint64_t RetryAfter = 300;
        constexpr int MaxFailures = 3;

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

        /* Une seule traversee de la liste pour les trois pieces d'un pantin. */
        void RefreshListed(int owner, bool listed[Slots]) {
            ListedCtx ctx {};
            for (int s = 0; s < Slots; s++)
                ctx.m_Actors[s] = s_Pieces[owner][s].m_Actor;
            coop::game::ForEachListedActor(CheckListed, &ctx);
            for (int s = 0; s < Slots; s++)
                listed[s] = ctx.m_Listed[s] && coop::game::GetActorState(s_Pieces[owner][s].m_Actor) != 3;
        }

    }

#ifdef COOP_TEST_GIVE
    namespace {
        /*
         * Essai seulement (sauvegardes de test sans equipement) : met des objets dans l'inventaire
         * ~20 s apres l'entree en jeu, par la fonction du jeu qui range un objet ramasse
         * (coop::game::AddInventoryItem).
         */
        bool s_Given = false;
        std::uint64_t s_ReadyFrames = 0;

        /* Essai : contenu de l'inventaire lu par coop::game::ReadPouch, dans le journal. */
        void LogPouch(const char* when) {
            static coop::game::PouchEntry items[64];
            const int n = coop::game::ReadPouch(items, 64);
            Logging.Log("[botw-coop] essai inventaire (%s) : %d objet(s) lu(s)", when, n);
            for (int i = 0; i < n; i++)
                Logging.Log("[botw-coop]   %d: %s type=%d valeur=%d equipe=%d bonus=%x/%d", i, items[i].m_Name, items[i].m_Type,
                    items[i].m_Value, items[i].m_Equipped ? 1 : 0, items[i].m_Bonus.m_Flags, items[i].m_Bonus.m_Value);
        }

        void GiveTestItems() {
            if (s_Given || !coop::game::IsSupported() || !coop::game::IsWorldReady()) {
                s_ReadyFrames = 0;
                return;
            }
#ifndef COOP_TEST_GIVE_AFTER
#define COOP_TEST_GIVE_AFTER 600 /* images en jeu avant le don d'essai ; plus long : le temps de faire de la place */
#endif
            if (++s_ReadyFrames < COOP_TEST_GIVE_AFTER)
                return;
            s_Given = true;
            struct Item {
                const char* m_Name;
                int m_Count;
            };
            /* Pomme en premier : le dernier objet recu reste l'arc, le menu s'ouvre sur son onglet.
               Armure : la valeur est la teinture (1 = bleu, 0 = couleur d'origine ; NOTES 5.53). */
#ifndef COOP_TEST_DYE
#define COOP_TEST_DYE 1
#endif
            static const Item items[] = {
                { "Item_Fruit_A", 5 },
                { "Armor_001_Head", COOP_TEST_DYE }, { "Armor_001_Upper", COOP_TEST_DYE }, { "Armor_001_Lower", COOP_TEST_DYE },
                { "Weapon_Sword_001", 2000 }, { "Weapon_Shield_001", 2000 }, { "Weapon_Bow_001", 2000 },
            };
            for (const Item& it : items) {
                int before = -1, after = -1;
                coop::game::WeaponBonus bonus;
#ifdef COOP_TEST_BONUS
                /* Essai des bonus : l'epee recoit « Attaque + » (bit 1), valeur 10. */
                if (std::strcmp(it.m_Name, "Weapon_Sword_001") == 0)
                    bonus = { 1u, 10 };
#endif
                if (!coop::game::AddInventoryItem(it.m_Name, it.m_Count, before, after, &bonus)) {
                    Logging.Log("[botw-coop] essai inventaire : gestionnaire introuvable");
                    return;
                }
                Logging.Log("[botw-coop] essai inventaire : %s x%d (bonus %x/%d) -> objets %d -> %d", it.m_Name, it.m_Count,
                    bonus.m_Flags, bonus.m_Value, before, after);
            }
            LogPouch("apres les objets d'essai");
        }
    }
#endif

    void OnFrameLocal() {
#ifdef COOP_TEST_GIVE
        GiveTestItems();
#endif
        if (++s_LocalFrames % ScanEvery != 0)
            return;
        coop::game::PlayerState st;
        if (!coop::game::IsWorldReady() || !coop::game::ReadPlayer(st) || st.m_PlayerActor == 0)
            return;
        ScanCtx ctx {};
        std::memcpy(ctx.m_Pos, st.m_Pos, sizeof(ctx.m_Pos));
        coop::game::ForEachListedActor(ScanActor, &ctx);

#ifdef COOP_TEST_GEAR
        /* Essai d'affichage (avec COOP_TEST_SPAWN) : le pantin de test porte une tenue choisie a la
           compilation, quelle que soit celle du joueur local. Defaut : tenue hylienne. */
#ifndef COOP_TEST_GEAR_SET
#define COOP_TEST_GEAR_SET "Armor_001_Head", "Armor_001_Upper", "Armor_001_Lower"
#endif
        {
            static const char* const set[Slots] = { COOP_TEST_GEAR_SET };
            for (int s = 0; s < Slots; s++)
                g_Remote[s].store(set[s] != nullptr && set[s][0] != '\0' ? Crc32(set[s]) : 0u);
        }
#endif

#ifdef COOP_TEST_WEAR
        /* Essai a deux instances (sauvegardes de test sans armure) : chaque joueur annonce une
           tenue fixe, differente selon son numero (J1 tenue 001, J2 tenue 005). Le releve reel
           ci-dessus est remplace. */
        if (coop::session::g_LocalId == 1 || coop::session::g_LocalId == 2) {
            static const char* const sets[2][Slots] = {
                { "Armor_001_Head", "Armor_001_Upper", "Armor_001_Lower" },
                { "Armor_005_Head", "Armor_005_Upper", "Armor_005_Lower" },
            };
            for (int s = 0; s < Slots; s++) {
                const char* name = sets[coop::session::g_LocalId - 1][s];
                ctx.m_Found[s] = Crc32(name);
                std::strncpy(ctx.m_Names[s], name, sizeof(ctx.m_Names[s]) - 1);
            }
        }
#endif

        /* Teinture : valeur de la piece equipee dans l'inventaire (1 a 15 ; 0 = couleur d'origine, essai dy1,
           NOTES 5.53). Une piece teinte est annoncee sous le CRC32 de "<piece>.<kk>", le nom de ses icones,
           si notre table la connait (tools/build_puppet.py) ; sinon sous celui de la piece. */
        if (ctx.m_Found[0] != 0 || ctx.m_Found[1] != 0 || ctx.m_Found[2] != 0) {
            static coop::game::PouchEntry armor[64];
            const int n = coop::game::ReadPouch(armor, 64, (1u << 4) | (1u << 5) | (1u << 6));
            for (int s = 0; s < Slots; s++) {
                if (ctx.m_Found[s] == 0)
                    continue;
                /* Capuche relevee : l'acteur porte s'appelle "<piece>_B" (essai dy1 : Armor_001_Head_B porte,
                   Armor_001_Head dans l'inventaire). */
                std::size_t len = strnlen(ctx.m_Names[s], sizeof(ctx.m_Names[s]));
                if (len > 2 && std::strcmp(ctx.m_Names[s] + len - 2, "_B") == 0)
                    len -= 2;
                for (int i = 0; i < n; i++) {
                    if (!armor[i].m_Equipped || std::strncmp(armor[i].m_Name, ctx.m_Names[s], len) != 0 || armor[i].m_Name[len] != '\0')
                        continue;
                    if (armor[i].m_Value >= 1 && armor[i].m_Value <= 15) {
                        char key[sizeof(ctx.m_Names[s])];
                        const int len = std::snprintf(key, sizeof(key), "%s.%02d", ctx.m_Names[s], armor[i].m_Value);
                        const std::uint32_t dyed = Crc32(key);
                        if (len > 0 && len < static_cast<int>(sizeof(key)) && coop::config::GearActorFor(dyed) != nullptr) {
                            ctx.m_Found[s] = dyed;
                            std::memcpy(ctx.m_Names[s], key, sizeof(key));
                        }
                    }
                    break;
                }
            }
        }

        bool changed = false;
        for (int s = 0; s < Slots; s++) {
            if (ctx.m_Found[s] == s_Worn[s]) {
                s_OffSince[s] = 0;
                continue;
            }
            if (ctx.m_Found[s] == 0) {
                /* Piece disparue : on attend qu'elle le reste (chargement de zone, teleportation). */
                if (s_OffSince[s] == 0)
                    s_OffSince[s] = s_LocalFrames;
                if (s_LocalFrames - s_OffSince[s] < OffSettle)
                    continue;
            }
            s_OffSince[s] = 0;
            s_Worn[s] = ctx.m_Found[s];
            g_Local[s].store(s_Worn[s]);
#if defined(COOP_TEST_SPAWN) && !defined(COOP_TEST_GEAR)
            /* Essai sans partenaire : le pantin de test porte l'armure du joueur local. */
            g_Remote[s].store(s_Worn[s]);
#endif
            changed = true;
        }
        if (changed && s_LocalLogs++ < 40)
            Logging.Log("[botw-coop] armure : portee %s (%08x) / %s (%08x) / %s (%08x)",
                s_Worn[0] ? ctx.m_Names[0] : "-", s_Worn[0], s_Worn[1] ? ctx.m_Names[1] : "-", s_Worn[1],
                s_Worn[2] ? ctx.m_Names[2] : "-", s_Worn[2]);
    }

    bool OnFramePuppet(int owner, std::uintptr_t puppet, const float mtx[12], const char* sequence, bool restart) {
        (void)puppet;
        if (owner < 0 || owner >= Owners)
            return false;
        auto& pieces = s_Pieces[owner];
        const std::uint64_t frames = ++s_Frames[owner];
        bool listed[Slots];
        RefreshListed(owner, listed);
        const float pos[3] = { mtx[3], mtx[7], mtx[11] };
        bool appeared = false;
        bool requestedThisFrame = false;

        for (int s = 0; s < Slots; s++) {
            Piece& p = pieces[s];
            if (p.m_Actor != 0 && !listed[s]) {
                Logging.Log("[botw-coop] armure du partenaire%s : piece %d (%s) detruite par le jeu, elle sera recreee", Tag(owner), s, p.m_Name);
                p.m_Actor = 0;
                p.m_State = PieceState::Idle;
            }

            /* Tete nue : le jeu pose alors sur Link la piece Armor_Default_Head (les cheveux), que SlotOf ecarte
               du releve local ; sans elle, le partenaire etait chauve (essai mk1). constexpr obligatoire : une
               variable static calculee au premier appel figeait le jeu (essais go2, ch1, ch2, ch4, NOTES 5.50). */
            static constexpr std::uint32_t DefaultHead = Crc32("Armor_Default_Head");
            std::uint32_t want = g_RemoteBySlot[owner][s].load();
            if (s == 0 && want == 0)
                want = DefaultHead;
            if (want != p.m_Crc) {
                if (p.m_Actor != 0) {
                    coop::game::DeleteActor(p.m_Actor);
                    Logging.Log("[botw-coop] armure du partenaire%s : piece %d (%s) retiree", Tag(owner), s, p.m_Name);
                }
                p = Piece {};
                p.m_Crc = want;
                p.m_Name = want != 0 ? coop::config::GearActorFor(want) : nullptr;
#if defined(COOP_TEST_REALARMOR) && defined(COOP_TEST_GEAR)
                /* Essai couleurs (NOTES 5.36) : la vraie piece du jeu au lieu de CoopGear_*. */
                {
                    static const char* const real[Slots] = { COOP_TEST_GEAR_SET };
                    if (want != 0)
                        p.m_Name = real[s];
                }
#endif
                p.m_State = p.m_Name != nullptr ? PieceState::Idle : PieceState::None;
                if (want != 0 && p.m_Name == nullptr && s_UnknownLogs++ < 10)
                    Logging.Log("[botw-coop] armure du partenaire%s : piece %d inconnue (%08x), non montree", Tag(owner), s, want);
            }

            switch (p.m_State) {
                case PieceState::None:
                case PieceState::GaveUp:
                    break;

                case PieceState::Idle:
                    /* Une creation par image au plus. */
                    if (requestedThisFrame)
                        break;
                    if (coop::game::RequestCreateActorAwake(p.m_Name, pos)) {
                        requestedThisFrame = true;
                        p.m_State = PieceState::Requested;
                        p.m_Since = frames;
                        std::memcpy(p.m_RequestPos, pos, sizeof(pos));
                        Logging.Log("[botw-coop] armure du partenaire%s : creation de \"%s\" demandee (piece %d)", Tag(owner), p.m_Name, s);
                    } else {
                        p.m_State = PieceState::GaveUp;
                        Logging.Log("[botw-coop] armure du partenaire%s : le jeu refuse de creer \"%s\"", Tag(owner), p.m_Name);
                    }
                    break;

                case PieceState::Requested: {
                    if ((frames - p.m_Since) % 5 != 0)
                        break;
                    std::uintptr_t actor = coop::game::FindActor(p.m_Name, p.m_RequestPos, 8.0f);
                    if (actor != 0 && HeldByAnotherPiece(actor, owner, s))
                        actor = 0;
                    if (actor != 0) {
                        p.m_Actor = actor;
                        p.m_State = PieceState::Alive;
                        appeared = true;
                        Logging.Log("[botw-coop] armure du partenaire%s : \"%s\" CREE apres %lu images (piece %d)", Tag(owner),
                            p.m_Name, frames - p.m_Since, s);
                    } else if (frames - p.m_Since > FindTimeout) {
                        p.m_Failures++;
                        p.m_State = p.m_Failures >= MaxFailures ? PieceState::GaveUp : PieceState::Failed;
                        p.m_Since = frames;
                        Logging.Log("[botw-coop] armure du partenaire%s : \"%s\" introuvable apres %lu images (echec %d/%d)", Tag(owner),
                            p.m_Name, FindTimeout, p.m_Failures, MaxFailures);
                    }
                    break;
                }

                case PieceState::Failed:
                    if (frames - p.m_Since > RetryAfter)
                        p.m_State = PieceState::Idle;
                    break;

                case PieceState::Alive:
                    coop::game::SetActorMtx(p.m_Actor, mtx);
                    break;
            }
        }

        /* Corps et pieces repartent ensemble : meme sequence lancee a la meme image. */
        if ((restart || appeared) && sequence != nullptr)
            for (int s = 0; s < Slots; s++)
                if (pieces[s].m_State == PieceState::Alive)
                    coop::game::PlayActorSequence(pieces[s].m_Actor, sequence);
        return appeared;
    }

    void RemoveAll(int owner, bool deleteActors) {
        if (owner < 0 || owner >= Owners)
            return;
        bool listed[Slots] = {};
        if (deleteActors)
            RefreshListed(owner, listed);
        for (int s = 0; s < Slots; s++) {
            Piece& p = s_Pieces[owner][s];
            if (p.m_Actor != 0 && deleteActors && listed[s])
                coop::game::DeleteActor(p.m_Actor);
            if (p.m_Actor != 0)
                Logging.Log("[botw-coop] armure du partenaire%s : piece %d (%s) %s", Tag(owner), s, p.m_Name,
                    deleteActors && listed[s] ? "retiree" : "oubliee");
            p = Piece {};
        }
    }

}
