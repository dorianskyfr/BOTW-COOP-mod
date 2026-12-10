#pragma once

/*
 * Objet partage au sol ramasse au meme moment par plusieurs joueurs (weapons.cpp, NOTES 5.95).
 *
 * A deux, la regle etait : celui qui a lache l'objet le garde, l'autre retire son exemplaire. A trois ou quatre,
 * deux joueurs qui n'ont pas lache l'objet peuvent ramasser chacun leur copie : avec l'ancienne regle, tous deux
 * retiraient la leur et l'objet disparaissait. Regle generale : celui qui a lache l'objet garde le sien ; sinon le
 * plus petit numero de joueur garde le sien. Chaque ramasseur la deduit seul des annonces GPCK qu'il recoit, sans
 * echange supplementaire. Verifie a la compilation (tools/test_drop_rules.cpp).
 */

namespace coop::weapons {

    /* `local` et `from` ont tous deux ramasse l'objet lache par `owner` : `local` garde-t-il son exemplaire ? */
    constexpr bool KeepsDuplicate(int local, int owner, int from) {
        if (local == owner)
            return true;
        if (from == owner)
            return false;
        return local < from;
    }

    /* Butin d'un ennemi mort a la fois chez `local` et chez `from` (annonce LIFE avant > 0, apres 0) : `local`
       cede-t-il le sien (retire ici, remplace par les copies de l'autre) ? Le plus petit numero garde. */
    constexpr bool YieldsLoot(int local, int from) {
        return local > 0 && from > 0 && from != local && from < local;
    }

}
