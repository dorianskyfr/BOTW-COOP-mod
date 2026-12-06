#pragma once

/*
 * Sauvegardes coop separees : tous les chemins « save:/X » du jeu sont rediriges vers
 * « save:/coop/X ». La premiere fois, les sauvegardes normales sont COPIEES dans save:/coop/
 * (lues seulement, jamais modifiees) ; ensuite tout ce que le jeu ecrit va dans la copie.
 *
 * Methode d'apres botw-coop (docs/reverse-engineering.md, « Save files ») : crochets sur les
 * fonctions nn::fs qui prennent un chemin. Noms mangles cherches dans la table des symboles du
 * SDK au demarrage. Un symbole manquant arrête le chargement du mod avant l'ouverture
 * des sauvegardes. Une erreur de copie bloque l'accès au stockage de la partie.
 *
 * Desactivation : build avec -DCOOP_NO_SEPARATE_SAVE (le fichier de reglages est lu trop tard :
 * le jeu ouvre ses sauvegardes avant).
 */
#include <cstdint>

namespace coop::saves {

    /* Pose les crochets (au demarrage, avant le code du jeu). */
    void Install();

    /* true si les chemins save:/ sont rediriges vers save:/coop/. */
    bool Active();

    /*
     * Evenements de sauvegarde pour le journal des transferts (docs/TRANSACTIONS_OBJETS.md). Un point est
     * « engage » quand game_data.sav d'un dossier coop a ete ouvert en ecriture, ecrit sans erreur et ferme,
     * puis que nn::fs::CommitSaveData("save") a rendu 0 (appel du jeu a main+0xe906f8, analyse 1.9.0).
     * Le retour seul de SavePouchToGameData ou un accuse reseau ne prouvent rien.
     */
    struct SaveEvents {
        std::uint32_t m_Committed;   /* points engages depuis le demarrage */
        int m_CommittedSlot;         /* dossier du dernier point engage, -1 si aucun */
        std::uint32_t m_Loaded;      /* points lus depuis le demarrage */
        int m_LoadedSlot;            /* dossier du dernier game_data.sav lu, -1 si aucun */
    };
    SaveEvents ReadEvents();

    /* Identite durable du profil coop (save:/coop/profile.id, 32 chiffres hexadecimaux), annoncee au relais
       par PROF ; nullptr tant qu'elle n'est pas lue ou si elle est illisible. */
    const char* ProfileId();

    /* Marqueur de transfert garde dans l'annexe de chaque point (coop_tx.txt) : 'D' debit, 'C' credit. */
    struct Marker {
        char m_Id[33];
        char m_Kind;
        char m_Name[48];  /* objet concerne (nom d'acteur), pour renvoyer l'intention apres un chargement */
    };

    /* Point charge (lecture de game_data.sav) ou engage (commit reussi), pour la reconciliation du relais
       (TXL / TXM / TXE, ou TXU si m_Known est faux : annexe absente ou illisible). */
    struct LoadReport {
        bool m_Known;
        std::uint64_t m_Revision;
        int m_Count;
        Marker m_Markers[512];  /* MaxMarkers de saves.cpp */
    };

    /* Ajoute un marqueur au prochain point (module des transferts, a venir). Faux si la liste est pleine.
       Le module ne doit modifier ni l'inventaire ni les marqueurs tant que SaveBusy() est vrai. */
    bool AddMarker(char kind, const char* id, const char* name);

    /* Retire un marqueur (don refuse par le relais avant tout depot). */
    void RemoveMarker(char kind, const char* id);

    /* Le marqueur est-il dans l'etat courant du jeu (dernier point charge + ajouts depuis) ? */
    bool HasMarker(char kind, const char* id);

    /* Le dernier point charge ou engage a-t-il une annexe lisible ? (faux : echanges suspendus au relais) */
    bool ProvenanceKnown();

    /* Vrai de la demande de sauvegarde (main+0x1152054 / +0x11520d4) jusqu'au commit ou a l'echec : les
       marqueurs de l'annexe sont figes a la demande. */
    bool SaveBusy();

    /* Copie le dernier rapport s'il n'a pas encore ete envoye (fil reseau). */
    bool TakeLoadReport(LoadReport& out);

    /* Demande de renvoyer le dernier rapport connu (nouvelle entree dans une session). */
    void ResendLoadReport();

}
