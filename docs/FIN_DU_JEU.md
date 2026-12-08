# Fin du jeu à deux : état et plan

Étude en lecture seule du 2026-12-06 (GPT Plus, relue par l’agent principal), à partir du code, de la RomFS 1.9.0 et des journaux existants. Rien ici n’est un nouvel essai en jeu.

## Ce qui a déjà été vu en jeu

- Essais Eden `bc4` et `bf1` (novembre) : les deux jeux sont allés jusqu’au scellement de Ganon. Les quatre Fléaux du château, Ganon Fléau et la Bête sont morts chez les deux joueurs, **après une mise à zéro de leur vie par l’outil d’essai**. La transition vers la plaine, l’arc de lumière et la cinématique du scellement sont documentés. [bc4](evidence/2026-11-19_boss-chateau_bc4.log) · [bf1](evidence/2026-11-21_ganon-bete-du-fleau_bf1.log) · NOTES §1895.
- Essai Eden `ganon08` (8 décembre) : le point préparé `ganon-bossroom0-prepare` est chargé sur deux profils. Le jeu déclenche `HyruleCastle / BossRoom0` et l’introduction de Ganon chez chacun. Le point prépare les quatre `Die_PGanon*` pour permettre l’essai séparé du combat final. [Point de reprise](CHECKPOINTS.md#ganon-bossroom0-prepare) · [J1](evidence/2026-12-08_ganon-intro_j1_eden.png) · [J2](evidence/2026-12-08_ganon-intro_j2_eden.png)
- La rencontre commune de Ganon passe de 8 000 à 7 700 PV dans les deux jeux après trois flèches de J1 et deux de J2 (150 PV chacun). La rencontre se rouvre à 7 750 PV après une fermeture temporaire. [Journal du combat](evidence/2026-12-08_ganon-degats-coop_eden.log)
- Essai `ganon10`, avec la présence élargie : la tentative reste ouverte environ 25 minutes. Les deux parties descendent vers 3 700 PV et jouent `Demo717_0`, la transition vers la seconde phase. Ganon s’entoure ensuite d’une barrière que les flèches ne franchissent plus. Il reste à piloter la parade du laser et à vérifier le dernier coup, `Demo145_0` et la Bête. À l’arrêt, J1 lit 3 720 PV et J2 3 650 PV. Dans `ganon11`, l’écart vient du coup de mi-vie : il lance `Demo717_0` dans le même passage et n’était pas partagé. Correctif compilé, à vérifier en jeu. Seul le joueur mort voit le Game Over, et la rencontre se ferme. [Journal ganon11](evidence/2026-12-08_ganon-parade-mi-vie_eden.log) [Journal](evidence/2026-12-08_ganon-rencontre-maintenue_eden.log) · [J1](evidence/2026-12-08_ganon-phase2_j1_eden.png) · [J2](evidence/2026-12-08_ganon-phase2_j2_eden.png)
- Le 7 décembre, le Vent, l’Eau et le Feu ont été vaincus au château à la manette dans deux instances Eden lancées depuis des points préparés. La Foudre a reçu douze coups de J2 et cinq coups de J1 dans `aim9`. Les deux copies passent de 2 000 à 1 000 PV et lancent la phase des piliers électriques. Les variantes du château suivent les annonces de PV `LIFE` et le bail de position du relais. Les variantes des Créatures utilisent les rencontres communes décrites ci-dessous. [Journal Foudre](evidence/2026-12-07_fleau-foudre_degats-melee_eden.log)
- Non vérifié : combat aux points faibles avec les commandes du jeu, générique complet, sauvegarde étoilée, reprise de l’aventure après la fin, interruptions (mort, déconnexion, rechargement, un seul joueur au Sanctum).

## Points de reprise contrôlés le 2026-12-06

- Lecture en place de 3 271 fichiers `caption.sav` sous `build/eden` et `build/ryu`. Chaque fichier contient `GameClear` (`10b14096`) à 0. Le contrôle utilise les paires de mots u32 little-endian à partir de l’offset `0x0C`. Il couvre les points présents dans ces deux dossiers.
- Les points coop 2 de `t_beast_guard_resume1/2` et de `t_ruta_interieur_resume` / `t_ruta_interieur_j2` sont des points de Ruta à un terminal. Leurs SHA-256 commencent par `3036c2799e53` (J1) et `6ee0a5515932` (J2). Les points inspectés de `t_sw1/t_sw1b` n’établissent pas de reprise au combat final.

## Données de la RomFS (vérifiées dans les fichiers)

- Ganon Fléau : `Enemy_Ganon`, placement `067c1183` en E-4. Le flux active `LastBossIncompleteGanonGenerateFlag` (`f32b647f`), joue `Demo142_0`, lit les quatre `Clear_Remains*` pour l’intervention des Créatures (`Demo143_*`). `GanonDead` appelle `Demo145_0`.
- Bête : `BeastGanonDead` appelle `Demo147_0`, retire `IsGanonLiving`, puis `Demo148_0` → `Demo149_1` (générique : `Demo_PlayUiStaffRoll`). `PictureMemory_Finish` conditionne `Demo139_0`.
- Fin : `AutoSaveAtGameClear` avec `GameClear` (`10b14096`, stocké dans `caption.sav`), reprise vers (-253,82 ; 127,41 ; -97,54), puis `Demo_ExitGame`.

## Points d’attention dans le code actuel (vérifiés)

1. **Ganon Fléau passe par les rencontres communes.** Son placement `067c1183` figure parmi les ennemis de quête protégés (`quest_local_flags.inc`). Le suivi générique de la vie, des positions et des animations délègue cet acteur à `encounters.cpp`. Le jeu de chaque joueur garde son acteur et sa transition de mort. Le partage de dégâts exige une tentative commune valide. Les essais de novembre précèdent ce chemin.
2. Le `cutscenes.txt` de la RC2 reconstruite autorise `Demo145_0`, `Demo146_0`, `Demo146_1`, `Demo148_0` et `Demo149_1`. `Demo147_0` et `Demo139_0` en sont absents, et ce choix est conservé (étude du 2026-12-08, revérifiée dans la RomFS). Aucune des deux n’a de paquet `Event/Demo*.sbeventpack` avec script de caméra, seul critère de `tools/build_cutscenes.py`. Ce sont des étapes du flowchart `HyruleCastle.bfevfl` : `BeastGanonDead` lance `Demo147_0` et retire `IsGanonLiving`, et `PictureMemory_Finish` conditionne `Demo139_0`. Chaque partie doit les jouer d’après sa propre progression (Bête vaincue, souvenirs réunis). Les rejouer chez le partenaire forcerait une fin ou un souvenir qu’il n’a pas obtenus.
3. Le lanceur de la RC2 reconstruite génère un `sync-flags.bin` de 32 563 entrées. Le fichier généré et les copies installées chez J1 et J2 ont tous le SHA-256 `6323bb761a2992ec95eadbdfa6b09e261176aec6ba90716c53a817c36e3973b6`. Le placement de l’arc de lumière (`fa6890ab`) en est absent. L’obtention individuelle reste à jouer.
4. `GameClear`, `IsGanonLiving`, `LastBoss*`, `Die_PGanon*` ne sont pas partagés : chaque monde garde sa fin. C’est cohérent avec la décision « progression partagée, fin propre à chaque sauvegarde ».

## Rencontres communes implémentées

- Un ennemi de quête partage les nouveaux dégâts entre joueurs ayant chacun le même acteur actif, sur la même carte. Un joueur entre dans la rencontre à moins de 60 m du boss. Un participant y reste jusqu’à 160 m (`encounter_presence.hpp`), y compris pendant un conseil ou un dialogue en cours de combat. Avant ce changement, Ganon s’éloignait à plus de 60 m et la tentative se fermait (essais `ganon08`, `ganon09`). Le relais change de tentative dès que la composition du groupe change. Il vérifie la visite de chaque joueur avant d’expédier un message différé. Le plugin écarte les messages qui ont traversé un chargement ou une reconnexion.
- Les dégâts reçus attendent la fin de la cinématique si la tentative et l’acteur restent actifs. Un acteur remplacé ou une vie restaurée ouvre une nouvelle tentative. Le dernier PV reste à retirer avec une attaque locale pour laisser le jeu déclencher sa transition. Les animations restent locales pour les ennemis protégés.
- Les quatre Fléaux des Créatures suivent ces règles sur leurs cartes respectives. Les variantes des cartes avec et sans fusion de la malice déclarent le même placement de chaque Fléau. Les drapeaux de retrait de ces placements sont écartés même si une ancienne liste les met au groupe 2. La libération de la Créature reste une progression partagée.
- Les PV des Fléaux du château et de la Bête ne sont plus renvoyés dans l’état complet du relais. Les messages `LIFE` en direct sont transmis aux joueurs de la même carte. La présence active dans la même arène et le dernier coup individuel restent à contrôler.

### Déplacements et animations pendant un combat

L’examen du code confirme que le suivi générique quitte le traitement d’un boss protégé après sa remise à `encounters.cpp`. La tentative commune contrôle les dégâts. Chaque acteur décide encore de ses déplacements, de ses préparations d’attaque et de ses cibles à partir de sa partie. Deux joueurs à des distances différentes peuvent donc recevoir la même baisse de vie du boss et voir des attaques différentes. L’amplitude de l’écart reste à mesurer en combat sous Eden.

Pour mesurer cet écart, relever par tentative la position du boss, l’action d’IA, la phase native et le dernier coup. Tester deux joueurs immobiles à des distances différentes, puis les mêmes positions inversées. Si les attaques divergent à phase égale, essayer un partage de leur préparation et de leur orientation par un joueur de référence. Lier chaque message à la carte, au boss et à la tentative en cours. Les fenêtres de collision et les transitions de phase et de mort restent exécutées par chaque jeu. Vérifier séparément le changement de joueur de référence et la suppression des messages retardés après un rechargement.
- Le prototype a transmis des dégâts dans les deux sens sur le Lynel du mont de la Foudre lors d’un diagnostic à deux sous Eden. Les changements rapides de carte, le remplacement d’un participant et le rejet d’une ancienne tentative sont couverts par les tests du relais. Le dernier coup et les changements de phase restent à exercer sur un boss en jeu.
- **Fin validée par la sauvegarde locale** : utiliser les points engagés (`saves.cpp`) et `caption.sav` de chaque instance ; chaque étoile vient de la sauvegarde native correspondante.

## Plan d’essais local

Sauvegardes candidates : celles des essais `bc4`/`bf1` (dossiers de test Eden). Ordre : régénérer les fichiers coop → combat de Ganon Fléau sans outil de vie, les deux au Sanctum → un seul au Sanctum → déconnexion du titulaire du bail → Game Over → rechargement d’un point antérieur → Bête et arc de lumière → générique → étoile et reprise sur les deux instances.

Le 7 décembre, la lecture des points de test `t_beast_guard_resume1/2` retrouve le premier terminal de Ruta. Les points 3 de `t_urbosa_native1/2` indiquent cinq terminaux de Naboris restants et aucune application de Naboris. Les cinq drapeaux de terminaux de Medoh y sont présents avec un compteur à zéro et sans application de Medoh. Ces quatre profils ne fournissent pas de reprise confirmée devant un Fléau.
