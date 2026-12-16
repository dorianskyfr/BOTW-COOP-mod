#pragma once

#include <atomic>
#include <cstdint>
#include <cstring>

#include "clock.hpp"
#include "game.hpp"
#include "remote_slots.hpp"
#include "seqvalue.hpp"
#include "spatial_scope.hpp"

/*
 * Etat de la session cooperative, partage entre le fil reseau (qui ecrit les
 * echantillons recus) et le fil du jeu (qui les lit pour placer l'acteur
 * distant). Pour l'instant : un seul joueur distant.
 *
 * Un echantillon = la matrice 3x4 de l'acteur du joueur distant (rotation +
 * translation, 12 floats dans l'ordre de sead::Matrix34f) et l'instant local de
 * reception. On garde les deux derniers pour interpoler.
 */
namespace coop::session {

    struct Sample {
        float         m_Mtx[12] = { 1, 0, 0, 0,  0, 1, 0, 0,  0, 0, 1, 0 };
        std::uint64_t m_TimeMs  = 0;
        std::uint64_t m_Track   = 0; /* change avec le joueur, la scene ou la liaison */
    };

    class RemotePlayer {
    public:
        /* Fil reseau (seul ecrivain). */
        void Push(int id, const float mtx[12], const char (&stage)[64], std::uint64_t nowMs) {
            if (id != m_Writer.m_Id || std::strcmp(stage, m_Writer.m_Stage) != 0
                || nowMs - m_Writer.m_Last.m_TimeMs >= PoseLifetimeMs) {
                m_Writer = {};
                m_Writer.m_Id = id;
                std::memcpy(m_Writer.m_Stage, stage, sizeof(stage));
                /* Compteur commun a toutes les places : une piste designe un seul joueur et une seule visite. */
                m_Writer.m_Last.m_Track = ++s_NextTrack;
            }

            m_Writer.m_Prev = m_Writer.m_Last;
            std::memcpy(m_Writer.m_Last.m_Mtx, mtx, sizeof(m_Writer.m_Last.m_Mtx));
            m_Writer.m_Last.m_TimeMs = nowMs;
            m_Writer.m_Updates++;
            m_Shared.Store(m_Writer);
            m_Id.store(id, std::memory_order_release);
            m_Received++;
        }

        void SetInactive() {
            m_Writer = {};
            m_Shared.Store(m_Writer);
            m_Id.store(0, std::memory_order_release);
        }

        /* Seulement des positions fraiches dans la scene locale. Les canaux non spatiaux
           utilisent IsActive(), qui indique la presence du partenaire dans la session. */
        bool Snapshot(Sample& prev, Sample& last, std::uint64_t& updates) const {
            char stage[64];
            return coop::game::ReadStageKey(stage) && SnapshotInStage(stage, prev, last, updates);
        }

        SpatialScope ScopeInStage(const coop::game::LoadedStage& stage) const {
            Sample prev, last;
            std::uint64_t updates = 0;
            if (stage.m_Revision == 0 || !SnapshotInStage(stage.m_Key, prev, last, updates))
                return {};
            return { stage.m_Revision, last.m_Track };
        }

    private:
        bool SnapshotInStage(const char (&stage)[64], Sample& prev, Sample& last, std::uint64_t& updates) const {
            if (stage[0] == '\0')
                return false;
            State state;
            for (int attempt = 0; attempt < 8; attempt++) {
                if (!m_Shared.TryLoad(state))
                    continue;
                if (state.m_Id == 0 || std::strcmp(stage, state.m_Stage) != 0
                    || coop::clock::NowMs() - state.m_Last.m_TimeMs >= PoseLifetimeMs)
                    return false;
                prev = state.m_Prev;
                last = state.m_Last;
                updates = state.m_Updates;
                return true;
            }
            return false;
        }

    public:
        /* Scene du partenaire si sa position est fraiche, quelle que soit la scene locale. */
        bool Stage(char (&out)[64]) const {
            State state;
            for (int attempt = 0; attempt < 8; attempt++) {
                if (!m_Shared.TryLoad(state))
                    continue;
                if (state.m_Id == 0 || coop::clock::NowMs() - state.m_Last.m_TimeMs >= PoseLifetimeMs)
                    return false;
                std::memcpy(out, state.m_Stage, sizeof(out));
                out[sizeof(out) - 1] = '\0';
                return out[0] != '\0';
            }
            return false;
        }

        bool IsActive() const { return Id() != 0; }
        int Id() const { return m_Id.load(std::memory_order_acquire); }
        /* Compteur de diagnostic du fil reseau. */
        std::uint64_t Updates() const { return m_Received; }
        /* Dernier echantillon ecrit : fil reseau (l'ecrivain) seulement. */
        const Sample& LastUnsafe() const { return m_Writer.m_Last; }

    private:
        static constexpr std::uint64_t PoseLifetimeMs = 3000;

        struct State {
            Sample        m_Prev;
            Sample        m_Last;
            std::uint64_t m_Updates = 0;
            char          m_Stage[64] = {};
            int           m_Id = 0;
        };
        State             m_Writer;   /* copie de travail du fil reseau */
        SeqValue<State>   m_Shared;   /* copie publiee aux autres fils */
        std::atomic<int>  m_Id { 0 };
        std::uint64_t     m_Received = 0;
        static inline std::uint64_t s_NextTrack = 0; /* fil reseau seulement (seul ecrivain de Push) */
    };

    /*
     * Etat du monde annonce par le joueur distant (message TIME). Ecrit par le fil
     * reseau, lu par le fil du jeu ; simples valeurs, une lecture a cheval sur deux
     * mises a jour est sans consequence (on revérifie a la seconde suivante).
     */
    struct RemoteWorld {
        std::atomic<std::uint64_t> m_Updates { 0 };
        std::atomic<int>           m_FromId { 0 };
        std::atomic<float>         m_Time { 0.0f };
        std::atomic<int>           m_NumberOfDays { 0 };
        std::atomic<int>           m_Weather { -1 };
        std::atomic<float>         m_BloodMoonTimer { -1.0f };  /* -1 = non annonce */
        std::atomic<int>           m_Climate { -1 };            /* climat du joueur de reference de la meteo, -1 = inconnu */
    };

    inline RemoteWorld g_RemoteWorld;

#ifdef COOP_REMOTE_PAD
    /*
     * OUTIL DE TEST (-DCOOP_REMOTE_PAD) : manette pilotee par le reseau. Le pilote
     * (tools/pilot.py) envoie des messages PAD ; le fil reseau les range ici et les
     * hooks manette lisent un instantane coherent de la derniere commande.
     */
    struct RemotePadCommand {
        std::uint64_t buttons = 0;
        int x = 0;
        int y = 0;
        std::uint64_t until = 0;
        std::uint64_t sequence = 0;
        std::uint64_t receivedUs = 0;
    };

    class RemotePad {
    public:
        void Write(std::uint64_t buttons, int x, int y, std::uint64_t until, std::uint64_t receivedUs) {
            m_Sequence.fetch_add(1);  // impaire : mise à jour en cours (un seul écrivain)
            m_Buttons.store(buttons);
            m_StickLX.store(x);
            m_StickLY.store(y);
            m_UntilMs.store(until);
            m_ReceivedUs.store(receivedUs);
            m_Sequence.fetch_add(1);
        }

        void Read(RemotePadCommand& last) const {
            const auto sequence = m_Sequence.load();
            if (sequence == last.sequence || (sequence & 1) != 0)
                return;
            const RemotePadCommand next{m_Buttons.load(), m_StickLX.load(), m_StickLY.load(),
                m_UntilMs.load(), sequence, m_ReceivedUs.load()};
            if (m_Sequence.load() == sequence)
                last = next;
        }

    private:
        std::atomic<std::uint64_t> m_Buttons { 0 };
        std::atomic<int>           m_StickLX { 0 };
        std::atomic<int>           m_StickLY { 0 };
        std::atomic<std::uint64_t> m_UntilMs { 0 };
        std::atomic<std::uint64_t> m_ReceivedUs { 0 };
        std::atomic<std::uint64_t> m_Sequence { 0 };
    };

    inline RemotePad g_RemotePad;
#endif

    /* Identifiant attribue par le relais (0 tant que non connecte). */
    inline int g_LocalId = 0;

    /*
     * Partenaires distants, un par place de g_Slots (remote_slots.hpp). La place 0 est le
     * partenaire principal, g_Remote, lu par les systemes encore prevus pour un seul partenaire :
     * a deux joueurs, c'est le seul utilise et le comportement est celui d'avant.
     */
    inline RemotePlayer g_Remotes[MaxRemotePlayers];
    inline RemotePlayer& g_Remote = g_Remotes[0];
    inline RemoteSlots g_Slots;

    /* Place ou un partenaire publie sa position (son identifiant y est actif), -1 sinon. Un partenaire promu n'a
       plus de place jusqu'a sa position suivante en place 0 : ses evenements de cet instant sont ecartes. */
    inline int ActiveSlotOf(int id) {
        if (id <= 0)
            return -1;
        for (int k = 0; k < MaxRemotePlayers; k++)
            if (g_Remotes[k].Id() == id)
                return k;
        return -1;
    }

    /* Visite en cours du partenaire id dans la carte chargee ({} s'il est absent, ailleurs ou sans nouvelles). */
    inline SpatialScope ScopeOfPeer(int id, const coop::game::LoadedStage& stage) {
        const int slot = ActiveSlotOf(id);
        return slot < 0 ? SpatialScope {} : g_Remotes[slot].ScopeInStage(stage);
    }

    /* Un evenement recu (portee de son emetteur) vaut encore : son emetteur est toujours ici, dans la meme visite.
       Les pistes sont uniques entre les places : une portee ne peut correspondre qu'a son emetteur. */
    inline bool ScopeIsLive(const SpatialScope& scope, const coop::game::LoadedStage& stage) {
        if (scope.m_PeerTrack == 0 || scope.m_StageRevision != stage.m_Revision)
            return false;
        for (const RemotePlayer& remote : g_Remotes)
            if (scope.Matches(remote.ScopeInStage(stage)))
                return true;
        return false;
    }

    /* Portee d'envoi : la carte chargee et les partenaires presents (MixTracks). Un message prepare pendant une
       visite n'est pas envoye apres l'arrivee, le depart ou le rechargement d'un partenaire. A deux joueurs,
       identique a g_Remote.ScopeInStage(stage). */
    inline SpatialScope PresenceScope(const coop::game::LoadedStage& stage) {
        std::uint64_t tracks[MaxRemotePlayers] = {};
        for (int k = 0; k < MaxRemotePlayers; k++)
            tracks[k] = g_Remotes[k].ScopeInStage(stage).m_PeerTrack;
        const std::uint64_t mix = MixTracks(tracks);
        return mix == 0 ? SpatialScope {} : SpatialScope { stage.m_Revision, mix };
    }

    /* Plus petit identifiant des joueurs presents dans la carte chargee, nous compris (0 si nous n'en avons pas).
       Sert d'autorite quand un seul joueur doit annoncer (roues, minuteries). */
    inline int LowestPresentId(const coop::game::LoadedStage& stage) {
        int lowest = g_LocalId;
        for (const RemotePlayer& remote : g_Remotes) {
            const int id = remote.Id();
            if (id > 0 && (lowest <= 0 || id < lowest) && remote.ScopeInStage(stage).m_PeerTrack != 0)
                lowest = id;
        }
        return lowest;
    }

    /* Au moins un partenaire present dans la carte chargee. */
    inline bool AnyPeerIn(const coop::game::LoadedStage& stage) {
        return PresenceScope(stage).m_PeerTrack != 0;
    }

}
