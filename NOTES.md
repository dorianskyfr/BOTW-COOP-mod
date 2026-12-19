# NOTES — faits, hypothèses, inconnues

## Étapes collectives des quêtes (16 décembre)

- **Relever une étape.** Comparer deux sauvegardes de référence prises avant et après l'action, en lecture seule : `python -B tools\save_diff.py A.sav B.sav 'Fire_Relic|IsPlayed_Demo'`. Ne recopier ni ce qui dépend du joueur (sifflet, cheval, objets, compteurs `Defeated_*`, heure `WM_*`) ni l'entrée elle-même (`Enter_Remains*`, `FirstMessage_*`, `IsPlayed_Demo70x_0`). Le jeu de celui qui entre les pose pendant sa propre scène.
- **Entrée des quatre Créatures** (flux d'événements du jeu, lecture seule) :

  | Créature | Fin d'approche | Changement de scène | Scène d'entrée |
  | --- | --- | --- | --- |
  | Ruta | `Demo344_1` | `MainFieldDungeon/RemainsWater` `StartDemoEnter` | `Demo708_0` / `EnterRemainWater` |
  | Rudania | `Demo346_6` | `MainFieldDungeon/RemainsFire` `StartDemoEnter` | `Demo705_0` / `EnterRemainFire` |
  | Naboris | `Demo347_3` | `MainFieldDungeon/RemainsElectric` `StartDemoEnter` | `Demo706_0` / `EnterRemainElectric` |
  | Medoh | `Demo348_0` | `MainFieldDungeon/RemainsWind` `StartDemoEnter` | `Demo704_0` / `EnterRemainWind` |

  `Demo346_6` appelle aussi `Demo114_0`, et `Demo348_0` appelle `Demo117_0`.
- **Drapeaux de fin d'approche** : Ruta `Water_Relic_Step4` (avec `Water_Relic_RainStop`), Naboris `Electric_Relic_Battle` / `Electric_Relic_Invasion`, Medoh `Wind_Relic_Battery_A_02_Die_*` puis `Wind_Relic_BattleClear`.
- **Rattrapage.** Les drapeaux du partenaire sont renvoyés quand un joueur se connecte ou charge une sauvegarde. Les étapes manquantes sont alors réappliquées (rdn12, depuis une sauvegarde plus ancienne). Les acteurs déjà chargés (Yunobo, canons) ne changent qu'au rechargement de la zone ; l'entrée commune la recharge de toute façon.
- **Intérieur de Rudania sous Eden (corrigé le 19 décembre).** Les murs noirs ne venaient pas du rendu : l'éclairage suit l'heure du monde. Le recalage d'heure toutes les 5 s, alors que l'heure locale ne bougeait plus dans la Créature, poussait J1 en pleine nuit. `world_sync.cpp` ne recale plus une heure immobile. La coque `DgnObj_IbutsuFireBody_A_01` existe mais manque à la liste d'acteurs du module (relevé incomplet). `actors` liste aussi les acteurs inactifs : l'état figure dans le journal (`etat=`). Les réacteurs `DgnObj_AncientReactor_B_01` sont des interrupteurs à torche (`SwitchTorchSpType`, sans drapeau de sauvegarde). (13 ; 0 ; 2) ouvre la grille (10 ; 0 ; 0), et (−12,5 ; 0 ; −41) ouvre la grille (−10 ; 0 ; −42,5). La torche s'allume à la flamme bleue (±3 ; 0 ; 33). Tenue allumée, elle met le feu à Link malgré la tenue ignifugée (quart de cœur toutes les ~3 s) : la porter le moins longtemps possible. Les yeux (8 ; 1,5 ; 6) `10d70312` et (−15,1 ; 6,4 ; −37) `20b64398` se tuent à l'arc avec `combat_aim --target`. La télémétrie publie désormais les yeux. Le Gardien miniature `5b532a40` en (1 ; 0 ; −16,6) tire à travers les ouvertures du mur.
## Rudania — canon 3 et entrée dans la Créature, J1 (rdn8, 16 décembre)

Voir le [journal](docs/evidence/2026-12-16_rudania-canon3-entree_eden.log). Après les trois patrouilles, l'escorte jusqu'au canon 3 se fait sans tp : sifflet, puis deux `escort_yunobo.py --walk-only` (21 s au total). En approchant, le jeu sauvegarde automatiquement ; il replace ensuite J1 et Yunobo à 12 m des Moblins.

- **Arc contre les Moblins (360 PV, 50 par flèche).** Trois causes d'échec ont été trouvées, et elles expliquent sans doute les « 37 flèches sans baisse » du pont :
  - les flèches équipées étaient les flèches électriques ×0 : après chaque reprise, le compteur de flèches affiche 0 et les « tirs » partent à vide ;
  - Yunobo, bouclier levé, arrête les flèches lorsqu'il se trouve à moins de 1,6 m de la ligne de tir ;
  - le point visé est aux pieds : une crête devant la cible arrête les flèches.
  Remède : rééquiper les flèches normales par le menu, se décaler et utiliser `combat_aim.py --drop 0.006`. Résultat : 16 touches sur 18.
- Le corps à corps avec 4 cœurs se termine en Game Over (charge à −4 puis −9 quarts). Un Moblin tué reste mort après la reprise (`etat=0`).
- Le menu ne met pas le jeu en pause : les soins doivent être rapides. Le curseur de l'inventaire revient sur la torche après une reprise. Durian : `RIGHT 18` depuis la torche, mais certains appuis à 0,3 s se perdent, donc vérifier par capture.
- Perte inexpliquée de 1 quart toutes les 3 à 5 s pendant le tir depuis (2783 / 766,8 / −2618). Elle n'existe pas au repos ailleurs. Inconnu.
- **Levier du canon 3.** Un coup Y depuis (2797,6 / −2648,8), J1 face à (0,28 / −0,96), fait tourner le canon de −175° à −130°. Le levier passe en (2802,15 / −2653,8) et Yunobo monte dans le canon. Frapper depuis l'autre côté ramène le canon en arrière. Un seul coup suffit, comme aux canons 1 et 2.
- **Bombe du canon 3.** La grille ronde arrière est à hauteur de poitrine : une bombe posée devant tombe dessous, et une bombe lancée reste sur le fût. Procédure réussie :
  1. monter sur le rebord arrière par `goto 2800 -2653.2`, puis `goto 2798.9 -2654.6` ;
  2. `face 2794.5 -2657.9 0.25 0.3`, ce qui donne J1 en (2800,3 / 779,25 / −2654,5) ;
  3. L puis A : la bombe arrive en (2795,1 / 777,6 / −2657,9), au centre et 2,8 m plus haut ;
  4. reculer, puis L.
  Scène `Demo346_6`, puis entrée dans Rudania (`Demo705_0`, porte de voyage, dialogue de Daruk, 14 appuis sur A).
- La sauvegarde manuelle ne doit pas être faite pendant un dialogue : les appuis du menu sont absorbés. L'entrée dans Rudania écrit aussi une sauvegarde automatique (emplacement 4 ou 5).
- Dans Rudania, le journal suit `DungeonRotateTagRemainsFire` (HashId 516353cc) : c'est la rotation à synchroniser.
- La carte du jeu (`list_pack_map.py build\romfs-1.9.0\Pack\RemainsFire.pack Terminal`, lecture seule) donne les positions suivantes, dans le même repère que `actors` (le terminal d'entrée concorde) :
  - pierre de guidage `FldObj_DownloadTerminal_A_01` en (0 ; 0,1 ; −58,4) ;
  - terminaux en (−28,5 ; 10 ; 19), (−15,4 ; 8,5 ; −25,5), (0 ; 1,4 ; 65,5), (0 ; 41,2 ; −22) et (28,5 ; 0 ; 25,5) ;
  - unité centrale `RemainsClearTerminal` en (0 ; 22,5 ; 5).
- Échec, non résolu : un tp vers (0 ; 3 ; −55) pose J1 sur un sol à y 0,06, dans le noir complet. On n'y voit qu'un disque orange à quelques mètres. La pierre n'apparaît pas dans `actors` et A ne fait rien. Retour au terminal d'entrée par tp ; l'état n'a pas été sauvegardé. Prochain essai : rejoindre la salle montrée par Daruk (pierre sous un grand œil, salle éclairée) à pied depuis l'entrée, sans tp.

## Rudania — les trois patrouilles avant le canon 3, J1 (rdn8, 16 décembre)

[Journal](docs/evidence/2026-12-16_rudania-patrouilles-canon3_eden.log). La sauvegarde manuelle 3 de J1 ramène au canon 2 avec Yunobo. Les deux trajets `--walk-only` ci-dessous se rejouent tels quels (11,2 s puis 21,7 s).

- Les trois sentinelles tournent en cercle sans arrêt, rayon 5,5 à 7 m, un tour en 6 s environ. 9d40a92d à y 786,4, 734ec801 à y 790,4 et ea4799bb à y 796,2. Aucune fenêtre de passage.
- Hauteur de détection supérieure à 22 m : sur le sentier à (2781,9 / 760 / −2544,2), 26 m sous 9d40a92d, [repérage](docs/evidence/2026-12-16_rudania-patrouilles-canon3_eden-detection.jpg) puis Game Over. Les tuer avant d'avancer.
- Polaris : la cible est verrouillée quand l'objet devient jaune. Au-delà d'environ 18 m, ou si le bord du rocher masque l'objet, il reste rose et A ne fait rien. Portée de poussée 23 m.
- Une caisse portée sur la trajectoire arrête la sentinelle à 3,8 m. Les contacts la déplacent et réduisent sa [barre de vie](docs/evidence/2026-12-16_rudania-patrouilles-canon3_eden-vie.jpg), environ un quart après quatre essais. La télémétrie lit PV −1, la vie n'est visible qu'à l'écran.
- Caisses utilisables près de la crête ouest (2765 / 795 / −2596, placement assisté) : (2754,3 / 797,5 / −2597,7), (2756,8 / 796,7 / −2592,7) et (2761,3 / 795,7 / −2594,8). Dans rdn8, deux d'entre elles sont tombées dans la pente.
- Carquois de J1 vide après cinq tirs manqués de `combat_aim.py` sur la cible en mouvement à 6,5 m/s.
- **Méthode qui fonctionne : lâcher minuté.** Tenir la caisse 5 à 7 m au-dessus d'un point du cercle, sur le cercle ou jusqu'à 1,8 m à l'intérieur. Lancer ensuite `tools/drone_strike.py rdn8 1 CLE X Z --release --trigger T`, qui appuie sur B quand la sentinelle s'approche à moins de T m du point. La caisse tombe sur elle et la détruit en un coup : `etat=3` puis `etat=0` dans le journal, et elle disparaît de la télémétrie. T vaut 6 à 6,5 m pour 7 m de chute et 5,3 m pour 5,3 m de chute.
- Postes de J1, en placement assisté : la crête pour ea4799bb et 734ec801. Pour 9d40a92d, tp sur la corniche gauche (2745 / 792 / −2560), saisie de la caisse (2739,5 / 788,6 / −2562,4) à 6 m. J1 marche ensuite 7 m vers l'est avec la caisse (`adv 0.94 0.34 2`), tourne de 30° (`camera 1 0 0.32`), pousse (`hold UP 1.5`) puis lève (`camera 0 1 0.3`). La corniche (2752 / 784 / −2554) n'est pas repérée par 9d40a92d.
- Les trois sentinelles sont neutralisées dans rdn8, sauvegarde manuelle 3 de J1 de 17:47:20. Restent les deux ennemis de 360 PV près du canon 3, puis le canon lui-même.
- J2 n'a pas encore fait ce passage, son escorte est au canon 1. Inconnue à vérifier : les sentinelles détruites par J1 le sont-elles aussi dans la partie de J2 ?

## Rudania — les deux sentinelles après le canon 2, J1

Depuis la [corniche ouest](docs/evidence/2026-12-13_rudania-sentinelles67_eden-corniche.jpg) (2740,99 / 747,19 / −2438,84, placement assisté), face à (2755 / −2438,2), deux bombes rondes pour la fixe 9a2d6d34. Commande `press L / press R 1 0.19 / wait 0.7 / press L / actors Drone` avec recharge entre les essais. Même poste pour la mobile 0449f897. Préparer avec L, attendre x entre 2750,5 et 2752 et z supérieur à −2434, R pendant 165 ms puis L 830 ms après le début de R. Deux passages. [Les deux faisceaux disparaissent](docs/evidence/2026-12-13_rudania-sentinelles67_eden-apres.jpg). Retour assisté auprès de Yunobo puis marche et sauvegarde. L’essai par-dessus 9d40a92d avec la paravoile s’est terminé en Game Over. Aucun dégât confirmé sur cette troisième cible.

Après lecture du point 3, les deux sentinelles précédentes sont restées inactives. Depuis le canon 2, sans siffler, `python tools/escort_yunobo.py rdn7 1 --walk-only --go 2697 -2372 2704 -2375 2707 -2384 2714 -2393 2719 -2403 2726 -2409` puis `--walk-only --go 2740 -2418 2754 -2439 2760 -2452 2761 -2469 2769 -2489 2777 -2504`. Vérifier que Yunobo suit à chaque arrêt. [Sentier après rechargement](docs/evidence/2026-12-13_rudania-sentinelles67_eden-sentier.jpg). Prochain obstacle, les trois patrouilles 9d40a92d, 734ec801 et ea4799bb. Caisses métalliques à l’ouest vers (2739,6 / 788,6 / −2562,4) et (2761,3 / 795,7 / −2594,8).

## Rudania — reprise décalée des deux joueurs (rdn7)

J2 a repassé la patrouille en 40,8 s. La sauvegarde manuelle à cet endroit ramène au pont (2246,3 / 633,54 / −2376,77). Après un premier échec avec chute, placement assisté sur la corniche, arrêt de Yunobo au sifflet. Depuis (2427,17 / 676,13 / −2304,97), `adv 1 0.12 0.38 / wait 0.4 / adv 0.87 0.49 1.15` laisse J2 sur la corniche. La sentinelle a97c813a passe de 1 à 3 puis 0. Placement assisté en bas, dégager les deux rochers à la bombe, rappeler Yunobo. Passer par (2437 / −2305), (2453 / −2309) puis (2463 / −2310) pour contourner le dernier rocher.

Levier du premier canon, depuis (2494 / 671,95 / −2272,01) face à (2494 / −2269,3), Y une fois. Dépôt depuis (2498,60 / 672,24 / −2266,57), recul puis L. [Impact](docs/evidence/2026-12-13_rudania-canon1-j2_eden.jpg), [reprise manuelle](docs/evidence/2026-12-13_rudania-canon1-j2_eden-reprise.jpg). J1 a essayé le surplomb de la sentinelle fixe 9a2d6d34, éjecté sans neutralisation. Reprendre depuis `rudania-canons-2-1`. À étudier pour J1, la sentinelle mobile 0449f897 près de la fixe, puis trois patrouilles vers le troisième canon. Pas de preuve de synchronisation des tirs.

## Rotations différées — 13 décembre

La copie des drapeaux a lieu toutes les 15 images. Entre deux copies, une commande locale annulait le quart de tour mais laissait le masque précédent. Le nouveau contrôle invalide les deux par partie mobile. À tester sur Medoh et sur les trois tambours de Naboris, en inversant les commandes avant la copie. Le lien avec les divergences de Medoh reste à démontrer.

## Rudania — J2 au-delà de la première patrouille

Sur le pont, « A whistle! » est le deuxième choix affiché après le refus du clin d’œil. Depuis la reprise automatique près de (2246,3 / 633,2 / −2376,8), utiliser [les deux commandes du journal](docs/evidence/2026-12-13_rudania-patrouille-j2_eden.log). L’ancien cap vers (2385 / −2312) faisait escalader la paroi à J2, Yunobo restait sous le faisceau et l’alerte s’est terminée en Game Over. Le détour par (2380 / −2305) a conduit [les deux personnages](docs/evidence/2026-12-13_rudania-patrouille-j2_eden.jpg) au-delà de la patrouille en 35,4 s après le démarrage du pilote. Seules les commandes du jeu ont été utilisées sur ce segment. Le pilote mesure l’arrivée de Link, vérifier Yunobo séparément. Après rechargement, contrôler le point de départ avant de rejouer le trajet.

## Rudania — deuxième tir de J1, rdn7

Après deux retours au Game Over sur le point automatique 4, charger la sauvegarde manuelle 3 depuis le titre. Vérifier le curseur sur le Durian avant le combat. Depuis le plateau, le pilote répond à DoubleAttack et Rebound (commande dans le [journal](docs/evidence/2026-12-13_rudania-canon2-j1_eden.log)). Sept coups contre 89c55766, de 360 à 0 PV. Aucun soin nécessaire.

Levier déplacé de (2694,52 / 730,66 / −2357,29) à (2698,68 / 730,66 / −2354,70). Depuis Polaris, `python tools/rune_wheel.py rdn7 1 UP -2` sélectionne la bombe ronde. Trois essais sans tir. Dépôt réussi par A depuis (2699,12 / 730,35 / −2357,54), direction (0,445 / −0,896). Attendre que la bombe atteigne (2701,13 / 729,01 / −2362,45), reculer puis L. [Impact](docs/evidence/2026-12-13_rudania-canon2-j1_eden.jpg) et [rechargement](docs/evidence/2026-12-13_rudania-canon2-j1_eden-reprise.jpg). Reprendre à `rudania-canon2-j1` près de Yunobo pour le troisième canon. Placement assisté, équipement préparé. J2 au pont.

## Rudania — rdn7, J1 après le premier canon

La caisse initiale était trop loin. Après placement assisté sur la corniche, prise de la caisse haute près de (2625,4 / 694 / −2327,6). Avancer avec elle vers (2629,45 / 694,24 / −2319,27), la pousser avec Haut, puis la balayer au retour de la sentinelle 74230c18. [Impact et reprise](docs/evidence/2026-12-13_rudania-sentinelle4_eden.jpg).

Pour 6221df5c, plaque déplacée depuis (2652,66 / 688,17 / −2332,41), puis lâchée sur la faille. Depuis le rebord (2666,43 / 700,06 / −2329,86), sélectionner la plaque en contrebas puis A et stick droit vers le haut. [Captures](docs/evidence/2026-12-13_rudania-sentinelle5_eden.jpg). Placement assisté, commandes normales pour les actions de Polaris.

Reprise préparée `rudania-sentinelle5-j1` au canon 1. Les deux sentinelles sont inactives après rechargement. Siffler pour rappeler Yunobo puis suivre le sentier est. Le passage entre les rochers a nécessité des placements assistés. Yunobo atteint (2681,03 / 724,59 / −2366,98). Premier combat raté contre 89c55766, 360 PV. Après rechargement, le curseur d’inventaire était sur la torche et le soin automatique a échoué. Vérifier le curseur avant toute nouvelle tentative. J2 est resté au pont.

## Escorte de Yunobo — fenêtre de départ

Le pilote imposait par défaut une abscisse supérieure à 20 m et inférieure à 12 m. Le journal rdn7_escort1.log contient deux départs réussis à 1,5 et 1,6 m. Les nouveaux réglages du premier trajet utilisent 1 à 12 m et l’abri (2353,6 / −2332,1). Le mode --dry n’envoie plus de commandes de manette. Après une perte de cible, attendre deux observations avant toute décision.

## Rudania — canon de Yunobo au pont d’Ordinn, rdn6 (2026-12-13)

- Fait : le canon `FldObj_GoronCannon_YunBo` (2162 ; 634,8 ; −2285,36) a un lacet initial de 95°. Un coup verrouillé (ZL+Y) sur le levier le fait tourner de +45°, à 140° : il vise alors le pont. Le levier passe de (2153,2 ; −2283,3) à (2157,87 ; −2277,72) et emporte le joueur sur sa plateforme.
- Fait : Yunobo monte dans le canon à (2162 ; 639,7 ; −2285,3) tant que le joueur reste sur la plateforme arrière ou près du canon. Il en sort quand le joueur s’éloigne vers le sud-est (2156 ; −2289).
- Fait : l’ouverture de chargement est à l’arrière du canon. Dans `bphysics`, le corps `Barrier` est à (0 ; 4,35 ; −5,27) dans le repère du canon. Après rotation, elle est vers (2158,6 ; 639 ; −2281,3). Depuis (2157,9 ; −2279,8), face au canon, une bombe sortie avec L puis **déposée avec A** tombe dans le canon, vers (2161,8 ; 637,4 ; −2284,7). Lancée avec R depuis 3 m, elle passe par-dessus et atterrit 19 m plus loin. Une bombe posée à côté du canon ou derrière lui explose sans effet.
- Fait : de retour à (2156 ; −2278,3), L fait exploser la bombe sans blesser le joueur. Le jeu lance alors `Demo346_3` (tir et pont). `Fire_Relic_DeathBridgeONOFF`, puis `Fire_Relic_Bridge`, passent à 1. `Fire_Relic_Bridge_Cannon` revient à 0 dans la sauvegarde. Rien ne passe par le relais. L’autre monde ne change pas, et chaque joueur doit faire son propre tir.
- Fait : le dialogue de J2 avec Yunobo après le combat, choix par défaut compris, mène à « Take aim at the Bridge of Eldin ». Yunobo s’installe ensuite seul dans le canon de J2.
- Inconnu : si l’ordre bombe puis rotation (méthode de la mine du nord) marche aussi ici. Non essayé.

## Rudania — escorte de Yunobo après le pont, rdn6 (2026-12-13)

- Fait (J1) : après le tir, une conversation avec Yunobo ne fait que répéter « The Divine Beast Vah Rudania… ». En s’engageant sur le pont avec lui, on déclenche `Demo346_4`, une scène qui présente Rudania et les drones. `Fire_Relic_DroneONOFF_Demo346_4`, `Fire_Relic_DeathMt_Wind_OFF` et `Fire_Relic_FireRelicONOFF` passent alors à 1. Yunobo explique ensuite le signal, avec trois choix ; « A wink! » est refusé et le choix revient. « A whistle! » (troisième position du curseur après un retour) règle `YunboStopGo` ; le sifflet se joue avec la croix vers le bas.
- Fait : les sentinelles sont des `RemainsFire_Drone_A_01` (vie 1000, `DamageRate Bomb 50`, flèches et épées ×1). Leur vue couvre un rayon de 6 m et jusqu’à environ 22 m sous le drone (`bawareness`). Le premier drone fait l’aller-retour sur un rail de (2336,5 ; 667 ; −2347,5) à (2369,9 ; 667 ; −2317,4) en 19 s environ, avec un arrêt de 3 à 4 s à chaque bout. Le second, à (2436 ; 669,4 ; −2300,8), est fixe ; son faisceau visible mesure 9,5 m.
- Fait : la crête sous le premier drone est à 644,6–645 (sondage par téléportation), avec des falaises des deux côtés. On ne peut pas la contourner, et Yunobo ne la parcourt pas pendant un arrêt du drone.
- Fait : être repéré lance `Demo346_5_Drone001` et met `Fire_Relic_DroneAlert1st` et `IsPlayed_Demo346_5` à 1. Des bombes de magma tombent, et J1 (4 cœurs) est mort deux fois en moins de 15 s. Le partenaire était loin, donc pas de relève. « Continue » ramène J1 sur le pont avec Yunobo, et le choix du sifflet est conservé (sauvegarde automatique).
- Hypothèse abandonnée : abattre les drones à la flèche explosive. Dans la chaleur d’Eldin, une flèche explosive encochée explose dans l’arc (trois morts). Le point préparé `rudania-escorte-fleches` ne sert donc pas à cela.
- Fait (J1, rdn7) : le premier drone se passe sans alerte avec `tools/escort_yunobo.py`. Départ vers l’abri sous l’arche (2353,6 ; −2332,1) quand le drone s’éloigne de l’extrémité A, sifflet d’arrêt à l’abri, sifflet de reprise quand il revient vers A, puis course vers (2400 ; −2308). Pré-placement à 15–17 m de A ; à 6,8 m, le drone s’arrête et repère Link.
- Fait : le second drone (a97c813a) se détruit en poussant le rocher `FldObj_PushRock_A_M_01` du plateau (2430,3 ; 676,2 ; −2303,9) vers lui : `drive.py adv 0.87 0.49 2.5` depuis (2428,9 ; −2304,8). Le drone sort de la télémétrie (état ≠ 1) et ne repère plus personne. Il réapparaît après un Game Over. Link tombe avec le rocher (−1 cœur).
- Fait : le rocher tombé et deux `PushRock` d’origine (2428,7 ; −2292) et (2427,6 ; −2288,8) bouchent ensuite le passage bas pour Yunobo, puis celui de (2458 ; −2306). Une bombe ronde posée (L puis A) entre deux rochers et déclenchée de 10 m les envoie dans la lave. La liste `actors` garde parfois la position d’origine des rochers déplacés : se fier aux captures.
- Piège : `drive.py push` prend des valeurs brutes de stick (relatives à la caméra), pas une direction monde. Deux chutes dans la lave (une mort, une perte d’un cœur). Utiliser `adv` pour une direction monde, et `goto` par petits pas au bord de la lave. `face` peut aussi faire avancer Link.
- Fait : le sifflet bascule l’arrêt et le départ. Un sifflet de trop laisse Yunobo immobile.
- Fait : pas de Moblin au premier canon chez J1. Les canons visent Rudania elle-même (`RemainsFire` vers (2566 ; 740 ; −2369)), pas un obstacle. Canon 1 : lacet initial 85°. Un coup de Y sur le levier le tourne de +45° (le levier passe de (2494 ; −2269,3) à (2497,2 ; −2263,5)) ; un second coup, porté depuis l’autre côté, l’avait ramené en arrière. À 130°, bombe déposée par A depuis (2497,3 ; −2265,9) face au canon (elle tombe dans le canon vers (2501,9 ; 670,4 ; −2269,5)), puis déclenchée par L depuis (2495 ; −2264,6). Scène `Demo346_6_Cannon01`, « We did it, goro! », `Fire_Relic_Battle1stAttack` passe à 1. La sauvegarde est forcée en (2491,3 ; 667,2 ; −2283,7). Point `rudania-canon1-j1`.
- Carte : canon 2 (2701 ; 726,2 ; −2363,1), lacet 120°, levier (2694,5 ; 730,7 ; −2357,3). Canon 3 (2794,5 ; 774,8 ; −2657,9), lacet −175°, levier (2797 ; 779,3 ; −2649,6). Drones entre les canons 1 et 2 : 03243c8e sur rail x 2585,9→2614 à z ≈ −2284,7 (y 697, faisceau rayon 7,5 m, longueur 25 m) ; 74230c18 sur rail (2625 ; −2288,7)→(2633,6 ; −2302,3) (rayon 7 m) ; 6221df5c fixe (2667,7 ; 711,2 ; −2327,2) (rayon 4,5 m, longueur 30 m).
- Note : la roue des runes ne s’ouvre pas avec `camera … UP` ; la bombe cube reste inaccessible au pilote.
- Note : le journal `evenement demande` s’arrête après 80 lignes par session. Au-delà, seuls les changements de drapeau restent visibles.

## Rudania — Moblins du pont d’Ordinn, rdn6 (2026-12-13)

- Les deux `Enemy_Moriblin_Senior_Volcano` (360 PV, rencontres 7889f0f6 et b3306ac9) frappent 11 à 15 quarts. Avec 4 cœurs, il faut se soigner après chaque coup. Les Moblins n’annoncent pas leurs animations : le pilote `combat_aim.py --melee` ne frappait jamais. La nouvelle option `--melee-every N` frappe toutes les N s, avec `--keep 1.5 3 --dodge-kinds strike --dodge-delays 0 --heal-below 0.8`.
- L’arc à 14–28 m a tiré 37 flèches sans aucune baisse, à éclaircir.
- Les dégâts sont communs jusqu’à 12 PV, puis chacun termine sa rencontre (« individuelle, tentative terminee »). Après la mort et le rechargement de J2, le relais ne compte plus que J2 : J1 n’a plus ces Moblins dans son monde. J2 les bat seul. La relève par J1 évite un Game Over, sauf en cas de seconde chute pendant le délai.
- Menu : la sélection directe par A équipe l’arme (la torche a été équipée par erreur). Depuis la torche, le Durian est à RIGHT 20 pour J1 et RIGHT 19 pour J2. Après un rechargement, le curseur revient sur la torche.
- Canon de Yunobo (`FldObj_GoronCannon_YunBo` en (2162 / 634,8 / −2285,4), levier `0xdb5ac048` en AxisY, Angle 25, Speed 4,5). Le pont `FldObj_DeathBridge_A_01` est en (2234 / 633 / −2370), à 140° du canon. Après le dialogue `Bridge_Npc_FollowGoron_Talk`, `Fire_Relic_NPC020_Follow` et `Fire_Relic_Bridge_Cannon` passent à 1 et Yunobo entre dans le canon. Le coup verrouillé ZL+Y sur le levier fait pivoter le canon de 45°. D’après les guides, une bombe télécommandée dans l’ouverture puis déclenchée lance Yunobo. Deux essais de bombe sans tir. Le levier et l’ouverture sont difficiles à atteindre au pilote.
[Journal](docs/evidence/2026-12-13_rudania-moblins-pont_eden.log)

## Rudania — pont d’Ordinn, rdn5

Reprise vérifiée devant Bludo depuis `rudania-apres-daruk`. Chaque jeu accepte GoDeathMt et reçoit les deux pages de l’autre puis la fermeture. Le premier placement direct à (1870, 730, −2380) n'a pas déplacé J2. Trajet assisté réussi par (1830, 636, −2380), (2010, 719, −2330) et (2160, 657, −2320) avec paravoile. Chacun a déclenché GoDeathMt_Enemy et vu talk121 localement. Pas de partage TLINE revendiqué pour cet événement.

Reprendre directement à `rudania-pont-yunobo`, à hauteur 632. Yunobo se trouve à (2153,40 / 638,91 / −2284,75). Moblins repérés chez J1 à (2167,12 / 634,07 / −2294,57) et (2142,43 / 634,03 / −2288,29). J1 a peu de vie. Après rechargement du point 1, le [relais](docs/evidence/2026-12-13_rudania-pont_eden.log) ouvre les tentatives 3 et 4 à 360 PV. Vérifier les dégâts dans les deux sens, le secours de Yunobo et le pont. Aucun ennemi vaincu dans cet essai.

## Rudania — banque de dialogue, rdn4

Les deux sauvegardes `rudania-retour-bludo` chargent la sortie de la mine (1628,21 / 555,09 / −2912,77). Après le trajet assisté, les deux instances ouvrent `Fire_Relic / GoGoronCity_Npc_Goron006_Talk`. Le module accepte la banque de la quête ou celle du PNJ identifié par cette entrée. Le couple banque et identifiant distingue les pages. Le contexte expire aussi pour une conversation terminée sans réplique détectée. Les [deux receveurs](docs/evidence/2026-12-13_rudania-banque-pnj_eden.log) voient talk93, talk95 et talk113 dans cet ordre. J1 était encore éloigné lors de la première annonce de J2. Le test porte sur le transport des identifiants. Le panneau Windows, les choix et la version de production restent à contrôler.

## Rudania — retour à Bludo, rdn3

Après Storage, placer le joueur près de (1710, 497, −2450) face à Bludo. La conversation GoGoronCity utilise la banque Npc_Goron006. Le retour après le souvenir donne GoDeathMt. Les deux sauvegardes de `rudania-apres-daruk` contiennent la récompense 4eca5cbc. Bridge reste à zéro. Les déplacements vers la cité ont été assistés.

## Rudania — conversation après la présentation, rdn3

Reprise préparée `rudania-apres-yunobo`. Le filtre excluait toute entrée contenant Demo. Dans `NorthMine_Npc_Goron020_IsPlayed_Demo175_0_Talk`, ce fragment indique une scène déjà vue. Le filtre accepte la condition suivie de Talk, en excluant les événements Demo et les remarques Near. Chaque joueur a parlé à Yunobo après un placement assisté (1630, 561, −2941). J1 a ouvert sa propre conversation avant que celle de J2 se ferme. Les deux séquences sont distinctes et complètes dans les [journaux des receveurs](docs/evidence/2026-12-13_rudania-dialogue_eden.log). Les deux quêtes ont traversé Storage localement. Pour continuer après la mine, charger `rudania-sortie-hangar`.

## Rudania — mine du nord, rdn2, 13 décembre

Depuis `rudania-apres-bludo`, trajets assistés et équipement préparé. Le rocher 355bac9c dépend de la quête locale (audit quest-local.tsv, fba37b02). J2 était dans la cité à l’ouverture chez J1. À son arrivée, le rocher était encore présent. Chacun a déclenché Demo346_0 avec les commandes du jeu pendant la rotation de la plateforme. L’ouverture a réussi aux positions (1551,69 / 557,01 / −2897,47) et (1551,75 / 557,01 / −2897,35). Le levier fd6455b8 est suivi comme objet mobile. La synchronisation du mécanisme à deux sur la même plateforme reste à vérifier.

Après le placement assisté dans le hangar, la rencontre et Demo175_0 sont enregistrées, mais Fire_Relic_Storage reste à zéro. Un retour immédiat à Bludo donne encore NorthMine_Npc_Goron006_Talk. Reprendre au hangar pour parler à Yunobo après sa présentation. [Preuve](docs/evidence/2026-12-13_rudania-yunobo_eden.log)

## Medoh — premier œil de Malice, mdh12c

Le tir axial depuis (−0,10 / 3 / −42,13) a laissé la barrière en place. Depuis (7,02 / 3 / −41,43), J2 atteint l’œil `ed9e3253` à 20,5 m. Le relais reçoit `7e560512` à 20 h 00 min 05 s. J1 retire l’acteur et avance sans tirer jusqu’à (0,01 / 3 / −27,22). Les deux fichiers coop/3 de 20 h 00 min 52 s portent la valeur 1, contre 0 dans les deux coop/4. Recharger replace les joueurs à l’entrée. Le couloir reste libre. Depuis `medoh-couloir-ouvert`, suivre le courant ascendant et rejoindre la console de carte (0 / −2 / 90,5). Le Gardien est placé vers (0 / −2,8 / 62,4). [Journal et SHA-256](docs/evidence/2026-12-12_medoh-malice_eden.log)

## 12 décembre 2026 — vol et entrée dans Medoh

Deux Eden de développement, profils coop préparés. [Décollage décalé](docs/evidence/2026-12-12_medoh-decollage_eden.jpg) et [journal de mdh12b](docs/evidence/2026-12-12_medoh-decollage_eden.log). L’ancre de la carte ne suffit pas pour viser un canon mobile. Sur mdh12c, partir de `medoh-epreuve-teba`, sortir la paravoile et approcher du canon, puis ouvrir le menu +. Exemple pour le quatrième canon de J2, un tir par appel.

```
build/venv/Scripts/python.exe tools/flight_aim.py mdh12c 2 --medoh --targets 4 --resume --glide --pause --lift -2 --lead 0.25
```

J1 est entré pendant que J2 pouvait encore choisir de partir. J2 a repris le vol après une chute et terminé les trois autres canons. Chaque partie a consommé huit flèches explosives. L’ordre de tir indique la visée, seule la progression du jeu confirme la fin de l’approche. [Captures](docs/evidence/2026-12-12_medoh-canons_eden.jpg) · [Extraits des journaux](docs/evidence/2026-12-12_medoh-canons_eden.log)

Pendant la séparation, le bandeau de danger a affiché une distance de −1 m. Le correctif 035adc3 omet la distance inconnue et conserve zéro. Test hôte et compilations réussis, contrôle visuel encore à faire sur un module actualisé.

## 12 décembre 2026 — terrain de vol de Medoh

Deux Eden, session `mdh12b`, inventaire de départ préparé. J2 a épuisé le chronomètre à zéro cible après la réussite de J1. Reprise avec Teba, envol et paravoile vers (−3818,79 / 271,45 / −2304,35). Avec l’arc 033, les cinq tirs de J2 sur les cibles 2, 1, 10, 6, 4 ont réussi à 41,6 / 59,7 / 62,7 / 40,9 / 50,4 m avec `--drop 0 --lift -2`. Exemple depuis le menu + en vol, une cible par appel avec vérification visuelle du compteur entre les tirs.

```
build/venv/Scripts/python.exe tools/flight_aim.py mdh12b 2 --targets 2 --resume --glide --pause
```

Le réglage est devenu la valeur par défaut après les tirs. Le pilote lit les positions de la carte locale et envoie des commandes. Il ne valide aucun impact. Les sauvegardes manuelles de 19 h 24 conservent 54 et 52 flèches ordinaires, 40 explosives chacun contre 20 avant l’exercice. Après rechargement, les deux journaux donnent `Wind_Relic:talk32` et le TLINE de l’autre joueur. Les deux joueurs ont engagé le dialogue. Cela ne vérifie pas l’affichage spectateur des choix. [Captures](docs/evidence/2026-12-12_medoh-epreuve-teba_eden.jpg)

## 12 décembre 2026 — entrée physique des minuteries

Dans l'image locale 1.9.0, la fabrique de `SwitchTimeLimited` renvoie une IA dont la table est à `main+0x1c94ff8`. Son calcul à `main+0xa88ab8` consulte l'entrée de l'acteur par `main+0x120f8f0`. L'entrée active remet le temps écoulé à zéro en `AI+0x40`. Après sa libération, l'IA compare ce temps au paramètre `WaitTime`. Sa valeur 5 ne suffit pas à déduire une durée de cinq secondes.

Le premier essai a montré qu'ignorer la fermeture distante protège seulement le lanceur. Relancer l'action après l'expiration chez l'autre laisse encore la grille revenir d'un mètre. Le module lit désormais l'entrée physique des deux côtés et prolonge le compteur tant qu'un partenaire maintient le capteur. Il vérifie la table, l'acteur et ses deux actions. Le jeu reste maître de la fermeture. Aucune valeur de terminal ou de sauvegarde n'est écrite.

Le relais v7 négocie `CAP PULSE 1`. Une trame `PULSE` indique l'entrée, sa version et son auteur. Le relais ajoute la carte et écarte une autre visite ou un module sans cette capacité. Le module ne confond jamais un ancien `SWAI` avec cette entrée. Rappel toutes les 250 ms, expiration après 900 ms sans réception, fin de la copie au changement de visite. Les autres interrupteurs conservent leur protocole. Les trois essais de transition et le test final `grille12d` sont dans le [journal de la grille](docs/evidence/2026-12-12_ruta-grille-cinetis_eden.log).

## 12 décembre 2026 — sélection automatique de Sidon

Le chemin ouvert par le jeu est `content:/Event/Demo344_4.sbeventpack`. La scène est préchargée avant le premier relevé du monde prêt. Cinq lectures de huit octets sur le fichier coop déjà ouvert distinguent les placements. Toute lecture courte, clé inattendue, valeur non booléenne ou variante absente conserve l'original. Un numéro de lecture invalide le choix sur rechargement du même emplacement. Si le joueur libère Ruta sans recharger, le module observe les drapeaux actifs pour reconnaître la transition. Cette dernière branche reste à éprouver en jeu.

Le lanceur extrait déjà `/Event/Demo`. Seul le script de génération est inclus dans la liste des fichiers à distribuer. L'ancien lanceur ne génère pas cette ressource. Le nouveau conserve les anciens paquets sans exiger `evfl` pour ceux-ci. [Essais rrw14 à rrw16](docs/evidence/2026-12-12_ruta-sidon-automatique_eden.log)

## 12 décembre 2026 — quête de Medoh

Kaneli et Saki sont les acteurs `Npc_HighMountain004` et `Npc_HighMountain005`. Les dialogues des deux joueurs se déroulent séparément. Après le souvenir, la réplique de Saki change de `Saki_…` à `Step1_…`. Le jeu laisse `Wind_Relic_Step1` et `IsPlayed_Demo174_0` à zéro dans les deux points. Pour trouver Teba, viser la variante `Teba_FlightTraining` en B-2. Les points d'essai, les acteurs, les commandes et les limites sont dans le [journal de mdh12a](docs/evidence/2026-12-12_medoh-kaneli-saki_eden.log).

## 12 décembre 2026 — le retour auprès de Dorefah

Dans `ruta-roi-j1`, J2 a libéré Ruta sans avoir les étapes 2 et 4 de la quête. Au palais, `Prince01` est actif. Seul `Prince03` a le lien vers `PrinceHandshake`. Changer le rôle seul bloquait la scène à la réplique `_F_004`. Les variantes à deux graphes ont planté avant le dialogue. Dans `rrw11`, le graphe unique utilise Sidon présent et les coordonnées de la poignée de main. Le jeu a atteint `_F_001`, écrit `Water_Relic_Finished` et rendu la main. Les étapes absentes sont restées à zéro. Le scénario d'origine reste nécessaire pour J1.

Après rechargement sans variante dans `rrw12`, révisions 26 et 19, un trident à 7000 et un don chacun. Conserver les deux cas comme témoins pour tester la sélection automatique. [Journal des essais](docs/evidence/2026-12-12_ruta-retour-dorefah_eden.log)

## 12 décembre 2026 — fin de Ruta et reprise au domaine Zora

Dans `rrw4`, le socle lance `Demo044_0 / ClearRemainsWater` chez chaque joueur après la défaite de l'Ombre. Chaque jeu enchaîne avec `ClearRemains / Zora`. Un seul `Obj_HeroSoul_Zora` équipé reste dans chaque sacoche après rechargement. Le bit de l'acteur `MainFieldDungeon_Enemy_SiteBoss_Spear_781518966` reste à zéro. Pour vérifier ce scénario, utiliser `python tools/beast_progress.py ruta --after-clear J1/game_data.sav J2/game_data.sav`. Le contrôle impose les deux cartes, les cinq socles, la libération, le réceptacle et le don. Il échoue sur `ruta-ombre-vaincue`, sauvegardé entre le réceptacle et la libération. Le réceptacle est un critère de cet essai, le jeu permet de partir sans le prendre. [Relevé des deux profils](docs/evidence/2026-12-12_ruta-liberee-mipha_eden.log)

Le parcours a utilisé des profils équipés et plusieurs rapprochements par le pilote. L'essai ne couvre pas un départ neuf sans assistance. Restent notamment la fermeture anticipée de la grille de la grande roue et la divergence de position des deux IA en phase 2.

## 12 décembre 2026 — Ruta, toit et montée des eaux

- [V] Les trois tours de manivelle de J1 ouvrent les volets. La trompe à −92,5° depuis la carte de J2 éteint les flammes. Le suivi du pilote peut manquer la dernière ligne après de nombreux réglages. Vérifier l'angle rejoint dans l'autre jeu. La validation de J2 déclenche `Access02`. Les deux points ont zéro terminal restant et l'accès ouvert. [Relevé et empreintes](docs/evidence/2026-12-12_ruta-cinq-terminaux_eden.log)
- [V] Après « Continuer », les révisions 19 et 14 de `ruta-ombre-debut` reprennent à l'entrée. Chez les deux joueurs, le combat redémarre près de z = −35. Le seuil de la montée des eaux a coïncidé avec deux coups à 79 ms d'intervalle. Chaque jeu garde son propre coup et applique une fois l'autre après `Demo712_3`. Les positions du boss divergent ensuite d'environ 26 m. Garder un témoin de chaque IA avant tout essai de correction spatiale. [Combat](docs/evidence/2026-12-12_ruta-ombre-deux-phases_eden.log)

Dernière mise à jour : 2026-11-10 (session 1, Phase 0 en cours).
Convention : **[V]** vérifié (source citée ou test fait), **[S]** supposé, **[?]** inconnu.

## Interruptions des mécanismes et des dialogues

- [V] Ruta, deux Eden, branche `main` avec le filtrage `SWAI`. J2 atteint le pont à (7,70 ; 12,05 ; 3,00). Le cycle suivant, J2 envoie l’ouverture native et J1 l’applique sans écho. Les fermetures parviennent au relais à 59 ms d’intervalle. L’ouverture dure environ 44 s murales. Depuis le bassin de la petite roue, la traversée vers (8,77 ; 30,00 ; −18,29) mène au rebord est, puis à l’appui (15,00 ; 30,09 ; −11,93). Avancer vers le centre depuis (15,06 ; 29,96 ; −7,89) fait retomber à l’étage 12. Repartir du premier appui et mesurer le passage d’une pale à sa hauteur avant de tenter le saut. [Journal](docs/evidence/2026-12-10_ruta-filtrage-swai_eden.log)

- [V] RC5, deux Eden. Un point sans `coop_tx.txt` déclenche `TXU`. Une sauvegarde native engage la révision 1 et le relais reconnaît à nouveau le point. Après relance, le don d’un Champi silencio passe par les révisions 2 et 3. Le rechargement du donneur renvoie l’intention et retrouve l’état `DELIVERED`. Inventaires et empreintes solo contrôlés en lecture seule. [Journal](docs/evidence/2026-12-09_rc5-archive-local.log)

- [V] Le relais associe les transitions `SWAI` à la dernière pose valide de chaque joueur et écarte les messages retardés si l’un quitte la visite. Il ajoute la carte après les champs historiques du protocole v7. Le module borne ses files à la visite et rafraîchit les versions des impulsions au changement de partenaire. L’ouverture et la fermeture du signal natif 7c8019ae ont été observées sur deux Eden avec le binaire précédent. Le nouveau filtrage est vérifié sur sockets.


- [V] `SwitchTimeLimited` fournit une impulsion temporaire. Si son acteur disparaissait avant l’arrêt natif, le dernier état pouvait être restauré à la création suivante ou renvoyé en rappel. Le module conserve la transmission des transitions pendant la visite et écarte les impulsions reçues avant le chargement de leur acteur ainsi que les rappels. La règle C++ est contrôlée. La transition native de la minuterie est confirmée sous Eden. Mesurer séparément la durée en temps de jeu et le déplacement de la grille chez les deux joueurs.
- [V] Le spectateur de dialogue renouvelle la résolution locale toutes les 500 ms lorsqu'une réplique active ne donne aucun texte. Le rendu conserve les sauts de ligne et mesure le texte complet pour stabiliser la hauteur au fil de `TREAD`. Les sous-pages et les choix natifs restent ouverts.

- [V] Le module associe désormais chaque demande de cinématique à la visite commune observée lors de la réception. Une demande périmée ne provoque ni rejeu ni rapprochement. Si un événement local est en cours, le module affiche le bandeau. Le cas d’un rapprochement déjà lancé conserve sa fenêtre d’attente tant que son partenaire reste dans la visite d’origine. Correctif compilé séparément après la RC4 interne. Vérification en jeu à faire.

- [V] Le canal TCP local du panneau émet `HUDD RESET` avant la première réplique d'une nouvelle visite distante. Il remet à zéro le numérotage et les choix du spectateur. `HUDD HIDE` conserve ces choix pendant un masquage. TLINE et TREAD conservent leur format. Le récepteur Windows a été testé en appelant son analyseur de lignes sans jeu.

## Reprise gameplay du 2026-12-07

- [V] **Eden lancé sans console s'arrête aussitôt.** Lancé par un hôte PowerShell non interactif sans redirection des sorties, `eden.exe` fait `abort()` (code 3, exception 0x40000015) avant d'ouvrir son journal. `run-live.ps1` redirige désormais stdout et stderr vers `build/runs/<nom>_eden*.out.txt` / `.err.txt`.
- [V] **Bibliothèque de points de reprise** : `tools/checkpoint_lib.py` (`make`, `install`, `validate`, `remove`, `verify`, `list`, `doc`). Les options `--j1-pos/--j2-pos/--map TYPE/NOM` permettent d'amener un seul joueur, y compris dans un sanctuaire (`CDungeon/Dungeon061`).
- [V] **Écuries.** Le point d'un aubergiste (`Npc_*Hatago001`) est derrière le comptoir et Link y reste bloqué. Prendre `HorsePlacmentAnchor` ou `DestinationAnchor` de la section (sections Static dans `Pack/TitleBG.pack`).
- [V] **Mine du Sud (1652 ; 430 ; −1968).** Sans protection, Link prend feu. Le jeu ignifugé est `Armor_011_Head/Upper/Lower` (`ResistBurn` niveau 1). Les boucliers `Weapon_Shield_002/005` portent le même étiquetage que les boucliers en bois ; `Weapon_Shield_003` reste intact.
- [V] **Entrée d'un sanctuaire.** La sauvegarde naturelle met Link sur l'ascenseur (0 ; 16 ; 26 pour Shoda Sah), puis le jeu le descend en y = 6. Décalé de 1,5 m de l'ascenseur, Link reste figé sans pouvoir bouger.
- [V] **Tutoriels après inventaire préparé.** Les tutoriels de changement d'arme, d'arc et de flèches se succèdent pendant environ 40 s, et Link peut bouger entre deux fenêtres. `drive.py ... clear [n]` appuie sur B jusqu'à ce que Link réponde au stick ; une fenêtre peut encore suivre.
- [V] **Entrée du combat final** (`Event/HyruleCastle.sbeventpack`, lu avec `pip install evfl`). L'entrée `BossRoom0` est lancée par une zone cylindrique `Area` 0x0fc22bcb en (−254 ; 296,6 ; −1060,9), de rayon 25. Elle place Link en (−253,9 ; 294,6 ; −1049,5) puis enchaîne dans cet ordre :
  1. Pour chaque drapeau `Die_PGanonWind/Water/Fire/Electric` absent, le Fléau correspondant (`Demo141_0/3/1/2`, `LastBossCurseGanon*GenerateFlag`).
  2. L'épée de légende (`IsGet_Weapon_Sword_070`).
  3. `LastBossIncompleteGanonGenerateFlag`, qui crée `Enemy_Ganon` (`LinkTagAnd` 0x284ab18a).
  4. `Demo142_0`, puis `Demo143_x` pour chaque `Clear_Remains*`.

  Un point posé au sol du Sanctuaire (y = 191) ne déclenche rien : Ganon n'y est pas créé.
- [S] **Fléau du Vent et autopilote.** Il se téléporte et reste à distance. ZL ne verrouille rien au-delà d'environ 30 m et remet la caméra derrière Link. Pour le toucher, il faudra viser à partir de la caméra (télémétrie de type `ruta_telemetry`, élargie à `Enemy_SiteBoss_*` et `Enemy_Ganon`).
- [V] **Horloges entre instances.** À chaque chargement de point, les horloges des deux instances diffèrent de 10 min (ex. 02:35 / 02:45). La synchronisation de l'heure est à vérifier.

- [V] Inventaires d’essai **préparés** : `tools/prepare_test_inventory.py <source> <sortie> NOM:VALEUR[:e] ...` insère les objets dans `PorchItem`, `PorchItem_Value1` (durabilité ×100 ou quantité) et `PorchItem_EquipFlag`, dans l’ordre des catégories du jeu. L’outil refuse d’écrire sur la source, de décaler les armes, arcs et boucliers existants (bonus `Porch*_FlagSp` indexés par catégorie) et d’insérer un plat (effets `CookEffect*` indexés par plat). Il consigne les ajouts dans `<sortie>.prepare.txt`. Eden charge l’inventaire modifié sans erreur et affiche les tutoriels de changement d’arme et de flèche au chargement.
- [V] Profil Eden jetable sans copier 2,7 Go : `. tools\new-eden-dir.ps1`, `New-EdenTestDir -Project <racine> -Name <nom>`, puis `Import-EdenSave -Project <racine> -Dir <chemin complet du nouveau dossier> -From <dossier source>` (`-Dir` doit être un chemin complet).
- [V] Le module propose la liste des points coop au « Continue ». Après un Game Over dans Ruta, « Continue » reprend à l’entrée de la Créature, même si un point plus récent existe à l’étage 30. Sur l’estrade d’entrée, A propose « Leave » : fermer les tutoriels avec B pour ne pas quitter Ruta.
- [V] Malignité à l’étage 22 de Ruta, près de (−32,2 ; 22 ; −3,4) : `goto (-35.4, -7.5)` dévie vers l’est et y conduit. Il faut pousser le stick par pas d’une seconde le long du parapet x ≈ −36, puis reprendre `goto (-34.7, -14)` et `goto (-34, -24)`.
- [V] Gardien `304e22a6` : depuis le nord de l’étage 30, un rebord en x ≈ −28,7 bloque les joueurs. L’accès passe par `goto (-31, -32)` puis le seuil ouest (−27 ; 30 ; −34). Le mode `rush` de `fight_reactive.py` le bat en quatre coups d’épée de chevalier (26). Le verrouillage permanent avec bouclier levé ne referme pas la distance. [Journal](docs/evidence/2026-12-07_ruta-gardien-vaincu_inventaire-prepare_eden.log)
- [V] Un joueur qui revient dans la scène après la mort d’un ennemi reçoit sa vie 0 du relais (file `LIFE` par scène). J2, reparti d’un point antérieur au combat, ne trouve plus le Gardien à son poste.
- [V] Sur les 289 sauvegardes distinctes de `build\` (Eden et Ryujinx), aucune ne montre de progression pour Medoh, Rudania ou Naboris : `Counter_TerminalWind`, `Counter_TerminalFire` et `Counter_TerminalElectric` valent toujours 5. Aucun drapeau `Clear_Remains*`, `Open_Remains*` ou `IsPlayed_Remains*` n’est levé. Seul Ruta avance, avec `Counter_TerminalWater` à 4 dans les points RC2 et à 3 dans neuf points du deuxième terminal. Ces noms de drapeaux ont été vérifiés par CRC32. Des points indépendants pour les trois autres Créatures demandent donc un parcours réel des quêtes d’accès (Teba, Yunobo, Riju) ou des profils préparés et étiquetés comme tels. Un rapport délégué qui rattachait `t_flamme_*` à Rudania et `t_urbosa_native*` à Naboris d’après les noms de dossiers a été écarté : ces profils servaient à tester la flamme bleue et la Colère d’Urbosa.
- [I] Logique du troisième terminal de Ruta, lue dans `Pack/RemainsWater.pack` (`RemainsWater_Static.smubin`, liens `LinksToObj`) et pas encore vérifiée en jeu. La sphère `DgnObj_AncientBall_05` (`f361a91b`) coulisse sur la grande roue (`SliderCs` vers `ConstraintDummy` `6d053cb8`). L’observateur `ActorObserverTag` `ff502a3f`, en (−1,5 ; 38,5 ; 10,5), alimente `LinkTagAnd` `115e4b13`. Ce lien commande le logement `AncientBallSwitch_B_02` (`e890934c`) et `LinkTagAnd` `88571aa9`. Ce dernier déclenche `SwitchTimeLimited` (`7c8019ae`, `WaitTime` 5 s), qui passe par `LinkTagOr` `ecdfd270` et ouvre la grille `DgnObj_ShutterFence_B_03` (`f9ff8411`, `MoveDis` 4, `MoveSpeed` 0,5). Une fois le terminal `e725babb` activé, `LinkTagAnd` `dea8867e` maintient le même `LinkTagOr` et la grille reste ouverte. Les conditions `LinkTagAnd` `e00a5c89` et `970d6c1f` sont encore à identifier. Prochain essai : tenir un joueur près de la grille en (≈3 ; 45,5 ; 6,5) pendant que la trompe fait tourner la roue, puis vérifier dans les deux parties que l’ouverture de 5 s, déclenchée par la sphère, est vue de la même façon. `switch_ai.cpp` suit déjà les classes `SwitchTimeLimited` et `SwitchTimeLag`, mais l’essai réel de cette minuterie reste à faire.
- [V] Fenêtre de la grille du troisième terminal de Ruta, mesurée en jeu le 2026-12-10 (`ruta20`, deux Eden, point préparé `ruta-plateforme-ouest-j1`, environ 13 i/s). J2 lève la trompe au dernier cran depuis sa carte. La grande roue (moyeu en (0 ; 42,5 ; 6,5)) fait alors un tour en environ 92 s d’horloge murale. Le terminal `DgnObj_RemainsTerminalBody_A` tourne autour du moyeu sur un rayon d’environ 3 m. Au repos, trompe abaissée, il est en haut, en (0,5 ; 45,5 ; 6,5), et la grille fermée occupe sa position. La sphère `DgnObj_AncientBall_05` remonte son rail et tombe vers le logement `AncientBallSwitch_B_02`, près du moyeu. J1 émet alors `SWAI 7c8019ae 1` (09:08:57,5), et la grille s’écarte d’environ 4 m du terminal. Elle se referme 44 s murales plus tard (`SWAI … 0`, 09:09:41,6). Pendant l’ouverture, le terminal passe de y ≈ 43,8 à son point bas (39,5 ; z ≈ 6,3), puis remonte vers (41 ; 9). La grille est sur la face x = 2 : il faut attendre côté est (x > 2), vers y ≈ 39,5–41 et z ≈ 4–8, pendant ce passage. Les observateurs `ActorObserverTag` en (9,2 ; 38,5 ; 13) et (−14 ; 38,5 ; 13) suggèrent un palier à cette hauteur de chaque côté ; à confirmer. J2, resté à l’entrée à environ 66 m, n’a ni émis ni appliqué l’impulsion. `SwitchTimeLimited` 7c8019ae ne figure pas dans la liste de ses acteurs chargés, qui ne contient que `SwitchTimeLag` 5f7981f0 et `DgnObj_SwitchStepOnce_C_01`. Le module garde alors la demande en attente sans rien journaliser (`ServePending`). Si l’acteur se charge après le début de l’impulsion, il l’écarte. La transmission par le relais est silencieuse et n’est donc pas prouvée. Le relais a bien reçu cinq bascules de J1 (n.1 à n.5, cycle d’environ 93 s). Prochain essai réel du filtrage : J2 à moins de 30 m de la roue. [Relevés](docs/evidence/2026-12-10_ruta-roue-fenetre-grille_eden.log)
- [V] Point `ruta-plateforme-ouest-j1` (préparé, dérivé de `ruta-apres-gardien-j1`) : J1 rejoint (−16,62 ; 30,00 ; −12,94) aux commandes du jeu par le trajet de `rc5-ruta-cote-ouest.log`, avec un recalibrage de caméra après la déviation en (−12,2 ; 9,9 ; 28). Il mange six pommes (4 cœurs sur 4), puis fait une sauvegarde manuelle. J2 reste à l’entrée. Chargement vérifié en jeu le 2026-12-10 (Système → Charger) : le jeu reprend une sauvegarde de Créature divine à l’entrée, en (47,72 ; 6,00 ; 6,30), et la sauvegarde ne contient d’ailleurs que cette position. Le point n’épargne donc pas le trajet ; il ne garde que les 4 cœurs sur 4. Toute préparation au pied de la roue doit refaire le trajet dans la même session. Le raccourci direct depuis la plateforme vers la roue, par (−13 ; −10) puis (−10 ; −7), fait tomber dans l’eau en (−7,7 ; 9,4 ; −3,8).
- [V] Sens de la grande roue de Ruta selon la trompe, relevé en jeu le 2026-12-10 (`ruta20`). Une recherche web donne la piste : au troisième cran depuis le haut, la grande roue tourne en sens inverse et on la chevauche jusqu’à un niveau supérieur. Ensuite, Cinétis sur la sphère juste avant qu’elle ne quitte son logement garde la grille ouverte pendant que le terminal remonte. Vérifié : J2 choisit ce cran sur sa carte (deux crans sous le haut), la trompe passe à −125° (cran du haut −150°), et J1, qui vient de recharger, reçoit l’angle (« angle rejoint … −125,00 »). Chez J1, le terminal de la roue monte alors du côté z négatif, (0,5 ; 41,50 ; 3,67) puis (0,5 ; 42,89 ; 3,53) en 7 s, alors qu’il y descendait avec la trompe au cran du haut. La roue du deuxième terminal tourne aussi (rayon ≈ 5,9 m autour de (0 ; 33,5 ; −22,5)). Contraintes de coordination observées :
  - Au troisième cran, l’eau inonde l’étage bas sur le trajet de l’ouest, vers (−21 ; 10,1 ; −8,4) et (−13,6 ; 10,1 ; 23,4). J1 nage et le trajet bloque. Il faut que J2 garde la trompe au cran du haut pendant la montée de J1 vers l’étage 30, et ne la baisse qu’ensuite.
  - Au bout de la passerelle de la plateforme ouest, en (−15,7 ; 30,1 ; −8,2), le rebord donne sur un bassin (eau en y ≈ 10,1) bordé d’un mur trop haut pour en ressortir. On en sort par la nage vers (−15,2 ; 12,07 ; 2,8).
  - Un mouvement de caméra (ZL ou stick droit) fausse le calibrage de `drive.py goto`. Au retour, il faut aussi recalibrer à la porte ouest (−34 ; 30 ; −30,3) : sans cela, J1 est sorti de la Créature en (−37,6 ; 4,9 ; −27,5) avec un seul cœur. Reprise par Système → Charger (entrée, 4 cœurs).
  - Le point de montée sur une pale reste à trouver. Depuis la plateforme ouest au troisième cran, les rayons courbes de la roue descendent près du rebord et du bassin. [Captures](docs/evidence/2026-12-10_ruta-roue-sens-inverse_eden.png)
  - Géométrie vue depuis le bord, en (−17,4 ; 30,16 ; −9,3), face à (0,74 ; 0,67) après ZL. La roue est vue de face : elle tourne autour de l’axe x et sa jante passe devant Link. Les pales sont de grands blocs de pierre qui sortent de la jante vers −x ; certaines portent de la Malice. En sens normal, une pale descend devant le bord, à hauteur de tête, vers (−15 ; 32 ; −7,5). Le passage de l’extrémité des pales à cette hauteur donne un rayon d’environ 18 à 19 m. Au troisième cran, une pale couverte de Malice reste à hauteur de la passerelle, à gauche de Link, de 92 à 99 s dans la rafale `ruta20_roue_inv`. Il reste à vérifier si elle est accessible sans toucher la Malice. [Jante](docs/evidence/2026-12-10_ruta-jante-depuis-plateforme_eden.png), [pale au troisième cran](docs/evidence/2026-12-10_ruta-pale-sens-inverse_eden.png)
  - [I] Recherche web du 2026-12-10 (extraits de guides publics, texte complet illisible automatiquement) : trompe au **cran du haut**, Cinétis sur la boule orange juste avant qu’elle ne reparte du logement central, puis entrer aussitôt sur le terminal. Cela contredit la piste « chevaucher la roue au troisième cran » et concorde avec la mesure : au cran du haut, la grille s’ouvre seule environ 44 s pendant que le terminal passe à son point bas (y ≈ 39,5). Reste à trouver où Link se tient près du moyeu. Procédure manuelle : `docs/RUTA_VALIDATION_MANUELLE.md`.
  - [V] 2026-12-12 (`tr1`, `main`, point `ruta-plateforme-ouest-j1` dans des profils jetables) : `drive.py trunk top` règle la trompe depuis la carte native. J2 arrive à −150°, puis J1 journalise « angle rejoint −150,00 ». L’essai confirme que le treillis de la roue s’escalade. Placements assistés près du moyeu : voir `docs/RUTA_VALIDATION_MANUELLE.md`. Le terminal 3 n’est pas activé : il faut le prendre de face, ce qui relève du pilotage et non du module. [Journal](docs/evidence/2026-12-12_ruta-trompe-drive_eden.log)
  - Essais ratés, à ne pas refaire : sauter vers une pale déjà à hauteur de tête (chute dans le bassin) ; avancer vers +z à x > −16,3 (le courant entraîne vers +x, chute) ; la niche carrée en (−19 ; 30,1 ; −8,6), sans issue.
  - Outils : `drive.py goto` replace maintenant la caméra par ZL quand le cap dérive. La montée de l’entrée à (−17,4 ; 30 ; −13,8) prend 63 à 76 s. `drive.py zl` replace la caméra à la demande. `tools/capture_burst.py` prend des rafales horodatées toutes les 0,4 à 0,5 s, contre 2,7 s pour la capture DXGI/GDI, et sert à mesurer la période des pales.
  - Reprise précise : J2 au cran du haut pendant la montée ; trajet `goto 23 3 ; 8 3 ; -15.2 4.9 ; -17.8 9.3 ; -18.1 17 ; -18.5 26 ; -33.9 27 ; -34.1 19 ; -34.8 9 ; -35.4 0.3 ; -35.4 -7.5 ; -34.7 -14 ; -34 -26 ; -34 -31 ; -31.5 -30.6 ; -28 -30.7 ; -20 -30.6 ; -19 -18 ; -17.4 -13`. Ensuite, `face -17.4 -4`, `zl`, deux `push 0 0.5 0.8` jusqu’à (−17,4 ; −9,3), `face 0 6.5`, `zl`. J2 passe alors au troisième cran. Il faut ensuite mesurer, avec `capture_burst.py`, l’instant où le dessus d’une pale sans Malice passe au niveau de la passerelle, puis avancer à cet instant. Autre piste : sauter à la pale depuis la plateforme du deuxième terminal, vers (0 ; 29 ; −18,5).
- [V] `checkpoint-smoke.ps1` sans `-RelayArgs` échouait (« Argument manquant pour le paramètre RelayArgs ») : une chaîne vide passée à `powershell -File` devient un argument manquant. Corrigé : l’option n’est transmise que si elle est renseignée.

- [V] Gardien de Ruta `304e22a6` = `Enemy_Guardian_Mini_Junior_Dark`, poste au repos en (−12 ; 30 ; −24). Sa vie partagée part de 100. Chaque coup de torche lui retire 2 PV et une bombe télécommandée 12 PV. États d’animation relevés sur le créneau 0 : `Wait`, `Turn`, `AttackWaitLeft/Right`, `AttackRight`, `BeamSmall`, `DamageColor`, `Run`, `Fold*`, `Transform`. Un coup met 16 quarts de cœur à zéro. [Journal](docs/evidence/2026-12-07_ruta-gardien-torche_eden.log)
- [V] Les points coop d’essai de Ruta (`t_ruta_roue_reprise_1/2`, 06/12 21:11 et 21:12) n’ont qu’une torche. Le point de J1 avec le bouclier de chevalier (07/12 09:46) est hors de Ruta. Sur ce point, la carte ne propose pas de voyage vers la Créature, seulement le journal d’aventure.
- [V] Dans Ruta, `drive.py goto` dévie après une ouverture de menu ou un rechargement. L’estimation de la caméra n’est plus juste. La montée vers l’étage 30 réussit avec `goto (-17.8, 9.3)`, puis `adv 0 1` deux fois le long de x ≈ −18, avant de reprendre les points de passage ouest.
- [V] Ryujinx 1.3.3 ouvre une fenêtre de mise à jour au démarrage qui bloque le chargement sans intervention. Les profils d’essai `t_ruta_walk_benchmark_1/2` ont `update_checker_type` à `Off`.

- [V] Le panneau Windows reçoit des datagrammes de `status.cpp` via le fil réseau, sur un port de boucle locale par instance. `status.cpp` lit la scène de la pose distante avant de calculer le cap et la distance. La fermeture du menu laisse repartir le panneau. Le journal d’Eden écrit par blocs et provoquait des trous d’affichage dans le premier prototype. [Mesures et captures](docs/evidence/2026-12-07_hud-partenaire_eden.md)
- [V] Le Gardien `304e22a6` met J1 à terre près de (−24,30 ; 30,03 ; −34,01), au seuil ouest de la salle. Le sauvetage coop à 84 m rend 12 quarts de cœur et le panneau de J2 indique « Réanimé ». Un nouveau coup survient pendant le délai de réanimation. [Preuves](docs/evidence/2026-12-07_hud-partenaire_eden.md)
- [V] Le même parcours à deux dans Ruta dure entre 57,5 et 59,0 s sous Eden et Ryujinx avec les mêmes points coop et le même module de développement. Les fenêtres mesurées gardent une médiane d’intervalle proche de 33 ms. Le P95 atteint 38,65 ms chez Eden et 68,57 ms chez Ryujinx sur cet essai. [Méthode et mesures](docs/evidence/2026-12-07_ruta-parcours-eden-ryujinx.md)
- [V] Le réglage haut de la trompe entraîne `DungeonRotateTagWaterChemical` (`ed9dd95f`) sur les deux profils Eden. Le terminal, la grille et la sphère sont suivis par les relevés d’acteurs. Quand J1 abaisse la trompe, la phase transmise cesse d’avancer et la position du terminal est la même dans les deux jeux. [Relevé](docs/evidence/2026-12-07_ruta-grande-roue_eden.log)

## Reprise RC1 du 2026-12-06

- [V] Le terminal de la petite roue (placement `1474232055`, drapeau `15da6f8c`) est activé avec A après le gel de la buse. J1 gagne la roue par la rampe est. Le jeu déclenche `Demo044_0 / Access00` et annonce trois terminaux restants. Le drapeau partagé permet au compteur dérivé de J2 de passer à trois. Les deux points enregistrent ces mêmes valeurs et sont rechargés après redémarrage. J2 annonce son drapeau au nouveau relais avant l’entrée de J1 dans Ruta. [Journal](docs/evidence/2026-12-06_ruta-second-terminal_eden.log)
- [V] La commande Shatter sur une copie de Cryonis transmet une demande `ICEX` au seul propriétaire et pour le numéro du pilier de cette visite. Le premier mot de l’identifiant natif peut être `0xffffffff` pour une copie dynamique. La procédure appelle le gestionnaire natif puis demande le retrait de l’acteur s’il est encore présent après 250 ms. Le relais voit l’original disparaître et les deux roues repartent. [Relevé](docs/evidence/2026-12-06_ruta-phase-hydraulique_eden.log)
- [C] Correction mémoire reportée de `feature/multiplayer-4` (f38ffd3). `BreakBlock` (`main+0xb2e03c`) attend le `MesTransceiverId` de 0x18 octets que le jeu tient à `*(acteur+0x5f0)`, et non une copie de 8 octets sur la pile. Le répartiteur `main+0x140409c` lisait au-delà de la copie, d’où `Unmapped Read64 0x3F80000000000000`. `ProcIdOf` vérifie la lisibilité et la concordance de l’identifiant avant l’appel. Sur la branche 4 joueurs : 2/2 erreurs avant, 0 sur 6 cassures successives après. Sur `main` : compilé et 295/295 essais du relais. La reprise en jeu sur `main` reste à faire, la session de ce jour étant restée sur l’écran titre.
- [V] Le crochet de rotation reconnaît les deux acteurs `DungeonRotateTagWaterChemical*` de Ruta. `HROT` porte leur hachage, la phase, sa vitesse mesurée et la carte. La petite roue rejoint la phase du joueur de plus petit numéro. À l’arrêt, le terminal est relevé à (0,00 ; 27,65 ; −21,15) sur les deux instances. [Relevé](docs/evidence/2026-12-06_ruta-phase-hydraulique_eden.log)
- [V] En 1.9.0, `IceMakerMgr` initialise les matrices courante et de placement d’un pilier par `main+0x152261c` avant son réveil. L’ordre natif et la prise en compte du délai du relevé d’acteurs permettent à la copie distante de geler la buse de Ruta. Le terminal s’arrête chez les deux joueurs avec un décalage résiduel. [Relevé](docs/evidence/2026-12-06_ruta-cryonis-physique_eden.log)
- [V] Avec la RC2, une pile préparée à 999 Champis silencio garde le don en attente et la révision de crédit vide. Après consommation d’un champignon dans le jeu, le crédit est repris automatiquement et la sauvegarde confirme une livraison unique dans SQLite. [Preuves](docs/evidence/2026-12-06_rc2-pile-pleine_eden.log)
- [V] La RC2 reconstruite porte le correctif de réception et son propre launcher. Les deux modules installés correspondent à celui de l’archive et les deux profils retrouvent leur identité après redémarrage. Le chargement de la révision 1 annule le don interrompu avant sauvegarde. Le don suivant est livré après les deux sauvegardes à la révision 2. La fabrication écrit désormais `SHA256SUMS` à partir des trois fichiers réellement produits. [Preuves](docs/evidence/2026-12-06_rc2-reception-archive_eden.log)
- [V] Le launcher de la RC1 ouvre deux profils Eden et le relais voit leurs poses dans Ruta. La copie du dossier coop donne cependant le même `profile.id` aux deux jeux. Le launcher du code courant copie les points solo et garde le relais du mode « À deux sur ce PC » sur la boucle locale. Le module attend à la fois `WELCOME` et la création du profil avant d’envoyer `PROF`. Deux profils distincts ont été inscrits au journal sous Eden. [Journal et limites](docs/evidence/2026-12-06_rc1-duo-profils_eden.log)
- [V] Le compteur client n’a libéré que 16 des 512 marqueurs soldés par le relais lors du premier passage de capacité. Le traitement direct de `TXZ` libère les 512 sous Eden, avec des annexes synthétiques. Le don suivant est produit par les commandes du jeu. Après l’engagement natif, son marqueur est seul dans l’annexe et SQLite conserve son dépôt, séparé des 512 transferts historiques. [Journal et limites](docs/evidence/2026-12-06_solde-512-marqueurs_eden.log)
- [V] J2 reprend le dépôt du 513e transfert après redémarrage du relais. Le point 2 à la révision 2 porte le marqueur C et recharge le crédit sans ajout supplémentaire. Le lot retour de deux champignons apparaît dans un seul transfert, livré après sauvegarde de J1 à la révision 702. Le rapprochement des annexes, des inventaires et de SQLite ne laisse aucun transfert ouvert. [Preuves](docs/evidence/2026-12-06_credit-513-et-lot_eden.log)
- [V] Les marqueurs complets COOPTX 1 portent six champs après l’identifiant. Le lecteur copiait les données d’objet seulement dans la forme à cinq champs. La vérification sous Eden avec le module corrigé compare les lignes de marqueurs avant et après rechargement et sauvegarde chez chaque joueur. [Preuves](docs/evidence/2026-12-06_annexes-rechargees_eden.log)
- [V] Lors de deux dépôts en sens opposés, le bouclier de J1 est resté attribué à J2 après l’arrêt sans sauvegarde. Le chargement de la révision 6 de J2 l’a remis en dépôt. Le nouveau crédit sauvegardé à la révision 7 a donné une seule livraison et deux boucliers dans le point chargé, dont un témoin. [Preuves](docs/evidence/2026-12-06_arcs-boucliers-bonus_eden.log)
- [V] Les commandes de manette parcourent les matériaux, distinguent le refus et la reprise, et attendent une sauvegarde engagée pour chaque débit et crédit. `AddInventoryItem` peut rendre vrai sans ajouter l’objet. Le transfert relit donc la quantité réelle avant et après l’appel natif. Il garde l’attribution en attente si le stock n’augmente pas. Les essais de refus, reprise et livraison ont été effectués à deux sous Eden. [Relevé des quantités et des révisions](docs/evidence/2026-12-06_transferts-commandes_eden.log)
- [V] Une installation de l’archive RC2 a créé deux profils transactionnels distincts. Le champignon donné à J2 reste livré après le redémarrage des deux fenêtres, et ses deux côtés sont soldés dans un profil à un seul point sauvegardé. [Preuves](docs/evidence/2026-12-06_rc2-archive-duo_eden.log)
- [V] Lecture des drapeaux de 3 271 fichiers game_data.sav sous build/eden et build/ryu. Aucun point avec application intérieure acquise ni avec victoire enregistrée n’a été trouvé pour Medoh, Rudania ou Naboris dans cet ensemble. Les compteurs de Créature indiquent les terminaux restants. Une valeur de cinq correspond au départ et une valeur de zéro sans application ni victoire ne suffit pas à attester un parcours.
- [V] La réception réseau abandonne 320 réponses ordinaires sur 512 lors du chargement d’un ancien point sous Eden. Après correction, le tampon TCP conserve la première réponse tant que la file du jeu est pleine et relit le reliquat avant la socket. Les 512 divergences passent au jeu dans le second essai. SQLite garde un seul événement par transfert. [Preuves](docs/evidence/2026-12-06_reprise-512-reponses_eden.log)
- [V] Les 3 271 fichiers `caption.sav` examinés sous `build/eden` et `build/ryu` portent tous `GameClear=0`. Les sauvegardes locales vérifiées des profils `t_beast_guard_resume1/2` sont des points de Ruta à un terminal. [Points de reprise et méthode](docs/FIN_DU_JEU.md#points-de-reprise-contrôlés-le-2026-12-06)
- [V] J2 crée le pilier de Cryonis sur la buse de la petite roue à (0,214 ; 38,679 ; -38,952). La visée depuis le seuil attend le marqueur Freeze du jeu. Le relais enregistre le pilier et la capture Eden le montre sur la buse. [Journal](docs/evidence/2026-12-06_ruta-jet-gele_eden.log)
- [V] Les deux joueurs rejoignent la salle de la petite roue de Ruta par le bord gauche de la rampe. J2 relève J1 à 83 puis 80 m. J1 relève J2 à 32 m. Le Game Over suivant reste individuel pendant le délai de réanimation. [Preuves](docs/evidence/2026-12-06_ruta-montee-et-sauvetages_eden.log)
- [V] Ruta reprend sans pleine vie d’essai depuis deux copies du premier terminal. J1 tombe dans le bassin à l’approche du couloir vers l’étage, pendant que J2 reste à l’entrée. La petite roue et le Gardien sont repérés et le terminal reste à activer. [Journal](docs/evidence/2026-12-06_ruta-petite-roue_eden.log)

## 1. Environnement de l'utilisateur

| Élément | Valeur | Statut | Preuve |
|---|---|---|---|
| CPU | AMD Ryzen 5 5600X, 6 c / 12 t | [V] | `Win32_Processor`, 2026-11-10 |
| GPU | NVIDIA GeForce RTX 3070 (pilote 32.0.16.2114) | [V] | `Win32_VideoController` |
| RAM | 31,9 Go | [V] | `Win32_ComputerSystem` |
| OS | Windows 11 Pro 25H2 (build 26200) | [V] | log émulateur |
| Émulateur actuel | **Ryujinx 1.3.3**, `C:\Users\<utilisateur>\Documents\Emu-switch\Ryujinx.exe` | [V] | `Logs\Ryujinx_1.3.3_*.log` |
| Émulateur cible final | Eden (décision utilisateur, plus tard) | — | message utilisateur 2026-11-10 |
| Git, CMake, make, devkitPro, clang, cargo | **absents** du PATH | [V] | `Get-Command`, 2026-11-10 |
| Python | seulement le stub du Microsoft Store (`WindowsApps\python.exe`) | [V] | idem ; non testé s'il lance un vrai Python |
| winget | présent | [V] | idem |

### Fichiers de jeu (`F:\Jeux-Console\Jeux Switch\The Legend of Zelda Breath of the Wild`)
[V] noms et tailles relevés le 2026-11-10 (aucun fichier ouvert ni modifié) :
- Base `[01007EF00011E000][v0].nsp` — 13 805,6 Mo
- Mise à jour `1.9.0 [01007EF00011E800][v1114112].nsp` — 946 Mo
- DLC 1 `[01007EF00011F001][v196608].nsp` — 1 328,6 Mo
- DLC 2 `[01007EF00011F002][v196608].nsp` — 0,1 Mo
- Un zip « DLC Pack [2 DLCs] » et un dossier `DLC NSP` (vide en profondeur 2)

### État de Ryujinx (testé le 2026-11-10)
- [V] Données dans `%APPDATA%\Ryujinx` (pas de dossier `portable`). Firmware **22.5.0**. Logs fichier activés (Info, Warning, Error, Guest, Stub).
- [V] Ryujinx charge **BOTW v1.0.0** (`Application Loaded: The Legend of Zelda: Breath of the Wild v1.0.0 [01007ef00011e000] [64-bit]`). Ni mise à jour ni DLC.
- [V] Build ID du module `main` en 1.0.0, lu en mémoire par mon plugin (note GNU build-id, 16 octets) : **`2094f152836683a3632c6153fd84ab80`**.
- [V] Disposition mémoire observée : `main` (U-King.nss) `0x08506000–0x0a888000`, plugin entre `multimedia` et `nnSdk`.
- [V] Une instance à l'écran-titre : ~7,4 Go de RAM. FPS non mesurés.

### État de l'installation « Eden » (inspectée avant le changement de cible)
- [V] L'exécutable trouvé est `C:\Users\<utilisateur>\Desktop\lichii-windows-x86_64\lichii.exe` ; le log annonce `Lichii Version: Lichii Development Build | nx2-build-130`. Ce n'est **pas** un build officiel d'Eden mais **Lichii**, un émulateur expérimental Switch/Switch 2 (dépôt `zortos293/Lichii`) qui réutilise le dossier `%APPDATA%\eden`.
- [V] `%APPDATA%\eden\keys` est vide, aucun firmware installé (`nand\system\Contents\registered` vide), aucun contenu utilisateur installé.
- [V] Seul jeu jamais lancé d'après le log : `0400486024DEC000` (« Ocarina of Time (64-bit) », fichier `.nup`). BOTW n'y a jamais été lancé.
- [V] Ce build journalise les build IDs au chargement (`HasNSOPatch: Querying NSO patch existence for build_id=…, name=main`) et applique des « LayeredExeFS patches » : utile plus tard pour lire le build ID sans outil tiers.
- Conséquence : pour utiliser Eden plus tard il faudra un vrai build Eden, les clés et le firmware de l'utilisateur.

## 1 quater. Phase 1, étape 1 : réseau depuis le plugin (2026-11-10) — [V]

### Modules en mémoire sur 1.9.0 et limite d'exlaunch
- [V] exlaunch (`source/lib/util/sys/mem_layout.cpp`) ne reconnaît un module que sous la forme text(RX) → rodata(R) → data(RW), puis étiquette `Sdk` le **dernier** module trouvé. Sur 1.9.0 il ne voit que rtld, main, subsdk0 et notre plugin : son index `ModuleIndex::Sdk` désigne donc **notre propre plugin**. Ne pas utiliser `ModuleIndex::Sdk` d'exlaunch sur cette version.
- [V] Le vrai `sdk` est à `0x0aa2f000` (juste après le plugin) avec la disposition : RX `+0x664000`, R `+0x4cc000`, R en mémoire « mutable » `+0x4d000`, RW `+0x14000`, zone sans accès `+0x1000`, RW `+0xc3000`. Preuve : `docs/evidence/2026-11-10_modules-memoire_botw-1.9.0.log`.
- [V] `plugin/overlay/source/program/dynsym.cpp` balaie la mémoire après le plugin, retrouve ce module par son en-tête (`MOD0`) et lit sa table `.dynsym` : 23 066 symboles. `coop::dynsym::Find(nom manglé)` renvoie l'adresse ou 0.
- [V] Autres tables : rtld 3 symboles, main 510 (dont `malloc`, `free`, `calloc`, `realloc`, `aligned_alloc`), subsdk0 10 111, plugin 28.

### Symboles réseau présents dans le sdk 1.9.0 (noms manglés relevés en mémoire) — [V]
`_ZN2nn4nifm10InitializeEv`, `_ZN2nn4nifm27SubmitNetworkRequestAndWaitEv`, `_ZN2nn4nifm18IsNetworkAvailableEv`, `_ZN2nn6socket13IsInitializedEv`, `_ZN2nn6socket10InitializeEPvmmi`, `_ZN2nn6socket6SocketEiii`, `_ZN2nn6socket7ConnectEiPK8sockaddrj`, `_ZN2nn6socket4BindEiPK8sockaddrj`, `_ZN2nn6socket6ListenEii`, `_ZN2nn6socket6AcceptEiP8sockaddrPj`, `_ZN2nn6socket4SendEiPKvmi`, `_ZN2nn6socket4RecvEiPvmi`, `_ZN2nn6socket8RecvFromEiPvmiP8sockaddrPj`, `_ZN2nn6socket5CloseEi`, `_ZN2nn6socket4PollEP6pollfdmi`, `_ZN2nn6socket5FcntlEiiz`, `_ZN2nn6socket10SetSockOptEiiiPKvj`, `_ZN2nn6socket12GetLastErrnoEv`, les équivalents C `nnsocket*`, et `_ZN2nn2os12CreateThreadEPNS0_10ThreadTypeEPFvPvES3_S3_mi`, `_ZN2nn2os11StartThreadEPNS0_10ThreadTypeE`, `_ZN2nn2os11SleepThreadENS_8TimeSpanE`, `_ZN2nn2os11YieldThreadEv`, `_ZN2nn2os10WaitThreadEPNS0_10ThreadTypeE`. Liste complète : `build/runs/symdump2.txt` (hors git).

### Sonde TCP jeu → PC — [V]
- Le plugin crée un thread (`nn::os::CreateThread`, pile et stockage statiques), attend 8 s, initialise nifm et socket, puis `Socket` → `Connect 127.0.0.1:47800` → `Send` (30 octets) → `Recv` (`pong 1`) → `Close`. Tous les retours valent 0/succès. Le serveur `tools/echo_server.py` journalise la connexion et les 30 octets. Preuve : `docs/evidence/2026-11-10_phase1_sonde-tcp_botw-1.9.0_OK.log`.
- [V] Le `127.0.0.1` du jeu atteint bien le PC hôte (Ryujinx : `Opening socket using host networking stack`).
- [V] `nn::socket::IsInitialized()` vaut 0 à t+15 s : le jeu n'a pas initialisé les sockets à l'écran-titre, c'est le plugin qui le fait. [?] Si le jeu les initialise plus tard, effet inconnu.
- [V] `nn::nifm::IsNetworkAvailable()` renvoie 0 sous Ryujinx (requêtes nifm « stubbed ») **mais les sockets fonctionnent quand même** : ne pas conditionner le réseau à cette valeur.
- [V] `nn::TimeSpan` = nanoseconds sur 64 bits, passé par valeur : attente demandée 8 000 ms, mesurée 8,03 s aux horodatages.
- [V] Particularités Ryujinx : avertissement `Blocking socket operations are not yet working properly` ; après `Recv` (7 octets), le tampon contenait des restes au-delà des 7 octets. **Toujours se fier à la longueur renvoyée, jamais à un zéro terminal.** Prévoir des sockets non bloquantes + `Poll`.
- [?] Non testé : UDP, mode serveur (`Bind`/`Listen`/`Accept`), adresse LAN, deux instances, longue durée, comportement sous Eden.

## 1 ter. Résolution du blocage 1.9.0 et autres constats (2026-11-10, suite)

### Le plugin se charge sur 1.9.0 après correction de l'en-tête du module — [V]
- Cause : le premier mot du module exlaunch est `b entrypoint` = `0x14000008` (voir `source/lib/init/crt0.s`). Au plantage, `X8=0x14000008` et `X9=0x14000002` (`b +8`). [S] Le rtld de la 1.9.0 exige que le module commence par `b +8` ; je n'ai pas désassemblé le rtld, la preuve est le test ci-dessous.
- Correctif (dans `plugin/build.sh`, appliqué par `sed` sur la copie de travail d'exlaunch, désactivable avec `COOP_PATCH_HEADER=0`) : le module commence par `b +8`, le mot suivant reste l'offset MOD0, et le saut vers `entrypoint` est placé à +8.
- Résultat : hello world affiché sur 1.9.0, build ID lu en mémoire `cd57b23fa4bbad65803d9788c01821ee` (identique à celui affiché par Ryujinx), jeu vivant 240 s avec moteur audio démarré. Preuves : `..._hello-world_..._botw-1.9.0_OK.log`, `..._plugin_240s_ignore-missing-services_OK.log`.
- Disposition mémoire observée en 1.9.0 : `main` `0x08506000–0x0a39e000`, rodata à `0x09aa8000` (+0x5d8000), plugin à `0x0aa0a000`.
- [?] Le module à en-tête corrigé n'a pas été retesté sur 1.0.0.
- [V] Le mode `AsRtld` reste inutilisable sous Ryujinx (SVC 0x7F).

### Ryujinx 1.3.3 plante avec BOTW 1.9.0 à ~2 min 20, **sans aucun plugin** — [V]
- `NotImplementedException: PrepoService command ID: 10107 is not implemented`, au moment où le jeu envoie un rapport de jeu. Reproduit 2 fois (2:23 sans plugin, 2:25 avec). Preuve : `..._sans-plugin_CRASH-prepo-10107.log`.
- Contournement [V] : `ignore_missing_services: true` dans `%APPDATA%\Ryujinx\Config.json`. Le log montre alors `Missing service PrepoService (command ID: 10107) ignored` et le jeu continue (240 s observées). **Ce réglage est resté activé** ; l'ancien fichier est dans `backups/.../Config.avant-ignore-missing-services.json`.
- [?] Effets de bord de ce réglage sur d'autres jeux ou d'autres appels manquants : inconnus.
- [?] Stabilité au-delà de 4 minutes, et en jeu réel (pas seulement à l'écran-titre) : non testée.

### Deux instances Ryujinx avec le même dossier de données : échec — [V]
- La seconde instance s'arrête ~20 s après le lancement : `ResultFsNotMounted (2002-6905)` puis abandon du SDK depuis le code du jeu (pile dans `U-King.nss`, pas dans le plugin). Le hello world s'y était affiché avant. Preuve : `..._deux-instances_seconde_FsNotMounted.log`.
- [S] Cause : les deux instances partagent la même sauvegarde et les mêmes caches (erreur `Could not access the cache file` aussi relevée dans la première).
- À faire pour tester à deux sur un seul PC : donner à la seconde instance son propre dossier de données. [?] L'option de ligne de commande de Ryujinx pour cela n'a pas été vérifiée, et il faudrait y dupliquer les clés et le firmware de l'utilisateur (à lui de décider).

### Mesures de charge (écran-titre uniquement, 1.9.0, une instance) — [V]
CPU ≈ 11 % de la machine (12 threads), RAM ≈ 6,9 Go, GPU ≈ 18 %, VRAM ≈ 2,1 Go sur 8. Mesure sur 20 s, 60 s après le lancement. **Ce ne sont pas des FPS** et ce n'est pas représentatif du jeu en monde ouvert.

## 1 bis. BOTW 1.9.0 sous Ryujinx 1.3.3 (tests du 2026-11-10) — historique du blocage (résolu, voir 1 ter)

Mise à jour inscrite dans `%APPDATA%\Ryujinx\games\01007ef00011e000\updates.json` (format `selected` + `paths`, copié sur l'entrée d'un autre jeu de l'utilisateur ; ancien fichier dans `backups/`). Les deux DLC étaient déjà inscrits dans `dlc.json`.

| Test | Résultat | Preuve |
|---|---|---|
| 1.9.0 **sans plugin** | [V] démarre, 45 s sans erreur invitée (services Am/Nv initialisés), ~6,6 Go de RAM | `docs/evidence/..._botw-1.9.0_sans-plugin.log` |
| 1.9.0 + plugin `subsdk9` (mode `Module` d'exlaunch) | [V] **plantage** invité dans `nnrtld:0x05f8` (appelé depuis `nnrtld:0x0058`) ~2 s après le chargement, avant toute ligne de log d'exlaunch | `..._avec-plugin_CRASH.log` |
| 1.9.0 + plugin en `rtld` (mode `AsRtld`) | [V] **plantage** : exlaunch écrit `Inferring SOC type...` puis Ryujinx lève `NotImplementedException: SVC 0x007F is not implemented` | `..._asrtld_CRASH.log` |

Faits relevés :
- [V] Build IDs affichés par Ryujinx pour 1.9.0 (4 modules, plus le mien quand il est présent). `CD57B23FA4BBAD65803D9788C01821EE` (16 octets) correspond au préfixe communautaire `cd57b23fa4bbad65` de `main`. [S] Par ordre de chargement : rtld `263C3426D28AF8D8CCE29A9D2DA8FF0FF9A76456`, subsdk0 `F39F4C431234C72EB520CFDD1001BBCF02B3E885`, sdk `574284B40C06CF1821A44857939083BEE5716820`.
- [V] En 1.9.0 le jeu n'a plus que 4 modules (rtld, main, subsdk0, sdk) contre 7 en 1.0.0, et le chemin interne de `main` contient `Product_CSPGO_Optimize` (cohérent avec zeldamods sur le passage à CSPGO).
- [V] Ryujinx 1.3.3 affiche un nom d'application illisible pour la 1.9.0 (métadonnées de la mise à jour mal lues) ; sans effet visible sur le démarrage.
- [V] Piège de test : Ryujinx ne garde que 3 fichiers de log et échoue à en créer un nouveau si le plus ancien est verrouillé par une autre instance ouverte (`No writable log directory available`). Contournement utilisé : capture de la sortie console (`Start-Process -RedirectStandardOutput`).

Hypothèses sur le plantage en mode `Module` (**non vérifiées**) :
- [S] Le `rtld` de la 1.9.0 vient d'un SDK bien plus récent que celui visé par exlaunch (compilé avec `-D__RTLD_6XX__`) : format de l'objet module, des relocations ou des tables dynamiques attendu différent.
- [S] Registres au plantage : `X8=0x14000008`, `X9=0x14000002`, deux valeurs qui ressemblent à des instructions de branchement AArch64, ce qui suggère que le rtld lisait l'en-tête d'un module.
- Moyens de vérifier : désassembler le `rtld` 1.9.0 autour de `0x5f8` (il faut extraire l'exefs de la mise à jour : outil + clés de l'utilisateur), ou utiliser le stub GDB de Ryujinx (option `GdbStubPort`, vue dans la config), ou tester un autre framework (Skyline d'origine, megaton).

État laissé dans Ryujinx en fin de session : 1.9.0 sélectionnée, `ignore_missing_services` activé, plugin hello world (en-tête corrigé) **installé** dans `mods\contents\01007ef00011e000\botw-coop\exefs\subsdk9`. Pour le retirer : déplacer ce fichier hors du dossier.

## 2. Version du jeu

- [V, source communautaire] 1.9.0 = title version `v1114112`, sortie le 17/02/2026 (Switch et Switch 2). Sources : zeldamods.org/wiki/Versions ; PR #21 de `Revivedx/SavageWindRecomp`.
- [V, source communautaire — **à confirmer sur mon propre dump**] Préfixe du build ID de `main` en 1.9.0 : `cd57b23fa4bbad65` ; 1.8.2 : `de0b6ac4efc1dda7` (PR #21 SavageWindRecomp).
- [V] Le nom du fichier de mise à jour de l'utilisateur porte bien `v1114112`.
- [?] Build ID réel des fichiers de l'utilisateur (1.0.0 et 1.9.0) : **non mesuré**. Moyen : lancer le jeu dans un émulateur qui le journalise, ou extraire `main` avec un outil et lire l'en-tête NSO.
- [V] zeldamods : 1.6.0 est compilée avec LTO (plus d'inlining) ; 1.8.0 passe à CSPGO. Les adresses et le découpage des fonctions diffèrent donc fortement de 1.5.0.

## 3. Chargement de plugins

- [V] `docs/user/Mods.md` d'Eden (lu sur git.eden-emu.dev, branche master) : Skyline s'installe en plaçant `exefs` dans `sdmc\atmosphere\contents\<TitleID>\`, contrôle = présence de `exefs\subsdk9`. **Seul Smash Ultimate (01006A800016E000) est cité.** Rien sur BOTW, rien sur les `.ips`/`.pchtxt`/cheats dans ce document.
- [V] exlaunch (`shadowninja108/exlaunch`, GPL-2.0, « work in progress ») : framework d'injection C/C++. `config.mk` expose `LOAD_KIND` (AsRtld/Module/Kip), `PROGRAM_ID`, et un `RYU_PATH` utilisé par un script `deploy-ryu.sh` → **le déploiement vers Ryujinx est prévu par le framework**.
- [V] Des plugins BOTW Switch existent déjà : `Pistonight/skyline` (patch de debug, installé comme `subsdk9`, s'appuie sur la décomp), `Wibigen/botw-exlaunch-base` (**1.5.0 uniquement**), `Pistonight/botw-symbols` (scripts de lien, annoncés pour 1.5.0 et 1.6.0 d'après un fork).
- [V, testé] Ryujinx 1.3.3 charge un `subsdk9` placé dans `%APPDATA%\Ryujinx\mods\contents\01007ef00011e000\<nom du mod>\exefs\` (chemin tiré de `misc/scripts/deploy-ryu.sh` d'exlaunch, confirmé par le log `ModLoader ApplyExefsMods: NSO 'subsdk9' replaced`). Le `main.npdm` produit par le build n'a **pas** été déployé et n'a pas été nécessaire.
- [V, testé] Hello world : `[botw-coop] hello world : plugin charge (...)` apparaît dans le log Ryujinx (canal `KernelSvc OutputDebugString`), après l'initialisation d'exlaunch (`exl::hook::Initialize()` passe sans erreur). Preuves dans `docs/evidence/`.
- [V] Build : exlaunch `f9f4b0d` + devkitA64 r30 (gcc 16.1.0). Deux adaptations nécessaires : flag `-Wno-non-c-typedef-for-linkage` (exlaunch compile en `-Werror`), et champs `program_id*` au lieu de `title_id*` dans le JSON du NPDM. Le Makefile d'exlaunch ne supporte pas les espaces dans les chemins → build dans `~/botwcoop-build` (voir `plugin/build.sh`).
- [?] Aucun hook de fonction du jeu n'a encore été posé : seul le chargement est prouvé.
- [?] Sous Eden : non testé. Aucun exemple trouvé de plugin BOTW pour 1.8.x ou 1.9.0.

## 4. Ressources de rétro-ingénierie

| Ressource | Version couverte | Ce que c'est | Statut |
|---|---|---|---|
| `zeldaret/botw` | **1.5.0** uniquement | décompilation WIP (dossiers `src`, `lib`, `data`, `tools`) | [V] README. Pourcentage de progression **non obtenu** (botw.link/progress ne s'affiche pas sans JS). Couverture par sous-système (acteurs, flags, physique, événements, sauvegarde) **non vérifiée**. Un commit de 2025 mentionne un support *outillage* du NSO 1.8.1. |
| `Pistonight/botw-symbols` | 1.5.0, 1.6.0 | scripts de lien | [V] par résultat de recherche seulement ; dépôt non lu |
| `Revivedx/SavageWindRecomp` | **1.9.0** (1.8.2 non supportée) | recompilation statique PC, MIT, alpha 0.5.0 | [V] README. Contient `tools/game_symbols.py` (adresses par build) d'après la PR #21 ; ne contient ni code du jeu ni fichiers générés. **Pas de table de symboles complète annoncée.** Chargeur de mods « prévu » (20 %). Pas de multijoueur. |
| zeldamods.org | toutes | wiki (formats, flags, versions) | [V] page Versions lue |

### Couverture mesurée de la décompilation (1.5.0)
[V] Calculée le 2026-11-10 sur `data/uking_functions.csv`, commit `382ff39` (2026-11-09). 113 491 fonctions listées, 85,6 % portent un nom. La signification exacte des lettres de statut n'a pas été relue dans la doc du dépôt : [S] `O` = décompilée et identique, `U` = non décompilée, `L` = bibliothèque, `W`/`M`/`m` = en cours ou non identique.

| Statut | Fonctions | % des octets |
|---|---|---|
| U | 57 669 | 58,1 % |
| L | 13 632 | 18,1 % |
| O | 32 248 | 15,6 % |
| W | 7 588 | 6,8 % |
| M + m | 2 354 | 1,5 % |

Par sous-système (fonctions nommées contenant le motif ; `O` = faites) :

| Sous-système | Total | O | U | Lecture |
|---|---|---|---|---|
| Flags GameData (`ksys::gdt`) | 1 465 | 1 449 | 4 | quasi complet |
| Physique (`ksys::phys`) | 1 664 | 1 610 | 26 | quasi complet (enveloppe Havok, pas Havok lui-même) |
| Système d'acteurs (`ksys::act`) | 9 177 | 4 329 | 462 | cœur bien couvert ; 2 312 W, 2 036 M |
| Monde / météo (`ksys::world`) | 220 | 196 | 20 | bien couvert |
| Carte / placement (`ksys::map`) | 224 | 176 | 17 | bien couvert |
| Événements (`ksys::evt`) | 114 | 105 | 8 | couvert, mais peu de fonctions nommées |
| Inventaire (`PauseMenuDataMgr`) | 113 | 82 | 26 | bien couvert |
| **Joueur** (motif `Player`) | 5 678 | 1 882 | **2 956** | **majoritairement non décompilé** |
| **Sauvegarde** (`SaveMgr`) | 61 | 3 | **58** | **presque rien** |

Lecture : les flags de progression et la météo/heure sont les parties les mieux documentées (bon pour les phases 2 et 6). Le code du joueur et la sauvegarde sont les points faibles (risque pour les phases 1, 3 et 6).

`Pistonight/botw-symbols` (commit `0abeaa5`, 2025-05-11) [V, README lu] : scripts de lien pour 1.5.0 et 1.6.0 ; pour 1.6.0 « la plupart des symboles sont des stubs » faute de décompilation.

Conséquence [S] : pour 1.0.0 comme pour 1.9.0 il n'existe pas de table de symboles publique complète ; il faudra **porter** les adresses 1.5.0 → version cible (recherche par signatures d'octets, chaînes, comparaison de binaires). C'est le risque technique n°1 du projet.

## 5. Mod multijoueur existant (Cemu, Wii U)

- [V, presse] Projet mené par AlexMangue, issu du défi de PointCrow, sorti en 2023, Cemu uniquement. Approche : code injecté dans l'émulateur qui lit/écrit la RAM émulée ; peu d'usage du code du jeu faute de symboles (PC Gamer, via résultats de recherche).
- [V, témoignages de forum] Options de synchro : progression sanctuaires, Korogus, quêtes. Limites rapportées : **ennemis non synchronisés**, flèches non transmises entre joueurs, IA des PNJ non synchronisée, installation complexe. Le mod aurait été retiré « indéfiniment » (GameBanana).
- [?] Dépôt source public : non trouvé. Détails précis du protocole : inconnus.
- Enseignement : même ce projet abouti n'a pas synchronisé les ennemis. « Aventure complète avec combat partagé » est donc au-delà de l'état de l'art public.

## 6. Performances de référence
Non mesurées (aucune instance lancée par moi cette session).

## 7. Sources
- https://git.eden-emu.dev/eden-emu/eden/raw/branch/master/docs/user/Mods.md
- https://github.com/shadowninja108/exlaunch (README, config.mk)
- https://github.com/zeldaret/botw
- https://github.com/Revivedx/SavageWindRecomp et /pull/21
- https://zeldamods.org/wiki/Versions
- https://github.com/Pistonight/skyline , https://github.com/Wibigen/botw-exlaunch-base , https://github.com/Pistonight/botw-symbols
- https://github.com/zortos293/Lichii
- https://www.pcgamer.com/in-2021-a-youtuber-offered-dollar10k-to-whoever-could-make-a-breath-of-the-wild-multiplayer-mod-and-now-you-can-play-it/
- https://www.resetera.com/threads/a-botw-multiplayer-mod-just-dropped-and-it-looks-delightful.706115/ , https://gamebanana.com/questions/43418

## 1 quinquies. Phase 1, etape 2 : etat du joueur lu en jeu sur 1.9.0 (2026-11-10) - [V]

- [V] Image memoire de main 1.9.0 sortie par TCP (`-DCOOP_DUMP_MAIN`, `tools/dump_receiver.py`) : 0x1e98000 octets, text 0x15a2000, rodata 0x5d8000, data 0x31e000. Fichier local `build/dumps/main_1.9.0.bin` (hors depot). La taille recoupe `main_end` de SavageWindRecomp.
- [V] Adresses 1.9.0 (relatives a main), retrouvees par motif sur NOTRE dump avec `tools/analysis/sites.py` (motifs cites de `tools/game_sites.py` de SavageWindRecomp, MIT) : pointeur d'instance `PlayerInfo` = `+0x1e13ed0`, `world_mgr` = `+0x1e57580`, `event_mgr` = `+0x1e3a638`. Le meme fichier liste d'autres sites 1.9.0 non encore verifies par nous (pouch_mgr, pause_state, act_hold/act_trig, etc.).
- [V] `PlayerInfo` : `mPlayerActor` a `+0x60`, `mPlayerPos` (3 floats) a `+0x88`. Disposition deduite de la decomp 1.5.0, confirmee en jeu : position (-1130.0, 237.4, 1914.5) au reveil de Link, puis valeurs qui varient quand le stick est pousse. Preuve : `docs/evidence/2026-11-10_phase1_position-joueur_injection-entrees_botw-1.9.0_OK.log`.
- [V] A l'ecran-titre : `PlayerInfo` est cree ~15 s apres le lancement, un acteur joueur existe deja, la position reste (0,0,0) jusqu'a l'entree en jeu.
- [V] Hooks exlaunch fonctionnels sur 1.9.0, y compris dans le module sdk : 6 hooks sur `nn::hid::GetNpadState(s)` (FullKey, Handheld, JoyDual). Frequence du compteur systeme sous Ryujinx : 19 200 000 Hz.
- [V] Injection d'entrees (`-DCOOP_INPUT_SCRIPT`, `input_inject.cpp`) : outil de test qui lance une nouvelle partie et deplace Link sans personne aux commandes. Jamais dans un build destine a jouer.
- [V] Dossier de donnees de test `build/ryu/p1` (copie des cles, firmware, config ; hors git), passe a Ryujinx par `--root-data-dir`. Tous les tests passent desormais par la.
- [V] **Effet de bord a connaitre** : avant la creation de ce dossier de test, mes lancements dans le vrai dossier Ryujinx ont fait ecrire au jeu des fichiers de sauvegarde BOTW (`bis/user/save/0000000000000002/0` et `/1`, `game_data.sav` de 1 Mo, horodates 19:26). Il n'y avait aucune sauvegarde BOTW avant (copie de 18:47 dans `backups/`). Rien n'a ete supprime.
- [?] Rotation, animation, etat du joueur ; affichage d'un second joueur ; echange entre deux instances : non commences.

## 1 sexies. Phase 1, etape 3 : deux instances echangent leurs positions (2026-11-10/11) - [V]

- [V] Deux instances Ryujinx tournent ensemble **a condition d'avoir chacune son dossier de donnees** (`--root-data-dir`). `tools/new-test-dir.ps1` cree un dossier neuf par test (cles et config copiees, firmware partage par jonction). Leve le blocage "FsNotMounted" de la Phase 0.
- [V] Architecture reseau retenue : un **relais** sur le PC de l'hote (`tools/relay.py`, TCP, lignes de texte), les deux jeux sont clients. Evite `Bind/Listen/Accept` dans le jeu. Protocole : `HELLO <id>`, `POS <id> x y z`, `BYE <id>` ; le client envoie `POS x y z`.
- [V] Client dans le plugin (`net_probe.cpp`) : envoi a 10 Hz, reception sans blocage (`nn::socket::Poll` avec delai 0 puis `Recv`), reconnexion automatique toutes les 3 s, resume dans le log toutes les 5 s. `nn::socket::Poll(pollfd*, n, timeout)` fonctionne sous Ryujinx avec la structure BSD (int, short, short), POLLIN = 1.
- [V] Test `duo3` : J1 et J2 en jeu en meme temps, chacun recoit la position de l'autre (plus de 1000 positions par joueur relayees, valeurs identiques des deux cotes). Preuve : `docs/evidence/2026-11-11_phase1_deux-instances_echange-positions_OK.log`.
- [V] Charge avec deux instances en jeu (chambre de depart) : ~19 % CPU et ~7,7 Go de RAM chacune, GPU 40 %, 9,2 Go de RAM libres sur 32. La barre d'etat de Ryujinx affichait 30 FPS sur les captures d'une instance seule ; FPS a deux instances non releves.
- [V] Reconnexion : le client reessaie bien quand le relais est absent (log "relais injoignable ... nouvel essai toutes les 3 s"). [?] Reprise apres coupure en cours de session : non testee.
- [V] Pieges de test : (1) si une sauvegarde existe deja, l'ecran-titre ne reagit plus au script d'entrees comme sur un dossier neuf -> toujours tester sur dossier neuf ; (2) appuyer sur + pour passer les cinematiques peut ouvrir le menu pause -> le script n'utilise plus que A puis le stick.
- [V] **Limite : je ne peux pas voir l'image du jeu.** Les captures de la fenetre Ryujinx (copie d'ecran GDI et `PrintWindow`, en Vulkan comme en OpenGL, y compris sur le jeu de base 1.0.0 sans plugin) montrent l'interface de Ryujinx mais une zone de jeu noire. La capture integree de Ryujinx (F8) echoue sur la 1.9.0 (nom de fichier invalide, a cause du titre illisible). [?] Je ne sais donc pas si l'image est correcte a l'ecran ; a verifier par l'utilisateur. La barre d'etat reste lisible (FPS).
- [?] Pas d'interpolation, pas de rotation/animation, pas d'acteur distant affiche.

## 1 septies. Phase 1, etape 4 : le joueur distant existe comme acteur (2026-11-11) - [V] sauf l'affichage

### Adresses 1.9.0 pour la creation d'acteur - [V] sur notre dump et par test
Trouvees par la chaine `FldObj_ShootingStar` (rodata `main+0x165e137`), referencee a `main+0x141bef0` par le code de `ksys::world::ShootingStarMgr` ; le code 1.9.0 correspond ligne pour ligne a la source decompilee (`worldShootingStarMgr.cpp`). Outil : `tools/analysis/xref.py`.

| Element | Adresse (relative a main) |
|---|---|
| `ksys::act::ActorCreator::sInstance` (pointeur) | `+0x1e95430` |
| `ksys::act::BaseProcHeapMgr::sInstance` (pointeur) | `+0x1e93868` |
| `BaseProcHeapMgr::getHeap()` | `+0x151cf94` |
| `ActorCreator::requestCreateActor(name, heap, handle, params, map_object, lane)` | `+0x1535b10` |

### Dispositions verifiees en 1.9.0
- [V] `Actor::mMtx` a `+0x398` (meme decalage que la decomp 1.5.0) : le plugin retrouve la position du joueur dans l'acteur `GameROMPlayer` a ce decalage (et aussi a `+0x460`).
- [V] Nom de l'acteur (`BaseProc::mName`) : decalage mesure a l'execution par recherche de "GameROMPlayer" ; le nom relu sur l'acteur cree est correct.
- [V] `BaseProcHandle` {unite, echec} et `BaseProcUnit` {statut a +0, acteur a +0x10, statut 2 = pret} : conformes a la decomp.
- [V] `InstParamPack` construit a la main (cle `@P`, type 4 = Vec3) : accepte par le jeu.

### Fonctionnement
- `input_inject.cpp` : hooks sur `nn::hid::GetNpadState(s)` utilises comme **battement d'image** pour executer notre code dans le fil principal du jeu sans connaitre l'adresse de sa boucle principale.
- `remote_actor.cpp` : automate attente -> demande de creation -> acteur vivant -> recreation si le jeu le detruit. L'acteur est deplace a chaque image en ecrivant la translation de `mMtx`.
- Acteur utilise : `Npc_Kakariko003` (nom present en clair dans l'executable). **Choix provisoire, ce n'est pas le modele de Link.**

### Resultats
- [V] Une instance : acteur cree en 9 images, nom relu `Npc_Kakariko003`.
- [V] Deux instances (`duo4`) : chaque jeu cree l'acteur de l'autre joueur et le deplace selon les positions du relais. Preuve : `docs/evidence/2026-11-11_phase1_acteur-distant_deux-instances_OK.log`.
- [V] Sur plus de 3000 images, le jeu n'a jamais modifie de lui-meme la position de cet acteur entre deux de nos ecritures.

### Ce qui n'est PAS verifie
- [?] **L'affichage.** Je ne peux pas voir l'image du jeu (captures noires, NOTES 1 sexies). Je ne sais pas si le PNJ est visible, s'il est dessine a la position ecrite (son modele ou sa physique peuvent utiliser une autre matrice), ni a quoi il ressemble. A verifier par l'utilisateur.
- [?] Deplacement sans interpolation (positions recues a 10 Hz, appliquees telles quelles) : probablement saccade.
- [?] Rotation, animation, equipement : rien.
- [?] Comportement du PNJ (dialogue, IA, collision avec le joueur), destruction par le jeu quand on s'eloigne, changement de zone, ecran-titre puis rechargement : non testes.
- [?] Plus de 2 joueurs : le plugin ne gere qu'un joueur distant.

## 1 octies. Phase 1, etape 5 : orientation et interpolation (2026-11-11) - [V] par les logs

- [V] Etat transmis : la matrice 3x4 complete de l'acteur du joueur (`Actor::mMtx`, 12 floats). Message `MTX` (texte, provisoire). Les matrices recues sont bien des rotations autour de l'axe vertical (ex. `-0.74 0 0.67 / 0 1 0 / -0.67 0 -0.74`).
- [V] Interpolation (`remote_actor.cpp`) : affichage avec 150 ms de retard entre les deux derniers etats recus (melange lineaire puis renormalisation des lignes de rotation) ; pas d'extrapolation, dernier etat fige au-dela de 2 s. Test `duo5` : ~98 % des images interpolees, pas maximal applique en une image 0,2 m pendant les deplacements, 0 image ou le jeu a deplace l'acteur de lui-meme.
- [V] `session.hpp` : echantillons partages entre le fil reseau et le fil du jeu par un verrou sequentiel (pas de blocage du fil du jeu).
- [?] L'affichage reste non verifie. La capture par duplication de bureau (`tools/capture_dd.py`, dxcam) ne renvoie **aucune image** : le bureau n'est pas rafraichi (ecran en veille pendant l'absence de l'utilisateur). Les captures noires precedentes s'expliquent donc par l'environnement, pas par le jeu. Verification visuelle possible seulement ecran allume.
- [?] Animation : le PNJ n'est pas anime selon l'etat du joueur distant (marche, saut, escalade...). Rien de fait.

## 1 nonies. Validation de la Phase 1 : endurance 31 minutes (2026-11-11) - [V] par les logs

- [V] `run-duo soak1` : deux instances pendant 31 minutes, joueurs qui font des allers-retours (script de test). Aucune erreur du jeu ni exception, ~11 900 etats echanges dans chaque sens, un seul acteur distant cree de chaque cote et jamais invalide, aucune coupure de liaison, memoire stable (~7,8 Go par instance). Preuve : `docs/evidence/2026-11-11_phase1_endurance-31min_deux-instances_OK.log`.
- [?] Critere "se voient bouger" du cahier des charges : etabli par les logs (acteur cree, deplace, oriente), **pas par l'image**.
- [?] Test fait uniquement dans la chambre de depart (les deux joueurs a quelques metres). Monde ouvert, joueurs eloignes, changement de zone : non testes.

## 2. Phase 2 : etat du monde (commencee le 2026-11-11)

### Lecture - [V]
- `ksys::world::Manager` : instance a `main+0x1e57580` (pointeur). `mMgrs` : nombre a `+0x5c0` (9 lus), tableau a `+0x5c8`. `TimeMgr` = `mMgrs[0]`, `WeatherMgr` = `mMgrs[3]` (decomp worldManager.h).
- `TimeMgr` : `mTime` `+0xb8`, `mNewTime` `+0xc0`, `mTimeStep` `+0xc4`, `mBloodMoonTimer` `+0xc8`, `mNumberOfDays` `+0x13c`. Valeurs lues en 1.9.0 : heure 78,750 (= 5 h 15, la constante DefaultTime de la decomp), pas 0,00833 (= DefaultTimeStep), jours 0. Les decalages 1.5.0 sont donc valables en 1.9.0 pour ces champs.
- `WeatherMgr::mWeather` lu a `+0x28` : 0. [?] Non recoupe (une seule valeur observee).
- Unite : 360 = 24 h, 15 par heure.

### Ecriture de l'heure - [V] mecanisme, [?] tenue
- `game::RequestWorldTime` ecrit `mNewTime` ; le jeu l'applique lui-meme a l'image suivante (heure lue = 150,000), comme dans `worldTimeMgr.cpp`.
- Dans la chambre de depart le jeu remet l'heure a 5 h 15 a l'image d'apres (heure figee tant que l'introduction n'est pas passee) et l'heure n'avance pas. **La tenue du reglage et la derive entre deux joueurs ne sont donc pas testables ici.** Preuve : `docs/evidence/2026-11-11_phase2_lecture-monde_essai-heure.log`.

### Synchronisation - code ecrit, [?] non verifiee de bout en bout
- Message `TIME <heure> <jours> <meteo>` envoye une fois par seconde, relaye. `world_sync.cpp` : le joueur au plus petit identifiant fait reference ; les autres demandent un recalage si l'ecart depasse 2 unites (8 minutes de jeu), au plus une fois toutes les ~5 s. Les messages circulent (verifie), mais aucun recalage n'a eu lieu en test puisque les deux heures sont figees a la meme valeur.
- **Pour verifier il faut une sauvegarde sortie du sanctuaire de depart.** Mon script d'entrees ne sait pas en sortir (il faudrait prendre la tablette, ouvrir les portes : navigation a l'aveugle).
- [?] Meteo, lune de sang, nombre de jours : lus/transmis seulement, rien d'applique.

### Synchronisation de l'heure - [V] en zone de depart (2026-11-11, test duo7)
- Outil de test `-DCOOP_TEST_UNFREEZE_TIME` : force en memoire `TimeMgr::mPlayedDemo103Or997` (`+0x14d`) pour que l'heure s'ecoule avant la sortie du sanctuaire. [V] L'heure avance alors de 0,25 par seconde et le minuteur de lune de sang aussi. Ne touche pas aux flags de sauvegarde ; jamais dans un build destine a jouer.
- [V] J2 (demarre 20 s apres J1) detecte l'ecart (2,06 puis 2,27 unites), demande deux recalages, appliques par le jeu ; ensuite les deux heures avancent ensemble avec ~1 unite d'ecart (4 minutes de jeu), sous le seuil de 2. Preuve : `docs/evidence/2026-11-11_phase2_synchro-heure_deux-instances_OK.log`.
- [?] L'ecart residuel vient du delai entre la mesure chez J1 et l'application chez J2 ; non compense.
- [?] Monde ouvert, passage de minuit, changement de jour, nuit de lune de sang, longue duree : non testes.

## 3. Affichage et deplacement du joueur distant (2026-11-11, apres-midi) - [V] a l'ecran

Legende : [V] verifie par test, [S] suppose, [?] inconnu.

### 3.1 Pourquoi les acteurs crees n'etaient pas dessines - [V]
- Constat : les acteurs crees par `ActorCreator::requestCreateActor` avec une poignee (`BaseProcHandle`) existaient dans la liste d'ActorCreator mais n'etaient ni dessines ni soumis a la physique (une pomme et un rocher restaient suspendus a leur point de creation).
- Cause, lue dans la decompilation (`third_party/botw/src/KingSystem/ActorSystem/actBaseProc.cpp`, `finalizeInit_`) : si l'acteur a une unite de creation (`mProcUnit`, donc une poignee), il est mis en sommeil apres son initialisation ; sinon il est reveille. Le reveil d'un acteur a poignee passe par `BaseProcHandle::releaseAndWakeProc`.
- Correction : creation **sans poignee** (`handle = nullptr`, cas prevu par `actBaseProcInitializer.cpp`). Essai `aff1` : etat `Calc` (1) pour tous les acteurs crees, objets soumis a la physique, poule visible a l'ecran.
- Consequence : sans poignee, on retrouve l'acteur par son nom pres du point de creation (`game::FindActor`) et on verifie a chaque image qu'il est encore dans la liste (`game::IsActorListed`).

### 3.2 Liste des acteurs - [V]
- `ActorCreator::mActorList` a `+0x38` de l'instance ; `sead::OffsetList` : sentinelle {prev, next}, nombre a `+0x10`, decalage du noeud dans l'acteur a `+0x14` (mesure : `0x7b8`). 536 acteurs dans le sanctuaire de depart.
- `BaseProc::mName` : tampon a `+0x1c` (mesure sur l'acteur du joueur, "GameROMPlayer"). `BaseProc::mState` a `+0x64` (0 Init, 1 Calc, 2 Sleep, 3 Delete), deduit de la disposition de la decomp et coherent avec les valeurs lues.
- Noms refuses par le jeu : `FldObj_TorchStand` (present en clair dans l'executable mais refuse a la creation). [?] pourquoi.

### 3.3 Deplacer un PNJ - [V]
- Ecrire `Actor::mMtx` (`+0x398`) ne suffit pas pour un acteur reveille : le jeu recalcule la matrice a chaque image (essais `aff1`/`aff2` : la position relue ne bouge pas).
- Un PNJ n'a pas de `mMainBody` (`+0x190` = 0). Sa position vient de son controleur de personnage.
- Chemin retenu, verifie a l'ecran (essai `lv1`, capture `2026-11-11_acteur-distant-affiche-et-deplace.png`) :
  `Actor::mPhysics` (`+0x578`, `phys::InstanceSet`) -> `mCharacterController` (`+0x80`, d'apres `physInstanceSet.h`) -> pointeur vers un `phys::RigidBody` trouve a `+0x8` du controleur (mesure) -> `RigidBody::mMotionAccessor` (`+0xb8`, deduit de la taille 0xD0 de la classe) -> appel virtuel `MotionAccessor::setTransform(mtx, true)` (indice 2 de la vtable, apres les deux fonctions de `SEAD_RTTI_BASE`).
- Aucune adresse de fonction propre a la version n'est utilisee : uniquement des decalages de champs et un appel virtuel. Avant l'appel, le plugin verifie que l'accesseur pointe en retour sur le corps (`+0x8`) et que la vtable et la fonction sont dans le module `main`.
- Fausse piste notee : `InstanceSet + 0xf8` est `mNavMeshCharacter` ; il contient une copie de la position, y ecrire n'a aucun effet (essai `ex1`).
- Plantage rencontre (essai `ex2`) : balayer les pointeurs du controleur sans verifier qu'ils sont mappes. Corrige par un controle `svcQueryMemory` pendant la recherche, faite une seule fois par controleur.

### 3.4 Sortie du sanctuaire de depart par le pilote - [V] a l'ecran
Coordonnees relevees par la liste d'acteurs (x, y, z) :
- Socle de la tablette `FldObj_DownloadTerminal_A_02` : (-1124.96, 237.27, 1903.15). Se placer vers (-1125.2, 1904.1), face au socle, « Examine » apparait.
- Porte `Obj_StartPointShutter` : (-1118.54, 237.44, 1900.10). Second socle `FldObj_Terminal_A_01` : (-1096.05, 235.27, 1879.34). Porte `Obj_StartPointShutter_B` : (-1096.76, 235.37, 1873.20).
- Les boites de dialogue (objet obtenu, « Authenticating… ») se ferment avec B ; A seul ne suffisait pas.
- Apres l'escalier, mur a escalader vers (-1070.2, 241.3, 1845.3) : sauter (X) contre le mur, puis stick vers le haut. Sortie a l'air libre vers (-1066.7, 249.1, 1831.0).
- Sauvegarde de test en monde ouvert : `build\ryu\t_lv1` (position (-1024.48, 252.64, 1799.95)).

### 3.5 Deux instances en monde ouvert - [V] a l'ecran
- Essai `duo8` : les deux instances chargent la sauvegarde, chaque joueur voit le personnage de l'autre (captures `2026-11-11_duo_monde-ouvert_vue-joueur1.png` et `..._vue-joueur2.png`). 30 FPS affiches sur les deux fenetres.
- Essai `fin1` : le joueur 2 tombe d'une falaise (mort, ecran « Game Over ») ; cote joueur 1 l'acteur devient invalide puis est recree. Relais arrete 12 s puis relance : les deux jeux se reconnectent seuls (`2026-11-11_duo_recreation-acteur_et_reconnexion.log`).
- Heure : le joueur 2 est recale sur le joueur 1, mais l'heure du joueur 1 reste figee a 115,608 dans cette sauvegarde. [?] cause ; [S] la cinematique d'arrivee sur le plateau n'a pas ete declenchee par le trajet du pilote, et le jeu ne fait pas avancer l'heure avant (cf. `mPlayedDemo103Or997`, section 2).

### 3.6 Fichier de configuration - [V]
- `nn::fs::MountSdCardForDebug` renvoie 0x320002 sous Ryujinx pour ce jeu : la carte SD n'est pas utilisable (essai `cfg1`).
- Retenu : un fichier `botw-coop.txt` dans le dossier `romfs` du mod, lu par `nn::fs::OpenFile("content:/botw-coop.txt")` ; les quatre fonctions de fichier sont resolues par nom (elles figurent dans la table d'import de `main`). Ryujinx journalise « Replaced 1 file(s) over 1 mod(s) » ; pas de ralentissement visible au demarrage.
- Verifie : adresse lue et appliquee (essai `cfg2`, port volontairement faux), connexion par l'adresse LAN du PC avec le relais lance en `--host <adresse LAN>` (essai `cfg3`). Preuve : `2026-11-11_config-relais_romfs_et_LAN.log`.

### 3.7 Captures d'ecran - [V]
- `tools/capture_dd.py` (dxcam, duplication de bureau) fonctionne quand l'ecran est allume. Le pilote demande a Windows de garder l'ecran allume pendant un plan (`SetThreadExecutionState`).
- Les captures prennent ce qui est a l'ecran : une fenetre posee par-dessus (par exemple la demande du pare-feu) masque le jeu.

## 4. Phase A (stabilite) et debut de Phase B (2026-11-11, soir)

Plan et architecture : `docs/AUDIT_ET_ARCHITECTURE.md`. Legende : [V] verifie par test, [D] lu dans la decomp 1.5.0, [S] suppose, [?] inconnu.

### 4.1 Lectures protegees et mesure par image - [V]
- `game::CanReadMemory` : `svcQueryMemory` avec un cache de 8 plages, vide toutes les 600 images. Utilise pour le joueur, le gestionnaire du monde, la liste d'acteurs, le controleur du personnage distant et les drapeaux.
- Mesure dans le fil du jeu, bilan toutes les 900 images (`[botw-coop] perf`).
- Essai `soak4` : 5 minutes, deux instances, monde ouvert, 42 deplacements aleatoires par joueur. Intervalle moyen 33,3 ms (30,0 images/s) sur les deux jeux ; travail du plugin 0,19 a 0,27 ms par image en moyenne, 4,4 ms au pire (avec la lecture des drapeaux) ; aucun plantage, aucun acteur invalide, aucune lecture refusee. Preuve : `2026-11-11_phaseA_endurance-5min_perf.log`.
- L'endurance de 30 minutes n'a pas ete refaite (choix de l'utilisateur : trop long).
- Au demarrage, pendant les chargements, la cadence descend vers 23-26 images/s avec deux instances (essai `soak2`).

### 4.2 Identifiant commun des objets de carte - [V]
- `Actor::mHashId` est bien a `+0x640` en 1.9.0. Essai `fl1` : sur 54 acteurs presents dans les deux jeux (meme nom, meme position), les 54 ont le meme identifiant ; 40 sont non nuls (objets places sur la carte), 14 nuls (crees en jeu). Preuve : `2026-11-11_phaseB_hashid-identiques-deux-instances.log`.

### 4.3 Drapeaux de sauvegarde (GameData) - lecture [V], ecriture non commencee
- `ksys::gdt::Manager::sInstance` : pointeur a `main+0x1e3b188` en 1.9.0. Methode : la chaine "GameDataHeap" n'est referencee que par `Manager::init` (`main+0x112b150`), appelee une fois (`main+0x127e88c`) avec `x0 = *[*[main+0x1d66478]]`.
- Dans l'objet Manager, deux pointeurs consecutifs vers des `TriggerParam` : `+0xbf8` (mFlagBuffer1) et `+0xc00` (mFlagBuffer). Mesure : les drapeaux du premier sont des objets-relais (autre vtable) qui pointent chacun vers le vrai drapeau du second. Les valeurs sont dans le second.
- `TriggerParam` : tableau des booleens a `+0x8` (`sead::PtrArray` : nombre, capacite, pointeurs). **42 031 drapeaux booleens.**
- `Flag<bool>` (0x18 octets) : vtable, `mType` `+0x8`, `mProperties` `+0x9`, `mConfig` `+0xa` (bit 0 = valeur initiale, bits hauts = categorie), `mValue` `+0xb`, `mHash` `+0xc`. Le hachage a `+0xc` concorde avec la methode virtuelle `getHash()` sur 64 drapeaux sur 64.
- Le hachage est le CRC32 du nom [V] : parmi les 24 drapeaux qui ont change pendant l'essai `fl5`, 15 noms sont retrouves parmi les chaines de l'executable, dont `IsGet_Obj_DRStone_Get`, `Open_StartPoint`, `IsPlayed_Demo103_0`, `IsGet_PortableUnit`, `WM_DaytimeFlag`.
- Detection des changements par balayage complet deux fois par seconde : 27 changements journalises au chargement de la sauvegarde et pendant un deplacement. Preuve : `2026-11-11_phaseB_drapeaux-lus-et-changements.log`.
- [?] 1 523 des 42 031 « booleens » ont une valeur autre que 0 ou 1. Non explique ; a comprendre avant toute ecriture.
- [?] Les noms des autres drapeaux ne sont pas dans l'executable (ils viennent des donnees du jeu). Pour choisir lesquels partager, il faudra soit les proprietes du drapeau (`mProperties` : sauvegarde, lie a un evenement, type de remise a zero), soit une liste de noms.
- Correction d'une supposition de la section 3.5 : `IsPlayed_Demo103_0` passe a 1 au chargement de la sauvegarde de test. Le gel de l'heure du joueur 1 ne s'explique donc pas par cette cinematique non jouee. [?] cause.

### 4.4 Partage des drapeaux entre les deux joueurs - [V] sur un cas, effets partiels
- Regle actuelle (`flags.cpp`) : un drapeau booleen qui passe de 0 a 1, marque « sauvegarde » et « modifiable » (`mProperties` bits 0x4 et 0x2), est envoye a l'autre joueur (`FLAG <hachage> 1`), qui le met a 1 en ecrivant `mValue`. Jamais de remise a 0. Exclus : une liste de drapeaux propres a chaque joueur (`IsSaveByAuto`, `FirstTips`, `WM_DaytimeFlag`...) et tout drapeau vu repasser de 1 a 0 pendant la session. A l'arrivee d'un joueur, chacun renvoie ses drapeaux partages deja a 1.
- Essai `fs1` : J1 charge la sauvegarde en monde ouvert, J2 commence une nouvelle partie. J2 recoit 6 drapeaux, dont `IsGet_Obj_DRStone_Get`, `IsGet_PortableUnit`, `PortableUnit_PowerOn`, `Open_StartPoint`, `IsPlayed_Demo102_0`. **Effet visible** : au reveil, le Link de J2 porte deja la tablette a la ceinture et la mini-carte est affichee, sans avoir touche le socle (capture `2026-11-11_phaseB_drapeaux-partages_J2-nouvelle-partie-a-la-tablette.png`).
- **Limite constatee sur la meme capture** : la porte de la salle reste fermee et le socle montre encore la tablette. Les acteurs deja charges ne relisent pas leur drapeau. Il faudra agir sur l'acteur lui-meme (Phase C) ou attendre un rechargement de la zone.
- [?] Effets de bord d'un drapeau pose « dans le dos » du jeu : la suite de l'introduction de J2 n'a pas ete jouee apres reception. A tester.
- [?] Aucune liste fiable des drapeaux a ne pas partager : la regle par proprietes laisse passer tout ce qui est sauvegarde, y compris de possibles drapeaux personnels (objets possedes, tutoriels).
- Protocole : encore le format texte par le relais ; pas d'accuse de reception ni de numero de sequence.

## 5. Phase C, premiere tranche : ramassage d'un objet de carte (2026-11-11, soir)

### 5.1 Detruire un acteur - [V]
- `BaseProc::deleteLater` est a `main+0x1514bac` en 1.9.0. Trouvee par `tools/analysis/find_baseproc.py` (forme tiree de la decompilation 1.5.0, `actBaseProc.cpp` : test de `mState` a +0x64 puis appel virtuel a l'indice 11) ; 127 appelants. `game::DeleteActor` l'appelle avec la raison 0.
- Verifie en jeu (essai `c1`) : deux `Weapon_Sword_044` detruits sur demande disparaissent de la liste d'ActorCreator du joueur (6 armes listees avant, 4 apres), sans plantage.

### 5.2 Comment le jeu note un ramassage - [V] sur une arme
- Quand J1 ramasse la branche `Weapon_Sword_044` de HashId `0x78bb189f`, deux drapeaux passent de 0 a 1 : `0x6ca64187` et `0x3803a6a7`. Par calcul CRC32 : `0x6ca64187` = `MainField_Weapon_Sword_044_2025527455` (nom d'acteur + HashId en decimal) et `0x3803a6a7` = `IsGet_Weapon_Sword_044`. Les deux sont deja envoyes par le partage des drapeaux (section 4.4).
- [?] Le format `MainField_<acteur>_<HashId>` n'est mesure que sur cette arme, dans le monde principal. Sanctuaires, donjons, ressources (`Item_`), ennemis : non mesures. Le prefixe change probablement hors du monde principal ; je ne peux pas le confirmer.
- Une arme ramassee ne disparait pas de la liste des acteurs chez celui qui la ramasse : le meme acteur reste vivant (arme en main) et son `mMtx` garde l'ancienne position. La premiere version du module (detection « l'acteur n'est plus dans la liste ») ne voyait donc pas le ramassage, et elle a produit deux fausses disparitions quand un joueur s'est eloigne (objets sortis du rayon de suivi). **Abandonnee.**

### 5.3 Replication - [V] sur un cas
- `objects.cpp` : quand un drapeau est mis a 1 sur demande de l'autre joueur, on parcourt une fois la liste des acteurs, on calcule pour chaque acteur a HashId non nul le CRC32 de `MainField_<nom>_<HashId>`, et on detruit celui qui correspond. Si l'acteur n'est pas charge, rien a faire : le jeu lit le drapeau au chargement de la zone ([S], comportement normal du jeu, non teste ici).
- Essai `c2` (deux instances, sauvegarde `t_lv1`) : J1 ramasse la branche en (-1024.63, 251.40, 1812.55). Chez J2 : drapeau recu, « Weapon_Sword_044 ramasse par l'autre joueur -> retire ici », liste des armes de 6 a 5 (la branche a cette position n'y est plus). A l'ecran : J2 place a 1 m de l'emplacement n'a plus l'invite « Take », alors qu'elle s'affichait a 3 m avant ramassage (essai `c1`). Preuves : `2026-11-11_phaseC_ramassage-replique_deux-instances.log`, `..._avant_J2-voit-la-branche.png`, `..._J1-ramasse-la-branche.png`, `..._apres_J2-branche-absente.png`.
- Non teste : champignon ou autre ressource (l'essai a ete lance, J1 n'est pas arrive a l'objet, le PC tournait a 6-12 images/s a cause d'un autre jeu), coffres, ennemis tues, objet ramasse par les deux joueurs en meme temps, objet lache puis repris.
- [?] `IsGet_<objet>` est partage lui aussi : J2 ne verra sans doute pas la fenetre de description a son premier ramassage de ce type d'objet. A decider (drapeau plutot personnel).
- L'objet ramasse n'est pas donne a l'autre joueur (inventaires individuels, decision D2) : il disparait seulement de son monde.

### 5.5 Le relais devient le serveur d'etat de la session (2026-11-11, nuit) - [V] sur un scenario
Idee de l'utilisateur : un serveur que les deux joueurs rejoignent, pour simplifier les synchronisations. Le relais (`tools/relay.py`) jouait deja ce role pour le transport ; il garde maintenant l'etat partage.
- **Memoire** : le serveur retient tous les drapeaux partages deja a 1 (jamais remis a 0, decision D6). Un drapeau n'est retransmis que la premiere fois qu'il est annonce : le premier joueur qui l'annonce gagne, les doublons sont ignores. Avec `--state fichier.json` la memoire survit a un redemarrage (verifie : 32 drapeaux ecrits puis relus par un serveur relance).
- **Etat complet a l'entree en jeu** : ~5 s apres que la position du joueur est connue (ou apres une reconnexion en jeu), le plugin envoie `STATE` ; le serveur repond par tous ses drapeaux (`FLAG 0 <hachage> 1`, 100 lignes par quart de seconde) puis `STATEEND <n>`. Le plugin renvoie de son cote ses drapeaux partages. L'ancien mecanisme (renvoi de tout a chaque nouveau joueur distant) est supprime.
- **Defaut trouve et corrige (essai `c3`)** : un drapeau recu a l'ecran-titre etait mis a 1 puis ecrase par le chargement de la sauvegarde (journal : `6ca64187 1 -> 0`), et ce passage 1 -> 0 le classait a tort comme « drapeau qui bascule », donc refuse ensuite. Maintenant, hors jeu, le plugin n'applique rien, n'envoie rien et n'apprend aucune bascule.
- **Second defaut (essai `c4`)** : la position du joueur est connue alors que le monde charge encore ; la liste des acteurs est vide a ce moment (journal : « 0 acteurs parcourus »), donc l'objet deja ramasse par l'autre n'etait pas retire, et le jeu le creait quand meme ensuite ([S] le jeu avait deja decide du placement avant que le drapeau soit pose). Correction : `objects.cpp` reessaie toutes les 2 s pendant ~60 s.
- **Essai `c5`, joueur arrive en retard** : J1 ramasse la branche pendant que J2 est a l'ecran-titre. J2 charge sa partie : etat demande, 32 drapeaux recus, `6ca64187` mis a 1, branche retiree 27 s plus tard (au 7e parcours) ; sa liste d'armes compte 5 branches au lieu de 6. Preuve : `2026-11-11_serveur-etat_arrivee-tardive_et_deconnexion.log`.
- **Deconnexion** : quand le joueur distant part (`BYE`) ou que la liaison tombe, son personnage est detruit (`game::DeleteActor`) et sera recree a son retour. Essai `c5` : processus de J1 arrete, J2 journalise « personnage retire », `Npc_Kakariko003` n'est plus dans sa liste. Captures : `2026-11-11_serveur_J2-voit-J1.png`, `..._J1-parti-personnage-retire.png`.
- Limites : le serveur ne connait que des hachages, pas le sens des drapeaux ; l'heure n'est pas encore arbitree par lui (toujours J2 recale sur J1) ; pas d'arbitrage avant ramassage (deux joueurs qui prennent le meme objet au meme instant l'obtiennent tous les deux) ; protocole texte sans accuse de reception ; l'essai de ramassage en direct (les deux en jeu) n'a pas ete refait avec cette version, seule l'arrivee tardive l'a ete ; non teste a plus de deux joueurs.
- [?] « En jeu » est deduit de la position du joueur, qui est deja renseignee pendant l'ecran de chargement (capture de l'essai `c5` : roue de chargement alors que la position est lue). Un vrai signal « monde charge » reste a trouver.

### 5.6 Heure distribuee par le serveur, ramassage en direct d'une arme et d'une ressource (essai `c6`) - [V]
- **Heure** : le serveur choisit un joueur de reference (le premier a annoncer son heure ; s'il part, le suivant) et redistribue son heure aux autres sous l'identifiant 0. Le plugin n'accepte plus que l'heure venant du serveur. Essai `c6` : « joueur 1 : devient la reference de l'heure » ; J2 journalise « heure locale 85.87, heure de J0 115.38 -> recalage n.1 », puis un recalage toutes les ~18 s. Le changement de reference au depart du joueur 1 n'a pas ete teste.
- [?] L'heure de J1 reste figee a 115,59 dans cette sauvegarde alors que celle de J2 avance entre deux recalages. Cause toujours inconnue (voir 4.3).
- **Ramassage en direct** (les deux joueurs en jeu, version avec serveur) : J1 ramasse la branche puis le champignon `Item_Mushroom_E` en (-1028.88, 249.63, 1841.00). Chez J2 : « Weapon_Sword_044 ... retire ici », « Item_Mushroom_E ramasse par l'autre joueur (drapeau f86167a4) -> retire ici » ; sa liste passe de 14 a 12 objets (6 -> 5 branches, 8 -> 7 champignons, les deux positions ramassees absentes). Le format `MainField_<acteur>_<HashId>` est donc verifie aussi pour une ressource `Item_`. Preuve : `2026-11-11_phaseC_ramassage-en-direct_arme-et-ressource_heure-serveur.log`.
- Toujours non testes : coffres, ennemis tues (aucun ennemi pres du point de depart de la sauvegarde de test), sanctuaires.
- **Gene constatee** : le personnage du joueur distant etant un PNJ (`Npc_Kakariko003`, « Koko »), un appui sur A a cote de lui ouvre son dialogue et bloque le joueur (arrive au pilote pendant l'essai). Corrige le 2026-11-12, voir 5.7.
- Une fenetre de tutoriel du jeu (« Check Sheikah Slate ») s'est affichee chez J1 en debut d'essai. [?] Je ne sais pas si elle vient du jeu seul ou d'un drapeau partage.

### 5.7 Invite « Parler » du personnage distant retiree (2026-11-12, essais `a1` a `a3`) - [V] a l'ecran
- La classe `ksys::act::Attention` n'est pas decompilee (`actAttention.cpp` vide). Sources utilisees : `Actor::mAttention` a `+0x5d8` (`actActor.h`), `res::AttClientList::Client` (0xa8 octets, `client` a `+0xa0`) et `res::AttClient` (`mAttType` puis `mActionCode` apres `ParamIO` 0x278 et `Resource` 0x38, donc `+0x2b0` et `+0x2b4`), enumerations `AttType` / `AttActionCode` (`actAttention.h`).
- **Mesure (essai `a1`/`a2`, option `-DCOOP_ATT_DUMP`)** sur `Npc_Kakariko003` : dans l'objet pointe par `mAttention`, nombre d'entrees a `+0x10` (4), pointeur du tableau a `+0x18` (= objet + 0x68), 0x68 octets par entree, `entree+0x0` = acteur, `entree+0x8` = `Client*`. Les quatre entrees lues : (type 0 Action, code 0x1800001 Talk), (type 1 Lock, Talk), (type 0 Action, 0x1800003 Awake), (type 1 Lock, Awake). Les codes lus tombent dans l'enumeration, ce qui confirme les decalages de `AttClient` sur 1.9.0.
- **Correction** : `game::DisableActorAttention` met le nombre d'entrees a 0 pour l'acteur du joueur distant seulement (rien n'est change dans les ressources partagees : le vrai PNJ du village garde son dialogue). Controle avant ecriture : nombre entre 0 et 16, tableau situe juste apres l'objet. Applique a chaque image depuis `remote_actor.cpp`.
- **Verifie** : essai `a2`, avant : invite « A Talk » et fleche au-dessus du PNJ ; apres : plus d'invite ni de fleche, deux appuis sur A sans effet, le joueur repart (captures `2026-11-12_parler_avant_invite-affichee.png`, `..._apres_invite-retiree.png`). Essai `a3`, deux instances, build normale : J2 a 0,9 m face au personnage de J1, pas d'invite, deux appuis sur A, J2 repart (`..._deux-instances_J2-face-a-J1_sans-invite.png`). Journal : `2026-11-12_parler_mesure-attention_et_coupure.log`.
- **Destruction de l'acteur modifie** : sans plantage dans les trois cas rencontres : Game Over puis rechargement (plusieurs fois, pilote tombe de la falaise), deconnexion du joueur distant (`DeleteActor`), recreation.
- Le jeu ne retablit pas le nombre d'entrees (une seule ecriture a suffi pendant ~1 min dans l'essai `a2`).
- [?] Non teste : verrouillage ZL sur le personnage (les entrees Lock sont retirees aussi, donc [S] plus de verrouillage) ; effet sur un autre acteur que `Npc_Kakariko003`.
- Reste vrai : le personnage a une collision (le pilote qui le contourne est devie) et l'IA du PNJ continue de tourner.
- La fenetre « Check Sheikah Slate » est reapparue avec une seule instance et sans autre joueur (essai `a2`) : elle vient donc du jeu seul (tutoriel de cette sauvegarde), pas d'un drapeau partage. Elle se ferme avec B.
- Outil : en `-DCOOP_TEST_SPAWN`, le personnage de test est maintenant fixe (3 m a l'est du point d'entree en jeu) au lieu de suivre le joueur.
- Piege du pilote : apres un rechargement, l'orientation de camera memorisee par `drive.py` n'est plus fiable ; sonder par un petit `push 0 1 0.4` avant un `goto`. La falaise est a ~7 m au sud du point de depart.

### 5.8 Coffres (2026-11-12, essai `b1`) - [V] pour l'arrivee tardive, [?] en direct
- Reperage depuis le point de depart de `t_lv1` (liste d'acteurs etendue : au-dela de 80 m, seulement `Enemy_*` et `TBox_*` jusqu'a 500 m) : coffres `TBox_Field_Stone` en (-1111.83, 237.36, 1894.35) [hash 42e56c4a] et (-1113.03, 237.33, 1890.58) [hash 4f9636c3] dans le sanctuaire de depart, (-1064.04, 205.01, 1785.11) au pied de la falaise ; `TBox_Field_Iron` (-1038.70, 247.30, 2032.61) ; `TBox_Field_Enemy` (-1200.99, 193.10, 1628.90). Ennemis : `Enemy_Bokoblin_Junior` isole en (-880.00, 209.79, 1805.00), trois en (-951, 238, 1956), trois en (-1147, 256, 1771), camp vers (-1211, 188, 1640), `Enemy_Golem_Junior` (-1087.75, 179.17, 1663.18).
- **Mesure** : J1 ouvre le premier coffre (« Well-Worn Trousers »). Drapeaux passes a 1 et restes a 1 : `985be8e9` = CRC32(`MainField_TBox_Field_Stone_1122331722`) (1122331722 = 0x42e56c4a, le HashId du coffre) et `fd7b0f07` = CRC32(`IsGet_Armor_043_Lower`), plus `d4daf976` et `8f5495fe` (noms non retrouves). **Le format `MainField_<acteur>_<HashId>` vaut donc aussi pour un coffre.** L'acteur du coffre reste dans la liste apres ouverture.
- **Arrivee tardive** : J2 entre en jeu apres l'ouverture, recoit l'etat du serveur (34 drapeaux) ; « TBox_Field_Stone ramasse par l'autre joueur (drapeau 985be8e9) -> retire ici » au 4e parcours ; sa liste ne contient plus ce coffre. Preuves : `2026-11-12_phaseC_coffre-ouvert_drapeaux_et_arrivee-tardive.log`, `..._J1-ouvre-le-coffre.png`.
- **Limite de conception** : chez l'autre joueur le coffre est *retire* (il disparait), il n'est pas montre ouvert. Pas de duplication du contenu, mais ce n'est pas le rendu voulu. [S] Avec le drapeau deja a 1 avant la creation des acteurs, le jeu le creerait ouvert ; non verifie.
- [?] Ouverture en direct (les deux en jeu) non testee pour un coffre : le pilote n'a pas reussi a se placer devant le second coffre (piece encombree, 6 a 15 images/s pendant que l'utilisateur jouait). Le chemin de code est le meme que pour les ramassages en direct deja verifies (5.6).
- Position pour ouvrir le premier coffre : (-1112.08, 237.39, 1893.10), face au sud (+z) ; le coffre s'ouvre par sa face nord. Les coffres sont sur un rebord a y = 237,3 ; depuis le creux (y = 235,3) il faut grimper (`adv -1 0.2 5 X`).
- Ennemis tues : non mesure (il faut un combat pilote).

### 5.9 Relais : identifiants et essais automatiques (2026-11-12) - [V]
- Defaut trouve pendant l'essai `b1` : chaque appel de `drive.py` prenait un identifiant de joueur ; un joueur lance apres coup recevait le numero 21 et les commandes « joueur 2 » ne lui arrivaient pas. Correction : le relais donne le plus petit identifiant libre, et le pilote s'annonce par `PILOT` (identifiant >= 1000, depart non annonce aux joueurs).
- `tools/test_relay.py` : 19 verifications sans le jeu (faux joueurs sur un port local) : identifiants, retransmission, drapeaux (doublon, valeur 0), etat complet, horloge de session, **releve de l'horloge quand le joueur de reference part**, pilote hors numerotation, memoire sur disque relue apres redemarrage. Sortie : `2026-11-12_relais_essais-automatiques.log` (23 verifications depuis l'ajout de 5.10). La releve de l'horloge est donc verifiee cote serveur ; pas encore observee avec deux jeux.

### 5.10 Ennemis : drapeaux « lune de sang » ; signal « monde pret » (2026-11-12, essais `e1`, `e2`)
- **Mesure sans combat (essai `e1`)** : `objects::LogActorFlags` cherche, pour chaque ennemi et coffre charge, le drapeau `MainField_<acteur>_<HashId>` dans la table des booleens. Resultat : il existe pour les 13 ennemis charges (`Enemy_Bokoblin_Junior`, `Enemy_Bokoblin_Guard_Junior`, `Enemy_Golem_Junior`) et les 4 coffres. Proprietes lues (`FlagProperties::mFlags`, `gdtFlag.h`) : ennemis 0x27 ou 0x37, coffres 0x07 ou 0x17. Les bits 5 a 7 portent le `ResetType` : **1 = `ResetOnBloodMoon` pour les ennemis, 0 = jamais pour les coffres**. Preuve : `2026-11-12_phaseD_drapeaux-des-ennemis-et-coffres.log`.
- Ce drapeau passe a 1 a la mort de l'ennemi : verifie le 2026-11-13 (5.11, mort par chute). Les sous-acteurs du golem (`Enemy_Golem_Upper_Arm_L`...) n'ont pas de HashId.
- **Consequence traitee dans le code** : un drapeau « lune de sang » n'est pas acquis pour toujours. Avant, son retour a 0 l'aurait classe « qui bascule » (plus jamais partage) et le serveur l'aurait garde a 1 indefiniment (ennemi retire a tort chez un joueur arrivant apres la lune de sang). Maintenant : le plugin l'annonce par `FLAGR <hachage> 1`, et `FLAGR <hachage> 0` quand il revient a 0 chez lui ; le serveur le range a part (`moon_flags`), le donne dans l'etat complet, et l'oublie a la remise a zero, sans rien imposer aux autres mondes (D6). Cote serveur : verifie par `tools/test_relay.py`. Cote jeu : **non verifie** (ni mort d'ennemi ni lune de sang observees).
- **Signal « monde pret »** (`game::IsWorldReady`) : en jeu, position connue, et acteur du joueur present dans la liste d'ActorCreator a l'etat Calc depuis 30 images. Utilise pour l'echange des drapeaux et la demande d'etat complet. Essai `e2` : « pret » au chargement initial ; au Game Over « plus pret » ; apres Continue « pret », etat redemande au serveur (29 drapeaux), et aucun passage 1 -> 0 journalise (dans l'essai `a2`, avant ce signal, quatre drapeaux etaient vus 1 -> 0 -> 1 au rechargement et classes a tort « qui basculent »). Preuve : `2026-11-12_monde-pret_game-over_et_rechargement.log`.
- **Moitie « reception » verifiee (essai `e3`)** : un faux joueur (script Python connecte au relais) envoie `FLAGR d9009fe1 1` (le Bokoblin isole en (-880, 210, 1805)). Dans le jeu : « drapeau recu : n.35635 hachage=d9009fe1 mis a 1 », 673 acteurs parcourus, « Enemy_Bokoblin_Junior ... -> retire ici » ; la liste passe de 10 a 9 `Enemy_Bokoblin_Junior`, celui-la absent. Le serveur journalise « drapeau de lune de sang d9009fe1 a 1 ». Preuve : `2026-11-12_phaseD_ennemi-annonce-vaincu_retire-ici.log`. Reste non verifie : que la mort reelle d'un ennemi pose bien ce drapeau, et le comportement a la lune de sang. L'ennemi est retire sans animation ni butin.
- Limite : « pret » arrive alors que la roue de chargement est encore affichee (capture de l'essai `e2`) ; les objets de carte ne sont peut-etre pas tous crees a cet instant, donc le reessai de `objects.cpp` (60 s) reste necessaire.

### 5.11 Mort reelle d'un ennemi, sans combat : chute provoquee (2026-11-13, essais `k1` a `k4`) - [V] de bout en bout
But : obtenir une mort decidee par le jeu sans piloter un combat (la sauvegarde de test n'a qu'une branche). Outil de test : `drive.py ... drop` (bit 62 de PAD, build `-DCOOP_REMOTE_PAD`) -> `game::DropNearestEnemy` place le `Enemy_Bokoblin*` de carte le plus proche 40 m au-dessus du joueur, 6 m plus loin en z, le maintient 20 images, puis le lache.
- Trois methodes sans effet (essais `k1` a `k3`, preuve `2026-11-13_essai-chute-ennemi_deplacement-refuse.log`) : ecrire `Actor::mMtx` (une fois, puis a chaque image pendant 60 images) ; `setTransform` sur le corps de +0x190 (`mMainBody` = 0 pour cet ennemi, rc=-1) ; `setTransform` sur le corps de +0x198 (`mTgtBody`, rc=0 mais l'acteur reste a sa place). Mesure au passage : la position de l'ennemi figure a 12 endroits (acteur +0x398 et +0x478, objets pointes depuis +0x4e0, +0x550, +0x578, +0x668, +0x678, +0x6a0).
- **Methode qui marche (essai `k4`)** : `SetActorCharacterPos`, celle du personnage distant (corps trouve dans le controleur de personnage, `mPhysics` +0x80, corps a +0x8). rc=1 ; fin du maintien : l'acteur est en (-1024.42, 292.06, 1806.09), donc bien deplace.
- **Resultat (essai `k4`, deux instances)** : 4,2 s apres le lacher, chez le joueur 1 : « drapeau change : hachage=09ac3cb2 0 -> 1 (envoye, lune de sang) ». 09ac3cb2 = CRC32 de `MainField_Enemy_Bokoblin_Junior_1384488657` (HashId 0x52859ed1 en decimal ; recalcule en Python). Relais : « drapeau de lune de sang 09ac3cb2 a 1 ». Joueur 2 : « drapeau recu ... mis a 1 » puis « Enemy_Bokoblin_Junior ... (drapeau 09ac3cb2) -> retire ici », 8 ms plus tard. Preuve : `2026-11-13_phaseD_ennemi-mort-reelle_drapeau_et_retrait-chez-l-autre.log`.
- Donc **verifie** : la mort reelle d'un ennemi de carte pose son drapeau `MainField_<acteur>_<HashId>`, le plugin l'annonce comme drapeau « lune de sang », et l'autre monde retire l'ennemi. Reserve : la mort est une chute, pas un coup d'arme ; [S] le jeu pose le meme drapeau dans les deux cas.
- Observation : apres la mort, un acteur du meme HashId reapparait dans la liste a sa position de carte, a l'etat 0 (Init), **dans les deux mondes** (drapeau lu a 1). Les ennemis lointains sont aussi a l'etat 0 (7 sur 10 dans la liste de l'essai) : [S] c'est l'etat « prepare, pas actif » des acteurs de carte. **Non verifie** : que cet ennemi ne redevient pas actif quand un joueur s'approche (pas de capture, ecran eteint pendant l'essai).
- Toujours non verifie : comportement a la lune de sang ; butin de l'ennemi (rien n'est donne au joueur 2).
### 5.12 Heure : le « gel » explique ; horloge de session tenue par le serveur (2026-11-13, essais `k5`, `k6`)
- **Cause du gel a 115,608 (essai `k5`)** : ce n'etait pas propre au joueur 1. Dans la sauvegarde de test, l'heure avance de 85,87 a 115,608 chez **les deux** joueurs (environ 2 minutes), puis s'arrete chez les deux, ainsi que le minuteur de lune de sang. Un appui sur B la fait repartir chez les deux. C'est le message d'aide du jeu (« ardoise Sheikah », vu sur les captures des essais precedents) qui s'ouvre tout seul a ce moment : **tant qu'un message du jeu est ouvert, l'heure de ce joueur ne s'ecoule pas**. Rien a voir avec le mod. Les hypotheses des sections 3.5, 4.3 et 5.6 (cinematique non jouee) sont ecartees. Preuve : `2026-11-13_heure_gel-explique_message-du-jeu-ouvert.log`.
- **Defaut que cela revelait** : avec « un joueur de reference », quand ce joueur avait un menu ou un message ouvert, son heure arretee etait imposee aux autres (recalages repetes vers l'arriere). Contraire a D5 (pas de pause globale).
- **Correction (`tools/relay.py`)** : le serveur tient l'heure de la session en unites absolues (jours x 360 + heure). Elle ne recule jamais. Un `TIME` plus avance que l'heure de session la fait avancer et est redistribue aux autres ; un `TIME` en retard est ignore. L'heure de session est donnee dans l'etat complet et gardee dans le fichier `--state`. Le plugin n'a pas change. `tools/test_relay.py` : 26 verifications, dont le joueur en retard ignore, le plus avance qui prend la main, le passage de minuit. Sortie : `2026-11-13_relais_essais-automatiques.log`.
- **Verifie a deux instances (essai `k6`)** : les deux joueurs s'arretent a 115,608 (message ouvert). B chez le joueur 2 seul : son heure repart et monte jusqu'a 133,9 en 70 s sans jamais etre ramenee en arriere (aucun recalage chez lui). Pendant ce temps le joueur 1, toujours en pause, est recale 8 fois vers l'avant (115,60 -> 133,54) : l'ecriture de l'heure est appliquee meme message ouvert. B chez le joueur 1 : les deux avancent ensemble, ecart sous 0,25. Preuve : `2026-11-13_heure_un-joueur-en-pause-ne-retient-plus-l-autre.log`.
- Limites : le minuteur de lune de sang n'est pas partage et diverge (47,7 contre 64,7 a la fin de l'essai `k6`) ; un joueur qui charge une sauvegarde plus avancee (ou qui dort pres d'un feu) fait avancer l'heure de tous, c'est voulu mais non teste ; le compteur de jours n'est pas ecrit chez les autres (seule l'heure du jour l'est).
### 5.13 Minuteur de lune de sang : transmis, mais l'ecrire est sans effet (2026-11-13, essai `k8`) - ECHEC partiel
- Le message `TIME` porte maintenant une 4e valeur facultative : `TimeMgr::mBloodMoonTimer` (+0xc8) du joueur. Le serveur la transmet telle quelle (verifie par `tools/test_relay.py`) et le plugin la recoit (`session::g_RemoteWorld.m_BloodMoonTimer`).
- Essai `k8` : le plugin ecrivait cette valeur dans son propre `TimeMgr` +0xc8 quand celle de la session etait en avance de plus de 3 unites. **Sans effet** : joueur en pause, 20 ecritures (36,9 -> 43,3 ... 47,1) et le minuteur relu reste 36,9 ; joueur hors pause, ecriture « 43,0 -> 58,4 » puis relectures 44,4 et 46,3 (la progression normale). Le jeu remet donc sa valeur a chaque image. Preuve : `2026-11-13_lune-de-sang_ecriture-du-minuteur-sans-effet.log`.
- [S] Le minuteur vient d'ailleurs que de ce champ (un drapeau numerique de sauvegarde relu a chaque image ?). Je ne peux pas confirmer lequel. Le code d'ecriture a ete retire ; il reste la transmission.
- Consequence : les lunes de sang ne sont pas synchronisees. Les deux minuteurs avancent a la meme vitesse quand personne n'est en pause, et divergent du temps passe en pause (menus, messages).
### 5.4 Outils : essais sur le second ecran
- `tools/run-live.ps1 -Screen 2` range les fenetres de jeu sur l'ecran 2 (`tools/place_windows.py`), et `tools/capture_dd.py` ne prend plus le clavier : la fenetre passe au-dessus le temps de la capture, sans activation. Le lancement de Ryujinx peut quand meme prendre le focus une fois au demarrage.
### 5.14 Minuteur de lune de sang : adopte en ecrivant le drapeau de sauvegarde (2026-11-13, essais `ka`, `kb`)
- Source : decompilation zeldaret/botw, `worldTimeMgr.cpp` (version 1.5.0) : `TimeMgr::calc_` relit a chaque image le drapeau numerique `WM_BloodyMoonTimer` (CRC32 4234e199), l'incremente et le reecrit. C'est pourquoi l'ecriture de 5.13 etait sans effet.
- [V] Mesure (essai `ka`, 1.9.0) : 46 drapeaux numeriques a `TriggerParam+0x28` ; dans un drapeau, valeur a +0x18, hachage a +0x1c.
- [V] Essai `kb`, deux instances : le joueur en pause adopte le minuteur de l'autre (36,9 -> 40,0 -> 43,1 -> 46,5 -> 49,9) et la valeur tient. Preuve : `2026-11-13_lune-de-sang_minuteur-adopte-par-le-drapeau.log`.
- Limite de `kb` : un ecart d'environ 5 est reste apres la reprise, quand le joueur au minuteur en retard menait l'heure.
- Correctif du relais ecrit ensuite (minuteur de session = le plus grand des joueurs connectes, renvoye aussi au meneur de l'heure) : essais automatiques 30 sur 30, **non verifie en jeu** (essai `kc` interrompu).
- Non verifie : une vraie lune de sang en jeu ; le drapeau `WM_BloodyDay`.
- Observation inexpliquee : aux essais `k9` et `ka`, les deux personnages ont marche seuls vers le sud et sont tombes de la falaise (-1035, 207.96, 1785) 15 a 30 s apres l'entree en jeu, sans commande du pilote. Pas reproduit en `k8` ni `kb`. Cause inconnue.
- [V] Essai `kd` : le joueur reste en pause 2 min 20 pendant que l'autre joue ; 10 ajustements successifs (41,9 -> 75,9), ecart jamais superieur a 3,4. Preuve : `2026-11-13_lune-de-sang_joueur-en-pause-suit-pendant-2-min.log`. Le cas ou le joueur en retard mene l'heure ne s'est pas produit : le correctif du relais reste verifie seulement par les essais automatiques.
- La chute inexpliquee s'est reproduite en `kd` (3 essais sur 5 : `k9`, `ka`, `kd`).
### 5.15 Chute des deux joueurs au chargement : le personnage distant poussait le joueur local (2026-11-13, essais `kd`, `ke`)
- [V] Journal de `kd` : les deux joueurs chargent au meme point (-1024.48, 252.63, 1799.95). Des que le personnage distant est cree sur le joueur local, les deux reculent ensemble (1799.95 -> 1795.2 en 4 s) jusqu'a la falaise, puis chute a (-1043, 204.8, 1781). Ensuite la creation du personnage echoue en boucle et l'heure de J1 reste arretee.
- [S] Cause : le corps physique du personnage distant repousse le joueur local ; chaque monde renvoie la position repoussee a l'autre. Je n'ai pas mesure la force elle-meme.
- Correctif (`remote_actor.cpp`) : le personnage distant n'est jamais pose a moins de 1,2 m (a plat) du joueur local ; a distance nulle il est decale vers +x.
- [V] Essai `ke`, meme scenario : aucun deplacement des joueurs en 5 minutes, personnage distant vivant a 1,2 m dans les deux mondes. Un seul essai ; avant correctif la chute arrivait 3 fois sur 5.
- Non verifie : ce qui se passe apres la chute (ecran de fin de partie ?), pas de capture possible ecran eteint. Consequence visible du correctif : deux joueurs colles apparaissent a 1,2 m l'un de l'autre.
- [V] Meme essai : les deux joueurs hors pause gardent le meme minuteur de lune de sang a heure egale (ecart 0 a 0,7).
- Preuve : `2026-11-13_chute-au-chargement_cause-et-correctif.log`.
### 5.16 Ennemi vaincu : il reste inactif chez l'autre joueur qui s'approche (2026-11-13, essai `kf`)
- [V] J1 fait tomber le Bokoblin `52859ed1` ; J2 recoit le drapeau `09ac3cb2` et retire l'ennemi. J2 marche ensuite de 122 m a 56,7 m de son emplacement : l'acteur de meme HashId reste a l'etat 0 (Init), alors que ses deux voisins a 5 m de lui passent a l'etat 1 (actifs) des 126 m. Le drapeau vaut toujours 1 chez J2.
- Limites : pas approche a moins de 57 m (delai de marche du pilote) ; pas de capture (ecran eteint) ; mort par arme, butin et retour a la lune de sang toujours non verifies.
- Preuve : `2026-11-13_ennemi-vaincu_reste-inactif-chez-l-autre-a-57-m.log`.
### 5.17 Compteur de jours partage par le drapeau WM_NumberOfDays (2026-11-13, essai `kg`)
- Source : zeldaret/botw `worldTimeMgr.cpp` (1.5.0) : `calc_` fait `getS32(mNumberOfDaysFlag, &mNumberOfDays)` a chaque image puis `setS32` ; `handleNewDay` fait `++mNumberOfDays` ; `getMoonType` depend de ce compteur (phase de la lune).
- [V] Mesure 1.9.0 : 2801 drapeaux entiers a `TriggerParam+0x18` ; drapeau `WM_NumberOfDays` = CRC32 7b4be851, valeur a +0x18, hachage a +0x1c (0x7fffffff a +0x14, le maximum).
- Regle : on adopte le compteur de la session s'il est plus grand, seulement quand l'ecart brut des heures est inferieur a 4 unites (meme cote de minuit), pour ne pas compter deux fois le meme jour.
- [V] Essai `kg` : la session annonce le jour 1 ; chaque jeu ecrit une fois (0 -> 1) et relit 1 ensuite. Preuve : `2026-11-13_compteur-de-jours_adopte-par-le-drapeau.log`.
- Non verifie : un vrai passage de minuit a deux joueurs (pas de double comptage) ; l'effet visible sur la phase de la lune.
- Outil : `python tools/drive.py <nom> days n`.
### 5.18 Blocage de l'heure a 11 h en debut de partie ; minuit a deux joueurs (2026-11-13, essais `kh`, `ki`)
- Source : zeldaret/botw `worldTimeMgr.cpp`, `calc_` : `if (!mFindDungeonActivated && mTime >= 11_h) mTime = 11_h;`. `worldTimeMgr.h` : `mFindDungeonActivated` suit `mPlayedDemo103Or997` (donc +0x14e, deduit de +0x14d deja mesure).
- [V] Essai `kh` (sauvegarde de test, tout debut de partie) : heure de session portee a 352 ; les deux jeux passent a 165.000 et y restent, le minuteur de lune de sang continue d'avancer.
- Consequence pour le mod : un joueur en tout debut de partie ne peut pas suivre une session plus tardive que 11 h. Le plugin n'insiste plus dans ce cas (un message, puis rien) ; ce garde-fou est compile mais non verifie en jeu.
- [V] Essai `ki` (outil `-DCOOP_TEST_UNFREEZE_TIME`, qui force aussi +0x14e) : les deux jeux suivent l'heure 352, franchissent minuit a 2 s d'ecart, et le compteur de jours passe de 0 a 1 une seule fois chez chacun (aucune adoption, aucun double comptage). Le minuteur de lune de sang n'est pas perturbe.
- Outil : `python tools/drive.py <nom> hour h`. Preuve : `2026-11-13_minuit-a-deux_et_blocage-de-11h.log`.
- [V] Essai `kj` (build normale) : session a 200 puis 230 ; chaque jeu fait un recalage (heure -> 165), puis ecrit une fois « heure locale bloquee a 11 h par le jeu » et ne demande plus rien. Le garde-fou est donc verifie en jeu.
### 5.19 Meteo : ce qu'il faudrait pour la partager (2026-11-13, lecture seule, rien d'ecrit)
- Source : zeldaret/botw `worldManager.h` (1.5.0) : `Manager::setWeatherType(u32 weather_type, bool x, bool y, bool for_demo)`, membres `mWeatherTypeTimer`, `mWeatherType`, `mWeatherSetForDemo` (sans decalages dans l'en-tete) ; `getWeatherType(Climate)` : la meteo depend du climat de la zone.
- Je ne peux pas confirmer l'adresse de `setWeatherType` en 1.9.0 ni le decalage de `mWeatherType` : il faut les mesurer (recherche de la fonction dans l'executable 1.9.0, ou balayage memoire autour du gestionnaire). Non commence.
- [S] La meteo etant par zone, la partager n'a de sens que pour deux joueurs dans la meme zone.
### 5.20 Sauvegarde avancee de test ; le minuteur de lune de sang n'est PAS adopte quand l'heure s'ecoule (2026-11-13, essais `kk` a `kn`) - ECHEC partiel
- Sauvegarde : copie d'une sauvegarde personnelle de l'utilisateur (autre installation du jeu sur son PC, avec son accord) dans `build\ryu\t_adv1` (hors git, original intact). [V] Essai `kl` : chargee par Ryujinx dans deux instances, joueur en (-569, 247, 1702), jour 1, heure 314, minuteur 560 ; l'heure n'est pas bloquee a 11 h.
- **Correction de 5.14** : l'adoption du minuteur n'a ete verifiee que chez un joueur dont le jeu est en pause (`kb`, `kd`). Quand l'heure s'ecoule, l'ecriture du drapeau `WM_BloodyMoonTimer` ne tient pas : essai `km`, 10 ecritures de 2600, relecture 559 a 561 a chaque fois. Ecrire en plus le champ `TimeMgr+0xc8` ne change rien (essai `kn`, 8 ecritures).
- [S] Deux explications possibles, non departagees : (a) le jeu garde le minuteur ailleurs (seconde copie des drapeaux de sauvegarde ?) et le reecrit a chaque image quand l'heure s'ecoule ; (b) le jeu refuse une grande valeur (2600) mais accepterait un petit ecart - jamais essaye avec l'heure qui s'ecoule. Je ne peux pas confirmer.
- Defaut corrige au passage : une ecriture non retenue etait prise pour une remise a zero (lune de sang passee) et bloquait l'adoption 3 minutes ; et le minuteur n'est plus ecrit dans la meme image qu'un recalage de l'heure.
- Aucune lune de sang observee : le minuteur n'ayant jamais depasse 7 jours, l'essai ne dit rien sur l'evenement lui-meme.
- [V] Meme essais : deux passages de minuit de suite sur la sauvegarde avancee, jours 1 -> 2 -> 3 chez les deux joueurs, sans double comptage.
- Outil : `drive.py <nom> hour +0.5 2600` annonce un minuteur sans changer l'heure. Preuve : `2026-11-13_lune-de-sang_adoption-sans-effet-quand-l-heure-s-ecoule.log`.
### 5.21 Minuteur de lune de sang : la copie qui fait foi est trouvee, l'adoption tient quand l'heure s'ecoule (2026-11-13, essais `ko` a `ks`) - [V] ; lune de sang impossible sur le plateau
- Resout 5.20 : c'etait l'explication (a). [V] Essais `ko`/`kp` (diagnostic `-DCOOP_MOON_DIAG`) : apres ecriture de 2600 dans le drapeau et dans `TimeMgr+0xc8`, les deux reviennent a l'ancienne valeur des l'image suivante.
- [V] Mesure `kp` : dans l'autre tampon du Manager (`mFlagBuffer1`, celui des « objets-relais » de la section drapeaux), chaque drapeau numerique est un objet de 0x18 octets : vtable (`main`+...227420), pointeur vers le vrai drapeau a `+0x8`, **copie de la valeur a `+0x10`**. Cette copie est en avance d'une image sur le drapeau (drapeau 558.64, copie 558.65, champ 558.66 a l'image suivante) : quand l'heure s'ecoule, c'est d'elle que le jeu repart.
- Correctif (`flags.cpp`, `SetBloodMoonTimerFlag`) : on ecrit aussi cette copie (retrouvee par son pointeur vers le drapeau ; garde-fou : elle doit valoir le minuteur local a 1 pres), en plus du drapeau et du champ.
- [V] Essai `kq` : une seule ecriture par joueur (558.8 -> 2600), puis le minuteur continue normalement : 2600.7, 2602.6 ... 2608.3 chez J1, 2600.2 ... 2609.6 chez J2, heure en marche.
- [S] Non mesure : la meme forme d'objet pour les drapeaux entiers et booleens du premier tampon (pour les booleens, l'ecriture du seul vrai drapeau a toujours suffi aux essais).
- **Lune de sang reelle : impossible sur cette sauvegarde.** [V] Essai `kr` : minuteur a 2600 (> 7 jours = 2520), deux minuits passes (jours 1 -> 2 -> 3), le minuteur n'est jamais remis a zero et aucun drapeau de lune de sang ne change. Source (decomp 1.5.0, `worldTimeMgr.cpp`, `handleNewDay`) : `if (playerHasLeftPlateau() && mBloodMoonTimer > 7_days) { mBloodMoonTimer = 0.0; setBool(true, WM_BloodyDay) }`, et `playerHasLeftPlateau()` lit le drapeau `FirstTouchdown`. [V] Essai `ks` : `FirstTouchdown` = 0 dans `t_adv1` chez les deux joueurs (le plugin le journalise a la premiere adoption).
- Consequence : pour observer une lune de sang il faut une sauvegarde ou le plateau est quitte (paravoile obtenue). Aucune des deux sauvegardes de test ne l'est. Forcer `FirstTouchdown` par un outil de test serait possible mais fausserait la progression ; non fait.
- A noter (decomp, meme fonction) : un changement d'heure par `setTime` vers une heure anterieure appelle `handleNewDay` en mode `Forced` ; la cinematique (`Demo011_0`) n'est appelee qu'en mode `Normal`. [S] Un joueur recale par-dessus minuit pourrait donc ne pas voir la cinematique ; non verifie.
- Preuve : `2026-11-13_lune-de-sang_minuteur-adopte-heure-en-marche_et_condition-du-plateau.log`.
### 5.22 Meteo partagee : la demande de meteo du jeu est mesuree, le second joueur suit le premier (2026-11-13, essais `kt`, `ku`) - [V] par les journaux, pas a l'image
- Source : zeldaret/botw (1.5.0) `worldManager.h` / `.cpp`. `Manager::setWeatherType(type, x, y, for_demo)` refuse un type >= 9, refuse une demande ordinaire si `mWeatherSetForDemo`, sinon ecrit `mWeatherType` et remet `mWeatherTypeTimer` a 4. Types, dans l'ordre : 0 Bluesky, 1 Cloudy, 2 Rain, 3 HeavyRain, 4 Snow, 5 HeavySnow, 6 ThunderStorm, 7 ThunderRain, 8 BlueskyRain. Decalages deduits des noms des champs voisins de l'en-tete (`_79c`, `_7b8`, `_7d5`) : `mWeatherTypeTimer` +0x794, `mWeatherType` +0x7d1, `mWeatherSetForDemo` +0x7d6.
- [V] Essai `kt` (1.9.0) : au repos, +0x7d1 = 255 (Invalid), +0x794 = 0, +0x7d6 = 0. Apres ecriture de type 2 / minuteur 4, `WeatherMgr+0x28` (la meteo lue depuis le debut du projet) passe de 0 a 2 **des l'image suivante** et y reste tant que la demande est renouvelee ; a l'arret, le minuteur decroit (3 a l'image suivante) puis type = 255, minuteur = 0 et la meteo revient a 0 en moins de 9 images. Les decalages valent donc pour la 1.9.0.
- Le plugin n'appelle pas `setWeatherType` (adresse 1.9.0 non cherchee) : il ecrit les deux champs, avec les memes refus (rien si `mWeatherSetForDemo`, rien si le minuteur n'est pas entre 0 et 4). [S] Les arguments `x`, `y` (priorite) et le champ `_7d5` ne sont pas reproduits.
- Regle de partage : la meteo de la session est celle du **joueur de plus petit identifiant** ; le relais la met dans le `TIME 0` de chaque autre joueur et donne -1 a ce joueur-la (il garde la meteo de son monde). Pas celle du joueur qui mene l'heure : un suiveur qui force la meteo recue l'annoncerait a son tour et elle ne changerait plus jamais. Si le joueur de reference est en retard sur l'heure, sa meteo part quand meme avec l'heure de la session. Relais : 33/33 essais automatiques.
- Cote plugin (`world_sync.cpp`, `SyncWeather`) : le suiveur renouvelle la demande a chaque image, seulement si le joueur distant est a moins de 300 m (la meteo du jeu depend de la zone ; 300 m est un choix, pas une mesure), s'il est en jeu, et si le serveur a donne des nouvelles depuis moins de 300 images.
- [V] Essai `ku` : J1 force la pluie 40 s (outil `-DCOOP_TEST_WEATHER=2`, actif chez J1 seulement). J2 ecrit « on suit la meteo 2 de la session », sa meteo passe a 2 ; a la fin, « on suit la meteo 0 », sa meteo revient a 0. Delai : environ 1 s.
- Limites : (1) **non verifie a l'image** (pas de capture) que la pluie est dessinee et que ses effets de jeu (surfaces glissantes, feu eteint) suivent ; (2) le suiveur garde en permanence une demande active, meme pour le beau temps : [S] une demande de meteo d'un evenement du jeu pourrait etre refusee chez lui pendant ce temps (les cinematiques, elles, passent : on s'efface si `mWeatherSetForDemo`) ; (3) un seul joueur distant, donc « pres du joueur distant » = « pres du joueur de reference » ; a revoir a plus de deux ; (4) sur le plateau, avant la paravoile, le jeu ne tire que Bluesky ou Cloudy (decomp `worldWeatherMgr.cpp`, `rollNewWeather`) : la pluie n'a ete obtenue ici que par l'outil de test.
- Preuve : `2026-11-13_meteo_demande-mesuree_et_second-joueur-qui-suit.log`.
### 5.23 Heure : un joueur en pause ne retient pas l'autre, et se recale a la reprise (2026-11-13, essai `kv`) - [V]
- Verifie en jeu ce que seuls les essais automatiques du relais couvraient (decision D5, pas de pause globale). J2 ouvre le menu pendant environ 45 s.
- [V] Pendant la pause : l'heure de J2 reste a 312.04 ; celle de J1 continue (312.7 -> 324.1), J1 ne recoit plus de `TIME` (compteur fige a 24 mises a jour) et ne fait aucun recalage : il n'est pas ramene en arriere.
- [V] J2 en pause ecrit une demande de recalage toutes les ~6 s (7 en tout) que le jeu n'applique pas tant que le menu est ouvert ; a la fermeture, son heure passe a celle de la session (325.1 pour 324.8 annonce) et son minuteur de lune de sang de 557.1 a 570.3.
- Preuve : `2026-11-13_heure_joueur-en-pause-ne-retient-pas-l-autre.log`.
### 5.24 Ennemis : points de vie lus et partages (2026-11-13, essais `kw`, `kx`, `ky`) - [V] par les journaux ; coup d'arme non essaye
- Source : zeldaret/botw (1.5.0) `actActor.h`. Les methodes virtuelles voisines s'appellent `m31` et `m86` / `m88` : `getMaxLife()` est donc a la case 30 de la vtable et `s32* getLife()` a la case 87.
- [V] Essai `kw` (1.9.0) : pour les `Enemy_Bokoblin_Junior` actifs (etat 1), case 87 = `main+0x56b240`, case 30 = `main+0x58137c` ; vie = 13, max = 13 (valeur connue du Bokoblin rouge), pointeur rendu = acteur + 0x848. `Enemy_Golem_WeakPoint` : 100 / 100. Les ennemis non actifs (etat 0 ou 2) ne sont pas interroges. Les cases valent donc pour la 1.9.0.
- Partage (`enemy_life.cpp`) : toutes les 6 images, chaque joueur lit la vie des ennemis de carte actifs (identifiant d'objet non nul). Si elle a baisse depuis la derniere lecture, il envoie `LIFE <identifiant> <vie>` ; le relais retransmet tel quel, sans memoire. Celui qui recoit abaisse la vie de sa copie si elle est plus haute, jamais en dessous de 1 (la mort reste repliquee par le drapeau de l'ennemi, section 5.11). La vie ne remonte jamais par le reseau ; une vie recue pour un ennemi pas encore charge est gardee et appliquee a son apparition (table de 128 ennemis).
- [V] Essai `kx` (outil `drive.py ... hurt`, qui ecrit vie - 5 chez un joueur) : J1 13 -> 8, J2 passe a 8 ; J2 8 -> 3, J1 passe a 3. Relecture chez les deux : 3 / 13. Aucun echo (une vie appliquee n'est pas renvoyee). La valeur ecrite tient (relue 4 a 9 s plus tard).
- [V] Essai `ky` : degats reels du jeu (chute de 40 m provoquee chez J1) : J1 lit 13 -> 0 et l'annonce ; J2 met sa copie a 1, puis la retire 2 s plus tard a l'arrivee du drapeau de mort. Le champ lu est donc bien la vie que le jeu decompte.
- **Non verifie** : (1) un coup d'arme (le pilote ne sait pas se battre ; [S] il passe par le meme champ, comme la chute) ; (2) qu'un ennemi dont on a abaisse la vie meurt bien au coup suivant et que sa jauge affichee suit ; (3) rien a l'image.
- Limites connues : deux coups simultanes sur le meme ennemi ne s'additionnent pas (on garde la vie la plus basse des deux) ; la position et le comportement des ennemis ne sont toujours pas partages ; ennemis sans identifiant de carte (crees en jeu) ignores ; un joueur qui arrive plus tard ne recoit pas les vies deja entamees (pas de memoire au serveur).
- Outils : `drive.py <nom> life` (journal des vies a moins de 200 m), `drive.py <nom> hurt`. Preuve : `2026-11-13_ennemis_points-de-vie-lus-et-partages.log`.
- Ajout (meme jour) : le relais garde en memoire vive la derniere vie annoncee par ennemi et la donne dans l'etat complet (`LIFE 0 <identifiant> <vie>`) a un joueur qui entre en jeu ; il oublie tout a la premiere remise a zero d'un drapeau de lune de sang. [V] par les essais automatiques du relais (37/37). **Non verifie en jeu** (le plugin recoit ces lignes par le meme chemin que les `LIFE` ordinaires, verifie a l'essai `kx`). Pas sur disque : un redemarrage du serveur oublie les ennemis entames.
### 5.25 Ennemis : position partagee, premiere version (2026-11-13, essai `kz`) - [V] sur un ennemi immobile, PAS en combat
- Regle : pour chaque ennemi de carte actif a moins de 150 m, **le joueur le plus proche de lui fait foi** (sa copie est celle que l'ennemi vise ; a moins de 2 m d'ecart entre les deux distances, le plus petit identifiant). Celui qui fait foi envoie `EMTX <identifiant> <sa distance> <matrice 3x4>` : 5 fois par seconde si l'ennemi bouge de plus de 5 cm, 1 fois par seconde sinon. L'autre ramene sa copie vers cette position (30 % de l'ecart par image, saut direct au-dela de 10 m, rien sous 15 cm) par le controleur de personnage, comme pour le personnage distant (`SetActorCharacterPos`). Sans nouvelle depuis 3 s, chacun reprend la main. Tous ces chiffres sont des choix, pas des mesures. Le relais retransmet sans rien garder.
- `SetActorCharacterPos` gardait en memoire un seul controleur : remplace par un cache de 16, sinon chaque acteur deplace relancait une recherche.
- [V] Essai `kz`, partie 1 : J1 decale le Bokoblin `52859ed1` de 4 m (outil `drive.py ... nudge`) ; J2 le ramene en 10 images, ecart 4.03 -> 0.16 m ; releve final J1 (-1139.06, 257.29, 1771.91), J2 (-1139.17, 257.27, 1771.91). Les deux autres Bokoblin, immobiles, restent identiques.
- [V] Partie 2 : J2 decale sa copie de 4 m **vers lui** ; il devient le plus proche (114.3 m contre 118.1), fait foi un instant, J1 se rapproche (2 corrections), puis l'ecart de distance repasse sous 2 m et J1 reprend la main. Releve final : J1 -1137.08, J2 -1136.97. Les deux mondes sont d'accord a 11 cm, mais sur un point intermediaire : la bascule de celui qui fait foi est visible ici.
- **Non verifie, et c'est l'essentiel** : un ennemi qui se bat. Chaque copie garde sa propre intelligence : chez le suiveur, l'ennemi veut aller vers le joueur local pendant qu'on le ramene ailleurs. [S] Il peut trembler, glisser, ou frapper dans le vide. Animations et attaques ne sont pas partagees. Rien n'a ete vu a l'image.
- Interrupteur : `enemy_pos=0` dans `romfs/botw-coop.txt` coupe ce partage (actif par defaut), sans toucher au reste.
- Outils : `drive.py <nom> nudge`, `drive.py <nom> epos` (releve des positions). Preuve : `2026-11-13_ennemis_position-suivie-par-l-autre-joueur.log`.
- Tentatives d'essai avec un ennemi qui bouge de lui-meme (essais `la`, `lb`) : **ECHEC de l'essai, pas du code**. Le pilote devait amener J1 a portee des Bokoblin (120 m). `la` : delai de marche atteint a 65 m, les ennemis n'ont pas reagi. `lb` : J1 est tombe du plateau (y 252 -> 205) et y est reste bloque. Sans image, le pilote ne sait pas traverser ce terrain. Rien n'est donc appris sur le combat.
- [V] Seul constat utile de `lb` : quand les ennemis ne sont plus actifs chez celui qui faisait foi (J1 tombe au loin, ses envois s'arretent a 103), l'autre reprend la main au bout de 3 s (« notre copie fait foi ») et envoie a son tour (9 envois par releve de 3 s pour 3 ennemis).

### 5.26 Catalogue des drapeaux et liste blanche (2026-11-13, essai `wl1`) - [V] sur un ramassage et un ennemi tue

**Lecture de la RomFS de l'utilisateur** (nouveau) :
- `tools/romfs-extract` (C#, notre code) ouvre les deux NSP de l'utilisateur en lecture seule, prend les cles de titre dans leurs tickets et applique la mise a jour comme Ryujinx (`Nca.OpenStorageWithPatch`, bibliotheque `Ryujinx.LibHac` 0.21.0-alpha.133, flux NuGet du projet Ryujinx). SDK .NET 10.0.404 portable dans `build/tools/dotnet` (script officiel `dotnet-install.ps1`, sans PATH ni installation systeme). Le depot GitHub de LibHac (hactoolnet) n'existe plus (`gh api` : 404).
- [V] `System/Version.txt` de la RomFS lue : `1.9.0`.
- Methode d'apres botw-coop (`tools/RomfsTool`), reecrite.

**Catalogue** (`tools/gamedata_names.py`, paquet PyPI `oead` 1.3.0) : `Pack/Bootup.pack` -> `GameData/gamedata.ssarc` -> fichiers BYML. [V] 45 031 drapeaux dont **42 031 booleens** : le meme nombre que les booleens lus en memoire par le plugin (PROGRESS, phase B). Champs : `DataName`, `HashValue` (= CRC32 du nom, une seule exception), `IsSave`, `IsProgramWritable`, `IsOneTrigger`, `IsEventAssociated`, `ResetType`, `DeleteRev`, `Category`. Sortie `build/gamedata/flags.tsv` (hors git, derive du jeu).

**Liste blanche** (`tools/build_sync_flags.py` -> `sync-flags.bin`, 166 758 octets) :
- Groupe 1 progression, **1 330** : `Enter_/Open_/Clear_DungeonNNN` (137 chacun), `Clear_Remains*` (4), `MapTower_NN` (15), `MainField_Npc_HiddenKorok*` (900). Meme total que botw-coop (README : 1,330). [V] les drapeaux de tours ne sont pas « modifiables par le programme » (`IsProgramWritable = False`) : le groupe 1 n'exige donc que `IsSave`.
- Groupe 2 objets de carte, **31 535** : noms `<carte>_<classe>_<HashId>` des cartes `MainField`, `AocField`, `CDungeon`, `MainFieldDungeon`, hors `Npc_` et `LinkTag*`.
- Groupe 3 portes logiques `LinkTag*`, **485** : classees, inactives par defaut (etat d'enigmes et d'evenements, a essayer).
- Restent hors liste : `IsGet_*` (1 067, objets obtenus), Compendium (`IsRegistered/IsNewPictureBook_*`), PNJ et quetes (`Npc_*`), `CompleteTreasure_*`, `IsPlayed_Demo*` (cinematiques vues)...
- Plugin : sans fichier valide, **aucun** drapeau n'est partage (journal explicite). `share_groups=` dans `romfs/botw-coop.txt` (defaut `1,2`).
- Garde de la paravoile (idee de botw-coop) : sans `IsGet_PlayerStole2`, la progression recue attend ; quand ce drapeau passe a 1, l'etat complet est redemande au serveur. **Non essaye** (aucun drapeau du groupe 1 dans l'essai).

**Essai `wl1`** (deux instances, `t_lv1`) :
- [V] Les deux jeux : « liste blanche lue : 33350 drapeaux (progression 1330, objets de carte 31535, portes logiques 485), groupes actifs 0x6 ».
- [V] J1 ramasse un champignon : `MainField_Item_Mushroom_E_2470176584` envoye ; chez J2 « drapeau recu ... retire ici ».
- [V] **Non envoyes**, alors que l'ancienne regle en aurait envoye une partie : `IsGet_Item_Mushroom_E` (sauvegarde et modifiable : l'ancienne liste noire le partageait), `IsPlayed_Demo002_0`, `IsPlayed_Demo025_0`, `WM_DaytimeFlag`, et des drapeaux non sauvegardes (`DoSnatchDisplay`, `CarryProhibition`...).
- [V] Bokoblin tue par l'outil `drop` : `MainField_Enemy_Bokoblin_Junior_1384488657` envoye (lune de sang). Chez J2 la copie, ramenee par le partage de position, est tombee et morte aussi : le drapeau y a ete pose par le jeu lui-meme.
- Preuve : `docs/evidence/2026-11-13_liste-blanche-drapeaux_wl1.log`.

### 5.27 Le joueur distant est un Link anime : acteur CoopPlayer (2026-11-13, essais `cp1` a `cp6`) - [V] a l'ecran, deux instances

**Methode** (d'apres botw-coop, `docs/reverse-engineering.md` « The Link puppet » et « Spawning and moving actors » ; reecrite dans `tools/build_puppet.py`) : un nouvel acteur `CoopPlayer` ajoute par la RomFS du mod, genere chez l'utilisateur depuis ses fichiers :
- pack = celui du moine Sheikah `Npc_DungeonPriest001` (IA `DemoWaitNpc`, planning d'IA, `GParamUser Npc`) avec la liste de modeles de `PauseMenuPlayer` (modele `Link`), une liste de sequences a nous (`AddReses : Player_Animation`, 8 sequences d'un clip chacune, element `TypeIndex 67`, **triees par nom**), et `Physics/Attention/Chemical/Elink/Slink/XlinkUser = Dummy`, echelle 1,0 ;
- entree `ActorInfo` copiee du moine, avec `bfres`/`mainModel`/boite englobante de `PauseMenuPlayer`, `instSize` 700 000, inseree a sa place (CRC32 du nom `de09266c`, tableau `Hashes` tenu en parallele) ;
- table des tailles (RSTB) : 12 entrees ; le calculateur de `rstb` (PyPI 1.2.2) renvoie 0 pour les fichiers AAMP, on reprend donc la taille d'un fichier du jeu de meme structure (et 2 x le calcul pour le pack, au moins 64 Kio).
- [V] Types AAMP : un `int` Python devient un flottant dans oead (`TypeIndex: 67.0`) ; il faut `oead.S32(67)`. Les champs de l'ActorLink sont des chaines simples, pas des `str64`. Corrige avant le premier essai.
- [V] Noms des 8 clips (`Nml_Wait`, `Nml_Move_Walk`, `Nml_Move_Run`, `Nml_Move_Dash`, `Fall`, `Float_Float_F`, `Swim_Move_Slow_F`, `Swim_Wait`) presents dans les chaines de `Model/Player_Animation.sbfres` de la RomFS 1.9.0.

**Sequences** : `game::PlayActorSequence` appelle `main+0x149f24c` (liste de sequences de l'acteur a `+0x560`) avec une `sead::SafeString` construite sur la pile (vtable = `*(main+0x1d66260) + 0x10`), arguments (-1, -1, nom, 0, 0, vrai) comme botw-coop.
- [V] Verifie sur notre image de `main` 1.9.0 (`build/dumps`, capstone) : la fonction lit l'acteur a `+0xd8`, compare le creneau a `+0xb8` et la banque a `creneau+0x20`, appelle la recherche `main+0x149ed3c` (qui suit `acteur+0x570` -> `+0x98` puis `main+0x14ffdb4`), et charge elle-meme sa vtable de chaine depuis `main+0x1d66260` (+0x10). Entrees de cette vtable : `main+0x56cc20`, `main+0x56dcc0`, `main+0xea69cc`, `main+0x56dcc4`.
- Choix de la sequence chez le spectateur, d'apres les deux derniers etats recus : chute si vitesse verticale < -6 m/s, sinon attente < 0,5 m/s, marche < 2,8, course < 6,5, sprint au-dela ; un changement doit tenir 3 images ; la demande est refaite 3 fois a 1 s d'intervalle (un acteur tout juste cree peut l'ignorer, d'apres botw-coop). Seuils choisis, non mesures. Vol plane, nage, escalade : sequences presentes, **pas encore choisies** (il faudra envoyer l'etat d'animation du joueur).
- Repli : si `CoopPlayer` est refuse ou n'apparait pas en 20 s (RomFS du mod absente), le plugin reprend le PNJ `Npc_Kakariko003`.

**Essais** :
- [V] `cp1` (une instance, pantin a 3 m) : « CREE apres 5 images, nom="CoopPlayer" », jamais deplace par le jeu (0 image sur ~1000), 30 FPS ; a l'ecran, un second Link en pose d'attente. Capture `2026-11-13_pantin-link_attente.png`.
- [V] `cp2` (sequences a tour de role toutes les 4 s) : bras ecartes (chute ou vol plane), pas de marche, accroupi (nage) vus a l'ecran. Captures `..._sequence-bras-ecartes.png`, `..._sequence-pas.png`, `..._sequence-accroupi.png`. La correspondance exacte capture <-> sequence n'est pas etablie (horloges differentes).
- [V] `cp4` (pantin deplace en cercle de 4 m par ecriture de `mMtx`) : le modele suit, en pleine course a cote du joueur.
- `cp3`, `cp5` (deux instances) : le pantin suit J1 dans le journal mais **n'etait pas visible** sur les captures : J1 a couru dans l'axe de la camera de J2 (cache par le corps de J2) puis, en `cp5`, a devale une pente de 7 m hors du champ. Defaut de l'essai, pas du pantin.
- [V] `cp6` (deux instances, J1 avance de 8 m en diagonale) : chez J2, le pantin de J1 est vu a la position de J1 ; sequences « Run », « Walk », « Wait » dans le journal. Capture `2026-11-13_pantin-link_deux-instances_J2-voit-J1.png`.
- Non verifie : longue duree, chargements, plusieurs pantins, distance d'affichage (a 27 m le pantin etait cache, pas mesure au-dela), equipement (le pantin est en sous-vetements), orientation pendant l'animation vue de pres.
- Preuves : `docs/evidence/2026-11-13_pantin-link_essais-cp1-a-cp6.log`.

### 5.28 Etat d'animation du joueur envoye avec sa position (2026-11-13, essais `an1`, `an2`, `cp7` a `cpb`) - [V] escalade a deux instances

- Crochet (`anim_state.cpp`, idee de botw-coop) sur `main+0x149f24c` : chaque sequence demarree sur le creneau 0 de la liste du joueur local (acteur du joueur `+0x560`) est classee : escalade (`ClimbMove*`, `ClimbJump*`, `WallDash*`, `ClimbSlip`), escalade a l'arret (`ClimbWait`), nage (`SwimMove*`, `SwimAtnMove`), nage a l'arret (`SwimWait`), nage rapide (`SwimDash`), vol plane (`ParashawlGlide`, `SurfingOnPara`), chute (`Fall`, `SlippingDown*`), surf (`Surfing*`), sinon « au sol ». Noms lus dans l'ASList « Player » de `GameROMPlayer` (TitleBG.pack, 399 sequences).
- [V] Le crochet ne gene pas le jeu : J1 marche, grimpe, l'IA et les ennemis tournent ; aucune erreur. Le pantin, cree par notre propre appel a la meme fonction, n'est pas pris pour le joueur (liste differente).
- Protocole : `MTX <12 valeurs> <etat>` (13e valeur facultative ; le relais l'accepte et la retransmet, 2 essais automatiques de plus : 39/39). `tools/pilot.py` accepte les deux formes.
- Chez le spectateur, un etat autre que « au sol » prime sur l'allure deduite de la vitesse.
- Nouvelles sequences du pantin : `Climb` (`Climb_Wall_Move_U`), `ClimbWait` (`Climb_Wall_Wait_FootL`), `SwimDash` (`Swim_Move_Dash`) ; clips lus dans les fichiers AS du vrai joueur.
- [V] **Surf impossible pour l'instant** : avec une sequence `Surf` -> `Shield_Board_Go2` (clip de `Player_Link_SurfingSlide`), le jeu ne cree plus du tout `CoopPlayer` (essais `an1`, `cp7`). Le tas porte a 1 200 000 octets n'y change rien (`cp8`). Bissection : 8 sequences + crochet -> cree (`cp9`) ; + escalade -> cree (`cpa`) ; + nage rapide -> cree (`cpb`). [?] Cause inconnue (le clip demande peut-etre une ressource du bouclier). Le surf retombe donc sur l'allure.
- [V] Essai `an2` (deux instances) : J1 court vers la paroi et grimpe (« WallDashSt -> etat 1 », « ClimbMove », « ClimbWait ») ; chez J2 le pantin passe « Run » -> « Climb » -> « ClimbWait », et la capture le montre accroche a la paroi en pose d'escalade. Captures `2026-11-13_pantin-link_J2-voit-J1-grimper.png` et `..._zoom.png`.
- Non verifie a l'image : nage, vol plane, chute annoncee (sequences en place). Le saut n'a pas de sequence.
- Preuves : `docs/evidence/2026-11-13_etat-animation_essais-an1-an2-cp7-cpb.log`.

### 5.29 Messages dans le bandeau d'information du jeu (2026-11-13, essais `nt1` a `nt5`) - [V] a l'ecran

- Methode d'apres botw-coop (`docs/reverse-engineering.md`, « On-screen messages »), reverifiee sur notre image de `main` 1.9.0 :
  - [V] `main+0xe7a780(idx)` charge une chaine vide (`main+0x1dad0b8`) et continue dans `main+0xe7a790(idx, const SafeString*)`, qui appelle `main+0xe89ae0`, puis `main+0xe7a240` (ecran principal), puis `main+0xe213c8` ;
  - [V] table de libelles a `main+0x1daa3b0` (0x10 octets par entree, vtable `main+0x1bc32c8` = vtable `SafeString`) : indice 0x21 = « 0028 », 0x2a = « 0061 » ;
  - [V] `getMessage(fichier, libelle, sortie)` a `main+0xe84870` renvoie 0 si trouve ; la sortie est remplie par `main+0xf6a1b8`, qui copie un pointeur (+0x0) et un entier 32 bits (+0x8) : texte UTF-16 et nombre de caracteres (le nombre de caracteres est celui de botw-coop).
- `notify.cpp` (notre code) : file de 8 messages (tout fil), affichage depuis le fil du jeu, un message toutes les 3,5 s ; crochet sur `getMessage` qui remplace le texte de « 0028 » (fichier `LayoutMsg/MainScreen_00`) pendant 2 s apres notre demande. Texte UTF-8 -> UTF-16, 46 caracteres au plus.
- [V] Conditions de `main+0xe7a790` lues dans le code : `main+0xe89ae0` renvoie le bit 4 de l'octet `[[main+0x1d67908]] + 0x64c31` (si 1 : rien n'est affiche), puis l'ecran principal doit exister. Le plugin les verifie avant d'afficher et garde le message sinon.
- [V] Piege : le « monde pret » du plugin arrive avant la fin du fondu au noir qui suit l'ecran de chargement ; un bandeau demande 5 s apres (essais `nt2` a `nt4`) n'etait jamais visible, alors que les deux conditions ci-dessus etaient remplies. Avec 12 s d'attente (`nt5`), il s'affiche. Valeur choisie d'apres ces essais, pas mesuree plus finement.
- Messages actuels : « Coop : connecté (joueur N) », « Joueur N a rejoint la partie », « Joueur N a quitté la partie », « Coop : liaison perdue, reconnexion... ».
- [V] `nt1` (deux instances, J2 arrete) : « Joueur 2 a quitté la partie » vu chez J1, accents corrects. Capture `2026-11-13_bandeau_joueur-2-a-quitte.png`.
- [V] `nt5` (une instance) : « Coop : connecté (joueur 1) » a l'entree en jeu. Capture `2026-11-13_bandeau_connecte-a-l-entree-en-jeu.png`. Le jeu de l'essai est en anglais (« Great Plateau ») ; nos messages sont en francais.
- Non vu a l'ecran : « a rejoint » (emis au bon moment dans `nt1`, mais pendant le fondu, avant la correction des 12 s), « liaison perdue ».
- Preuves : `docs/evidence/2026-11-13_bandeau-messages_essais-nt1-a-nt5.log`.

### 5.30 Sauvegardes coop separees (2026-11-13, essai `sv1`) - [V] une instance

- Methode d'apres botw-coop (`docs/reverse-engineering.md`, « Save files ») : le jeu monte ses sauvegardes sous `save` et passe toujours par des fonctions `nn::fs` qui prennent un chemin ; on les accroche et on reecrit `save:/X` en `save:/coop/X`. Code a nous : `saves.cpp`.
- [V] Les 8 fonctions accrochees (`OpenFile`, `CreateFile`, `DeleteFile`, `GetEntryType`, `OpenDirectory`, `CreateDirectory`, `DeleteDirectoryRecursively`, `RenameFile`) et les 7 annexes (`ReadDirectory`, `CloseDirectory`, `ReadFile`, `WriteFile`, `FlushFile`, `CloseFile`, `CommitSaveData`) sont trouvees par leur nom mangle dans la table des symboles du SDK 1.9.0 (journal : « 8 crochets poses », aucun symbole manquant). Les noms mangles ont ete ecrits d'apres les signatures des en-tetes nn d'exlaunch ; c'est cette recherche qui les confirme.
- Premiere ouverture d'un chemin `save:` : copie recursive de `save:/` (sauf `coop*`) vers `save:/coop/`, fichier temoin `save:/coop/seeded`, `CommitSaveData("save")`. Copie incomplete d'une session precedente : effacee et refaite. Echec : `save:/coop` efface, redirection coupee, le jeu utilise ses sauvegardes normales. Les originaux ne sont qu'ouverts en lecture.
- Chemins vus (journal) : `save:/exhibition`, `save:/N/caption.sav`, `save:/N/caption.jpg`, `save:/N/game_data.sav`, `save:/option.sav`, `save:/tracker/trackblock00.sav` (forme `save:/`, pas `save://`).
- [V] Essai `sv1` : « premiere copie faite (8 fichiers, 2144488 octets) » a 15,6 s (ecran-titre), puis tout passe par `save:/coop/`. La partie se charge depuis la copie, au meme endroit. Sur le disque : les 8 fichiers d'origine ont **la meme empreinte SHA-256 qu'avant** ; la copie `coop/` contient les 8 fichiers + `seeded` ; `coop/option.sav` a ete **reecrit par le jeu** (empreinte differente de l'original), l'original non.
- [V] Essai `sv2` : sauvegarde manuelle depuis le menu Systeme (« Save », puis « Save » ; le curseur de confirmation est sur « Cancel » par defaut). Le jeu cree l'emplacement `coop/2/` (`game_data.sav`, `caption.sav`, `caption.jpg`) et reecrit `coop/option.sav` et `coop/tracker/trackblock00.sav` ; les 8 fichiers d'origine gardent leur empreinte, aucun emplacement 2 hors de `coop/`. Capture de la confirmation : `2026-11-13_sauvegarde-menu_confirmation.png`.
- [V] Essai `sv3` : nouvelle session sur le meme dossier ; « copie coop deja faite » (pas de seconde copie) ; « Continue » charge `save:/coop/2/game_data.sav` (la sauvegarde du menu), Link au meme endroit.
- Non verifie : sauvegarde automatique ; une sauvegarde a 100 % (226 fichiers, photos) ; plusieurs profils ; sauvegardes de secours (botw-coop en garde 3, pas nous) ; Eden ; Switch (journal de 1,5 Mo).
- Desactivation : build avec `-DCOOP_NO_SEPARATE_SAVE` (le fichier de reglages est lu apres l'ouverture des sauvegardes par le jeu).
- Preuve : `docs/evidence/2026-11-13_sauvegardes-coop-separees_sv1.log`.

### 5.31 Teleportation vers l'autre joueur, courte distance (2026-11-13, essais `wp1` a `wp4`) - [V] a 16 m, deux instances

- Commande : maintenir le clic du stick gauche 1,5 s (bit 0x10 des boutons, comme « LS » dans `tools/drive.py`). Distance limitee a 250 m ; au-dela, message « partenaire trop loin ». Arrivee sur la position du partenaire, 0,5 m au-dessus.
- Le clic est retenu du jeu pendant qu'il est maintenu ; relache en moins de 350 ms, il est rendu comme un appui de 120 ms (Link s'accroupit normalement). La decision se prend sur l'etat le plus recent d'une manette connectee (bit 0 de `m_Attributes`) et s'applique a tous les etats rendus.
- Ecritures (d'apres botw-coop, « Moving Link (warp) », `player.cpp`, `offsets.hpp`) : corps Havok de Link (hkpRigidBody), position `+0x1c0` et vitesse lineaire `+0x270` (mise a zero) ; matrice de l'acteur `+0x398` ; copie de position de `PlayerInfo` `+0x88` ; hauteurs de depart de chute `Player+0x860` et `+0x20d0` ; puis les memes ecritures pendant 10 images.
- Corps Havok : chaine depuis l'acteur `[[[Acteur+0x578]+0x80]+0x410]` d'abord, puis chaine globale `[[[main+0x1dbfdf0]+0xf0]+0xd28] + 0x5e0 - 0x1c0`. Garde-fous a nous : un corps n'est retenu que si la position qu'il porte est celle de Link a 1 m pres ; la vitesse n'est ecrite que si sa vtable est `main+0x1b87b20` ; une hauteur de chute n'est ecrite que si sa valeur est a moins de 300 m de celle de Link.
- [V] **La chaine globale change d'un lancement a l'autre chez nous** : juste dans `wp1`, elle menait ailleurs dans `wp2` et `wp3` (position lue (-0.30, 1.36, -0.00)) ; le garde-fou a annule la teleportation sans rien ecrire. Dans `wp3`, la chaine depuis l'acteur lue a `+0x5e0` (mauvais decalage, corrige en `+0x1c0`) donnait (0, 0, 0). Dans `wp4`, chaine depuis l'acteur, vtable attendue, position de Link : retenue.
- [V] Essai `wp4` : J1 de (-1024.48, 252.63, 1799.95) vers J2 a 16,0 m en (-1015.75, 250.96, 1813.27) ; arrivee en (-1015.80, 250.94, 1813.38), soit 12 cm de J2, au sol, cœurs inchanges ; pas d'accroupissement (capture `2026-11-13_teleportation_J1-arrive-chez-J2.png`). Appui court de 201 ms ensuite : rendu au jeu, Link accroupi a cote du pantin de J2 (`..._appui-court-accroupi.png`).
- Non verifie : grandes distances (jusqu'a 250 m), pente, eau, falaise, partenaire en vol plane ou en escalade, interieur, vraie manette (seulement le pilote), Eden.
- Preuves : `docs/evidence/2026-11-13_teleportation_essais-wp1-a-wp4.log`.

### 5.32 Cœurs partages et alerte « en danger » (2026-11-13, essais `hp1` a `hp6`) - [V] a l'image, deux instances

- Vie de Link : memes fonctions virtuelles que pour les ennemis (cases 30 `getMaxLife` et 87 `getLife` de la vtable de l'acteur), appliquees a l'acteur du joueur. [V] Lu : 12 / 12 quarts dans la sauvegarde de test, qui affiche 3 cœurs.
- Message `HP <vie> <max>` une fois par seconde, retransmis par le relais avec l'identifiant (essai automatique de plus : 40/40).
- Alerte (idee et seuils d'apres botw-coop) : partenaire a un quart de ses cœurs ou a 2 cœurs (le plus haut), une fois jusqu'a ce qu'il repasse au-dessus de 40 %, au plus toutes les 30 s ; texte « Joueur N en danger : X,YY cœurs, D m ».
- Outil d'essai : `drive.py <nom> hpdown` (build `-DCOOP_REMOTE_PAD`) ecrit 4 quarts dans la vie du joueur pilote.
- [V] `hp1`, `hp2` : J2 « vie locale mise a 4 quarts » puis relu 4 / 12 ; chez J1 « Joueur 2 en danger : 1,00 cœurs, 0 m » puis « bandeau demande (36 caracteres) ».
- Captures : echec pendant `hp1` a `hp4` (« aucune image obtenue ») ; la duplication d'ecran ne rendait aucune image meme jeu en marche, ecran allume, sans verrouillage. Apres que l'utilisateur a bouge la souris, elle a remarche (18/30 images) : Windows avait mis l'affichage en veille. Une copie d'ecran GDI (Pillow) donne l'image Vulkan en noir et laisse voir le bureau : essayee puis retiree.
- [V] `hp5` : chez J2, la barre de vie montre 1 cœur rouge et 2 vides apres `hpdown` (`2026-11-13_coeurs_J2-a-1-coeur.png`).
- [V] `hp6` : chez J1, juste apres, bandeau « Joueur 2 en danger : 1,00 cœurs, 0 m », « œ » bien affiche (`2026-11-13_coeurs_alerte-chez-J1.png`).
- Piege d'analyse : les horodatages des journaux de J1 et J2 partent chacun du lancement de leur instance (decalage ~13 s dans ces essais) ; l'alerte part en fait dans la seconde qui suit la baisse.
- Preuve : `docs/evidence/2026-11-13_coeurs-alerte-partenaire_hp1-hp2.log`.

### 5.33 Armure du partenaire sur le pantin (2026-11-13, essais `gr1` a `gr3`) - [V] a l'image, deux instances (tenues annoncees par option d'essai)

- Methode (d'apres botw-coop, reverse-engineering.md, « Worn armor » ; reecrite) : les pieces portees sont des acteurs `Armor_<id>_Head` / `_Head_B` / `_Upper` / `_Lower` poses sur Link ; une piece a une seule liste de modeles ; un acteur avec la liste de modeles d'une armure et l'ASList du pantin anime l'armure avec les clips de Link.
- [V] RomFS 1.9.0 de l'utilisateur : 413 packs `Armor_*` (168 `_Head`, 18 `_Head_B`, 112 `_Upper`, 115 `_Lower`), 116 listes de modeles, une par pack. `tools/build_puppet.py` genere `CoopGear_<modele>` (116 acteurs : IA du moine, sequences du pantin, modele de l'armure ; ActorInfo : entree du pantin avec `bfres` / `mainModel` / boite de la piece) et `botw-coop/gear-map.bin` (CRC32 du nom de piece -> acteur, 413 entrees, 18 180 octets).
- [V] `gr1` : sur Link (sauvegarde de test), seuls `Armor_Default_Head/Upper/Lower` et `Armor_Default_Extra_00/01`, **exactement a la position de Link** ; le plugin les ignore (sous-vetements) et n'annonce donc rien.
- Joueur local : toutes les 30 images, pieces `Armor_*` (hors `Armor_Default`) a moins de 0,5 m de Link ; une piece disparue doit l'etre 3 s avant d'etre annoncee (chargements, idee de botw-coop). Message `GEAR <tete> <torse> <jambes>` (CRC32 hexadecimal, 0 = rien) une fois par seconde, retransmis par le relais (essai automatique de plus : 41/41).
- Partenaire : une piece par emplacement, creee eveillee pres du pantin, retrouvee par son nom, posee chaque image sur la matrice du pantin (`SetActorMtx`) ; quand une piece apparait, la sequence du pantin est relancee en meme temps sur le corps et les pieces (meme image), pour qu'ils restent en phase. Changement de tenue : ancienne piece supprimee, nouvelle creee. Pantin detruit ou partenaire parti : pieces supprimees si elles sont encore dans la liste des acteurs ; retour a l'ecran-titre : oubliees sans y toucher.
- [V] `gr2` (une instance, `-DCOOP_TEST_SPAWN -DCOOP_TEST_GEAR`) : capuche, tunique (avec sa cape) et pantalon hyliens crees en 5 images et dessines sur le pantin ; ils suivent la nage, l'escalade et la marche (`2026-11-13_armure_pantin-test_tenue-hylienne.png`, `..._suit-les-animations.png`).
- [V] `gr3` (deux instances, `-DCOOP_TEST_WEAR` : J1 annonce la tenue 001, J2 la tenue 005, les sauvegardes de test n'ayant pas d'armure) : chaque jeu cree les pieces annoncees par l'autre ; a l'image, un jeu voit son partenaire en tenue hylienne, l'autre en tenue verte (`2026-11-13_armure_deux-instances_partenaire-en-tenue-001.png`, `..._005.png`). Changement de tenue en direct vu aussi (numeros intervertis par le relais a la reconnexion : 3 pieces retirees, 3 creees, en 1 image).
- **Defaut trouve** : un relais lance a 21:06 etait reste ouvert ; sous Windows, `SO_REUSEADDR` laissait le nouveau relais ecouter le meme port sans erreur, et les jeux se sont connectes a l'ancien (qui ignorait `GEAR`). Relais corrige : `SO_EXCLUSIVEADDRUSE` sous Windows, un doublon refuse maintenant de demarrer.
- Pieges d'essai : (1) pantin droit devant dans l'axe de la camera = cache par le corps de Link (deja vu en cp3, cp5) ; l'ecarter sur le cote. (2) Apres une reconnexion, les numeros du relais peuvent changer : `drive.py ... to N` vise alors le joueur N du relais mais la fenetre N du lancement.
- **Non verifie** : releve d'une vraie piece portee (aucune armure dans les sauvegardes de test ; seule la position des `Armor_Default_*` sur Link est mesuree) ; teintures (couleurs des pieces teintes : le modele est commun, la couleur n'est pas transmise) ; pieces qui cachent les cheveux ou les oreilles ; armes et bouclier (pas encore faits).
- Preuve : `docs/evidence/2026-11-13_armure_essais-gr1-gr3.log`.

### 5.34 Armes, bouclier, arc portes par le partenaire (2026-11-13, essais `gv1`, `wp1` a `wp4`, `wd1`) - [V] par les journaux et les positions, deux instances ; [?] a l'image

- **Objets dans l'inventaire de test** (option `-DCOOP_TEST_GIVE`, jamais dans la build a jouer) : `PauseMenuDataMgr::itemGet(this, SafeString nom, nombre, modificateur)` a `main+0xd921bc`, instance `**(main+0x1d67af0)`, compte de la liste a `+0x78` (d'apres botw-coop, offsets.hpp ; reverifie sur notre image : prologue de fonction, 8 appelants ; l'emplacement est lu par 88 sites). [V] `gv1` et suivants : 6 objets ajoutes (armure hylienne, epee, bouclier, arc ; compte 1 -> 7).
- Menu pilote a l'aveugle (ecran en veille, l'utilisateur ne pouvait pas le reveiller) : [V] arc + carquois equipes a chaque fois, bouclier une fois ; **epee et armure jamais** (curseur pas ou prevu). Le releve d'une vraie armure portee reste donc **non verifie**.
- [V] Objets portes = acteurs `Weapon_*` qui suivent Link : arc a (-0,05 ; 1,18 ; -0,10) m et carquois a (-0,12 ; 0,89 ; -0,05) m dans le repere de Link (dos). Il existe aussi des fourreaux (`Weapon_Sheath_*`, `Lsheath`, `SpearSheath`). RomFS 1.9.0 : 269 packs `Weapon_*`, 266 a une seule liste de modeles (3 sans : `Weapon_Sword_072`, `_080`, `_081`, ecartes), 265 modeles -> 265 acteurs `CoopWeapon_<modele>` (`weapon-map.bin`, 13 840 octets).
- **Liaison aux os essayee puis ecartee** (`wp2`, `wp3`) : adresses de botw-coop reverifiees sur notre image (constructeur `ModelBindInfo` 0x1096f68 qui ecrit jusqu'a +0x98 ; `calc` 0x1097300 = 5e case de la vtable 0x1d1cab8 ; `ActorLinkConstDataAccess::acquire` 0x1517e60 ; `setModelBindInfo` 0x1533750 range l'info a `Actor+0x4d0` sauf si le bit 5 de `+0x520` est mis ; `clear` 0x1533760). Lecture du code de `calc` : parent valide seulement a l'etat 1 avec le bit 1 de `+0x685` ; l'os est cherche par nom via un accesseur a `+0x30` de l'info (0xf78cfc) ; s'il n'est pas trouve, indices `0xffff` -> faux. En jeu, Link a bien l'etat 1, `+0x685` = 0x17, un modele a `+0x4e0`, mais la recherche echoue presque toujours (7/7 os lus seulement ~10 s, `Pod_A` a 1,29 m, `Weapon_R` a 0,73 m). Cause non trouvee.
- **Methode retenue** : 10 fois par seconde, acteurs `Weapon_*` a moins de 3 m, gardes s'ils sont a moins de 0,9 m de l'axe de Link et entre 0,30 et 2,2 m au-dessus de ses pieds (un objet pose au sol est ignore) ; matrice de chacun dans le repere de Link. Message `WPN <emplacement> <crc> <12 valeurs>` a chaque envoi pour les emplacements occupes, les vides une fois par seconde (relais : essai automatique de plus, 42/42). Chez le partenaire : `CoopWeapon_<modele>` cree pres du pantin, pose chaque image a `pantin x position relative`. Le mouvement reel (balancement, arme en main) est reproduit a 10 Hz, sans dependre des animations du pantin. Moins d'objets qu'avant : doit tenir 0,5 s.
- [V] `wp4` (une instance, pantin de test) : copies creees en 5 images, a 3 m (decalage du pantin de test), meme hauteur.
- [V] `wd1` (deux instances) : J1 annonce l'arc et le carquois ; J2 cree `CoopWeapon_Weapon_Bow_001` et `CoopWeapon_Weapon_Quiver_001` ; positions chez J2 = positions reelles chez J1 a 1 cm pres, a l'arret et apres 7 m de marche.
- **Non verifie** : image (ecran en veille pendant tous ces essais) ; epee en main, attaque, objet lance ou pose (devrait disparaitre : le filtre de hauteur et de distance l'ecarte) ; changement d'arme ; nage et escalade.
- Preuve : `docs/evidence/2026-11-13_armes_essais-wp1-wd1.log`.

### 5.35 Vraie armure et vraies armes, a l'image ; cout du plugin (2026-11-14, essais `vi1`, `vd1`) - [V] une instance ; [?] gain de performance

- [V] `vi1` (une instance, `-DCOOP_TEST_SPAWN -DCOOP_TEST_GIVE`, ecran reveille) : menu pilote **en le voyant**. Suite de touches qui marche sur la sauvegarde de test une fois les 6 objets recus : `PLUS` (le menu s'ouvre sur l'onglet des arcs) ; `A A` (arc) ; `LEFT` (onglet des armes, dernier emplacement) puis `LEFT` x4, `A A` (epee) ; `RIGHT` x10 (onglet des boucliers), `A A` ; `RIGHT` x4 (onglet des armures), puis `A A`, `RIGHT`, `A A`, `RIGHT`, `A A` (capuche, tunique, pantalon) ; `B`.
- [V] **Releve d'une vraie armure portee** : `armure : portee Armor_001_Head_B / Armor_001_Upper / Armor_001_Lower` (la capuche equipee est la piece `_Head_B`), 0,3 s apres la fermeture du menu ; les 3 pieces `CoopGear_*` creees en 5 images.
- [V] **Vraies armes** : 5 objets releves (epee, fourreau, bouclier, arc, carquois), 5 `CoopWeapon_*` crees ; a l'image, le Link temoin porte la capuche, la tunique, le bouclier et l'arc dans le dos (`2026-11-14_equipement_temoin-porte-armure-et-armes*.png`).
- Le Link temoin de `COOP_TEST_SPAWN` fait defiler ses animations toutes les 4 s : sur les images, il est en « chute » (bras leves) puis en « vol plane » (couche). Ce n'est pas un defaut. Les armes etant posees dans le repere du corps (pas sur les os), elles gardent leur place « debout » quand le temoin joue une autre animation que le joueur local ; a deux joueurs, corps et objets viennent du meme joueur et restent d'accord.
- Essai a deux instances `vd1` interrompu : l'utilisateur utilisait le PC (fenetres reduites, autre jeu en plein ecran). Refait en `ve1` sur le second ecran (voir plus bas).
- [V] `ve1` (deux instances, `-DCOOP_TEST_GIVE`, fenetres sur l'ecran 2) : J1 equipe tout par le menu (la suite de touches a perdu des appuis sous charge ; pantalon et bouclier equipes ensuite pas a pas, en voyant l'ecran). A chaque etape, J1 annonce exactement ce qu'il porte (d'abord capuche + tunique + 4 objets, puis les 3 pieces et 5 objets) et J2 cree les copies en 5 a 10 images. A l'image, J2 voit le Link de J1 avec capuche, tunique, pantalon, bottes, bouclier, epee et arc dans le dos (`2026-11-14_equipement_deux-instances_J2-voit-J1-equipe*.png`). **Couleurs fausses** : voir 5.36.
- **Defaut trouve (mesure)** : temps du plugin par image 0,2 ms a l'entree en jeu, puis **1 a 3 ms** (`vi1` : 1,0-1,5 ms ; `vd1` : 0,8 -> 2,9 ms en 3 min, a deux). Option de mesure `-DCOOP_PERF_DETAIL` : temps moyen et maximal de chaque module, nombre d'acteurs et d'appels a `svcQueryMemory` par image dans le bilan `perf` ; `-DCOOP_PERF_OLDWALK` refait l'ancien parcours pour comparer.
- Mesures a deux instances, joueurs immobiles, ~690 acteurs (PC charge par un autre jeu : les temps sont bruites, les comptes d'appels non) :
  - `pa1` (ancien parcours) : **1,4 a 2,0 ms** ; un parcours de la liste ~350 us ; pantin 230-700, ennemis ~330, armes ~130, drapeaux ~350 us.
  - `pb1` (un releve de la liste par image, `TakeSnapshot`, partage par tous les appelants, tous dans le fil du jeu) : 0,9 a 1,4 ms ; pantin 25-230, ennemis 100-200, armes 60-80 us.
  - `pd1` : 68 a 263 appels `svcQueryMemory` par image ; un cache de 64 plages n'y change rien.
  - `pe1` : un acteur deja present dans le releve precedent et toujours chaine dans la liste n'est pas reverifie (le jeu le retire de la liste avant de le liberer) : **0 a 3 appels par image**, part « debut » de 700-900 a ~400 us.
  - `pf2` (version retenue : cache remis a 8 plages, essai de la derniere plage trouvee en premier ; drapeaux relus par tranches) : 1,2 a 1,4 ms a 24 images/s sous charge. Mesure propre (PC libre) : **a refaire**.
- **Drapeaux** : les 42 031 booleens etaient relus d'un bloc toutes les 15 images (pics de 7 a 46 ms dans les maxima, sous charge). Ils sont maintenant relus 1/15 par image ; les echanges (drapeaux recus, resynchronisation) gardent leur rythme. [V] par les journaux (`pf2`) : instantane complet pris, changement detecte et envoye, etat complet recu par J2. Les maxima restent eleves sous charge : on ne sait pas separer le cout reel de l'attente du processeur.
- Preuve : `docs/evidence/2026-11-14_equipement_vraie-armure-et-armes_vi1.log`, `2026-11-14_equipement_menu_armure-hylienne-epee-bouclier-arc-equipes.png`, `2026-11-14_performance_releve-des-acteurs_pa1-pf2.log`.

### 5.36 Couleurs de l'armure du partenaire (2026-11-14, essais `ve1`, `cc1` a `cc7`) - [X] couleurs fausses, cause trouvee, pas de correctif

- **Mise a jour 2026-11-15 (5.53)** : la cause ci-dessous etait mal comprise. Le partenaire montrait la couleur d'origine de la tenue ; c'est la tenue de J1 qui etait teinte (valeur 1 donnee par l'option d'essai). Voir 5.53.

- [V] A l'image, les pieces `CoopGear_*` n'ont pas les couleurs de la piece portee : la tenue hylienne (bleue sur le vrai Link) apparait gris sombre a motif blanc (deja le cas sur les images du 2026-11-13, non remarque alors) ou brun-rouge et vert a contre-jour (`2026-11-14_armure_couleurs-par-defaut_essai-cc7.png`, `..._J2-voit-J1-equipe_agrandi.png`).
- [V] Cause : dans le pack d'origine, la couleur est appliquee par une sequence. `Armor_001_Upper` a la liste `Upper_Common` : `ColorChange` -> `Upper_Common_ColorChange` (un element, type 83, fichier « Upper ») et `SkinColor` -> `Player_SkinColor`. Nos pieces n'ont que les sequences de mouvement du pantin. Sur les 413 pieces : 141 sans liste de sequences ; les autres ont `Head_ColorChangeOnly`, `Upper_Common`, `Lower_ColorChangeOnly`, `*_SkinColorOnly`, `*_Nocturne`, etc. Le modele `Armor_001.sbfres` contient des animations de materiau `Head_ftp`, `Upper_ftp`, `Lower_ftp` ; `Armor_001.Tex.sbfres` contient 16 textures de couleur par piece (`Armor_001_Upper_Alb.0` a `.15`, une par teinture).
- [X] Essais sans succes :
  - `cc2`, `cc3` : la liste de la piece ajoutee a nos acteurs, `ColorChange` jouee dans le creneau 1 (meme fonction du jeu, `main+0x149f24c`, 5e argument). Les pieces **ne se creent plus** (introuvables apres 600 images), avec ou sans les parametres d'armure (`Item`, `Armor`...) fusionnes dans ceux du PNJ.
  - `cc4` : leur propre liste sans les sequences de couleur -> creees : ce sont les elements de couleur qui bloquent la creation.
  - `cc5`, `cc7` : `VariationMatAnim` = `Upper_ftp` puis `Upper`, image 0, dans la liste de modeles -> creees, couleur inchangee.
- Remarque : la creation d'un acteur echoue parfois une fois sous forte charge (`cc1` : `CoopPlayer` introuvable apres 601 images, repli sur le PNJ ; `cc4` : une piece), puis reussit au nouvel essai.
- Pistes non essayees : un acteur genere avec l'IA et le profil d'une armure (`Armor`, `ArmorUpper`) plutot que ceux du PNJ ; ecrire directement le choix de texture dans le materiau a l'execution. Teintures : de toute facon non transmises.
- `ra1` (option d'essai `-DCOOP_TEST_REALARMOR` avec `COOP_TEST_SPAWN` + `COOP_TEST_GEAR`) : les **vraies** pieces du jeu (`Armor_001_Head/Upper/Lower`) creees a la place des `CoopGear_*` : creees en 5 images et posees sur le pantin (positions identiques), pas sur le Link local. **Couleurs et animation non vues** : ecran 2 occupe par l'utilisateur, et la capture interne de Ryujinx (F8) ne repond pas sans le focus.
- [X] `ra2` (2026-11-15, meme option, a l'image) : les vraies pieces `Armor_001_*` creees en 5 images ont **les memes couleurs fausses** (capuche et tunique gris sombre a motif, manches brun-rouge et vert) et **ne suivent pas le squelette** du pantin (tunique en croix, bras tendus, pendant que le pantin bouge). Captures `2026-11-15_vraies-pieces-armure-couleurs_ra2.png`, `..._zoom_ra2.png`. Conclusion : la couleur ne vient pas de nos fichiers generes ; une piece seule, hors du Link joueur, n'est pas coloree par le jeu. Piste abandonnee (pire : plus d'animation).

### 5.37 Sauvetage par le partenaire (2026-11-14, essai `rv2`) - [V] par les journaux, deux instances

- D'apres botw-coop (reverse-engineering.md, gestionnaire de degats du joueur ; reecrit) et **reverifie sur notre image 1.9.0** : `tryRevive(joueur)` a `main+0xcead24` (debut de fonction), un seul appel, a `main+0xca93f8`, juste apres `ldr w8, [x0] ; cmp w8, #0 ; b.gt` (vie <= 0) ; s'il renvoie faux, saut a `0xca9b84` (Game Over). Il essaie la Grace de Mipha puis une fee.
- `revive.cpp` : crochet sur `tryRevive`. Le jeu essaie d'abord ; si rien ne sauve Link et que le partenaire est en jeu, vivant (vie annoncee > 0) et a moins de `revive_range` m (defaut 150), la vie est mise a 3 cœurs (ou au maximum s'il est plus bas) et la fonction renvoie vrai. Au plus un sauvetage toutes les `revive_delay` s (defaut 120). Message dans le bandeau. `revive=0` coupe tout.
- Outil d'essai `drive.py ... lift` (bit 56, build `COOP_REMOTE_PAD`) : Link pose 50 m plus haut par la meme ecriture que la teleportation (hauteurs de depart de chute comprises), il retombe.
- [V] `rv2` (3 cœurs, J2 a cote) : 1re chute -> `sauvetage : Link releve par le partenaire (J2 a 0 m), vie 0 -> 12 quarts`, sequence `LandDamage`, pas de Game Over ; Link marche ensuite (9 m au stick). 2e chute 20 s plus tard -> `refuse (sauvetage trop recent)` -> Game Over, le monde se recharge.
- Fenetres de jeu reduites pendant tout l'essai : les deux jeux tournent et se pilotent normalement ainsi.
- Partenaire prevenu : message `SAVED <distance>` (relais : retransmis, essai automatique de plus, 43/43) ; le partenaire affiche « Vous avez sauvé le joueur N ! ». [V] `rv3` : J1 releve, J2 affiche le message, le relais le journalise. [V] `rv3`, jeu de J2 ferme : J1 retombe -> `refuse (pas de partenaire en jeu)` -> Game Over.
- [V] `rv5` (2026-11-14) : partenaire trop loin -> refuse. [V] `rv8` (2026-11-15) : **partenaire mort** : J1 sauve, retombe (trop recent -> Game Over) ; J2 tombe 2,5 s apres -> `refuse (partenaire sans vie connue ou mort, ..., vie du partenaire 0 quarts)` -> Game Over. La vie annoncee par J1 (message `HP`, une fois par seconde) etait bien 0 : pas un partenaire « inconnu ». Le refus journalise desormais cette vie. Preuve : `docs/evidence/2026-11-15_sauvetage-partenaire-mort-rv8.txt`.
- **Non verifie** : a l'image (relevement, bandeau) ; mort par un coup d'ennemi, noyade, lave. Pas d'etat « a terre » a relever : le sauvetage est immediat.
- Preuve : `docs/evidence/2026-11-14_sauvetage-par-le-partenaire_rv2.log`, `2026-11-14_sauvetage_partenaire-prevenu-et-absent_rv3.log`.
- [V] `gf2` : chute reelle (J1 tombe d'une falaise en marchant) -> releve, partenaire a 47 m (`2026-11-14_dons-d-armes_gf2-gf3.log`).

### 5.38 Dons d'armes (2026-11-14, essais `gf2`, `gf3`) - [V] par les journaux, deux instances

- Regle (a nous) : une arme **portee** par le joueur (dans la zone « portee » de 5.34 au releve precedent), qui la quitte en restant dans le monde (lachee ou lancee), est surveillee 10 s. Si elle reste immobile 1 s (moins de 3 cm par releve : une arme maniee bouge et revient dans la zone) et que le partenaire est a moins de 3 m, elle est donnee : `GIFT <nom> <durabilite>`, l'acteur est supprime chez nous, le partenaire l'ajoute a son inventaire. Les armes jamais portees (au sol, lachees par un ennemi) ne sont jamais donnees ; les fourreaux sont ignores.
- Durabilite : `getLife` (case 87) de l'acteur de l'arme, d'apres botw-coop (« Trading ») ; ajout : `PauseMenuDataMgr::itemGet` (5.34), regroupe dans `game::AddInventoryItem` (aussi utilise par `COOP_TEST_GIVE`). Defaut corrige au passage : l'emplacement `main+0x1d67af0` pointe dans les donnees de `main`, pas dans le tas.
- Relais : `GIFT` retransmis (essai automatique de plus, 44/44). Le plugin n'accepte en reception que des noms `Weapon_*`.
- [V] `gf2` : epee lancee (R) a 22 m -> `a quitte Link, surveillee 10 s`, partenaire trop loin, rien donne.
- [V] `gf3` (les deux joueurs au point de depart) : J1 equipe l'epee puis la lache par le menu (2e option, « Lâcher ») -> `donne au joueur 2, a 1.5 m de lui` (valeur 2000) ; chez J2 : `recu du joueur 1 -> inventaire ok, objets 7 -> 8` ; l'epee n'est plus dans le monde de J1.
- [V] **Bouclier** (essai `gs1`, deux instances, 2026-11-14) : J1 equipe arc + bouclier (`PLUS`, `A A`, `LEFT` x5, `RIGHT` x10, `A A`, `B`), puis rouvre le menu et lache le bouclier (`A`, `DOWN`, `A`, comme l'epee) -> `Weapon_Shield_001 (valeur 2000) donne au joueur 2, a 1.5 m` ; J2 : `recu du joueur 1 -> inventaire ok, objets 8 -> 9`. Aucun changement de code : le don vaut pour tout acteur `Weapon_*` porte (sauf fourreau). Preuve : `docs/evidence/2026-11-14_dons_bouclier_gs1.log`.
- **Arc non essaye** : deux essais a l'aveugle (`PLUS`, `LEFT`, `A`, `DOWN`, `A`) n'ont rien lache ; position du curseur inconnue sans image. A refaire en voyant le menu.
- **Non verifie** : a l'image ; arc ; arme lancee jusqu'au partenaire ; bonus d'arme (modificateurs) : non transmis ; materiaux et nourriture : pas faits.

### 5.39 Repas partages (2026-11-14, essai `ml1`) - [V] par les journaux, deux instances

- Detection (idee de botw-coop, « The pause menu stops the world » : `WM_Time` ne bouge pas menu ouvert ; methode a nous, plus simple) : toutes les 15 images, si la vie monte alors que l'heure du monde est exactement la meme qu'au releve precedent, sans recalage d'heure par la session dans les 2 s (`world_sync::g_LastTimeAdjustMs`) ni passage dans `tryRevive` dans les 3 s, c'est un repas. Le gain (quarts) part au partenaire : `MEAL <quarts>` ; il est soigne d'autant, sans depasser son maximum, avec un message. Un soin recu n'est pas renvoye (pas d'echo). `meal=0` coupe tout.
- Pomme : `Item_Fruit_A`, `cureItemHitPointRecover` = 2 dans l'ActorInfo de la RomFS de l'utilisateur ; ajoutee en tete de `COOP_TEST_GIVE` (5 pommes). Menu : depuis l'onglet des arcs, `RIGHT` x14 mene a l'onglet des materiaux ; la 1re option d'une pomme est « Manger ».
- [V] `ml1` : J1 et J2 a 1 cœur (`hpdown`) ; J1 mange une pomme -> `repas : vie 4 -> 6, heure figee a 99.395 (menu) -> partage` ; J2 -> `soin de 2 quarts recu du joueur 1, vie 4 -> 6` + bandeau ; relais : un seul `MEAL` ; aucun soin renvoye a J1.
- Limites : effets des plats (resistance, vitesse...) non partages ; une hausse de vie avec l'heure figee pour une autre raison (heure bloquee par le jeu en debut de partie, 5.12) serait prise pour un repas ; pas vu a l'image.
- Relais : `MEAL` retransmis (essai automatique de plus, 45/45).
- Preuve : `docs/evidence/2026-11-14_repas-partages_ml1.log`.

### 5.40 Refus de version et latence simulee (2026-11-14, essais `vr1`, `vr2`) - [V] par les journaux

- Version du protocole : `coop::protocol::Version` (`plugin/overlay/source/program/protocol.hpp`) et `PROTOCOL_VERSION` (`tools/relay.py`), egales (verifie par `test_relay.py`). A augmenter des que le sens d'un message change.
- Plugin : envoie `VER <n>` des la connexion, avant tout etat. `HELLO <id> <n>` du relais : version differente ou absente (relais plus ancien) -> liaison coupee, un seul bandeau « Coop : versions différentes (relais X, mod Y) », nouvel essai dans 60 s (au lieu de 3 s). `REFUSE <n>` du relais : meme chose.
- Relais : version differente, ou etat envoye sans `VER` (plugin d'avant ce controle) -> `REFUSE <n>`, liaison fermee, rien n'est retransmis, aucun `BYE` (le jeu n'est jamais entre dans la session). Un jeu qui n'a pas encore annonce sa version ne recoit rien de la session. Outils de test (`PILOT`, `PAD`) dispenses. Journal des refus limite (3 premiers puis 1 sur 100 par adresse).
- Correctif au passage : une ligne qui coupe la liaison dans `Receive()` aurait fait deborder `s_RxLen` (taille non signee remise a 0 puis diminuee) ; on sort de la boucle des que `s_Fd < 0`.
- Essai de latence : `relay.py --lag <ms> --jitter <ms>` retarde chaque ligne envoyee, sans changer l'ordre pour un meme joueur. `run-live.ps1 -RelayArgs '...'` les passe au relais. `--pretend-version <n>` : le relais se presente avec une autre version (essai du refus).
- [V] `test_relay.py` : 53/53 (7 nouveaux : versions egales, HELLO avec version, refus d'une autre version, jeu sans version isole puis refuse, rien de retransmis ni annonce, retard >= 0,3 s avec `--lag 300`, ordre garde avec `--jitter 200`).
- [V] `vr1` (une instance, relais `--pretend-version 99`) : plugin `version du relais 99, la notre 1 : liaison refusee, nouvel essai dans 60 s` ; relais `joueur 1 refuse : version 1, relais v99` ; nouvel essai 60 s plus tard (20:54:45 puis 20:55:45), meme refus. Bandeau mis en file (« Coop : versions différentes (relais 99, mod 1) ») ; pas affiche car le jeu est reste a l'ecran titre (le pilote ne peut pas le commander sans liaison) : affichage non verifie.
- [V] `vr2` (deux instances, `--lag 150 --jitter 50`) : versions acceptees (J1, J2), entree en jeu, etat complet, Link du partenaire cree chez J1, sauvetage de J1 par J2 annonce dans les deux sens. Chez J2, creation de `CoopPlayer` echouee une fois (repli sur le PNJ) : defaut deja vu sous charge (5.36, essai cc1), sans lien avec la version ; a surveiller.
- Preuves : `docs/evidence/2026-11-14_refus-de-version_vr1.log`, `2026-11-14_latence-simulee_deux-instances_vr2.log`.

### 5.41 Link du partenaire : nouvel essai au lieu du repli definitif (2026-11-14, essais `pr1`, `pr2`) - [V] par les journaux

- Defaut : sous charge, `CoopPlayer` demande n'apparait parfois pas en 600 images (essais cc1, vr2) ; le plugin passait alors au PNJ pour toute la session.
- Correctif : au chargement des reglages, le plugin ouvre `content:/Actor/Pack/CoopPlayer.sbactorpack` (meme fonction `nn::fs::OpenFile` que pour `botw-coop.txt`) -> `config::g_PuppetInstalled`. Installe : apres un echec, nouvelle demande de `CoopPlayer` ; repli sur le PNJ seulement apres 4 echecs de suite. Absent : PNJ tout de suite (20 s gagnees). Quand le PNJ de repli disparait (partenaire parti, acteur detruit), la creation suivante redonne sa chance au Link.
- Fait mesure (`pr1`) : un nom d'acteur inconnu est **refuse tout de suite** par `RequestCreateActorAwake` (retour faux), il n'expire pas. (Le journal de pr1 affiche « CoopPlayer » car il ecrivait le nom par defaut, pas le nom demande ; essai abandonne.) Option d'essai retenue : `-DCOOP_TEST_PUPPET_FAIL=N`, les N premieres apparitions du Link sont ignorees puis l'acteur est retire.
- [V] `pr2` (deux instances, N = 2) : chez les deux, `installe (0x0)`, echec 1, echec 2, puis `CREE apres 5 images ... "CoopPlayer"`. Chez J2, la 1re tentative etait un **vrai** echec (acteur absent apres 600 images, pas seulement ignore) : rattrape par le nouvel essai.
- Non essaye : repli apres 4 echecs ; retour au Link apres disparition du PNJ ; mod sans le fichier CoopPlayer.
- Preuves : `docs/evidence/2026-11-14_link-partenaire_nouvel-essai-de-creation_pr2.log`, `..._nom-inconnu-refuse_pr1.log`.

### 5.42 Inventaire lu ; dons avec bonus d'arme ; dons de materiaux (2026-11-14, essais `wb1`, `mt1`, `mt2`) - [V] par les journaux, deux instances

- **Lecture de l'inventaire** (`game::ReadPouch`) : liste `sead::OffsetList` de `PauseMenuDataMgr` a +0x68 (noeuds precedent / suivant, compte +0x78, decalage +0x7c = 8) ; objet : noeud +0x08, type +0x18, valeur +0x20, equipe +0x24, nom +0x30, valeur du bonus +0x80, bits +0x88. D'apres botw-coop (reverse-engineering.md, « PauseMenuDataMgr ») ; [V] `wb1` : 8 objets relus, noms, types (0 epee, 1 arc, 3 bouclier, 4-6 armure, 7 pomme, 9 tablette `Obj_DRStone_Get`), valeurs (2000, 5 pommes) et bonus conformes a ce qui a ete donne.
- **Bonus d'arme** : `itemGet` recoit `WeaponModifierInfo {u32 bits; s32 valeur}` (d'apres botw-coop ; [V] l'epee d'essai donnee avec 1/10 est relue 1/10). L'acteur lache ne dit pas ou est son bonus : les armes de l'inventaire sont relues ~3 fois par seconde, une arme qui en sort est notee 15 s (nom, bonus) ; l'arme qui quitte Link prend le bonus de la derniere notee sous son nom. `GIFT <nom> <durabilite> <bits hex> <valeur>` ; **protocole v2** (relais et plugin).
- [V] `wb1` (`-DCOOP_TEST_GIVE -DCOOP_TEST_BONUS`) : J1 equipe puis lache l'epee -> `sorti de l'inventaire (bonus 1/10)`, `donne au joueur 2 ... bonus 1/10` ; J2 `recu ... inventaire ok, objets 8 -> 9`, les deux epees de J2 relues `bonus=1/10` (la sienne et la recue).
- **Materiaux** : [V] `mt1` : « Tenir » (`A`, `DOWN`, `A` sur une pomme, puis `PLUS`) met l'acteur `Item_Fruit_A` dans les mains de Link, 1,28 m au-dessus de ses pieds (conforme a botw-coop : ~1,1 m) ; `A` le pose. Un `Item_*` tenu (meme zone que les objets portes) qui quitte les mains est surveille comme une arme lachee ; pose immobile a moins de 3 m du partenaire -> `GIFT Item_... 1`, acteur retire, `itemGet(nom, 1)` chez le partenaire.
- [V] `mt1` : un autre acteur `Item_Conductor` reste a 0,84 m de Link sans etre tenu -> filtre : seuls les noms deja vus dans l'inventaire (materiaux, plats, relus toutes les 3 s) comptent. [V] `mt2` : plus de `Item_Conductor` ; pomme posee a 2,1 m de J2 -> J2 `relu dans l'inventaire Item_Fruit_A valeur=6` (5 -> 6) ; pomme tenue puis rangee par `B` : surveillee, l'acteur disparait, **aucun don**.
- Limites : un acteur = un objet (une pile tenue part objet par objet) ; materiaux lances dans une marmite pres du partenaire : risque de don au lieu de cuisson (non essaye) ; seuls les `Item_*` (pas les `Animal_Insect_*`, minerais `Obj_*`...) ; bonus non essaye sur un arc ou un bouclier ; pas vu a l'image.
- Preuves : `docs/evidence/2026-11-14_dons_arme-avec-bonus_wb1.log`, `2026-11-14_dons_materiaux_mt1-mt2.log`.

### 5.43 Le partenaire sur la carte (2026-11-14, essais `mp1`, `mp2`) - [V] par les journaux, deux instances ; [?] a l'image

- Methode et adresses d'apres botw-coop (reverse-engineering.md, « Map stamps ») : la carte garde ses propres objets « tampon » (ecrire `MapApp_MapIconNo/Pos` ne change rien a l'ecran, selon eux). **Reverifie sur notre image 1.9.0** (capstone, `tools/analysis/xref.py`) : `main+0xd8aaa0` parcourt la reserve (`+0x610` nombre, `+0x618` tableau), prend le premier tampon sans le bit 0x10, appelle sa vtable `+0xb8` (setPos) avec la position, ecrit l'icone a `+0x1c` (bit 0x4000), pose le bit 0x8, appelle `+0xc8` (setActive(true)) puis `main+0xd7b8e4` (setVisible : bit 0x200) ; un seul appelant (`main+0xd8aa2c`). Vtable des tampons `main+0x1cdd340` : `+0xb8` = `0xd7b528`, `+0xc8` = `0xd81d04`, `+0xd8` = `0xd7b9bc`. Gestionnaire : global `main+0x1e17ef8` (165 references).
- Module `map_marker` (a nous) : une fois par seconde, tampon icone 34 pose a la position du partenaire, deplace par setPos, retire par setActive(false) quand le partenaire part ou si `map=0`. Nos tampons portent `0x5` dans les 4 bits bas de la mantisse de chaque coordonnee (idee de botw-coop, valeur a nous) ; au chargement d'une partie, ceux restes dans la sauvegarde sont retires.
- [V] `mp1`/`mp2` : reserve de 100 tampons ; chez les deux joueurs, tampon pose en reserve n.0, icone 34, bits 0x7638 puis 0x211 (actif, visible), a la position du partenaire ; J2 souleve de 50 m -> tampon relu a y = 287,7 pendant la chute puis 252,6 ; jeu de J2 ferme -> `retire (partenaire absent) -> ok, bits relus 0x221` (bit actif efface). Aucun tampon ancien a retirer au chargement (0).
- **Non verifie** : le tampon a l'ecran de la carte (botw-coop l'a vu a l'image ; pas nous) ; carte ouverte qui suit le partenaire ; nettoyage d'une sauvegarde faite tampon pose ; reserve pleine (100 tampons du joueur).
- Preuve : `docs/evidence/2026-11-14_carte_tampon-du-partenaire_mp1-mp2.log`.
### 5.44 Voyage vers un partenaire lointain (2026-11-14, essai `tr1`) - [V] par les journaux, deux instances

- Fonction du jeu (d'apres botw-coop, reverse-engineering.md, « The game's own stage change ») : `main+0x12082e0(const SafeString& carte, const SafeString& point, int, bool)`. **Reverifie sur notre image** : elle charge le pointeur `main+0x1e3f520` et y saute s'il n'est pas nul ; l'action d'evenement de voyage (`main+0x616d44`) se termine par un saut vers elle avec `(this+0x58, this+0x68, [this+0x48], false)`. Nos chaines `SafeString` (vtable `*(main+0x1d66260)+0x10`, comme pour `itemGet`) sont gardees en memoire statique.
- Points de voyage : `tools/build_travel_points.py` lit `Map/MainField/Static.smubin` (dans `Pack/Bootup.pack` de l'utilisateur), liste `LocationMarker`, et garde les destinations `StartPos_CDungeonNNN` (120) et `StartPos_TowerNN` (15) -> `build\deploy\romfs\botw-coop\travel-points.txt` (hors git ; le plugin le lit au demarrage).
- Plugin : maintien du clic du stick gauche, partenaire a plus de 250 m -> voyage vers le point le plus proche du partenaire (s'il rapproche d'au moins 50 m), puis, monde pret depuis 4 s, teleportation courte habituelle s'il est a portee. Pas de chargement en 30 s -> « Voyage : refusé par le jeu ». Essai : `drive.py <nom> travel` (bit 55) = voyage vers le point le plus proche a plus de 300 m.
- [V] `tr1` : `135 points de voyage` lus ; voyages d'essai : J1 vers le sanctuaire 038 (459 m) -> chargement 1,8 s apres, arrivee en 11,9 s a 15,4 m du marqueur (sur le socle) ; J2 vers 038, J1 vers 041 (520 m), memes resultats. Puis J1 a 516 m maintient le clic : `voyage (partenaire) : MainField/E-6 StartPos_CDungeon038` -> arrivee en 10,0 s -> `teleportation : ... vers J2 ..., 0.5 m` -> « Téléporté vers le joueur 2 ». Plus tot, partenaire a 462 m sans point plus proche que Link : « partenaire trop loin » (comportement voulu).
- Un maintien coupe a 1,0-1,2 s par l'outil de test (« ni appui court ni maintien ») : defaut de cadence de `drive.py hold`, pas du plugin (le 2e essai a 3 s a marche).
- **Non verifie** : a l'image ; grandes distances (plusieurs km) ; Ryujinx bloque (botw-coop : 22 a 40 s, foret Korogu qui fige le jeu) ; voyage depuis un sanctuaire ou un interieur ; points non actives.
- Preuve : `docs/evidence/2026-11-14_voyage-vers-le-partenaire_tr1.log`.

### 5.44 bis Sauvegarde automatique dans la copie coop (2026-11-14, essai `cl4`) - [V] par les journaux et les fichiers

- Apres le voyage d'essai (sanctuaire 076), le jeu fait une sauvegarde automatique : `save:/2/game_data.sav -> save:/coop/2/game_data.sav` (deux ouvertures, 23:37:00). Sur disque : `coop\2\game_data.sav` cree (empreinte nouvelle) ; les sauvegardes normales `0` et `1` ont la meme empreinte SHA-256 que celles de la sauvegarde source `t_lv1` (inchangees), et aucun emplacement normal `2` n'a ete cree. La redirection de 5.30 vaut donc aussi pour la sauvegarde automatique.
- Preuve : `docs/evidence/2026-11-14_sauvegarde-automatique-dans-coop_cl4.log`.

### 5.44 ter Garde de la paravoile (2026-11-14, essais `pg1`, `pg2`) - [V] par les journaux

- Methode d'essai : une instance (sauvegarde du plateau, pas de paravoile) ; un petit script local se connecte au relais comme outil de test (`PILOT`) et annonce trois drapeaux : `Clear_Dungeon100` et `Enter_Dungeon100` (groupe 1, progression), un champignon de carte (groupe 2).
- [V] `pg2` : `Enter_Dungeon100` -> `mis en attente (pas de paravoile)` ; champignon -> `mis a 1`. La garde de 5.26 fonctionne.
- Observation : `Clear_Dungeon100` est ignore avant la garde : sa valeur lue sur cette sauvegarde est **2** (proprietes 0x1f, pas une bascule). Cause inconnue (je ne peux pas confirmer comment le jeu range ces drapeaux) ; un drapeau a une autre valeur que 0 n'est jamais ecrit, donc rien n'est abime. A regarder avant de compter sur le partage des sanctuaires termines.
- Ajout : un drapeau recu ignore est journalise (20 premiers) avec la raison (index, valeur, groupe, proprietes, bascule).
- [V] `pg3` (2026-11-15, `-DCOOP_TEST_GLIDER_AFTER=120` : le plugin pose lui-meme `IsGet_PlayerStole2` apres 60 s en jeu, `IsGet_PlayerStole2` n'etant pas dans la liste blanche) : trois drapeaux de progression recus -> `mis en attente` ; paravoile posee -> `paravoile obtenue, 6 drapeaux ... mis en attente : etat redemande` -> etat complet -> les trois `mis a 1`, dont `Clear_Dungeon100` avec sa categorie (octet 3 = categorie 1, valeur 1, correctif 5.46).
- Supposé, non vérifié : que le jeu pose bien `IsGet_PlayerStole2` quand le vieil homme donne la paravoile (nom repris de botw-coop ; il faudrait une sauvegarde juste avant ou juste apres).
- Preuves : `docs/evidence/2026-11-14_garde-paravoile_pg1-pg2.log`, `docs/evidence/2026-11-15_paravoile-obtenue-pg3.txt`.

### 5.94 Boss a deux : les Fleaux et Ganon au chateau d'Hyrule (2026-11-19, essais `bm2`, `bc1` a `bc4`, Eden) - [V] image et journaux

- Medoh (`bm2`) : le terminal (54,6 ; 2 ; 6,5) est sous la Malice, l'unite centrale ne propose plus rien (etat laisse par les drapeaux poses a la main en rb5). Une vraie progression des Creatures demande les yeux de Malice et les enigmes : pas faisable de facon fiable par l'outil d'essai.
- Chateau (cartes `E-4_Static.smubin` de `Pack/TitleBG.pack`) : `Enemy_SiteBoss_{Bow,Spear,Lsword,Sword}_Castle` crees par des `LinkTagAnd` a drapeau de sauvegarde `LastBossCurseGanon{Wind,Water,Fire,Electric}GenerateFlag` (0f1d1862, 8a1ea8ee, d683c3a9, d3076cbe). Evenement `HyruleCastle` (`Event/HyruleCastle.sbeventpack`) : entree `BossRoom0`, `GenBossAndCallDemo`, `Demo140_0`/`Demo141_x`, signal `CurseGanon_Wind_Start_FirstHalf`.
  - `bc1` (drapeau Wind pose a la main, `-DCOOP_TEST_SETLOCAL=0x0f1d1862`) : Fleau cree mais reste a l'etat 0, sans combat. Ne pas poser ce drapeau soi-meme.
  - `bc2` (sans drapeau, sauvegarde ou aucune Creature n'est liberee ; `goto_tp -254 -1070` puis `tp -245 306 -1060` dans le Sanctum) : le jeu deroule lui-meme `BossRoom0` -> cocon de Ganon -> Fleau du Vent, chez les deux (image : titre « Windblight Ganon », barre de vie). Synchro active : position (`ramene vers la copie de J2`), role, sequences (`rejoue "Wait_From_DemoEnd"`), vie partagee (`2000 -> 1995` chez les deux).
- **Defaut corrige** (`bc2`) : tue chez J1 (`weaken 40 0`), le Fleau restait a 1 point chez J2 (« jamais moins de 1 », et pas de drapeau de carte : `AocField_Enemy_SiteBoss_Bow_Castle_3605150055 -> ABSENT de la table`) ; J1 passait au Fleau de l'Eau, J2 restait face au Fleau du Vent (image). Correctif (`enemy_life.cpp`) : la vie annoncee peut tomber a 0 pour `Enemy_SiteBoss_*`, `Enemy_Ganon`, `Enemy_GanonBeast`.
  - [V] `bc3` : les 4 Fleaux tues chez J1 meurent aussi chez J2 (`2000 -> 0 (annonce par l'autre joueur)`) ; les deux jeux passent ensemble au Fleau suivant (titres Waterblight, Fireblight a l'image ; drapeaux 8a1ea8ee, d683c3a9 poses par chaque jeu) puis a la cinematique de Zelda et a Ganon (`Enemy_Ganon` 067c1183, 8000 points, synchronise chez les deux).
  - `bc3`, Ganon (avant extension du correctif a Ganon) : vie mise a 0 chez J1 pendant sa presentation ; J2 le garde a 1 et continue le combat (image) ; chez J1 `HyruleCastle / GanonDead -> refuse` (mort pendant la presentation ?).
  - [V] `bc4` (correctif etendu a Ganon) : les 4 Fleaux tues chez J1 a 45 s d'intervalle, morts chez J2 ; Ganon en combat chez les deux, puis tue chez J1 apres sa presentation (`weaken 80 0`) : chez J2 `Enemy_Ganon 067c1183 8000 -> 0 (annonce par l'autre joueur)`. Les deux jeux jouent la meme scene de mort (sequences `Wait_For_DemoEnd`, `Power_Demo` rejouees de part et d'autre) puis la meme cinematique dans le Sanctum (image, les deux Link places au meme point par le jeu).
  - Observe, non explique : `HyruleCastle / GanonDead -> refuse` journalise ~70 fois chez J1 apres la mort ; la cinematique a quand meme eu lieu chez les deux. Les roles de Ganon changent souvent (81 changements en 30 s, il se deplace vite entre les deux joueurs) sans effet visible.
  - **Non verifie** : la suite (Ganon bete du Fleau, plaine d'Hyrule) ; les Fleaux dans les Creatures divines.
  - Preuves : `docs/evidence/2026-11-19_boss-chateau_bc4.log`, `2026-11-19_ganon-mort_J1-J2_bc4_{a,b,c}.png` (J1 a gauche, J2 a droite).

### 5.95 Objets lâchés partagés au sol (2026-11-19, essai `gd1`, Eden) - [V] image et journaux

- Demande : un objet lâché doit rester par terre, visible par l'autre joueur, qui peut le ramasser ; pour tous les objets. Remplace le don direct (5.38 : objet retiré et mis dans l'inventaire du partenaire à moins de 3 m).
- Fonctionnement (`weapons.cpp`) : l'objet lâché (arme, arc, bouclier sortis de l'inventaire ; matériau tenu puis posé) est suivi comme avant ; immobile 1 s et partenaire à moins de 120 m -> `GDRP <n> <nom> <x> <y> <z> <durabilité>`. Le partenaire, s'il est à moins de 150 m, crée le même acteur 30 cm plus haut (`RequestCreateActorAwake`), le retrouve (même nom à moins de 4 m, absent avant la demande) et lui écrit la durabilité (`SetActorLifeValue` : même pointeur que `getLife`, case 87). Chaque copie est suivie ; si elle disparaît (ou revient dans les mains) à moins de 3,5 m de son joueur, `GPCK <n> <joueur qui l'a lâché>` : l'autre retire sa copie. Disparue loin du joueur (zone déchargée) : rien n'est annoncé.
- Relais : `GDRP` (`xnfffi`) et `GPCK` (`xi`) retransmis, valeurs contrôlées (position finie, nom `Weapon_*`/`Item_*` côté plugin). `test_relay.py` 116/116. Un plugin plus ancien ignore ces lignes.
- [V] `gd1` : J1 lâche la hache de bûcheron par le menu -> `partage n.1, partenaire a 2.2 m` ; chez J2 `copie de Weapon_Lsword_032 creee, durabilite ecrite -> 3000` (même valeur que chez J1), le jeu propose « Take Woodcutter's Axe » (image). J2, sac d'armes plein : le jeu refuse (« You can't carry any more melee weapons »), la copie reste. J1 reprend sa hache -> `ramasse ici -> annonce` ; chez J2 `ramasse par le joueur 1 -> notre copie retiree` (acteur disparu de la liste). Herbe d'Hyrule tenue puis posée par J1 -> copie chez J2 ; J2 la ramasse -> retirée chez J1.
- Relecture Codex (2 passes) :
  - 1re passe, 3 remarques P2 :
    - **Retenue :** une copie tout juste détruite pouvait être reprise par une autre copie en attente. Elle reste désormais exclue tant qu'elle figure dans la liste du jeu.
    - **Retenue :** un objet posé sur une pente à côté de Link comptait comme ramassé. Le ramassage est maintenant confirmé par l'inventaire : il faut un exemplaire de plus de ce nom, avec jusqu'à 1 s d'attente.
    - **Rejetée :** l'arbitrage de deux ramassages simultanés. On ne sait pas retirer un objet d'un inventaire ; c'est une limite connue.
  - 2e passe, 2 remarques P2, retenues toutes les deux :
    - l'inventaire était lu tronqué à 200 entrées, il est maintenant lu en entier (420) ;
    - le compte de référence est pris dès le lâcher et dès la création de la copie.
  - [V] `gd2` et `gd3` : hache reprise par J1 (« inventaire 0 -> 1 -> annonce ») ; herbe ramassée par J2 (« inventaire 1 -> 2 ») ; copie retirée de l'autre côté. J2 à 42 m reçoit la copie.
- Limites :
  - Le bonus d'une arme (« Attaque + ») n'est pas porté par l'acteur au sol : la copie du partenaire n'en a pas, seul l'original le garde.
  - Deux ramassages dans la même fraction de seconde donneraient un objet à chacun (non essayé).
  - Un objet qui disparaît près de son joueur sans entrer dans son inventaire n'est pas annoncé (par exemple une arme en bois brûlée) : la copie de l'autre joueur reste.
- **Non vérifié** : arc, bouclier, objet lancé (et non lâché par le menu), objet qui roule loin ; deux PC.

### 5.96 Épée de légende chacun la sienne ; bonus et destruction des objets au sol (2026-11-20/21, essais `gd4` à `gd8`, Eden) - [V] image et journaux (sauf points listés)

- Épée de légende : son socle (MainField F-2, `Weapon_Sword_070`, HashId 2427157272, drapeau `MainField_Weapon_Sword_070_2427157272` = 99774386) était un objet de carte du groupe 2, donc partagé. Retirée chez l'un, elle disparaissait du socle chez l'autre, qui ne pouvait plus l'avoir. Correctif : exclue de la liste blanche (`build_sync_flags.py`, `EXCLUDE`, avec les emplacements `AocField_Weapon_Sword_070_*`) et des drapeaux privés du plugin (`flags.cpp`). [V] `gd4` (`-DCOOP_TEST_SETLOCAL=0x99774386`, témoin `0xf0143def`) : chez J1 `99774386 0 -> 1` sans « envoye », le témoin `f0143def ... (envoye)` est reçu par J2.
- Objets au sol :
  - `GDRP` porte le bonus de l'arme (8e et 9e valeurs) ; quand on ramasse une copie, le bonus et la durabilité sont écrits sur l'arme de l'inventaire (`PatchPouchWeapon`, champs +0x20, +0x80, +0x88 lus par `ReadPouch`).
  - Un objet qui disparaît près de son joueur sans entrer dans son inventaire (brûlé…) est annoncé `GPCK ... 1` (détruit) : l'autre copie est retirée.
  - Deux ramassages simultanés sont journalisés `DOUBLON`, mais pas empêchés.
  - Relais 119/119.
- [V] `gd4`/`gd5` : armes et arc lâchés par J2, copies chez J1 (même durabilité).
- Première relecture par Gemini (Antigravity CLI, Gemini 3.8 Flash High, lecture seule, diff seul), 7 remarques :
  - **Retenues :**
    - le choix de l'arme à corriger dans l'inventaire par sa durabilité pouvait viser une arme déjà là. On relève désormais les objets de ce nom avant le ramassage (`ListPouchWeapons`) et on corrige le seul nouveau ;
    - la durabilité est réécrite même sans bonus ;
    - jusqu'à 1 s d'essais avant l'annonce ;
    - le nom manquait dans le journal du doublon.
  - **Rejetées (vérifiées dans le code) :**
    - « nom non initialisé » : `Gift` est mis à zéro ;
    - « copie en création orpheline » : déjà géré par `m_Pending` puis `m_Cancelled` ;
    - « bonus non initialisé » : mis à zéro aussi ;
    - « regex sans parenthèses » : `MAPS` en a déjà.
- Relecture Codex (1re passe sur ce sujet), 3 remarques P2 :
  - **Retenue :** une partie rechargée près d'un objet suivi annonçait « détruit » et retirait la copie de l'autre joueur. Correctif : un nouveau Link (`m_PlayerActor` différent) oublie les objets suivis sans rien annoncer.
  - **Retenue :** l'usure de la copie au sol est relue tant qu'elle y est (une arme en bois qui brûle en perd).
  - **Non corrigée, je ne peux pas la confirmer :** le bonus posé après coup ne serait pas copié dans les données de sauvegarde. Le jeu les met à jour au ramassage, avant notre correction ; il faudrait connaître la fonction du jeu qui fait cette copie (adresse en 1.9.0 inconnue). Le bonus serait alors perdu après une sauvegarde puis un rechargement, sans autre changement d'inventaire entre-temps.
- [V] `gd7` (`-DCOOP_TEST_GIVE -DCOOP_TEST_BONUS -DCOOP_TEST_GIVE_AFTER=7000`) :
  - J1 a de la place et reçoit l'épée de voyageur « Attack Up + 10 » ; J2, plein, ne la reçoit pas (journaux 21 -> 22 et 28 -> 28) ;
  - J2 fait de la place, J1 lâche l'épée -> `GDRP ... bonus 1/10` ; J2 ramasse la copie -> `durabilite 2000 -> 2000 et bonus 1/10 poses sur l'objet de l'inventaire`, et J1 retire sa copie ;
  - le menu de J2 montre « Traveler's Sword, Attack Up + 10 » (image).
  - Dans le même essai, la mini-carte de J2 montre le tampon de J1.
- [V] `gd8` (non-régression après les deux relectures) : hache lâchée puis reprise par J1, copie retirée chez J2 ; aucun « monde recharge », « detruit » ou « DOUBLON » à tort.
- `gd9` (sauvegarde manuelle de J2 puis rechargement, copie d'essai t_sw1b) : deux défauts vus.
  - **Bonus perdu** : après le rechargement, l'épée n'a plus son bonus (image). Codex avait raison : le jeu recopie l'inventaire dans les données de sauvegarde au ramassage, avant notre correction.
  - **Faux « détruit »** : le Link garde la même adresse après un rechargement, donc l'oubli par changement de Link ne joue pas. La copie de hache disparue au chargement était annoncée « détruite » et l'original de J1 retiré.
- Correctifs :
  - **Bonus :** appel de `PauseMenuDataMgr::saveToGameData` (main+0xd92954), trouvée en désassemblant `itemGet` (main+0xd921bc) sur l'image 1.9.0. La séquence suit la décompilation : verrou `this+0x28` (main+0xeaff08), `reportDebug`, `addToPouch` (main+0xd92488, liste `this+0x68`), `saveToGameData(this, this+0x68)`, déverrouillage (main+0xeaff18). 23 appelants. Appel avec le même verrou, après la correction de l'objet (`SavePouchToGameData`).
  - **Rechargement :** dès que le monde n'est plus prêt (« plus pret (chargement) »), les objets suivis sont oubliés sans rien annoncer.
- [V] `gd10` :
  - J2 ramasse la copie de l'épée bonus (« inventaire 1 -> 2 », seule la nouvelle est corrigée, « recopies dans la sauvegarde ») ;
  - J2 sauvegarde puis recharge : il a ses deux épées de voyageur, l'ancienne sans bonus (5) et la nouvelle avec Attack Up (15) (image) ;
  - au rechargement, « chargement, 2 objet(s) partage(s) oublie(s) sans annonce », aucun faux « détruit » ; J1 garde sa hache.
- Relectures de ces correctifs :
  - Codex : « No actionable regressions ».
  - Gemini : 7 remarques, toutes rejetées après vérification dans le code (« return manquant » : les deux appels suivants testent déjà le monde ; « adresses en dur » : tout le mod est fixé sur 1.9.0 ; « ne sauve que les épées » : +0x68 est la liste entière ; etc.). Une seule est juste : le doublon par rechargement, voir les limites.
- Limite : un joueur qui lâche un objet après sa dernière sauvegarde puis recharge le retrouve dans son inventaire, et la copie de l'autre reste. Choix assumé : sinon un objet lâché avant la sauvegarde serait perdu pour les deux.

### 6.00 Le serveur arbitre le rôle des ennemis (2026-11-21, essai `em1`, Eden) - [V] journaux

- Avant : chaque jeu décidait seul s'il faisait foi pour un ennemi ou suivait la copie de l'autre, en comparant sa distance à la dernière distance reçue de l'autre, souvent périmée. Les deux pouvaient se suivre l'un l'autre (`gl4`) ou se passer la main plusieurs fois par seconde (`gd4`) ; il avait fallu des correctifs (marge, `EDST`, plus petit identifiant).
- Maintenant (`tools/relay.py`) :
  - le serveur garde la dernière distance de chaque joueur à chaque ennemi, lue dans les messages qui passent déjà (`EMTX` de celui qui fait foi, `EDST` de celui qui suit) ;
  - il donne la main au plus proche ; le propriétaire la garde tant que l'autre n'est pas plus près de 2 m ; une distance de plus de 3 s ne compte plus ; un joueur qui se déconnecte perd tout de suite ses ennemis ;
  - il l'annonce aux deux : `EOWN <joueur qui fait foi> <hachage> <numéro>`, à chaque changement et chaque seconde. Le numéro vient d'un compteur commun, il ne fait que monter.
- Plugin (`enemy_life.cpp`) : un bail reçu depuis moins de ~3 s décide (on suit seulement si l'autre fait foi et que sa copie est fraîche) ; sinon, ancienne règle locale (relais plus ancien, pas de nouvelles). Un plugin plus ancien ignore `EOWN` : pas de changement de version du protocole.
- Pas d'arbitrage des ramassages au sol : la règle actuelle (celui qui a lâché l'objet le garde) est appliquée à l'identique par les deux jeux, sans désaccord possible ; un arbitre n'ajouterait qu'un aller-retour. Le cas encore ouvert (arme équipée d'office par le jeu) ne dépend pas de qui décide.
- Essai `em1` (deux Eden, ennemis de la falaise près de (-3048 ; 85 ; -567)) :
  - le serveur passe la main au plus proche, marge respectée (exemples : `J1 34.8 m, J2 41.9 m` -> J1 ; `J1 74.2 m, J2 37.8 m` -> J2) ;
  - les deux jeux appliquent la même décision : Bokoblin `e0ef9dd0`, J1 « fait foi » (bail n.9) alors que J2 est 1 m plus près (dans la marge), J2 « suit la copie de l'autre joueur ».
  - Non vu à l'image.
- Relais : 128/128 essais (7 nouveaux : premier joueur, marge, reprise de la main, rappel chaque seconde).
- Relectures :
  - **Codex, 2 remarques, retenues** : P1, un client lent déconnecté pendant un rappel de bail pouvait faire supprimer deux fois le même bail (`KeyError`, relais arrêté) : retraits sans erreur, bail revu seulement s'il existe encore ; P2, un ennemi oublié puis revu repartait au bail 1, refusé par le plugin : compteur commun, et le plugin accepte tout bail quand le sien est périmé (redémarrage du serveur).
  - **Gemini** : premier passage arrêté par son délai de 10 min (pas une relecture). Second passage (modèle Flash Medium), 5 remarques.
    - Retenues : juste après un changement de main, celui qui ne fait plus foi attend la copie de l'autre sans envoyer sa position comme s'il faisait foi (il n'annonce que sa distance) ; un bail dont le propriétaire se déconnecte, sans autre distance fraîche, n'a plus de propriétaire.
    - Rejetées après vérification :
      - « `EDST zz` arrête le relais » : la ligne est validée (`valid_fields`) avant d'arriver là ; l'essai qui l'envoie passe ;
      - « rafale de baux chaque seconde » : seuls les baux avec une distance de moins de 3 s sont rappelés ;
      - « bail perdu avant que l'ennemi soit connu » : au plus 1 s de l'ancienne règle, choisi pour ne pas remplir la table des vies.
- Preuves : `docs/evidence/2026-11-21_arbitre-ennemis_em1.log`.

### 6.18 Vah Medoh jusqu'à la libération, à deux (2026-11-23, essai `md7`, Eden, version finale de 6.17) - [V] image et journaux

- Au chargement (sauvegardes de `md5` : Fléau apparu chez J1, pas chez J2, dont le drapeau d'apparition n'avait pas été gardé) :
  - chez J2, le compteur de Medoh est corrigé, `5 -> 0 (5 terminaux actives)` ;
  - chez J1, le jeu joue lui-même `Demo044_0 / PGanonAppearAgain` (retour du Fléau) ; J1 fait foi et J2 suit.
- Fléau tué chez J1 (outil) : `Demo712_0 / Die`, la cinématique `Demo118_0` (purification), puis `Die_PGanonWind` (e08dcc05) `0 -> 1`. L'unite centrale devient bleue. `Die_PGanonWind` n'est pas partagé.
- Unite centrale chez J1 (outil `demo`) : question « Once you activate the main control unit, you will not be able to reenter… Do you still wish to activate it? ». Le curseur est sur **No.** par défaut ; avec HAUT puis A (image `2026-11-23_medoh-unite-centrale-question_md7.png`) :
  - J1 `Clear_RemainsWind` (39d2bcdf) `0 -> 1 (envoye)`, et la cinématique de l'esprit de Revali (« This returns Medoh back to its rightful owner! ») ;
  - J2 `recompense : progression 39d2bcdf du partenaire -> Obj_HeroSoul_Rito donne (objets 35 -> 36)`, puis `drapeau recu ... 39d2bcdf mis a 1`. L'icône de la Rafale de Revali apparaît dans son interface (image `2026-11-23_medoh-liberee-revali-J1-rafale-J2_md7.png`).
- Au passage, chez J2 : l'événement de J1 rejoué (`ClearRemainsWind`, rejeu) lance le combat dans son monde, puisque son Fléau n'était pas apparu ; il meurt aussitôt (`Demo712_0 / Die`), sa vie partagée étant déjà à 0. Chaque jeu suit son propre état et les deux finissent cohérents ; vu dans les journaux seulement.
- **Non vérifié** : un vrai combat ; les autres Créatures (même déroulement dans `Demo044_0` pour Ruta, Rudania, Naboris : entrées `ClearRemainsWater`, `ClearRemainsFire`, `ClearRemainsElectric`) ; le lancement de l'unite par A (outil `demo` à la place, voir 6.16).
- Preuves : `docs/evidence/2026-11-23_medoh-jusqu-a-la-liberation_md7.log`.

### 6.19 Vah Ruta jusqu'à la libération, à deux (2026-11-23, essai `md8`, Eden, v0.99.19) - [V] image et journaux

- Montage : les 5 terminaux comptés de Ruta posés chez J1 par l'outil d'essai (`COOP_TEST_SETLOCAL` et `_LIST`, `0 -> 1`, envoyés). Outil `demo` sur `Demo044_0 / ClearRemainsWater`. Les deux joueurs sont devant l'unite centrale de Ruta, en (0 ; 3 ; -59,5) d'après `RemainsWater_Static`.
- Compteur `Counter_TerminalWater` (ce303243) : `5 -> 0 (5 terminaux actives), tous actives` chez J1 (après ses propres terminaux) et chez J2 (terminaux reçus).
- Unite centrale chez J1 (outil) : l'événement est rejoué chez J2 (partenaire à 4 m). Les deux posent `Appear_PGanonWater` (444b9555) et `Appear_PGanonAgain` (2cd9da73). La cinématique d'apparition se joue chez les deux, puis le titre « Waterblight Ganon » s'affiche chez J1. J2 voit `Enemy_SiteBoss_Spear_R` (image `2026-11-23_fleau-eau-chez-les-deux_md8.png`).
- Fléau tué chez J1 (outil `weaken`) :
  - `Enemy_SiteBoss_Spear 2e950876 1200 -> 0` est annoncé ; J2 l'applique (`annonce par l'autre joueur`) ;
  - les deux jouent `Demo712_3 / Die`, puis posent `Die_PGanonWater` (d19db9d6) `0 -> 1`, chacun de son côté. Ce drapeau n'est pas partagé, comme pour Medoh.
- Unite centrale de nouveau (outil chez J1) : la question « Do you still wish to activate it? » apparaît, avec « No. » par défaut (image `2026-11-23_ruta-unite-centrale-question_md8.png`). Avec HAUT puis A :
  - chez J1, `Clear_RemainsWater` (b742dd6c) passe `0 -> 1 (envoye)`, puis l'esprit de Mipha apparaît ;
  - chez J2, `recompense : progression b742dd6c du partenaire -> Obj_HeroSoul_Zora donne (objets 36 -> 37)`, puis `drapeau recu`.
- La question est aussi posée chez J2 (événement rejoué). Après « Yes. », J2 voit l'esprit de Mipha et la cinématique de sortie. **Les deux sortent de Ruta à la même position**, (3283,9 ; 244,7 ; -430,4) (image `2026-11-23_ruta-liberee-mipha-J1-sortie-J2_md8.png`, J1 à gauche avec Mipha, J2 à droite avec Ruta vue du ciel).
- Ce qui reste à voir : si J2 répond « No. » à la question rejouée, il reste dans une Créature déjà libérée chez lui. Le jeu repose alors la question (le Fléau y est mort), donc ce cas n'est pas bloquant ; il n'a pas été essayé.
- **Vah Rudania (`md9`) et Vah Naboris (`md10`)**, même montage (terminaux posés chez J1, outil `demo` sur `ClearRemainsFire` puis `ClearRemainsElectric`). Naboris est atteinte par le point `StartDemoEnter` (`goto_tp 9003 1`), et les deux joueurs sont placés près de son unite centrale, en (0 ; 93,6 ; -2). Le même déroulement est vu chez les deux :
  | | Rudania (md9) | Naboris (md10) |
  |---|---|---|
  | compteur `5 -> 0` chez J1 et J2 | `ee506ae7` | `4c2dfe7e` |
  | apparition chez les deux | `Appear_PGanonFire` f03e90fc, titre « Fireblight Ganon » | `Appear_PGanonElectric` 7217a3ac, titre « Thunderblight Ganon » |
  | vie partagée | `Enemy_SiteBoss_Lsword` 1600 -> 0 | `Enemy_SiteBoss_Sword` 2000 -> 0 |
  | mort chez les deux | `Demo712_1 / Die`, `Die_PGanonFire` 99589134 | `Demo712_2 / Die`, `Die_PGanonElectric` c7e51aaf |
  | libération J1 -> J2 | `Clear_RemainsFire` 4007e1ee, `Obj_HeroSoul_Goron` (36 -> 37) | `Clear_RemainsElectric` 18d100e9, `Obj_HeroSoul_Gerudo` (36 -> 37) |
  | sortie des deux au même point | (1589,8 ; 485,4 ; -2427,2) | (-3782,4 ; 148,7 ; 2860,4) |
  - L'esprit de Daruk puis celui d'Urbosa apparaissent chez J1. La question rejouée chez J2 reçoit « Yes. » aussi. Images : `2026-11-23_fleau-feu-chez-les-deux_md9.png`, `..._rudania-liberee-daruk-J1-sortie-J2_md9.png`, `..._fleau-foudre-chez-les-deux_md10.png`, `..._naboris-liberee-urbosa-J1-sortie-J2_md10.png`.
- **Bilan** : les quatre Créatures divines ont été menées jusqu'à leur libération à deux. Les Fléaux ont été abattus par l'outil d'essai, et l'unite centrale lancée par l'outil `demo`. **Non vérifié** : un vrai combat (arc, attaques) et le lancement de l'unite par A.
- **Ultime épreuve** (DLC 2, `Counter_TerminalFinalTrial`, 4 au départ) : non traitée. Ses cartes et ses événements ne sont pas dans les fichiers extraits ici (`build\romfs-aoc` ne contient que `Map` et les `Dungeon1xx.pack`). Je ne peux donc pas confirmer quels drapeaux de terminal le jeu compte. Les drapeaux `FinalTrial_Terminal_{Fire,Electric,Water,Wind}` existent dans la table, mais leur lien avec le compteur n'est pas vu.
- Preuves : `docs/evidence/2026-11-23_ruta-jusqu-a-la-liberation_md8.log`, `..._rudania-jusqu-a-la-liberation_md9.log`, `..._naboris-jusqu-a-la-liberation_md10.log`.

### 6.20 Sphère de l'explosion des bombes : elle ne vient pas du chemin d'explosion de l'IA (2026-11-23, essai `bs4`, Eden) - [V] image ; cause toujours inconnue

- [V] `bs4` (`-DCOOP_TEST_BOMB_SELF`, un seul monde, sans réseau ni copie) : une bombe créée par le mod en (0 ; 73,5 ; 7,7) dans Vah Naboris, explosée par `changeToExplodeChild` (`rc=0`), avec J1 à environ 25 m et tourné vers elle. Une rafale de 14 captures ne montre **aucune sphère** (image `2026-11-23_bombe-seule-changeToExplodeChild-25m-sans-sphere_bs4.png`). Un Gardien masque en partie l'endroit, mais la sphère d'une vraie bombe fait plusieurs mètres.
  - Le défaut ne vient donc ni du réseau, ni de la copie : une bombe qui explose par le chemin de l'IA (`爆発` : `BombExplode` puis `Delete`) ne fait pas la sphère. Seule la vraie bombe, déclenchée par la tablette, la fait.
- Désassemblage de main 1.9.0 (scratchpad `desasm19.py`) :
  - `BombExplode::enter_` (main+0x60af30) : il pose le bit 0x20 en acteur+0x518 et règle le corps principal (acteur+0x190, `mMainBody` dans `actActor.h`). Puis il joue la séquence `Explode` (main+0x151e42c avec la chaîne « Explode ») et arme `AtkExplode`. Aucun effet n'est lancé directement ;
  - `RemoteBomb::handleMessage_` (main+0xa20ba8) : sur un message, la bombe recopie AI+0x140 dans AI+0x198 ;
  - `changeToExplodeChild` appelle `main+0xb3bd18(AI+0x198, acteur, 0, 0)` puis `(…, 3, 1)`. Cette fonction parcourt 3 emplacements : lien d'acteur en +8, +0x30 et +0x58 (comparé par main+0x1517d50), octet d'état en +0x28, +0x50 et +0x78. Elle met à 0 ou à 1 le bit n de l'emplacement de cette bombe. Juste avant dans le code, main+0xb3ba04 cite « RemoteBomb », « RemoteBombCube », « RemoteBomb2 », « RemoteBombCube2 », « RemoteBombBoomerang », « RemoteBombBoomerang2 ». C'est vraisemblablement l'objet des bombes de la tablette (`RuneMgr::RemoteBombSlotsMaybe` en 1.5.0, `setRemoteBombStateBit`), **non confirmé**. Pour une bombe créée par le mod, AI+0x198 est vide.
- Données (`RemoteBomb.sbactorpack` de `TitleBG.pack`) : `ElinkUser: Bomb`, `ChemicalUser: RemoteBomb` (forme « bomb », `bomb_ancient`), séquence `Explode` = `Bomb_Explode.bas`. La base ELink (`ELink2DB.sbelnk` de `Bootup.pack`) contient les effets `RemoteBomb`, `RemoteBomb_Stripe`, `Chemical_Explosion`, `_00`, `_01` et `_Inside`. Je ne peux pas dire lequel est la sphère, ni ce qui le déclenche : il faut décoder le format XLNK. Les en-têtes xlink2 ne sont pas dans `third_party\botw` (sous-module vide).
- Décodage de la base ELink par Codex : **bloqué**, son bac à sable refuse la lecture du fichier (`EPERM`). Il a fourni la source publique du format (`Nitr4m12/xlink2`, sous-module `lib/xlink2` de la décompilation botw). Suite en 6.21.

### 6.21 Sphère des bombes : clé ELink `Chemical_Explosion` trouvée, l'émettre ne suffit pas (2026-11-23, essais `bs5` à `bs8`, Eden) - [V] données, désassemblage, image et journaux ; non gardé

- **Base ELink** (`ELink2DB.sbelnk` de `Bootup.pack`, copie `build\ref\ELink2DB_1.9.0.belnk`). Structures de `Nitr4m12/xlink2` (`xlink2Resource.h`, `xlink2ResourceParamCreator.cpp` : `BinAccessor`, `createUserBinParam`, `solveUserBin_`). Dans le fichier de BOTW, les positions sont sur 64 bits, ce que j'ai vérifié sur le fichier :
  - en-tête de 0x60 octets, puis 1526 hachages d'utilisateurs triés, puis 1526 positions sur 64 bits ; table des paramètres en 0x60 + 12 × 1526 ; table des noms en 0x3a28d8 ; conditions en 0x39a658 ;
  - en-tête d'utilisateur de 0x38 octets, entrées d'appel de 0x30 octets (scratchpad `xlnk_read.py` et lecteur adapté). Les noms lus sont tous cohérents.
- **Utilisateur `Bomb`** : 1 propriété locale (« 速度 »), 35 entrées, 30 effets, 1 déclencheur permanent, aucun déclencheur par action, séquence ou propriété.
  - Ses clés : `Chemical_*` (Fire, BlueFire, Smoke, Electricity, Wind, Gust…), `BombAppear`, `Cancel`, `Glow`, `ReactionEffect`, **`Chemical_Explosion`** (conteneur de type 3 = Blend : `Chemical_Explosion_00`, `_01`) et `Chemical_Explosion_Inside` (pareil).
  - Ces clés sont émises par le code. Le système chimique les prend dans la table main+0x1d652e0 (`Chemical_Fire`, `Chemical_Smoke`, …, `Chemical_Explosion` à l'index 6, `Chemical_Explosion_Inside` à l'index 7).
- **Émission par le jeu** (main+0x1587e50, système chimique) : il lit l'instance ELink en XLink+0x48 (XLink de l'acteur en +0x568 ; rien si l'octet XLink+0xcd a le bit 2), puis appelle `main+0xf3fc20(instance, clé, &poignée)`. Sa poignée est gardée dans l'objet chimique.
  - En main+0xf3fc10, +0xf3fc20 et +0xf3fc24 : trois sauts de 16, 4 et 4 octets. C'est la disposition de la liste 1.5.0 (`xlink2::UserInstanceELink::searchAndEmit(const char*)`, `searchAndEmit(const char*, HandleELink*)`, `emit(const Locator&, HandleELink*)`).
  - L'action de démo `XLinkEventCreateAction::oneShot_` (main+0x1093184) fait la recherche (main+0xf51274) puis l'émission (main+0xf3fc24).
- **Essais** (patch `docs/evidence/2026-11-23_bombes-sphere-cle-elink-Chemical_Explosion_bs5-bs8.patch`) : fonction `game::EmitActorELink(acteur, clé)` qui fait le même appel que le système chimique :
  - `bs6` : sur la copie, au moment de son explosion, `sphere de l'explosion emise (rc=0)` (événement créé). J1 voit sa grande sphère, J2 à côté de lui ne voit rien (image `2026-11-23_bombes-cle-emise-J1-sphere-J2-rien_bs6.png`, J1 en haut) ;
  - `bs8` (`-DCOOP_TEST_BOMB_EMIT_OWN`) : la clé émise sur **notre propre vraie bombe**, posée et intacte. Journal `essai sphere : cle emise sur notre bombe … (rc=0)`, mais **rien à l'image** (`2026-11-23_bombes-cle-emise-sur-vraie-bombe-rien_bs8.png`).
  - Conclusion : émettre `Chemical_Explosion` ne suffit pas. Le conteneur Blend dépend sans doute d'une valeur que le système chimique règle (propriété ou paramètre), ou bien la sphère vient d'ailleurs. **Je ne peux pas confirmer** lequel.
- Retiré du plugin, qui reste celui de la v0.99.19 : la copie explose sans sphère de loin.
- **Pistes suivantes** :
  - lire le conteneur Blend de `Chemical_Explosion` (sa propriété surveillée) et les paramètres des effets `_00` et `_01` ;
  - regarder qui appelle main+0x1587e50 avec l'index 6 : c'est l'élément « explosion » du système chimique. Il faudrait le créer sur la copie plutôt qu'émettre la clé.

### 6.22 Sphère des bombes chez l'autre : corrigé, la copie est mise à feu comme par la tablette (2026-11-23, essais `bs9`, `bs10`, Eden) - [V] image et journaux

- **Chemin de la tablette** (désassemblage de main 1.9.0) :
  - `RuneMgr::RemoteBombSlotsMaybe::detonateRemoteBomb` est main+0xb3b66c. Ses voisines correspondent à la liste 1.5.0 : main+0xb3b5f4 `isRemoteBombAlive`, +0xb3bbac `getRemoteBombDistance`, +0xb3bc68 `getRemoteBombDirectionAngle`. La fonction pose le bit 2 de l'emplacement, replace la bombe à sa matrice (main+0x1071790), puis lui envoie le message `0x0800000a` (main+0x154c61c) ;
  - `RemoteBomb::calc_` (main+0xa20860) cherche la forme chimique « bomb » de l'acteur (acteur+0x6a8, `Actor::mChemical` dans la décomp `actActor.h` ; main+0x117e3d8). Si l'octet AI+0xc8 est posé (ou si `main+0xaae620(acteur)` est vrai), il allume cette forme (main+0xba6d60, main+0xba6e40, puis main+0x10f1c98, qui pose 4 en forme+0xc1). Puis il passe à « 爆発予約 » (`changeToExplosionReserved`). Quand l'octet forme+0xc0 vaut 4, il appelle `changeToExplodeChild` ;
  - l'octet AI+0xc8 est mis à zéro par le constructeur (main+0xa203a0) et se trouve dans le récepteur de messages logé en AI+0x98, que `handleMessage_` consulte ;
  - `ExplodeReserved` (fabrique `crc32("ExplodeReserved")` = bc17628d en main+0x1cb37d0, table virtuelle main+0x1beea48) ne fait que figer la bombe.
  - Conclusion : la vraie bombe explose **par la chimie**, et la sphère est l'effet chimique. L'ancien chemin (`changeToExplodeChild` direct) et l'essai bt8 (`changeToExplosionReserved` direct) sautaient l'allumage de la forme chimique.
- **Correctif** : `game::DetonateRemoteBomb(acteur)` vérifie la table virtuelle de l'IA RemoteBomb (comme `ExplodeRemoteBomb`), puis pose AI+0xc8 = 1. Le jeu fait alors toute la chaîne. `bombs.cpp` l'utilise pour la copie. Explosion directe si la mise à feu est refusée, ou en secours si rien n'a commencé après 40 images.
  - `changeToExplosionReserved` teste le pointeur des emplacements de la tablette (`cbz` en main+0xa2077c). Une copie, qui n'en a pas, ne risque rien. Il pose aussi le bit 0x20 : la ligne `mise a feu prise par le jeu` dit seulement que l'état réservé est atteint.
- [V] `bs9` (`-DCOOP_TEST_BOMB_SELF`, un seul monde, bombe créée par le mod, Link à environ 15 m) : `mise a feu demandee (rc=0)`. Une forte lumière bleue et des rayons éclairent la scène depuis la bombe, hors du cadre (image `2026-11-23_bombe-seule-mise-a-feu-lumiere-bleue_bs9.png`). Avec l'ancien chemin (`bs4`), il n'y avait rien.
- [V] `bs10` (deux joueurs) : J1 pose une vraie bombe et la fait exploser. Chez J2, à environ 13 m : `notre copie mise a feu (rc=0)`, `mise a feu prise…`, puis la copie se supprime d'elle-même (99 images). **La grande sphère bleue se voit chez J2** (images 8 à 11 de `2026-11-23_bombes-sphere-chez-J2-a-13m_bs10.png`), comme chez J1.
- Relecture **Codex** : aucune régression relevée (il n'a pas pu essayer en jeu).
- **Non vérifié** : à 30 m (J2 tombé dans un lac pendant l'essai) ; la chimie de l'explosion chez l'autre, comme l'herbe qui brûle (même effet que dans le monde de J1, attendu mais non regardé).
- Preuves : `docs/evidence/2026-11-23_bombes-mise-a-feu-sphere_bs9-bs10.log`.

### 6.23 Énigmes des sanctuaires : objets mobiles partagés (2026-11-23, essais `pz1` à `pz4`, Eden) - [V] journaux

- **Constat** : l'état d'une énigme n'est pas dans des drapeaux sauvegardés. Il vit dans les objets eux-mêmes (blocs, boules, planches) et dans leurs liens (un interrupteur ouvre une porte). Le mod ne partageait que les drapeaux sauvegardés.
- **Choix** : partager la position des **objets mobiles**, par le même mécanisme que les ennemis (`EMTX`, le joueur le plus proche fait foi, bail du serveur). Un bloc posé sur un interrupteur chez l'un l'est aussi chez l'autre, et chaque monde ouvre alors sa porte lui-même. Les objets animés par le jeu (portes, ascenseurs : corps Keyframed) ne sont pas forcés.
- **Sélection** (`enemy_life.cpp`, `IsPuzzleObject`) : objet de carte `DgnObj_*` ou `FldObj_*` avec HashId, à moins de 40 m, dont le corps principal est **dynamique**. Un objet déjà suivi le reste même si son corps change un moment de type (tenu par le magnétisme…). Les objets mobiles du monde ouvert à moins de 40 m sont donc pris aussi (caisses, rochers).
  - Type de mouvement : `game::GetActorMotionType`, qui appelle main+0x12d2830. C'est `RigidBody::getMotionType`, même code que la décomp (`mMotionFlags` en +0x6c : Dynamic 1<<2, Keyframed 1<<3, Fixed 1<<4).
  - Réglage `puzzle_pos=0` pour couper la fonction (activée par défaut), indépendant de `enemy_pos`. Pas d'animations rejouées pour ces objets. Table des objets suivis passée de 128 à 256 places (partagée avec les ennemis).
- Objets vus (journal `objet d'enigme : … suivi`) :
  - sanctuaire 002 : `DgnObj_Candle`, `DgnObj_HangedLamp_A`, `DgnObj_BoardStone_B` ;
  - sanctuaire 005 : `DgnObj_StoneBall_005`, des boules produites et recyclées en continu, à un rythme propre à chaque monde.
  - Le sanctuaire 000 est une énigme de feu (`DgnObj_IvyBurn`, `DgnObj_BoardWood`) : aucun objet dynamique, donc **rien de partagé** pour l'instant.
- Corrections après essais et relectures :
  - `pz2` : une copie partie à plus de 100 m (boule recyclée) gardait la main, parce que le serveur mesure depuis la position envoyée par celui qui a la main. Désormais, si notre copie est hors de portée et celle de l'autre près de nous, nous suivons et n'envoyons que notre distance (`pz3` : la main revient toujours à la copie proche, environ 28 m contre 112 m) ;
  - Codex, passe 1 (trois remarques P2, toutes retenues) : rotation seule ignorée à la réception, copie hors de portée jamais recalée, fonction dépendante de `enemy_pos` ;
  - Codex, passe 2 (une remarque P2, retenue) : rotation seule envoyée seulement une fois par seconde. Le changement de rotation déclenche maintenant l'envoi. C'était la dernière passe autorisée.
- [V] Essais (outil `-DCOOP_TEST_NUDGE_PUZZLE` : décale de 4 m l'objet suivi le plus proche) :
  - `pz4`, sanctuaire 002, bougie `2c7443b8`. Décalée chez J1 alors que J2 avait la main : 6 s plus tard, elle était revenue à sa place (la copie de J2 fait foi).
  - J1 placé contre elle (il prend la main), puis décalage : chez J1 (14,11 ; 0,30 ; 18,13), chez J2 (14,12 ; 0,30 ; 18,15).
  - `pz1`, `pz3` : boules du sanctuaire 005 suivies d'un monde à l'autre (`ramene vers la copie de J2, ecart 0.2 à 1.2 m`).
- **Non vérifié** :
  - un vrai bloc poussé ou porté sur un interrupteur, avec la porte qui s'ouvre chez les deux ;
  - le dernier changement (envoi sur rotation) : compilé, mais l'essai `pz5` a été interrompu (PC utilisé) ;
  - aucune image.
- **Pas partagé** :
  - énigmes de feu (lierre brûlé, torches allumées), électricité, eau ;
  - interrupteur au sol enfoncé par le corps d'un joueur : la porte ne s'ouvre que dans son monde ;
  - labyrinthes à inclinaison (corps Keyframed).
- Preuves : `docs/evidence/2026-11-23_enigmes-objets-mobiles_pz1-pz4.log`.

### 6.24 Départs de feu partagés (2026-11-23 et 24, essais `fe1` à `fe5`, Eden) - [V] image et journaux, de l'impact chez l'un au feu chez l'autre

- **Constat** : chaque jeu fait tourner sa propre chimie. Un feu allumé par un joueur ne brûlait que dans son monde.
- **Choix** : partager les **départs** de feu, et laisser chaque jeu propager le feu lui-même. Module `fire.cpp` :
  - chez le joueur qui tire : ses projectiles de feu sont suivis (`FireArrow`, `FireRodLv1Fire`, `FireRodLv2Fire`, `FireRodLv2FireChild` : acteurs de profil Bullet d'`ActorInfo.product.sbyml`). Quand l'un disparaît (impact) après au moins 2 relevés, à moins de 200 m, sa dernière place est annoncée : message `FIRE <type> <x> <y> <z>` ;
  - chez le partenaire, à moins de 150 m : une boule de feu du bâton de feu (`FireRodLv1Fire`, `Pack/TitleBG.pack`) est créée 0,8 m au-dessus de l'endroit, au plus une toutes les 4 images ;
  - relais : `FIRE` ajouté (4 valeurs, « ifff », type 0 à 3), retransmis tel quel ; deux essais automatiques (134/134) ;
  - réglage `fire=0` pour couper la fonction (activée par défaut).
- **Choix de l'acteur créé** (outil `-DCOOP_TEST_FIRE_SEND` : un appui annonce un départ de feu 6 m devant Link ; `-DCOOP_TEST_FIRE_KIND=n` pour le type) :
  - `fe1` : `ExpandFireField` (`炎フィールド放射`, champ de feu du Chuchu de feu, mise à jour 1.9.0). Sur la roche, une boule de feu apparaît puis s'éteint ; sur l'herbe, seulement quelques braises (image `2026-11-23_feu-champ-chuchu-braises_fe1.png`). Sa sphère fait 1 m (`ExpandChemicalField.bphysics`), et son IA `ExpandChemicalField` lit `ScaleTime`, `AttackPower`, `CutGrassType`… dans les paramètres de création (décomp `actionExpandChemicalField.cpp`) que fournit son créateur ;
  - `fe2` : une `FireArrow` créée sans vitesse ne s'enflamme pas ;
  - `fe3` : `FireRodLv1Fire`. **L'herbe haute brûle chez J1** à l'endroit annoncé par J2, et le feu s'étend sur plusieurs mètres avant de s'éteindre (images 2 à 6 de `2026-11-23_feu-herbe-chez-J1-depart-annonce-par-J2_fe3.png`). Journaux : J2 `OUTIL DE TEST, depart de feu annonce en (-642.8, 127.5, -328.9)`, relais `depart de feu n.2`, J1 `depart de feu du partenaire … FireRodLv1Fire demande`. Pas de boucle : la boule recréée chez J1 n'est pas renvoyée.
- **Relectures Codex** :
  - passe 1, deux remarques P2 retenues : l'exclusion des boules recréées, faite par distance, écartait aussi un vrai tir proche (remplacée par le suivi de l'acteur exact, via sa poignée de création) ; de vieux départs étaient envoyés après une reconnexion (chaque départ porte son image et est jeté après 90 images) ;
  - passe 2, trois remarques P2 retenues : acteur vu avant que sa poignée soit prête (désormais marqué à ce moment-là) ; adresses gardées après un chargement (effacées) ; poignées de création perdues en cas d'échec ;
  - pour ce dernier point, le plugin ne sait pas encore rendre une unité de création au jeu. Une création en échec garde son emplacement, qui n'est plus réutilisé : au plus 4 unités immobilisées. Une création lente n'est jamais abandonnée. C'était la dernière passe autorisée.
- [V] `fe4` (version finale, création par poignée puis `ReleaseAndWakeActor`) : J2 annonce un départ de feu, l'herbe brûle chez J1 au point annoncé, puis reste une tache d'herbe brûlée. Pas de renvoi, pas d'échec (image `2026-11-24_feu-herbe-chez-J1-creation-par-poignee_fe4.png`).
- [V] `fe5` (outil `-DCOOP_TEST_FIRE_LOCAL` : un appui crée chez ce joueur une boule de feu du bâton, comme s'il l'avait lancée) :
  - chez J2 : `notre FireRodLv1Fire cree en (-648.4, 128.5, -324.4)`, puis, quand elle a roulé et éclaté, `notre FireRodLv1Fire a disparu en (-644.4, 127.6, -327.5), depart de feu annonce` ;
  - relais : `depart de feu n.1` ;
  - chez J1 : `depart de feu du partenaire … demande`, et l'herbe brûle à cet endroit (images 4 à 10 de `2026-11-24_feu-boule-de-J2-annoncee-herbe-brule-chez-J1_fe5.png`).
  - La chaîne complète, de l'impact chez l'un au feu chez l'autre, est donc vue.
- **Non vérifié** :
  - un tir fait au bouton avec une vraie flèche de feu (`FireArrow`) ou un vrai bâton : même suivi d'acteur, mais le nom `FireArrow` d'une flèche en vol n'est pas vu en jeu ;
  - les feux allumés autrement : silex, torche, foudre, Chuchu de feu, ennemis ;
  - une arme en feu ou le feu d'une bombe.
- **Limites** :
  - la boule de feu recréée a sa propre attaque. Elle peut blesser un ennemi chez le partenaire, et comme la vie des ennemis est partagée, les dégâts du feu peuvent s'ajouter ;
  - un départ de feu est un point unique : l'étendue brûlée peut différer d'un monde à l'autre (vent, herbe).
- Preuves : `docs/evidence/2026-11-23_feu-departs-partages_fe1-fe3.log`, `docs/evidence/2026-11-24_feu-envoi-et-reception_fe4-fe5.log`.

### 6.25 Piliers de glace de Cryonis partagés (2026-11-24, essai `ic1`, Eden) - [V] image et journaux

- **Constat** : le pouvoir Cryonis crée des acteurs `Obj_IceMakerBlock` (`ActorInfo.product.sbyml`, profil MapDynamicActive). Ils n'existaient que dans le monde du joueur qui les crée : chez l'autre, son Link semblait debout sur l'eau.
- **Module `ice.cpp`**, sur le modèle des bombes :
  - chez le joueur : ses piliers (créés en jeu, HashId 0, à moins de 100 m, au plus 3 emplacements comme le pouvoir), relevés toutes les 3 images. Message `ICE <emplacement 0..2> <numéro> <présent 0/1> <matrice 3x4>`, envoyé à chaque passage tant qu'un pilier existe, pendant 2 s après sa disparition, puis une fois par seconde ;
  - chez le partenaire : le même acteur, créé par poignée au même endroit (à moins de 200 m), posé à la matrice reçue (`SetActorBodyTransform`) à la création puis toutes les 30 images. Il est retiré quand le pilier disparaît chez l'autre, quand le numéro change ou sans nouvelles depuis 3 s. Les copies retirées ne sont jamais prises pour nos piliers. Une création en échec retire l'emplacement (même limite que 6.24) ;
  - relais : `ICE` ajouté (15 valeurs, « iii » puis 12 nombres ; emplacement 0..2 et présence 0/1 contrôlés) ; deux essais automatiques (136/136) ;
  - réglage `ice=0` pour couper la fonction.
- [V] `ic1` (outil `-DCOOP_TEST_ICE_LOCAL` : appui impair, un pilier créé 6 m devant Link ; appui pair, nos piliers retirés) :
  - sur la terre ferme, le pilier de J1 disparaît aussitôt, car il lui faut de l'eau. La chaîne tourne quand même : la copie de J2 est créée puis retirée ;
  - dans un lac : pilier n.2 de J1 en (-650.1, 98.5, -333.3). Chez J2 : `pilier n.2 du partenaire demande`, `CREE apres 1 images`. **J2 voit le même pilier au même endroit**, avec le Link de J1 qui nage devant (image `2026-11-24_glace-pilier-J1-copie-J2-puis-retire_ic1.png`) ;
  - J1 retire son pilier : chez J2, `retire (disparu chez le partenaire)`, et le pilier disparaît de son écran.
- Relecture **Codex** : passe 1, une remarque P2 retenue (adresses des copies retirées jamais effacées : `PruneDying`) ; passe 2, aucune remarque.
- Les essais avec la rune, la destruction du pilier et l’escalade de la copie sont décrits en 6.40.

### 6.27 Interrupteurs au sol partagés (2026-11-24, essais `sw1` à `sw3`, Eden) - [V] image et journaux

- **Constat** (`sw1`, sanctuaire 004, `SwitchStep` da4bb06f en (-16 ; 0 ; -2), volet `SwitchShutter` à côté) : J1 debout dessus, l'interrupteur est bleu chez lui. Chez J2, il reste orange, et le Link de J1 n'y change rien.
- **Données** (`SwitchStep.sbactorpack` de `TitleBG.pack`) :
  - deux corps : `Body` (Keyframed, socle) et `Button` (Dynamic, 50 kg) ;
  - IA `SwitchStepSliderConstraint` : glissière de 0 à -0,36 m (`MinLimit`), enfoncée au-delà de 0,1 m (`SwTh`) ;
  - aucun drapeau de jeu pour ces interrupteurs : l'état vit dans le bouton physique.
- **Accès aux corps** (`game.cpp`) :
  - `FindActorDynamicBody` : liste des `RigidBodySet` de `InstanceSet` (acteur+0x578) en +0x40 / +0x48, même lecture que `ExplodeReserved::leave_` en 1.9.0. Dans chaque ensemble, la liste de ses `RigidBody` est cherchée et chaque élément vérifié (`BodyAccessor`). Le résultat est le premier corps dynamique autre que le principal ;
  - `GetBodyTransform` : `MotionAccessor::getTransform`, 7e virtuelle (`physMotionAccessor.h`) ;
  - `SetBodyTransform` : `setTransform`, 3e virtuelle, déjà utilisée par le mod.
- **Module `switches.cpp`** :
  - chacun mesure l'enfoncement de ses boutons `SwitchStep*` à moins de 40 m (repos = point le plus haut vu depuis le chargement) ;
  - il annonce `SWST <HashId> <1/0>` quand l'état change, et rappelle « enfoncé » chaque seconde ;
  - à la réception d'un « enfoncé » de moins de 3 s, notre bouton est placé 0,3 m sous son repos à chaque image. Un bouton que nous enfonçons pour l'autre, ou qui remonte dans la seconde qui suit, n'est jamais annoncé ;
  - relais : `SWST` (« xi », 0 ou 1), deux essais automatiques (138/138) ; réglage `switch=0`.
- [V] `sw2` :
  - J1 sur l'interrupteur. Chez J2, le bouton passe au bleu et **le volet s'ouvre** ; J1 descend, le bouton redevient orange et le volet se referme (image `2026-11-24_interrupteur-avant-sw1-apres-sw2.png` : en haut sw1, en bas sw2) ;
  - fait notable : dans cet essai, le Link de J1 posé exactement sur l'interrupteur chez J2 l'enfonçait déjà lui-même, de 0,11 m (`enfonce chez nous`).
- [V] `sw3` (après les relectures) : J2 placé plus loin. Chez J2, `enfonce pour le partenaire` : volet ouvert. Puis `relache pour le partenaire` : volet fermé (image `2026-11-24_interrupteur-enfonce-pour-le-partenaire_sw3.png`).
- **Relectures Codex** :
  - passe 1, deux P2 retenues : repos pris sur un bouton déjà enfoncé (le repos est désormais gardé par interrupteur jusqu'au chargement) ; rebond annoncé comme un appui (1 s de répit après qu'on cesse d'enfoncer) ;
  - passe 2, deux P2 :
    - file pleine pendant une coupure (retenue : messages datés, jetés après 3 s ; un changement d'état est retenté tant qu'il n'est pas en file) ;
    - hauteur de repos sans référence fixe (**non corrigée**) : je ne sais pas lire de façon sûre la position de repos depuis le socle ou la glissière. Limite : un interrupteur déjà enfoncé dès le chargement (caisse posée d'avance) n'est pas annoncé ;
  - c'était la dernière passe autorisée.
- **Non vérifié** :
  - `SwitchStepOnce`, d'autres modèles d'interrupteurs (pression, boule, arc) ;
  - un interrupteur enfoncé par un objet qui n'est pas un joueur : les objets mobiles sont déjà partagés (6.23), donc le cas devrait se régler seul.
- Preuves : `docs/evidence/2026-11-24_interrupteurs-partages_sw1-sw3.log`.

### 6.28 Objets détruits partagés (2026-11-24, essais `vd1`, `vd2`, Eden) - [V] journaux

- **Constat** : un objet de carte détruit dans un monde (lierre brûlé, planche brûlée, caisse cassée…) disparaissait chez celui qui le détruisait, mais restait chez l'autre. Exemple : dans le sanctuaire 000, l'énigme du lierre (`DgnObj_IvyBurn`) bloquait le partenaire.
- **Module `vanish.cpp`** :
  - chacun suit ses objets de carte `DgnObj_*` / `FldObj_*` (HashId non nul) à moins de 30 m, toutes les 6 images. Chaque acteur de la liste passe par le relevé, et une adresse suivie est comparée, identifiant compris, à l'acteur qui l'occupe ;
  - quand un objet suivi n'est plus dans la liste (ou que son adresse porte un autre acteur), monde chargé et nous encore à moins de 30 m de sa dernière place, il annonce `ODEL <HashId>` ;
  - à la réception, datée par le fil réseau, l'objet de même HashId est retiré chez nous s'il est chargé dans les 2 s ;
  - un objet retiré ainsi n'est jamais annoncé en retour pendant 10 s ;
  - relais : `ODEL` (« x »), deux essais automatiques (140/140) ; réglage `vanish=0`.
- [V] `vd1`, `vd2` (outil `-DCOOP_TEST_VANISH` : un appui détruit chez ce joueur l'objet suivi le plus proche) :
  - chez J1, `DgnObj_IvyBurn 55d1bc98 a disparu en (-3.5, 3.9, -1.5), annonce`, puis `488952cd … (-0.5, 4.0, -1.5)` ;
  - relais : `objet detruit n.1` ;
  - chez J2, `… detruit chez le partenaire, retire ici` pour les deux, sans écho ;
  - à l'image, la différence ne se voit pas nettement (petits morceaux de lierre) : preuve par les journaux seulement.
- **Relectures Codex** : passe 1, deux P2 retenues (adresse reprise par un autre objet ; rafale de plus de 16 retraits perdue) ; passe 2, deux P2 retenues (reprise par un acteur non suivi ; retraits datés à la réception et périmés aussi pendant un chargement). C'était la dernière passe autorisée.
- **Non vérifié** : une vraie destruction (lierre brûlé par le feu, caisse cassée à l'arme) ; un objet qui se transforme en un autre (arbre coupé : souche et tronc).
- **Limite** : un objet qui sort de la zone chargée pendant qu'on reste à moins de 30 m de sa dernière place serait pris pour détruit. Cela n'a pas été vu ; la zone chargée est bien plus large que 30 m.
- Preuves : `docs/evidence/2026-11-24_objets-detruits_vd1-vd2.log`.

### 6.29 Torches d'énigme partagées (2026-11-24, essais `tc1` à `tc5`, Eden) - [V] image et journaux

- **Constat** : une torche d'énigme allumée par un joueur (flèche de feu, arme en feu, autre torche) ne s'allumait que dans son monde. La porte ou le coffre qu'elle commande restait fermé chez l'autre.
- **Données du jeu** (cartes `Pack/DungeonNNN.pack` de la RomFS 1.9.0, extraites dans `build/` par `RomfsExtract`) :
  - torches d'énigme `SwitchCandlestick` (éteinte au départ) et `SwitchCandlestickOn` (allumée au départ). On les trouve dans les sanctuaires 016, 030 et 051. Le sanctuaire 028 a `SwitchCandlestickAncient` (flamme bleue, IA `SwitchTorchSave`), non traitée ;
  - `SwitchCandlestick.sbactorpack` : IA `SwitchTorch` (`SwitchTorch.baiprog`). L'IA racine `BasicStatusRoot` a pour enfant « 通常 » (classe `SwitchTorch`). Celui-ci a quatre actions : « オフ » (`Off`), « オフ待機 » (`DummyAction`), « オン » (`On`), « オン待機 » (`DummyAction`). Le combustible est la sphère `ChemFuel` de 0,5 m, 1,35 m au-dessus du pied (`SwitchCandlestick.bphysics`).
- **Désassemblage de main 1.9.0** :
  - les fabriques d'IA et d'actions sont des entrées `{crc32(nom), fonction}` ;
  - `SwitchTorch` : entrée main+0x1cb97f0, constructeur main+0xa89030, table virtuelle main+0x1c95238 ;
  - `Off` : table main+0x1c1a5c8 (constructeur main+0x70559c) ;
  - `On` : table main+0x1c1a800 (constructeur main+0x705a58) ;
  - `Ai::getCurrentChild` (26e virtuelle, main+0x15377d0) : index de l'enfant courant (u16) à +0x1c, nombre d'enfants à +0x28, tableau à +0x30.
- **`GetSwitchTorchLit`** (game.cpp) :
  - descend d'au plus 3 niveaux depuis `mRootAi` (acteur+0x558) jusqu'à l'IA `SwitchTorch` ;
  - vérifie que l'enfant 0 est `Off` et l'enfant 2 `On` ;
  - la torche est allumée si l'enfant courant vaut 2 ou 3.
  - Mesuré en `tc3` : torches éteintes à l'action 1, `SwitchCandlestickOn` à l'action 3.
  - En `tc2`, avec un seul niveau, toutes les torches donnaient -5 : l'enfant de `mRootAi` est `BasicStatusRoot`.
- **Module `torches.cpp`** :
  - chacun suit ses torches à moins de 60 m (relevé toutes les 2 images) ;
  - un passage d'éteinte à allumée est annoncé : `TRCH <HashId>`. Rien n'est annoncé pendant les 2 s qui suivent la première vue d'une torche. Sans ce délai, en `tc3`, une `SwitchCandlestickOn` lue éteinte au chargement puis allumée était annoncée à tort ;
  - à la réception (datée par le fil réseau, gardée 5 s) : si la torche de même HashId est chargée et éteinte, `fire::IgniteAt` crée une boule de feu `FireRodLv1Fire` au centre du combustible (axe Y local de la torche, donc aussi pour les torches murales). La boule est notée comme la nôtre, donc jamais renvoyée en `FIRE`. On essaie au plus 3 boules, une toutes les 1,5 s. La chimie allume la torche, et son IA envoie elle-même son signal ;
  - une torche allumée ainsi n'est pas renvoyée pendant 10 s ;
  - relais : `TRCH` (« x »), deux essais automatiques (142/142) ; réglage `torch=0`.
- [V] **Essais** (sanctuaire 016, outil `-DCOOP_TEST_TORCH` : un appui allume chez ce joueur la torche éteinte la plus proche par une boule de feu) :
  - **`tc3`** : J1 allume `a95b6fc8` (le feu prend aussi `c99ce62d`, à côté), et les deux sont annoncées. J2 crée une boule de feu pour chacune, puis écrit `allumee pour le partenaire (non renvoyee)` et `allumee ici aussi (1 boule(s) de feu)`. Les images de J1 et J2 sont identiques ;
  - **`tc4`**, après l'ajout du délai : le sens J2 vers J1 marche de même, et rien n'est annoncé au chargement ;
  - **`tc5`**, après la relecture : J1 allume `a95b6fc8` et `c99ce62d`, J2 allume `de5c5f5e`. Chacun reçoit et allume les torches de l'autre avec une seule boule, sans écho. L'image de J2 montre les torches allumées des deux joueurs.
- **Relectures Codex** :
  - passe 1 : une P2 retenue. Une adresse suivie était lue (matrice) entre deux relevés, peut-être périmée. Les demandes sont maintenant servies seulement l'image d'un relevé, juste après lui ;
  - passe 2 : rien à signaler.
- **Non vérifié** : un vrai allumage (flèche de feu, arme en feu, torche tenue) ; les sanctuaires 030 et 051 ; l'ouverture de la porte chez l'autre quand toutes les torches sont allumées.
- **Limites** :
  - une torche qui s'éteint seule (minuterie) s'éteint de son côté chez chacun ; l'extinction n'est pas partagée ;
  - une torche déjà allumée par l'autre avant notre arrivée n'est pas rattrapée ;
  - la torche bleue (`SwitchCandlestickAncient`) n'est pas partagée.
- Preuves : `docs/evidence/2026-11-24_torche_tc3.log`, `…_tc4.log`, `…_tc5.log` ; images `…_tc3_J1.png`, `…_tc3_J2.png`, `…_tc5_J1.png`, `…_tc5_J2.png`.

### 6.30 Objets d'énigme sans préfixe : boules, caisses de métal, boules électriques (2026-11-24, essai `eb1`, Eden) - [V] journaux

- **Constat** :
  - le partage des objets mobiles (6.23) et celui des objets détruits (6.28) ne regardaient que les noms `DgnObj_*` / `FldObj_*` ;
  - or beaucoup d'objets d'énigme portent un autre nom. Relevé de toutes les cartes `Pack/Dungeon*.pack` et `Pack/Remains*.pack` (346 noms sans ces préfixes), en gardant ceux dont le premier corps de `Actor/Physics/<nom>.bphysics` est `Dynamic` :
    - `AncientBall` (40 placées : les boules des sanctuaires), `StoneBall`, `IronBall`, `RockRollA` ;
    - caisses de métal `Obj_BoxIron_*` (magnétisme), tonneaux, caisses en bois `KibakoDungeon`, tonneaux explosifs ;
    - boules électriques `ElectricBallGenerator` (IA `ElectricBall`, transportables, sanctuaires 003 et 010), `ElectricBallNoCarriable`, réceptacle mobile `SwitchElectric0_Dynamic`, `ElectricGenerator_Dynamic` ;
    - blocs fissurés `BlockCrack4x4x4` (159, cassés à la bombe).
- **`puzzle_names.hpp`** :
  - `IsExtraMovable` : ces noms sont ajoutés au partage de position (6.23) ;
  - `IsExtraDestructible` (`BlockCrack4x4x4`, caisses en bois, tonneaux) : ces noms sont ajoutés aux objets détruits (6.28) ;
  - laissés de côté : cordes, rubis posés, engrenages et roues sur axe, balançoire (leur position est tenue par une liaison).
- **Électricité** : une boule électrique posée dans un réceptacle chez l'un est maintenant à la même place chez l'autre. La chimie électrique de chaque jeu devrait donc allumer son propre réceptacle. Ce dernier point n'est pas vérifié.
- [V] **`eb1`** (sanctuaire 010, outil `-DCOOP_TEST_NUDGE_PUZZLE`) :
  - les deux `ElectricBallGenerator` près de l'entrée (88210611, ae21cb2d) sont suivies ;
  - J1 était près de la boule, J2 envoyé à l'entrée. J1 la pousse, et chez J2 on lit `ramene vers la copie de J1`, l'écart passant de 1,33 m à 0,38 m ;
  - au premier essai, les deux joueurs étaient au même endroit : J2 avait la main, et c'est J1 qui a été ramené vers la copie de J2 (règle « le plus proche fait foi ») ;
  - à la fin, les boules sont en (44.00, -2.58, -3.00) chez J1 et (44.03, -2.58, -3.00) chez J2.
- **Relecture Codex** : rien à signaler (une passe).
- **Non vérifié** :
  - un réceptacle allumé chez l'autre par une boule déplacée ;
  - les boules `AncientBall` et les caisses de métal (même chemin, non essayés) ;
  - un bloc fissuré cassé à la bombe, puis retiré chez l'autre.
- Preuve : `docs/evidence/2026-11-24_boule-electrique_eb1.log`.

### 6.91 Fléau de l'Eau vaincu à deux ; Fléau du Feu figé et invisible après un changement de main, corrigé ; seconde phase du Fléau du Feu à la bombe (2026-12-07, essais `aim5` et `aim6`, Eden) - [V] journaux et images, depuis des points préparés

**Fléau de l'Eau** (`aim5`, point `ganon-fleau-eau-arcs`, `Die_PGanonWind` levé à la main) :
- combat mené à deux par `combat_aim.py`, sans vie écrite par un outil ;
- journaux du module : J1 constate 40 baisses de vie chez lui (1 407 points), J2 10 (575 points), et chaque coup est annoncé à l'autre ;
- cinématique de mi-vie `Demo712_3` chez les deux, dernier coup de J1 (`Damage_Last` « laissée à notre IA ») ;
- `IsHyruleCastlePGanonWaterDead` (`2b707a3c`) levé chez les deux, puis Fléau du Feu (`Enemy_SiteBoss_Lsword_Castle`, `1a4839f9`) créé chez les deux ;
- pendant la cinématique de mort, les repas de J2 ont soigné J1 (repas partagé, +3 cœurs chacun).

Le point `ganon-fleau-eau-arcs` est marqué validé dans la bibliothèque.

**Défaut corrigé : Fléau figé et invisible.** Dans `aim5`, le Fléau du Feu est resté plusieurs minutes invisible : seule son épée était visible, sans aucune nouvelle animation. Aucun des deux joueurs ne pouvait le toucher, même après un nouveau changement de main.

Cause : en mode 2, la copie suivie refuse les séquences demandées par sa propre IA. Celle de J2 avait demandé `Warp_Disappear`, qui lui a été refusé. Certaines actions de l'IA attendent pourtant la fin de leur propre séquence. Elle restait donc en attente pour toujours, et reprendre la main n'y changeait rien.

Correction (`enemy_life.cpp`) :
- le module garde, par créneau, la dernière séquence refusée à notre IA pendant qu'on suit ;
- quand notre copie reprend la main, il la joue et l'annonce à l'autre joueur.

Vérifié dans `aim6` : 4 changements de main dans le premier quart du combat, chacun suivi de « reprend la main, rejoue sa demande refusée » (`Attack_Straight`, `Wait`). Le Fléau est resté visible et animé chez les deux.

**Seconde phase du Fléau du Feu.** À mi-vie, le Fléau s'entoure d'une sphère de feu et les flèches normales ne touchent plus. Les flèches explosives tirées dans la sphère n'ont rien donné : J1 a tiré ses 20 flèches explosives sans dégât relevé.

Cycle relevé chez les deux joueurs (≈ 60 s) : `Warp_Disappear` → `Warp_Appear` → `Attack_Tornado` (≈ 20 s) → `BigFireBall` (≈ 9 s) → `Wait`.

Une **bombe télécommandée** lancée pendant `BigFireBall` et détonée 1 s après le lancer l'étourdit au sol : `DownWait` pendant ≈ 12 s, puis `DownRecover`. Constaté deux fois, une bombe de J2 et une de J1, chacune avec 9 à 18 points de dégâts de bombe. Pendant `DownWait`, les flèches normales touchent.

**Pilote.** Nouveautés de `combat_aim.py` :
- changement d'arc avant la casse par la roue rapide (`--swap-after 18`) : arc tendu, DROITE maintenue, stick droit. Le changement par le menu tombait sur le mauvais onglet, car les onglets vides sont sautés ;
- flèches à la roue (GAUCHE maintenue) ;
- seconde phase à la bombe (`--bomb-below 0.5 --bomb-mode remote --bomb-detonate 1.0`) : une bombe par cycle `BigFireBall`, tir à l'arc seulement pendant `Down*` (sauf `DownRecover`) et les attaques de première phase.

Nouvel outil `tools/rune_wheel.py` : choix d'une rune, d'une arme ou de flèches à la roue, avec capture de vérification.

**Limites constatées.**
- Les deux joueurs pilotés sont morts plusieurs fois dans les flammes de la seconde phase.
- Après un Game Over, il faut tout refaire à la main : passer les conseils de jeu, choisir la rune et replacer le curseur du menu, dont la position varie d'un rechargement à l'autre.

**Rechargement pendant le combat.**
- J2 a eu un Game Over pendant que J1 combattait (Fléau à 1000/2000), puis a rechargé.
- Après l'intro du château, J2 a reçu la vie du Fléau (« 2000 -> 1000 annoncé par l'autre joueur ») et a suivi la copie de J1.
- Le sauvetage de J2 avait été refusé, car le précédent était trop récent.
- Le cas inverse (J1 recharge pendant que J2 combat) s'est produit ensuite.

**Défaut d'outil corrigé.** Pour garder les journaux de combat, `Pilot` ouvre maintenant son journal en ajout. Mais `drive.py` recopiait aussi l'ancien journal : `aim6_pilot.log` doublait à chaque appel. Il a atteint 10,5 Go, puis `drive.py` a échoué avec une `MemoryError`. `drive.py` ne recopie plus rien.

Preuves :
- `docs/evidence/2026-12-07_fleau-eau_mort-coop_aim5.log` ;
- `…_fleau-feu-apres-fleau-eau_j1_eden.png` ;
- `…_fleau-feu-invisible-fige_j1_eden.png` et `…_j2_eden.png`.

### 6.93 Premiers dégâts de mêlée contre le Fléau de la Foudre et isolation des PV au rechargement

- [V en jeu] `aim9` utilise le point préparé `ganon-fleau-foudre-isolant` et les deux profils jetables `t_lib_1/2` sous Eden. J2 porte dix coups de 58 PV avec l’épée à une main. Après sa casse, il sélectionne l’arme à deux mains (`Weapon_Lsword_054`) via la roue et porte deux coups de 60 PV. J1 porte cinq coups de 60 PV à son tour. Les dix-sept baisses natives, de 2 000 à 1 000 PV, passent dans les deux sens. Le bail de position change plusieurs fois. Les deux jeux entrent dans la phase `Chemical_Attack` et affichent les piliers `SiteBossSwordIronPile`. [Journal et provenance](docs/evidence/2026-12-07_fleau-foudre_degats-melee_eden.log)
- [V par tests] La valeur `LIFE 0` d’un Fléau du château ou de la Bête déclenche la mort s’il est actif à la réception. Le relais exclut désormais leur vie du rattrapage `STATE`, y compris un rechargement sur la même carte. Le relais garde le v7 et retransmet les PV en direct. Les PV rejouables des ennemis ordinaires restent couverts. La présence du joueur dans l’arène au moment du coup fatal reste à contrôler en jeu.

### 6.94 Polaris et reprise de Ganon (2026-12-08)

- [V en jeu] `foudre08` repart de `ganon-fleau-foudre-isolant` et atteint 956 PV par les coups de J2 (18 baisses natives de 58 PV). Les deux parties retrouvent la phase des piliers. Les relevés d’acteurs cessent de grandir à 105 780 735 octets alors que les poses, la télémétrie et les animations continuent. L’ancien pilote ne voit plus de nouvelles positions à partir de ce moment. Ce plafonnement ne permet pas de trancher la cause du refus de prise observé lors de `aim9`.
- [V par tests et compilation] La télémétrie de développement fournit l’identité, le nom et la position du corps des pièces métalliques reconnues. Le pilote attend le surlignage du jeu, vérifie que le module a observé A, puis cherche deux hausses de la position verticale pour le même acteur avant de lancer le transport. Le changement de carte annule la prise. La saisie et l’étourdissement restent à confirmer en jeu avec ce module.
- [V en jeu] `ganon-bossroom0-prepare` part de l’entrée haute sur deux copies et prépare les quatre `Die_PGanon*`. Dans l’essai `ganon08`, le jeu accepte l’événement natif `HyruleCastle / BossRoom0` sur chaque instance et lance l’introduction de Ganon. [Provenance et empreintes](docs/CHECKPOINTS.md#ganon-bossroom0-prepare) · [J1](docs/evidence/2026-12-08_ganon-intro_j1_eden.png) · [J2](docs/evidence/2026-12-08_ganon-intro_j2_eden.png)
- [V en jeu] `Enemy_Ganon` (`067c1183`) ouvre une rencontre commune à 8 000 PV. J2 reçoit trois dégâts de 50 PV, puis J1 reçoit un dégât de 100 PV. La rencontre se ferme quand la télémétrie relève un éloignement au-delà de 60 m chez J2 et se rouvre à 7 750 PV. J1 reçoit ensuite 50 PV de dégâts supplémentaires, ce qui fait descendre le boss à 7 700 PV dans les deux parties. La distance est une piste pour expliquer l’interruption. [Journaux croisés](docs/evidence/2026-12-08_ganon-degats-coop_eden.log)
- [V en jeu] Le lanceur WinForms de la RC3 redirige et draine maintenant les sorties d’Eden. Sa première build quittait avant le journal lorsqu’elle lançait Eden sans console. L’essai des deux profils s’est fait avec la présentation Immediate désactivée à la suite d’un écran noir sur les deux fenêtres avec l’option active. Le rétablissement de l’image, le HUD, un échange et son rechargement sont confirmés. [Journal de la candidate](docs/evidence/2026-12-08_rc3-archive-local.log)

### 6.101 Points faibles natifs et reprise de la Bête (2026-12-08)

- [V en jeu] `ganon18` rouvre la rencontre de Ganon après la reconnexion de J1. Avant son propre dernier coup, J2 reçoit `50 → 1 PV`. Les deux basculent ensuite vers la Bête après leurs victoires. Deux flèches de J2 font baisser les deux Bêtes de 8 à 6 PV. Les deux arrêts d’Eden observés entre `ganon17` et `ganon18` n’ont pas de cause confirmée. [Journal](docs/evidence/2026-12-08_ganon18-bete-et-reconnexion.log)
- [V par désassemblage] `main+0x67501c` est appelé depuis le traitement de l’IA. Sa boucle lit `[this+0x80]` pour les indices 0 à 17 et appelle `getGanonBeastWeakPointPos` avec l’acteur `[this+8]`. Le module de développement publie ce masque par acteur et visite, avec un âge maximal de 45 images. Le champ `Q` conserve le bit 31 pour l’œil final. En l’absence de masque natif récent, il ne propose aucune cible. Dans `bete-ready`, les deux modules lisent `00000211`, soit les yeux 00, 04 et 09, entre deux périodes où le masque est nul. La lecture suivante passe à `00000828` (03, 05 et 11) alors que la vie vaut encore 8. Dans l’essai de reprise sans cet événement, le masque était resté nul. [Journal](docs/evidence/2026-12-08_bete-reprise-directe_eden.log)
- [V par tests] Le pilote limite la distance réelle de tir et annule l’arc bandé avec la commande qui utilise `ZR+B` côté module. Auparavant, le chemin d’annulation pouvait envoyer `FIRE`. Un tampon aligné de 16 octets protège aussi la lecture de position contre un résultat de quatre flottants. La cause des arrêts d’Eden reste à diagnostiquer séparément.
- [V par tests] Les scènes de fin et des souvenirs `Demo139_0` et `Demo147_0` sont protégées du rejeu dans le module et le catalogue. Le partage de repas à pleine vie affiche déjà « vie déjà pleine » en jeu. Le soin ne ramène désormais plus les cœurs jaunes au maximum permanent.

### 6.100 Premières touches sur la Bête du Fléau, dégâts partagés (2026-12-08, essai `ganon17`, Eden) - [V] journaux, depuis un point préparé

Sauvegarde préparée `ganon-bossroom0-arc-ancien`, deux instances Eden locales. Ce n’est pas un parcours naturel. Pilotes `combat_aim.py` à cheval, Arc de lumière équipé à la main.

- [V] Ganon vaincu à deux. Le coup fatal se comporte comme dans `ganon16` : le partenaire reste à 1 PV jusqu’à sa propre parade.
- [V] **Premières touches sur des points faibles** : avec `--orbit 60`, J1 (tir n.3, 19,2 m) puis J2 (tir n.5, 20,1 m) touchent le point 00, chacun sous un angle différent (43° et 348° autour du point). En visée directe (`ganon16` et début de `ganon17`), aucun tir aligné n’avait touché.
- [V] **Dégâts partagés** : relais `joueur 1 : degats 1 PV sur 9b3e2eff -> J2` puis `joueur 2 : … -> J1`. La vie passe 8 → 7 → 6 dans les deux jeux. L’IA de la Bête reste locale : les points allumés diffèrent d’un jeu à l’autre.
- [V] Absence du partenaire : Eden de J2 a planté vers 17:14 (`APPCRASH` `eden.exe` `c0000005`, décalage `0x795cb6` ; dernière ligne du journal `HW.GPU … Special puller engine method Yield not implemented` ; 0 `Unmapped`). C’est un plantage de l’émulateur, pas une corruption du module. Chez J1, la rencontre passe en « individuelle », sans forcer la vie (6/8 conservés), et le tampon de carte du partenaire est retiré.
- [Échec] J1 seul n’a plus touché en 10 minutes : 16 tirs alignés manqués sur les points 05 et 09, malgré les pas d’orbite. L’angle utile ne se devine pas depuis la position du joueur. Un essai précédent visait depuis « l’extérieur » par rapport au centre de l’acteur de la Bête : aucune touche non plus.
- [Compilé, à vérifier en jeu] Les champs `K` des points allumés portent maintenant la rotation du corps (9 valeurs en centièmes). L’option `--face` du pilote prend l’axe local le plus aligné avec la direction centre → point comme face de l’œil, tire d’abord de face, puis alterne +N, −N, +2N degrés. Le module de développement compte aussi les appels du jeu à `getGanonBeastWeakPointIdxFromBody` (`main+0xbb1660`, champ `Q` à 5 valeurs) pour dater l’arrivée des flèches sur un corps de la Bête.

Preuves : `docs/evidence/2026-12-08_ganon17-bete-premieres-touches.log`.

### 6.99 Coup fatal de Ganon validé, télémétrie des points faibles de la Bête (2026-12-08)

- [V en jeu, deux instances locales, point préparé] `ganon16` valide le correctif de 6.98. J2 porte le dernier coup (20 → 0) ; la rencontre se ferme, puis J1 reçoit ce coup et reste à 1 PV (« vie 20 -> 1 (degats du partenaire) »). J1 achève Ganon lui-même 13 s plus tard par une parade du laser. Aucune vie n’est forcée ; chaque jeu lance sa cinématique, puis les deux reçoivent l’Arc de lumière au même moment. [Journal](docs/evidence/2026-12-08_ganon16-coup-fatal_eden.log)
- [V en jeu] Télémétrie des points faibles : le nom Havok des corps est à `hkpRigidBody+0xb0`. Les 19 corps (`WeakPoint00` à `16`, `Last`, `_EyeLid`) sont trouvés dans les deux jeux. Les séquences `WeakPointNNOn/Off` (créneau 1 de l’ASList de la Bête) donnent le masque des points allumés : groupes de trois (00/04/09, puis 03/05/11 chez J1), allumés et éteints en cycle, différents selon le jeu puisque l’IA reste locale. Le bit `0x2` des drapeaux du corps se lève sur les points allumés.
- [Constat, non résolu] Aucune touche : la vie reste 8/8 dans les deux jeux après une trentaine de flèches de lumière tirées sur des points annoncés allumés, écart à l’écran inférieur à 0,03. Les positions lues par la matrice du corps confondent plusieurs points éteints (01 = 04 = 05, 07 = 12, 14 = 15 = 16). Une projection sur la capture de J1 place le point 09 allumé sur le corps sans œil visible. [Journal](docs/evidence/2026-12-08_ganon16-bete-points-faibles_eden.log) · [Projection](docs/evidence/2026-12-08_ganon16-bete-projection-09_j1_eden.png) · [Tir de lumière](docs/evidence/2026-12-08_ganon16-bete-tir-lumiere_j1_eden.png)
- [V par lecture de l’image 1.9.0] Fonctions de la Bête retrouvées par les références aux chaînes : `main+0xbb1660` (indice d’un corps : 17 pour `WeakPointLast`, sinon les deux derniers chiffres), `main+0xbb17e0` (position d’un point : corps `WeakPoint%02d` trouvé par `main+0x1531308` via `acteur+0x578`, puis `RigidBody::getPosition`, `main+0x12d3e88`, cinquième virtuelle du MotionAccessor). L’appelant `main+0x6750c8` parcourt un masque de points actifs à `IA+0x80`. Le module lit maintenant la position par ce chemin, journalise l’écart avec la matrice et publie le bit actif (`K,i,x,y,z,a`). Compilé, à vérifier en jeu.
- [Pièges vus en jeu] Après la cinématique, J1 portait l’Arc de lumière dans l’inventaire mais tirait des flèches normales (559 restantes) : il a fallu équiper l’arc à la main. L’inventaire s’ouvre ensuite sur l’onglet des arcs, ce qui fait échouer les soins du pilote jusqu’à ce que le curseur revienne sur le Durian. À cheval, le pilote reste immobile tant qu’aucun point n’est allumé (corrigé : approche et éperon au-delà de 100 m). Un cheval peut rester bloqué contre la limite de l’arène.
- [V] Bandeau de repas : quand la vie est déjà pleine, il affiche « Repas du joueur N : vie déjà pleine » au lieu de « +0,00 cœurs ». Compilé, à vérifier en jeu.
- [V] 0 ligne « Unmapped » dans les deux journaux d’Eden après environ une heure (`ganon16`).
- [Correctif compilé après `ganon17`, à vérifier en jeu] Annonce de dialogue « 2 fois sur 4 » (`talk02` : 4 `TALK` relayés, 2 bandeaux chez J1). Deux causes dans `dialogue.cpp` : la fenêtre de répétition de 5 s repartait à chaque redemande, même rejetée, et la réception appliquait la même fenêtre. Les annonces arrivées pendant les conseils étaient dépilées ensemble, puis rejetées. La fenêtre part maintenant de la dernière annonce. La réception compare l’heure d’arrivée du message, posée par le fil réseau, et non l’heure de dépilement. Elle ne fusionne que des copies arrivées à moins d’une seconde d’écart, et le journal le signale.
- [Pistes, image 1.9.0, non vérifiées] Dialogues : références à `EventFlowMsg/%s` en `main+0xbbf7b8` et `main+0xbcd7b0`, à `EventFlowMsg/` en `main+0x73a5e0` et `main+0xbcd76c`, et au paramètre `MessageId` dans une quinzaine de fonctions d’actions (`main+0x9a1a94`, `main+0x9a2254`, `main+0x9a7e2c`…). Les noms de la décompilation (`EventInitTalkAction`, `EventTalkEndAction`, `getSelectedChoiceIdx`) portent des adresses 1.5.0, inutilisables telles quelles. Un essai de développement journalise les fichiers `EventFlowMsg/` lus par `getMessage`, pour savoir si les répliques passent par là.
- [Vérifié en jeu, Eden 1.9.0] La routine `main+0x13e9228` reçoit la banque `EventFlowMsg` et le libellé d’une bulle de proximité, puis renvoie 1 si la demande est acceptée. À l’Écurie de la Piste des Piafs, l’appelant `main+0x11c92c8` donne `RitoUmayadoMini_HotRecipe:Near00`. La conversation avec Lester, engagée par A sur le même profil, affiche du texte dans la boîte principale sans produire d’identifiant via cette routine ni via `main+0xe84870`. Les remarques `Near` restent exclues de TALK. Pour la boîte principale, reprendre les actions qui lisent `MessageId` et suivre leur envoi à l’interface. [Journal](docs/evidence/2026-12-09_dialogue-lester_eden.log)
- [Vérifié en jeu, Eden 1.9.0] La boîte principale passe par `main+0x13e8d68`. L’appel de Lester en `main+0x6fafe0` fournit la banque et le libellé sous forme de deux `SafeString`. La routine appelle le résolveur `main+0x13f3758`, puis renvoie 1 quand l’ouverture réussit. La sonde relève `EventFlowMsg/RitoUmayadoMini_HotRecipe:talk03`. La chaîne USen lue dans l’archive locale concorde avec le texte affiché. La banque EUfr possède le même identifiant. La sonde est réservée au développement et ne modifie aucun dialogue. [Journal](docs/evidence/2026-12-09_dialogue-boite-principale_eden.log)
- [V en jeu, Eden, J1 → J2] Le résolveur `main+0x13f3758` permet de suivre le panneau choisi par l’ouverture native. La zone de texte à `panneau+0x318` expose le tampon UTF-16 (`+0x30`), le curseur (`+0x58`) et la longueur (`+0x5c`). Le module envoie une proportion après exclusion des balises MSBT. Le panneau applique cette proportion aux graphèmes de la traduction locale. `TREAD` est une capacité optionnelle du protocole v7, bornée à l’identifiant de conversation, à la réplique et à la visite. La réplique de Lester `talk05` a été capturée partiellement puis complètement affichée en français à partir du curseur anglais. Les limites de sous-page et les choix restent à vérifier séparément. [Journal](docs/evidence/2026-12-09_dialogue-defilement_eden.log)
- Le crochet retient maintenant les ouvertures acceptées de la boîte principale rattachées à un événement TALK. La ligne facultative `TLINE` du protocole v7 porte la banque, le libellé, la conversation, la page et la carte. La fin emploie la page suivante avec `- -`. Le relais vérifie les visites des deux joueurs jusque dans la file de sortie. Le module du spectateur interroge le résolveur de messages du jeu et n’écrit aucun état de quête. Le texte UTF-8 ne circule que sur le port local du panneau Windows. Les anciens clients ignorent `TLINE`.

### 6.98 Rencontre commune de la Bête, dernier coup pendant la cinématique, soins réparés (2026-12-08)

- [V en jeu, deux instances locales, point préparé] `ganon15` rejoue Ganon avec le module qui classe la Bête comme ennemi de quête. Dans la plaine, les journaux d’Eden n’ont plus aucune ligne de position ou d’animation partagée pour `9b3e2eff`. Le relais ouvre « rencontre 9b3e2eff ouverte (J1, J2), tentative n.2, vie 8 » quand J2 arrive à moins de 60 m.
- [Défaut vu en jeu, correctif compilé, à vérifier en jeu] Cette fois, le coup fatal sur Ganon vient d’une flèche de J1 (50 → 0). Il lance la cinématique de mort dans le même passage, et `encounters.cpp` n’envoyait pas une mort constatée pendant un événement. La rencontre se ferme, et J2 garde 50 PV au lieu de 1 ; il finit Ganon seul, 12 minutes plus tard. Dans `ganon14`, le dernier coup était un rayon renvoyé, hors événement. La baisse finale est maintenant partagée même pendant un événement, comme le coup de mi-vie (6.95).
- [V en jeu] Soins « sans effet » : cause trouvée. Chez J2, 14 soins sur 30 échouent, chacun suivi d’une réussite, sans consommer de Durian. Seul le nouvel essai attendait 0,6 s après l’ouverture du menu ; sans cette attente, A tombe pendant le changement de page. Avec l’attente systématique, le pilote relancé fait 30 soins sans un échec.
- [Constat] La Bête n’a pas d’acteur `Enemy_GanonBeast_WeakPoint` dans la liste des acteurs pendant environ 10 minutes : le relevé de diagnostic n’écrit rien. Ses points faibles sont des corps de sa physique (`WeakPoint00` à `WeakPoint16`, `WeakPointLast`, `WeakPoint_EyeLid`). Son IA ramène chaque coup à 1 point (`SetAllOneDamageDCCallback`), donc la vie de 8 compte les coups sur les points faibles. Le pilote a l’option `--weak-near`, prête si ces points paraissent un jour dans la télémétrie. Pour finir la Bête, il reste à lire la position de ces corps.
- [Corrigé en 6.99, à vérifier en jeu] Le bandeau « Repas partagé par le joueur 2 : +0,00 cœurs » s’affiche aussi quand le soin n’apporte rien.

[Journal ganon15](docs/evidence/2026-12-08_ganon15-bete-rencontre_eden.log) · [J2 devant la Bête](docs/evidence/2026-12-08_ganon15-bete-rencontre_j2_eden.png)

### 6.97 Ganon vaincu à deux à la manette, transition vers la Bête (2026-12-08)

- [V en jeu, deux instances locales, point préparé] `ganon14` part de `ganon-bossroom0-arc-ancien` avec le verrou libc (6.96). Les deux pilotes tirent, parent et se soignent pendant environ 25 minutes. Aucun outil n’écrit la vie de Ganon : chaque baisse vient d’une flèche, d’un rayon renvoyé ou d’un coup transmis par la rencontre commune (tentative n.1 du début à la fin). Les deux parties jouent `Demo717_0` et réaffichent le partenaire après l’événement.
- [V en jeu] Parade : 16 lasers arrivent à leur fin avec ZL tenu et A à 2 ou 3 images de l’impact prévu. 14 sont renvoyés (`Down_Start` ou `Damage_Big_Up`), 2 échouent (`Walk`, rayon encaissé). Les journaux du module comptent 7 coups de 120 PV chez J1 et 6 chez J2, tous transmis au partenaire. Le classement du pilote pendant l’essai comptait aussi une perte de vie hors du laser ; il ne retient plus que les pertes pendant `Attack_Eye_End`.
- [V en jeu] Dernier coup individuel. À 13:22:34, le rayon renvoyé par J2 retire les 104 derniers PV dans sa partie ; le relais transmet « joueur 2 : degats 104 PV » et ferme la rencontre. Chez J1, la vie passe de 104 à 1 (« dégâts du partenaire ») et la rencontre devient individuelle. La flèche suivante de J1 met sa copie à 0, 26 s plus tard. Chaque jeu joue ensuite sa cinématique de mort, puis la plaine, la présentation de la Bête, Zelda et l’arc de lumière.
- [V en jeu] Verrou libc : 0 accès non mappé dans les deux journaux d’Eden sur tout l’essai, aucun gel (921 911 accès puis gel dans `ganon13`).
- [Défaut, correctif compilé, à vérifier en jeu] La Bête (`Enemy_GanonBeast`, placement `9b3e2eff` sur `MainField`) n’est pas dans la liste des ennemis de quête : aucun drapeau ne la crée. Elle passait donc par le partage générique de position et d’animation. Les journaux montrent la copie suivie recalée de 52 à 62 m sur sa trajectoire scriptée, et ses propres séquences de points faibles (`WeakPoint09On`, `SufferWait`) refusées puis rejouées. `flags::IsQuestLocalEnemy` la classe maintenant comme Ganon : IA locale, rencontre commune, dernier coup individuel.
- [Constat] La vie lue de la Bête vaut 8 sur 8. Les 488 flèches de J2 sur le corps n’y changent rien : seuls les points faibles comptent. L’acteur `Enemy_GanonBeast_WeakPoint` existe dans la RomFS, mais aucun relevé `E` ne l’a montré ; il faudra savoir où le lire avant de piloter ce combat.
- [V en jeu] Les soins par le menu marchent dans les deux parties (10 et 12). Un soin de J1 reste « sans effet » et réussit au nouvel essai.

[Journal ganon14](docs/evidence/2026-12-08_ganon14-victoire_eden.log) · [Mort de Ganon chez J1](docs/evidence/2026-12-08_ganon14-mort_j1_eden.png) · [Bête chez J2](docs/evidence/2026-12-08_ganon14-bete-titre_j2_eden.png) · [Plaine chez J1](docs/evidence/2026-12-08_ganon14-plaine_j1_eden.png) · [Flèches sur le corps](docs/evidence/2026-12-08_ganon14-bete-corps_j2_eden.png)

### 6.96 Parade du laser de Ganon réussie à la manette ; cause d’un gel du jeu trouvée (2026-12-08)

- [V en jeu] Le laser se mesure en images du jeu, pas en secondes. Le module compte les images (`anim_state::Frames`) et note l’image où commence la séquence surveillée. La télémétrie de développement ajoute un champ `F` : image, début de séquence, image et montant de la dernière perte de vie du joueur (lue à chaque image), image du dernier A de parade. Dans `ganon13`, `Attack_Eye_Start` dure 112 images dans 47 lasers sur 59. Les 12 autres comptent un menu de soin ouvert pendant la charge. Le rayon touche pendant `Attack_Eye_End`, à l’image round(0,2156 × distance − 0,126), distance en mètres : 37 impacts sur 39 tombent exactement, les deux autres (`_Up`) à une image près. Les essais `ganon11` et `ganon12` visaient donc la charge, avant le tir.
- [V en jeu] Cause principale des parades sans bouclier : au début du laser, le pilote relâchait la flèche et envoyait Y aussitôt. Le module annule alors la visée (ZR+B pendant 350 ms) et avale toute autre commande. Y était perdu, l’arc restait en main et ZL ne levait pas le bouclier. Le pilote attend maintenant 0,8 s avant Y (même piège que l’ouverture du menu).
- [V en jeu, pas encore systématique] Bit 40 de `PAD` (module de développement) : le module ajoute A pendant deux images, X images après le début de la séquence surveillée, pendant que le pilote tient ZL. Le pilote arme ce bit à partir de l’image 100 de la charge, puis pendant `Attack_Eye_End` (`--parry-lead`, avance sur l’impact prévu). Deux parades ont réussi avec A à l’image +3 de la fin du laser. Chez J1, à 27 m, Ganon passe en `Down_Start` et perd 120 PV sans flèche en vol. Le relais transmet « joueur 1 : degats 120 PV sur 067c1183, tentative n.2 -> J2 », et la vie de Ganon passe aussi de 7 868 à 7 748 chez J2. Chez J2, à 21,6 m, le rayon renvoyé frappe l’œil, Ganon tombe, et les flèches touchent de nouveau malgré la barrière de seconde phase. Sur 7 essais avec 2 ou 3 images d’avance et un A bien envoyé, il y a 2 réussites. Les avances de 0, 1 et 4 à 7 images n’ont rien donné. [Journal](docs/evidence/2026-12-08_ganon-parade-images_eden.log) · [Rayon renvoyé chez J2](docs/evidence/2026-12-08_ganon-parade-renvoyee_j2_eden.png)
- [Défaut, correctif compilé, à vérifier en jeu] Gel de J1 dans `ganon13`. À partir d’un soin par le menu (12:28:52), le journal d’Eden reçoit 921 911 accès non mappés autour de `0x1000000`. Ce sont des chiffres écrits par la conversion des nombres, qui disparaissent en même temps des messages du module (« pos=(-   .  , …) »). Le journal plafonne vers 100 Mo et le jeu se fige à 12:38 (0 image/s). Dans l’ELF du module, `__getreent` renvoie toujours `_impure_ptr` : sans libnx, le fil du jeu et le fil réseau partagent la même structure `_reent` de newlib. Les conversions de flottants (`snprintf %f` → `_dtoa_r`, `sscanf %f` → `_strtod_r`) utilisent ses Bigint sans verrou, et le fil réseau en fait à chaque image. Correctif : `libc_lock.cpp` place `snprintf`, `vsnprintf`, `sscanf` et `vsscanf` sous un verrou commun, récursif par fil et qui cède le processeur. `plugin/build.sh` ajoute les options `--wrap` à la copie de travail d’exlaunch. 692 appels du module passent par ces enveloppes ; les variantes de développement et de production sont compilées. [Gel de J1](docs/evidence/2026-12-08_ganon-gel-eden_j1_eden.png)
- [À voir] Des soins restent notés « sans effet » à 40/80 alors que la capture du menu montre le curseur sur le Durian. Le partage des repas soigne aussi le partenaire (« Repas partagé par le joueur 1 : +3,00 cœurs »).

### 6.95 Rencontre de Ganon maintenue, seconde phase atteinte, annonce des dialogues (2026-12-08)

- [V en jeu] Cause de la fermeture vue dans `ganon08` : un joueur entrait dans la rencontre à moins de 60 m du boss et en sortait au-delà. Ganon se déplace dans toute l’arène. Désormais, l’entrée reste à 60 m et un participant reste jusqu’à 160 m (`encounter_presence.hpp`, `tools/test_encounter_presence.cpp`). Dans `ganon09`, la tentative tenait le combat mais se fermait 3 s après l’ouverture pendant les conseils de fin d’introduction : le module n’annonçait plus la présence pendant un événement. Un participant déjà entré garde maintenant sa présence pendant un événement. Un nouveau joueur n’entre pas pendant un événement. Dans `ganon10`, la tentative n.1 est restée ouverte environ 25 minutes, de 09:31 à l’arrêt de l’essai. [Journal](docs/evidence/2026-12-08_ganon-rencontre-maintenue_eden.log)
- [V en jeu] `ganon10` : 56 baisses relevées chez J1 et 51 chez J2, avec des soins par le menu. Vers 4 000 PV, les deux jeux jouent `Demo717_0`, la transition vers la seconde moitié du combat (`GanonBgm_Start_LatterHalf`). Ensuite les coups de J1 font 15 PV. Chez J1, Ganon apparaît entouré d’une barrière, et aucune flèche ne touche pendant les six dernières minutes. La parade du laser reste à piloter. [J1](docs/evidence/2026-12-08_ganon-phase2_j1_eden.png) · [J2](docs/evidence/2026-12-08_ganon-phase2_j2_eden.png)
- [Défaut, cause trouvée dans `ganon11`] À l’arrêt de `ganon10`, J1 lit 3 720 PV et J2 3 650 PV. Le bilan des journaux donne 30 PV perdus de J1 vers J2 et 100 PV de J2 vers J1. Ni le module ni le relais ne journalisaient les envois de dégâts. Ils journalisent désormais chaque coup envoyé, chaque dégât reçu écarté, chaque baisse pendant un événement et chaque message périmé.
- [V en jeu] Cause de l’écart trouvée dans `ganon11` (point `ganon-bossroom0-arc-ancien`). Le coup qui fait passer Ganon sous 4 000 PV lance `Demo717_0` dans le même passage du module. Celui-ci traitait la baisse comme survenue pendant un événement et ne la partageait pas : « baisse de 132 PV pendant un evenement (4040 -> 3908), non partagee » chez J1. À l’arrêt, J1 lit 3 578 PV et J2 3 710 PV, soit exactement ce coup d’écart. Les 48 autres dégâts passent par le relais sans rejet. Correctif : une baisse pendant un événement est envoyée comme un coup local, et les dégâts reçus attendent toujours la fin de l’événement. [Journal](docs/evidence/2026-12-08_ganon-parade-mi-vie_eden.log)
- [V en jeu] `ganon12`, avec ce correctif : chez J2, le coup de mi-vie (4 040 → 3 974) arrive pendant `Demo717_0` et part quand même. J1 le reçoit, et les deux parties lisent 3 974 PV. La tentative reste ouverte tout l’essai : 42 dégâts transmis, aucun rejeté. Dix-huit lasers ont été parés avec un seul A chronométré, à des délais de 4,0 à 8,0 s, sans réussite. La barrière de seconde phase arrête toujours les flèches. [Journal](docs/evidence/2026-12-08_ganon-mi-vie-partagee_eden.log) · [J1](docs/evidence/2026-12-08_ganon-mi-vie-partagee_j1_eden.png) · [J2](docs/evidence/2026-12-08_ganon-mi-vie-partagee_j2_eden.png)
- [V en jeu] Dans `ganon11`, J2 est électrocuté, lâche son arc, puis meurt. Seul J2 voit le Game Over. La rencontre se ferme et J1 continue seul. [Capture](docs/evidence/2026-12-08_ganon-game-over-individuel_j2_eden.png)
- [V en jeu, parade non réussie] La télémétrie de développement ajoute `S,<clé>,<numéro>,<séquence>`, la dernière séquence du créneau 0 de l’ennemi le plus robuste à moins de 120 m. Le crochet de `anim_state.cpp` la relève en lecture seule. En jeu, les deux Ganon suivent des séquences différentes (tornade chez l’un, glace chez l’autre). Le laser passe de `Attack_Eye_Start` à `Attack_Eye_End` en 8,7 s environ, sans `Loop` (`_Up` depuis le mur). Le rayon touche entre 5 et 7 s. Quatre méthodes de `combat_aim.py` ont échoué : ZL et A avec l’arc en main (pas de bouclier), Y qui sort une arme à deux mains, torche équipée avec A répété (bouclier levé, rayon encaissé), puis un seul A à 5,00, 5,25 et 5,75 s. `ganon12` couvre de 4,0 à 8,0 s sans plus de succès. Le verrouillage à plus de 20 m et un tir dans l’œil pendant la charge restent à étudier. Après deux arrêts des soins sur un seul échec, le pilote attend maintenant deux échecs consécutifs. [Bouclier levé](docs/evidence/2026-12-08_ganon-parade-bouclier_j1_eden.png) · [Rayon encaissé](docs/evidence/2026-12-08_ganon-laser-encaisse_j1_eden.png)
- [V en jeu, un sens] Dialogues des PNJ, étape 1 : une conversation acceptée par le jeu local est annoncée au partenaire par `TALK <flux> <entrée>`. La règle (`dialogue_rules.hpp`) reconnaît `Talk` et ses variantes de quête, les `MSG_*` et `RetMSG_*` des voyageurs, `hello` et `ClerkAsk`. Elle exclut les cinématiques et toute entrée contenant `Near`. Ces entrées ont été relevées dans les 497 flowcharts `Event/Npc_*` de la RomFS, après l’essai `talk01` : la conversation de Kanny (`Npc_Road_005 / RetMSG_Taba_00`) n’y était pas annoncée. Dans `talk02`, J2 parle à Ponthos (`Npc_RitoHatago003 / Talk`), le relais transmet, et J1 affiche « J2 parle à Ponthos (0 m) ». Les deux Link partent du même point. Le sens J1 → J2 et une entrée de voyageur restent à voir en jeu. [Journal](docs/evidence/2026-12-08_dialogue-annonce_eden.log) · [Bandeau chez J1](docs/evidence/2026-12-08_dialogue-annonce_j1_eden.png) · [J2 devant Ponthos](docs/evidence/2026-12-08_dialogue-ponthos_j2_eden.png) Le partenaire affiche « J1 parle à <nom> (<distance> m) ». Le nom vient du message `ActorType/NPC` `<acteur>_Name` dans la langue du jeu, via `getMessage` (`notify::LookupMessage`). Aucun événement natif n’est lancé chez le partenaire et aucun drapeau n’est modifié. Le lanceur propose le réglage `dialogue=0|1|2` (individuels, invitation, partagés automatiquement). Les modes 1 et 2 annoncent pour l’instant de la même façon. Le relais transmet `TALK` sans le garder, et les anciens modules l’ignorent (v7 conservé). Relais 266/266, règles de dialogue en C++.
- [Décision] `Demo147_0` et `Demo139_0` restent individuelles (`docs/FIN_DU_JEU.md`, point 2) : ce sont des étapes de `HyruleCastle.bfevfl` sans paquet `Demo*.sbeventpack`, liées à la progression de chaque partie.
- [Outil] `checkpoint_lib.py --remove-item` retire un objet avant les ajouts. Le point `ganon-bossroom0-arc-ancien` remplace les arcs de garde royal de J1 par trois arcs archéoniques (`Weapon_Bow_023`, 44 d’attaque) et 400 flèches de plus. C’est un point préparé, pas une progression naturelle.

### 6.92 Fléau du Feu vaincu à deux ; correction du Fléau régénéré après un Game Over (NOTES 6.90) vérifiée (2026-12-07, essai `aim7`, Eden) - [V] journaux et images, depuis un point préparé

**Fléau du Feu.** Essai `aim7`, point préparé `ganon-fleau-feu-fees` : celui de `ganon-fleau-feu-arcs`, plus 5 fées et davantage de vivres par joueur. Le combat a duré environ 22 minutes, sans aucune vie écrite par un outil :
- dégâts constatés par les journaux du module : J1 891 points, J2 1109 ;
- première phase en environ 3 minutes ;
- seconde phase par bombe télécommandée lancée pendant `BigFireBall`, puis flèches pendant l'étourdissement au sol ;
- dernier coup de J1 (« 32 -> 0 chez nous »), et J2 reçoit 0 ;
- `IsHyruleCastlePGanonFireDead` (`6624f816`) levé chez les deux ;
- Fléau de la Foudre (`Enemy_SiteBoss_Sword_Castle`, `f0201e89`) créé chez les deux.

Sur le Fléau de la Foudre, les changements de main rejouent aussi la demande refusée (`ThrowElectricBall`, `Wait`).

Les fées ont évité des Game Over : J2 en a perdu une avant même le début du pilotage. Le point est marqué validé.

**Correction de NOTES 6.90 (relais).** Le relais garde désormais hors de sa mémoire les morts des Fléaux du château (`IsHyruleCastlePGanon{Wind,Water,Fire,Electric}Dead`) :
- elles sont retransmises en direct aux joueurs présents, donc la mort est vue chez les deux ;
- elles ne sont jamais rejouées par l'état complet après un chargement ;
- une mémoire écrite par un relais plus ancien est relue sans elles.

C'est le comportement du jeu seul : sans sauvegarde après la mort, un Game Over fait recommencer le Fléau. Deux essais de relais ont été ajoutés (261/261).

Vérifié dans `aim7` :
- après la mort du Fléau du Feu, les deux joueurs laissés sans pilote meurent face au Fléau de la Foudre ;
- le relais est relancé avec la correction, puis les deux joueurs choisissent Continuer ;
- après rechargement, chacun n'a qu'un Fléau, celui du Feu ; avant la correction, le jeu créait aussi le suivant.

Limite : un joueur qui arrive en retard dans le château, alors que l'autre a déjà vaincu des Fléaux, recommence au premier Fléau dont sa sauvegarde n'a pas la mort.

Preuves :
- `docs/evidence/2026-12-07_fleau-feu_mort-coop_aim7.log` ;
- `…_reprise-game-over-un-seul-fleau_aim7.log` et `…_j2_eden.png` ;
- `…_game-over-fleau-foudre_j1_eden.png`.

### 6.90 Game Over après la mort d'un Fléau du château : Fléau régénéré puis Fléau suivant (2026-12-07, essai `aim3`, Eden) - [V] journaux et image ; **corrigé le 2026-12-07 (relais, NOTES 6.92)**

Le jeu ne sauvegarde pas après la mort du Fléau du Vent. Au Game Over, chaque jeu recharge `coop/0`, dont l'ordre des événements est le suivant :

1. Le flux `HyruleCastle` relance l'intro et lève `LastBossCurseGanonWindGenerateFlag` (`0f1d1862`), ce qui crée le Fléau du Vent.
2. La synchronisation réapplique `IsHyruleCastlePGanonWindDead` (`9f4122f3`), car le Fléau a été tué à deux et la progression partagée le garde.
3. Le jeu lève `LastBossCurseGanonWaterGenerateFlag` (`8a1ea8ee`) et crée le Fléau de l'Eau.

Conséquence : l'acteur `Enemy_SiteBoss_Bow_Castle` déjà créé reste en place. J2 voit les deux Fléaux à la fois ; J1 seulement celui du Vent au moment du relevé.

Le partage lui-même est juste, puisque les deux joueurs étaient présents lors de la mort. Le défaut est l'ordre : l'état partagé arrive après le début du flux.

Pistes à étudier :
- retenir le flux `HyruleCastle` jusqu'à la fin de la resynchronisation des drapeaux au chargement ;
- ou retirer un Fléau dont le drapeau `IsHyruleCastlePGanon*Dead` est levé.

[Capture J2](docs/evidence/2026-12-07_reprise-game-over_fleau-eau-chez-j2_eden.png) · [Journaux](docs/evidence/2026-12-07_fleau-vent_mort-coop_aim3.log)

### 6.89 Fléau du Vent du château vaincu à deux ; pilote de combat à l'arc ; main gardee pendant les téléportations (2026-12-07, essais `aim1` à `aim3`, Eden) - [V] image et journaux, depuis un point préparé

**Pilote** (`tools/combat_aim.py`, outil de développement, jamais distribué). Il reprend `ruta_aim.py` avec des relevés `E,clé,x,y,z,vie,max` (ennemis à moins de 120 m, les 16 plus proches, position du corps) ajoutés à la télémétrie `COOP_TEST_RUTA` hors de Ruta.

Visée :
- Projection à l'écran par la matrice de vue.
- Anticipation par la vitesse lissée.
- Téléportation reconnue par un saut de plus de 6 m, ou par l'animation `Warp_Disappear` annoncée (EAS) depuis moins de 3 s. L'annonce suivante peut manquer : le blocage restait 30 s alors que la cible était visible.
- Tir après plusieurs relevés alignés (écart ≤ 0,025 écran).

**Caméra arc bandé, mesurée** (`tools/camera_rate.py`, Eden, 12 à 14 FPS) :

| Débattement s | 0,22 | 0,40 | 0,60 | 0,80 | 1,00 |
|---|---|---|---|---|---|
| Vitesse (rad/s) | 0,02 | 0,076 | 0,17 | 0,29 | 0,48 |

La vitesse suit environ 0,48·s². La commande inverse cette courbe pour tourner à 3 × erreur rad/s. Avec l'ancienne commande linéaire relevée à 0,22, l'écart vertical restait à −0,1 pendant 20 s et aucun tir ne partait.

**Menu** (+ en jeu) :
- Le menu rouvre le dernier écran, parfois « Système ». L, L puis R ramène à l'Inventaire, sur l'onglet et le curseur précédents.
- Dans un onglet, GAUCHE en colonne 1 mène à la colonne 5 de l'onglet précédent, DROITE en colonne 5 à la colonne 1 de l'onglet suivant. Matériaux → Arcs : 1 + 5 + 5 appuis.
- A, A sur un fruit le mange ; B, B ferme la fenêtre de l'objet puis le menu. Un + final laissait le menu ouvert si un « Manger » était perdu.
- `remote_pad_aim.hpp` : arc tendu, une commande sans `GUARD` déclenche d'abord l'annulation (ZR+B, 350 ms) et est avalée. Il faut attendre 0,8 s après le relâchement avant le +.

**Arc cassé.** L'arc disparaît des objets portés (`WPN`, CRC32 `Weapon_Bow_*`). Le `Weapon_Bow_033` à 2000 dure 20 tirs. Le point `ganon-entree-fleaux-arcs` donne 4 arcs par joueur.

**Touches selon la distance** (`aim2`, tirs réels seulement) : 12 sur 51 entre 30 et 35 m, aucune en dessous de 25 m. Le point visé (position du corps) est probablement trop bas ; il est relevé de 0,8 m.

**Fléau invisible.** Dans `aim2`, le relais a passé la main 5 fois pendant une téléportation. En mode `enemy_anim=2`, la copie qui suit bloque les animations de sa propre IA et rejoue celles du propriétaire, dont `Warp_Disappear`. Devenue propriétaire, son IA n'était pas en téléportation et ne jouait jamais `Warp_Appear`. Le Fléau est resté invisible 6 minutes chez les deux joueurs, la vie figée à 370.

Correctif (`relay.py`, `lease_animation`) : après un `Warp_Disappear` du propriétaire, la main est gardée jusqu'à l'animation suivante, au plus 20 s. Essai automatique ajouté : 259/259. Dans `aim3`, il y a eu 3 passages de main, aucun pendant une téléportation, et le Fléau n'a plus disparu.

**`aim3`, bilan**, du point préparé à la mort en environ 7 minutes :

| | J1 | J2 |
|---|---|---|
| Tirs (Vent) | 75 | 42 |
| Touches avec une flèche en vol | 29 | 26 |
| Changements d'arc | 3 | 3 |

- Plusieurs soins, avec le repas partagé vu (+3 cœurs chez l'autre).
- Cinématique `Demo712_0` à la demi-vie chez les deux.
- Dernier coup : flèche n° 75 de J1, 67 → 0 « chez nous », puis 0 reçu par J2.
- Fléau de l'Eau `3c8a1e17` créé chez les deux, position et animations suivies.

Une baisse simultanée peut être comptée par les deux pilotes : l'attribution vient seulement de la flèche en vol, le jeu ne dit pas qui a touché.

**Non fait** : bouclier, œil visé à part (attaque `Attack_Eye`), obstacles de l'arène, combat du Fléau de l'Eau (aucun pilote lancé, les deux joueurs sont morts).

[Journaux](docs/evidence/2026-12-07_fleau-vent_mort-coop_aim3.log) · [Premier tir touché](docs/evidence/2026-12-07_fleau-vent_premier-tir-touche_j2_eden.png) · [Carquois vide de J1 (aim1)](docs/evidence/2026-12-07_fleau-vent_carquois-vide_j1_eden.png) · [Demi-vie](docs/evidence/2026-12-07_fleau-vent_cinematique-demi-vie_j1_eden.png) · [Fléau invisible](docs/evidence/2026-12-07_fleau-vent_invisible-apres-passage-de-main_j1_eden.png) · [Fléau de l'Eau ensuite, J1](docs/evidence/2026-12-07_fleau-eau-apres-fleau-vent_j1_eden.png) · [J2](docs/evidence/2026-12-07_fleau-eau-apres-fleau-vent_j2_eden.png)

### 6.88 Points de sauvegarde engagés, annexe de transfert et demande de sauvegarde (2026-12-06, Eden) - [V] journaux

`saves.cpp` suit `OpenFile` en écriture de `save:/coop/<N>/game_data.sav`, `WriteFile`, `CloseFile` et le retour de `nn::fs::CommitSaveData("save")` (appel du jeu à `main+0xe906f8`). Les demandes de sauvegarde `main+0x1152054` et `+0x11520d4` ont la forme `bool f(SaveMgr*, int dossier)` (désassemblées : 0 si `+0x38` est non nul, sinon `+0x38 = 2`, dossier en `+0x148`, commande 2 au fil). Le plugin y fige les marqueurs, écrit l’annexe `coop_tx.txt` à la fermeture du fichier, avant le commit natif, et envoie la réconciliation au relais après le commit ou au chargement. Mesure : une sauvegarde manuelle compte 1 027 248 octets, égal au fichier écrit. Le profil durable `save:/coop/profile.id` est créé une fois, par le fil de la première copie. [Journal](docs/evidence/2026-12-06_points-engages_eden.log) · [Contrat](docs/TRANSACTIONS_OBJETS.md)

### 6.87 Ruta : visée depuis le sommet de l’éjection (2026-12-06, Eden) - [V] journaux et captures

Au sommet de l’éjection de Sidon (y ≈ 416), le point faible est 45-52° sous l’horizon. Le corps principal publié (`Actor+0x190`) est sur le socle, l’orbe 6,4 m plus haut. Avec pré-visée pendant la montée, commande verticale pleine et tolérance selon l’orbe, trois points faibles sur quatre sont détruits sur une course. La télémétrie publie encore les points détruits : le pilote garde leur clé entre deux courses. [Journal](docs/evidence/2026-12-05_ruta-cryonis-salves_eden.log)

### 6.86 Journal SQLite des transferts au relais (2026-12-06) - [T] essais automatiques

`tools/coop_ledger.py` (WAL, synchronisation complète) : intention, dépôt après débit sauvegardé, attribution unique, livraison après crédit sauvegardé, annulation, retour au donneur, divergence et résolution. Le relais l’active avec `--ledger` et ne répond qu’après le commit. Un point sans annexe (`TXU`) ne réconcilie rien et suspend les échanges du profil. Le launcher passe `--ledger` ; `relay.py` charge le module par son chemin, car `python -I` n’ajoute pas le dossier du script.

### 6.85 Flux direct et appuis Cryonis pendant l’approche de Ruta (2026-12-05)

- `COOP_TEST_RUTA` et `COOP_REMOTE_PAD` activent une boîte du dernier relevé. Le fil réseau la consulte par pas de 10 ms sur abonnement au relais local. `RUTASUB` suit la connexion effective du jeu et prend fin à sa déconnexion. Les annonces courantes gardent leur boucle à 10 Hz. Le package de production ne contient pas `relay_ruta.py` et son relais refuse `--ruta-telemetry`.
- Le relevé donne l’instant de réception et les fronts lus dans l’état de la manette. Les trois premiers A avaient bien été lus, mais l’appareil photo était sélectionné. Une fois Cryonis choisi, le relevé situe le premier A à 36,1 ms de son observation. Le cube s’illumine, l’invite de destruction apparaît, l’éclatement est visible et l’acteur sort du relevé. Le réticule reste ouvert après l’éclatement, d’où le maintien de la visée après A dans le pilote.
- Le départ, la salve complète et les quatre tirs doivent être enchaînés sur une même tentative. Les images conservées localement permettent de comparer l’affichage et les décisions. [Journal et mesures](docs/evidence/2026-12-05_ruta-flux-direct_eden.log).

### 6.84 Masquage du Link du partenaire (2026-12-05)

- `evt::Manager::hasActiveEvent` se trouve à main+0x110df98 en 1.9.0 : il teste le pointeur à `mgr+0x1d2b8`. `cutscene::IsEventActive()` lit ce pointeur. Les répliques ambiantes (`Near`) ne l’activent pas.
- `remote_actor` retire le personnage du partenaire pendant un événement local ou quand les deux Link se chevauchent (moins de 0,6 m à plat, 2 m en hauteur, réaffichage au-delà de 1 m). Le personnage est recréé par le chemin normal 15 images après la fin de la cause. L’armure et les armes reviennent avec lui. `partner_hide=0` désactive ce comportement.
- Vérifié sous Eden : événements d’entrée en jeu et de voyage, chevauchement à 0,35 m (rien à 0,92 m), voyage commun vers le même point, cinématique d’essai, rejeu chez l’autre et vraie lune de sang. Un vrai dialogue n’a pas encore été ouvert pendant l’essai. [Journal](docs/evidence/2026-12-05_masquage-partenaire_eden.log).

### 6.83 Flèches électriques du mont, ramassages individuels en jeu (2026-12-05)

- J2 part d’une copie antérieure au ramassage, avec l’ancienne liste blanche. La table compilée suffit : son ramassage au deuxième arbre garde `1dd1fbfe` en local, sans envoi. J1 voit toujours les quatre flèches, ramasse la sienne et garde aussi le drapeau en local. Le relais ne reçoit jamais ce drapeau. [Journal](docs/evidence/2026-12-05_fleches-ruta-individuelles_eden.log).
- Deux Link posés au même point : le partenaire remplit la caméra de J1, pendant et après la fenêtre d’objet. Voir le masquage du partenaire près de la caméra.

### 6.82 Flèches électriques du mont de la Foudre sans lien de quête (2026-12-04)

- Le deuxième arbre fournit une flèche dont le drapeau `1dd1fbfe` est resté partagé après l’audit d’origine. Un placement peut contribuer à un seuil d’inventaire sans référencer un drapeau nommé de progression. Le groupe de liens du placement et le catalogue ne suffisent alors pas à le reconnaître.
- L’audit applique une règle de zone au type de flèches demandé par Ruta. Sur les données 1.9.0 et DLC, il ajoute 20 placements de flèches et conserve les 181 ennemis de quête. Le lanceur génère la liste filtrée et la table du module protège les listes déjà installées. [Journal et relevés](docs/evidence/2026-12-04_fleches-ruta-mont-foudre_eden.log).

### 6.81 Points de vie en attente pendant un changement de carte (2026-12-04)

- Le relais ajoute la carte aux lignes `LIFE` qu’il émet, y compris les réponses à `STATE`. Le module associe les files d’envoi et de réception ainsi que les valeurs en attente sur un ennemi à la visite locale. Au changement de visite, il repart des PV lus dans le nouveau monde. Il redemande l’état après chargement.
- Sur deux profils Eden et un client de diagnostic, J1 applique 365 PV dans Dungeon073. J2 arrive de Dungeon061, où 355 PV ont été annoncés pour le même identifiant. Le Gardien de J2 prend les 365 PV de la nouvelle carte à sa première activation. [Journaux et limites](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).

### 6.80 Points de vie des ennemis par carte au relais (2026-12-04)

- Les annonces `LIFE` suivent la dernière pose valide. Le relais garde la dernière valeur par couple carte et identifiant d’ennemi, jusqu’à une lune de sang ou un redémarrage du relais. Le nombre d’entrées reste borné pour toute la session.
- `STATE` n’inclut que les PV de la carte annoncée par le destinataire. Une ligne en attente est écartée si sa visite a changé entre la demande et le début de l’envoi. Les drapeaux et l’horloge suivent le chemin global. Le protocole 7 conserve le même format.
- Les tests du relais et du catalogue passent. Le module doit encore vérifier que ses PV en attente appartiennent à sa carte au moment de les appliquer. [Preuves et limites](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).

### 6.79 Souvenir de la source de la Force (2026-12-04, Eden)

- J1 mène le souvenir jusqu’à sa fin. J2 conserve sa propre invite pendant le film de J1, lance `RememberTag / Talk_Demo135_0` et utilise le saut. Les deux répondent à une commande de déplacement après la scène.
- `IsPlayed_Demo135_0` passe à 1 chez les deux et figure dans le point manuel de J1 et le point automatique de J2. Le point manuel antérieur de J2 reste à 0. Après rechargement des deux points sur des profils isolés, le journal d’aventure affiche le souvenir n°13 dans chaque jeu. [Journaux, captures locales et empreintes des copies](docs/evidence/2026-12-04_souvenir-source-force_eden.log).

### 6.78 Animations des ennemis limitées à la carte au relais (2026-12-04)

- Les messages `EAS` utilisent les mêmes visites de carte que les positions et les baux. Les tests simulent le même identifiant de placement dans deux sanctuaires, puis vérifient que l’animation et son créneau circulent de nouveau dans la carte commune. Sous retard, les annonces en file sont écartées lors du départ du destinataire ou d’un aller-retour de l’émetteur.
- Le format du protocole 7 est conservé. Comme pour les positions, le relais se fie à la dernière pose valide. Il termine une ligne dont l’envoi a déjà commencé. `LIFE` reste à traiter en gardant le rattrapage des PV à la reconnexion. [Journal d’essai](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).

### 6.77 Lynel du mont de la Foudre, relevé de dégâts à deux (2026-12-04, Eden)

- Deux profils de test reprennent le point manuel créé après Muzu. L’approche est assistée. Les deux jeux déclenchent leur scène du mont. Lors des coups de torche de J1, le Lynel actif `88983cc1` passe de 2 000 à 1 996 PV et se déplace. J2 attend dans l’inventaire, garde sa propre position de Lynel et relève toujours 2 000 PV après avoir fermé son menu.
- J1 reprend au Domaine après le Game Over. L’acteur `53391ba1` reste inactif pendant les mesures. Les animations et la mort du Lynel restent à vérifier.
- J1 puis J2 ramassent chacun la flèche `25c9a535` avec A dans le même secteur. Le ramassage de J1 n’enlève pas l’acteur chez J2. J2 retrouve une flèche électrique dans son inventaire après rechargement. Le point de J2 a été recopié pour reprendre la collecte.
- Le Lézalfos ordinaire `1a3c37ab` prend les mêmes dégâts dans les deux jeux (50 à 44 PV). Le bail de position change d’un joueur à l’autre et J2 rejoue notamment `SmallDamage` et `BlownOff`. Après la projection, les corrections de position continuent avec un écart de 4,24 m dans le cas observé. [Relevés et procédure](docs/evidence/2026-12-04_lynel-mont-foudre_eden.log).

### 6.76 Messages spatiaux en attente de transmission (2026-12-04, relais)

- Sous retard et gigue, une annonce spatiale acceptée pouvait rester en file jusqu’après le départ de l’un des joueurs. Le relais conserve désormais la visite de carte de chaque côté. Avant le premier octet, il vérifie que les deux poses restent fraîches dans la même carte et appartiennent aux mêmes visites.
- En cas d’écriture partielle, le relais termine la ligne pour préserver le flux TCP. Ce contrôle repose sur les poses déjà reçues. Il reste à porter la carte et la génération dans les messages qui en manquent pour que le plugin puisse aussi écarter un paquet arrivé après le changement de carte.
- Les tests reproduisent le départ du destinataire, l’aller-retour de l’émetteur et la reprise de l’envoi dans la carte commune. Les 178 tests du relais passent. [Journal d’essai](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).

### 6.75 Entrée du Domaine et ouverture de Vah Ruta chez J1 (2026-12-04, Eden)

- L’entretien du pont d’Inogo ouvre `GotoZoraVillage_Activated`. Un voyage assisté vers le sanctuaire du Domaine puis un placement direct dans la salle du roi lancent l’accueil court. La quête avance après le passage au déclencheur d’entrée vers `(3277, 243, -417)`. `ZoraArrival` pose `GotoZoraVillage_Step1`, puis `GyokuzaArrive` et l’audience `Demo344_0` closent l’arrivée et ouvrent `Water_Relic_Activated`. Le relais n’annonce pas cet événement comme une cinématique à rejouer chez le partenaire.
- J1 a l’armure Zora dans l’inventaire et son point manuel coop enregistre `IsGet_Armor_006_Upper=1`. J2, resté dans `Dungeon061`, garde l’audience et la quête à faire. Les copies prises après la tunique ont gardé leurs empreintes. [Preuves et valeurs relues](docs/evidence/2026-12-04_acces-domaine-zora_eden.log).
- Un redémarrage du relais pendant le dialogue de Muzu conserve la scène ouverte chez J1. Les deux instances se reconnectent et reçoivent les 20 drapeaux du relais. J2 continue dans `Dungeon061` pendant que J1 reprend le dialogue. Le relais d’essai ajoute 150 ms de retard et jusqu’à 30 ms de gigue.
- J1 voit ensuite le souvenir de Mipha et retourne au dialogue devant la statue. Le jeu active `Water_Relic_Step1`, qui lance la recherche des flèches électriques.

### 6.74 Reprise d’un objet partagé après une interruption (2026-12-04, relais)

- Deux clients locaux envoient des poses valides. J1 annonce un drapeau témoin et un lâcher `GDRP 7 Weapon_Sword_001 10 20 30 1800`. J2 reçoit les deux. Après reconnexion de J2, `STATE` restitue le drapeau sans restituer le lâcher. Le résultat est identique après un arrêt coopératif et un redémarrage avec le même fichier d’état.
- Le suivi d’un lâcher combine un identifiant de connexion et un compteur du processus de jeu. Le premier peut être réutilisé après le départ d’un joueur et le second repart à 1 après relance. Le code retire la copie dès `GPCK`, à partir du constat de ramassage dans l’inventaire courant, avant un éventuel point de sauvegarde. La protection de `gd10` évite déjà d’annoncer un objet comme détruit quand le monde se décharge. Effacer les copies au départ du partenaire risquerait de perdre un objet dont le donneur a sauvegardé l’absence.
- Pour le test de persistance prioritaire, sauvegarder le donneur après le lâcher, puis ramasser chez le receveur et recharger son point antérieur. Vérifier la présence d’un seul exemplaire récupérable après relance du relais, puis rejouer les confirmations dans un ordre différent. Une transaction devra avoir un identifiant stable et permettre de rapprocher les états durables des deux profils coop. Pour le jeu de base, conserver le chemin de sauvegarde séparé.

### 6.73 Baux, lâchers et effets des Prodiges limités par le relais (2026-12-04)

- Les baux `EOWN` sont indexés par carte et identifiant de placement. Le relais utilise les poses `MTX` de moins de trois secondes pour calculer les distances et décider à qui transmettre `EMTX` et `EDST`. Un passage dans une autre carte invalide les distances de la visite précédente, même lors d’un retour rapide. Le compteur de baux reste croissant sur l’ensemble de la session.
- `GDRP` et `KAGO` suivent le même filtrage selon la dernière pose. `GPCK` peut encore retirer une copie déjà partagée quand les joueurs se séparent. Les drapeaux globaux sont reçus à la reconnexion, y compris si les deux joueurs chargent des cartes différentes.
- Le format du protocole 7 est conservé. Un message créé pendant une transition peut encore être interprété selon la dernière pose connue. En jeu, il reste à contrôler les messages en attente pendant un chargement, les PV et les animations. Les 175 tests du relais, les 22 tests de partage et l’alternance sous gigue sont consignés dans le [journal d’essai](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).

### 6.72 Récompense d’Impa après le premier souvenir (2026-12-04)

- J1 termine le dialogue de récompense à Cocorico. Son emplacement `coop/1` contient la tunique (`IsGet_Armor_116_Upper`) et le drapeau de récompense (`PictureMemory_GetShirt`). J2 relance Eden sur une copie de test après un arrêt de la production d’images. Il reprend le souvenir acquis dans la forêt avec les deux drapeaux à zéro. Il rejoint J1 par le voyage vers le partenaire, parle à Impa et reçoit son propre objet. L’emplacement `coop/4` conserve les deux valeurs à 1. Les points coop testés ont été recopiés avant les essais en sanctuaire. [Journal d’essai](docs/evidence/2026-12-04_tunique-impa_eden.log).

### 6.71 Effets limités à la carte (2026-12-04)

- Le protocole 7 termine les messages `BOMB`, `ICE` et `FIRE` par la carte du jeu. Le relais accepte une annonce spatiale si la dernière pose de sa source indique la même carte depuis moins de trois secondes. Seuls les partenaires dont la pose remplit le même critère reçoivent l’effet. Les clients de pilotage peuvent toujours observer ces annonces.
- Le jeu vérifie la carte et garde deux repères pour chaque effet reçu, le chargement local et le suivi de la pose distante. Un départ en file ou une création encore en attente est écarté si son repère devient périmé. Les canaux de progression conservent leur portée globale. La portée des ennemis, objets physiques, effets des Prodiges et objets lâchés demande des essais et des corrections séparés.
- Builds de test et de production compilés. 165 tests du relais et 22 tests de partage passent. Sous retard simulé de 250 ms avec 0 à 30 ms de gigue, un essai à deux clients simulés a alterné 90 fois entre deux mêmes positions dans une carte commune ou dans des sanctuaires distincts. Les 45 lots destinés à la même carte ont été reçus et les 45 autres filtrés. Les 900 positions sont arrivées et les cinq reconnexions ont restauré le drapeau témoin. Le délai observé sur le message témoin est de 328 ms en médiane et 343 ms au 95e centile.
- Sous Eden, J1 sort une bombe ronde, la pose et la déclenche avec les commandes du jeu dans `Dungeon036`. J2 voit la copie et le jeu la met à feu. J2 rejoint `Dungeon061` par l’outil d’essai. À la bombe suivante, son jeu reste actif et son relevé ne contient aucun acteur `RemoteBomb`. L’essai couvre les bombes en jeu et le filtrage de `ICE` et `FIRE` au relais. [Journal d’essai](docs/evidence/2026-12-04_isolation-bombes-cartes_eden.log).

### 6.70 Réparation de la tablette à Elimith et reconnexions (2026-12-04)

- Sous Eden, J1 parle à Pru’ha et acquiert l’appareil photo. À moins de 15 m, la rune de J2 reste indisponible jusqu’à sa propre réparation. Chacun a déclenché le dialogue et obtenu localement la rune avec l’ancienne liste CSF1. Les deux sauvegardes manuelles contiennent aussi l’album et l’encyclopédie. Chaque joueur présente sa propre photo. J2 enregistre la première et l’album de J1 reste vide jusqu’à sa prise de vue. Pru’ha refuse le premier cliché de J2. Le second est pris lorsque le viseur indique son nom. Les deux points manuels enregistrent `Camera=1` et `Repaired=1`. Impa clôt ensuite la quête du laboratoire et ouvre les souvenirs dans chaque partie. Les deux points manuels à Cocorico contiennent `CarryingBlueFireEXMini_Finish=1` et `PictureMemory_Activated=1`. Les joueurs déclenchent ensuite le souvenir de la forêt avec leur propre invite. J2 conserve son faisceau pendant le film de J1 et saute sa propre projection sans interrompre celle de J1. Le jeu valide le souvenir chez chacun, y compris après le saut. Le partenaire peut masquer l’image pendant le dialogue lorsqu’il se tient devant la caméra. [Journal d’essai](docs/evidence/2026-12-04_elimith-tablette-appareil-photo_eden.log).
- Les fenêtres de jeu affichent 12 à 14 FPS. Les derniers relevés d’environ 78 ms par image incluaient environ 0,7 ms mesurées dans la boucle principale du module. Le compteur ne mesure pas son effet indirect sur le moteur ni le coût du réseau hors de cette boucle. L’accès aux fenêtres sans module de pilotage a échoué. Le témoin à deux instances sans mod reste à mesurer avant d’attribuer la baisse.
- Relais isolé sur le poste, retard configuré de 250 ms avec 0 à 30 ms de gigue. Sur six connexions successives, avec une interruption TCP forcée entre elles, J2 retrouve le drapeau par `STATE` et reçoit 300 positions dans l’ordre par connexion. Les 1 800 relevés sont reçus, et le fichier du relais contient le drapeau après arrêt par `SHUTDOWN`. Les latences observées par le client de test sont de 297 ms en médiane et 344 ms au 95e centile. Cet essai d’environ 90 secondes couvre les coupures de connexion, sans mesure de pertes au niveau IP ni d’endurance en jeu.

### 6.69 Ennemis de quête et génération du catalogue au premier démarrage (2026-12-04)

- Les deux Lynels du mont de la Foudre dépendent de `RinelMt_Enter` et `Water_Relic_Step1_1`. Leur retrait à distance était déjà bloqué par leurs CRC `9c820609` et `ab8b3665`. Le protocole de combat utilise leurs identifiants de placement `53391ba1` et `88983cc1`. Il pouvait encore réduire leurs PV, jusqu’à 1 PV pour une annonce à zéro, et changer leurs mouvements.
- L’audit produit une table triée des 181 placements d’ennemis parmi les 674 objets de quête. Le module écarte leurs PV, positions, animations et changements d’autorité à l’émission et à la réception. La génération complète vérifie les collisions entre identifiants de placement. L’exploration des liens revisite une porte si un trajet plus court permet de poursuivre plus loin. La liste de 674 reste identique sur les données 1.9.0 et DLC vérifiées.
- Le lanceur extrait désormais les cartes nécessaires à l’audit. Deux installations en ligne de commande ont abouti depuis des dossiers vierges. L’archive avec audit génère 32 593 drapeaux et exclut la torche de prêt et les deux Lynels. L’ancienne archive, sans script d’audit, installe sa liste de 33 374 drapeaux et conserve ces trois entrées dans le groupe 2. Les données de jeu utilisées pour la génération restent sur le poste.
- Les modules de test et de production compilent. Les 22 tests de partage et les 161 tests du relais passent. Le contre-essai en jeu contre les Lynels et un ennemi partagé reste à faire lors de l’accès natif à Ruta.

### 6.68 Audit des objets de quête : une règle à la place des exclusions au cas par cas (2026-12-04) - [V] par les données et les tests, pas encore en jeu

- **Problème.** Le groupe 2 partage l’état de tous les objets placés (ramassés, détruits, allumés). Quand un objet sert à une quête qui, elle, n’est pas partagée, son retrait chez l’autre joueur peut bloquer sa progression. La torche d’Elimith (6.67) était le premier cas rencontré. Le fourneau qu’elle allume en est un second, trouvé avant l’essai en jeu.
- **Règle.** Un objet de carte reste individuel quand son apparition, sa disparition ou son effet dépend d’un drapeau nommé qui n’est pas partagé. `tools/audit_quest_objects.py` la lit dans les liens des cartes (`LinksToObj`) et le catalogue GameData. Trois motifs :
  - **apparition** : l’objet, ou un membre de son groupe `SyncLink`, est créé ou supprimé par une porte `LinkTag*` dont la condition lit ce drapeau, directement ou par les portes qui l’alimentent. Exemple : la torche apparaît avec le journal du docteur (`AncientLabo_AncientDoctor001_Diary`).
  - **effet** : un signal de l’objet aboutit, à travers les portes, à une porte qui écrit ce drapeau. Exemple : le fourneau d’Elimith pose `Open_HatenoLabo`.
  - **événement** : objet à ramasser marqué `IsEventAssociated`, sans appartenir à un ennemi.
- **Ce qui reste partagé.** Le but est d’éviter les blocages sans réduire le partage plus que nécessaire :
  - drapeaux non sauvegardés et drapeaux `WM_*` (heure, météo, alignées sur J1) ;
  - drapeaux de phase posés chez chacun sur le Plateau ou fixés par le mode : `FirstTouchdown`, `MapTower_07_Demo` (terminaux des tours, dont l’activation partagée est vérifiée), `AoC_HardMode_Enabled` ;
  - sanctuaires et Créatures divines : les deux joueurs y résolvent la même épreuve, dont l’issue est partagée (groupes 1 et 8) ;
  - entrées des sanctuaires cachés : leur effet relève de la progression partagée (`Enter_`/`Open_DungeonNNN`).
- **Résultat sur la 1.9.0 et le DLC.** 674 objets individuels (399 apparition, 229 effet, 46 événement), soit environ 2 % des objets partagés. 641 étaient dans la liste blanche, qui passe de 33 234 à 32 593 drapeaux. Familles principales :
  - articles exposés des boutiques (`*_SoldOut`) : chacun achète dans sa boutique ;
  - ennemis et animaux des quêtes (port de Lurelin, Bourg-Euréka, Gerudo, chevaux de Firone) ;
  - flèches et canons des quêtes d’accès aux Créatures (`Water_Relic_*`, `Fire_Relic_*`, `RinelMt_Enter`) ;
  - épreuves gorons (`GoronCamp_*Course*`) ;
  - réceptacles de vigueur offerts par un PNJ ;
  - objets de la flamme bleue : torche `cbfc9661`, fourneau `6459aebf`, terminal `43716d20`.
- **Mise en œuvre.** `build_sync_flags.py` lit `build/gamedata/quest-local.tsv` et refuse de produire une liste si l’audit manque ou ne retrouve plus la torche et le fourneau. Le plugin reçoit les mêmes hachages (`quest_local_flags.inc`, généré) et les refuse à l’envoi comme à la réception, ce qui protège aussi une ancienne liste blanche. L’exclusion isolée de la torche dans `flags.cpp` est remplacée par cette liste.
- **Tests.** `tools/test_sync_rules.py` : 17 essais. Ils couvrent les motifs et les exceptions sur des cartes synthétiques, la liste générée, l’include trié, ainsi que l’ancienne et la nouvelle liste sur les vraies données. Les deux modules compilent et les 161 tests du relais passent.
- **Essai en jeu (même jour, Eden, module de test, ancienne liste blanche).** Chacun allume son propre fourneau, J1 en avance sur J2. Le drapeau du fourneau de J1 (`6459aebf`) n’est pas envoyé. J2 garde son fourneau éteint, rallume sa torche à la source, puis allume son fourneau : `Open_HatenoLabo` passe à 1 dans les deux mondes, et la plateforme du laboratoire s’active chez J2. La source `d7128463`, qui n’a ni lien ni événement, est partagée quand J1 y allume sa torche. Elle reste pourtant présente et utilisable chez J2 : elle peut rester partagée. [Journal d’essai](docs/evidence/2026-12-04_flamme-bleue-fourneaux_eden.log).
- **Reste à vérifier.** La réparation de la tablette et l’appareil photo chez Pru’ha, dans les deux parties.

### 6.67 Torche de prêt du laboratoire d’Elimith (2026-12-04, Eden)

- Avant correction, J1 ramasse la torche de prêt. Le drapeau `cbfc9661` est transmis par le relais et le jeu de J2 retire `Weapon_Sword_043` alors que J2 n’a rien pris.
- Le catalogue et le plugin gardent local le ramassage de cet exemplaire. Les deux modules compilent. Avec le plugin corrigé et l’ancien catalogue chargé dans les deux jeux, J2 garde sa torche après le ramassage de J1. Le jeu de J2 ignore aussi une annonce de test de l’ancien drapeau et le laisse ramasser sa propre torche.
- La quête de la flamme bleue reste en cours de validation. Tester les deux fourneaux, la réparation et la photo chez Pru’ha avec un joueur en retard. Examiner `6459aebf`, `d7128463` et `43716d20` si le cœur du fourneau, la source ou le terminal change chez l’autre joueur avant son geste. [Journal d’essai](docs/evidence/2026-12-04_elimith-torche-pret_eden.log).

### 6.66 Activation des Géminés et premier entretien à Cocorico (2026-12-04, Eden)

- J1 reprend après la sortie du Plateau. Il examine le socle des Géminés après un voyage d’approche assisté. Le jeu accepte `Demo004_0 / Demo004_0_08`, puis J1 envoie `MapTower_08`. J2 voit le relief apparaître avec sa carte déjà ouverte. Il referme la carte, la rouvre et utilise le point de voyage bleu pour rejoindre le sommet dans la même partie.
- J1 passe les gardes et l’interpellation de Paya, puis ouvre la porte. Son jeu accepte `Demo380_0 / FirstDemo`. Avec le partage des cinématiques actif, J2 garde les commandes à environ 39 m au pied de la maison. J1 refuse d’abord la proposition, sauvegarde devant Impa et reprend en lui reparlant. Après le récit de la tapisserie, son point manuel contient la quête terminée et les deux nouvelles quêtes. J2 sauvegarde devant la porte après J1 et conserve le premier entretien à faire. Il ouvre ensuite lui-même la porte. J1 recharge pendant cette visite et retrouve ses quêtes dans le journal d’aventure. J2 utilise le saut natif de la tapisserie. Le dialogue reprend et le jeu lui confirme la fin de la quête. Après rechargement des points manuels, les deux journaux conservent les quêtes des Créatures divines et du laboratoire. [Journal et relevés](docs/evidence/2026-12-04_gemines-cocorico_eden.log).
- Pour le prochain combat de Vah Ruta, comparer une transition de mi-vie où les deux jeux ont retrouvé les commandes à une transition où le receveur est encore occupé quand arrive le coup fatal. Le traitement actuel peut appliquer directement le minimum des PV reçus. Le test doit relever la montée de l’eau, l’événement de mort et le retour de l’invite de l’unité centrale après de vrais coups.
- Pour un objet lâché, recharger un point antérieur au lâcher peut rendre l’objet au donneur pendant que la copie reste au sol chez son partenaire (NOTES 5.96). Vérifier aussi un rechargement du receveur après ramassage, avec un point de sauvegarde du donneur sans l’objet. Le retrait de la copie précède actuellement toute confirmation d’une sauvegarde du receveur.

### 6.65 Scènes du roi et progression locale de la paravoile (2026-12-04, Eden)

- `Demo154_1` et `Demo154_2` sont liées à la quête du Temple du Temps. Le mod laisse chaque partie déclencher son événement `FindDungeon / Demo154_0`. Le catalogue écarte les deux scènes, et le module filtre aussi l’envoi et la réception pour les anciennes installations. Le nouveau catalogue contient 61 entrées. Seules ces deux scènes diffèrent du catalogue de 63 entrées.
- Deux profils Eden ont déclenché leurs scènes à des moments différents après un placement assisté. Un client de test a annoncé les deux scènes aux jeux déjà chargés. Les deux jeux les ont ignorées, y compris J1 avec l’ancien catalogue. Le roi a remis la paravoile à chacun. Les deux sauvegardes coop contiennent `FindDungeon_Finish=1` et `IsGet_PlayerStole2=1`.
- Le relais a reçu un drapeau témoin `Enter_Dungeon100` avant la remise. Les deux jeux l’ont gardé en attente, ont redemandé l’état à l’obtention locale de la paravoile, puis l’ont appliqué.
- Une demande de rapprochement requiert une pose valide. Un rapprochement en cours peut encore attendre la fin d’un chargement. Lors d’un essai, J1 était dans Ja Baij et J2 en monde ouvert. J2 a annoncé la scène de test de la lune de sang et J1 a reçu uniquement le bandeau. Les compilations de test et de production ainsi que les 161 tests du relais passent.
- Après un voyage assisté à Oman Au, chaque joueur a grimpé le rempart nord, déployé sa paravoile et atterri en plaine d’Hyrule à son tour. J2 a retrouvé J1 au point d’arrivée. Les sauvegardes manuelles gardent `FirstTouchdown=1`, les deux scènes vues, la paravoile et le drapeau témoin. [Journal et relevés](docs/evidence/2026-12-04_paravoile-et-cinematiques_eden.log).

### 6.64 Positions et téléportation limitées à la carte chargée (2026-12-02)

- Deux journaux du Plateau montrent que le mod crée le personnage du partenaire alors que J1 est dans Ja Baij et J2 dans Oman Au. Le module interprétait leurs coordonnées relatives dans le mauvais sanctuaire. Leur distance apparente d’environ 107 m aurait aussi autorisé un placement direct si un joueur avait demandé une téléportation.
- Le protocole v6 joint à chaque matrice la carte lue dans l’état natif de BOTW 1.9.0. Les tuiles d’Hyrule ont le même repère. Les sanctuaires et les Créatures divines ont chacun leur repère. Le personnage, le rapprochement et le sauvetage consultent uniquement une pose fraîche de leur carte. Les drapeaux de progression restent partagés.
- Les 161 tests du relais ainsi que les builds de test et de production passent. Il reste à vérifier le retrait et le retour effectifs du personnage sous Eden. Les familles de messages des objets, des pouvoirs et de l’arbitrage des ennemis doivent encore être filtrées. [Journal et limites](docs/evidence/2026-12-02_positions-par-carte.log).

### 6.63 Quatrième rune et quatrième emblème à Keh Namut (2026-12-02, Eden)

- Les deux sauvegardes coop ont repris au troisième emblème. J1 avait déjà ouvert Keh Namut. J2 a reçu cette ouverture et l’a gardée en attente, puis a ouvert la porte avec sa tablette. Chacun a pris l’ascenseur et obtenu Cryonis au terminal du jeu.
- Après des déplacements assistés jusqu’aux autels, les deux joueurs ont lancé leur propre scène du moine et reçu leur quatrième emblème. Le vieil homme les a attendus à la sortie du sanctuaire. [Journal de l’essai](docs/evidence/2026-12-02_keh-namut-cryonis_eden.log).

### 6.62 Terminaux de fin d’épreuve conservés dans chaque partie (2026-12-02)

- Les 42 variantes `DgnObj_EntranceTerminalSP` utilisent la même logique d’interaction que les terminaux d’entrée ordinaires. À Joloo Nah, le signal du terminal lance `Demo008_9` et ouvre le volet. La synchronisation de l’objet pouvait retirer ce terminal du jeu destinataire.
- Le catalogue 1.9.0 retire exactement les 42 drapeaux de terminaux du groupe 2. Le module protège aussi les anciennes listes CSF1. Le drapeau d’ouverture `Open_Dungeon030` reste dans le groupe 1. L’essai des deux interactions natives à Joloo Nah reste à faire. [Contrôle du catalogue](docs/evidence/2026-12-02_terminaux-fin-epreuve.log).

### 6.61 Sauvegarde du relais à la fermeture et état complet à la reconnexion (2026-12-02)

- Deux clients TCP ont reproduit une remise à zéro de lune de sang pendant un envoi d’état paginé. L’ancien relais a renvoyé ensuite un drapeau effacé et d’anciens PV. Il relit maintenant les entrées mutables quand il prépare chaque lot, et ignore celles qui ont été effacées.
- Le lanceur demande l’arrêt par le tube privé du processus. Le relais remplace son fichier d’état avant de quitter. Un essai avec le vrai lanceur a envoyé le dernier drapeau avant la sauvegarde périodique et l’a relu sur disque après la fermeture. Le code de sortie distingue une écriture en échec. Les anciens relais peuvent encore démarrer avec ce lanceur.
- Les 159 essais du relais et la compilation du lanceur passent. La reprise en jeu à partir de ce relais reste à vérifier. [Journal des essais](docs/evidence/2026-12-02_relais-fermeture-et-rejeu.log).

### 6.60 Cinetis à Owa Daim (2026-11-30, Eden)

- J1 a pris l’ascenseur après un placement assisté derrière la porte. Son drapeau d’ouverture était encore à 0. Son jeu a extrait Cinetis au terminal intérieur, puis il a ciblé et figé la roue de la première plateforme avec la rune. Après sa récompense et sa sortie, il est revenu au terminal extérieur et a présenté sa tablette. Cinetis figure dans sa sauvegarde coop.
- J2 a atteint le terminal extérieur à pied depuis un point de départ assisté. Il a présenté sa tablette, pris l’ascenseur et obtenu Cinetis dans sa partie. Le drapeau d’ouverture reçu est resté en attente chez J1, qui n’avait toujours pas la paravoile. Après un placement près de l’autel, chacun a reçu son troisième emblème du moine. Les deux sauvegardes coop gardent la rune et la récompense après la sortie. [Journal de l’essai](docs/evidence/2026-11-30_owa-daim-cinetis_eden.log).

### 6.59 Bloc fissuré détruit par la rune des bombes à Ja Baij (2026-11-30, Eden)

- Après les deux activations indépendantes de Ja Baij, le bloc fissuré `f61b81f1` était présent dans chaque partie. J1 a sorti, posé et déclenché une bombe ronde avec les commandes du jeu. Le jeu de J2 a reproduit l’explosion de la bombe reçue et le passage est ouvert à l’écran chez les deux joueurs. Les deux ont été placés près du bloc avec l’outil d’essai.
- Chez J2, la mise à feu de la copie a réussi. Le retrait direct du bloc a répondu `REFUSE`. Les deux listes d’acteurs relèvent le bloc inactif après l’explosion. [Journal de l’essai](docs/evidence/2026-11-30_ja-baij-bloc-fissure-duo_eden.log).

### 6.58 Rune des bombes et deuxième emblème dans les deux parties (2026-11-30, Eden)

- Après Oman Au et le dialogue du vieil homme, chacun a présenté sa tablette à Ja Baij, pris l’ascenseur et activé le terminal de la rune. Le jeu a affiché les bombes ronde et cubique sur les deux profils. La sauvegarde coop de J1 garde Polaris, la rune des bombes et le premier emblème.
- Chez J2 sans paravoile, l’ouverture de Ja Baij reçue du relais est restée en attente. Lorsque J1 a reçu son deuxième emblème, l’ancien module a annoncé la destruction de sa barrière. La propre barrière de J2 était encore active, puis son jeu lui a remis son deuxième emblème. L’arrivée et le placement devant les terminaux et les moines ont été assistés. [Journal de l’essai](docs/evidence/2026-11-30_ja-baij-bombes_eden.log).

### 6.57 Barrière du moine conservée après la fin reçue d’Oman Au (2026-11-30, Eden)

- La fin d’Oman Au est gardée en attente avant la paravoile. La disparition de `DgnObj_GoalShield_A` partait pourtant par le canal des objets détruits. Chez J2, la barrière disparaissait et l’invite pour examiner le moine était absente.
- Le module exclut cette barrière du suivi des objets détruits et de leur retrait à la réception. Sur une copie de la sauvegarde coop de J2, le même relais a rejoué la fin d’Oman Au. L’essai a ensuite rejoué le message de destruction exact de l’ancienne version. La barrière est restée visible et le jeu a accepté `Demo033_0` quand J2 l’a examinée après un déplacement assisté. Le jeu a affiché la remise de son premier emblème. [Journal de l’essai](docs/evidence/2026-11-30_oman-au-barriere-du-moine_eden.log).
- Les modules de test et de production compilent. Un assemblage local `v1.0.0` a produit le ZIP, le lanceur et son manifeste. Le ZIP contient le module de production et les scripts de génération, et le lanceur conserve la version `0.99.3` puisque ses sources sont identiques. Les 153 tests du relais passent.

### 6.56 Emblème d’Oman Au et fin du sanctuaire retenue chez le partenaire (2026-11-30, Eden)

- Après le passage sous la dalle, l’outil d’essai a placé J1 près du moine. J1 a examiné le moine avec la commande du jeu, reçu son premier emblème et est ressorti devant Oman Au. L’essai a couvert la remise de l’emblème, la sortie et la synchronisation de la fin du sanctuaire.
- Le relais a transmis `Clear_Dungeon038` (`d25f1695`). J2, toujours dans Oman Au après avoir obtenu Polaris, l’a gardé en attente puisqu’il n’avait pas la paravoile. [Journal de l’essai](docs/evidence/2026-11-30_oman-au-embleme-en-attente_eden.log).

### 6.55 Polaris obtenue dans les deux parties (2026-11-30, Eden)

- Dans Oman Au, le drapeau d’objet `943da9b1` du terminal de rune a fait disparaître celui de J2 quand J1 a obtenu Polaris. Les quatre terminaux de rune du Plateau restent désormais locaux, comme les 94 terminaux d’entrée. La liste régénérée conserve tous les autres drapeaux et leurs groupes.
- J2 est reparti d’une copie de sa sauvegarde d’entrée dans Oman Au et a rejoint le même relais, avec l’ancienne liste CSF1. Le drapeau déjà présent dans l’état du relais a été ignoré. J2 a examiné le terminal et le jeu a posé `IsGet_Obj_Magnetglove` à 1. J1 avait obtenu Polaris devant son propre terminal.
- J1 a utilisé Polaris pour soulever et écarter une dalle d’Oman Au, puis est descendu dans le passage à pied. La mise en place devant la dalle a été assistée. Le stick droit de l’outil d’essai a piloté la visée et le déplacement de la dalle. [Journal de l’essai](docs/evidence/2026-11-30_oman-au-polaris-duo_eden.log).
- Compilation de production et de test réussie. La fin du sanctuaire, les trois autres runes, la paravoile et la sortie du Plateau restent à vérifier dans ce parcours.

### 6.54 Terminal d’Oman Au conservé chez chaque joueur (2026-11-30, Eden)

- Avec deux copies de test, l’ouverture d’Oman Au par J2 a relayé son drapeau d’objet `948fdfbd`. J1 l’a appliqué et le mod a retiré le terminal dans sa partie. Le drapeau d’ouverture du sanctuaire, lui, est bien resté en attente avant la paravoile.
- Les 94 drapeaux de terminal d’entrée sortent de la liste blanche. Le module les ignore aussi dans les anciennes listes CSF1. Les 12 drapeaux de progression des quatre sanctuaires du Plateau (entrée, ouverture, fin) sont toujours dans le groupe 1.
- Avec le module corrigé et l’ancienne liste, le relais a rejoué l’état de l’essai à deux. Le destinataire a pu examiner son terminal et le jeu a confirmé sa tablette. [Journal de l’essai](docs/evidence/2026-11-30_oman-au-terminal-local_eden.log).
- Versions de test et de production compilées. Les 153 essais automatiques du relais passent.

### 6.53 Point de voyage reçu pendant la consultation de la carte (2026-11-30, Eden)

- Après la paravoile, le mod affiche le relief des tours reçues pendant la consultation. Il inscrit leurs points de voyage quand la simulation reprend. Les activations arrivées dans le même échange sont conservées séparément.
- La sonde a observé que l’état de l’écran de carte persistait après fermeture. Un pas normal de l’horloge locale ou du minuteur de lune de sang signale le retour en jeu. Les sauts dus à la synchronisation de l’horloge sont écartés par la durée du pas.
- Sous Eden, le relais a rejoué les activations des Collines et des Géminés dans le même échange avec la carte ouverte. Le relief des Collines est apparu pendant la consultation. Au retour en jeu, les deux points de voyage ont été inscrits. À la réouverture de la carte, le marqueur bleu des Collines a proposé le voyage. Le destinataire l’a confirmé dans le menu et est arrivé au sommet dans la même partie. [Journal de l’essai](docs/evidence/2026-11-30_tour-partagee-carte-ouverte_eden.log).
- Compilation de test et de production réussie. Les 153 tests du relais passent.

### 6.52 Rafraîchissement de la carte après la réception d’une tour (2026-11-28, Eden)

- La réception met à jour le point de voyage et le masque des régions ouvertes. Le rendu des tuiles possède son propre état. Le mod demande au rendu de recalculer les secteurs concernés sur son prochain passage. Les 15 tours empruntent ce chemin après leur activation.
- À la tour de la Plaine, un rejeu du drapeau d’activation native par le relais a découvert le point de voyage chez le destinataire avant l’ouverture de la carte. Le relief est apparu sur la mini-carte et sur la carte. Le marqueur bleu a proposé le voyage, et le jeu a fait arriver le destinataire au sommet dans la même partie.
- Deux activations reçues dans le même échange alimentent la même mise à jour. Le relief du secteur 15 est apparu sur la carte ouverte. Son marqueur est resté orange après réouverture.
- Le même destinataire au sommet de la Plaine a ensuite reçu le secteur 15 dans un relais vierge, avant sa première ouverture de la carte. Le marqueur bleu « Ridgeland Tower » a proposé le voyage. Le jeu a fait arriver le destinataire au sommet des Collines sans rechargement de sauvegarde. Un autre essai a ouvert puis fermé la carte avant la réception. À la réouverture, le point de voyage des Collines était également bleu. L’écart entre les essais dépend de l’état de la carte au moment de la réception. [Journaux des essais](docs/evidence/2026-11-28_tour-plaine-apres-paravoile_eden.log).

### 6.51 Première tour du Plateau partagée avant la paravoile (2026-11-28, Eden)

- Le jeu destinataire attend d’avoir obtenu la tablette et joué la scène de sortie du Sanctuaire de la Renaissance. Il applique la fin du terminal, la carte et le point de voyage du Plateau. Les drapeaux de fin des sanctuaires restent en attente jusqu’à l’obtention locale de la paravoile.
- Sous Eden, J1 a activé le socle dans le jeu. À environ 480 m, J2 a reçu la tour. Sa première ouverture de la carte a montré le relief et le marqueur bleu du Plateau. Sa sauvegarde automatique conserve l’activation et le point de voyage. Arrivé au pied de la tour, J2 a vu l’arrivée du vieil homme et a engagé le dialogue.
- La sauvegarde de J2 a repris après un redémarrage. Le relais a rejoué la fin d’Oman Au depuis une sauvegarde avancée et le jeu destinataire l’a mise en attente. Le vieil homme a lancé sa quête dans la partie destinataire, avec `FindDungeon_Activated` passé à 1.
- La réception avec la carte déjà ouverte, les quatre runes et la remise de la paravoile restent à vérifier. [Journaux de l’essai](docs/evidence/2026-11-28_premiere-tour-partagee_eden.log).

### 6.50 Point de voyage d’une tour reçue après la paravoile (2026-11-28, Eden)

- La liste de partage contient les 15 activations `MapTower_NN`. À la tour de la Plaine, l’activation de J1 est arrivée chez J2, à environ 790 m. J2 a conservé `MapTower_06 = 1` après sauvegarde et rechargement. Le relief est alors devenu visible, mais le marqueur de voyage était absent. Le point `StartPos_Tower06` porte un autre drapeau de carte, l’entier sauvegardé `Location_MapTower06`, qui valait 1 chez J1 et 0 chez J2.
- À la réception d’une activation, le plugin pose le compteur de découverte correspondant à 1 s’il est à 0, par la méthode native `TriggerParam::setS32`. Les 15 associations ont été vérifiées dans les données de placement. Une sauvegarde qui a déjà reçu la carte récupère aussi le compteur quand le relais renvoie l’état. La garde de la paravoile s’applique aux deux valeurs.
- Sous Eden avec le correctif, J2 voit le marqueur encore orange après réception dans une partie ouverte, avec le relief toujours masqué. Après rechargement de son ancienne sauvegarde, le compteur manquant est rétabli. J2 voit l’icône bleue, utilise le voyage rapide du jeu et arrive au sommet. L’activation et la découverte sont conservées dans sa sauvegarde après l’arrivée. Le rafraîchissement immédiat du relief et du statut du marqueur reste à corriger. [Journaux des essais](docs/evidence/2026-11-28_tour-plaine-apres-paravoile_eden.log).
- Un nouvel essai a rejoué l’activation de la Plaine par le relais après la fermeture de la carte. Même après actualisation du masque local des tours et nouvelle ouverture de la carte, le relief est masqué et le marqueur reste orange. Le résultat est identique après un rechargement d’une sauvegarde antérieure à cette activation, suivi d’un nouvel envoi du relais. [Suivi du rafraîchissement sur Trello](https://trello.com/c/1hI8rQcX).

### 6.49 Première tour du Plateau et progression reçue avant la paravoile (2026-11-28, Eden)

- Les deux nouvelles parties de 6.48 ont repris depuis leur sauvegarde coop après relance des instances et du relais. Les deux joueurs étaient présents dans la session dès la sortie du Sanctuaire de la Renaissance.
- L’outil d’essai a placé chaque joueur près de la tour, sans modifier la progression. J1 a interagi avec son socle. Sa tour est montée et le jeu a extrait la carte régionale. J2 est resté à sa position à environ 490 m de là. Il a reçu `MapTower_07`, que le mod a mis en attente faute de paravoile. Sa carte était encore vierge et son socle affichait toujours le symbole orange.
- J2 a ensuite examiné son propre socle. Son jeu a accepté `Demo004_0`, levé la tour et extrait la carte. Le drapeau `MapTower_07` est passé à 1 pendant cette montée. Les sauvegardes manuelles des deux joueurs conservent la tour active et la fin de la quête. Le trajet complet à pied et la remise native de la paravoile restent à valider, avec l’application des drapeaux encore en attente. Les 153 tests du relais passent. [Journaux des essais](docs/evidence/2026-11-28_premiere-tour-plateau_eden.log).

### 6.48 Ouverture de deux nouvelles parties sur le Plateau (2026-11-28, Eden)

- Deux profils vierges ont démarré en mode normal sur le même PC. Le relais a envoyé zéro drapeau aux deux jeux. Le réveil de Link (`Demo102_0`) s’est déroulé dans chaque partie.
- Les deux joueurs ont pris chacun leur tablette à leur socle. Le message d’obtention est apparu dans les deux fenêtres. Ils ont franchi la première porte, puis utilisé leur tablette au deuxième socle (`Demo701_0`) et franchi la porte ouverte. Les interactions et déplacements sont passés par les commandes du jeu.
- Les deux joueurs ont grimpé la paroi et joué leur cinématique d'arrivée au Plateau (`Demo103_0`). Les deux sauvegardes coop gardent les drapeaux de prise de la tablette, d'ouverture de la première porte et de lecture de la cinématique. Les runes et la paravoile restent à obtenir lors de cet essai. [Journaux des essais](docs/evidence/2026-11-28_ouverture-plateau_eden.log).

### 6.47 Mécanisme à demi-tour d'Akh Va'quot (035, 2026-11-28, Eden)

- Deux coups rapprochés ont fait passer le cristal au pivot (`0a13e455`) sur On puis Off pendant un seul demi-tour. Au rechargement de J1, son générateur était revenu à `(-26, 4.5, 48)` alors que celui de J2 était resté à `(-26, 11.5, 48)`.
- Le mod détecte le mouvement réel dans le plan YZ à partir du générateur `c4ca2bdb`, à 3,5 m du pivot. Il transmet l’orientation visée dès que le générateur bouge et fait rejouer une bascule au partenaire si nécessaire. Un changement de couleur pendant la rotation ne change pas l’orientation annoncée. Le format `SWAI` reste le même.
- Les deux coups réels de J1 produisent une seule orientation versionnée. Après rechargement, les deux jeux ont retrouvé la même position du générateur. Une bascule assistée chez J2 l'a ramené à sa position de départ dans les deux jeux. La compilation de production et les 153 tests du relais passent. [Journaux des essais](docs/evidence/2026-11-28_akh-vaquot-demi-tour_eden.log).

### 6.46 Bascule du mécanisme de Rota Ooh (027, 2026-11-28, Eden)

- Le cristal `3e31bdf5` pilote un `DungeonRotateTagShuttle` à deux positions. Deux parties ont vérifié le partage de la bascule. J1 l’a activé par le pilote de test. Son cristal est passé de `(24, 12, 8)` à `(24, 18, 2)`, puis celui de J2 a pris la même position. J1 a rechargé le sanctuaire et retrouvé la position active.
- J2 a ensuite désactivé le cristal via le pilote de test. Les deux cristaux sont revenus au point de départ. Le déclenchement à l’arme et le trajet de la sphère restent à vérifier. [Journaux des essais](docs/evidence/2026-11-28_rota-ooh_eden.log).

### 6.45 Orientation des deux cubes de Rucco Maag (016, 2026-11-28, Eden)

- Une attaque sautée de J1 a basculé deux cristaux. Les deux cristaux sont devenus actifs des deux côtés, mais le jeu de J1 a tourné autour de Y et celui de J2 autour de X. La pompe et le panneau de commande ont fini dans des positions différentes.
- Le mod déduit l’orientation des cubes des positions des trois cristaux. Il annonce une orientation commune dans la version du message `SWAI`. Le partenaire rejoue le chemin le plus court avec les actions On/Off natives. Les deux clients rappellent la dernière version connue. Les 576 trajets entre les 24 orientations ont été vérifiés dans le modèle et prennent au plus quatre quarts de tour.
- Les attaques à l’arme de J1 et J2 ont tourné les cubes autour de Y puis de X. J1 a rechargé le sanctuaire et rejoué les deux tours. Les trois cristaux et la pompe sont revenus aux mêmes positions que chez J2. Une sonde réseau distincte a vérifié le tour autour de Z dans les deux jeux. L’ouverture de la grille par les cinq flammes reste à vérifier. [Journaux des essais](docs/evidence/2026-11-28_rucco-maag_eden.log).

### 6.44 Progression d’un sanctuaire et relance du relais (2026-11-28, Eden)

- J1 a terminé le dialogue avec le moine d’Akh Va’quot. Les deux joueurs ont obtenu un emblème. Après l’arrêt et le redémarrage du relais avec son fichier d’état, les deux jeux restés ouverts se sont reconnectés et ont retrouvé leur partenaire. J2 a gardé son emblème sans autre attribution.
- Le test de sauvegarde manuelle a révélé que le jeu de J2 lisait le drapeau `Clear_Dungeon035` à 1 en jeu, puis l’écrivait à 0 sur disque. Au chargement, le drapeau renvoyé par le relais entraînait une seconde attribution. Le mod passe désormais par `TriggerParam::setBool` pour enregistrer les modifications dans les deux tampons du jeu (point d’entrée `main+0x1138814` confirmé sur BOTW 1.9.0). [Référence de la décompilation](https://github.com/zeldaret/botw/blob/master/src/KingSystem/GameData/gdtTriggerParam.cpp).
- Une autre copie de test, où le sanctuaire était à 0, a rejoint le relais relancé et a reçu l’emblème depuis sa mémoire. La sauvegarde manuelle contient le drapeau à 1 et un emblème. Le rechargement suivi d’une resynchronisation n’a provoqué aucune seconde attribution. Compilation de production réussie et 153 essais du relais réussis. [Journaux et valeurs relues](docs/evidence/2026-11-28_reconnexion-relais_eden.log).

### 6.43 Rotation des éoliennes d'Akh Va'quot après rechargement (035, 2026-11-28, Eden)

- Après deux frappes, le cristal `c24906d5` était éteint dans les deux jeux. J1 a rechargé le sanctuaire et son cristal est revenu en `(10, 1, 4)`, tandis que celui de J2 est resté en `(10, 1, 0)`.
- Les six cristaux liés à `DungeonRotateTagInOrder` par quarts de tour ont chacun leur pivot et leur position de départ, relevés dans la carte du 035. Ils utilisent la restauration d'orientation de Monya Toma. La table des sept pivots et sens de rotation a été vérifiée contre les cartes de BOTW 1.9.0.
- Après recompilation, J1 puis J2 ont frappé `c24906d5`. Cinq autres frappes de J2 ont fait pivoter les autres éoliennes chez J1. J1 a rechargé le sanctuaire pendant que J2 y restait et a retrouvé les six orientations, vérifiées par la position de chaque cristal dans les deux jeux. [Journaux des essais](docs/evidence/2026-11-28_akh-vaquot_eden.log).

### 6.42 Rotation de Monya Toma après rechargement (011, 2026-11-28, Eden)

- Le cristal `SwitchTilt` (`5a502b88`) commande la rotation de la plateforme par quarts de tour. Deux frappes ramènent le cristal à Off et font pivoter la plateforme de 180°. Avec le partage On/Off seul, après rechargement J1 retrouvait la position de départ alors que J2 gardait les deux quarts de tour.
- À Monya Toma, les deux bits bas du compteur de version `SWAI` indiquent désormais le quart de tour. Le récepteur relève la position du cristal et rejoue les bascules requises dans le jeu. Il espace les bascules pour laisser passer l'animation et la cinématique du premier tour.
- Deux frappes à l'arme, une par joueur, ont fait tourner la plateforme dans les deux parties. J1 a ensuite rechargé le sanctuaire pendant que J2 y restait. Son jeu a rejoué les deux quarts de tour, puis le cristal et la base de la glissière ont retrouvé les positions de J2. [Journaux des essais](docs/evidence/2026-11-28_monya-toma_eden.log).
- J2 a déclenché le troisième quart de tour pendant que J1 était dans un autre sanctuaire. Après son retour, J1 a retrouvé le troisième quart de tour, puis sa frappe suivante a ramené les deux plateformes à leur orientation de départ.

### 6.41 Cibles des canons de Bareeda Naag (008, 2026-11-28, Eden)

- Le premier canon se trouve à environ 88 m de sa cible `DgnObj_SwitchTarget_A` (`c0690a3c`). Le relevé à 60 m écartait la cible quand le joueur tirait depuis la plateforme. Le rayon des cibles passe à 120 m.
- Le jeu fait disparaître le boulet `DgnObj_AncientBall_02` pendant le tir et peut le replacer pour le tir suivant. Le module de destruction ignore ce type à l'émission et à la réception. Les deux boulets de ce type relevés dans les cartes des sanctuaires appartiennent aux canons du 008.
- Deux parties de BOTW 1.9.0 sous Eden. J1 a chargé le canon ouest avec la vraie bombe ronde. Le premier tir a lancé `Dungeon008_2_check` chez les deux joueurs. Un tir suivant a touché la cible. J1 a envoyé `SWAI`, puis J2 a appliqué l'état et lancé `Dungeon008_1_check` à son tour.
- Au canon est, J2 a déclenché la bombe. La copie de la bombe a lancé le boulet qui a atteint la cible mobile `e6ddec2f` chez J1. J1 a envoyé `SWAI`, puis J2 a appliqué l'état et lancé `Dungeon008_3_check`. Les deux grilles sont montées de 5 m dans les deux parties. [Extraits des journaux](docs/evidence/2026-11-28_canon008_eden.log).

### 6.40 Cryonis en jeu et piliers chargés à l'origine (2026-11-28, Eden)

- À l'entrée de Keh Namut (065), le jeu précharge des `Obj_IceMakerBlock` en sommeil (`BaseProc::State::Sleep`, état 2) à l'origine. Le module annonçait ces acteurs avant toute utilisation de la rune. Cela créait des copies dont une restait à l'origine après la destruction du vrai pilier.
- Le relevé local attend maintenant l'état actif (`BaseProc::State::Calc`, état 1). Dans l'essai suivant, aucun pilier n'est annoncé à l'entrée. La première annonce de chaque joueur correspond à la position visée dans l'eau.
- Chaque joueur a créé puis brisé un pilier avec Cryonis. Le partenaire a vu le pilier apparaître et disparaître dans les deux sens. J2 a commencé à grimper sur la copie de J1 et est retombé quand J1 a brisé l'original.
- [Journaux des deux essais](docs/evidence/2026-11-28_cryonis-natif_eden.log) et [captures des copies créées puis retirées, J2 en haut et J1 en bas](docs/evidence/2026-11-28_cryonis-natif-deux-sens_eden.jpg).

### 6.39 Éclairs d'Urbosa déclenchés par une attaque chargée (2026-11-28, Eden)

- Deux instances de BOTW 1.9.0 en monde ouvert, près du sanctuaire 073. Chaque joueur dispose de la Colère d'Urbosa et équipe une hache de bûcheron dans son inventaire. Sur le terrain, un appui sur Y sort l'arme. Le joueur maintient ensuite Y un peu plus de quatre secondes et relâche après le signal de charge.
- Dans les deux sens, le jeu crée localement `Kago_Ready` et `Kago_Range`, puis `Kago_Lightning`. Le jeu du partenaire journalise la création de `Kago_Lightning` sur son Link distant. Les éclairs sont visibles sur l'écran du joueur qui observe dans chacun des deux essais. L'outil pilote uniquement la manette pour cette attaque.
- [Journaux des deux attaques](docs/evidence/2026-11-28_urbosa-attaque-chargee_eden.log) et [captures côté partenaire, J1 à gauche et J2 à droite](docs/evidence/2026-11-28_urbosa-eclairs-deux-sens_eden.jpg).

### 6.38 Bouclier de Daruk et activation de Revali en jeu (2026-11-27, Eden)

- Le jeu crée `Kago_ShieldCount_01`, `Kago_ShieldCount_02` ou `Kago_ShieldCount_03` à la garde selon les charges restantes. Le module rejoue la particule sur le Link du partenaire et appelle la routine ELink de retrait au relâchement. L'état affiché expire si le partenaire cesse de l'annoncer.
- Dans les copies de sauvegarde utilisées pour le test, les objets clés des Prodiges ont été ajoutés à l'inventaire. Le bouclier à trois charges est apparu chez l'autre joueur en maintenant ZL et a disparu en le relâchant, dans les deux sens. Le tourbillon de Revali a été déclenché en maintenant X au sol et le Link partenaire a rejoué la particule.
- Preuves : [journaux de l'activation en jeu](docs/evidence/2026-11-27_daruk-revali_eden.log), [captures de la garde à gauche et du relâchement à droite, J1 en haut et J2 en bas](docs/evidence/2026-11-27_daruk_garde-et-relache_eden.jpg).

### 6.37 Grille de la roue à eau de Shimo'Itose (026, 2026-11-27, Eden)

- La roue `SwitchWaterWheel_A` (`e5669ff2`) commande `SwitchTimeLag` (`f601fd6f`), qui envoie son état On/Off à la grille `b698b585`.
- Deux copies d'Eden ont reproduit l'écart en posant la boule `RockRollA` (`4cf8aabe`) à l'aide d'une sonde de test. Le jeu déclenche ensuite la roue et la minuterie. Avant la correction, la grille ne montait que chez le joueur qui avait posé la boule.
- Le module lit la minuterie locale et transmet son état avec `SWAI`. Le récepteur appelle `Ai::changeChild` pour appliquer On et Off. Le mode On distant expire en l'absence de rappel, notamment si le partenaire quitte la partie. `switch_ai=0` désactive cette synchronisation.
- Dans les deux sens, le jeu du partenaire a ouvert la grille de y=10 à y=15, puis l'a refermée à y=10, sans déplacement de sa roue lors de l'ouverture. [Extraits des journaux](docs/evidence/2026-11-27_roue026_eden.log).

### 6.36 Effets visuels de Revali et d'Urbosa (2026-11-27, Eden)

- Le crochet ELink relève `Kago_Wind` et `Kago_Lightning` lorsque l'émetteur du Link local crée la particule. Le relais transmet `KAGO` à l'autre joueur. Il rejoue la particule sur son acteur `CoopPlayer` et ses variantes. `build_puppet.py` reprend les utilisateurs ELink et XLink de Link dans ActorLink et ActorInfo.
- Deux instances d'Eden ont créé les particules sur le Link distant dans les deux sens avec la commande `championfx` de l'outil de test. Les éclairs d'Urbosa sont visibles chez J1 sur la capture. L'activation normale de Revali et celle d'Urbosa ont ensuite été vérifiées (6.38 et 6.39).
- Le test de `Kago_Shield` a trouvé une table d'effets chargée sur `CoopPlayer` sans obtenir de particule. L'effet `Kago_ShieldCount_03` a ensuite permis de partager la garde (6.38). La Grâce de Mipha reste individuelle.
- Preuves : [extraits des journaux](docs/evidence/2026-11-27_prodiges_eden.log), [éclairs d'Urbosa chez J1](docs/evidence/2026-11-27_urbosa_eden_j1.png).

### 6.35 Cristaux et minuteries partagés (2026-11-27, Eden)

- Le module `switch_ai` lit les actions `On` et `Off` des interrupteurs à cristal, des cibles, des leviers d'inclinaison et des minuteries suivis. À réception de `SWAI`, il utilise `Ai::changeChild` pour faire réagir les objets liés. `switch_ai=0` coupe ce partage.
- Chaque changement porte une version. À compteur égal, le joueur de plus petit numéro l'emporte. Un rappel conserve la version d'origine et une transition reçue ne repart pas en écho. Seul le joueur présent de plus petit numéro annonce les minuteries `SwitchTimer` qui basculent d'elles-mêmes. À son rechargement, un cristal retrouve le dernier état versionné.
- **Shi'Jito (036), `reprise_swai`** : J1 frappe réellement `SwitchHit 07743da2`. Le cristal de J2 passe de l'orange au bleu et le bloc lié `5585d6c5` monte de 3 m. J2 frappe ensuite le cristal et le bloc redescend chez les deux. J2 revenu dans le sanctuaire reçoit v3, puis un second rechargement restaure v3 localement.
- **Shoda'Sah (061), `ca4`** : J1 annonce les bascules du `SwitchTimer 84be65cb`. J2 en applique plusieurs sans les réannoncer. Le test `ca5` montre aussi les bascules v1, v2, v3 du cristal avec le bouton d'essai. Les cibles de tir et les leviers d'inclinaison restent à tester en jeu.
- **Option désactivée**, `reprise_026_probe` : le cristal frappé par J1 devient bleu et son annonce atteint le relais. Chez J2, avec `switch_ai=0`, le cristal reste orange.
- Preuves : [extraits des journaux](docs/evidence/2026-11-27_cristal-et-minuteries_swai.log), [cristal éteint chez J2](docs/evidence/2026-11-27_cristal036_j2_eteint.png), [cristal allumé chez J2](docs/evidence/2026-11-27_cristal036_j2_allume.png), [cristal éteint chez J1 après la frappe de J2](docs/evidence/2026-11-27_cristal036_j1_retour.png).

### 6.34 Clubs gyroscopiques du sanctuaire 013 (2026-11-25, Eden) - [V] journaux

- Les deux tags `DungeonRotateTagGyroPutter` du sanctuaire 013 ont les HashId `9d564261` et `a92836e0`. Leur paquet utilise `DungeonRotateTagGyro.baiprog` et son action `DungeonRotateGyro`. Les deux tags sont désormais suivis par le module existant sans modifier le message `GYRO`.
- À deux instances Eden dans l'essai `putter2511`, J1 fait osciller successivement les deux clubs avec `COOP_TEST_GYRO`. J2 reçoit et applique des rotations non nulles pour chacun. Après rechargement du sanctuaire chez J2, le rappel de J1 transmet encore la dernière rotation du premier club.
- Le terminal tenu à la manette et le trajet de la balle chez les deux joueurs restent à vérifier. Le journal est dans `docs/evidence/2026-11-25_gyro-putter-sanctuaire-013_putter2511.log`.

### 6.33 Flamme bleue et extinction des torches (2026-11-25, Eden) - [V] journaux

- `SwitchCandlestickAncient` utilise bien la classe `SwitchTorch` et les mêmes quatre actions dans `SwitchTorchSave.baiprog`. Sa forme `ChemFuel` emploie le matériau `wood_bluefire`.
- Dans BOTW 1.9.0, `SwitchTorch` appelle la virtuelle de l'acteur au déplacement `0x308` de sa vtable pour obtenir la forme chimique. À `main+0xa89134`, le jeu appelle `main+0x10f1ab4` avec la couleur tirée du bit 21 des propriétés du matériau. À `main+0xa890d4`, il appelle `main+0x10f1f44` pour éteindre cette forme. Le mod réutilise ces chemins pour les torches ordinaires et bleues. Les projectiles de feu restent traités par le module de la section 6.24.
- `TRCH` reste le message d'allumage et `TROF` porte le HashId de la torche éteinte. Le destinataire applique la transition lorsque l'acteur est prêt. Il écarte l'écho et garde la demande la plus récente si les deux états arrivent avant son traitement. Le relais passe 146 essais sur 146.
- Dans le sanctuaire 028, l'essai `torchebleue2511` montre l'allumage et l'extinction de `bc10199a` dans les deux sens. L'essai utilise `COOP_TEST_TORCH` pour déclencher l'allumage local et observe ensuite la réaction du jeu.
- Dans le premier essai du sanctuaire 016, la boule de feu de la section 6.29 allumait `a95b6fc8`, mais un rallumage pouvait suivre une extinction rapprochée. La torche murale `30523e72` est restée éteinte après trois tentatives par projectile. L'allumage transmis passe désormais par la chimie de la torche, comme pour la flamme bleue.
- Avec la méthode finale, `torchenative2511` confirme que `30523e72` s'allume à distance dans les deux jeux et revient à l'état éteint. Pour `a95b6fc8`, J2 reçoit l'allumage de J1, l'éteint et J1 applique l'extinction. Le jeu peut encore la rallumer chez J2 après coup. Ce nouvel allumage est transmis à J1 comme une transition distincte.
- Le transport de la flamme par une torche tenue et le rattrapage d'une extinction après une arrivée tardive restent à vérifier. `SwitchCandlestickAncientOn`, la source de flamme bleue du sanctuaire 028, reste gérée par le jeu.
- Les extraits des journaux sont dans `docs/evidence/2026-11-25_torches-bleues-et-extinction_torchebleue2511.log`.

### 6.32 Interrupteur déjà enfoncé au premier relevé (2026-11-25, Eden) - [V] journaux

- Dans BOTW 1.9.0, `SwitchStepSliderConstraint` a sa fabrique à `main+0xb5d478`, son constructeur à `main+0x7672cc` et sa vtable à `main+0x1c31470`. La transition `main+0x767b38` efface l'octet d'appui à `+0xe0` au relâchement et le met à 1 à l'activation.
- Pour `SwitchStep`, le mod lit cet état après vérification de la vtable et de l'acteur associé. La mesure de hauteur sert toujours à placer le bouton pour le partenaire. Elle sert aussi à détecter l'appui lorsque l'IA est indisponible et pour les autres variantes.
- Dans l'essai `swloadfirst2511` à deux instances Eden, le banc d'essai de J1 diffère le premier relevé jusqu'à ce que Link enfonce le bouton `da4bb06f` du sanctuaire 004. J1 annonce l'appui avec un état jeu à 1 alors que la hauteur de repos est encore inconnue. J2 enfonce son interrupteur à la réception. Quand Link se retire, J1 annonce la fin de l'appui et J2 relâche son bouton.
- Le premier relevé enfoncé est reproduit en jeu par le banc d'essai. Le chargement d'une sauvegarde où une caisse maintient déjà le bouton enfoncé et les variantes `SwitchStepOnce` restent à vérifier.
- Le plugin compile avec et sans options de test. Le relais passe 144 essais sur 144. Preuve dans `docs/evidence/2026-11-25_interrupteur-premier-releve_swloadfirst2511.log`.

### 6.31 Labyrinthes gyroscopiques partagés, rattrapage des torches (2026-11-24, essais `gy1` à `gy3`, `tc6`, Eden) - [V] journaux et mesure

- **Constat** : le plateau d'un sanctuaire à inclinaison ne bougeait que chez celui qui tenait le terminal. Les plateaux concernés : acteur `DungeonRotateTagGyro`, terminal `SwitchGyroTilt`, sanctuaires 015, 030, 039, 048 (le 013 a un `DungeonRotateTagGyroPutter`, non traité).
- **Analyse** (Codex en lecture seule, rapport relu ; adresses revérifiées ici) :
  - action `DungeonRotateGyro` : fabrique main+0x1caf520, constructeur main+0x634144, table main+0x1be50a8, `calc_` main+0x634490 (emplacement 31). C'est l'enfant « 回転 » de l'IA `DungeonRotateTag`, choisi seulement quand le terminal est tenu ;
  - `+0x74` : rotation du plateau, Matrix33f par lignes ;
  - application dans `calc_` : `E = [R | p − R·p]` (p = translation de l'acteur, +0x3dc/+0x3ec/+0x3fc), puis main+0x130bd60(gestionnaire, &groupe, &E, priorité) ;
    - gestionnaire = `(*(*(main+0x1d66ab0)))+0x158` ;
    - groupe = `*(acteur+0x5a8)`, priorité = `*(int*)*(action+0x30)` (`enter_`, main+0x6342a4..0x6342b4) ;
  - main+0x130bd60 cherche le groupe dans la liste du gestionnaire, sous verrou (main+0x130bbf0), puis appelle `setExtraTransform` (main+0x130d19c).
- **`gyro.cpp`** (relevé toutes les 2 images ; adresses lues juste après le relevé) :
  - envoi : si l'action gyroscopique est l'enfant courant chez nous, la rotation part dès qu'elle change (`GYRO <HashId> <9 nombres>`), et au moins une fois par seconde. Au lâcher, la position finale part une dernière fois ;
  - réception : si notre terminal n'est pas tenu, la rotation reçue est posée par `ApplyGyroRotation`, qui reproduit le calcul du jeu et appelle sa fonction. Elle est aussi rangée en `+0x74` ;
  - relais : `GYRO` (« x » + 9 « f »), 144/144 ; réglage `gyro=0`.
- [V] **`gy1`, `gy2`** (sanctuaire 015, outil `-DCOOP_TEST_GYRO` : chez J1, le plateau le plus proche oscille de ±12° autour de X ; la rotation est posée chez J1 et envoyée) :
  - chez J2, `plateau ae4a8359 incline comme chez le partenaire`, sans refus ;
  - J2 posé sur le plateau, hors du pivot : sa position, relevée toutes les 0,6 s, va et vient (z de -33,4 à -30,5, hauteur de 13,68 à 14,04) au rythme de l'oscillation. Avant le lancement, elle restait fixe. Le plateau bouge donc vraiment chez J2, avec sa physique (Link glisse) ;
  - images de J2 sur le plateau : l'escalier fixe se décale d'une image à l'autre.
- **Relectures Codex** : deux passes, trois P2 retenues :
  - passe 1 : un partenaire arrivé après le lâcher ne recevait jamais la position. Celui qui a tenu le terminal en dernier la renvoie maintenant toutes les 5 s ;
  - passe 1 : une rotation reçue pendant que nous tenons le terminal était posée au lâcher. Elle est maintenant jetée ;
  - passe 2 : deux joueurs tenant le même plateau en même temps pouvaient finir différents. Le plus petit numéro de joueur l'emporte maintenant des deux côtés (correction non relue : les deux passes autorisées sont faites).
- [V] **`gy3`** (arrivée tardive) : J1 fait osciller puis arrête (-11,4°) avant que J2 entre. Chez J2, `incline comme chez le partenaire [1.000 0.000 0.000 / 0.000 0.980 0.198]`, soit -11,4°, par le rappel des 5 s.
- **Torches, rattrapage** (`torches.cpp`, même jour) : les torches allumées par le joueur local, et toujours allumées, sont réannoncées toutes les 5 s. Une torche allumée pour l'autre ne l'est jamais : sinon, une torche à minuterie éteinte chez l'un serait rallumée sans fin par l'autre. [V] **`tc6`** : J1 allume deux torches du sanctuaire 016 avant l'arrivée de J2 ; environ une minute plus tard, J2 entre, reçoit le rappel et les allume.
- **Non vérifié** :
  - un vrai terminal tenu à la manette (capteur de mouvement : non disponible avec l'outil de pilotage) ;
  - la boule du labyrinthe chez les deux ;
  - les plateaux `DungeonRotateTagGyroPutter` (sanctuaire 013) ;
  - l'arbitrage à deux.
- Preuves : `docs/evidence/2026-11-24_gyro_gy1-gy2.log`, `…_gyro-arrivee-tardive_gy3.log`, `…_torche-arrivee-tardive_tc6.log` ; images `…_gyro_gy2_J2_a.png`, `…_b.png`.

### 6.26 État des autres pouvoirs (2026-11-24)

- **Runes de la tablette** :
  - **bombes** : partagées (6.22) ;
  - **Cryonis** : piliers partagés (6.25) ;
  - **Magnétisme et Stasis** : l'objet déplacé ou lancé est un objet mobile, donc sa position est partagée par 6.23, à moins de 40 m. Le rayon du magnétisme, la chaîne de Stasis et la flèche de force ne se voient pas chez l'autre (non essayé) ;
  - **appareil photo, capteur** : propres à chacun.
- **Pouvoirs des Prodiges** :
  - obtenus par les deux (récompense partagée, 6.18 et 6.19) ;
  - **Rafale de Revali** : chez l'autre, on voit Link monter (sa position est partagée), sans le tourbillon ;
  - **Fureur d'Urbosa** : les ennemis touchés perdent leur vie chez les deux (vie partagée), sans les éclairs chez l'autre ;
  - **Protection de Daruk** : le bouclier ne se voit pas chez l'autre ;
  - **Grâce de Mipha** : propre à chacun (elle relève le joueur qui l'a).

### 6.17 Fléau des Créatures divines chez les deux joueurs : compteur de terminaux partagé (2026-11-23, essai `md5`, Eden) - [V] image et journaux

- **Données** (GameData de `Pack/Bootup.pack`, `s32_data_0.bgdata`, script scratchpad `counter_init.py`) : `Counter_TerminalWind` (978537d6), `Counter_TerminalWater` (ce303243), `Counter_TerminalFire` (ee506ae7), `Counter_TerminalElectric` (4c2dfe7e) valent 5 au départ, et `Counter_TerminalFinalTrial` (d25c5e0d) 4. Minimum 0, sauvegardés, jamais remis à zéro (`ResetType` 0). Le jeu les fait descendre de 1 par terminal activé (`Demo044_0`, `RemainsTerminalMainFlow` : `Demo_IncreaseGameDataInt -1` selon la carte), et pose `Access_AllTerminal*` à 0.
- **Première version** (essayée en `md5`) : chacun gardait le plus petit des deux compteurs, échangés par un nouveau message `TCNT`.
- **Relectures de la première version** :
  - Codex, 2 remarques P2, retenues : un terminal activé par l'autre reste orange et peut être compté deux fois ; et le dictionnaire du relais n'était pas borné.
  - Gemini, 6 remarques. Retenues : deux terminaux activés en même temps chez les deux n'en comptaient qu'un (P1, Créature bloquée) ; une adresse gardée après un rechargement (P1). Sans objet avec la version finale : les deux remarques P2 sur le relais et la remarque P3 sur la reconnexion. Rejetée : l'écriture directe en mémoire (P3), déjà la méthode du compteur de jours, vérifiée en jeu (le compteur écrit a bien été lu par l'événement en `md5`).
- **Version finale** (`flags.cpp`, `SyncTerminalCounters`) : le compteur est **dérivé des drapeaux des terminaux**, déjà partagés (groupe 2). Compteur = 5 − nombre de terminaux de la Créature activés. Pas de message réseau ; le relais est inchangé.
  - Terminaux comptés (script scratchpad `terminal_flags.py`) : les `FldObj_Terminal_A_01` posés sur un `DgnObj_RemainsTerminalBody_A` de la carte `Remains<X>_Static`, 5 par Créature. Ceux de Medoh sont les 5 de `md1`. Le terminal de l'entrée ne compte pas ; celui de Ruta est `f29845a5`, essayé en `tm1`/`tm2`.
  - Correction seulement si l'écart dure 30 s. L'attente repart de zéro dès que le compteur ou le nombre de terminaux activés change (relecture Codex, seconde passe, retenue) : le jeu, quand il active lui-même un terminal, pose le drapeau et baisse le compteur à quelques secondes d'intervalle.
  - Quand le compteur passe à 0, `Access_AllTerminal*` est posé localement, sans envoi. L'adresse du compteur n'est reprise que si elle est encore à sa place dans le tableau actif.
  - L'Ultime épreuve (`Counter_TerminalFinalTrial`) n'est pas traitée.
- [V] `md6` (version finale, avant la dernière correction de l'attente) :
  - J1 pose avec l'outil les 5 drapeaux des terminaux de Ruta : chez J1, `terminaux restants ce303243 : 5 -> 0 (5 terminaux actives), tous actives` ;
  - chez J2, les 5 drapeaux reçus par le partage habituel, puis le même `5 -> 0` ;
  - chez J2, le compteur de Medoh, resté à 5 dans sa sauvegarde, est corrigé à 0 (5 terminaux activés).
  - La toute dernière correction (relance de l'attente) est vue en jeu dans `md7` (6.18) : compteur de Medoh de J2 corrigé, `5 -> 0`.
- [V] `md5` (première version ; sauvegardes où J1 a activé les 5 terminaux de Medoh en `md1`, J2 aucun) :
  - à l'entrée en jeu, J1 `terminaux restants 978537d6 : 0 (annonce)`, J2 `978537d6 : 5 -> 0 (recu de l'autre joueur), tous actives` (message `TCNT` de la première version) ;
  - J2 demande l'événement de l'unite centrale (outil `demo`) : son jeu pose `Appear_PGanonAgain` et `Appear_PGanonWind`, et la cinématique d'arrivée du Fléau commence. Chez J1, l'événement de J2 rejoué lance aussi le combat (titre « Windblight Ganon » à l'image, `2026-11-23_fleau-du-vent-chez-les-deux_md5.png`) ;
  - le Fléau `Enemy_SiteBoss_Bow` a005bd2a existe chez les deux, vie 800/800 ; le serveur donne la main au plus proche, l'autre suit sa copie ;
  - tué chez J1 (`weaken 80 0`) : `800 -> 0 ... annonce`, et **les deux jeux** lancent `Demo712_0 / Die` et posent le même drapeau 17f40979.
- **Non vérifié** :
  - la suite (dialogue du Prodige, unite centrale relancée, `Clear_RemainsWind`) ;
  - un vrai combat à l'arc ;
  - les trois autres Créatures et l'Ultime épreuve ;
  - le lancement de l'unite centrale par A : il n'a pas réagi dans ces sauvegardes (6.16), d'où l'outil `demo`.
- Un terminal activé par l'autre reste orange chez soi jusqu'au prochain chargement. Si on l'active quand même, le jeu refait descendre son propre compteur ; la version finale le remet au bon nombre après 30 s (non essayé en jeu).
- Preuves : `docs/evidence/2026-11-23_fleau-medoh-chez-les-deux_md5.log`, `docs/evidence/2026-11-23_compteur-derive-des-terminaux_md6.log`.

### 6.16 Fléau du Vent atteint, mais chez un seul joueur (2026-11-23, essais `md2` à `md4`, Eden) - [V] image et journaux

- **Unite centrale** (`md2`) : avec les 5 terminaux activés en `md1`, ni invite « Examine » ni réaction à A, même à la place exacte de `rb4` ((0.2, 20.8), tourné vers +z). Je ne sais pas pourquoi.
- **`md3`** (nouvelle option d'essai `-DCOOP_TEST_CLEARLOCAL=0x..,0x..`, qui remet des drapeaux à 0) : `Appear_PGanonWind` (89ebcdcd) et `Appear_PGanonAgain` (2cd9da73) valaient déjà 0 chez les deux. Les essais `rb1`/`rb2` ne les avaient pas laissés dans les sauvegardes ; ce n'était pas la cause.
- **`md4`** (nouvelle option `-DCOOP_TEST_DEMO_EVENT=Demo044_0 -DCOOP_TEST_DEMO_ENTRY=ClearRemainsWind` pour l'outil `demo`) : J1 demande lui-même l'événement de l'unite centrale.
  - J1 : `Demo044_0 / ClearRemainsWind -> accepte`. La Malice sort de l'unite, le **Fléau du Vent apparaît et le combat commence** (« But you must avenge me, Link! », image `2026-11-23_fleau-du-vent-chez-J1-seulement_md4.png`). L'événement pose `Appear_PGanonAgain`, `Appear_PGanonWind`, 83218e97 et a089b5c2 à 1, et f97f7a67 à 0.
  - J2 : l'événement est rejoué (`cinematique de J1 : Demo044_0 / ClearRemainsWind rejouee ici`), affiche « Sheikah Slate authenticated. », puis le jeu reprend. **Pas de Fléau** (`actors SiteBoss` : 0).
  - Tué chez J1 par l'outil (`weaken 80 0`) : cinématique de mort, `Demo712_0 / Die`, drapeau 17f40979 posé. Rien n'arrive chez J2.
- **Constat** : le combat contre le Fléau d'une Créature divine ne démarre que chez celui qui lance l'unite centrale. Les drapeaux d'apparition et de mort (`Appear_PGanon*`, `Die_PGanon*`) ne sont dans aucun groupe de la liste blanche (`tools/build_sync_flags.py`). Chez J2, l'événement rejoué s'arrête avant le combat. Je ne peux pas confirmer pourquoi : le compteur `Counter_TerminalWind`, lu par l'événement, est un entier, et le mod ne partage pas les entiers.
- **Cause trouvée** (déroulement de `Demo044_0` / `ClearRemainsWind`, lu avec le paquet PyPI `evfl` de zeldamods, installé dans `build\venv` ; script scratchpad `flow044.py`) :
  - `CheckGameDataInt Counter_TerminalWind <= 0` : le compteur est le **nombre de terminaux restants**. S'il est au-dessus de 0, l'unite répond `Demo044_0_Text038` (« terminaux non activés »), et rien d'autre.
  - S'il vaut 0 : si `Die_PGanonWind`, alors `Clear_RemainsWind` ON, `Demo156_0`, retour à `MainField/B-3` (Medoh libérée). Sinon, si `Appear_PGanonWind`, un dialogue (`Text037`). Sinon, `Remains_StartBossSeq`, `Appear_PGanonWind` ON, `Appear_PGanonAgain` ON, `Demo155_0` (arrivée du Fléau), musique du combat, sauvegarde automatique.
  - Chez J2, les terminaux arrivent par drapeaux partagés, mais son compteur ne descend pas : l'événement rejoué s'arrête au message des terminaux restants. Le message 038 n'a pas été vu à l'image, c'est déduit du déroulement.
  - Les entrées `Access00` à `Access04` (activation des terminaux) et `PGanonAppearAgain` sont dans le même fichier, non lues en détail.
- **À décider** : partager ce combat demande de faire passer l'événement chez l'autre jusqu'au combat (compteur, drapeaux d'apparition), ou de laisser chacun le lancer de son côté. Les essais `rb2` à `rb5` (5.86) montrent que poser seulement les drapeaux d'apparition laisse le Fléau invisible.
- Preuves : `docs/evidence/2026-11-23_fleau-medoh-md2-md4.log`.

### 6.15 Créatures divines : terminaux activés en jeu, et plus retirés chez l'autre (2026-11-23, essais `md1`, `tm1`, `tm2`, Eden) - [V] image et journaux

- **`md1` (Vah Medoh)** : les 5 terminaux activés pour de vrai par J1. Je relève leurs positions dans la carte (`tools/list_pack_map.py` avec `build\venv`, `FldObj_Terminal_A_01` en (54.6, 2.0, 6.5), (-56.6, -2.7, 7.5), (119.5, -13.8, 27.0), (100.0, 1.6, 5.5), (-119.5, -2.8, 14.6)), je pose Link devant chacun avec `tp`, puis j'appuie sur A. Chaque terminal passe au bleu ; au dernier, « That was the last terminal! Now you just need to start the main control unit! » (image).
  - Chez J2 : les 5 drapeaux arrivent (f12238cd, f89e7227, 522c9804, 8e1c9b59, 814048a3).
  - **Défaut** : le mod retirait chaque terminal chez J2 (`FldObj_Terminal_A_01 pris, ouvert ou vaincu par l'autre joueur -> retire ici`). `objects.cpp` supprimait tout objet dont le drapeau arrivait de l'autre, sauf les coffres. Le drapeau d'un terminal veut dire « activé », pas « pris ».
  - **Non obtenu** : lancer l'unite centrale (0, 17.8, 22). Ni invite « Examine », ni réaction à A, approchée par l'ouest et par le sud ; la caméra rentre dans le pilier. Le combat contre le Fléau n'est toujours pas vu.
- **Correctif** (`objects.cpp`) : un objet `FldObj_Terminal*` dont le drapeau arrive de l'autre est laissé en place (journal `active par l'autre joueur -> laisse en place`). Son drapeau est déjà à 1 : le jeu le montrera activé au prochain chargement.
- `tm1` (Vah Ruta, terminal `FldObj_Terminal_A_01` cd022478 en (43, 6, 8)) : l'appui sur A n'a rien activé (terminal resté sombre, aucun drapeau changé). Je ne sais pas dans quel état est Ruta dans cette sauvegarde.
- [V] `tm2` (même terminal, outil `-DCOOP_TEST_SETLOCAL=0xf29845a5`, drapeau `MainFieldDungeon_FldObj_Terminal_A_01_3439469688`) :
  - J1 `essai drapeau local : hachage=f29845a5 ... 0 -> 1` ;
  - J2 `drapeau recu ... f29845a5 mis a 1`, puis `FldObj_Terminal_A_01 active par l'autre joueur (drapeau f29845a5) -> laisse en place` ;
  - le terminal est toujours listé et visible chez J2, à 3 m (image `2026-11-23_terminal-creature-laisse-en-place_J2_tm2.png`).
- **Non vérifié** : l'aspect du terminal chez J2 (allumé ou non) avant un rechargement ; une activation réelle suivie chez l'autre avec ce correctif.
- Preuves : `docs/evidence/2026-11-23_terminal-creature-laisse-en-place_md1-tm2.log`.

### 6.14 Sphère de l'explosion chez l'autre : piste « explosion réservée » réfutée (2026-11-23, essai `bt8`, Eden) - [V] désassemblage, image et journaux ; cause toujours inconnue

- **Enquête Codex** (lecture seule) : non concluante. Son bac à sable a refusé la lecture de `build\dumps\main_1.9.0.bin`. Ses pistes, tirées de la décompilation 1.5.0 : le paramètre statique `XLinkKey` de l'IA `RemoteBomb`, et deux fonctions, `RemoteBomb::changeToExplosionReserved` et `RuneMgr::RemoteBombSlotsMaybe::detonateRemoteBomb`.
- **Désassemblage de main 1.9.0** (scratchpad `read_rb.py`, recherche des branchements par numpy) :
  - `main+0xa20748` = `changeToExplosionReserved`. Elle fait comme `changeToExplodeChild` (`main+0xa20ab4`), mais appelle en plus `main+0x1522cc8(acteur, 0x1c, 1)`, qui pose le bit 28 du mot de drapeaux à acteur+0x520 (écriture atomique ; le bit est calculé à partir de `w1`). Puis `changeChild(this, "爆発予約")`.
  - `main+0xa207e8` : la même remise à zéro, puis `changeChild(this, "所持")` (portée).
  - Appels : `changeToExplosionReserved` depuis `enter_` (`main+0xa2063c`) et `calc_` (`main+0xa20aac`) ; `changeToExplodeChild` depuis `calc_` seulement (`main+0xa20a68`). Aucun pointeur vers elles dans les données.
  - `calc_` (`main+0xa20860`) :
    - enfant « 爆発 » : bit 0x20 de acteur+0x518 relevé, fin ;
    - sinon, elle cherche le corps physique nommé « bomb » (`main+0x117e3d8` sur acteur+0x6a8). Si son octet +0xc0 vaut 4 : explosion directe ;
    - sinon, si l'enfant n'est pas « 爆発予約 » et que l'octet IA+0xc8 est posé ou que `main+0xaae620(acteur)` est vrai : `changeToExplosionReserved` ;
    - ailleurs : « 待機 » (attente), « Cancel ».
  - L'objet « bomb » est le corps physique (fonctions autour de `main+0xba6d60` et `main+0x10f0xxx`), pas un effet visuel.
- [V] `bt8` (option d'essai, retirée ensuite) : la copie passe par `changeToExplosionReserved` au lieu de `changeToExplodeChild` (vue de J2 à 29 m, J1 lance puis fait exploser).
  - Chez J1, la vraie explosion se voit (luminosité de la zone 61 → 103).
  - Chez J2, rien ne change à l'image, et la copie n'explose pas : `copie encore la 150 images apres son explosion, retiree`.
  - L'état « explosion réservée » attend donc autre chose pour exploser : ce n'est pas lui qui manque à la copie.
- **Reste à chercher** :
  - ce que fait `RemoteBombSlotsMaybe::detonateRemoteBomb` en 1.9.0 (1.5.0 : 0x710067e55c, 732 octets ; adresse 1.9.0 non trouvée) ;
  - la valeur de `XLinkKey` dans les paramètres de l'IA (RomFS) et l'endroit où elle est émise.
- La version à jouer garde l'explosion directe : souffle de près, pas de sphère de loin.

### 6.13 Tir d'une Tourelle vu et retiré chez celui qui suit (2026-11-23, essai `gd15`, Eden) - [V] journaux

- Tourelle `f51a9468` (`Enemy_Guardian_B`, château) en (-251.3, 184.1, -1204.7). Sa plateforme est à y 184, 20 m au-dessus du sol tout autour (sondé avec `tp`). Les deux joueurs y sont posés, à 4 et 9 m d'elle.
- J1, qui faisait foi : `rayon de Gardien tire en (-250.3, 190.4, -1204.9) : tireur f51a9468 a 6.4 m`, deux fois. J1 est projeté hors du rempart (invincible).
- La main passe ensuite à J2, le plus proche. Chez J1, qui suit : `tir de la copie suivie f51a9468 (a 6.4 m au tir) retire`, n.4 et n.5.
- Le retrait des tirs (5.99) marche donc aussi pour les Tourelles. Les trois sortes de Gardiens qui tirent (Gardien, Gardien volant, Tourelle) sont vues.
- Preuves : `docs/evidence/2026-11-23_tourelle-tir-retire_et-distances-serveur_gd15-gf6.log`.

### 6.12 Ramassage simultané réel d'une arme équipée d'office (2026-11-23, essais `gd14`, `gd15`, Eden, relais `--lag 2500` puis `--lag 1500`) - [V] image et journaux

- Mise en place :
  - J2 lance son arme (R maintenu) : il a les mains vides ;
  - J1 lâche sa hache de bûcheron (`Weapon_Lsword_032`) depuis le menu (Lâcher) ;
  - les deux sont posés à 0,6 et 1,2 m de la hache, puis appuient sur A presque en même temps. Le relais retardé fait que chacun ramasse avant d'apprendre le ramassage de l'autre.
- [V] `gd15`, J1 : `ramasse ici, a 0.6 m, inventaire 0 -> 1 -> annonce`, puis `ramasse aussi par le joueur 2 au meme moment : DOUBLON, on le garde (nous l'avions lache)`.
- [V] `gd15`, J2 :
  - le jeu équipe la hache d'office (`emplacement 1 = Weapon_Lsword_032 ... (-0.32, 0.82, 0.23)`, dans la main, et son fourreau dans le dos) ;
  - puis `arme equipee Weapon_Lsword_032 retiree de l'inventaire, acteur tenu retire` et `DOUBLON, notre exemplaire retire de l'inventaire (objets 35 -> 34)` ;
  - message `Ramassé en même temps : Hache de bûcheron reste au joueur 1` ;
  - `plus aucun objet porte`. L'image montre J2 sans arme, ni en main ni dans le dos (`2026-11-23_ramassage-simultane-arme-equipee_J2-sans-arme_gd15.png`).
- C'est la vérification réelle qui manquait en 6.06.
- **Défaut trouvé et corrigé** (`gd14`) : la copie de la hache, créée à 0,7 m des pieds de J2 (et un peu au-dessus, pendant sa chute), a été vue « portée » le temps d'un relevé. Elle a été annoncée à J1, dont le pantin de J2 l'a tenue un instant, puis surveillée comme un don de J2.
  - Pas de doublon : J2 n'avait rien perdu de son inventaire, donc rien n'a été annoncé.
  - Correctif : une copie d'objet du partenaire, trouvée ou encore attendue (`IsPartnerDropCopy`), n'est jamais comptée comme portée ni comme lâchée par nous.
  - [V] `gd16`, même situation que `gd14` : copie créée à 0,6 m des pieds de J2.
    - Chez J2, plus aucune ligne `emplacement ... Weapon_Lsword_032` ni `a quitte Link` ; chez J1, plus de `CoopWeapon_Weapon_Lsword_032` créée dans la main du pantin de J2.
    - La copie reste au sol chez J2, avec l'invite « Take ». Le jeu refuse de la prendre, car l'inventaire d'armes de J2 est plein (« You can't carry any more melee weapons »). C'est une règle du jeu, et le ramassage normal d'une copie est vu dans `gd15`.
    - Preuves : `docs/evidence/2026-11-23_copie-pas-prise-pour-portee_gd16.log`.
  - Relecture **Codex**, 1 remarque P2, retenue : une copie encore attendue n'est reconnue qu'à moins de 4 m du point de lâcher, comme `CollectSameName`. Sinon, une arme du même nom portée ailleurs par Link n'était plus annoncée pendant l'attente. Seconde passe Codex : aucune régression.
- **Ramasser la copie de la bombe de l'autre** : non vérifié. Sur ce terrain (pente, mare, plateforme ronde), la bombe roule ou dérive avant que J2 l'atteigne (`gf6`). D'après le code, la copie est replacée à chaque image à la position de la vraie bombe : J2 ne peut pas l'emporter.
- Preuves : `docs/evidence/2026-11-23_ramassage-simultane-arme-equipee_gd14-gd15.log`.

### 6.11 Arbitre : les distances aux ennemis sont calculées par le serveur (2026-11-23, essai `gf6`, Eden) - [V] journaux

- Suite de 6.10 : les distances annoncées par les jeux ne sont pas comparables pour un ennemi rapide, car celui qui suit mesure sa copie, en retard.
- `tools/relay.py` :
  - le serveur garde la dernière position de chaque joueur (MTX ou POS) et la position de l'ennemi annoncée par son propriétaire (EMTX) ;
  - il calcule lui-même les deux distances, sur la même position de l'ennemi ;
  - seulement pour les joueurs qui ont annoncé cet ennemi (un joueur ailleurs n'a pas les mêmes coordonnées), et seulement si toutes les positions ont moins de 3 s. Sinon, il garde les distances annoncées.
- Essai automatique : B annonce 40 m mais sa position le met à 10 m, contre 30 m pour A ; B prend la main. 132 sur 132.
- [V] `gf6`, même parcours sous les Gardiens volants que `gf4`/`gf5` :

  | Essai | Règle | Changements de main | dont `d2ac17e9` | Plus court écart |
  |---|---|---|---|---|
  | `gf4` | avant 6.10 | 40 | 21 | 6 ms |
  | `gf5` | attente de 1,5 s | 40 | 15 | 1,5 s |
  | `gf6` | 6.10 + distances du serveur | 19 | 5 | 2 s |

  Les changements restants suivent des écarts nets (par exemple `J1 27.0 m, J2 23.5 m, calculees par le serveur`). Tir du Gardien volant `26770fae` retiré chez celui qui suit (4,6 m).
- Preuves : `docs/evidence/2026-11-23_tourelle-tir-retire_et-distances-serveur_gd15-gf6.log`.

### 6.10 Gardien volant : tir vu, et la main ne change plus plusieurs fois par seconde (2026-11-23, essais `gf4`, `gf5`, Eden) - [V] journaux

- **Tir du Gardien volant vu** (`gf4` et `gf5`, les deux joueurs à 5 m l'un de l'autre près de (-640, -405), Gardiens volants `Enemy_Guardian_C` en patrouille) :
  - `rayon de Gardien tire en (-792.5, 140.3, -418.3) : tireur 26770fae a 5.2 m` ;
  - puis `tir de la copie suivie 26770fae (a 5.2 m au tir) retire`, chez J1 qui suivait ce Gardien ;
  - même chose dans `gf5` (5,1 m). Le retrait des tirs (5.99) marche donc aussi pour le Gardien volant.
- **Défaut de l'arbitre (6.00) vu dans `gf4`** : pour le Gardien volant `d2ac17e9`, la main a changé 21 fois, dont 17 fois à moins de 1,5 s d'écart et une fois à 6 ms. Par exemple, à 08:34:08.235, J1 prend la main (64,1 m contre 67,2) ; à 08:34:08.241, J2 la reprend (J1 71,4 m).
  - Cause : un même joueur annonce deux distances qui diffèrent de plusieurs mètres. L'une est mesurée sur sa copie suivie, en retard sur l'ennemi qui fait foi chez l'autre ; l'autre est mesurée sur l'ennemi qui fait foi chez lui. Pour un ennemi rapide, la marge de 2 m ne suffit pas.
- Correctif (`tools/relay.py`) : un bail donné reste au moins `LEASE_HOLD` = 1,5 s à son propriétaire, tant que sa distance est à jour.
  - Essai automatique ajouté : 130 sur 130.
  - [V] `gf5`, même parcours : plus aucun changement à moins de 1,5 s d'écart (le plus court : 1,505 s).
- **Reste** : pour un Gardien volant à peu près à égale distance des deux joueurs, la main change encore toutes les 1,5 à 2 s (16 fois pour `26770fae` en 2 min dans `gf5`). Il faudrait que le serveur calcule lui-même les deux distances, avec la position des joueurs et celle de l'ennemi annoncée par celui qui fait foi. Non fait.
- Preuves : `docs/evidence/2026-11-23_gardien-volant-tir-et-bail-garde_gf4-gf5.log`.

### 6.09 Bombes : la copie explosait quand on sortait la bombe (2026-11-23, essais `bf1`, `bt1` à `bt7`, Eden) - [V] journaux et image

- `bf1` (version publiée v0.99.15), J2 à 30 m de J1 : la troisième bombe de J1, tenue au-dessus de sa tête, n'est jamais annoncée ; J2 ne la voit pas.
- `bt1`, journal d'essai `-DCOOP_TEST_BOMB_TRACE` (mot entier à acteur+0x518, `game::RemoteBombFlags`) :
  - quand Link **sort** la bombe : `00001000 -> 40005020` puis `40005000` 6 images plus tard. Le bit 0x20, pris depuis 6.05 pour « explosion commencée », se lève donc aussi à la sortie de la bombe ;
  - à la **vraie** explosion : `00001000 -> 00001020`, et le bit reste jusqu'à la disparition de la bombe (99 images).
- Conséquence dans les versions 0.99.14 et 0.99.15 :
  - la copie de l'autre « explosait » dès que la bombe était sortie, à l'endroit où Link la tenait ;
  - la vraie bombe n'était plus montrée ensuite (copie perdue pour ce numéro), et sa vraie explosion non plus ;
  - une bombe sortie puis jamais lancée gardait l'état « explosée » : la bombe suivante n'était pas annoncée (le `bf1` ci-dessus).
  - Les essais `bx4` et `bx6` de 6.05 avaient en fait vu cette fausse explosion, au moment de la sortie (J1 lançait et faisait exploser juste après).
- Correctif : l'explosion n'est annoncée que si le bit 0x20 tient 5 relevés de suite (12 à 15 images, `ExplodeConfirmScans`).
- [V] `bt2` : la bouffée de la sortie est ignorée à chaque bombe (n.1 à n.7) ; la vraie explosion est annoncée (`commence son explosion`) et la copie de J2 explose à l'endroit où la bombe est arrivée, par exemple `n.2 explosee en (-616.0, 128.6, -328.7)`, à 9 m de J1, là où il l'avait lancée.
- [V] Image, `bt3` (J2 à 30 m) : la copie se voit chez J2, tenue par J1 puis lancée, et elle suit la bombe qui roule dans la pente (`actors` : 0,45 m d'écart entre la bombe de J1 et la copie de J2).
- **Limite, vue à l'image** (`bt3`, `bt7`) :
  - chez J1, la vraie explosion fait une grosse sphère bleue, bien visible à 33 m ;
  - chez J2, à 13 m comme à 30 m, la copie **disparaît sans sphère** au moment de l'explosion.
  - `changeToExplodeChild` sur la copie produit le souffle tout près (projection, voile, dégâts : `bs3`, bombe créée par le mod à 4 m), pas la sphère visible de loin. Cause non trouvée.
- Bombe tombée hors de vue (`bt2`, n.7, roulée vers la mare) : sa disparition est annoncée comme une explosion, comme avant (non vérifié à l'image).
- Preuves : `docs/evidence/2026-11-23_bombe-faux-signal-a-la-sortie_bt1-bt2.log`.

### 6.08 Le canon du Gardien volant n'est pas un tir (2026-11-23, essais `gf1`, `gf3`, Eden) - [V] journaux

- `gf1`, près du sanctuaire 073 : relevé `acteur : GuardianBeamCannon hash=00000000 etat=1 pos=(-881.27, 149.71, -463.60)` alors que le Gardien volant `26770fae` est en (-881.72, 152.83, -463.67), à 3,1 m. Il est présent en permanence et suit son Gardien, comme `Guardian_C_Propeller` : c'est le canon fixé au Gardien, pas un tir.
- Depuis 5.99 (v0.99.12), tout nom commençant par `GuardianBeam` comptait comme un tir, `GuardianBeamCannon` compris. Le canon, vu à plus de 1 m de son Gardien (seuil du rayon « au repos »), pouvait être retiré chez celui qui suit : le Gardien perdait son arme pour de bon. Dans `gf1`, il n'a été épargné que parce qu'il avait été vu quand le Gardien était encore à plus de 150 m (tireur inconnu).
- Correctif : un nom contenant `Cannon` n'est jamais un tir (`IsGuardianShot`). [V] `gf3`, cinq passages sous le Gardien volant à moins de 150 m : plus aucune ligne « rayon de Gardien tire » pour son canon.
- Les tirs retirés à 3,7 et 4,4 m de Gardiens au sol (`c794dcd5`, `6f659549`, y ≈ 130) correspondent à des tirs de Gardien Stalker, comme en 5.91 (3,8 m).
- **Toujours non vu** : un tir du Gardien volant (il patrouille et s'éloigne ; aucune visée en `gf1`/`gf3`).

### 6.07 Gardiens miniatures des sanctuaires : endormis, pas oubliés (2026-11-23, essai `gm3`, Eden) - [V] journaux

- Relevé des acteurs du sanctuaire 122 (`drive.py actors`, hachage et état de chaque acteur) : les trois `Enemy_Guardian_Mini_Junior` ont un identifiant d'objet de carte (a8ec1e4a, e8c6cd69, aa2707dd) mais restent à l'état 0, de loin (163 à 175 m) comme de près (6,7 m), même après trois coups d'épée donnés à côté d'eux.
- Le suivi des ennemis (`enemy_life.cpp`) ne prend que les acteurs actifs (état 1) : c'est pourquoi `gm2` ne les montrait pas. Ce n'est pas un oubli du mod.
- **Non vérifié** : leur suivi une fois réveillés. Je ne sais pas ce qui lance l'épreuve de ce sanctuaire, et il faudrait un sanctuaire d'épreuve de force.
- **Mise à jour, essai `gf1` (sanctuaire 073, épreuve de force, deux joueurs) - [V] journaux** :
  - le Gardien `Enemy_Guardian_Mini_Junior_Wipe` (1b271ced) dort à l'état 0 sur son ascenseur (`DgnObj_EnemyLift_A_01`), puis monte et passe à l'état 1 quand les joueurs entrent dans l'arène ;
  - J1 fait foi (il annonce `Wait`, `BeamSmall`…) ; J2 suit sa copie et rejoue ses animations (`AttackWaitLeft`, `Transform`…) ;
  - chez J2, les tirs de la copie suivie sont retirés (`tir de la copie suivie 1b271ced (a 1.9 m au tir) retire`, n.4 à n.7), et les rayons au repos sont ignorés (`colle a son tireur ... au repos`). C'est la première fois que le retrait des tirs des Gardiens miniatures (5.99) est vu ;
  - tué chez J1 (outil d'essai) : chez J2, `vaincu par l'autre joueur (drapeau 40e3652c) -> retire ici`.
  - Preuves : `docs/evidence/2026-11-23_gardien-miniature-sanctuaire-073_gf1.log`.

### 6.06 Doublon d'une arme équipée d'office retiré (2026-11-21, essais `ue1` à `ue4`, Eden) - [V] image et journaux ; ramassage simultané réel non vérifié

- Limite de 5.97 : ramassée les mains vides, l'arme est équipée d'office par le jeu, et `removeItem` ne prend jamais un objet équipé. Le doublon restait.
- `uking::ui::PauseMenuDataMgr::removeWeaponIfEquipped(this, const SafeString&)` (décomp `uiPauseMenuDataMgr.cpp` ; en 1.5.0 à 0x970a04, juste après `removeItem` à 0x9704bc) retrouvée en 1.9.0 à main+0xd93658, la fonction qui suit `removeItem`. Désassemblage :
  - verrou this+0x28 ;
  - vérification du joueur (main+0xcc6fd0) ;
  - parcours de la liste this+0x68 : premier objet de ce nom dont l'octet +0x24 (équipé) est non nul ;
  - destruction.
- `RemoveInventoryItem` (`game.cpp`) : si l'objet visé est équipé, elle appelle cette fonction. Elle retire aussi l'acteur tenu (`ue1` : sans cela, Link gardait l'arme en main). C'est l'acteur de ce nom porté par Link : à moins de 0,9 m de son axe, entre 0,3 et 2,2 m au-dessus de ses pieds, comme le relevé des objets portés. Un objet du même nom posé au sol n'est jamais pris (relecture Codex).
- [V] Outil d'essai `-DCOOP_TEST_REMOVE_EQUIPPED` (`drive.py unequiptest`, bouton 46) : retire l'arme équipée par ce même chemin.
  - `ue2` : `Weapon_Sword_019 retiree OUI (objets 18 -> 17)`, acteur tenu retiré ; au menu, plus d'arme équipée ni dans le dos de Link (image `2026-11-21_arme-equipee-retiree_avant-apres-menu_ue2.png`) ; le jeu continue.
  - `ue3`, `ue4` : même résultat par le vrai chemin, arme en main ou dans le dos.
- **Non vérifié** : un vrai ramassage simultané où le jeu équipe d'office l'arme ramassée (le chemin appelé est le même).
- Relecture **Codex**, 1 remarque P2, retenue (acteur tenu identifié par sa position sur Link, pas seulement par son nom).

### 6.05 Explosion des bombes recréée chez l'autre : c'était le moment de l'annonce (2026-11-21, essais `bw1`, `bs3`, `bx4` à `bx8`, Eden) - [V] image et journaux

- `bw1` (outil `-DCOOP_TEST_BOMB_WATCH`, tout acteur nouveau à moins de 40 m de notre bombe) : à l'explosion, **aucun acteur nouveau**. La gerbe vient de la bombe elle-même.
- `bs3` (outil `-DCOOP_TEST_BOMB_SELF` + `drive.py bombtest`, bouton d'essai 47) : une bombe créée par le mod chez un seul joueur, tenue en place, puis explosée par `changeToExplodeChild` (6.04). **Elle explose** (image) : Link devient rouge (dégât), un voile de souffle, il est projeté. La fonction marche donc sur une bombe créée par le mod.
- La vraie cause des échecs de 6.02 à 6.04 : l'annonce arrivait trop tard. La bombe ne disparaît qu'à la fin de sa séquence d'explosion (51 à 67 images, près de 4 s à 13 images/s ce jour-là). La copie explosait donc après la fin de mes rafales de captures.
- Correctif :
  - l'émetteur annonce « explosée » dès le début de l'explosion : bit 0x20 du mot à acteur+0x518, posé par `changeToExplodeChild` (main+0xa20ab4) et par `BombExplode::enter_` (main+0x60af30), lus dans leur désassemblage ;
  - le partenaire place la copie à cet endroit et appelle `changeToExplodeChild` sur son IA (`game::ExplodeRemoteBomb` : table virtuelle de `RemoteBomb` vérifiée avant l'appel) ; la copie se supprime ensuite d'elle-même (secours : retirée 150 images plus tard) ;
  - une copie encore en création attend d'être prête avant d'exploser (relecture Codex).
- [V] Essais :
  - `bx4` : J2 à 2 m est projeté par l'explosion de la copie, au moment où J1 fait exploser la sienne ;
  - `bx6` : la bulle de souffle couvre l'écran de J2 (capture `2026-11-21_bombes-explosion-copie_J2-projete-et-bulle_bx4-bx6.png`) ;
  - `bx8`, version finale : `commence son explosion` chez J1, puis `notre copie explose (rc=0)` et `s'est supprimee apres 63 images` chez J2.
- Pas vu : la gerbe de loin, de l'extérieur (les essais avaient J2 à 2-5 m).
- Comportement : l'explosion de la copie a sa propre attaque dans le monde de l'autre. Elle pousse et peut blesser le joueur proche (les essais étaient en invincibilité) et touche les ennemis de son monde. La vie des ennemis partagée est une valeur absolue, les deux jeux convergent.
- Relecture **Codex**, 1 remarque P2, retenue (explosion pendant la création de la copie).

### 6.04 Explosion des bombes : fonction du jeu retrouvée en 1.9.0, toujours rien à l'image (2026-11-21, essais `bx2`, `bx3`, Eden) - [V] image et journaux ; non gardé

- Retrouvé dans main 1.9.0 (`tools/research_remote_bomb_ai.py`, capstone sur `build/dumps/main_1.9.0.bin`, image mémoire de base 0x8506000) :
  - fabrique d'IA `RemoteBomb` : entrée `{crc32("RemoteBomb") = be97cd51, fonction}` à main+0x1cb8ab0 (seule occurrence du hachage). La fonction (main+0xb7eee8) alloue 0x1a8 octets puis appelle le constructeur main+0xa202fc ;
  - table virtuelle de `uking::ai::RemoteBomb` : main+0x1c875f0. `init_` main+0xa2052c, `enter_` main+0xa20538, `leave_` main+0xa20b44, `loadParams_` main+0xa20d70, `handleMessage_` main+0xa20ba8, `calc_` main+0xa20860 ;
  - `changeToExplodeChild` : main+0xa20ab4. Juste avant `leave_`, 144 octets comme en 1.5.0. Elle se termine par `Ai::changeChild(this, "爆発", nullptr)` (main+0x15375d4). Avant : remise à zéro de l'octet +0x88, appel virtuel sur l'objet +0x58, deux appels main+0xb3bd18 sur l'objet +0x198, appel main+0x1210f50 sur l'acteur, bit 0x20 posé en acteur+0x518.
- `bx2` : la copie de J2 passe par cette fonction (table virtuelle vérifiée, `rc=0`) et se supprime 51 images plus tard. **Rien ne se voit.**
- `bx3` : la même chose, plus la séquence `Explode` (clé de la liste d'animations). Séquence jouée, **rien ne se voit**.
- Conclusion : la gerbe visible ne vient ni de l'IA (`changeToExplodeChild`, enfant « 爆発 »), ni de la séquence, ni de l'acteur `Explode`. **Je ne peux pas confirmer** d'où elle vient. Pistes non essayées : `BombExplode` (classe d'action, paramètres `SizeUpTime`/`ExplodeTime`) qui consulterait le gestionnaire des runes (`RuneMgr`) du joueur propriétaire ; liens d'effets (ELink) de la bombe.
- Pas gardé : la copie restait ~1,7 s en l'air sans effet. Le code publié reste celui de v0.99.13. Code des essais : `docs/evidence/2026-11-21_bombes-explosion-changeToExplodeChild_bx2-bx3.patch`, capture `..._J2-rien_bx3.png`.

### 6.03 Explosion des bombes : essai par l'IA de la copie, sans résultat visible (2026-11-21, essai `bx1`, Eden) - [V] image et journaux ; non gardé

- Décompilation botw (`third_party/botw`) :
  - `Actor::mRootAi` à +0x558 (`actActor.h`) ;
  - `ActionBase` (`actAiActionBase.h`) : `changeChildLater(const SafeString&)` 22e virtuelle, `getCurrentChild()` 26e (après les 2 de `SEAD_RTTI_BASE` et les 2 du destructeur) ;
  - `Ai::changeChildLater` (`actAiAi.cpp`) cherche parmi les enfants directs ;
  - `data/uking_functions.csv` (adresses 1.5.0) nomme `uking::ai::RemoteBomb::changeToExplodeChild` (0x550260, 144 octets), `handleMessage_` et `RuneMgr::detonateRemoteBomb`.
- `RemoteBomb.baiprog` : l'IA « Root » (classe `RemoteBomb`) a 5 enfants directs, dont « 爆発 » (index 4, `SeqTwoAction` : `BombExplode` avec `SizeUpTime` 3 et `ExplodeTime` 5, puis `Delete`).
- Essai `bx1` : à l'explosion de la bombe de J1, la copie de J2 reçoit `changeChildLater("爆発")` par sa table virtuelle.
  - Accepté (`rc=0`), et la copie se supprime d'elle-même 51 images plus tard.
  - **Mais rien ne se voit** chez J2 : la copie reste en l'air, alors que J1 montre la grande gerbe bleue au même moment (captures).
  - Le changement d'enfant ne suffit pas. `changeToExplodeChild` fait sans doute autre chose (paramètres d'entrée de `BombExplode` ?). **Je ne peux pas confirmer** quoi : je n'ai que son adresse 1.5.0, pas celle de 1.9.0.
- Pas gardé : la bombe restait 1,7 s en l'air de plus qu'en v0.99.13. Le code de l'essai est gardé dans `docs/evidence/2026-11-21_bombes-explosion-ia_bx1.patch`, avec la capture `2026-11-21_bombes-explosion-ia_J1-gerbe-J2-rien_bx1.png` (J1 en haut, J2 en bas).
- Piste suivante : retrouver `RemoteBomb::changeToExplodeChild` ou `handleMessage_` dans main 1.9.0 (par la table virtuelle de `uking::ai::RemoteBomb`), et lire ce qu'ils font avant le changement d'enfant.

### 6.02 Explosion des bombes : retirée, elle ne se voyait pas (2026-11-21, essais `bm8` à `bm10`, Eden) - [V] image et journaux

- [V] `bm9`, captures en rafale des deux jeux au même moment : chez J1, la vraie explosion est une grande gerbe bleue ; chez J2, rien. Ni l'acteur `Explode` (essai `bm8`, 20 captures, journal `explosion creee`), ni la séquence `Bomb_Explode` jouée sur la copie (`bm9`, journal `sequence Bomb_Explode jouee`) ne montrent quoi que ce soit.
- `Explode` a un capteur d'attaque (`AtkExplode`) : il pouvait blesser sans rien montrer. **Je ne peux pas confirmer** qu'il blessait. La v0.99.12 le créait ; il est retiré en v0.99.13.
- Maintenant : l'annonce « explosée » est gardée (journal `explosee en (...) (explosion non montree)`) et la copie est retirée, comme en 5.99. [V] `bm10` : deux bombes de suite, recréées puis retirées chez J2.
- Reste à trouver : ce qui déclenche l'explosion d'une `RemoteBomb` (son IA, `BombExplode`), pour la déclencher sur la copie.
- Preuves : `docs/evidence/2026-11-21_bombes-explosion_J1-vue-J2-rien_bm9.png` (J1 en haut, J2 en bas).

### 6.01 Explosion des bombes montrée chez l'autre (2026-11-21, essai `bm6`, Eden) - [V] journaux, pas à l'image ; **remplacé par 6.02**

- Acteur `Explode` (paquet `Actor/Pack/Explode.sbactorpack` de `Pack/TitleBG.pack`) : pas de modèle, IA `BombExplode`, capteur d'attaque `AtkExplode`. [V] `bm5` : la bombe de la tablette n'en crée pas en explosant ; elle explose elle-même.
- L'émetteur annonce « explosée » (16e valeur de `BOMB`) quand sa bombe disparaît pendant que le monde est chargé, avec sa dernière place. Le partenaire crée `Explode` à cet endroit, une fois par bombe, s'il est à moins de 200 m.
- [V] `bm6` (journaux) : deux bombes de J1 explosées, chez J2 `explosee en (-2879,3 ; 284,5 ; -461,9), explosion creee` puis `(-2926,2 ; 301,1 ; -455,7)`. Les deux fois la bombe avait roulé en contrebas, hors du champ : l'explosion n'est pas vue à l'image.
- **Je ne peux pas confirmer** : la force de cette explosion (dégâts aux ennemis et au joueur proche) ni son apparence comparée à celle d'une vraie bombe. Les dégâts aux ennemis restent cohérents : la vie partagée est une valeur absolue (`LIFE`), les deux jeux convergent vers la même.
- Une bombe qui disparaît sans exploser, monde chargé, serait aussi montrée comme une explosion (cas non trouvé dans les essais).
- Relais : `BOMB` accepte une 16e valeur (0/1), 129/129 essais.
- Relecture **Codex**, 3 remarques P2.
  - Retenues : explosion arrivée pendant la création de la copie, perdue (montrée maintenant) ; numéro de bombe réutilisé après un redémarrage du partenaire, explosion pas montrée (mémoire remise à zéro à chaque nouvelle bombe).
  - Rejetée : « `BOMB` à 16 valeurs incompatible avec l'ancien relais » : `BOMB` n'a jamais été publié (l'ancien relais ne le transmettait pas du tout), et le launcher installe relais et plugin ensemble.
- Ces deux corrections sont compilées mais pas réessayées en jeu.
- Preuves : `docs/evidence/2026-11-21_bombes-explosion_bm6.log`.

### 5.99 Bombes de la tablette montrées au partenaire ; rayons des Gardiens miniatures (2026-11-21, essais `bm1` à `bm4`, `gm2`, Eden) - [V] image et journaux

- **Problème signalé** : quand un joueur sort une bombe, l'autre ne la voit pas. [V] `bm1` : la bombe de J1 est un acteur `RemoteBomb` (1,8 m au-dessus de Link), J2 n'en a aucun.
- Acteurs : `RemoteBomb`, `RemoteBomb2`, `RemoteBombCube`, `RemoteBombCube2` (paquets `Actor/Pack/<nom>.sbactorpack` dans `Pack/TitleBG.pack`, RomFS 1.9.0).
- Méthode (`bombs.cpp`) :
  - chaque joueur relève ses bombes toutes les 3 images (une ronde, une cube au plus) et le fil réseau envoie `BOMB <emplacement> <type> <numéro> <matrice 3x4 monde>`, 10 fois par seconde tant qu'il y en a une, puis encore 2 s après sa disparition, puis une fois par seconde ;
  - l'autre crée le même acteur (poignée de création), le pose chaque image (`SetActorBodyTransform`), le retire quand le type passe à 0, quand le numéro change ou sans nouvelles depuis ~3 s ;
  - les copies (vivantes ou en cours de retrait) ne sont jamais renvoyées.
- Essais :
  - [V] `bm2` : la copie suit la bombe lancée par J1 jusqu'à sa position finale (70,3 ; 4,5 ; 53,5 chez les deux). Défaut trouvé : la copie retirée, encore listée quelques images, était prise pour une bombe à soi et renvoyée ; aller-retour sans fin toutes les 3 s. Corrigé (liste des copies en cours de retrait).
  - [V] `bm3`, dehors : J2 voit la bombe tenue par J1 au-dessus de son personnage (image) ; les deux joueurs ont chacun une bombe, chacun voit les deux (image) ; explosion : la copie disparaît, plus d'aller-retour.
  - [V] `bm4`, après relectures : copies créées en 1 image par la poignée, retirées à l'explosion des deux côtés, nouvelle bombe (n.2) recréée chez l'autre (journaux, image).
- **Limites** :
  - l'explosion n'est pas montrée chez l'autre : sa copie disparaît. Les dégâts aux ennemis passent par la vie partagée des ennemis ;
  - une copie prise dans une explosion chez soi est détruite (`bm3` : copie à 0,5 m de la bombe de J1) et n'est pas recréée avant la bombe suivante ;
  - non vérifié : ramasser la copie de la bombe de l'autre (le jeu propose « Prendre » sur les bombes posées).
- Relectures :
  - **Codex, 3 remarques P2, retenues** : la copie pouvait être confondue avec notre propre bombe pendant sa création (identifiée désormais par sa poignée) ; rayon de Gardien au repos réexaminé à chaque image ; emplacement `BOMB` borné à 0..1 dans le relais.
  - **Gemini, 8 remarques.**
    - Retenues : même confusion pendant la création, et rayon de 8 m pour retrouver la copie (réglées par la poignée) ; retrait au type 0 retardé jusqu'à 1 s ; copie détruite jamais recréée pour une bombe suivante du même type (numéro ajouté) ; rayon au repos gardé en suivi.
    - Rejetées : « état distant gardé pendant un chargement » : c'est l'état actuel du partenaire, qu'il renvoie 10 fois par seconde ; « `IsGuardianShot` trop large » : seuls les tirs nommés `GuardianMini*Beam*` existent dans les paquets des Gardiens miniatures.
- Relais : `BOMB` (15 valeurs), 121/121 essais.
- **Rayons de Gardien** (`enemy_life.cpp`) :
  - le tir suivi n'est plus seulement `GuardianBeam` : aussi `GuardianBeamCannon`, `GuardianBeam_RemainsWind` et les tirs des Gardiens miniatures (`GuardianMiniBeam*`, `GuardianMiniLineBeam*`, `GuardianMiniFinalBeam*`, noms relevés dans leurs paquets) ;
  - un rayon à moins de 1 m de son Gardien est au repos (`gm1` : les `GuardianMiniLineBeam_Junior` d'un Gardien miniature endormi sont exactement à sa position) et n'est jamais retiré.
  - `gm2` (sanctuaire 122) : les Gardiens miniatures ne sont pas suivis par le mod (aucune position d'ennemi échangée) ; aucun tir n'est retiré, aucune régression vue.
  - **Non vérifié** : le tir du Gardien volant et celui des Tourelles (leurs paquets ne nomment pas leur tir ; ils n'ont pas tiré pendant les essais).
- Preuves : `docs/evidence/2026-11-21_bombes_bm2-bm4.log`, captures `2026-11-21_bombes_*.png` (J1 à gauche, J2 à droite).

### 5.98 Ganon bête du Fléau : combat final à deux (2026-11-21, essai `bf1`, Eden) - [V] image et journaux

- Enchaînement complet depuis le Sanctum, sans drapeau posé à la main :
  - les 4 Fléaux tués chez J1 meurent chez J2 ;
  - Ganon (`Enemy_Ganon` 067c1183) tué chez J1 après sa présentation : `8000 -> 0 (annonce par l'autre joueur)` chez J2 ;
  - chaque jeu pose lui-même `LastBossGanonBeastGenerateFlag` (462b092f, `0 -> 1`) et retire `LastBossIncompleteGanonGenerateFlag` (f32b647f) ;
  - les deux jeux arrivent dans la plaine d'Hyrule, à cheval, avec l'arc de lumière remis par Zelda, au même moment (image).
- `Enemy_GanonBeast` (9b3e2eff, 8 points de vie) :
  - au départ, la copie de J1 est à 182 m de celle de J2 (« celle de J2 est près de nous : suivie ») ; J1 suit ensuite la copie de J2, relevée au même endroit des deux côtés (-254 ; 123 ; 560) ;
  - séquence `WaitThreat` rejouée chez J1 ;
  - tuée chez J1 (`weaken 200 0`) : chez J2 `8 -> 0 (annonce par l'autre joueur)` ;
  - les deux jeux jouent la même fin, la bête vaincue puis Zelda qui scelle Ganon (images à 30 s d'intervalle).
- **Non vérifié** :
  - la vraie mise à mort à l'arc de lumière (points faibles), ici remplacée par l'outil d'essai ;
  - le générique et l'état de la sauvegarde après la fin.
- Preuves : `docs/evidence/2026-11-21_ganon-bete-du-fleau_bf1.log`, captures `2026-11-21_ganon-bete-du-fleau_J1-J2_*_bf1.png` (J1 à gauche, J2 à droite).

### 5.97 Ramassage simultané : le doublon est retiré ; annonce « détruit » vérifiée (2026-11-21, essais `gd11` à `gd13`, Eden, relais `--lag 2500`) - [V] image et journaux

- **Annonce « détruit »** : [V] `gd11`. L'outil d'essai `-DCOOP_TEST_DESTROY` détruit la copie d'arme du partenaire 5 s après sa création, comme une arme qui brûle. Chez J2 : `disparu a 2.8 m sans entrer dans l'inventaire (1 -> 1) : detruit -> annonce` ; chez J1 : `detruit ... par le joueur 2 -> notre copie retiree`. La hache a disparu des deux mondes. C'est une destruction simulée, pas un vrai feu.
- **Ramassage simultané** :
  - Trouvé `PauseMenuDataMgr::removeItem` (main+0xd93320) : fonction qui cite « PouchDelete » et appelle `saveToGameData`, désassemblée en 1.9.0. Sa séquence suit la décompilation : verrou ; premier objet de ce nom non équipé (+0x24) ; pile `CanStack` (0x9b44906f) de valeur ≥ 2 : valeur − 1 ; sinon destruction (main+0xd95d0c) ; `reportDebug("PouchDelete")` ; `saveToGameData`.
  - Règle : celui qui a lâché l'objet le garde ; l'autre retire de son inventaire la copie qu'il vient de ramasser.
  - Pour une arme, l'objet précis arrivé au ramassage est connu par son adresse. `removeItem` prend le premier non équipé de ce nom : on échange d'abord durabilité et bonus, sous le verrou du jeu.
  - Cas couverts : les deux annonces se croisent ; ou l'annonce de l'autre arrive alors que notre copie vient de disparaître sans être encore comptée (`m_PeerPicked`).
- [V] Herbe d'Hyrule (`gd11`) : J2 passe de 1 à 2 au ramassage, `DOUBLON, notre exemplaire retire` ; le menu montre ×1 (image).
- [V] Torche (`gd12`, puis `gd13` après les relectures) : J2 passe de 1 à 2 torches, `retire de l'inventaire (objets 35 -> 34)` ; le menu montre une seule torche (image).
- Relectures :
  - **Codex, 2 remarques P2 retenues** : historique des ramassages vidé au chargement ; références des autres doublons en attente mises à jour après l'échange.
  - **Gemini, 9 remarques.**
    - Retenues :
      - annonce reçue pendant le délai de l'inventaire (`m_PeerPicked`) ;
      - arme précise introuvable : on retire quand même une arme de ce nom ;
      - échange sous verrou ;
      - succès vérifié ;
      - compteur non signé.
    - Rejetées après vérification :
      - « SafeString fausse » : même construction que pour ajouter un objet, et le retrait a marché en jeu ;
      - épée de légende : ne se lâche pas, drapeau exclu ;
      - « double appel » : une entrée annoncée est déjà vidée.
- Limite : si le joueur avait les mains vides, le jeu équipe l'arme ramassée. Un doublon ne peut alors pas être retiré (retirer une arme équipée : trop risqué) ; c'est journalisé.
- Preuves : `docs/evidence/2026-11-21_objets-au-sol-doublon_gd11-gd12.log`, captures `2026-11-21_objets-au-sol_doublon-*.png`.
- Preuves :
  - `docs/evidence/2026-11-21_objets-au-sol-bonus_gd7.log`, captures `2026-11-21_objets-au-sol_bonus_*_gd7.png` ;
  - `2026-11-21_objets-au-sol-sauvegarde_gd10.log` ;
  - `2026-11-21_objets-au-sol_bonus-perdu-apres-rechargement_avant-correctif_gd9.png` et `..._bonus-garde-apres-sauvegarde-et-rechargement_gd10.png`.
- Preuves : `docs/evidence/2026-11-19_objets-au-sol_gd1.log` et les captures `2026-11-19_objets-au-sol_*_gd1.png`.

### 5.93 Ennemis sous latence simulee ; bilan periodique des roles (2026-11-19, essais `lt1`, `lt2`, Eden) - [V] journaux

- Relais `--lag 200 --jitter 80` (200 a 280 ms par ligne, ordre garde), groupe de Lezalfos et d'Octoroks volants pres de (-2660 ; -880), joueurs a ~6 m l'un de l'autre. [V] `lt1` : positions ramenees, ecart median 0,22 a 0,66 m (1,48 m au plus) ; un seul changement de role par ennemi ; sequences rejouees (10 chez J1, 40 chez J2) et attaques de la copie suivie bloquees (7 et 34). Rien a corriger.
- Ecart pantin / vrai partenaire : `lu`/`pos` du pantin a moins de 0,4 m de sa cible dans tous les essais du jour. Les 4,2 m vus en gl1 venaient de deux listes d'acteurs prises a ~5 s d'intervalle pendant que J2 etait projete : artefact de mesure.
- Outil de diagnostic (build a jouer comprise) : les changements de role ne sont journalises que 60 fois par session ; `enemy_life.cpp` ecrit maintenant toutes les 900 images `ennemis : bilan N suivi(s), M fait(s) foi chez nous, K changement(s) de role ... rayon(s) de Gardien retire(s)`. [V] `lt2` : J1 `0 suivi(s), 3 fait(s) foi`, J2 `3 suivi(s), 0 fait(s) foi` (12 changements a l'arrivee, puis 0).
- Piege d'essai : `tp` refuse au-dela de 250 m (point de chargement des sauvegardes d'essai maintenant en (-2900 ; -560)) ; passer par (-2800 ; -700).

### 5.92 Heure : ecart tolere ramene de 8 a 4 minutes de jeu (2026-11-19, essai `tm1`, Eden) - [V] journaux

- Vu a l'image (`gl1`) : horloges 06:00 PM chez J1, 05:55 PM chez J2. Mesure dans les journaux (`monde: ok ... heure=` local contre heure recue de la session, chez celui qui la recoit, hors phase de chargement) : ecart median 0,13 a 0,30 unite (`wa2`, `gl1`, `gl5`, `gl6` ; 1 unite = 4 min), 90e centile 0,14 a 0,37. L'horloge du jeu s'affiche par pas de 5 min : un ecart d'environ 1 min suffit a montrer 5 min de difference. Pas de defaut de synchro.
- Changement quand meme (`world_sync.cpp`, `MaxDrift` 2 -> 1) : borne le pire cas a 4 min au lieu de 8. [V] `tm1` (5 min en jeu) : 2 recalages chez J2 comme avant, ecart median 0,04, 90e centile 0,07 ; aucun effet de bord vu dans les journaux.

### 5.91 Rayon des Gardiens : il visait les deux joueurs a la fois (2026-11-19, essais `gl1` a `gl5`, Eden) - [V] journaux et image

- Vu (`gl1`, image, Gardien `Enemy_Guardian_A` e0fd0fdd pres du sanctuaire 073) : chaque jeu garde l'IA de ses ennemis ; la copie suivie du Gardien tirait sur son propre Link. J1 a 15 m faisait foi, J2 a 18 m suivait : le rayon a touche J2 (explosion, Link a terre, herbe en feu, capture `2026-11-19_rayon-gardien_avant_gl1.png`) pendant que le Gardien de J1 visait J1. Pour les Bokoblin, le blocage des sequences d'attaque de la copie suivie suffit ; le Gardien ne passe presque pas par les sequences (5.74).
- Le tir est un acteur `GuardianBeam` (liste des acteurs des deux mondes en gl1). `gl3` : il en existe une reserve au repos en (0, 0, 0) (11 chez J1 des le chargement) ; seul un rayon tire a une vraie position.
- Correctif (`enemy_life.cpp`, `HandleBeams`) : a chaque image, un `GuardianBeam` qui n'est pas en (0, 0, 0) est attribue au Gardien (`Enemy_Guardian*`, moins de 120 m) le plus proche ; si c'est une copie suivie, il est retire (`BaseProc::deleteLater`, deja utilise pour les objets). Seul le joueur qui fait foi (le plus proche) peut donc etre touche.
- [V] `gl4` : 4 rayons retires chez J1 et 1 chez J2, chacun pendant que ce joueur suivait (`tir de la copie suivie e0fd0fdd (a 3.8 m du rayon) retire`) ; ensuite le Gardien de J1, redevenu celui qui fait foi, tire encore et touche J1 (image) : la reserve de rayons n'est pas cassee ; aucun plantage. `gl5` : J1 suit, le Gardien le vise (point rouge) sans le toucher, 1 rayon retire (capture `2026-11-19_rayon-gardien_apres_gl5.png`).
- **Defaut trouve et corrige en passant (gl4)** : avec les deux joueurs a ~11 et ~13 m, chacun suivait la copie de l'autre : celui qui suit n'envoie plus rien, chacun comparait sa distance a une distance perimee de l'autre ; plus personne ne faisait foi pendant ~3 s (et avec le correctif ci-dessus, aucun rayon n'aurait ete tire). Nouveau message `EDST <hachage> <distance>` (relais : `tools/relay.py`, essais `test_relay.py` 113/113) : celui qui suit annonce sa distance chaque seconde ; si l'autre annonce qu'il suit aussi, le plus petit identifiant fait foi. [V] `gl5` : un seul changement de role chez chacun pendant l'essai (gl4 : des dizaines, `on suit` / `fait foi` en alternance).
- Un plugin plus ancien ignore `EDST` (pas de changement de version du protocole).
- Relecture Codex (2026-11-19, `review` sur le diff) : 2 remarques, retenues et corrigees. (1) Le tireur etait recalcule a chaque image d'apres la position du rayon : avec deux Gardiens proches, un tir legitime pouvait etre attribue en vol a l'autre et retire. Le tireur est maintenant fixe a la premiere image ou le rayon est vu tire (table `s_BeamTracks`). (2) Les adresses des rayons retires restaient marquees : un rayon suivant a la meme adresse aurait echappe au retrait. Une entree disparait des que son rayon n'est plus vu tire.
- [V] `gl6` (code corrige) : J1 a ~10 m fait foi, J2 suit ; J2 rapproche (8,7 m contre 17,7 m) devient celui qui fait foi. Journaux : le tir de la copie de J2 pendant qu'il suivait retire (n.1 chez J2) ; ensuite 4 tirs de la copie de J1 (qui suit) retires, les tirs de J2 gardes ; tireur releve a 3,8-3,9 m du canon a chaque fois ; aucun plantage. Image (`2026-11-19_rayon-gardien_apres_gl6.png`) : J2 touche (explosion), J1 vise (trait rouge, eclair bleu au tir) jamais touche.
- [V] Non-regression `ne1` (meme build, groupe de Lezalfos et d'Octoroks volants pres de (-2670 ; -893)) : positions ramenees a 0,2-0,6 m, sequences rejouees (dont `ArrowReload`, `ArrowDraw` d'un Lezalfos archer), attaques de la copie suivie bloquees (22 chez J2), 1 a 3 changements de role par joueur en ~2 min, aucun plantage. Le camp de Bokoblins de cq5 est vide dans ces sauvegardes (nettoye en cq5/cq6). Preuve : `docs/evidence/2026-11-19_non-regression-ennemis_ne1.log`.
- Gardien decrepit `6f659549` (`gs3`, J1 a 27 m mais 14 m plus haut) : ni active ni tir vu. Gardien volant `d2ac17e9` (`gs1`, `gs2`) : patrouille a 85-97 m, aucun tir.
- Non verifie : Gardiens volants, Gardiens decrepits et Tourelles (meme acteur `GuardianBeam` ? non vu) ; plusieurs Gardiens qui tirent en meme temps pres l'un de l'autre (le rayon est attribue au plus proche). Preuve : `docs/evidence/2026-11-19_rayon-gardien_gl3-gl5.log`.

### 5.90 Partenaire loin : son personnage detruit des sa creation (2026-11-19, `wa1`, `wa2`, Eden) - [V] corrige par les journaux

- Vu (releve des journaux de tous les essais recents, `build/runs/*_game*.txt`) : le personnage du partenaire est detruit par le jeu juste apres sa creation chaque fois qu'il est cree a 140-190 m du joueur (rn5 a rn12, rt12, cq2 a cq6, rb1 a rb5, wa1 : 5 a 10 destructions rapides par essai depuis l'attente croissante de 5.87, des centaines avant) ; jamais quand les joueurs sont proches. La sixieme creation de wa1 n'etait pas vivante non plus (journal limite apres 5). C'est la cause de 5.87 et des `retire` repetes des armes (5.89).
- Cause probable : l'entree ActorInfo de `CoopPlayer` (copiee du moine `Npc_DungeonPriest001`) n'a pas de `traverseDist`, que portent les acteurs du jeu (80 pour une arme, 150 pour un Bokoblin, 200 pour la plupart des PNJ, 99999 pour les Fleaux ; releve de `ActorInfo.product.sbyml` 1.9.0). Je ne peux pas confirmer la valeur par defaut du jeu ni le code qui retire l'acteur ; seul l'essai ci-dessous le montre.
- Correctif (`tools/build_puppet.py`, `TRAVERSE_DIST`) : `traverseDist` = 99999 sur l'entree du pantin, donc aussi ses copies, ses pieces d'armure et ses armes.
- [V] `wa2` (memes sauvegardes que wa1, joueurs a 141 m, sans changement du plugin) : une seule creation chez chacun, puis `vivant etat=1` tout l'essai (14 bilans chez J1, 13 chez J2), aucune destruction ; wa1 (avant) : 5 destructions rapides chez chacun. Preuve : `docs/evidence/2026-11-19_pantin-distance-traverseDist_wa1-wa2.log`. L'attente croissante de 5.87 reste en place, par securite.
- Non verifie : distances bien plus grandes (le pantin y est de toute facon trop petit pour etre vu) ; a l'image a 141 m.

### 5.89 Arme du partenaire : bras de Bokoblin qui flotte (2026-11-17, vu a l'image en `rb2` a `rb5` ; corrige le 2026-11-19, `wa1`) - [V] corrige, vu a l'image

- Vu : J2 porte `Weapon_Sword_019` (874ed0da ; journal de J2 : `position dans le repere de Link (-0.18, 1.53, -0.14)`, comme son fourreau). Chez J1, la copie `CoopWeapon_Stal_Bokoblin_Junior_Arm_Left` flotte a l'horizontale a hauteur de tete, a cote du pantin, au lieu d'etre dans son dos (captures `2026-11-17_arme-partenaire_bras-bokoblin-*.png`). Les autres armes ont ete vues bien placees (README).
- Cause (paquets de la RomFS 1.9.0 de l'utilisateur, lus le 2026-11-19) : `Weapon_Sword_019`, `Weapon_Sword_020` et `Weapon_Lsword_019` (etiquette `BoneWeapon`) ont un modele a squelette et leur propre liste de sequences (`Break`, `Equiped`, `Null`). `Equiped` joue le clip `Arm_L_Weapon` de `<arme>_Animation`, qui replie le bras. Notre copie avait les sequences du pantin (clips de Link, sans effet sur ce squelette) : le bras restait dans sa pose de repos, tendu a l'horizontale.
- Correctif (`tools/build_puppet.py`, `bone_pose`) : pour ces trois armes (arcs ecartes : `Weapon_Bow_027` est aussi `BoneWeapon` mais joue l'animation commune des arcs), la copie `CoopWeapon_` a sa propre liste : l'animation de l'arme et une sequence `Wait` (celle que joue l'IA du moine) -> le `.bas` `Equiped` du jeu. Tailles : celles de la liste et du `.bas` de l'arme. Aucun changement du plugin.
- [V] `wa1` (Eden, t_sw1/t_sw1b, les deux portent le bras) : chez J1, le pantin de J2 porte le bras en diagonale dans le dos, main vers le bas (capture `2026-11-19_arme-partenaire_bras-bokoblin-corrige_vu-par-J1.png`) ; chez J2, idem pour le pantin de J1, a cote du vrai Link (`..._vu-par-J2.png`). La main du bras du pantin semble un peu plus basse que chez le vrai Link (pantin a moitie dans le sable ou l'eau peu profonde ; je ne peux pas confirmer l'ecart). `Weapon_Sword_020` et `Weapon_Lsword_019` : non verifies a l'image (non portes). Puis (outil d'essai `-DCOOP_TEST_WPN_AS=1|2`, `weapons.cpp` : le bras de Bokoblin porte est annonce au partenaire sous le nom de l'autre bras, meme pose) : [V] `wa3` bras de Lezalfos (`CoopWeapon_Weapon_Sword_020` cree chez les deux) en diagonale dans le dos du pantin, main a la hanche (capture `2026-11-19_arme-partenaire_bras-lezalfos_vu-par-J1_wa3.png`) ; [V] `wa4` bras de Moblin (`CoopWeapon_Weapon_Lsword_019`) replie et accroche dans le dos, son bout descend jusqu'aux pieds (capture `..._bras-moblin_vu-par-J1_wa4.png`). Pose exacte d'une arme a deux mains vraiment portee : non verifiee (l'essai reprend la pose du bras de Bokoblin).
- Les `retire` repetes (14 en rb5) : ce ne sont pas les armes. Journal `wa1` : chaque `retire` suit `acteur distant : l'acteur n'est plus valide` (pantin detruit puis recree, 5.87) alors que J2 etait a 140 m ; une fois J2 pose pres de J1, plus aucun. Preuve : `docs/evidence/2026-11-19_bras-bokoblin-wa1.log`.
- Outil : `tools/capture_dd.py` se replie sur la copie d'ecran GDI (PIL `ImageGrab`) quand dxcam ne rend rien (ecran virtuel Parsec, constate le 2026-11-19 ; images verifiees a l'oeil).

### 5.88 Boss des Creatures divines (Fleaux) : premier essai (2026-11-17, `rb1`, Eden) - [?] non concluant

- Donnees (cartes des paquets Remains*, `tools/list_pack_map.py`) : Medoh `Enemy_SiteBoss_Bow` (0 ; 24,2 ; 23,5, HashId 2684730666 = a005bd2a), Ruta 2 x `Enemy_SiteBoss_Spear`, Rudania `Enemy_SiteBoss_Lsword`, Naboris `Enemy_SiteBoss_Sword`. Medoh : boss cree par `LinkTagAnd` #3935500389, entrees `Appear_PGanonWind` (89ebcdcd) ET `Appear_PGanonAgain` (2cd9da73) ET NON `Die_PGanonWind` (e08dcc05) ; sa mort envoie l'evenement `Demo712_0` (entree `Die`).
- Prefixe `Enemy_` : la vie partagee et le retrait apres defaite (groupe des ennemis) les concernent donc deja, sans traitement particulier ; non essaye.
- `rb1` (`-DCOOP_TEST_SETLOCAL=0x89ebcdcd -DCOOP_TEST_SETLOCAL2=0x2cd9da73 -DCOOP_TEST_SETLOCAL_ALL`) : [V] chez les deux, `Enemy_SiteBoss_Bow` (a005bd2a), `_R` (86fbcf04) et des `_ChildDevice` existent. Joueurs poses a 17 m : boss et Gardien voisin restent a l'etat 0 (vie non lisible par `LogEnemyLife`, qui demande l'etat 1) ; `Demo025_0` demande au chargement ; la derniere demande `life` n'a pas ete traitee (jeu en pause ou dans un evenement ?). Sans image (affichage en veille), je ne peux pas confirmer l'etat du jeu. A refaire avec l'ecran. Preuve : `docs/evidence/2026-11-17_fleau-medoh-rb1.log`.
- Avec l'ecran (`rb2` a `rb5`) : le jeu n'etait pas en pause ; le boss cree par les drapeaux d'apparition reste invisible et a l'etat 0 : il attend l'evenement de l'unite centrale. Unite centrale (`RemainsClearTerminal`, (0 ; 17,8 ; 22)) : `A Examine` -> evenement `Demo044_0` / `ClearRemainsWind` (verifie dans `Event/Demo044_0.sbeventpack` : lit `Access_AllTerminalWind`, `Counter_TerminalWind`, les terminaux `RemainsTerminal00..04`, `Appear_PGanonWind`, puis `Remains_StartBossSeq`).
  - `rb3` (`Access_AllTerminalWind` c1959ed3 pose) et `rb4` (+ `Counter_TerminalWind` 978537d6, deja a 5 dans la sauvegarde ; nouvel outil `-DCOOP_TEST_SETINT=0x.. -DCOOP_TEST_SETINT_VALUE=n`) : `Sheikah Slate authenticated.` puis `Unable to activate main control unit. Unactivated terminals remain.` (capture).
  - `rb5` (+ les 5 terminaux de type 0 de la carte : f12238cd, f89e7227, 814048a3, 8e1c9b59, 522c9804 ; nouvel outil `-DCOOP_TEST_SETLOCAL_LIST=0x..,0x..`) : plus d'invite `Examine`, A ne lance rien. Poser ces drapeaux a la main ne reproduit pas l'etat du jeu apres les terminaux (je ne peux pas dire ce qui manque).
  - Conclusion : le combat contre un Fleau demande une vraie progression (les 5 terminaux actives en jeu). Non essaye ; a faire en vraie partie ou avec une sauvegarde arrivee a l'unite centrale. Preuves : `docs/evidence/2026-11-17_fleau-medoh-rb2-rb5.log`, captures `2026-11-17_medoh-unite-centrale*.png`.

### 5.87 Personnage du partenaire recree en boucle (2026-11-17, essais `cq1`, `rn5` a `rn10`, Eden) - [V] corrige par les journaux

- Vu : depuis `cq1`, la sauvegarde d'essai de J2 recharge en (-2877,96 ; 273,36 ; -574,91) (point de l'outil `tp` d'essai, sauvegarde automatique du jeu). Chez les deux, le personnage du partenaire est detruit par le jeu juste apres sa creation (`deplacement par le corps physique -> code -11`, puis `l'acteur n'est plus valide`) et recree a l'image suivante : 400 a 830 fois par essai (`rn5` a `rn9`). `rn9` : J2 finit par planter (lectures et ecritures memoire invalides par centaines de milliers, chaines du journal corrompues).
- Cause de la destruction : non trouvee (je ne peux pas confirmer). Correctif (`remote_actor.cpp`, etat `Alive`) : une destruction moins de 90 images apres la creation compte comme rapide ; tant qu'elles se suivent, attente avant de recreer de 30, 60, 120 ... images, 900 au plus ; journal limite.
- [V] `rn10` (memes sauvegardes) : 5 destructions rapides chez chacun (attente 30 -> 480 images), puis plus aucune ; aucune erreur memoire, essai complet sans plantage.

### 5.86 Vah Rudania : repose apres chute, Rudania partagee (2026-11-17, essais `rf2` a `rf6`, Eden) - [V] par les journaux ; defaut de renvoi corrige (`rf8`)

- Outils d'essai : `-DCOOP_TEST_ROT_ALL` (suit toutes les Creatures, Rudania comprise) ; sous `-DCOOP_TEST_LOG_ROTTAG`, matrices de `DgnObj_IbutsuFireBody/Head/Tail_A_01` et de `DungeonRotateTagRemainsFire`, et journal de `RemainsFire_RotateTo0` (e67730e2) / `RotateTo90` (6bfb900c) a chaque image.
- `rf2` : pose finale identique chez les deux (`[0 -1 0 8 | -1 0 0 8 | 0 0 -1 0]`). J1 (rotation du jeu, 0,45 degre par image) tombe une fois et revient en (0,32 ; 14,95 ; 77,14) ; J2 (rattrapage a 0,15 degre par appel) reste colle au sol jusqu'a 90 degres, puis boucle de `Demo048_0` en (-8,85 ; 8,03 ; 69,5).
- Passe 1 (`rf3`) : pas de rattrapage = vitesse visee de l'action (+0x88, bornee a 1 degre) ; journal `pas de rattrapage 0.450 degre par appel`. J2 glisse et tombe en meme temps que J1, mais revient toujours en (-8,83 ; 8,07 ; 69,5) : 7 `Demo048_0` dans la premiere minute, 25 avant l'arret du jeu (J1 : 1). La vitesse n'etait pas la cause.
- Carte `RemainsFire_Static` (lue dans `build/romfs-1.9.0/Pack/RemainsFire.pack`) : `PlayerSetComebackPositionTag` (0 ; 24,5 ; -68,5) et (0 ; 15 ; 77, AngleY 180) crees par `LinkTagOr` #3622630994, dont les entrees sont deux `LinkTagAnd` a `SaveFlag` `RemainsFire_RotateTo0` / `RotateTo90` (sans autre entree) ; le meme `LinkTagOr` retire par `LinkTagNAnd` #3093087858 deux `PlayerForbidComebackTag`. `DungeonRotateTagRemainsFire` n'a pour entree qu'un `LinkTagAnd` #3518347084 sans entree.
- [V] `rf4`, chez J1 : `RotateTo90` passe a 1 a l'image 10315 (commande) et a 0 a l'image 10515, soit 200 images = 90 degres / 0,45.
- Passe 2 (`rf4`) : chez J2, ecriture directe de `RotateTo0/90` (`flags::SetLocalState`) pendant le rattrapage. Journal : `drapeau 6bfb900c pose (ok)`, `RotateTo90 = 1` avant la premiere chute ; J2 boucle quand meme (9 `Demo048_0` dans la premiere minute, 12 avant l'arret du jeu ; J1 : 1 ; meme point (-8,83 ; 8,07 ; 69,5)). Defaut secondaire vu : la cible recue est l'angle intermediaire de J1, d'ou `RotateTo0` pose d'abord. Supposé, non vérifié : le `LinkTagAnd` ne relit pas son `SaveFlag` en cours de partie ; chez J1, c'est le signal de l'appli de la tablette qui l'allume et le drapeau n'en est que la trace.
- Regle des deux passes atteinte (commit e502011 : Rudania exclue, passe 2 retiree, copie hors depot `codex-partage/rudania-rf3-rf4.patch`). L'utilisateur a autorise une 3e passe (« Oui, essaie »).
- Passe 3 (`beast_rotate.cpp`, `Beasts[].m_Safe`, `Rescue()`) : pour Rudania seulement, rattrapage a la vitesse du jeu (+0x88, comme rf3) et repose apres chute chez celui qui suit. Chaque pas de rattrapage ouvre une fenetre de 30 s ; un `Demo048_0` local (nouvelle fonction `cutscene::PlayedLocallySinceMs`, sur la liste des evenements locaux deja tenue) arme la repose ; le retour au point sur du jeu se voit comme un saut de plus de 20 m ; Link est alors pose au point sur de la carte le plus proche, 0,5 m au-dessus, par `warp::PlaceAt` (nouvelle, meme `Place()` que la teleportation vers le partenaire : corps Havok verifie, 10 ecritures). Au plus 4 reposes par fenetre ; rien si le jeu l'a deja remis a moins de 3 m d'un point sur. Liste du module : Medoh, Ruta, Rudania ; Naboris toujours exclue.
- [V] `rf5` (sans `-DCOOP_TEST_ROT_ALL`) : J1 tourne a 90 degres ; J2 `chute (Demo048_0) dans RemainsFire en (-13.30, -17.90, 69.80), repose armee` -> `retour au point sur du jeu vu, (-13.30, -103.62, 69.80) -> (-8.80, 8.07, 69.50)` -> `teleportation (repose apres chute) : ... vers (0.00, 15.50, 77.00)` -> `arrivee`. Un seul `Demo048_0` chez chacun ; J2 reste en (0 ; 14,95 ; 77) pendant plus d'une minute (J1 en (0,32 ; 14,95 ; 77,14)). Matrices finales identiques.
- [V] `rf6` (appli de Rudania chez les deux, `-DCOOP_TEST_SETLOCAL_ALL`) : meme repose chez J2 (une chute). Puis J2 commande le retour a 0 degre (MOINS, A, stick a gauche 1 s, A, B ; sans le stick, le jeu de J2 pose `RotateTo90` une image et rien ne bouge) : `mouvement local 90.00 -> 89.55`, `RotateTo0` 1 pendant 200 images ; J1 suit (`angle rejoint 0.00`, `masque 2 -> 0 -> 1`), sans chute.
- **Defaut trouve** (`rf6`, corrige plus bas) : apres son `angle final envoye 0.00`, J2 recoit l'angle 90 de J1 (`angle recu, rattrapage 0.00 -> 90.00`) et y retourne ; fin : J1 a 0 degre, J2 a 90, plus aucun renvoi. Cause probable (lue dans le code, pas mesuree) : J1, qui avait commande, renvoie son angle toutes les `ResendEvery` (120) images tant que `m_Mine` ; un renvoi parti juste avant qu'il suive arrive chez J2 pendant son mouvement et devient sa cible (J1 a la priorite, numero plus petit) ; la cible n'est invalidee qu'au debut du mouvement. Touche le meme chemin pour toutes les Creatures (pas vu en `rt8`, Medoh). Piste : pendant notre mouvement, ignorer un angle recu identique au dernier recu du meme joueur (renvoi, pas mouvement).
- [V] `rt11` (non-regression Medoh, apres 23ac9cc) : J1 `mouvement local`, `angle final envoye 25.00` ; J2 `angle rejoint 25.00`, `drapeaux d'etat RemainsWind recopies (masque 0 -> 2, 3/3)` ; ni `pas de rattrapage` ni repose (Medoh n'a ni vitesse du jeu ni points surs) ; aucun `Demo048_0`.
- Correction du defaut de renvoi (`DrainIncoming`, demandee par l'utilisateur, « Oui, corrige ») : (1) pendant notre mouvement et sa priorite, un angle recu egal (a `Epsilon` pres) au dernier recu du meme joueur est un renvoi, ignore (`renvoi d'un ancien angle ignore`) ; la cible garde son angle quand notre mouvement l'invalide, d'ou la comparaison. (2) Des qu'un angle du partenaire est accepte et que nous ne bougeons pas, `m_Mine` passe a faux : nous cessons de renvoyer notre ancien angle (avant : renvoi continue tant que nous ne suivions pas, par exemple hors de la Creature).
- `rf7` : non concluant, J2 sans l'appli de Rudania (`-DCOOP_TEST_SETLOCAL_ALL` oublie) ; sa commande ne fait rien.
- [V] `rf8` (meme scenario que `rf6`, appli chez les deux) : J1 incline a 90 (`mouvement local`, une chute chez chacun, repose de J2) ; J2 ramene a 0 (`angle final envoye 0.00`, `RotateTo0` 1 puis 0) ; J1 suit (`angle rejoint 0.00`, `masque 2 -> 0 -> 1`). Fin : matrices du corps identiques chez les deux, `[-1 0 0 0 | 0 1 0 0 | ...]` (0 degre). Aucun renvoi n'est arrive pendant le mouvement de J2 dans cet essai (0 `renvoi d'un ancien angle ignore`) : le chemin (1) n'est pas exerce, le resultat final est verifie, la course de `rf6` (qui depend du moment du renvoi) n'est pas reproduite.
- [V] `rt12` (apres 1658510 : renvoi, `AngleDiff`, Naboris) : Medoh, J1 incline a 25, J2 suit (`masque 0 -> 2`) ; J2 ramene a 0 (MOINS, A, stick a droite 1 s, A, B ; sans stick, rien), J1 suit (`angle rejoint 0.00`, `masque 2 -> 0`). Rudania, J1 tourne a 90, J2 suit, une chute, `repose apres chute` vers (0 ; 15,5 ; 77). Preuve : `docs/evidence/2026-11-17_non-regression-rt12.log`.
- Non verifie : images (captures impossibles, affichage en veille) ; une chute de J1 quand il suit (pas de chute en `rf6`) ; la branche (1) de la correction du renvoi.
- Preuves : `docs/evidence/2026-11-17_rudania-rf2-rf4.log`, `docs/evidence/2026-11-17_rudania-rf5-rf6.log`, `docs/evidence/2026-11-17_medoh-non-regression-rt11.log`, `docs/evidence/2026-11-17_rudania-renvoi-rf8.log`.

### 5.85 Inclinaison : Vah Ruta, Vah Rudania, Vah Naboris (2026-11-17, essais `rw1`, `rf1`, `rn1`, Eden) - [V] Ruta ; Rudania et Naboris exclues

- Paquets `Pack/RemainsWater|Fire|Electric.pack` extraits de la copie du jeu (`romfs-extract`). Applis de la tablette : `IsGet_App_WaterRelic` 75253bb4, `IsGet_App_FireRelic` 7532e9f2, `IsGet_App_ElectricRelic` 0c7b0a99 (posees par l'outil, `-DCOOP_TEST_SETLOCAL_ALL`). Etiquettes : Ruta `DungeonRotateTagRemainsWater` (trompe, IA `DungeonRotateTag4WaterApp`, action `DungeonRotate2Target`, derivee de `DungeonRotateBase`, angle aussi a +0x80 : main+0x6324cc-0x6324e0) plus des mecanismes `WaterChemical(B)` et `DungeonRotateTag` ; Rudania `DungeonRotateTagRemainsFire` (TiltAngle 90) ; Naboris plusieurs `DungeonRotateTagRemainsElec` (parties du corps) plus `Shuttle`, `Continue`. Toutes les actions `DungeonRotate*` appellent `DungeonRotateBase::calc_` puis `applyRotation` (7 appels dans le desassemblage).
- Module : ne suit plus que les etiquettes `DungeonRotateTagRemains*` (les mecanismes tournent seuls chez chacun) ; table locale 8, cibles 16 ; cache des proprietaires (adresse + HashId) : sans lui le journal du module saturait (essai `rw1` : 200 lignes « action ... suivie/ignoree »).
- Commande de la tablette : choisir la position au stick, A (selection), B (executer) ; Ruta : « Move Trunk », une dizaine de positions.
- [V] `rw1` Ruta : J1 leve la trompe ; relais `inclinaison de Creature divine ... = 79030d33 -0.28972 ... -0.39444` ; mini-carte de J2 : trompe levee comme chez J1 (captures). Journal du plugin muet (sature, corrige depuis).
- **Rudania exclue** (`rf1`) : J1 tourne de 90 degres, J2 suit (`angle rejoint 516353cc 90.00`, `drapeaux d'etat RemainsFire recopies (masque 1 -> 2)`) et son Link est bien emporte (position (-8,85 ; 8,03) = l'entree (0 ; 16,78) tournee de 90 degres autour du pivot (0 ; 8)), mais le sol devient un mur, il tombe et `Demo048_0` (`Demo_Abyss`, `Demo_PlayerRestart` : retour au point sur) le replace en boucle : J2 bloque. Chez J1 (rotation du jeu), une seule chute et retour normal. Supposé : point de retour lie a l'etat de rotation, mis a jour par le chemin du jeu et pas par notre `applyRotation`. A reprendre.
- **Naboris exclue** (`rn1`) : l'outil `goto_tp 9003` demande `MainFieldDungeon/RemainsElectric Entrance_1`, les deux jeux restent sur l'ecran de chargement plus de 4 min (heure figee). Non essayee.
- Suite (2026-11-17, `rn2` a `rn4`) : `Entrance_1` et `StartDemoEnter` existent pour `RemainsElectric` dans `Map/MainFieldDungeon/Static.smubin` (Bootup.pack, lu dans build/romfs-1.9.0). `rn2` (Eden, `Entrance_1`) et `rn3` (Eden, `StartDemoEnter`, nouvelle option d'essai `goto_tp 9003 1`) : chargement sans fin, journal d'Eden sans erreur apres la demande. `rn4` (Ryujinx, un joueur, copie `t_vz1`, sans `COOP_TEST_ROT_ALL` : le module de rotation ignore Naboris) : meme blocage, journal de Ryujinx sans erreur ni avertissement (seulement `Ptc Save`). Le blocage ne vient donc ni d'Eden ni du point d'entree ; cause non trouvee (jeu qui attend un etat de partie, ou effet du mod : je ne peux pas confirmer). Les trois autres Creatures se chargent par le meme chemin.
- **Cause trouvee (enquete Codex, verifiee)** : `game::ChangeStage` copiait la carte dans `s_Map[32]` ; `MainFieldDungeon/RemainsElectric` fait 32 caracteres, le jeu recevait `MainFieldDungeon/RemainsElectri` (journal `rn4` : `"Name": "RemainsElectri"`). Les trois autres noms font 28 ou 29 caracteres. Correctif : `s_Map[64]`, nom trop long refuse au lieu d'etre coupe, nom transmis journalise (`changement de scene transmis au jeu`). [V] `rn5` : `carte "MainFieldDungeon/RemainsElectric"`, les deux joueurs dans Naboris en (0 ; 72,18 ; 0) (`DungeonResetPosTag` de la carte en (0 ; 72,5 ; -1)).
- Naboris dans la carte `RemainsElectric_Static` : trois `DungeonRotateTagRemainsElec` (z = 25, 0, -25 ; `CtrlDgnRemainsElectricBodyPart` 0, 1, 2 ; HashId 4ba1a76b, 53ef2929, cb98e7f9 ; `TiltAngularSpeed` 0,5), suivies chez les deux (`rn5`). Drapeaux d'etat `RemainsElectric_Drum1/2/3Rotate0` (9cfbb6b2, 1274b151, dedeb1cf). [V] `rn5` : J1 tourne la partie 0 de 0 a -90 -> `Drum1Rotate0` 1 -> 0 chez J1, rien chez J2 : partie 0 <-> Drum1. Parties 1 et 2 <-> Drum2 et Drum3 : supposé (ordre), non essaye.
- Module (`beast_rotate.cpp`) : Naboris ajoutee a la liste ; `Beast::m_PartHash` (une entree par partie, un drapeau chacune) ; vitesse du jeu (0,5 degre par appel). [V] `rn6` : J1 -> -90, J2 `angle rejoint -90`, `drapeaux d'etat RemainsElec recopies (masque 1 -> 0, 1/1)`.
- Defaut trouve et corrige (`rn6`) : les tambours tournent sans butee et le jeu ecrit -180 comme 180 ; J1 -90 -> 180, J2 parti de -91 rejoignait 180 par l'ecart brut (+271 degres, dans l'autre sens). `AngleDiff` (ecart le plus court, `remainder` sur 2 pi) pour le pas, la cible atteinte et les renvois ; cible atteinte : valeur exacte de l'emetteur. [V] `rn7`, `rn8` : J2 suit -90 puis 180 sans anomalie, J1 suit J2.
- [V] `rn7` / `rn8` : J2 commande apres avoir suivi (il faut d'abord fermer un menu : B, puis MOINS, A, B ; sans B, sa commande ne fait rien), J1 suit ; fin : les deux a -90, aucun `Demo048_0`.
- **Defaut connu, non corrige** : la commande de celui qui a suivi part de sa propre base, pas de l'angle reel. `rn8` : J2 a 180 (deux quarts de tour suivis), sa commande vise -90 (0 - 90) et fait 270 degres au lieu de 90 ; J1 suit le meme chemin, les deux finissent pareil. Mesure (`-DCOOP_TEST_LOG_ROTTAG`) : le champ `+0xd8` de l'action est bien la cible pendant un mouvement (J1 : -90 puis -180) et vaut 0 a la fin ; l'aligner chez celui qui suit (essai rn8) ne change pas la cible suivante : la base est gardee ailleurs (je ne peux pas confirmer ou). Ecriture retiree, relevé garde sous `COOP_TEST_LOG_ROTTAG`. Deux passes sur ce point (repli d'angle, cible +0xd8).
- **Corrige** (3e passe, « Continue » de l'utilisateur apres la question) : la base est un compteur de la tablette. Enquete Codex (lecture seule, image 1.9.0 partagee dans `codex-partage/`), verifiee par Claude au desassemblage (capstone) : `UI = *(main+0x1e17020)` ; compteur `int` a `UI+0xd54+4*tambour` ; choix d'un quart de tour `main+0xdf32d4` (`q = q > 2 ? 0 : q+1`) ; lecteurs `main+0xe80470/b0/f0/0x530` (q == 0/3/2/1) ; IA `DungeonRotateTag4ElecApp` `main+0x838e08` (tambour lu par `IA+0x38`) et conversion `main+0x838eb8..0x838f04` : q 0 -> 0, 3 -> 90, 2 -> 180, 1 -> -90 degres (`IA+0x48`, code `IA+0x50`). `Beast::m_Part` ; chez celui qui suit, a l'angle rejoint sur un quart de tour exact, compteur pose dans le fil du jeu (`tablette, tambour 0 : quart de tour a -> b`). [V] `rn10` : J2 suit -90 (0 -> 1) et 180 (1 -> 2), commande : 180 -> 90 (un quart) ; J1 suit (2 -> 3), commande : 90 -> 0 (un quart) ; J2 suit (3 -> 0, `masque 0 -> 1`). Aucun `Demo048_0`.
- Memoire de commande de l'IA (`IA+0x4c`, derniere position traitee, comparee a la nouvelle demande `main+0x838e44`, egale -> ignoree) : `action+0xd0` (DynTargetAng) ne pointe pas sur `IA+0x48` (relevé rn9/rn10). Relecture adversaire Codex (apres b13492c) : scenario confirme (suivre -90, 180, 90 puis demander 0 : ignore). Corrige par un crochet sur `DungeonRotateTag4ElecApp::calc_` (main+0x838de8 : prologue `stp x29, x30` ; seul pointeur vers elle a main+0x1c51e68 ; la fonction precedente remet +0x48/+0x4c/+0x50 a zero) : quand OnFrame pose le compteur de tablette, le code de position correspondant est mis dans `IA+0x4c`/`+0x50` et la cible en degres dans `+0x48`, avant le calc_ du jeu. [V] `rn12` : J1 commande 3 quarts (-90, 180, 90), J2 suit (`IA de Naboris, tambour 0 : derniere commande 0 -> 3 -> 2 -> 1`), J2 commande : `90.00 -> 0` (un quart), J1 suit (compteur 3 -> 0, IA 1 -> 0). Aucun `Demo048_0`, aucune erreur memoire. Preuve : `docs/evidence/2026-11-17_naboris-ia-rn12.log`.
- Autres points de la meme relecture, retenus et corriges (non essayes en jeu un par un) : repose de Rudania annulee si l'etiquette de rotation qui a ouvert la fenetre n'existe plus (changement de carte) ; `m_PendingQuarter` annule au debut d'un mouvement local et non pose pendant notre mouvement ; renvoi ignore : ses drapeaux d'etat plus recents gardes ; `s_Frames` atomique (course avec `DrainIncoming`). Rien de rejete.
- [V] `rn11` : choix du tambour sur la carte de la tablette au stick (MOINS, puis bas : tambour 1 ; haut : tambour 2 ; haut deux fois : tambour 3 ; puis A, B). J1 tourne `53ef2929` -> `Drum2Rotate0` (1274b151) 1 -> 0 ; `cb98e7f9` -> `Drum3Rotate0` (dedeb1cf) 1 -> 0. Chez J2 : `drapeaux d'etat RemainsElec recopies (masque 1 -> 0)` et `tablette, tambour 1/2 : quart de tour 0 -> 1`. Les trois tambours sont donc verifies. Preuve : `docs/evidence/2026-11-17_naboris-tambours-rn11.log`.
- Le partage vaut donc pour les quatre Creatures. Preuves : `docs/evidence/2026-11-17_naboris-rn4-rn8.log`, `docs/evidence/2026-11-17_naboris-rn9-rn10.log`.
- [V] `rt10` (non-regression Medoh apres le cache des proprietaires) : `mouvement local`, `angle final envoye 25.00` ; J2 `angle rejoint 25.00`, `masque 0 -> 2`. Relais 111/111.
- Preuve : `2026-11-17_rotation-autres-creatures.log`.

### 5.84 Inclinaison des Creatures divines partagee (2026-11-17, essais `rt2` a `rt6`, Eden, Vah Medoh) - [V] journaux et image

- **Comment le jeu incline Vah Medoh** : carte de la tablette (`-`), « Divine Beast Controls » (A : Tilt, B : Execute), disponible avec `IsGet_App_WindRelic` (a5ab9adf) et `RemainsWind_AccessDownload` (ec9664be), poses par l'outil `-DCOOP_TEST_SETLOCAL/SETLOCAL2` (essai `rt3`). Le jeu pose alors `RemainsWind_Rotate` 1 puis 0, `RotHorizontal` 1 -> 0, `RotLeft` 0 -> 1.
- [V] `rt4` : poser soi-meme `RemainsWind_Rotate` + `RemainsWind_RotLeft` ne fait rien (le jeu ne remet pas Rotate a 0) : ces drapeaux notent l'etat, ils ne commandent pas. [V] `rt3` : les positions des objets de la Creature ne changent pas.
- [V] `rt5` : la matrice des acteurs `DgnObj_IbutsuWindBody_A_01`, `WingL`, `WingR` (en (0,0,0)) tourne autour de Z de 0 a 25 degres (cos 0,9063, sin 0,4226) = `TiltAngle` 25 ; l'etiquette `DungeonRotateTagRemainsWind` ne bouge pas.
- Code (desassemblage de main 1.9.0 par Claude, `build/dumps/dungeonrotate_1.9.0.txt` ; analyse par Codex, relue) : actions d'IA `DungeonRotateApp` (mouvement) et `DunegonRotateWait` (repos), toutes deux derivees de `DungeonRotateBase`. `DungeonRotateBase::calc_` en main+0x6333e8 (appele en premier par `DungeonRotateApp::calc_`, main+0x632814 ; ne reapplique pas l'angle). `applyRotation(action, axe*angle, sens)` en main+0x633638 : pose une transformation sur le groupe physique de l'acteur (`Actor+0x5a8`, `StaticCompoundMgr::setExtraTransform` en 1.5.0, supposé en 1.9.0). Champs de l'action : +0x08 acteur, +0x70 axe, **+0x80 angle courant (radians)**, +0x84 vitesse, +0xd8 cible.
- **Partage** (`beast_rotate.cpp`) : crochet sur main+0x6333e8 ; l'action d'un acteur `DungeonRotateTag*` est reconnue par son nom ; quand l'angle change sans nous, il part (`DROT <HashId> <radians>`, au plus tous les 5 appels, puis l'angle final) ; chez l'autre, l'angle recu est rejoint a 0,15 degre par appel par `applyRotation` du jeu (le jeu tourne a 0,1 degre par image). Celui qui a donne l'angle le renvoie tous les 120 appels (arrivee tardive) ; une Creature chargee a plat ne renvoie rien. Reglage `beast_rotate=0`. Relais : `DROT` (xf) retransmis ; un plugin ancien l'ignore, protocole inchange (5).
- Outils d'essai : `-DCOOP_TEST_LOG_ROTTAG` (matrices de l'etiquette, du corps et des ailes de Vah Medoh), `-DCOOP_TEST_SETLOCAL_ALL` (chaque joueur pose les drapeaux de SETLOCAL), commande `stick LX LY SECONDES` de `drive.py` (menus).
- [V] `rt6` : J1 incline Vah Medoh -> `angle envoye ... 25.00` ; J2 `angle recu, rattrapage` puis `angle rejoint 25.00`, matrice du corps de J2 `[0.9063 0.4226 ...]` identique a J1 ; aucun envoi chez J2 (pas d'echo) ; captures : horizon penche pareil chez les deux.
- Relecture adversaire Codex (1re passe, « needs-attention ») : 4 defauts retenus et corriges : table de 4 entrees saturable par des hachages inconnus (cibles recues dans une table separee, evictable) ; deux joueurs qui inclinent en meme temps finissaient inverses (arbitrage : pendant notre mouvement et 90 appels apres, l'angle d'un joueur de plus grand numero est ignore) ; nom d'acteur encore illisible memorise comme refus (on reessaie) ; file recue videe seulement dans la Creature (videe a chaque image, renvoi periodique hors du crochet, toutes les 120 images).
- **Drapeaux d'etat** (essai `rt7`) : J2 incline par le reseau ne pouvait plus commander sa Creature (l'appli de la tablette se fie a `RotHorizontal/RotLeft/RotRight`, restes « a plat »). `DROT` porte maintenant un 3e champ facultatif, le masque de ces drapeaux chez l'emetteur (Vah Medoh : RotHorizontal, RotLeft, RotRight ; Vah Rudania : Rotate0, Rotate90 ; pas les declencheurs `Rotate`, `RotateTo*`), recopie chez celui qui suit une fois l'angle atteint (`flags::SetLocalState`, garde la categorie de l'octet). Relais : `DROT` xfx, 111/111.
- [V] `rt8` : J1 incline -> J2 suit (25,00) et `drapeaux d'etat RemainsWind recopies (masque 0 -> 2)` ; puis J2, au stick, choisit un autre repere de la commande et remet la Creature a plat : `mouvement local 25.00 -> 24.90`, `angle final envoye 0.00` ; J1 suit jusqu'a 0,00, `masque 0 -> 1` (RotHorizontal) ; matrice du corps identite chez les deux.
- Seconde relecture Codex (« needs-attention », 1 defaut retenu) : deux commandes concurrentes de durees differentes faisaient expirer la priorite du gagnant avant la fin du mouvement de l'autre (divergence durable). Correction (2e et derniere passe) : chaque message ignore prolonge la priorite de 90 images.
- [V] `rt9` (commandes opposees validees presque ensemble) : J1 -> +25, J2 -> -25 (RotRight). J1 `angle recu ignore (nous avons la priorite)` pendant tout son mouvement, `angle final envoye 25.00` ; J2 finit a -25, puis `angle rejoint 25.00` et `masque 4 -> 2` ; matrice du corps `[0.9063 0.4226 ...]` chez les deux.
- Non verifie : Vah Ruta, Vah Rudania, Vah Naboris (autres IA `DungeonRotateTag4*App`, meme classe de base supposée ; noms d'acteurs `DungeonRotateTag*RemainsFire` supposes) ; Link debout sur une partie qui bouge chez celui qui suit ; une entree tardive dans la Creature.
- Preuve : `2026-11-17_rotation-creature-divine_rt3-rt8.log` (rt9 ajoute a la fin).

### 5.83 Gardiens volants a deux, Tourelles du chateau (2026-11-17, essais `gv1`, `gv2`, Eden) - [V] journaux et image

- **Correction des noms** (textes du jeu, `Pack/Bootup_USen.pack` -> `ActorType/Guardian.msbt`) : `Enemy_Guardian_A` = Gardien (Stalker), `Enemy_Guardian_A_Fixed_Moss` = Gardien decrepit, **`Enemy_Guardian_B` = Tourelle Gardien** (fixe, sur les remparts du chateau), **`Enemy_Guardian_C` = Gardien volant** (Skywatcher). 5.74 et 5.75 les avaient inverses. Consequence : le « Gardien mobile » `d2ac17e9` des essais `gd1` a `gd6` (5.74) etait deja un Gardien volant ; le repli sur le corps principal (`rc=-2` : pas de controleur de personnage) et la vie partagee `1500 -> 1495` valaient donc deja pour lui.
- [V] `gv1`, position : les deux joueurs au sanctuaire 073 (`goto_tp -636 -344`) ; `d2ac17e9` actif chez les deux (etat 1) a 84,7 / 84,6 m, positions `(-632.68, 162.16, -414.25)` / `(-632.58, 162.06, -414.28)`. Il vole jusqu'a `(-551.22, 150.53, -352.58)` chez J1 et `(-551.25, 150.53, -352.72)` chez J2 (14 cm) ; le role « fait foi » passe de l'un a l'autre selon la distance ; recalage `ecart 0.81 m (rc=100)`.
- [V] `gv1`, image : captures des deux jeux (cameras tournees vers le sud) : le Gardien volant et son rayon rouge au meme endroit du ciel dans les deux images, le Link du partenaire visible chez chacun.
- [V] `gv2` (`-DCOOP_TEST_SETLOCAL=0x66dfd6bc -DCOOP_TEST_SETLOCAL_AFTER=300` : J1 pose `MainField_Enemy_Guardian_C_3534493673`, « detruit ») : J2 `drapeau recu : n.17101 hachage=66dfd6bc mis a 1` ; au sanctuaire 073, `d2ac17e9` n'apparait plus chez aucun des deux, alors que les trois autres Gardiens volants proches (`9d8f3c22`, `26770fae`, `a709469c`) sont la. Le drapeau est arrive avant que J2 soit sur place : c'est le jeu lui-meme qui ne l'a pas cree ; le retrait d'un Gardien volant deja present chez J2 n'a pas ete vu (meme code que les autres ennemis, 5.81).
- Tourelles (`gv1`, chateau, sanctuaire 089 puis `tp` a 14 m de `f51a9468`) : inactives a plus de 110 m (etat 0), actives a 30 m (etat 1) ; suivies par la synchro (`J1 fait foi`, J2 `on suit la copie de l'autre joueur`) ; restees en `Wait`, sans tirer. Leur tir n'est pas verifie.
- Non verifie : le rayon d'un Gardien volant qui touche un Link, un Gardien volant abattu en vrai combat.
- Outils (hors depot, lecture seule) : lecture des libelles MSBT et d'un objet de carte par HashId. Preuve : `2026-11-17_gardiens-volants_gv1-gv2.log`.

### 5.82 Groupe 3 (LinkTag) : c'est l'etat « camp nettoye », pas les enigmes des sanctuaires (2026-11-16, analyse des donnees) - [V] donnees, non essaye en jeu

- Catalogue (`build/gamedata/flags.tsv`) : les 485 drapeaux LinkTag sauvegardes sont **tous** `MainField_LinkTag*` ; aucun `CDungeon_`. L'etat des enigmes des sanctuaires n'est pas sauvegarde par le jeu (il revient a zero) : rien a partager par drapeau ; la fin d'un sanctuaire l'est deja (groupe 1).
- `tools/linktag_camps.py` (liens `LinksToObj` des cartes du monde, a travers les LinkTag) : ces portes sont actionnees par des ennemis (Bokoblin, Lezalfos, Moblin, Chuchu, Hinox) et commandent `TBox_Field_Enemy` (54), `BattleBgmRequestFinishTag` (54) et `EventTag` (55) : c'est le **camp d'ennemis nettoye** (coffre du camp debloque, fin de la musique de combat). 55 camps trouves dans les cartes (369 noms sauvegardes distincts).
- Partager le groupe 3 debloquerait chez l'autre joueur le coffre d'un camp nettoye par l'un (chacun ouvre son coffre : regle des recompenses pour les deux). Doute : deux drapeaux par camp dans la table, avec et sans zero devant (`MainField_LinkTagAnd_0913348730` f21f5215 et `MainField_LinkTagAnd_913348730` 942e27a9) ; on ne sait pas lequel le jeu pose.
- **Essai `cp1`** (Eden, `share_groups=1,2,3,6,8` dans les deux copies d'essai, remis a `1,2,6,8` apres) : J1 pose `MainField_LinkTagAnd_913348730` (942e27a9, index 24417) -> [V] chez J2 `drapeau recu : n.24417 hachage=942e27a9 mis a 1`. Au camp (-2840 ; 350 ; -685), J2 voit le coffre `TBox_Field_Enemy` (-2826,6 ; 355,4 ; -716,2) ; en voulant l'ouvrir il est tue par un Moblin du camp (mode expert, 1 coeur) : **effet sur le coffre non verifie**. Le diagnostic n'a liste aucun acteur LinkTag (`actors LinkTag` : 0) : on ne sait toujours pas lequel des deux drapeaux (avec ou sans zero) le jeu pose. Groupe 3 laisse inactif par defaut.
- Essais `cp2`, `cp3` : camp `LinkTagAnd_666177356` (1284 ; 131 ; 657 ; 2 Lezalfos), coffre `TBox_Field_Enemy` (1292,3 ; 135,7 ; 655,8). J1 pose les deux noms (`-DCOOP_TEST_SETLOCAL=0x9f60da98 -DCOOP_TEST_SETLOCAL2=0xf951af24`, nouveau) -> [V] chez J2 `drapeau recu : n.26253 ... mis a 1` et `n.40983 ... mis a 1`. Nouvel outil `-DCOOP_TEST_GODMODE` (vie de Link remise a 80 quarts a chaque image) : [V] 20 cœurs a l'image. Le coffre est sur la plateforme d'une tour de guet : les poses `tp` tombent au pied (130,7 m) ; coffre non atteint, **effet non verifie**.
- A refaire : en vraie partie (J1 nettoie un camp, J2 ouvre le coffre du camp), ou avec un camp dont le coffre est au sol.
- 2026-11-17, `cq1` / `cq2` (Eden, sans image) : nouvel outil `drive.py chestnear 1|-1` (bit 51 + champ X du stick : Link pose a 1,6 m du `TBox_*` le plus proche, cote +Z/-Z de sa matrice ; `game::FindActorByPrefix`). `cq2` : le drapeau du camp (942e27a9) etait deja a 1 chez les deux (sauvegarde par le jeu pendant `cq1`) ; J2 pose a 0,96 m du `TBox_Field_Enemy` (-2826,58 ; 355,37 ; -716,22), face au coffre (avant (0,15 ; -0,99)), A : aucun drapeau de coffre change. Cote -Z : bord de pente, Link tombe a y 350. Meme procedure chez J1 sur un `TBox_Field_Iron` voisin : rien de visible dans les journaux, puis J1 ne bouge plus (dialogue ouvert ? je ne peux pas confirmer). Ouverture a l'aveugle non fiable : a refaire avec l'ecran.
- **[V] a l'image, ecran allume (2026-11-17, `cq3` a `cq6`)** :
  - Carte (`TitleBG.pack`, C-4_Static) : coffre `TBox_Field_Enemy` #1610925690 (`Weapon_Lsword_003`) recoit `ForbidAttention` d'un `LinkTagNOr` #3796633789 ; entrees : `LinkTagAnd` #913348730 (le camp : `MakeSaveFlag 3`, `SaveFlagOnOffType 1`, `NoChangeSignal True`, entree `LinkTagAnd` #3023591101 <- les 7 Bokoblins) et un `EventTag` `Demo040_0`/`EnemyKillAll`. Lueur du coffre violette = verrouille, jaune = ouvrable.
  - `cq3` : le drapeau 942e27a9 pose par l'outil (cq1) ne suffit pas : les Bokoblins sont vivants chez J2 (capture), coffre verrouille. Le drapeau seul n'est donc pas un « camp nettoye ».
  - Outil `drive.py weaken R [0]` (bit 60 + champ X du stick) : ennemis actifs a moins de R m mis a 1 (ou 0) point de vie. Vie a 1 + epee/bombe a l'aveugle : trop lent (cq4). Vie a 0 : le jeu les fait mourir normalement.
  - `cq5` (groupe 3 actif dans les copies d'essai) : J1 `weaken 45 0` -> 7 Bokoblins et 2 Keese morts, le jeu pose `942e27a9 0 -> 1 (envoye)` (c'est donc le nom sans zero) ; J2 retire les 7 Bokoblins (`vaincu par l'autre joueur`) et recoit le drapeau ; coffre jaune, `A Open`, J2 obtient la Claymore de chevalier (capture) ; J1 ouvre aussi le sien (un chacun).
  - `cq6` (reglage par defaut `1,2,6,8`, sans groupe 3) : camp des Lezalfos (`LinkTagAnd` #666177356, coffre #3437107610 sur une tour, `Obj_ElectricArrow_A_03`). J1 `weaken 60 0` -> le jeu pose `f951af24` (pas envoye) ; J2 retire les 2 Lezalfos et **son propre jeu pose `f951af24`** ; coffre jaune, J2 obtient 5 fleches electriques (capture). Le partage des ennemis vaincus suffit : le groupe 3 n'est pas necessaire.
  - En passant : deux Game Over de J1 pendant l'essai (chute de 85 m apres l'outil `tp`, puis endurance epuisee en paravoile au-dessus d'un lac) : vraies morts, `sauvetage : refuse (partenaire trop loin, 192/222 m)`, comportement prevu. `drive.py face X Z` oriente Link vers un point (camera calibree).
  - Preuves : `docs/evidence/2026-11-17_camps-cq5-cq6.log` et les captures `2026-11-17_camp*.png`.

### 5.81 Drapeau exact de l'objet de carte (2026-11-16, essai `fx1`, Eden) - [V] journaux

- [V] `fx1` (sanctuaire 122, mode expert) : pour les 4 objets (3 Gardiens montes de `Baby` a `Junior`, 1 coffre) `objet de carte n.<i> -> <hachage> (le meme)` : les decalages 1.5.0 (+0x7c8, +0x48, +0x58) sont justes en 1.9.0 ; l'indice lu (40321) est celui du drapeau pose par J1 ; chez J2 `objet : Enemy_Guardian_Mini_Junior ... (drapeau f52fc876) -> retire ici`. Preuve : `2026-11-16_drapeau-exact-et-camp_fx1-cp1.log`.

- Probleme general (5.77, 5.80) : le jeu fait monter les ennemis (mode expert, et `Ecosystem/LevelSensor.sbyml` du jeu de base : 5 familles, ex. `Enemy_Assassin_Shooter_Junior` -> `Enemy_Assassin_Middle`, `Enemy_Moriblin_Senior_Volcano` -> `Enemy_Moriblin_Dark`) ; le drapeau garde le nom de la carte. La regle des rangs (5.77) ne couvre pas ces cas. Le DLC n'a pas de `LevelSensor` : la montee du mode expert est faite ailleurs (inconnu).
- Solution : lire le drapeau de reapparition de l'objet de carte de l'acteur (`game::GetActorRevivalFlagIndex`) : `Actor::mMapObject` +0x7c8 (actActor.h 1.5.0) -> `ksys::map::Object::mRevivalGameDataFlagHash` +0x48, un `gdt::FlagHandle` = indice du drapeau booleen | prefixe << 24 (gdtManager.h, makeFlagHandle) -> hachage par la table des drapeaux (`flags::HashOfBoolIndex`). Garde-fou : l'objet n'est retenu que si son `mHashId` (+0x58) egale celui de l'acteur (+0x640). Les noms (prefixes, rangs) restent en secours.
- Relecture adversaire Codex : approuvee (MubinIter 0x10 octets aligne sur 8 -> +0x48, +0x58, taille 0x70 ; lectures protegees). Le journal `drapeau d'acteur` indique maintenant `objet de carte n.<i> -> <hachage> (le meme / DIFFERENT)`.
- Essai fait : voir l'en-tete (`fx1`).

### 5.80 Sanctuaires de la Ballade des Prodiges, rang « Baby » (2026-11-16, essais `sh2` a `sh4`, Eden) - [V] en partie

- Le DLC (`Map/CDungeon/Static.smubin`, NSP du DLC 1) liste les sanctuaires 120 a 135 avec `Entrance_1` : l'outil `goto_tp 9100+n` y mene (`sh2`, `sh4` : `voyage (essai) : vers CDungeon/Dungeon122 Entrance_1 -> demande`, joueur dans le sanctuaire). Ennemis : sanctuaires 122 et 132 (3 `Enemy_Guardian_Mini_Baby`), 135 (10). Extraits dans `build/romfs-aoc/Pack/Dungeon12x.pack`.
- **Defaut trouve (`sh2`)** : en mode expert la carte place `Enemy_Guardian_Mini_Baby` et le jeu cree `Enemy_Guardian_Mini_Junior` ; « Baby » manquait aux rangs de 5.77 -> `AocField_Enemy_Guardian_Mini_Gold_... ABSENT de la table`. Correctif : rang `Baby` ajoute (paquets `Enemy_Guardian_Mini_Baby`, `_Baby_Dark`).
- [V] `sh4`, J1 dans le sanctuaire 122 : `CDungeon_Enemy_Guardian_Mini_Baby_2834046538 -> f52fc876 existe` (et les deux autres) ; J1 pose `f52fc876`, envoye. **Non verifie** : le retrait chez J2, dont Eden a plante avant l'entree (`eden.exe` c0000005, journal d'applications de Windows ; deux plantages aussi en `sh3`). Un autre jeu tournait alors sur le PC (memoire libre ~7 Go) : cause probable, non prouvee. A refaire PC libre.

### 5.79 Verrous par version surs, relais robuste (2026-11-16, essais `sq1`, `rl1`, Eden) - [V] journaux, essais du relais

- **Plugin** : `seqvalue.hpp` (`SeqValue<T>`, verrou par version, donnees en mots atomiques) remplace la copie memcpy d'une structure ordinaire de `session::RemotePlayer` (positions du partenaire) et `weapons::PoseSlot` (objets portes) ; la lecture de `PoseSlot` est bornee (64 essais, sinon derniere pose lue) au lieu d'une boucle sans fin. Reste de l'audit 5.78. [V] `sq1` : J1 deplace (`tp`) -> chez J2 `CoopPlayer` en (-2914,55 ; 304,83 ; -430,05) puis `acteur distant : ... lu=(-2940.00, 309.00, -455.00)` ; armes du partenaire creees et suivant le pantin.
- **Relais** (ecrit par Codex dans le worktree `wt/relay`, branche `codex/relay-robust` ; relu ici ; Codex ne pouvait pas lancer Python dans son bac a sable, essais lances ici) : envois non bloquants, file par client bornee a 1 Mo (client trop lent deconnecte), ordre garde ; 16 connexions au plus, 8 par adresse (4 propose par Codex, monte a 8 : deux jeux, le pilote et le launcher sur un meme PC) ; entree dans la session en 10 s au plus (`--handshake-timeout`) ; erreurs d'`accept()` sans arret ; memoires bornees (200000 drapeaux, 20000 vies), `WPN` emplacements 0..5. Protocole inchange (5). [V] `test_relay.py` 108/108 ; [V] `rl1` : les deux jeux entrent, etat complet recu, partenaire suivi.
- Preuve : `2026-11-16_verrous-et-relais-robuste_sq1-rl1.log`.

### 5.78 Creneau 1 des animations d'ennemis (Lynel), protocole 5, audit reseau par Codex (2026-11-16, essais `lk1`, `lk2`, Eden) - [V] journaux, essais du relais

- **Creneau 1** : le Lynel joue des sequences dans le creneau 1, banque 0 (5.69). `EAS <hachage> <sequence> <creneau>` (protocole 5 ; relais : 3e valeur facultative, entier) ; celui qui fait foi annonce les creneaux 0 et 1, la copie suivie rejoue dans le meme creneau (`game::PlayActorSequence(acteur, nom, creneau)` : 5e argument de `main+0x149f24c`, qui ne fait rien si le creneau depasse ceux de la liste). Autres creneaux ignores (jamais vus dans les journaux).
- [V] `lk1`, `lk2` (Lynel de 5.69, `-DCOOP_TEST_LOG_ALL_SEQ`) : J1 fait foi (12 sequences du creneau 1 : `ViewTerror`, `QuickTurn`, `DrawWeapon`, `Howl`, `DashAttackLswordStart`...) ; chez J2 `Enemy_Lynel_Middle ca214004 rejoue "Howl" creneau 1 (annonce par J1)` (10 du creneau 1 et 7 du creneau 0 en `lk2`), aucun refus. Effet a l'image non verifie. Combat non essaye.
- **Relecture adversaire Codex** (avant l'essai) : deux defauts reels, corriges : (1) le nom de la sequence etait copie par le fil du jeu pendant que le crochet pouvait le reecrire (course de donnees) -> `SeqBox`, verrou par version et nom en mots atomiques ; (2) une sequence non mise en file (file pleine) etait marquee annoncee et jamais renvoyee -> on ne marque qu'apres un envoi reussi. Relecture finale Codex : aucune regression.
- **Audit reseau Codex** (lecture seule, sans `build/`), 9 points ; verifies et corriges :
  - relais : une ligne non ASCII (`PAD 0 \xff 0 0 1`) arretait le relais (`UnicodeEncodeError` a l'envoi). [V] reproduit sur l'ancien relais (`ConnectionResetError`), corrige : lignes non ASCII ou de plus de 400 octets ignorees, `PAD` valide (`valid_pad`) ;
  - plugin : apres une ligne de plus de 511 octets, la fin etait lue comme une ligne a part (ex. `DENY` -> deconnexion de 60 s) ; on jette maintenant jusqu'a la fin de ligne ;
  - relais : `TIME` avec un compteur de jours enorme rendait l'heure de session infinie ; heure 0..360 et jours < 1e7 exiges ;
  - plugin : `HP` avec un maximum enorme (debordement dans `status.cpp`) ; borne a 1000 quarts de coeur ;
  - plugin : matrices `MTX`, `EMTX`, `WPN` non finies ou enormes refusees (`SaneMtx`).
  - [V] `test_relay.py` : 77/77 (nouveaux essais : creneau EAS, non ASCII, ligne longue, `TIME` enorme, relais toujours en marche).
  - **Non corriges** (note pour plus tard) : un client qui ne lit plus peut bloquer le relais (`sendall` bloquant) ; connexions sans authentification non limitees ; memoires des drapeaux, vies et `WPN` sans plafond ; verrous par version de `session.hpp` et `weapons.hpp` (meme course de donnees que (1), deja la avant). Risque faible en LAN ou VPN prive avec mot de passe.
- Preuve : `2026-11-16_lynel-creneau1-et-audit-reseau_lk1-lk2.log`.

### 5.77 Epreuve de l'epee a deux, rang des ennemis en mode expert (2026-11-16, essais `dl1`, `dl2`, Eden) - [V] journaux

- Entree : l'evenement `EventFlow/100enemy.bfevfl` (`Event/100enemy.sbeventpack`, jeu de base) change de scene vers `AocField/A-1` (`Air_2`, `Entrance_1`) et `AocField/B-2` (`Night_1`) ; ces points sont listes dans `Map/AocField/Static.smubin` du DLC (`Entrance_1` en -4660 ; 300 ; -3817). Outil : `drive.py goto_tp 9300+n 0` (0 A-1 Air_2, 1 A-1 Entrance_1, 2 B-2 Night_1). [V] `dl1`, `dl2` : les deux joueurs dans `AocField/A-1` a `Entrance_1`, Link du partenaire cree chez les deux.
- Lecture du DLC : `tools/romfs-extract` mode `--aoc <dlc.nsp>` (NCA `PublicData`, sans patch), ecrit par Codex dans un worktree (branche `codex/aoc-extract`), relu, compile et essaye ici : cartes `Map/AocField/*` extraites dans `build/romfs-aoc`. Trois Bokoblins a 62 m de `Entrance_1` dans `A-1_Static.smubin` (HashId 2117518451, 2290900596, 3043629014).
- **Defaut trouve (`dl1`)** : en mode expert l'acteur s'appelle `Enemy_Bokoblin_Middle`, mais son drapeau est `AocField_Enemy_Bokoblin_Junior_2117518451` (index 5144 de la table) : le jeu monte le rang de l'acteur et garde le nom de la carte pour le drapeau. Le mod calculait `..._Middle_...` -> `ABSENT de la table`, donc un ennemi vaincu chez l'un n'etait jamais retire chez l'autre. Touche aussi le monde principal en mode expert (non essaye la).
- Correctif (`objects.cpp`) : on essaie le nom de l'acteur avec chacun des rangs `Junior`, `Middle`, `Senior`, `Dark`, `Gold` (rangs lus dans les noms des paquets `Actor/Pack/Enemy_*` : 35, 23, 17, 5 et 4 paquets). [V] `dl2` : les trois drapeaux `existe` ; J1 pose `1f11af22` (`-DCOOP_TEST_SETLOCAL=0x1f11af22 -DCOOP_TEST_SETLOCAL_AFTER=420`) -> chez J2 `objet : Enemy_Bokoblin_Middle pris, ouvert ou vaincu par l'autre joueur (drapeau 1f11af22) -> retire ici` ; a 460 s ce Bokoblin n'est plus dans la liste des acteurs de J2 (encore present a 307 s, juste apres le retrait : le retrait prend un moment).
- Inexplique : a 460 s, la liste de J2 n'a plus non plus le Bokoblin 2290900596 (J1 l'a encore) ; aucune ligne du journal de J2 ne le concerne.
- Relecture Codex du changement (worktree, sans `build/`) : « No actionable defects ». Codex ne lit plus `build/` : profil `protege` de `~/.codex/config.toml`, refus de lecture pose sur le disque pour `CodexSandboxUsers` (`icacls build`).
- Non essaye : une vraie partie de l'epreuve (etages, inventaire retire par le jeu, fin), la Ballade des Prodiges. Pas d'image.
- Preuve : `2026-11-16_epreuve-de-l-epee_dl1-dl2.log`.

### 5.76 Sanctuaire a deux (2026-11-16, essai `sh1`, Eden) - [V] journaux

- Entree : `Map/CDungeon/Static.smubin` (Bootup.pack) liste `Entrance_1` pour les 120 sanctuaires ; la carte `CDungeon/DungeonNNN` est supposee sur le modele de `MainFieldDungeon/RemainsFire` (5.75) et confirmee par l'essai. Outil : `drive.py goto_tp 9100+n 0`. [V] les deux joueurs dans le sanctuaire 073 (test de force, `Pack/Dungeon073.pack` : Gardien `Enemy_Guardian_Mini_Junior_Wipe` 455548141, coffre 628803076).
- [V] Correctif des prefixes (5.75) dans un sanctuaire : `CDungeon_Enemy_Guardian_Mini_Junior_Wipe_455548141 -> 40e3652c existe` ; J1 pose ce drapeau (`-DCOOP_TEST_SETLOCAL=0x40e3652c`) -> chez J2 `objet : Enemy_Guardian_Mini_Junior_Wipe pris, ouvert ou vaincu par l'autre joueur -> retire ici`, plus aucun Gardien dans sa liste.
- Non essaye : un vrai combat, l'enigme d'un sanctuaire (portes logiques `LinkTag*`, groupe 3, inactif par defaut), la fin du sanctuaire a deux. Pas d'image.
- Preuve : `2026-11-16_sanctuaire-a-deux_sh1.log`.

### 5.75 Creatures divines : entree a deux, drapeaux des objets, enigmes partagees (2026-11-16, essais `gd8` a `gd11`, Eden) - [V] journaux

- Fichiers lus (extraits du jeu de l'utilisateur dans `build/`, hors git) : `Pack/RemainsWind.pack` (cartes de Vah Medoh : 501 objets, 5 bornes `DgnObj_RemainsTerminalBody_A`, borne de fin, boss `Enemy_SiteBoss_Bow`, 168 portes logiques `LinkTag*`, 8 coffres, un receptacle), `Map/MainFieldDungeon/Static.smubin` (dans `Bootup.pack` : points `Entrance_1`, `StartDemoEnter` des quatre Creatures), `Event/*.sbeventpack` (un `ChangeScene` du jeu : carte `MainFieldDungeon/RemainsFire`, point `Entrance_1`). Outils : `tools/list_pack_map.py`, `tools/grep_events.py`.
- Outil d'essai : `drive.py goto_tp 9000+n 0` entre dans la Creature divine n (0 Medoh, 1 Ruta, 2 Rudania, 3 Naboris) par le changement de scene du jeu (5.44). [V] `gd8` : les deux joueurs dans Vah Medoh a `Entrance_1` (0 ; 3,4 ; -77,7), Link du partenaire cree chez les deux, tampon de carte pose.
- **Defaut corrige** : le mod nommait le drapeau d'un objet place `MainField_<nom>_<HashId>` partout ; dans une Creature divine il s'appelle `MainFieldDungeon_...` (sanctuaires : `CDungeon_...`, DLC : `AocField_...`, d'apres le catalogue). Un objet ramasse, un coffre ou un ennemi vaincu chez l'un n'etait donc jamais retire chez l'autre hors du monde principal. Les quatre prefixes sont maintenant essayes. [V] `gd9` : les 11 coffres et ennemis de Vah Medoh trouvent leur drapeau (`MainFieldDungeon_TBox_Dungeon_Stone_1407963741 -> 462b5a78 existe`, contre « ABSENT de la table » en `gd8`). [V] `gd11` (`-DCOOP_TEST_SETLOCAL=0x56a3d717 -DCOOP_TEST_SETLOCAL_AFTER=380` : J1 pose le drapeau « vaincu » du Gardien de Vah Medoh une fois dedans) : chez J2 `objet : Enemy_Guardian_Mini_Junior_Dark pris, ouvert ou vaincu par l'autre joueur (drapeau 56a3d717) -> retire ici`, plus aucun Gardien dans sa liste.
- **Groupe 8, enigmes des Creatures divines** (actif par defaut, `share_groups` par defaut `1,2,6,8`) : 29 drapeaux sauvegardes `Remains<Wind|Water|Fire|Electric>_*` (portes, volets, fissures, raccourcis, premieres rotations), sans les petites cles (`SmallKey*`). [V] `gd9` : `RemainsWind_Shutter_1` pose par J1 -> chez J2 `mis a 1`.
- Deja partages avant : les bornes (`MainFieldDungeon_DgnObj_RemainsTerminalBody_A_*`, groupe 2) et la liberation (`Clear_Remains*`, groupe 1).
- **Non partage, non essaye** : la rotation de la Creature (Vah Medoh qui penche, Vah Rudania qui se tourne...) : `RemainsWind_RotLeft`, `RemainsFire_Rotate90`... ne sont pas sauvegardes par le jeu (`IsSave` faux, `ResetType` 2) et le mod ne partage que des drapeaux sauvegardes. Si un joueur fait tourner la Creature, je ne sais pas ce qui se passe chez l'autre.
- Rotation, suite (essai `rt1`, puis lecture des fichiers) : `RemainsWind_RotLeft` pose par l'outil chez J1 dans Vah Medoh -> reste a 1, aucune piece de la Creature ne bouge (positions des `DgnObj_IbutsuWind*` relues avant et apres). Le fichier d'IA de `DungeonRotateTagRemainsWind` (`Pack/RemainsWind.pack`, `Actor/AIProgram/DungeonRotateApp.baiprog`, lu par `tools/dump_actorpack.py`) : racine `DungeonRotateTag4WindApp`, actions `DungeonRotateApp` (rotation, axe 1) et `DunegonRotateWait`. La rotation est donc menee par l'appli de la tablette Sheikah, au stick ou au gyroscope, pas par ces drapeaux (supposé : ils en notent l'etat pour d'autres logiques). La partager demanderait de recopier l'angle de la Creature d'un jeu a l'autre (classes non decompilees, a chercher en memoire, a regarder a l'image). Non fait. Pas essaye non plus : une vraie borne activee a la main, le boss, le receptacle. Pas d'image (affichage en veille).
- Gardiens volants (`gd7`) : les 20 du jeu sont autour du chateau d'Hyrule (E-4) ; dans cette partie ils sont tous a l'etat 0 (pas actifs) a 58 m et plus. Non essayes. **Corrige en 5.83** : ces 20 `Enemy_Guardian_B` sont les Tourelles ; les Gardiens volants sont les `Enemy_Guardian_C`.
- Preuve : `2026-11-16_creatures-divines_gd7-gd11.log`.

### 5.74 Gardiens (2026-11-16, essais `gd1` a `gd6`, Eden, mode expert) - [V] journaux

- Emplacements trouves : les Gardiens ne sont pas dans les `Map/MainField/*/*_Dynamic.smubin` extraits, mais dans les cartes `*_Static.smubin` rangees dans `Pack/TitleBG.pack` (archive SARC). `find_actors.py` lit maintenant aussi ces cartes : 48 `Enemy_Guardian_A_Fixed_Moss`, 36 `Enemy_Guardian_A`, 29 `Enemy_Guardian_C` (Gardiens mobiles), 20 `Enemy_Guardian_B` (volants), plus les variantes Sand/Snow. **Corrige en 5.83** (textes du jeu) : `Enemy_Guardian_C` = Gardien volant, `Enemy_Guardian_B` = Tourelle ; le Gardien `d2ac17e9` ci-dessous est un Gardien volant. Essai pres du sanctuaire 073 (E-4), Gardien mobile `d2ac17e9` a 70 m du point.
- **Defaut corrige (gd1)** : la copie suivie d'un Gardien n'etait jamais recalee (`rc=-2` : pas de controleur de personnage a `Actor::mPhysics+0x80`), l'ecart montait jusqu'a 50 m. Repli sur le corps principal `Actor::mMainBody` (+0x190, `SetActorBodyTransform`, deja utilise pour le Link du partenaire). [V] `gd2` : `rc=100` (corps principal), ecart 0,16 a 1,55 m.
- **Defaut corrige (gd2)** : un ennemi qui se deplace loin pouvait sortir du rayon de 150 m chez un joueur et rester fige la-bas pendant que l'autre copie revenait pres des joueurs ; il n'etait plus jamais recale. Un ennemi est maintenant aussi suivi quand la position annoncee par l'autre joueur est a moins de 150 m de nous. [V] `gd4` (outil `-DCOOP_TEST_NUDGE_FAR` : copie envoyee a 170 m chez J2 seulement) : la copie revient pres des joueurs ; journal `notre copie a 150.7 m mais celle de J1 est pres de nous : suivie`.
- **Defaut corrige (gd4)** : deux joueurs a la meme distance se passaient le role « fait foi » plusieurs fois par seconde (29,0 / 29,4 m contre 27,1 m). Celui qui suit garde maintenant le role tant que l'autre n'est pas 4 m plus loin (entree a 2 m). [V] `gd6` : 1 bascule chez J1, 4 chez J2 pendant tout l'essai (contre plus de 60 avant) ; position du Gardien relue dans les deux mondes a 13 cm pres.
- [V] Vie partagee : Gardien mobile `1500 -> 1495` chez les deux (`gd4`), Gardien fixe `500 -> 495` (`gd6`).
- Animations : le Gardien mobile ne joue presque pas de sequences d'animation (`MaterialDamageStun`, `MaterialDefault`, creneau 2, non partage) ; ses pattes et son rayon dependent donc de l'IA de chaque jeu. Effet visible non verifie.
- Supposé, non verifie : que les deux Link mis a terre (puis releves l'un par l'autre, a des moments differents) l'aient ete par le rayon du Gardien plutot que par la chute de la pose. Pas d'image : l'affichage de Windows etait en veille. Gardiens volants non essayes.
- Preuve : `2026-11-16_gardiens_gd1-gd6.log`.

### 5.73 Vraie lune de sang chez les deux joueurs (2026-11-16, essai `bm1`, Eden) - [V] journaux

- Demande de l'utilisateur (« et la cinematique de lune de sang »). Copie Savage Wind, outil `-DCOOP_TEST_LEFT_PLATEAU` (pose `FirstTouchdown`, condition `playerHasLeftPlateau()` de `TimeMgr::handleNewDay`, decompilation `worldTimeMgr.cpp`). Le mod partage l'heure et le minuteur ; `Demo011_0` n'est pas envoyee par le mod (chaque jeu la lance lui-meme).
- [V] `hour 354 2600` (heure et minuteur de la session) : au premier minuit, chez les deux, minuteur 2605 -> 0 et jour 2 -> 3 (`handleNewDay` : minuteur > 7 jours et plateau quitte -> drapeau du « jour rouge »). Au minuit suivant (`hour 354`), chez **J1 et J2** : `evenement demande : Demo011_0 -> accepte` (`callBloodMoonDemo`, mode Normal), `non annoncee (evenement du jeu ...)`, l'heure reste figee a 0.015 pendant l'evenement (`hasActiveEvent`) puis repart. Le recalage de l'heure du mod ecrit `mNewTime` (comme `setTimeWithoutDayChecks`), pas `setTime` : pas de passage en mode Forced qui sauterait la cinematique.
- Non vu a l'image : la cinematique elle-meme (captures prises avant ou apres) ; la reapparition des ennemis.
- Preuve : `2026-11-16_vraie-lune-de-sang-chez-les-deux_bm1.log`.

### 5.72 Koroks : graine pour les deux ; receptacles de coeur : un chacun (2026-11-16, essai `kr1`, Eden) - [V] journaux et image

- Constat : les Koroks (groupe 1) et les receptacles de coeur poses (groupe 2 : `MainField_Obj_HeartUtuwa_A_01_*`, et `MainFieldDungeon_Obj_HeartUtuwa_A_01_*` x4, ceux des Creatures divines) etaient partages : trouve ou ramasse par l'un, l'objet disparaissait chez l'autre sans qu'il en ait la recompense. Dans l'esprit de la demande « progression partagee, recompenses pour les deux » (5.64) :
  - Koroks -> groupe 6, actif par defaut (`share_groups` par defaut `1,2,6`) ; a la reception, `itemGet("Obj_KorokNuts")` (nom : decompilation, `uiPauseMenuDataMgr.cpp`). Ils ne sont plus retenus par la garde de la paravoile (seul le groupe 1 l'est).
  - Receptacles de coeur poses -> groupe 7, inactif par defaut : chacun ramasse le sien. Non verifie : que le receptacle d'une Creature divine apparaisse bien chez le joueur qui n'a pas battu le boss.
- [V] `kr1` (une instance Eden, memoire du relais preparee) : `liste blanche lue : ... Koroks 900, receptacles 22, groupes actifs 0x46` ; Korok `MainField_Npc_HiddenKorokFly_611457876` -> `recompense : ... Obj_KorokNuts donne (objets 1 -> 2)`, `mis a 1` ; receptacle `MainField_Obj_HeartUtuwa_A_01_3353329220` -> `ignore (... groupe 7 ...)`. Image : objets cles = tablette Sheikah, « Korok Seed » x1.
- Preuves : `2026-11-16_korok-et-receptacle_kr1.log`, `..._graine-de-korok-recue_kr1.png`.

### 5.71 Jouer par internet avec un VPN ; adresse du reseau local corrigee (2026-11-16) - [V] partiel

- Demande de l'utilisateur (accord donne pour cette ouverture reseau). `relay.py --host` accepte plusieurs adresses separees par des virgules (une ecoute par adresse). Launcher : case « Jouer par internet avec un VPN (Tailscale ou ZeroTier) » (`UseVpn`, desactivee par defaut) ; si elle est cochee et qu'une carte Tailscale/ZeroTier (nom ou description) ou une adresse 100.64.0.0/10 (RFC 6598) est active, le relais ecoute sur l'adresse du reseau local ET sur celle du VPN, jamais sur toutes les interfaces ; l'adresse VPN s'affiche sous « J'heberge ».
- **Bug corrige** : `LanAddress` prenait la premiere adresse privee ; chez l'utilisateur, le VPN commercial CyberGhost (WireGuard, 10.33.x) passait avant le Wi-Fi (192.168.1.21) : un joueur du reseau local n'aurait pas pu se connecter. Les cartes physiques (Wi-Fi, Ethernet, sans « VPN », « WireGuard », « TAP », « virtual »... dans leur nom) passent maintenant d'abord.
- [V] `test_relay.py` 73/73 ; relais sur `127.0.0.1,127.0.0.2` : `HELLO` recu sur les deux. [V] Captures du launcher : case visible dans les Parametres ; page principale « Votre adresse : 192.168.1.21 · VPN non detecte » (pas de Tailscale sur ce PC). Non verifie : une vraie partie par Tailscale ou ZeroTier.

### 5.70 Hinox (2026-11-16, essai `sw5`, Eden, mode expert) - [V] journaux et image

- Hinox a l'ouest du plateau ((-1704, 112, 1777) dans la carte), atteint par `goto_tp` + `tp` a 10 m (en `sw2`, pose a 14 m il etait tombe dans l'eau et le Hinox n'etait pas charge). Le jeu cree un `Enemy_Giant_Senior` (Hinox noir, 1000 PV : rang au-dessus en mode expert) et ses parties `Enemy_Giant_Attention`, `Enemy_Giant_WeakPoint` (sans identifiant de carte, non partagees).
- [V] Vie : `hurt` chez J1 `1000 -> 995 chez nous, annonce` ; chez J2 `1000 -> 995 (annonce par l'autre joueur)`, relu `vie=995`. [V] Position : chez J2 `on suit la copie de l'autre joueur (nous a 13.3 m, J1 a 10.3 m)`. [V] Animations : J1 fait foi `ShallowSleep`, `WakeUp`, `SleepEnd`, `Turn`, `Notice`, `BattleTurn`, `BattleWait` ; J2 rejoue `Sleep`, `ShallowSleep`, `WakeUp`, `SleepEnd`, `Turn`, `Notice` (« annonce par J1 »). Image chez J2 : le Hinox debout face a lui.
- Non essaye : le combat jusqu'au bout (oeil, chute), le butin.
- Gardiens : aucun « Enemy_Guardian* » dans les objets places des cartes (seulement des ruines `FldObj_RuinGuardian*`) ; ou ils apparaissent reste a trouver.
- Preuves : `2026-11-16_hinox_sw5.log`, `..._hinox-reveille-vu-par-J2_sw5.png`.

### 5.69 Lynel (2026-11-16, essais `sw3`, `sw4`, Eden, mode expert) - [V] vie, position, animations (creneau 0)

- `tools/near_travel.py` : ennemis les plus proches d'un point de voyage. Lynel choisi : (-2874, 305, -282), point C-4 a 161 m ; le jeu cree un `Enemy_Lynel_Middle` (3000 PV, rang au-dessus en mode expert).
- [V] Vie : `hurt` chez J1 -> chez J2 `3000 -> 2995 (annonce par l'autre joueur)`. [V] Position : chez J2 `on suit la copie de l'autre joueur (nous a 19.8 m, J1 a 18.8 m)`. [V] J2 tue pendant l'essai puis `Link releve par le partenaire (J1 a 10 m)`.
- Animations du Lynel : rien dans le journal de `sw3`, car le journal en limite le nombre (80 lignes « creneau », ~40 « rejoue ») et ce plafond etait atteint avant son arrivee. Refait en `sw4` avec `-DCOOP_TEST_LOG_ALL_SEQ` (sans plafond) : [V] J1 fait foi (`ViewTerror`, `QuickTurn`) ; chez J2 `Enemy_Lynel_Middle ca214004 rejoue "DrawWeapon" (annonce par J1)`, puis `"Wait"`. Le Lynel joue aussi des sequences dans le **creneau 1** (`ViewTerror`, `QuickTurn`, `DrawWeapon`), que le mod ne partage pas (seul le creneau 0 l'est) ; effet visible non verifie. Combat contre le Lynel non essaye.
- Preuves (suite) : `2026-11-16_lynel-animations_sw4.log`.
- Preuve : `2026-11-16_lynel_sw3.log`.

### 5.68 Mode expert : les essais `sw1`, `sw2` y etaient (2026-11-16) - [V] journaux

- Avec la copie de `save_0` de Savage Wind, « Continuer » a charge l'emplacement 3 et le traceur `tracker/trackblock_hard00.sav` (journal du mod : `save:/3/game_data.sav`, `save:/tracker/trackblock_hard00.sav`, redirige vers `save:/coop/`) : c'est la partie en **mode expert** (deja notee ainsi le 2026-11-15). Recoupement : la carte normale place un `Enemy_Moriblin_Junior` et des `Enemy_Lizalfos_Junior` a ces endroits (`find_actors.py`), le jeu a cree des `Moriblin_Middle` et `Lizalfos_Middle` (rang au-dessus, propre au mode expert).
- Donc [V] en mode expert : mod charge, deux joueurs connectes, sauvegarde coop separee, voyage et pose hors du plateau, animations et vie des ennemis partagees, degats, sauvetage. Non verifie : la regeneration de vie des ennemis du mode expert face au partage de la vie ; les plateformes volantes ; l'ecran de titre « Mode expert » (la partie a ete chargee par « Continuer »).
- DLC : installes dans les copies d'Eden de test (`nsp_extract.py`), le menu « DLC » est present en jeu ; le contenu (Epreuve de l'epee, Ode aux Prodiges) n'est pas essaye.

### 5.67 Vie du Moblin partagee ; Lezalfos (2026-11-16, essai `sw2`, Eden) - [V] journaux et image

- [V] Moblin (`Enemy_Moriblin_Middle` 6785fde0) : outil `hurt` chez J1 : `144 -> 139 chez nous, annonce`, puis `139 -> 134` ; chez J2 `144 -> 139 (annonce par l'autre joueur)`, `139 -> 134`. Meme chemin que les Bokoblin.
- [V] Lezalfos (`Enemy_Lizalfos_Middle`, au sud-est du plateau, dans l'eau) : chez J1 la copie rejoue `Turn`, `Notice`, `Run`, `Search` « annonce par J2 » ; image chez J2 : le Link de J1 avec un Lezalfos a cote de lui. Les deux joueurs ont ete tues pendant l'essai (de nuit, plusieurs Lezalfos) : `le joueur 2 a ete releve grace a nous (8 m)`, puis des Game Over `sauvetage trop recent`. Vie du Lezalfos partagee : non mesuree (J1 mort au moment de l'outil).
- Hinox : a la position de la carte (`Enemy_Giant_Middle`, (-1704, 112, 1777)), aucun Hinox dans la liste des acteurs (zone d'eau) ; non essaye. Lynel : non essaye.
- `run-live.ps1 -Emu eden` : avec un dossier deja utilise, le lien vers le journal attend le journal neuf d'Eden (il pointait sur l'ancien).
- Preuves : `2026-11-16_moblin-vie-et-lezalfos_sw2.log`, `..._lezalfos-et-link-du-partenaire-vus-par-J2_sw2.png`.

### 5.66 Hors du plateau avec la sauvegarde Savage Wind : Moblin (2026-11-16, essai `sw1`, Eden) - [V] journaux et image

- Copie (lecture seule de l'original) de `F:\Jeux-Console\Zelda-BOTW-PC\save\save_0` dans deux dossiers de test Eden. « Continuer » charge une partie a 4 coeurs, rune bombe, avec la paravoile. `goto_tp` puis `tp` sous la falaise nord-est du plateau : cette fois pas de `Demo048_0`, les deux Link restent hors du plateau.
- [V] Combat contre un `Enemy_Moriblin_Middle` (de nuit, avec des Stalkos autour) : chez J1 (« fait foi ») `BattleWalk`, `DownSwingAttackStart/Loop/End`, `DoubleAttack`, `Run`... ; chez J2 la copie rejoue les memes (« annonce par J1 ») et `on suit la copie de l'autre joueur (nous a 10.1 m, J1 a 9.4 m)`. **Le Moblin blesse vraiment** : J1 tue une premiere fois, `Link releve par le partenaire (J2 a 80 m), vie 0 -> 12 quarts`, puis tue de nouveau -> `refuse (sauvetage trop recent)` -> Game Over. J2, tombe de la falaise dans l'eau pendant l'essai, a perdu des coeurs (chute, pas l'ennemi : il etait a 137 m).
- Non verifie : la vie du Moblin partagee pendant ce combat (les coups de J1 n'ont pas ete journalises comme touches) ; Lezalfos, Lynel, Hinox.
- Preuves : `2026-11-16_moblin-hors-plateau_sauvegarde-savage-wind_sw1.log`, `..._hors-plateau-pres-du-moblin_sw1.png`, `..._combat-moblin-J1_sw1.png`.

### 5.65 Qui l'ennemi attaque ; essais hors du plateau (2026-11-16, essais `en1` a `en4`, Eden)

- Question de l'utilisateur : l'ennemi attaque-t-il les deux joueurs ? Fonctionnement (code, NOTES 5.5x) : chaque jeu a sa copie de l'ennemi ; le jeu du joueur le plus proche « fait foi » et son IA ne voit que le Link de ce jeu ; l'autre copie rejoue ses animations. [V] `en4` : Bokoblin provoque par J1 (`bring`, coups), J2 le plus proche : chez J2 l'ennemi est « fait foi » et passe `Search`, `Run`, `BattleWait`, `GrabAndShoot` ; chez J1 la copie rejoue les memes (« annonce par J2 ») ; image chez J2 : indicateur d'ennemi en alerte. Donc l'ennemi s'en prend au joueur le plus proche, et change de cible quand l'autre devient le plus proche. Non verifie : les degats reellement subis (aucun coeur perdu pendant l'essai) ; si la copie suivie peut blesser le joueur eloigne.
- Outils d'essai : `drive.py goto_tp x z` (voyage du jeu vers le point le plus proche, bit 50), `tp x y z` (pose a moins de 250 m, bits 49 et 48), `-DCOOP_TEST_ANY_ENEMY` (`approach`/`bring` sur tout ennemi) ; `tools/find_actors.py` liste les acteurs des cartes du monde (Map/MainField extrait du jeu de l'utilisateur dans `build/`, lecture seule) avec leurs positions.
- Hors du plateau : sans paravoile, le jeu ramene Link au reveil (`en2`) ; avec le drapeau `IsGet_PlayerStole2` pose par l'outil, une pose sous les falaises declenche `Demo048_0`, Link revient au dernier sanctuaire et perd un coeur (`en3`). Les ennemis hors du plateau (Moblin, Lezalfos, Lynel, Hinox) restent donc a essayer avec une vraie sauvegarde sortie du plateau.
- Preuves : `2026-11-16_ennemi-attaque-le-plus-proche_en4.log`, `..._ennemi-vise-J2-le-plus-proche_en4.png`.

### 5.64 Recompenses pour les deux joueurs (2026-11-16, essai `rw1`, Eden) - [V] journaux et image

- Demande de l'utilisateur : progression partagee, mais chacun gagne la recompense, dans les deux sens. A la reception d'un drapeau de progression applique ici (0 -> 1) : `Clear_DungeonNNN` -> `itemGet("Obj_DungeonClearSeal")` (embleme du triomphe) ; `Clear_RemainsWind/Fire/Water/Electric` -> `Obj_HeroSoul_Rito/Goron/Zora/Gerudo` + `IsPlayed_Demo119/116/122/125_0`, exactement ce que fait le jeu au chargement quand la competence manque (decompilation zeldaret/botw, `uiPauseMenuDataMgr.cpp`, « Add missing champion powers » ; noms d'objets du meme fichier). `rewards=0` coupe.
- [V] `rw1` (une instance Eden, sauvegarde du plateau, `-DCOOP_TEST_GLIDER_AFTER=120`, memoire du relais preparee avec `Clear_Dungeon100`, `Clear_Dungeon101`, `Clear_RemainsWater`) : mis en attente (pas de paravoile), paravoile posee par l'outil, puis `recompense : ... Obj_DungeonClearSeal donne (objets 1 -> 2)`, `Obj_HeroSoul_Zora donne (2 -> 3)`, second embleme (3 -> 3, meme case). Image : objets cles = tablette Sheikah, embleme ×2, Grace de Mipha.
- Non fait / non verifie : receptacle de coeur des Creatures divines (mecanisme non etudie) ; que la Grace de Mipha marche en combat ; [S] un joueur qui recoit `Clear_DungeonNNN` alors qu'il est dans ce meme sanctuaire pourrait avoir un second embleme du moine.
- Preuves : `2026-11-16_recompenses_eden_rw1.log`, `..._recompenses-emblemes-et-grace-de-mipha_eden_rw1.png`.

### 5.63 Eden (2026-11-16, essais `e1` a `e4`, `ed1`, `ed2`, launcher) - [V] journaux, deux instances

- Eden v0.2.1 (derive de yuzu) : portable quand `user\` est a cote de `eden.exe` ; sinon `%APPDATA%\eden` (chez l'utilisateur, ce dossier sert deja a un autre emulateur). Le mod se charge comme sous Ryujinx (`user\load\01007EF00011E000\botw-coop\exefs\subsdk9`, `romfs\`).
- **Mise a jour** : lance avec `-g` dans un dossier neuf, Eden demarre le programme 1.0.0 (build id `2094f152...`, le mod se coupe : « VERSION INCONNUE ») ; la mise a jour trouvee par le scan des dossiers de jeux n'est appliquee que si la liste des jeux est deja faite. Corrige en l'installant dans la NAND : NCA du NSP copies dans `nand\user\Contents\registered` (+ cle de titre du ticket dans `keys\title.keys`), `tools\nsp_extract.py` et `Eden.InstallNsp` du launcher. Ensuite `ExeFS: Update (v0.17.0)`, main `cd57b23f...` -> 1.9.0.
- **Verrou** : Eden ouvre les fichiers de sa NAND sans partage ; une seconde instance qui lisait les memes (jonction) n'a pas pu les ouvrir et a demarre en 1.0.0 (`ed1`). Chaque instance a donc sa copie (essais : `new-eden-dir.ps1` ; launcher : copie d'Eden du joueur 2).
- **Journal** : Eden garde le texte de `svcOutputDebugString` jusqu'au saut de ligne ; le logger d'exlaunch n'en mettait pas -> messages par paquets de 4 Ko. Remplace (`plugin/overlay/source/lib/log/svc_logger.cpp`).
- [V] `ed2` (deux instances, sauvegarde du plateau) : J1 et J2 connectes, en jeu, Link du partenaire cree chez chacun, animations d'ennemis rejouees chez l'autre. [V] launcher : `--install-now` avec `eden.exe` (mod + mise a jour dans la NAND), `--duo-test` (deux Eden, 1.9.0, J1 et J2 au relais), `--pack-logs` (journaux d'Eden dans l'archive).
- Un dialogue du pare-feu Windows pour Python (relais lance sur l'adresse du reseau local par le `--duo-test`) est reste ouvert : pas touche.
- Preuves : `2026-11-16_eden-deux-joueurs_ed2.log`.

### 5.62 Un coffre chacun (2026-11-15, essai `cf1`) - [V] par les journaux, deux instances

- Demande de l'utilisateur : chaque joueur ouvre son propre coffre. `tools/build_sync_flags.py` range les drapeaux `<carte>_TBox_*_<HashId>` (1 608, cartes MainField, CDungeon, AocField, MainFieldDungeon) dans un **groupe 4 « coffres », inactif par defaut** ; ils sortaient du groupe 2 (29 931 au lieu de 31 539). Le plugin ne les envoie ni ne les applique ; le code « coffre montre ouvert, retire a 3 m » (5.61) ne sert plus que si `share_groups` contient 4.
- [V] `cf1` (fenetres reduites, verification par les journaux) : `liste blanche lue : ... coffres 1608, groupes actifs 0x6`. J2 ouvre le coffre du plateau : `MainField_TBox_Field_Stone_1122331722` (985be8e9) 0 -> 1 puis `IsPlayed_Demo000_0` (ouverture). Rien n'arrive chez J1 (aucun « ouvert par l'autre joueur »). 36 s plus tard, J1 ouvre **le meme coffre** chez lui : meme drapeau 0 -> 1 et sa propre ouverture `Demo000_0`.
- Non vu a l'image : l'objet recu (ecran occupe par l'utilisateur). Une partie coop deja jouee garde les coffres partages avant ce changement.
- Preuve : `docs/evidence/2026-11-15_un-coffre-chacun_cf1.log`.

### 5.61 Limites corrigees : coffres, cinematiques sures et partenaire loin, distance du partenaire, journaux (2026-11-15, essais `co1` a `co3`)

- **Coffre ouvert par l'autre** (`objects.cpp`) : au lieu d'etre retire, il joue la sequence `OpenWait` de sa liste `TBox_Field` (sequences `Open`, `OpenWait`, `Close`, `CloseWait`, `FrontOpen`, lues dans `TBox_Field_Stone.sbactorpack`). [V] `co1` : coffre ouvert par J2 vu ouvert chez J1 (« montre ouvert ici »). **Mais** il reste ouvrable : [V] J1 l'ouvre et recoit la Vieille chemise une seconde fois. Corrige : retire des que le joueur local passe a moins de 3 m (avant l'invite, ~1,5 m). [V] `co2` : J2 a 3 m -> « retire (pas de second contenu) », A ne donne rien. Donc : vu ouvert de loin, disparait de pres.
- **Cinematiques : seules les vraies sont partagees.** [V] Defaut grave trouve en `co2` : J2 meurt de froid (sauvetage refuse, J1 trop loin) ; son Game Over est l'evenement `Demo006_0`, annonce comme une cinematique ; rejoue chez J1 -> **Game Over chez J1** (capture). De meme `Demo000_0` (ouverture d'un coffre) etait rejoue. Regle : un evenement n'est partage que s'il a son propre paquet `Event/Demo*.sbeventpack` avec un script de camera (`.bfevtm`) : 63 sur 243 dans la RomFS 1.9.0 de l'utilisateur ; `Demo000_0`, `Demo006_0`, `Demo011_0`, `Demo025_0`, `Demo318_0` n'en sont pas. Liste generee chez le joueur par `tools/build_cutscenes.py` (`botw-coop/cutscenes.txt`, noms seulement), lue par le plugin ; aussi verifiee a la reception. [V] `co3` : « 63 cinematiques partageables » ; chargement, aide, coffre « non annoncee (evenement du jeu) ».
- **Partenaire trop loin pour une cinematique** (demande de l'utilisateur) : il rejoint le joueur (teleportation jusqu'a 250 m, voyage du jeu au-dela) puis la voit ; au plus 60 s ; si on ne peut pas s'approcher, bandeau tout de suite (`cutscene_tp=0` coupe). [V] `co2` (avant la liste) : J1 a 344 m de J2 -> voyage, arrivee, teleportation a 0,8 m, cinematique rejouee chez J1. [V] `co3` : J2 a 585 m -> voyage au point le plus proche de J1 (344 m), la teleportation finale refuse (> 250 m, peu de points sur le plateau) -> bandeau 16 s apres. Capture de l'utilisateur : J1 dans la cinematique, J2 « Voyage vers le joueur 1 (585 m) ».
- **Distance de creation du Link du partenaire** : 250 m au lieu de 120 m, reglable (`partner_range=`). Non mesure : ce qui est dessine au-dela de ~100 m.
- **Journaux** (demande de l'utilisateur) : le launcher garde le journal de chaque fenetre de jeu (`ryujinx.log`, `ryujinx-joueur-2.log`) et du relais (`relais.log`) ; bouton « Journaux a envoyer » : archive sur le Bureau (journaux + `infos.txt` : versions, mode, sans le mot de passe). [V] `--pack-logs` : archive avec 7 journaux et le resume.
- Preuves : `2026-11-15_coffres-et-cinematiques_co1-co3.log`, `..._coffre-ouvert-par-J2-montre-ouvert-chez-J1_co1.png`, `..._coffre-rouvert-contenu-en-double_co1.png`, `..._coffre-retire-de-pres-pas-de-double_co2.png`.

### 5.60 Verifications a l'image : meteo, carte, coups d'epee du partenaire, sauvetage (2026-11-15, essais `vz1`, `vz2`) - [V] a l'image, deux instances

- **Meteo** (option d'essai `-DCOOP_TEST_WEATHER=2` : J1 force la pluie 40 s, ~37 s apres l'entree en jeu) : captures declenchees par le journal du jeu. Chez les deux joueurs, ciel gris et lumiere sombre au meme moment, contre un ciel bleu juste avant ; J2 « on suit la meteo 2 de la session ». Premier essai (`vz1`) : captures prises apres la fenetre de pluie (horloges du pilote et du jeu differentes), d'ou le second.
- **Carte** : J2 envoye a ~440 m (voyage du jeu, sanctuaire Keh Namut) ; chez J1, l'ecran de la carte montre un tampon jaune a l'ouest-sud-ouest de Link, la ou est J2 ((-1427, 1988) contre (-1024, 1800)) ; journal « carte : tampon du partenaire deplace, relu en (-1427.5, 337.6, 1988.4) ». A 17 m, le tampon reste cache sous le curseur au zoom par defaut.
- **Coups d'epee du partenaire de pres** (J1 teleporte pres de J2, epee equipee, puis place a 2 m de l'axe de la camera de J2 : dans l'axe, son Link etait cache par celui de J2) : J2 voit le Link de J1 bras tendu pendant `CutS1`..`CutSF`, puis l'epee a la main droite, lame vers le bas. Pendant le coup lui-meme, la lame n'est pas nette sur ces images.
- **Sauvetage** (imprevu) : le sanctuaire Keh Namut est dans le froid ; J1, sans vetement chaud, meurt de froid ; « Link releve par le partenaire (J2 a 6 m), vie 0 -> 12 quarts », bandeau « Vous avez sauve le joueur 1 ! » chez J2. Les degats de l'environnement passent donc bien par le meme chemin.
- Preuves : `2026-11-15_verifications-a-l-image_vz1-vz2.log`, `..._meteo-pluie-chez-les-deux_vz2.png`, `..._carte_tampon-du-partenaire_vz2.png`, `..._coups-epee-du-partenaire-de-pres_vz2.png`, `..._sauvetage-bandeau-mort-de-froid_vz2.png`.

### 5.59 Attaques, tir, saut, parade et surf joues par le Link du partenaire (2026-11-15, essais `at1`, `at2`, `sp1`) - [V] par les journaux et a l'image

- Sequences du vrai joueur lues dans `Actor/ASList/Player.baslist` (paquet `GameROMPlayer` dans `TitleBG.pack` de la RomFS de l'utilisateur) : `CutS1`, `CutS2`, `CutS3` (enchainement), `CutSF` (coup final), `CutDash`, `CutFall`, `CutJumpSt`, `BowCharge`, `BowShoot`, `Jump`, `GuardJust`. Pour chacune, le clip a une main (epee) : `Sword_Attack_S1/S2/S3/SF/Dash/Fall`, `Sword_Attack_Jump_F_St`, `Bow_Attack_Charge`, `Bow_Attack_Shoot`, `Nml_Move_Run_Jump_FootL`, `Shield_Guard_Just` ; tous presents dans `Model/Player_Animation.sbfres` (verifie).
- `tools/build_puppet.py` ajoute ces 11 sequences au pantin (22 en tout). Le plugin (crochet existant, creneau 0 du joueur local) envoie `ACT <code>` a chaque action (relais : `"ACT": "i"`, 73/73) ; le pantin joue la sequence et la tient 0,6 a 2 s (durees choisies) avant de reprendre l'allure.
- [V] **Cause trouvee d'un refus de creation du pantin** (`at1`) : avec 22 sequences, le jeu refuse `CoopPlayer`, `CoopPlayer2` et `CoopPlayerS` (etat 3), repli sur le PNJ. La taille de la liste de sequences dans la table des tailles etait celle du Link du menu pause (3808 pour un fichier de 740 octets, 10 sequences) ; notre fichier fait 1272 octets. Taille desormais proportionnelle au fichier plus 1024 (7570). [V] `at2` : « CREE apres 1 images, nom="CoopPlayer" ». [S] Le refus du surf (5.28) pourrait avoir la meme cause : a reessayer.
- [V] `at2` (epee equipee chez J1, coups dans le vide) : J1 « action CutS1 / CutS2 / CutS3 / CutSF », J2 « acteur distant : action ... » dans le meme ordre, au meme rythme. Captures chez J2 : le Link de J1, vu de dos a ~6 m, change de pose (bras leves, bras ecarte).
- [V] **De pres** (essai `sp1`, une instance, `-DCOOP_TEST_SPAWN` : pantin a 3 m qui joue ses 23 sequences 4 s chacune, une capture par seconde sur un cycle) : fentes bras tendu et coup par-dessus la tete (attaques), arc bande (`BowCharge`), bras ecartes (`Jump`), garde accroupie (`GuardJust`), plus vol plane, nage a plat et escalade. Le pantin de test ne porte pas d'arme.
- [V] **Surf** : le clip `Shield_Board_Go2` est dans `Player_Animation.sbfres` ; la sequence `Surf` est rajoutee (23 sequences, taille 7817) et le pantin est cree du premier coup (`sp1`). Le refus de 5.28 venait donc de la taille de la liste. Surf d'un vrai joueur non essaye a deux (le pilote ne sait pas surfer).
- **Non verifie** : l'arme dans la main du partenaire pendant un coup (vue de pres a deux instances), arc et parade a deux instances.
- Preuves : `2026-11-15_attaques-du-partenaire_at1-at2.log`, `..._vues-par-J2_at2.png`, `..._zoom_at2.png`, `..._de-pres_sp1.png`, `2026-11-15_arc-saut-parade-du-partenaire_sp1.png` (rangee du bas ; la rangee du haut est figee par un message du jeu).

### 5.58 Cinematiques partagees (2026-11-15, essais `cs1`, `cs2`) - [V] a l'image, deux instances ; mode « deux sur ce PC » corrige

**Source** : decompilation zeldaret/botw (1.5.0) : `evt::Manager::callEvent(const Metadata&, Actor* = nullptr, void* = nullptr)` ; `Metadata(const char* event, const char* entry_point, const char* type = "")` (0x158 octets) ; `TimeMgr::callBloodMoonDemo` fait `callEvent(evt::Metadata("Demo011_0"))`.
**Mesure 1.9.0** (`tools/analysis/xref.py`, chaine `Demo011_0` -> une seule reference, fonction `main+0x1425c5c`, meme forme que la decompilation) :
- instance de `evt::Manager` a `main+0x1e3a638` ; `Metadata(event, entry, type)` a `main+0x11126b8` (appelee avec x2 = x1 et x3 = "") ; `callEvent` a `main+0x110d500` (refuse si l'acteur est a l'etat 3) ; destructeur de `Metadata` a `main+0x11128b4` ; la fonction reserve 0x180 octets pour la Metadata.
- les deux fonctions publiques d'appel d'evenement (`0x110d500`, 9 appels ; `0x110d590`, 19 appels) appellent `main+0x110d1b8(mgr, demande, &code)`. Celle-ci lit la Metadata a `demande+0x38`, le nom de l'evenement par `Metadata+0x30` (`mEventName.mStringTop`, compare a « Demo ») et le point d'entree par `Metadata+0x88` : disposition de la decompilation confirmee.
**Fonctionnement** (`cutscene.cpp`) : crochet sur `0x110d1b8`. Un evenement « Demo... » accepte chez un joueur est annonce (`DEMO <evenement> <entree>`, relais : `"DEMO": "nn"`, 72/72 essais automatiques). Chez l'autre, apres 1,5 s : si le partenaire est a 50 m au plus (`cutscene_range=`), la meme `Metadata` est construite et `callEvent` appele ; sinon bandeau « Joueur N regarde une cinematique ». Gardes : rien n'est annonce pendant les 30 premieres secondes en jeu ; pas de rejeu si le jeu local a demande la meme cinematique dans les 2 minutes ou pendant l'attente ; `Demo011_0` (lune de sang) jamais rejouee, elle arrive deja dans les deux mondes. `cutscene=0` coupe tout. Durees choisies, pas mesurees.
- [V] `cs1` (outil `drive.py ... demo`, qui demande `Demo011_0` au jeu de J1 et l'annonce) : J1 « evenement demande : Demo011_0 -> accepte », J2 « rejouee ici (partenaire a 0 m) -> acceptee ». A l'image : la lune rouge chez les deux, avec « Link... » chez J2.
- [V] `cs1` a aussi montre des evenements que chaque jeu demande de lui-meme : `Demo025_0` a l'entree en jeu, `Demo318_0` environ 2 min apres (message d'aide de la tablette, [S]). Ils etaient rejoues en double ; corrige par les gardes. `cs2` : `Demo025_0` « non annoncee » chez les deux ; `Demo318_0` vue une seule fois chez chacun.
- [V] `cs2` : J2 envoye a 462 m (voyage du jeu), J1 relance la cinematique : J2 « bandeau seulement », bandeau vu a l'image.
- **Non verifie** : une vraie cinematique de l'histoire (tour, souvenir, Creature divine) : les sauvegardes de test sont sur le plateau. [S] Une cinematique qui deplace Link ou qui depend de l'avancement de la quete pourrait faire de meme chez le partenaire proche, ou etre refusee par son jeu (alors bandeau).
- Mode « deux sur ce PC » du launcher (5.57 bis) : l'echec de connexion du joueur 2 venait de l'essai (chemin de donnees relatif : Ryujinx, lance depuis son dossier, retombait sur le dossier habituel de l'utilisateur, sans le plugin ; c'est la fenetre du joueur 1 qui ne se connectait pas). Le launcher passe maintenant un chemin complet. [V] `--duo-test` : J1 et J2 se connectent, chacun sur son dossier (journal `ryujinx.log`, `ryujinx-joueur-2.log` dans le dossier du launcher). Pendant les deux premiers essais, la fenetre du joueur 1 a donc ouvert le dossier Ryujinx habituel de l'utilisateur jusqu'a l'ecran-titre (aucune partie chargee, plugin absent).
- Preuves : `2026-11-15_cinematiques-partagees_cs1-cs2.log`, `..._cinematique-J1_lune-de-sang_cs1.png`, `..._cinematique-rejouee-chez-J2_cs1.png`, `..._cinematique-bandeau-partenaire-loin_cs2.png`.

### 5.57 Sauvegarde de la partie coop gardee par le serveur (2026-11-15) - [V] sans le jeu (relais lance par le launcher)

Demande de l'utilisateur : « un systeme de serveur que les deux joueurs rejoignent, comme une sauvegarde ».
- Deja en place (5.5, 5.12) : le relais retient les drapeaux partages (definitifs et « lune de sang »), l'heure et le jour de la session ; `--state fichier.json` les garde sur disque (ecrit au plus toutes les ~5 s quand quelque chose change, fichier remplace d'un coup) et les relit au demarrage ; a l'entree en jeu chaque jeu demande l'etat complet (STATE) **et renvoie tous ses drapeaux partages a 1** (`g_ResyncRequested`, flags.cpp) : la sauvegarde du serveur est donc l'union de la progression des deux jeux.
- Manquait : le launcher lancait le relais **sans** `--state` (tout etait perdu a sa fermeture). Corrige : `--state %LOCALAPPDATA%\BotwCoop\parties\partie-coop.json` et `--log ...\relais.log` ; le pied de page affiche « Partie coop : N elements partages · sauvegardee ... » (hote) ou « gardee par l'hote » (invite), rafraichi toutes les 10 s.
- Pas de bouton « nouvelle partie » : vider le fichier ne remettrait rien a zero, puisque chaque jeu renvoie sa progression en entrant en jeu.
- [V] Essai sans le jeu (option `--relay-test`, client qui imite un jeu : VER puis 3 FLAG) : apres arret brutal du relais (comme a la fermeture du launcher), le fichier contient les 3 drapeaux ; le relais relance les redonne (STATE -> 3 FLAG, STATEEND 3) ; le launcher journalise « Partie coop reprise : 3 elements ».
- Non mesure dans cet essai, verifie avant (5.5) : l'arrivee d'un jeu en cours de partie. Non verifie : deux PC, et l'hote qui change d'une partie a l'autre (la reconstruction repose sur le renvoi des drapeaux deja verifie en 5.5 / 5.26).
- Vu en passant : l'auto-mise a jour du launcher a fonctionne de bout en bout (exe d'essai numerote 0.95.0 remplace par le 0.96.0 de la release, ancienne copie supprimee au redemarrage).

### 5.56 Ennemis : position essayee en combat ; animations annoncees et rejouees ; combat a l'epee (2026-11-15, essais `eb1` a `eb6`) - [V] par les journaux et a l'image, deux instances

Synchro des ennemis reprise a la demande de l'utilisateur (en pause depuis le 2026-11-13).

**Outils d'essai** (build `-DCOOP_REMOTE_PAD`) : `drive.py <nom> approach` (bit 53, `warp::DebugApproachEnemy`) pose Link a 12 m du Bokoblin **actif** le plus proche, de son cote ; `drive.py <nom> bring` (bit 54) amene ce Bokoblin a 8 m devant le joueur, au sol (meme fonction que `drop`, 1,5 m de haut). Remarque : avec PowerShell, separer les commandes de `drive.py` par `/` ; la virgule est avalee par PowerShell (la commande ne faisait rien, sans erreur).

**Position en combat (essais `eb1`, `eb2`)** :
- [V] `eb1` : un Bokoblin amene a 120 m de son camp s'anime (baton leve, accroupi) mais ne se deplace plus et ne touche jamais Link ; [S] l'IA est perturbee par l'eloignement du camp. Essai sans valeur pour le combat ; ce cas n'arrive pas en jeu normal.
- [V] `eb2` : Bokoblin amene pres de son camp : il vient vers Link (8 m en 3 s) ; chez J2, la copie est au meme endroit (ecart < 0,3 m apres 10 corrections) et sur l'image dans la meme pose. Le pilote ne sait pas contourner le rocher du camp : vues souvent masquees.

**Animations (essais `eb3`, `eb4`)** :
- Crochet existant sur le demarrage des sequences (`main+0x149f24c`, `anim_state.cpp`, NOTES 5.28) : pour chaque ennemi de carte actif a moins de 150 m, la liste de sequences (`Actor+0x560`) est inscrite dans une table de 32 cases (lue par le crochet, tous fils).
- [V] Les Bokoblin utilisent le creneau 0, banque 0 (`BattleWait`, `Search`, `Run`, `Turn`, `Notice`, `GrabAndShoot`, `Squat`, `Talk`, `Dance`, `ListenStart` vus dans les journaux).
- Celui qui fait foi (le plus proche, regle de 5.25) annonce chaque sequence demarree sur le creneau 0 : `EAS <hachage> <nom>` (relais : `"EAS": "xn"`, 71/71 essais automatiques). L'autre la rejoue sur sa copie (`PlayActorSequence`, creneau 0) ; en mode 2 (par defaut, `enemy_anim=` dans `botw-coop.txt`, 0 = rien, 1 = rejeu sans blocage), il **bloque les sequences que sa propre IA lance sur cette copie**, sauf pendant 2 s apres un coup porte par son joueur (vie baissee chez lui) ou si elle est morte chez lui (choix, pas une mesure).
- [V] `eb3` : J1 fait foi (2 m), J2 suit : `GrabAndShoot` / `BattleWait` annonces par J1, rejoues chez J2 dans le meme ordre ; chez J2 les sequences propres de l'IA (`Search`, `Run`, `Turn`, `Notice`) bloquees (17 rejouees, 17 bloquees). Images : meme Bokoblin, meme pose, meme projectile lance dans les deux mondes (`2026-11-15_ennemi-anime-par-J1_vu-par-J1_eb3.png`, `..._vu-par-J2_eb3.png`).
- [V] Bascule : J1 s'eloigne a 12,1 m, J2 a 2,8 m fait foi ; J1 passe en « on suit » et rejoue les sequences annoncees par J2 (8 rejouees).
- [V] `eb4` : coup du joueur qui suit (outil `hurt`, ecriture de la vie, pas un vrai coup) : 13 -> 8 chez J1, appliquee chez J2 (celui qui fait foi). Aucune sequence laissee a l'IA locale : l'ecriture de la vie ne declenche pas de reaction, donc la fenetre de 2 s n'est pas verifiee.
- **Vrai combat a l'epee (essai `eb6`, build `-DCOOP_TEST_GIVE`, epee equipee par le menu chez les deux)** : nouvelle commande `drive.py <nom> holdpress ZL Y n` (ZL tenu = verrouillage, n coups de Y). Pres du rocher du camp les coups ne touchent pas (`eb5`) ; dans la prairie de depart, oui.
  - [V] J1 frappe deux fois : chez J1 « SmallDamage » x2, vie 13 -> 8 -> 3, annoncee ; chez J2 « SmallDamage » rejoue deux fois et vie appliquee 13 -> 8 -> 3. Le Bokoblin s'enfuit (« Search », « Run » rejoues) : position identique dans les deux mondes ((-1041.12, 1814.98) contre (-1041.12, 1814.99)).
  - [V] J2 l'acheve : chez J2 « Die », vie 3 -> 0, le jeu pose `MainField_Enemy_Bokoblin_Junior_1384488657` (09ac3cb2), envoye ; chez J1 « drapeau recu ... mis a 1 » puis « vaincu par l'autre joueur -> retire ici ». A l'image : le Bokoblin a disparu chez J2, butin au sol.
  - Defaut d'essai : J1 est tombe de la falaise en marchant vers l'ennemi en fuite (pilote sans image).
- **Non verifie** : degats faits a un joueur par un ennemi (les cœurs n'ont pas bouge pendant les essais), reaction de la copie suivie a un coup de son propre joueur (fenetre de 2 s), ennemis autres que les Bokoblin, creneaux autres que 0, plus de deux joueurs.
- [S] Limite connue : la copie suivie n'attaque que par l'animation rejouee ; si son projectile ou son coup touche le joueur local, c'est le jeu local qui decide (non mesure).
- Preuves : `2026-11-15_ennemis_animations-annoncees-et-rejouees_eb3.log`, `2026-11-15_ennemis_bascule-et-vie-depuis-le-joueur-qui-suit_eb4.log`.

### 5.55 Le Link du partenaire qui n'apparaissait pas : cause et correctif (2026-11-15, essais `ph1`-`ph3`, `hw1`-`hw3`, `pv1`-`pv4`) - [V] par les journaux et a l'image

- Decompilation (`actBaseProcInitializer.cpp`, `TaskMgr.cpp`, `actBaseProcCreateTask.cpp`, `actBaseProcHandle.cpp`) : sans poignee, la demande prend une tache libre et son echec n'est jamais signale ; avec une poignee, l'unite de creation (`BaseProcUnit`, pool de 256) donne l'etat : 1 en cours, 2 pret, 3 pas d'acteur (`onBaseProcCreationFailed` avec acteur nul : la fabrique n'a rien produit), 5 annule.
- `ph1`-`ph3` (option d'essai, Link cree avec poignee, 6 demarrages) : 6 reussites en 1-2 images (etat 1 -> 2).
- **Adresse 1.9.0 de `BaseProcHandle::releaseAndWakeProc` : `main+0x1516b74`**. Methode : chaines de debogage de `BaseProcUnit::setProc` (« %s, %d, %d, %s, ( %p:%p ) », refs `main+0x1516cf8`, `+0x1516d98`), `cleanUp` (« %d, ( %p:%p ) », `+0x1516eb8`, `+0x1516f04`) et `reset` (« BaseProcUnit:%p, %p », `+0x1516f7c`) ; juste avant, deux fonctions identiques (`+0x1516a74`, `+0x1516b74`) testent `mUnit->mStatus == 2` puis appellent une routine commune (`+0x1516abc`) avec 0 ou 1 ; celle-ci echange la poignee contre `gDummyProcHandle` (`main+0x1e93768`), prend l'acteur (+0x10) puis appelle soit `(acteur, 0)` -> `+0x15161dc` (`wakeUp(SleepWakeReason::_0)`), soit `+0x1515b24` ; au retour `mUnit = 0`. Conforme a la decomp. La chaine de `wakeUp` (« BaseProcUnit:%p BaseProc(... ») n'est plus dans l'image 1.9.0.
- Plugin : le Link est cree avec poignee (`game::RequestCreateActor`), puis `game::ReleaseAndWakeActor` des l'etat 2. [V] `hw2` : Link reveille dessine et anime chez J2 (capture `2026-11-15_link-cree-avec-poignee-reveille_hw2.png`).
- [V] **Cause** : `hw1` : J1 recoit **etat 3 des la 1re image a chaque demande** (4 de suite, puis la relance de 90 s), alors que le PNJ est cree juste apres : le jeu refuse `CoopPlayer` pour toute la session. Avant, le plugin attendait 601 images pour rien.
- Correctif : deux copies generees par `tools/build_puppet.py`, `CoopPlayer2` (meme tas) et `CoopPlayerS` (tas de 560 000) ; le plugin passe au nom suivant a chaque echec (et a chaque relance de 90 s) avant le PNJ.
- [V] `pv1`-`pv4` (8 demarrages) : 2 refus de `CoopPlayer` (etat 3 : `pv3` chez J2, `pv4` chez J1), **`CoopPlayer2` cree a l'image suivante les deux fois**, aucun repli sur le PNJ. Le refus est donc lie au nom (le jeu garde l'echec d'un nom), pas a la memoire. Capture : `2026-11-15_link-de-remplacement-CoopPlayer2_pv3.png` (J2 voit le Link de remplacement).
- Non vu : refus de `CoopPlayer2` aussi (`CoopPlayerS` puis le PNJ prendraient le relais) ; cause premiere du refus d'un nom (non decompilee : `ActorCreator::doCreateProc`).
- Preuve : `docs/evidence/2026-11-15_creation-du-link-poignee-et-copies.log`.

### 5.54 Endurance, noms des objets dans les bandeaux, echecs de creation du Link (2026-11-15, essais `sk3`, `gn1`)

- [V] **Endurance `sk3`** (deux instances, ecran 2, `-DCOOP_REMOTE_PAD -DCOOP_TEST_WEAR`, `tools/soak.py` 30 min ; table de 4 043 pieces et 795 pieces teintes chargee) : **31 min sans plantage** ni deconnexion. 62 et 61 releves de performance : 29,6 images/s en moyenne (22 au chargement, 30 ensuite), plugin 0,85 ms et 0,77 ms par image en moyenne (0,2 ms les premieres minutes, puis ~0,8-1,0 ms une fois les deux joueurs en jeu), maxima 34 et 37 ms (chargement). J1 est tombe dans un creux a y = 222 et l'outil de promenade ne l'en a pas sorti (outil, pas le mod). Journal : `docs/evidence/2026-11-15_endurance-31-min-sk3.log`.
- [V] **Noms des objets dans les bandeaux de don** : `tools/build_item_names.py` lit les textes francais du jeu (`Pack/Bootup_EUfr.pack` -> `Message/Msg_EUfr.product.ssarc` -> `ActorType/<profil>.msbt`, etiquettes `<acteur>_Name`, balises 0x0E/0x0F retirees) et ecrit `botw-coop/item-names.bin` (992 noms, meme forme que `gear-map.bin`, signature `CIN1`). Bandeaux : « Don au joueur N : <nom> » et « Don du joueur N : <nom> » ; l'ancien libelle (« une arme »...) reste si le nom manque. Essai `gn1` (deux instances) : arc lache par J1 -> J2 affiche « Don du joueur 1 : Arc de voyageur » (apres fermeture de l'aide « Change Bow ») ; epee lachee -> J1 affiche « Don au joueur 2 : Épée de voyageur » (accent correct). Captures `2026-11-15_bandeau-don-nom-arc-J2_gn1.png`, `..._epee-J1_gn1.png`, `..._epee-J1_zoom_gn1.png`.
- [X] **Le Link du partenaire (`CoopPlayer`) n'est souvent pas cree** : releve sur 181 journaux de `build/runs` : 52 ont au moins un echec, 23 ou il n'est jamais cree (repli sur le PNJ). Pas lie aux teintures (deja frequent le 2026-11-14 et le matin du 15). `gn1` : J1 echoue 4 fois (601 images chacune) puis la relance de 90 s echoue aussi, alors que J2, au meme endroit, le cree en 5 images et que le PNJ de repli est cree en 15 images chez J1. Le jeu n'etait **pas** en pause (minuteur de lune de sang en marche pendant les echecs). La liste d'acteurs de J1 ne contient aucun `CoopPlayer`, nulle part.
  - D'apres la decompilation (`actActorCreator.cpp`, `actBaseProcCreateTask.cpp`, `actBaseProc.cpp`) : la demande est acceptee (`requestCreateActor` renvoie vrai, notre journal « demandee »), puis l'echec arrive dans la tache de creation, a `BaseProc::init` (`prepareInit_` ou `init_` de l'acteur), qui n'est pas decompile pour `Actor`.
  - Pistes non essayees : creation avec poignee pour lire l'etat de l'unite apres l'echec ; taille du tas de l'acteur (`instSize` 700 000) ; fichiers du pantin qui portent les noms de ceux du moine (`Actor/AIProgram/...`).
- Outil : `soak.py` s'arrete en code 1 quand on coupe les jeux a la fin (normal).

### 5.53 Couleurs de l'armure : la cause etait la teinture (2026-11-15, analyse des fichiers ; essais `dy1` a `dy5`) - [V] a l'image

- **Resultat a l'image (ecran 2)** :
  - `dy2` (une instance, `VariationMatAnim` = `Head_ftp`) : pieces `_T01` creees, couleur **inchangee** (capuche grise). Le nom attendu est **sans le suffixe** : les listes de modeles du jeu ecrivent `Bear_Color` (Animal_Bear_B, image 1) pour l'animation `Bear_Color_ftp` d'`Animal_Bear.sbfres` (242 listes du jeu utilisent ce champ, toutes lues). Corrige : `Head`, `Upper`, `Lower`.
  - `dy2` aussi : la capuche relevee est portee sous le nom `Armor_001_Head_B` alors que l'inventaire dit `Armor_001_Head` ; la teinture n'etait pas trouvee. Corrige (`_B` retire pour la recherche) ; journal suivant : `portee Armor_001_Head_B.01 / Armor_001_Upper.01 / Armor_001_Lower.01`.
  - [V] `dy3` (une instance, teinture 1) : le pantin porte capuche et tunique **bleues**, motif identique a celui de J1. Captures `2026-11-15_teinture-bleue-partenaire_dy3.png`, `..._zoom_dy3.png`, journal `2026-11-15_teinture-bleue-dy3.log`.
  - [V] `dy4` (`-DCOOP_TEST_DYE=0`) : **valeur 0 = couleur d'origine** : menu de J1 avec icones et tenue grise / rouge et verte / beige, pantin identique (acteurs `CoopGear_Armor_001_*` sans `_T`). Captures `2026-11-15_couleur-d-origine-menu_dy4.png`, `..._partenaire_dy4.png`, `..._partenaire_zoom_dy4.png`, journal `..._dy4.log`.
  - [V] `dy5` (deux instances, teinture 1) : J1 equipe la tenue par le menu ; J2 cree `CoopGear_Armor_001_Head_B_T01`, `_Upper_T01`, `_Lower_T01` et voit J1 en capuche, tunique et pantalon **bleus**. Captures `2026-11-15_teinture-vue-par-J2_dy5.png`, `..._zoom_dy5.png`, journal `2026-11-15_teinture-deux-instances-dy5.log`.
- **Non verifie** : les 14 autres teintures et les autres armures (meme mecanisme, courbes verifiees dans les fichiers) ; `Armor_048` (animation de parametres `fsp` en plus) ; changement de teinture en cours de partie (teinturerie).


- [V] par lecture des fichiers de la RomFS 1.9.0 de l'utilisateur (`Model/Armor_001.sbfres`, `.Tex.sbfres`, icones `UI/StockItem`, extraits dans `build/`, hors git) :
  - le materiau de chaque piece pointe sur `<...>_Alb.0` (pointeurs releves dans le modele) ;
  - textures decodees (BC1, Tegra) : `Armor_001_Hood_Alb.0` gris sombre a motif clair, `Alb.1` bleu ; `Armor_001_Upper_Alb.0` tunique rouge a parties vertes, `Alb.1` bleue. C'est exactement ce que J2 voyait (5.36 : capuche gris sombre a motif, manches brun-rouge et vert) ;
  - l'animation `<Emplacement>_ftp` (Head, Upper, Lower ; 15 images, 16 textures) montre `_Alb.k` a l'image k : verifie sur les **66 materiaux** des 53 modeles teintables (courbes lues : images u8, cles s8 + decalage) ;
  - icones : `Armor_001_Upper.sbitemico` (origine) est rouge et vert, `Armor_001_Upper.01` a `.15` sont les 15 teintures, `.01` bleue ;
  - dans le jeu de J1, la tenue donnee par l'option d'essai (`AddInventoryItem` avec la valeur **1**, journal `wb1` : `Armor_001_Upper type=5 valeur=1`) s'affiche **bleue** avec des icones bleues (capture du menu du 2026-11-14).
- Conclusion : le partenaire montrait la **couleur d'origine** ; c'est la tenue de J1 qui etait **teinte en bleu** (valeur 1 = teinture 1). Valeur 0 = couleur d'origine : verifie a l'image (`dy4`).
- Correctif :
  - `tools/build_puppet.py` : pour chaque piece dont le modele a `<Emplacement>_ftp`, 15 acteurs `CoopGear_<modele>_T01` a `_T15` dont la liste de modeles joue cette animation a l'image k (`VariationMatAnim` = `<Emplacement>` sans suffixe, `VariationMatAnimFrame` ; aussi `VariationShaderAnim` si `<Emplacement>_fsp` existe, `Armor_048`). Cle dans `gear-map.bin` : CRC32 de `"<piece>.<kk>"` (nom des icones). Resultat : 911 acteurs `CoopGear_*` (116 + 795), 3 630 pieces teintes pour 242 pieces teintables, `ActorInfo` 1,97 -> 2,17 Mo decompresse (pas d'entree dans la table des tailles).
  - plugin : `gear.cpp` lit la valeur de la piece equipee (inventaire, types 4 a 6) ; si elle vaut 1 a 15 et que la table connait `"<piece>.<kk>"`, c'est ce CRC32 qui est annonce (message `GEAR` inchange). `config.cpp` : table d'armure portee a 4 500 entrees (armes : 600).
  - option d'essai `-DCOOP_TEST_DYE=k` : valeur des pieces d'armure donnees par `COOP_TEST_GIVE` (defaut 1, comme avant).
- Pourquoi `cc5` / `cc7` (5.36) ne montraient rien : `VariationMatAnim` etait joue a l'**image 0**, qui est justement la couleur d'origine.
- `dy1` (une instance, `COOP_TEST_GIVE` + `COOP_TEST_SPAWN`) : arrete une premiere fois (fenetre reduite, PC utilise), puis refait sur l'ecran 2 : pieces `_T01` de la tunique et du pantalon creees, partenaire cache par l'herbe.
- Outil : `tools/check_dyes.py` refait la verification des courbes et compare les icones.
- Preuve : `docs/evidence/2026-11-15_teintures-analyse.txt` (chiffres seulement, aucune image du jeu dans le depot).

### 5.52 Arme du decor jamais donnee, Link redemande apres un repli, cheveux apres une capuche (2026-11-15, essais `bw5`, `up1`)

- **Arme du decor** (defaut vu en `bw4`, 5.51) : une arme `Weapon_*` qui « quitte Link » n'est donnee que si l'inventaire a perdu un exemplaire du meme nom (sortie vue jusqu'a ~2 s apres le lacher, `TakeRemoved`). [V] `bw5` (journaux) : J1 passe contre un ratelier, `Weapon_Sword_019 a quitte Link` quatre fois, J2 a 1,9 m de l'epee : **aucun don**, les six armes du ratelier toujours la. Don normal toujours bon : epee lachee -> `sorti de l'inventaire` -> donnee a 1,6 m, bandeaux des deux cotes. Remarque : « Drop » est grise par le jeu quand Link est perche sur un rebord.
- **Link du partenaire perdu pour la session** : [V] `bw5`, chez J2 apres un voyage (StartTravel) : 4 creations de `CoopPlayer` sans resultat (601 images chacune), repli sur le PNJ `Npc_Kakariko003` (bonnet gris), garde ensuite jusqu'a la fin. Cause des echecs : je ne peux pas confirmer (chez J1, creation reussie apres son propre voyage ; dans `ch5`, reussie apres un voyage de J2). Correctif (`remote_actor.cpp`) : tant que le PNJ de repli est en place, le Link est redemande a cote toutes les 90 s ; s'il apparait, il remplace le PNJ (PNJ retire) ; sinon PNJ garde. [V] `up1` (`-DCOOP_TEST_PUPPET_FAIL=4`, deux instances) : 4 echecs simules -> PNJ ; 90 s apres, `nouvel essai du Link` -> `Link apparu apres 5 images, il remplace le PNJ (PNJ retire)`, des deux cotes ; listes d'acteurs : `CoopPlayer` + piece de tete, plus de PNJ.
- **Cheveux apres une capuche** : [V] `up1`, J1 porte la capuche hylienne (piece `CoopGear_Armor_001_Head` chez J2), la retire par le menu (« Remove ») -> chez J2 `CoopGear_Armor_Default_Head` ; a l'image chez J2 : le partenaire a ses cheveux et sa queue de cheval. Captures `2026-11-15_cheveux-apres-capuche-retiree_up1.png`, `..._zoom_up1.png`. La capuche du partenaire, vue en `bw5`, est grise (couleurs, 5.36).
- Preuves : `2026-11-15_don-refuse-arme-du-decor_bw5.txt`, `2026-11-15_repli-pnj-puis-link_bw5-up1.txt`, `2026-11-15_pnj-de-repli-apres-voyage_bw5.png`.
- **Dons de bouclier et de materiau a l'image** : [V] `gs2` (deux instances) : bouclier en bois lache par le menu -> chez J1 « Vous avez donné un bouclier au joueur 2 » ; chez J2 recu (journal) et trois boucliers dans l'inventaire, le nouveau marque (son bandeau est passe pendant les captures de J1, non vu). Pomme tenue (menu, X puis A « Add », B) puis posee par A pres de J2 -> chez J1 « Vous avez donné un objet au joueur 2 » ; chez J2 pommes 10 -> 11 (`relu dans l'inventaire Item_Fruit_A valeur=11`), « Joueur 1 vous a donné un objet » (journal). Preuves `2026-11-15_dons-bouclier-materiau_gs2.txt`, `..._don-de-bouclier-inventaire-J2_gs2.png`, `..._bandeau-don-de-bouclier_gs2.png`, `..._bandeau-don-de-materiau_gs2.png`.
- Menage (accord de l'utilisateur, « fait le mieux ») : les 22 copies inutiles de `CoopArmor_Default*.sbfres` (essai `ch2`) supprimees de `build/` ; aucune reference restante.
- Vu en passant, non touche (demande de l'utilisateur) : la synchronisation de position des ennemis journalise `on suit la copie de l'autre joueur` pour des gardiens (`Enemy_Guardian_A_Fixed_Moss`).

### 5.51 Dons a l'image, bandeaux lisibles, bandeau retenu pendant une pause du jeu (2026-11-15, essais `bw1` a `bw4`)

- [V] `bw1` (deux instances, `-DCOOP_TEST_GIVE`, a l'image) : **don d'arc** : J1 lache l'arc du voyageur par le menu (« Drop ») a cote de J2 ; donne a 2,7 m ; chez J2, l'aide du jeu « Change Bow » s'ouvre (second arc obtenu) et l'inventaire montre deux arcs du voyageur, le nouveau marque. Captures `2026-11-15_don-d-arc-menu-J1_bw1.png`, `..._inventaire-J2_bw1.png`.
- Defauts vus et corriges :
  - Bandeaux avec le nom interne (« Joueur 1 vous a donné : Weapon_Bow_001 »). Les noms du jeu en clair ne sont pas dans la RomFS extraite (`build/romfs-1.9.0` : `Actor`, `Model`, `Pack`, `System`, sans `Bootup_*`) : le bandeau donne la categorie, d'apres le debut du nom d'acteur (`Weapon_Bow_` arc, `Weapon_Shield_` bouclier, autre `Weapon_` arme, sinon objet). Sens donneur : « Vous avez donné une arme au joueur 2 ».
  - `bw2` : un don recu pendant une aide du jeu (« Change Bow », « Change Weapon ») n'etait jamais vu. `notify.cpp` attend maintenant que le jeu reprenne : la pause est reperee au minuteur de lune de sang, qui avance en jeu et reste fige en pause (journal de `bw2` : 205,6 fige pendant l'aide). Au plus 120 s d'attente.
  - `bw3` : arc lache par le menu, pose a 2,3 m du partenaire, **aucun don** : l'arme tombe entre deux releves (toutes les 3 images) sans etre vue portee, alors que la surveillance ne partait que d'une arme vue portee puis plus. Ajout : une arme au sol a moins de 3 m de Link dont l'inventaire vient de perdre un exemplaire du meme nom (15 s) est surveillee aussi.
- [V] `bw4` (a l'image, deux instances) : arc lache -> `au sol pres de Link, sortie de l'inventaire, surveillee` (nouveau chemin) ; tombe a 3,2 m de J2, au-dela de la portee (3 m) : pas de don, comme prevu. Epee lachee a 1,9 m : donnee ; chez J1 « Vous avez donné une arme au joueur 2 » ; chez J2 l'aide « Change Weapon » s'ouvre, le bandeau attend (`bandeau indisponible`... puis `bandeau demande` a la fermeture de l'aide) et s'affiche : « Joueur 1 vous a donné une arme ». Captures `2026-11-15_bandeaux-de-don_bw4.png`, `..._bandeau-don-apres-aide-du-jeu_bw4.png` ; journaux `2026-11-15_dons-bandeaux-bw1-bw4.txt`.
- Vu en passant (`bw4`, non corrige) : J1 passant pres d'armes posees au sol (ruines du plateau) : `Weapon_Sword_019 a quitte Link, surveillee 10 s` ; une arme du decor a traverse la zone « portee ». Partenaire loin : rien donne. Avec un partenaire a moins de 3 m, une arme du decor pourrait lui etre donnee (non essaye).
- Non verifie : bandeau en attente quand le minuteur de lune de sang est remis a zero (lune de sang) ; don de bouclier et de materiau a l'image.

### 5.50 Essais a l'image (2026-11-15, essais `mk1`, `go1` a `go3`) et defaut du Game Over corrige

- [V] a l'image, deux jeux cote a cote sur l'ecran 1 (`run-live.ps1 -Screen 1`) :
  - **Partenaire sur la carte** (5.43) : J2 a 55 m -> une feuille (icone 34) sur la mini-carte de J1, devant Link, et sur l'ecran de la carte a cote de « Current Location ». Capture `2026-11-15_partenaire-sur-la-carte_mk1.png`.
  - **Link du partenaire** : a 2 m, de face, dans le bon sens, pose au sol, des deux cotes. **Defaut vu : il est chauve** (pas de cheveux, ni queue de cheval). Capture `2026-11-15_link-partenaire_mk1.png`.
  - **Bandeau** : chez le joueur releve, « Sauvé par Joueur 1 ! (prochain dans 120 s) », accents justes. Celui du sauveteur (« Vous avez sauvé le joueur 2 ! ») est demande (journal) mais pas vu : captures trop tardives. Capture `2026-11-15_bandeau-sauvetage_mk1.png`.
- **Defaut trouve et corrige : Game Over avec un partenaire.** [V] `mk1` : apres un Game Over de J2 et « Continue », ecran de chargement bloque plus de 3 min ; le plugin continuait d'ecrire dans le Link du partenaire (le joueur se lit encore pendant ce chargement). [V] `go1` (un seul jeu) : rechargement normal, monde pret 16 s apres. Correctif (`remote_actor.cpp`) : des que le monde n'est plus pret, le partenaire et ses pieces sont retires par nous et ne sont plus touches. [V] `go3` : `monde en chargement, personnage retire` -> monde pret 14 s apres -> partenaire recree 20 s plus tard. Les essais precedents (rv2, rv7, rv8) s'arretaient avant la fin du chargement : le « le monde se recharge » de 5.37 n'etait pas verifie.
- **Cheveux du partenaire : non resolu.** Constate : sur le Link local tete nue sont poses `Armor_Default_Head`, `_Upper`, `_Lower`, `_Extra_00`, `_Extra_01` (`drive.py ... actors`, essai `ac1`) ; leur archive `Model/Armor_Default.sbfres` (+ `.Tex`) n'est que dans `Pack/TitleBG.pack` et contient les meches `Hair_A_1`... (materiau `Mt_Hair`). Essais, tous en echec :
  - `go2` (trois pieces par defaut) et `ch1` (tete seule) via `CoopGear_Armor_Default_*` : **les deux jeux se figent** a la premiere demande de creation (aucune exception dans le journal de Ryujinx).
  - `ch2` : meme chose avec une copie de l'archive sous un autre nom (`Model/CoopArmor_Default.sbfres`, tiree de `TitleBG.pack`) : fige aussi.
  - `ch3` : les cheveux en second modele de `CoopPlayer` (`ModelData_1` : `Armor_Default` / `Armor_Default_Head`) : pas de gel, mais `CoopPlayer` n'est plus jamais cree (3 echecs).
  - Conclusion provisoire (fausse, voir plus bas) : un acteur a nous ne sait pas charger ce modele.
- **Cheveux du partenaire : resolu.** Vraie cause des gels `go2`, `ch1`, `ch2` et `ch4` (`ch4` : tete seule, archive d'origine, gel aussi) : le nom de la piece etait calcule dans une variable `static const` locale, initialisee au premier appel par `Crc32(...)` (fonction non `constexpr`) ; le premier passage figeait le jeu (sans doute la garde d'initialisation `__cxa_guard` dans le plugin, je ne peux pas confirmer le mecanisme exact). Correctif (`gear.cpp`) : `Crc32` est `constexpr`, la valeur est calculee a la compilation. Tete nue chez le partenaire (aucune piece de tete annoncee) -> on pose `CoopGear_Armor_Default_Head` (archive d'origine `Model/Armor_Default.sbfres`, rien de copie).
  - [V] `ch5` : aucun gel ; `CoopPlayer` et `CoopGear_Armor_Default_Head` crees des deux cotes, a la position du partenaire (`drive.py ... actors`). A l'image chez J1 : le Link du partenaire a ses cheveux et sa queue de cheval, a la bonne place sur la tete. Captures `2026-11-15_cheveux-partenaire_ch5.png` et `..._zoom_ch5.png`. Chez J2 : piece presente (liste des acteurs), non vue a l'image (camera de J2 mal placee pendant l'essai).
  - Non verifie : cheveux quand le partenaire porte une piece de tete puis la retire en jeu (le code remet alors la piece par defaut).
  - Fichiers generes de `ch2` (`build/deploy/romfs/Model/CoopArmor_Default*.sbfres`) inutiles : supprimes le 2026-11-15 avec l'accord de l'utilisateur (5.52).
- **Bandeau du sauveteur : [V] a l'image** (essai `sb1`, deux instances, partenaires a 22 m, chute de 50 m de J2 par `drive.py ... lift`, deux fois) : chez J1, « Vous avez sauvé le joueur 2 ! », accents justes, visible environ 2 a 4 s (sur 2 des 7 captures prises toutes les 1,8 s). Chez J2 : releve, vie 0 -> 12 quarts, « Sauvé par Joueur 1 ! ». Preuves `2026-11-15_bandeau-du-sauveteur_sb1.png` et `.txt`.
- Outil : `drive.py ... hold` envoyait des appuis de 300 ms toutes les 200 ms ; sous la charge de deux jeux, un message en retard coupait le maintien (clic vu relache apres 0,7 a 1,3 s, teleportation jamais declenchee). Appuis de 600 ms : maintien reconnu (essai `sb1`, « partenaire trop loin (484 m) » affiche au lieu de rien).
- Preuves : `docs/evidence/2026-11-15_game-over-recharge-go1-go3.txt`, `2026-11-15_apres-game-over_go3.png`.

### 5.49 Relais protege contre les lignes invalides (2026-11-15, essai `rl1`) - [V]

- Chaque valeur d'un message d'etat est verifiee avant retransmission (`FIELD_KINDS` : nombre fini, entier, hexadecimal de 8 chiffres au plus, nom d'acteur `[A-Za-z0-9_]` de 47 caracteres au plus) ; une ligne non conforme est ignoree et journalisee. Avant : un `MTX` aux valeurs non numeriques etait retransmis tel quel (le plugin l'aurait ignore, `sscanf`).
- Un client qui envoie plus de 64 Ko sans fin de ligne est deconnecte (la memoire du relais ne grossit plus sans limite).
- [V] `test_relay.py` 69/69 (3 nouveaux : 17 lignes invalides ou binaires, dont `nan`/`inf` ; 200 Ko sans fin de ligne ; relais toujours en service). [V] `rl1` (deux instances en jeu) : 0 ligne ignoree ; position, heure, armure, objets portes, drapeaux, ennemis retransmis, partenaire `actif=1` des deux cotes.

### 5.48 Mediane et P95 dans le bilan de performance (2026-11-15, essai `pf5`) - [V] par les journaux

- Le bilan `perf` (toutes les 900 images) donne maintenant, pour l'intervalle entre images et pour le temps du plugin dans le fil du jeu, la moyenne, la **mediane**, le **P95** et le maximum (900 valeurs gardees, `std::nth_element` une fois par bilan).
- [V] `pf5` : deux instances en jeu sur le plateau, fenetres reduites, ecran eteint, aucun autre usage du PC (charge processeur 49 %), 5 bilans stables par jeu apres l'entree : 30,0 images/s ; intervalle median 33,3 ms, P95 34,6 a 36,7 ms, max 38 a 55 ms ; plugin moyen 1,01 a 1,07 ms, median 1,00 a 1,04 ms, P95 1,29 a 1,35 ms, max 1,7 a 12 ms (pics isoles, cause non cherchee). Premier bilan du joueur 2 pendant le chargement (24,8 images/s, un intervalle de 1 s) : chargement du jeu, pas le plugin.
- Le plugin coute ~3 % d'une image a 30 images/s (0,2 a 0,3 ms le 2026-11-11, avant armure, armes, drapeaux par tranches, ennemis, carte, voyage...).
- Detail par module (`pf6`, `-DCOOP_PERF_DETAIL`, memes conditions ; plugin moyen 0,82 a 0,86 ms) : drapeaux ~360 us/image (relecture d'1/15 des 42 031 booleens par image), debut ~245 us (releve des ~690 acteurs), distant ~97 us, ennemis ~68 us, armes ~49 us, le reste < 10 us.
- Pics : [V] le pic de 11,7 ms tombe dans le module « distant » pendant le bilan ou le Link du partenaire est cree (01:29, `CREE apres 5 images`) : creation unique a l'arrivee du partenaire. Les autres pics (~4 ms) tombent chaque fois dans un module different (debut, drapeaux), sans lien avec ce qu'ils font : probablement le fil du jeu mis en attente par Windows (deux emulateurs sur 6 coeurs) ; je ne peux pas le confirmer.
- Fait ensuite (`pf7`) : relecture des drapeaux sur 30 images au lieu de 15 (`ScanFrames`). [V] drapeaux 195 a 238 us/image (au lieu de ~360 ; pas exactement la moitie : les echanges gardent leur cout), plugin moyen 0,69 ms chez J2 (au lieu de 0,84) ; le Korok pose par J1 part 0,93 s apres (`0 -> 1 (envoye)`) et arrive chez J2 avec sa categorie.
- Preuves : `docs/evidence/2026-11-15_perf-mediane-p95-pf5.txt`, `docs/evidence/2026-11-15_perf-detail-par-module-pf6.txt`, `docs/evidence/2026-11-15_perf-drapeaux-30-images-pf7.txt`.

### 5.47 Mot de passe de session (2026-11-15, protocole v4, essais `pw1` a `pw3`) - [V] par les journaux

- Besoin : le relais ecoute sur le LAN ; sans mot de passe, tout appareil du reseau peut entrer dans la session (et envoyer des drapeaux). botw-coop a des salons a mot de passe (README, annonce) ; chez nous, un relais = une session, donc un mot de passe par relais suffit.
- Protocole v4 : `HELLO <id> <version> <defi>` (16 caracteres hexadecimaux, `secrets.token_hex(8)`, neuf a chaque connexion) ; le jeu repond `AUTH <SHA-256 hexadecimal(defi + mot de passe)>` ; le relais rend `WELCOME` ou `DENY` (liaison fermee). Le mot de passe ne passe jamais sur le reseau, et une reponse rejouee ne vaut pas pour un autre defi. Comparaison a temps constant (`hmac.compare_digest`).
- Avec mot de passe, tout client (jeu ou outil de test) doit repondre juste avant toute autre ligne que `VER` ; rien de la session ne lui est envoye avant. Sans mot de passe, toute reponse est acceptee et `AUTH` reste facultatif (outils de test inchanges).
- Plugin : SHA-256 ecrit par nous (`sha256.cpp`, FIPS 180-4) ; reglage `password=` (63 caracteres au plus, jamais journalise) ; le jeu n'envoie son etat qu'apres `WELCOME` (`Live()` remplace `s_Fd >= 0` dans tous les envois) ; `DENY` -> bandeau une fois, nouvel essai dans 60 s comme un refus de version.
- Outils : `relay.py --password` (ou `COOP_PASSWORD`), `install-mod.ps1 -Password`, `run-live.ps1 -Password/-Password2`, `pilot.py`/`drive.py` repondent au defi si `COOP_PASSWORD` est defini.
- [V] `test_relay.py` 66/66 (10 nouveaux : defi, defi neuf, mot de passe juste/faux, reponse rejouee, etat sans reponse, outil de test avec/sans mot de passe, rien recu avant l'entree).
- [V] `pw1` : mot de passe de 61 caracteres (defi + mot de passe = 77 octets : SHA-256 sur deux blocs) -> J1 `entree dans la session acceptee`, puis en jeu par `drive.py` ; J2 avec un mauvais mot de passe -> `mot de passe de session refuse`, nouvel essai 60 s plus tard, refuse encore (relais : refus n.1 a 10:42:27, n.2 a 10:43:27).
- [V] `pw2` : mot de passe court (un bloc) juste des deux cotes -> les deux en jeu, chacun voit l'autre (`distant actif=1`).
- [V] `pw3` : relais sans mot de passe -> J1 sans mot de passe et J2 avec un mot de passe acceptes, les deux en jeu et se voient.
- [V] `pw4` : reconnexion en jeu avec mot de passe : les deux en jeu, relais arrete 10 s puis relance (meme memoire `--state`) -> J1 et J2 reconnectes en 0,01 et 3 s, `mot de passe accepte`, etat complet redemande, partenaire de nouveau `actif=1` des deux cotes.
- Non verifie : le bandeau a l'image ; deux PC differents sur le LAN.
- Preuve : `docs/evidence/2026-11-15_mot-de-passe-pw1-pw3.txt` (pw4 a la fin).

### 5.46 Defaut corrige : l'octet de valeur des drapeaux porte aussi la categorie (2026-11-15, essais `fv1`, `fv2`) - [V] par les journaux

- Mesure `fv1` (`-DCOOP_TEST_FLAGVALUES`, histogramme de l'octet +0xb des 41 900 drapeaux booleens, sauvegarde du plateau) : 0 -> 40 200, 1 -> 308, puis seulement des valeurs **paires** (2, 4, ..., 22 ; 22 -> 900 drapeaux). Pour les 9 drapeaux relus, **octet >> 1 = colonne Category du catalogue** (Clear_Dungeon012/112 -> 1, Koroks -> 11, Compendium -> 2, 4, 5, 7, boss vaincus -> 8, 10). Donc octet = (categorie << 1) | valeur.
- Consequence de l'ancien code (qui lisait l'octet entier) : un drapeau a categorie (sanctuaires termines, Koroks, Compendium, boss vaincus) n'etait **jamais** applique quand il etait recu (valeur lue != 0), ni envoye quand le joueur le posait (22 -> 23 n'est pas « 0 -> 1 ») ; et une ecriture `= 1` aurait efface la categorie. C'etait le `Clear_Dungeon100` « a 2 » de 5.44 ter.
- Correctif : valeur = bit 0 (`ReadBoolValue`), mise a 1 = `octet | 1` (`SetBoolValue`), partout dans flags.cpp.
- [V] `fv2` : `Clear_Dungeon100` -> `mis en attente (pas de paravoile)` ; Hinox vaincu (`MainField_IsDefeat_Enemy_Giant_Bone_...`, categorie 8, groupe 2) -> `mis a 1 (octet 17 : categorie 8 gardee)` ; champignon -> octet 1.
- [V] `fv3` (envoi, deux instances, `-DCOOP_TEST_SETLOCAL=0x71e8a107` + `-DCOOP_TEST_GLIDER_AFTER=60`) : J1 pose lui-meme le Korok `MainField_Npc_HiddenKorokFly_611457876` (categorie 11) : octet 22 -> 23 ; releve `0 -> 1 (envoye)` ; relais `drapeau nouveau` ; J2 (paravoile posee) `mis a 1 (octet 23 : categorie 11 gardee)`.
- Non verifie : le meme drapeau pose par le jeu lui-meme (Korok trouve en jouant : le plugin pose `octet | 1`, le jeu fait-il pareil ? supposé, puisque l'octet garde la categorie) ; a l'image (Compendium, carte, compteur de Koroks).
- Preuve : `docs/evidence/2026-11-15_drapeaux-octet-categorie-et-valeur_fv1-fv2.log`.

### 5.45 Meteo suivie seulement dans le meme climat (2026-11-14, essais `cl1` a `cl4`) - [V] par les journaux

- Idee de botw-coop (meteo de l'hote dans le meme climat seulement ; ils lisent `mCurrentClimate` a `Manager+0x780`). **Chez nous, ce n'est pas +0x780** : [V] `cl3` (une instance, `-DCOOP_TEST_CLIMATE` qui journalise `Manager+0x760..0x7bc`) : sur le plateau +0x780 = +0x784 = 0 ; apres un voyage de 2,5 km vers l'ouest (sanctuaire 076, B-6) seul **+0x784 passe a 6**, +0x780 reste a 0. Sur notre image, deux accesseurs voisins : `main+0x14318f0` rend +0x780, `main+0x14318f8` rend +0x784. Le plugin lit +0x784 (0 a 63 accepte, sinon inconnu).
- Protocole v3 : `TIME heure jours meteo minuteur climat`. Le relais garde le climat de chaque joueur et rend, avec la meteo du joueur de reference (plus petit identifiant), **son** climat ; jamais celui d'un autre joueur ; rien a la reference elle-meme. Plugin : climat connu des deux cotes -> meteo suivie seulement si meme climat (quelle que soit la distance) ; climat inconnu d'un cote -> ancienne regle des 300 m.
- [V] `test_relay.py` 56/56 (2 nouveaux). [V] `cl1` : plateau, climat 0 chez les deux, J2 recoit `climat=0`. [V] `cl4` : J1 envoye a 2,5 km (sanctuaire 076) -> J1 `climat=6`, J2 `climat=0` et `recu ... climat=6` : climats differents, J2 ne suit plus la meteo de J1.
- Le voyage d'essai a 2,5 km (`-DCOOP_TEST_TRAVEL_MIN=2500`) a marche trois fois (arrivee en 11,1 a 11,5 s, a 12 m du marqueur) : confirme le voyage lointain de 5.44 au-dela du plateau.
- **Non verifie** : a l'image ; nom des climats (6 = ?) ; changement de meteo suivi puis abandonne en direct (les deux meteos etaient identiques, 0).
- Preuve : `docs/evidence/2026-11-14_meteo-par-climat_cl1-cl4.log`.

- [V] Essai `rv5` (2026-11-14, deux instances) : J2 envoye a 462 m par le voyage d'essai (5.44), puis J1 a 1 cœur souleve de 50 m -> `sauvetage : refuse (partenaire trop loin, distance 462 m) -> Game Over`. Le refus « partenaire trop loin » est donc verifie. Preuve : `docs/evidence/2026-11-14_sauvetage-refuse_partenaire-trop-loin_rv5.log`.
- Essai `rv4` (sauvetage refuse, partenaire trop loin ; `revive_range=0` dans le `botw-coop.txt` de la copie de test de J1) : **non concluant**. Les deux joueurs apparaissent exactement au meme point (distance reelle 0 m), donc la 1re chute a ete sauvee ; J2 deplace de 17 m (`drive.py ... push 0 1 3`), J1 a 1 cœur souleve de 50 m n'est pas mort (vie relue 4/12 apres l'atterrissage) puis l'heure du monde est restee figee chez J1 (jeu en pause, cause non vue). Fait utile : la config d'une copie de test se regle par `build\ryu\<dossier>\mods\...\romfs\botw-coop.txt` (`run-live.ps1` ne l'ecrase pas).
- **Cout** (essai `pf3`, deux instances, `-DCOOP_PERF_DETAIL`, un autre jeu tournait sur le PC) : plugin 1,0 a 1,2 ms par image (avant : 1,2 a 1,4 ms, 5.35), armes (avec la relecture de l'inventaire) 61 a 76 us (avant : 60 a 80), 29,8 images/s sur les deux jeux. Le module de la carte n'a pas sa propre mesure (compte dans le total). Preuve : `docs/evidence/2026-11-14_performance_apres-dons-et-carte_pf3.log`.


## Bête du Fléau, positions de tir et états après impact

- Les deux contacts natifs relus dans `ganon18` sont 03 et 00. Les distances au sol au moment du contact sont de 13,5 et 13,1 m. Les écarts de hauteur atteignent 11,0 m et 6,8 m. Le pilote utilise le vecteur entre l’acteur et l’œil comme direction de départ de son contournement. L’axe déduit de la matrice ne suffit pas à définir la face touchable. [Journal](docs/evidence/2026-12-08_bete-contournement_eden.log)
- Dans le binaire 1.9.0, `main+0x6755f4` compose `Damage%02d` et efface le bit de l’indice dans deux mots d’état. Les deux variables passent par les emplacements `action+0x48` et `action+0x50`. Le relevé du module de développement ajoute ces mots à `Q`. Les anciens formats restent lisibles. Il vérifie la lisibilité et la visite de l’acteur. À l’impact réel sur 00 dans `bete-arc-confirme`, le second mot passe de `00023fff` à `00023ffe` chez J2. Il reste à `00023fff` chez J1 lors de la réception du dégât. La signification de chaque mot sur une rencontre entière reste à confirmer.
- Le code de référence expose `RayCastBodyQuery::worldRayCast` et `shapeRayCast`, avec filtrage par couche et résultat de corps. `TtCollQueryWorldRayCast` et `TtCollQueryShapeRayCast` sont référencés en 1.9.0 autour de `main+0x1bcac0` et `main+0x1bc1b0`. Les signatures d’appel, le filtrage des corps de la Bête et les conditions du verrou physique restent à confirmer. Le pilote actuel estime le contournement au sol.

- Le relais distingue les rencontres indexées de la Bête avec `ENB` et `ENEYE`. Il n’admet ensemble que les nouveaux membres qui annoncent les mêmes PV et le même masque restant. Les bits déjà comptés et l’œil final ne circulent pas. Le client de développement garde l’impact en attente jusqu’à l’ouverture de l’œil dans sa partie, vérifie l’acteur et la visite de carte, appelle `DamageNN` et vérifie le bit retiré. Si la vie n’a pas changé pendant cet appel, il comptabilise le point confirmé en gardant au moins 1 PV. Le client de production ne charge pas cette réapplication. [Journal Eden](docs/evidence/2026-12-08_bete-rejeu-natif_eden.log)
- [V en jeu, Eden, production] `bete-ciblage-direct` charge les deux profils jetables avec `beast_eyes=1` et `beast_intercycle=1`. Les deux modules reçoivent `CAP BEAST 1` et annoncent la tentative commune 2 à 8 PV. Un Gardien de la plaine expose la zone de départ à son rayon. [Journal](docs/evidence/2026-12-09_bete-rencontre-production_eden.log)

- Le 9 décembre, `CAP BEAST 1` devient une extension facultative de v7. Le module attend la confirmation du relais, puis choisit le mode au premier rapport de la rencontre. `BEASTMIX` signale deux modes incompatibles sur la carte commune. `COOP_TEST_BEAST_INTERCYCLE` ouvre un second chemin d’appel expérimental quand `action+0x80` et la variable lue par `action+0x48` sont tous deux nuls. Le bit doit encore être présent dans la variable lue par `action+0x50`. Le journal de réception identifie l’œil et la tentative. Le journal de réapplication mesure l’attente locale sur l’horloge de l’émulateur et distingue l’intercycle de l’œil ouvert.
- Le relais vérifie aussi la tentative au début de l’écriture de chaque `ENEYE`. Un départ de la rencontre peut fermer la tentative sans que le receveur ait encore reçu `ENCOFF`. Le test à 250 ms garde les deux joueurs sur `MainField`, met en file un impact de l’ancienne tentative, puis vérifie la livraison du premier impact de la nouvelle.

## Terminaux des Créatures divines lus dans la RomFS (2026-12-12)

`tools/beast_terminals.py` produit [docs/BETES_TERMINAUX.md](docs/BETES_TERMINAUX.md) : pour Ruta, Medoh, Rudania et Naboris, les 15 objets « Terminal » de chacune (5 terminaux, leurs socles, le terminal de téléchargement de carte et le terminal de fin), leurs positions, la cible résolue de chaque lien, le point de reprise du donjon et les objets de rotation. Lecture de fichiers seulement : aucune de ces données n'est vérifiée en jeu, et aucune mécanique n'en est déduite. Un premier relevé délégué (45 terminaux) concorde avec cet outil pour tous les HashId et positions ; son analyse des mécanismes, non fondée, n'est pas reprise.

## Liste blanche du banc périmée (2026-12-12)

- [V] `build\deploy\romfs\botw-coop\sync-flags.bin`, installé par `run-live.ps1` dans chaque dossier d'essai, datait du 2026-11-20 sur `main` comme sur `feature/multiplayer-4`. Régénérée avec les règles actuelles, la liste perd 811 drapeaux et n'en gagne aucun : terminaux d'entrée des sanctuaires, terminaux de téléchargement de carte des Créatures, objets de quête individuels, épée de légende, Fléaux. Les essais locaux faits depuis le 20 novembre partageaient donc ces drapeaux en trop. Les objets de quête restaient protégés par la liste compilée du module (`inc_hashes`), mais les autres exclusions ne l'étaient pas. Les paquets de sortie ne sont pas touchés : l'installation régénère la liste sur le jeu de l'utilisateur. Correction : `run-live.ps1` régénère la liste quand elle est plus ancienne que `build_sync_flags.py`, `flags.tsv` ou `quest-local.tsv`. Le catalogue est pris dans le dépôt principal quand le worktree n'en a pas. Les drapeaux d'activation des terminaux des quatre Créatures (`MainFieldDungeon_FldObj_Terminal_A_01_<HashId>`, six par Créature) sont bien dans le groupe 2. Les terminaux de téléchargement de carte en sont exclus, chacun télécharge sa carte.
- [V] Correction de la ligne précédente, après l'audit ci-dessous : les autres exclusions étaient elles aussi protégées par des gardes compilées, mais à partir de dates différentes. L'épée de légende ne fait pas partie des 811 drapeaux (déjà exclue de l'ancienne liste).

## Bandeau des messages tronqué (2026-12-12)

- [V] Le bandeau natif n'affiche que 46 caractères (`notify.cpp`, `MaxChars`), pendant 2 s. La capture RC5 `2026-12-10_rc5-ruta-offre-j1.jpg` le montre : « Offre : 1 x Champi silencio · L+R+A accepter, ». La commande de refus n'apparaît jamais, et « … · pour <joueur> à la prochaine sauvegarde » est coupé aussi. Corrigé : un message trop long est découpé aux « · » en bandeaux successifs (`banner_split.hpp`, test constexpr `tools/test_banner_split.cpp`). Vérifié en jeu sur `feature/multiplayer-4` (`x2`) : deux bandeaux, de 36 puis 29 caractères. Vu à l'écran sur `feature/multiplayer-4` ([capture](docs/evidence/2026-12-12_bandeau-offre-decoupe_eden.png)). Vu en jeu sur `main` aussi (session `tr3`, duo, 2026-12-12) : J1 propose « Torche · Dur. 800 ». J2 voit d'abord « Offre : Torche · Dur. 800 », puis « L+R+A accepter, L+R+B refuser » (bandeaux de 25 puis 29 caractères, [capture](docs/evidence/2026-12-12_main-bandeau-offre-decoupe_eden.png)). L'échange inverse, de J2 vers J1, a été accepté et sauvegardé (crédit et débit confirmés).

### Audit des 811 drapeaux (2026-12-12)

Familles des 811 drapeaux de trop : 660 objets de quête individuels, 136 terminaux d'entrée de sanctuaire, 11 terminaux de téléchargement (6 des Créatures, 5 de sanctuaires), 4 Fléaux. Toutes sont aujourd'hui refusées par le module, à l'envoi comme à la réception, quelle que soit la liste CSF1 :

| Famille | Garde compilée (flags.cpp) | Depuis |
| --- | --- | --- |
| Terminaux d'entrée et 4 téléchargements de sanctuaire (CDungeon) | `ShrineTerminalFlags` | 6d3817a, 2026-11-30 13:44 |
| Objets de quête, dont le terminal 0x43716d20 de la flamme bleue | `QuestLocalFlags` (`quest_local_flags.inc`) | c40c342, 2026-12-04 13:07 (flèches électriques de Ruta : f6ce5cd, 20:39) |
| Téléchargement de carte des 4 Créatures (+2 du catalogue) | `BeastMaps[].m_DownloadTerminal`, `s_Private` | 75b78c1, 2026-12-06 14:27 |
| Fléaux | `BeastBosses[].m_Removal` | b22dc25, 2026-12-06 14:55 |

Seule une session antérieure à la garde de sa famille a pu partager un de ces drapeaux. Les 102 états de relais (`build/runs/*_state.json`, propres à chaque nom de session) et les journaux le confirment. Aucun état postérieur au 2026-12-06 14:54 ne contient l'un des 811 drapeaux.

- Carte de Ruta (`e14b2e39`) : envoyée par J2 et appliquée chez J1 dans ruta-stream, ruta7 et ruta8 (12-05). Elle a été reportée dans ruta10, save1 à save5, soak2, ruta11, tx1 à tx6 et ruta_interieur_resume (12-06 matin). **À refaire** : tout constat « chacun télécharge sa carte » tiré de ces sessions. Ce sera le téléchargement individuel prévu dans la reprise de Ruta. Les conclusions de ces sessions sur les sauvegardes, les échanges et la reconnexion ne dépendent pas de ce drapeau et restent valables.
- Terminal de la flamme bleue d'Elimith (`MainField_FldObj_Terminal_A_01_2355675146`) : partagé dans paravoile, cocorico et elimith (12-04 matin, avant c40c342). L'essai flamme (12-04 16:20, après la garde) remplace ces trois essais. Il n'y a rien à refaire.
- Flèche électrique `1dd1fbfe` : partagée dans life-stage (12-04 20:34). C'est cet essai qui a fait ajouter la garde f6ce5cd. Il n'y a rien à refaire.
- Fléaux : présents dans beast_guard_resume (12-06 14:54), l'essai qui a introduit la garde. Il n'y a rien à refaire.
- Terminaux d'entrée de sanctuaire : partagés seulement dans l'essai Oman Au du 2026-11-30, qui a introduit la garde. Il n'y a rien à refaire.

Points de reprise (`build/checkpoints`, 26 points, lus sans modification) :
- Douze drapeaux exclus sont identiques dans toutes les sauvegardes, de J1 comme de J2 : quatre sanctuaires faits dans la progression de base (entrée et téléchargement : Dungeon009, Dungeon038 Oman Au, Dungeon041, Dungeon065), le terminal 0x43716d20, le terminal et le réacteur de la flamme bleue, et une flèche électrique. Ils viennent de la progression de base, commune aux deux profils.
- 17 flèches électriques de la région de Ruta sont identiques chez J1 et J2 dans tous les points sauf sanctuaire-shoda-sah/j2. Ce sont des consommables, sans effet sur la progression.
- Le téléchargement de Ruta est cohérent avec l'application de carte (`IsGet_App_WaterRelic`) partout, sauf dans **ruta-interieur-debut/j1** (sauvegarde du 06/12 12:00). Elle porte le socle « utilisé » sans la carte : c'est le reste du partage de ruta-stream, ruta7 et ruta8. Le module le répare déjà à l'entrée de Ruta (« socle e14b2e39 reactive », vu dans eq1, eq2 et ruta_map_recovery). Le point de reprise reste utilisable. Un essai qui part de ce point ne doit pas conclure sur le téléchargement avant cette réparation.
- Aucun point de reprise ne porte un drapeau de Fléau. Aucun ne porte non plus un autre terminal d'entrée que ces quatre-là.

Tests de régression ajoutés (`tools/test_sync_rules.py`, classe `StaleWhitelist`) :
- Chaque drapeau exclu par la liste blanche ou par l'audit des quêtes doit avoir une garde compilée.
- Les terminaux de progression des Créatures (28 dans le catalogue) doivent être partagés et non gardés. Les six téléchargements doivent rester locaux.
- La liste du banc (`build/deploy`) doit être identique à une régénération.
- `ShrineTerminalFlags` doit être triée.

Dans un worktree, le test prend le catalogue du dépôt principal.

## Vah Medoh, terminaux et premier contact avec le Fléau (2026-12-13, `mdh13`)

- Carte de Medoh : chacun la télécharge à sa console (A). Le drapeau `IsGet_App_WindRelic` reste local. Inclinaison au menu de la carte (MOINS, A « Incliner », stick gauche, B « Exécuter ») : ±25° autour de l'axe Z. Une divergence a été vue une fois et ne s'est pas reproduite. Le relevé `rotation diag` est conservé dans les modules de développement.
- Œil de Malice du terminal A (`TwnObj_GanonGrudgeSolid_Eyeball_A_01` 4030089798, `SaveFlag` 11fb1cfa). L'œil, le générateur et la Malice fusionnée sont supprimés par `DeadUp`, puis `LinkTagOr`, puis `Delete`. Un `Area` de 16 × 7 × 18 en (58, 3.5, 25.5), derrière la Malice, signale l'œil et le générateur (`MaliceEnemyRandom`, au plus 2).
  - Depuis (55, 2, 3.6), un pilier masque l'œil. Deux flèches explosives y ont éclaté contre Link (deux morts).
  - Derrière la Malice, à (58, −2.8, 22), Link perd ses 12 quarts en quelques secondes.
  - Une flèche normale tirée depuis (59, 2, 4) détruit l'œil. Le drapeau de lune de sang passe chez J2 : l'œil y est retiré, la Malice et le générateur aussi. J2 active ensuite A sans dégâts.
- Compteur des terminaux chez J2 : le jeu le décrémente pour les terminaux activés par J2 (C, A). Le module ne journalise que ses propres corrections, ici E.
- Une sauvegarde rechargée dans une Créature replace Link à l'entrée. Après l'activation de l'unité centrale (`Demo044_0 / ClearRemainsWind`), le Fléau réapparaît dès qu'on revient près de l'unité.
- Windblight : la rencontre `a005bd2a` s'ouvre à 800 PV pour les deux joueurs. Avec 4 cœurs et sans pilote actif dès l'apparition, les deux Link meurent en moins d'une minute. Il faut un point d'équipement préparé, et un pilote de combat lancé avant l'activation.
- Banc : `run-live.ps1` lancé par une tâche d'arrière-plan de l'outil ne rend pas la main. À la limite de temps de cette tâche, l'outil arrête aussi l'arbre de processus, relais compris. Lancer avec la limite maximale, et arrêter la session avant cette limite.

## Vah Medoh, Fléau du Vent, libération et Rafale (2026-12-13, `mdh13` à `mdh15`)

- Windblight (`mdh13`, point `medoh-fleau-arc`, arcs multiples et carquois préparés, sans vie ni drapeau modifiés) : la rencontre `a005bd2a` s'ouvre à 800 PV chez les deux joueurs. Les dégâts passent par le relais. Le dernier coup de J2 tue son Fléau. Chez J1, le Fléau reste à 1 PV jusqu'au tir de J1 (`Demo712_0 / Die` dans chaque jeu). Pilotes `combat_aim.py` lancés dès l'ouverture de la rencontre, avec soins au Durian.
- Réceptacle (`Obj_HeartUtuwa_A_01` en (0, 17.79, 14)) : chacun ramasse le sien (`Demo002_0 / Demo002_1`), uniquement dans son monde. Les deux passent à 20 quarts.
- Défaut d'ordre corrigé dans `flags.cpp` : quand J1 libérait en premier, `Clear_RemainsWind` arrivait chez J2 encore dans Medoh, avec la Rafale donnée par `GiveReward`. L'unité centrale de J2 passait à l'état libéré, et J2 ne pouvait plus faire sa propre activation, ni voir la scène de Revali. Désormais, une libération `Clear_Remains*` reçue pendant que le joueur local est dans cette Créature est mise en attente. Elle est appliquée à sa sortie de la carte. Si le joueur a libéré lui-même entre-temps, le drapeau est déjà à 1 : ni don ni doublon.
- Vérifié en `mdh14` (point `medoh-fleau-vaincu`, sauvegardes juste après le combat) : J1 active d'abord (A, A, HAUT, A ; « Non » est le choix par défaut). J2 journalise « liberation 39d2bcdf mise en attente ». J2 fait ensuite sa propre activation (`Demo044_0`), puis la libération en attente est appliquée à la sortie, avant `ClearRemains / Rito`. Chacun voit sa scène et reçoit la Rafale. Sauvegardes : libération, réceptacle et un seul `Obj_HeroSoul_Rito` équipé par joueur (`beast_progress.py --after-clear`).
- Rafale avant rechargement : J1 monte de 318 à 360 m. Chez J2, aucune icône au HUD et aucune montée (quatre essais), alors que le saut simple fonctionne et que la sauvegarde contient l'objet équipé. La décompilation (`uiPauseMenuDataMgr.cpp`, `isEquipped` sur `mRitoSoulItem`) lie la compétence à l'objet de la sacoche. Le module n'a touché ni la sacoche ni l'objet. Cause non établie, vue une fois. Après arrêt et relance des deux Eden (`mdh15`), J2 affiche Rafale ×3, et les deux joueurs montent à 360 m. À refaire en inversant l'ordre des libérations.
- `mdh13` : l'Eden de J1 a planté (`c0000005`, décalage `0x7868f7`) pendant la scène `ClearRemains / Rito`, avant toute sauvegarde. C'est un plantage de l'émulateur, de la même famille que les deux déjà notés. Il ne s'est pas reproduit en `mdh14`.
- Banc : `run-live.ps1` lance Ryujinx par défaut ; il faut `-Emu eden` pour les dossiers `t_rr12_*`. `test_relay.py` a échoué une fois (« EDST non reçu ») pendant qu'un relais de session tournait, puis il est passé 300/300 au second essai.

## Vah Rudania, quête de Yunobo : Bludo (2026-12-13, `rdn1`, `rdn2`)

- Point de départ `rudania-depart-ignifuge` : `Fire_Relic_Ready` et `Fire_Relic_Rready_NPC020_GranPa` déjà à 1.
- PNJ (cartes `G-2_Static` du DLC 1, extraites dans `build/romfs-aoc` par `RomfsExtract --aoc`) :
  - Bludo est `Npc_Goron006`, nommé « Burudo » dans `Fire_Relic.bfevfl`, en (1714, 498, −2447) dans la cité.
  - `Npc_Goron020` est Yunobo ; `Npc_Goron020_2` est le Yunobo d'après la quête.
  - Le stockage de Yunobo (`FldObj_DeathMtGeyser_YunboStorage`) est en (1599, 497, −2876), à la mine abandonnée du nord.
- `Fire_Relic / Ready_Npc_Goron006_Talk` pose `Fire_Relic_Ready_NPC006_First` (`a12467bc`), puis `Fire_Relic_Activated` (`dc8b830f`). Les deux drapeaux restent locaux, comme les étapes de Medoh. Chez J2, le premier dialogue s'est arrêté après le premier drapeau. Un second dialogue a posé `Fire_Relic_Activated`. Les deux sauvegardes manuelles contiennent les deux drapeaux : point `rudania-apres-bludo`.
- Banc :
  - la limite de 250 m de `tp` compte aussi la hauteur ;
  - une téléportation longue fait traverser le terrain avant le chargement des collisions : deux morts sous la cité en `rdn1`, puis une sauvegarde automatique prise au point de chute, qui a enfermé J1 dans une boucle de fin de partie ;
  - méthode sûre : `tp` 30 à 60 m au-dessus du sol, puis X (paravoile) et 5 à 10 s de vol ;
  - `drive.py tp` demande `wait 3` après `to N`.
