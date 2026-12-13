# Matrice de validation

Rotations différées, 13 décembre · production v8 compilée. Aucun nouveau critère en jeu. Les tests de relais utilisent des clients simulés.

État au 2026-12-12. Cette page résume ; les preuves sont dans `NOTES.md`, `PROGRESS.md` et `docs/evidence/`. Elle ne remplace pas un essai.

Niveaux, du plus faible au plus fort :

- **I** implémenté ;
- **C** compilé ;
- **A** testé automatiquement (essais unitaires, relais, `static_assert`) ;
- **S** essayé en jeu avec un partenaire simulé (`fake_partners.py`) ;
- **E** vérifié en jeu sur un même PC (Eden 0.2.1, plusieurs instances, souvent avec les outils d'essai `tp` et `weaken`) ;
- **M** vérifié à la manette ou à la main, sans outil d'essai ;
- **L** vérifié entre deux PC en LAN ;
- **V** vérifié par VPN.

« — » : pas fait. Aucune ligne n'est à L ou V aujourd'hui : les essais entre plusieurs PC sont réservés à l'utilisateur.

## Contrôles automatiques (relancés le 2026-12-12)

| Branche | Tests Python (`unittest`) | Essais du relais (`test_relay.py`) | Contrôles C++ (`tools/test_*.cpp`, compilation) |
| --- | --- | --- | --- |
| `main` (v1.0, protocole 7) | 154 OK | 295 / 295 | 9 / 9 |
| `feature/multiplayer-4` (v1.1 alpha, protocole 8) | 160 OK | 356 / 356 | 15 / 15 |

## Plateformes

| Émulateur | `main` | `feature/multiplayer-4` | Remarque |
| --- | --- | --- | --- |
| Eden 0.2.1, même PC | E (2 instances) | E (3 instances) + S (4e joueur) | Une 4e instance Eden ne tient pas en mémoire sur le PC d'essai (≈ 6,5 Go par instance). |
| Ryujinx 1.3.3, même PC | E avant la RC5. RC5 : connexion et identités seulement | — | Avec la RC5, le chargement jusqu'au monde jouable sous Ryujinx reste à confirmer. |
| Deux PC (LAN) | — | — | Essai prévu par l'utilisateur. |
| VPN | — | — | Essai prévu par l'utilisateur. |

## Fonctions

| Fonction | `main` | `mp4` | Preuve | Reste à faire |
| --- | --- | --- | --- | --- |
| Partenaire affiché (Link animé, armure, armes) | E | E (3 pantins) | README, captures du 2026-11-13 ; NOTES mp4 « Trois instances réelles » | — |
| Ennemis : vie, position, animations | E | E (protocole 8, coups simultanés) | NOTES 6.x ; `2026-12-10_mp4-combat-reel-deux-instances_eden.log` | Coups réels simultanés de deux joueurs à la manette |
| Combat à 3 joueurs | — | E (3 Eden sur un Bokoblin) | `2026-12-10_mp4-trois-instances-reelles_eden.log` | Combat à 4 avec 4 jeux réels (impossible sur ce PC) |
| Sauvetage par le partenaire | E | E (2 réels + 2 simulés, puis 3 réels) | `2026-12-10_mp4-sauvetage-quatre-joueurs_eden.log` | Panneau « Réanimé » des places 1 et 2 : compilé, pas vu |
| Drapeaux partagés / individuels (liste blanche) | A + E | A + E | `tools/test_sync_rules.py` (dont `StaleWhitelist`) ; NOTES « Audit des 811 drapeaux » | Téléchargement individuel de la carte de Ruta à refaire (voir audit) |
| Butin partagé (`loot_share`) | — (branche mp4 seulement) | E | NOTES mp4 « Butin partagé », essais r3 à r8, lc1, lc2 | Arrêts d'Eden à 3 instances : 2 sur 7 essais, aucun le 12-12, cause inconnue |
| Ramassage simultané de la même copie | — | A + E (2 et 3 joueurs) | `tools/test_drop_rules.cpp` ; `2026-12-12_mp4-ramassage-simultane_eden.log` | Inventaire plein ; coupure pendant un ramassage fait à la main (essai d1 non concluant) |
| Échanges d'objets (journal SQLite) | A + E (2 joueurs, `--ledger`) | A + E (adressés à J2 ou J3, pseudonymes) | NOTES mp4 « Destinataire des échanges », « Nom du donneur » | Échanges croisés entre 3 et 4 vrais joueurs ; déconnexion en cours d'échange |
| Bandeau des messages (découpe des messages longs) | A + E | A + E | `tools/test_banner_split.cpp` ; captures `2026-12-12_*bandeau-offre-decoupe_eden.png` | — |
| Reconnexion automatique au relais | E | E | `2026-12-12_mp4-coupure-relais-ramassage_eden.log` | Après un redémarrage complet du relais, les numéros de joueur sont réattribués dans l'ordre de reconnexion (limite connue) |
| Cinématiques partagées | E | — | README | Pas essayé à 3 ou 4 joueurs |
| Dialogues (mode spectateur, panneau Windows) | E (expérimental) | — | README | Sous-pages et choix non développés ; pas essayé à 3 ou 4 |
| Audio | voir `docs/AUDIT_AUDIO.md` | — | `docs/AUDIT_AUDIO.md` | Pas de nouvel essai le 12-12 |
| Chat textuel | — (aucun chat dans le projet) | — | `docs/HUD_PARTENAIRE.md` (recherche du 12-12) | Rien n'a été créé |
| Sanctuaires (objets mobiles, fin partagée) | E | — | README, NOTES 6.23, `docs/AUDIT_SANCTUAIRES.md` | Pas essayé à 3 ou 4 |
| Inclinaison des Créatures divines | E (4 Créatures, journaux ; images pour Medoh et Ruta) | — | README | — |
| Vah Ruta, parcours complet | E jusqu'au 2e terminal ; trompe et grille à E | — | NOTES « Ruta » ; `docs/RUTA_VALIDATION_MANUELLE.md` | 3e terminal (pilotage), 4e et 5e terminaux, Fléau de l'Eau, Grâce de Mipha, libération, sauvegarde et rechargement |
| Vah Medoh, Rudania, Naboris, parcours complet | — | — | README (rotation seulement) | Tout le parcours |
| Fléaux dans les Créatures | E par outil d'essai seulement | — | NOTES 6.19 | Vrai combat |
| Boss du château (Vent, Eau, Feu) | M (points préparés) | — | README, `docs/FIN_DU_JEU.md` | Foudre : phase des piliers atteinte, pas vaincue |
| Ganon | M (à deux, chaque joueur son dernier coup) | — | `docs/FIN_DU_JEU.md` | Bête du Fléau, générique, reprise depuis les sauvegardes étoilées |
| Sauvegardes coop séparées, sauvegardes solo intactes | E (lanceur RC5) | E (profils de test) | `2026-12-09_rc5-archive-local.log` | — |

## Pour une RC6 (`main`) et une alpha 1.1 (`mp4`)

- RC6 : les corrections compatibles du 12-12 sont sur `main` (bandeau découpé, garde des drapeaux, outils `trunk` et `at`). Il manque les essais LAN et VPN de l'utilisateur, et Ruta jusqu'à la libération.
- Alpha 1.1 : butin partagé actif par défaut, `loot_share=0` comme recours. Il manque les échanges croisés à plusieurs vrais joueurs et les essais LAN et VPN.
