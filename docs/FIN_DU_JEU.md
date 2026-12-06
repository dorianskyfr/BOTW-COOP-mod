# Fin du jeu à deux : état et plan

Étude en lecture seule du 2026-12-06 (GPT Plus, relue par l’agent principal), à partir du code, de la RomFS 1.9.0 et des journaux existants. Rien ici n’est un nouvel essai en jeu.

## Ce qui a déjà été vu en jeu

- Essais Eden `bc4` et `bf1` (novembre) : les deux jeux sont allés jusqu’au scellement de Ganon. Les quatre Fléaux du château, Ganon Fléau et la Bête sont morts chez les deux joueurs, **après une mise à zéro de leur vie par l’outil d’essai**. La transition vers la plaine, l’arc de lumière et la cinématique du scellement sont documentés. [bc4](evidence/2026-11-19_boss-chateau_bc4.log) · [bf1](evidence/2026-11-21_ganon-bete-du-fleau_bf1.log) · NOTES §1895.
- Non vérifié : combat aux points faibles avec les commandes du jeu, générique complet, sauvegarde étoilée, reprise de l’aventure après la fin, interruptions (mort, déconnexion, rechargement, un seul joueur au Sanctum).

## Données de la RomFS (vérifiées dans les fichiers)

- Ganon Fléau : `Enemy_Ganon`, placement `067c1183` en E-4. Le flux active `LastBossIncompleteGanonGenerateFlag` (`f32b647f`), joue `Demo142_0`, lit les quatre `Clear_Remains*` pour l’intervention des Créatures (`Demo143_*`). `GanonDead` appelle `Demo145_0`.
- Bête : `BeastGanonDead` appelle `Demo147_0`, retire `IsGanonLiving`, puis `Demo148_0` → `Demo149_1` (générique : `Demo_PlayUiStaffRoll`). `PictureMemory_Finish` conditionne `Demo139_0`.
- Fin : `AutoSaveAtGameClear` avec `GameClear` (`10b14096`, stocké dans `caption.sav`), reprise vers (-253,82 ; 127,41 ; -97,54), puis `Demo_ExitGame`.

## Points d’attention dans le code actuel (vérifiés)

1. **Ganon Fléau est un ennemi de quête local.** `067c1183` figure dans les 181 ennemis protégés (`quest_local_flags.inc`, `QuestLocalEnemyIds`), apparition liée à `IsPlayed_Demo145_0`. Vie, position et animation de cet ennemi ne sont donc plus partagées (`enemy_life.cpp`). Les essais de novembre précèdent cette protection. Conséquence : chaque joueur combat son propre Ganon. La protection est voulue (ne jamais tuer le boss du partenaire en son absence) et doit être conservée.
2. `cutscenes.txt` déployé autorise `Demo145_0`, `Demo146_*`, `Demo148_0`, `Demo149_1` ; `Demo147_0` et `Demo139_0` en sont absents.
3. Le `sync-flags.bin` du dossier de déploiement inspecté contient encore `fa6890ab` (placement de l’arc de lumière) au groupe 2, alors que le catalogue actuel le classe local : régénérer avant tout essai de fin.
4. `GameClear`, `IsGanonLiving`, `LastBoss*`, `Die_PGanon*` ne sont pas partagés : chaque monde garde sa fin. C’est cohérent avec la décision « progression partagée, fin propre à chaque sauvegarde ».

## Solution générique proposée (à valider avant de coder)

- **Rencontre commune déclarée** : un ennemi local ne partage sa vie qu’entre joueurs qui ont tous deux l’acteur actif dans la même carte, au même moment, et pour la même tentative `(carte, rencontre, tentative, placement)`. Aucun PV n’est gardé par le relais pour ces ennemis ni rejoué à un joueur qui arrive après. La protection des 181 ennemis reste entière hors rencontre commune.
- **Fin validée par la sauvegarde locale** : utiliser les points engagés (`saves.cpp`) et `caption.sav` de chaque instance ; chaque étoile vient de la sauvegarde native correspondante.

## Plan d’essais local

Sauvegardes candidates : celles des essais `bc4`/`bf1` (dossiers de test Eden). Ordre : régénérer les fichiers coop → combat de Ganon Fléau sans outil de vie, les deux au Sanctum → un seul au Sanctum → déconnexion du titulaire du bail → Game Over → rechargement d’un point antérieur → Bête et arc de lumière → générique → étoile et reprise sur les deux instances.
