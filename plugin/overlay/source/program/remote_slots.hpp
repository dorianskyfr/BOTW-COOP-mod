#pragma once

#include <atomic>

/*
 * Places des partenaires distants (sessions de 2 a 4 joueurs : jusqu'a trois partenaires).
 *
 * Chaque partenaire recoit une place a son premier message de position et la garde jusqu'a
 * son depart (BYE) ou la fin de la liaison. La place 0 est le partenaire principal : c'est
 * celle que lisent les systemes encore prevus pour un seul partenaire (coop::session::g_Remote).
 * A deux joueurs, seule la place 0 sert : le comportement historique est inchange.
 *
 * Quand le partenaire principal part, le partenaire de la plus petite autre place occupee est
 * promu a la place 0 (son ancienne place se libere) : les systemes a partenaire unique
 * continuent avec lui au lieu de rester sans partenaire.
 *
 * Ecrivain unique : le fil reseau. Dans le module, chaque case est un std::atomic<int> : les
 * lectures d'autres fils (HUD, journal) sont atomiques. La logique, independante du type de
 * case, est evaluee a la compilation par tools/test_remote_slots.cpp avec des int ordinaires.
 */
namespace coop::session {

    inline constexpr int MaxRemotePlayers = 3;

    template <typename Cell>
    class BasicRemoteSlots {
    public:
        /* Place du joueur, ou -1. */
        constexpr int Find(int id) const {
            if (id <= 0)
                return -1;
            for (int s = 0; s < MaxRemotePlayers; s++)
                if (static_cast<int>(m_Owner[s]) == id)
                    return s;
            return -1;
        }

        /* Place du joueur, attribuee a son premier message (la plus petite libre) ; -1 si aucune. */
        constexpr int Claim(int id) {
            if (id <= 0)
                return -1;
            if (const int s = Find(id); s >= 0)
                return s;
            for (int s = 0; s < MaxRemotePlayers; s++) {
                if (static_cast<int>(m_Owner[s]) == 0) {
                    m_Owner[s] = id;
                    return s;
                }
            }
            return -1;
        }

        /* Depart du joueur. Renvoie sa place (-1 s'il n'en avait pas). Si c'etait la place 0 et
           qu'un autre partenaire reste, il y est promu : promotedFrom recoit son ancienne place
           (sinon -1). */
        constexpr int Release(int id, int& promotedFrom) {
            promotedFrom = -1;
            const int s = Find(id);
            if (s < 0)
                return -1;
            m_Owner[s] = 0;
            if (s == 0) {
                for (int k = 1; k < MaxRemotePlayers; k++) {
                    const int other = static_cast<int>(m_Owner[k]);
                    if (other != 0) {
                        m_Owner[0] = other;
                        m_Owner[k] = 0;
                        promotedFrom = k;
                        break;
                    }
                }
            }
            return s;
        }

        constexpr int Owner(int s) const {
            return s >= 0 && s < MaxRemotePlayers ? static_cast<int>(m_Owner[s]) : 0;
        }

        constexpr int Count() const {
            int n = 0;
            for (int s = 0; s < MaxRemotePlayers; s++)
                n += static_cast<int>(m_Owner[s]) != 0;
            return n;
        }

        constexpr void Clear() {
            for (auto& o : m_Owner)
                o = 0;
        }

    private:
        Cell m_Owner[MaxRemotePlayers] {};
    };

    using RemoteSlots = BasicRemoteSlots<std::atomic<int>>;

}
