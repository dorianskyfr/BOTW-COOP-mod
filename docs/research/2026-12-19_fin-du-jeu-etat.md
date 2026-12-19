> Rapport d'un sous-agent (OpenRouter Nemotron, lecture seule), relu le 2026-12-19. Il résume les fichiers cités ; les priorités sont une proposition, non une validation.

# État de la fin de l'histoire en coop (BOTW mod)

## Validé (preuve citée)

- **Rudania canon 1 J1 seul** : `Fire_Relic_Battle1stAttack = 1` dans sauvegarde manuelle (PROGRESS.md:28, evidence/2026-12-13_rudania-canon1-j1_eden.log)
- **Rudania moblins pont** : chaque joueur les bat, puis J2 seul après rechargement (PROGRESS.md:32, evidence/2026-12-13_rudania-moblins-pont_eden.log)
- **Rudania pont abaissé** : chaque joueur abaisse le pont via canon Yunobo (PROGRESS.md:30, evidence/2026-12-13_rudania-pont-abaisse_eden.log)
- **Medoh libération + Rafale** : J1 puis J2 activation finale, vu scène Revali, reçu Rafale ; après arrêt/redémarrage des deux Eden, Rafale fonctionne chez J2 (PROGRESS.md:46, evidence/2026-12-13_medoh-liberation-rafale-rechargement_eden.log)
- **Medoh 5 terminaux** : J1 (B,D,E) et J2 (C,A) activés, compteurs à 0 après rechargement (PROGRESS.md:48, evidence/2026-12-12_medoh-cinq-terminaux_eden.log)
- **Rencontre Bête production** : deux modules de production négocient `CAP BEAST 1` et ouvrent même tentative à 8 PV (PROGRESS.md:118, evidence/2026-12-09_bete-rencontre-production_eden.log)
- **Ganon 4/5 critères** : dégâts communs, transition, derniers coups, passage en plaine (MATRICE_VALIDATION.md:36, evidence/2026-12-08_ganon14-victoire_eden.log)
- **Bête œil 09 tir réel** : J1 touche 09 à 21,5 m ; relais partage 09 ; J2 applique `DamageNN` 147 ms après ; masque passe à `00023dff`, vie à 7 PV (FIN_DU_JEU.md:19, evidence/2026-12-09_bete-oeil09-tir-reel_eden.log)
- **Point de test bete-ciblage-direct** validé en jeu : Bête à 8 PV, rencontre commune ouverte, yeux à activer (CHECKPOINTS.md:93, evidence/2026-12-08_bete-reprise-directe_eden.log)
- **Point de test bete-poste-ouest** validé en jeu : deux instances rejoignent même tentative (CHECKPOINTS.md:107, evidence/2026-12-09_bete-poste-ouest_j2.png)
- **3271 fichiers caption.sav** : `GameClear` à 0, offset 0x0C, contrôle emprise sur paires u32 little-endian (FIN_DU_JEU.md:31)
- **Dernier coup Ganon individuel** : J2 porte dernier coup, J1 garde 1 PV jusqu'à sa propre flèche (MATRICE_VALIDATION.md:36, evidence/2026-12-08_ganon14-victoire_eden.log)

## Implémenté mais non validé

- **Bête PV cohérents en production** / changement de phase / derniers tirs individuels (MATRICE_VALIDATION.md:37)
- **Ganon 5/5 critères** : "Enchaîner à deux après les Fléaux restants sans point préparé" (MATRICE_VALIDATION.md:36)
- **Fléaux restants tous vaincus** : Vent, Feu, Foudre non tous validés en coop (MATRICE_VALIDATION.md:34)
- **Inclinaison partagée résolvant une salle Medoh** non essayée (MATRICE_VALIDATION.md:31)
- **Rafale absente chez J2 avant rechargement** (MATRICE_VALIDATION.md:31)
- **Scellement complet + générique + 2 étoiles** non atteint (FIN_DU_JEU.md:27)
- **Partage d'animations Ganon phase 2 laser** non vérifié (MATRICE_VALIDATION.md:57)
- **Last_Boss* flags non partagés** : chaque monde garde sa fin (MATRICE_VALIDATION.md:46)
- **Bête pas dans liste ennemis quête** : absente de `flags::IsQuestLocalEnemy`, passait par partage générique (NOTES.md:1619, flags.cpp:1218-1220)

## Manquant, par priorité

| Priorité | Problème | Fichier probable | Critère de réussite |
|---|---|---|---|
| **1** | Ganon vaincu à deux sans point préparé → transition plaine + arc de lumière | `encounters.cpp`, `game.cpp` | J1 et J2 voient tous deux la mort de Ganon, la plaine, l'arc de lumière et le scellement dans chaque partie |
| **2** | Bête du Fléau vaincue à deux | `anim_state.cpp`, `encounters.cpp` | Les 19 WeakPoint00-16 retirent vie à 0, cinématique Bête déclenchée, les deux joueurs voient la séquence |
| **3** | Flag `LastBossGanonBeastGenerateFlag` partagé (0→1) | `flags.cpp` | Les deux instances lisent le même état du flag après encounter commune |
| **4** | Scènes `Demo145_0` → `Demo149_1` / `Demo139_0` partagées | `cutscene_rules.hpp:16-18` | Les deux joueurs voient la même séquence de mort/générique sans intervention sur PV |
| **5** | Deux sauvegardes étoilées (GameClear=1) | `saves.cpp:44`, `caption.sav` | `GameClear` (`10b14096`) à 1 dans les deux `caption.sav` après victoire |
| **6** | Partage d'animations Ganon phase 2 laser | `encounters.cpp:291-326` | Les deux joueurs renvoient le laser avec succès, `Down_Start` partagé par relais |
| **7** | Inclinaison partagée résolvant salle Medoh | `ruta_telemetry.cpp:189-191` | J2 lève trompe → grille s'ouvre naturellement aussi chez J1 sans aide |
| **8** | Concurrence à plusieurs sur points faibles Bête | `anim_state.cpp:293-314` | Deux joueurs touchent des WeakPoints différents, masques restent cohérents |

## Drapeaux et événements de fin de jeu connus (noms exacts du dépôt)

- `Demo145_0` – mort de Ganon (FIN_DU_JEU.md:3,14)
- `Demo146_0/1` – transitions après mort de Ganon (FIN_DU_JEU.md:3,44)
- `Demo147_0` – `BeastGanonDead` appelle (FIN_DU_JEU.md:37)
- `Demo148_0` → `Demo149_1` – générique (`Demo_PlayUiStaffRoll`) (FIN_DU_JEU.md:37-38)
- `Demo139_0` – `PictureMemory_Finish` (FIN_DU_JEU.md:38)
- `Demo717_0` – transition seconde phase Ganon (FIN_DU_JEU.md:12)
- `LastBossGanonBeastGenerateFlag` – 0→1 (CHECKPOINTS.md:85,91)
- `IsGanonLiving` – retiré par `BeastGanonDead`, non partagé (FIN_DU_JEU.md:37, MATRICE_VALIDATION.md:46)
- `Die_PGanonWind/Water/Fire/Electric` – quatre drapeaux de Fléau (FIN_DU_JEU.md:36)
- `Enemy_Ganon` placement `067c1183` en E-4 (FIN_DU_JEU.md:36)
- `Enemy_GanonBeast` placement `9b3e2eff` sur MainField (NOTES.md:1619, flags.cpp:1218)
- 19 corps `WeakPoint00` à `WeakPoint16`, `WeakPointLast`, `WeakPoint_EyeLid` de la Bête (NOTES.md:1589, ruta_telemetry.cpp:153-154)
- `Fire_Relic_Battle1stAttack`, `_2ndAttack`, `_3rdAttack` – attaques canon Rudania (PROGRESS.md)
- `Fire_Relic_DeathBridgeONOFF`, `_Bridge`, `_Bridge_Cannon` – pont d'Ordinn (PROGRESS.md:105)
- `Wind_Relic_Battery_A_02_Die_*`, `_BattleClear` – drapeaux fin d'approche Medoh (NOTES.md:16)
- `Water_Relic_Step4` / `Electric_Relic_Battle` / `Invasion` – drapeaux fin d'approche (NOTES.md:16)
- `LastBossIncompleteGanonGenerateFlag` (`f32b647f`) (FIN_DU_JEU.md:36)
- `GanonDead` appelle `Demo145_0` (FIN_DU_JEU.md:36)