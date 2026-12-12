// Verification a la compilation du decoupage des messages du bandeau (banner_split.hpp).
// aarch64-none-elf-g++ -std=gnu++20 -fsyntax-only tools/test_banner_split.cpp
#include "../plugin/overlay/source/program/banner_split.hpp"

using coop::notify::BannerChunk;
using coop::notify::CodePoints;
using coop::notify::NextBannerChunk;

namespace {
    constexpr int MaxChars = 46;  // notify.cpp

    constexpr int Len(const char* s) {
        int n = 0;
        while (s[n] != '\0')
            n++;
        return n;
    }

    constexpr bool Same(const char* s, int begin, int end, const char* expected) {
        const int n = Len(expected);
        if (end - begin != n)
            return false;
        for (int i = 0; i < n; i++)
            if (s[begin + i] != expected[i])
                return false;
        return true;
    }

    // Morceau k (0, 1, ...) de s egal a expected.
    constexpr bool Part(const char* s, int k, const char* expected) {
        const int len = Len(s);
        int start = 0;
        for (int i = 0; i < k; i++)
            start = NextBannerChunk(s, len, start, MaxChars).m_Next;
        const BannerChunk c = NextBannerChunk(s, len, start, MaxChars);
        return Same(s, start, c.m_End, expected);
    }

    constexpr int Parts(const char* s) {
        const int len = Len(s);
        int n = 0;
        for (int start = 0; start < len; n++)
            start = NextBannerChunk(s, len, start, MaxChars).m_Next;
        return n;
    }

    constexpr const char* Offer = "Offre de Brise : 1 × Corne de Bokoblin · L+R+A accepter, L+R+B refuser";
    constexpr const char* Pending = "1 × Corne de Bokoblin · pour Cèdre à la prochaine sauvegarde";
    constexpr const char* Short = "Destinataire : Cèdre (J3) · L+R+Y proposer";
    constexpr const char* Long = "Un message tres long sans aucun separateur qui depasse largement le bandeau";
}

static_assert(CodePoints(Offer, 0, Len(Offer)) == 70, "UTF-8 compte en caracteres");
static_assert(Parts(Offer) == 2);
static_assert(Part(Offer, 0, "Offre de Brise : 1 × Corne de Bokoblin"));
static_assert(Part(Offer, 1, "L+R+A accepter, L+R+B refuser"));
static_assert(Parts(Pending) == 2);
static_assert(Part(Pending, 1, "pour Cèdre à la prochaine sauvegarde"));
static_assert(Parts(Short) == 1 && Part(Short, 0, "Destinataire : Cèdre (J3) · L+R+Y proposer"),
              "un message court reste entier, separateur compris");
static_assert(Parts(Long) == 1, "segment seul trop long : un bandeau (tronque par le jeu)");
static_assert(Parts("") == 0);
