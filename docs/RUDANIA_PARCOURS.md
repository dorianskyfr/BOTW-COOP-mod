# Vah Rudania — parcours coop (préparation)

État : **préparation**. Rien ci-dessous n'est vérifié en jeu sauf mention contraire.
Données relues dans `docs/BETES_TERMINAUX.md` et `plugin/overlay/source/program/flags.cpp`.

## Identifiants

| Élément | Acteur / drapeau | HashId | Position locale |
|---|---|---|---|
| Console de carte | FldObj_DownloadTerminal_A_01 | 3698093779 | (0, 0.10, −58.40) |
| Terminal | FldObj_Terminal_A_01 | 114051416 | (−28.50, 10, 19) |
| Terminal | FldObj_Terminal_A_01 | 830334165 | (−15.45, 8.5, −25.5) |
| Terminal | FldObj_Terminal_A_01 | 2019624366 | (0, 1.4, 65.5) |
| Terminal | FldObj_Terminal_A_01 | 2028699826 | (0, 41.25, −22) |
| Terminal | FldObj_Terminal_A_01 | 2189178038 | (28.5, 0, 25.5) |
| Unité principale | DgnObj_RemainsClearTerminalBody_A_01 | 1608133868 | (0, 22.5, 5) |
| Rotation | DungeonRotateTagRemainsFire | 1365464012 | (0, 8, −12) |
| Boss | Enemy_SiteBoss_Lsword (Fireblight) | 674596187 | — |

Drapeaux : `IsGet_App_FireRelic` 7532e9f2, `Clear_RemainsFire` 4007e1ee,
`Appear_PGanonFire` f03e90fc. Drapeaux de terminal (comptés par `Counter_TerminalFire`) :
0x7107eb73, 0x85470cec, 0x3741659e, 0xf23aaae0, 0x38cf0d9d.

## Déjà couvert par l'architecture commune (code, non vérifié sur Rudania)

- Carte individuelle : entrée `MainFieldDungeon/RemainsFire` dans `BeastMaps` (`flags.cpp`).
- Terminaux partagés + contrôle du compteur : table `Beasts[]` de `flags.cpp` (même code que Medoh,
  où B et D sont vérifiés en jeu le 2026-12-13).
- Rotation : `beast_rotate.cpp` est générique (étiquette `DungeonRotate*`), vérifié sur Ruta et Medoh.
- Combat de boss : entrée `Enemy_SiteBoss_Lsword_674596187` dans la table des boss.
- Prodige : `Clear_RemainsFire` → `Obj_HeroSoul_Goron` / `IsPlayed_Demo116_0` (table des pouvoirs).

## À faire (ordre proposé)

1. Checkpoints `rudania-depart` / `rudania-depart-ignifuge` existent : vérifier l'escorte de Yunobo
   (canons) à deux, chaque joueur avec sa protection anti-chaleur.
2. Entrée, téléchargement de carte par chacun (A devant la console, comme Medoh).
3. Rotation (inclinaison gauche/droite via la carte) : convergence des deux mondes.
4. Cinq terminaux, Fireblight (dégâts et phases synchronisés, dernier coup individuel).
5. Protection de Daruk pour chaque joueur, libération, récompenses, sauvegarde/rechargement.
