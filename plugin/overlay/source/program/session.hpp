#pragma once

#include <atomic>
#include <cstdint>
#include <cstring>

#include "clock.hpp"
#include "game.hpp"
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
                m_Writer.m_Last.m_Track = ++m_Track;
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
        std::uint64_t     m_Track = 0;
        std::uint64_t     m_Received = 0;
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

    inline RemotePlayer g_Remote;

}
