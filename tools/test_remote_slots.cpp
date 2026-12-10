// Places des partenaires distants (2 a 4 joueurs). Verification a la compilation, comme les autres
// tools/test_*.cpp :
//   aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_remote_slots.cpp
#include "../plugin/overlay/source/program/remote_slots.hpp"

namespace {

    using coop::session::MaxRemotePlayers;
    using Slots = coop::session::BasicRemoteSlots<int>;

    static_assert(MaxRemotePlayers == 3, "quatre joueurs au plus : trois partenaires distants");

    // Deux joueurs : le partenaire prend toujours la place 0, comme l'ancien g_Remote.
    constexpr bool DeuxJoueurs() {
        Slots s;
        int promoted = -2;
        if (s.Claim(2) != 0 || s.Claim(2) != 0 || s.Count() != 1)
            return false;
        if (s.Release(2, promoted) != 0 || promoted != -1 || s.Count() != 0)
            return false;
        return s.Claim(2) == 0;
    }
    static_assert(DeuxJoueurs(), "2 joueurs : place 0 stable, depart sans promotion, retour en place 0");

    // Quatre joueurs vus de J1 : partenaires 3, 2, 4 dans l'ordre d'arrivee.
    constexpr Slots Complet() {
        Slots s;
        s.Claim(3);
        s.Claim(2);
        s.Claim(4);
        return s;
    }
    static_assert(Complet().Owner(0) == 3 && Complet().Owner(1) == 2 && Complet().Owner(2) == 4,
                  "4 joueurs : places dans l'ordre d'arrivee");
    static_assert([] { Slots s = Complet(); return s.Claim(5) == -1 && s.Find(5) == -1 && s.Count() == 3; }(),
                  "4 joueurs : un cinquieme n'obtient aucune place");
    static_assert([] { Slots s; return s.Claim(0) == -1 && s.Claim(-1) == -1 && s.Count() == 0; }(),
                  "identifiants invalides refuses");
    static_assert([] { Slots s = Complet(); return s.Claim(4) == 2 && s.Count() == 3; }(),
                  "message repete : meme place");

    constexpr bool DepartSecondaire() {
        Slots s = Complet();
        int promoted = -2;
        return s.Release(2, promoted) == 1 && promoted == -1 && s.Owner(0) == 3 && s.Owner(1) == 0 &&
               s.Owner(2) == 4 && s.Claim(6) == 1;
    }
    static_assert(DepartSecondaire(), "depart d'un secondaire : les autres gardent leur place, le suivant reprend la sienne");

    constexpr bool DepartPrincipal() {
        Slots s = Complet();
        int promoted = -2;
        return s.Release(3, promoted) == 0 && promoted == 1 && s.Owner(0) == 2 && s.Owner(1) == 0 &&
               s.Owner(2) == 4 && s.Find(2) == 0 && s.Find(4) == 2 && s.Find(3) == -1;
    }
    static_assert(DepartPrincipal(), "depart du principal : la plus petite autre place est promue en place 0");

    constexpr bool PromotionDepuisPlace2() {
        Slots s = Complet();
        int promoted = -2;
        s.Release(2, promoted);
        return s.Release(3, promoted) == 0 && promoted == 2 && s.Owner(0) == 4 && s.Count() == 1;
    }
    static_assert(PromotionDepuisPlace2(), "3 joueurs restants -> 2 : le dernier partenaire devient principal");

    static_assert([] { Slots s = Complet(); int p = -2; return s.Release(9, p) == -1 && p == -1 && s.Count() == 3; }(),
                  "depart inconnu sans effet");
    static_assert([] { Slots s = Complet(); s.Clear(); return s.Count() == 0 && s.Claim(4) == 0; }(),
                  "fin de liaison : toutes les places liberees");
    static_assert([] { Slots s; return s.Owner(-1) == 0 && s.Owner(MaxRemotePlayers) == 0; }(),
                  "place hors bornes : aucun proprietaire");

}

// Le module instancie la meme logique avec des cases atomiques.
void InstancierRemoteSlots() {
    coop::session::RemoteSlots s;
    int promoted = 0;
    s.Claim(2);
    s.Release(2, promoted);
    s.Clear();
}
