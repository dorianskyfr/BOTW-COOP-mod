#pragma once

/*
 * Decoupage d'un message pour le bandeau d'information du jeu (notify.cpp). Le bandeau n'affiche que
 * MaxChars caracteres pendant 2 s : « Offre de Brise : 1 × Corne de Bokoblin · L+R+A accepter, L+R+B
 * refuser » (70 caracteres) perdait ses commandes (essai x1 du 2026-12-12). Un message trop long est donc
 * coupe aux separateurs « · » en bandeaux successifs, chacun aussi long que possible. Un segment seul trop
 * long reste entier (le bandeau le tronque, comme avant). Verifie par tools/test_banner_split.cpp.
 */
namespace coop::notify {

    /* Nombre de caracteres (points de code UTF-8) de s[begin, end). */
    constexpr int CodePoints(const char* s, int begin, int end) {
        int n = 0;
        for (int i = begin; i < end; i++)
            if ((static_cast<unsigned char>(s[i]) & 0xC0) != 0x80)
                n++;
        return n;
    }

    /* Separateur « · » (espace, U+00B7 en UTF-8, espace) en s[i]. */
    constexpr bool SeparatorAt(const char* s, int len, int i) {
        return i + 4 <= len && s[i] == ' ' && static_cast<unsigned char>(s[i + 1]) == 0xC2 &&
            static_cast<unsigned char>(s[i + 2]) == 0xB7 && s[i + 3] == ' ';
    }

    struct BannerChunk {
        int m_End;   /* fin (exclue) du morceau qui commence au debut demande */
        int m_Next;  /* debut du morceau suivant (len a la fin) */
    };

    constexpr BannerChunk NextBannerChunk(const char* s, int len, int start, int maxChars) {
        int best = -1;
        for (int i = start; i <= len; i++) {
            if (i < len && !SeparatorAt(s, len, i))
                continue;
            if (CodePoints(s, start, i) > maxChars)
                break;
            best = i;
        }
        if (best < 0) {
            best = start;
            while (best < len && !SeparatorAt(s, len, best))
                best++;
        }
        return { best, best < len ? best + 4 : len };
    }

}
