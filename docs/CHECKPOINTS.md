# Bibliotheque de points de reprise coop

Outil : `tools/checkpoint_lib.py` (developpement uniquement, exclu des versions distribuees).
Les fichiers sont dans `build/checkpoints/<id>/` (hors git) ; ce document est regenere depuis `manifest.json`.

Nature : **natural** = obtenu en jouant ; **relocated** = sauvegarde naturelle deplacee dans le monde ouvert,
sans autre changement ; **prepared** = drapeaux ou objets ajoutes : jamais une preuve de progression naturelle.
Valide en jeu = charge dans l'emulateur avec capture ; sinon le point n'est que fabrique.

| Id | Cible | Etape | Nature | Valide en jeu | Titre |
|---|---|---|---|---|---|
| `ruta-cartes-individuelles` | ruta | interieur | prepared | oui | Ruta, deux cartes téléchargées séparément |
| `ruta-interieur-debut` | ruta | interieur | natural | oui | Ruta, entree de la creature, aucun terminal active |
| `ruta-ombre-vaincue` | ruta | interieur | prepared | non | Ruta, Ombre vaincue et deux réceptacles individuels |
| `ruta-apres-gardien-j1` | ruta | avant-mecanisme | prepared | oui | Ruta : deux terminaux, Gardien vaincu dans la sauvegarde de J1 |
| `ruta-plateforme-ouest-j1` | ruta | avant-mecanisme | prepared | non | Ruta : deux terminaux, J1 soigne 4/4 coeurs (reprise a l'entree) |
| `ruta-roue-terminal3` | ruta | avant-mecanisme | prepared | oui | Ruta, troisième terminal de la grande roue activé |
| `ruta-t2-equipe` | ruta | avant-mecanisme | prepared | non | Ruta, deux terminaux, inventaire de combat prepare |
| `ruta-t2-naturel` | ruta | avant-mecanisme | natural | non | Ruta, deux terminaux actives, avant la grande roue |
| `ruta-trompe-terminal4` | ruta | avant-mecanisme | prepared | oui | Ruta, quatre terminaux dont le bout de la trompe |
| `ruta-avant-ombre` | ruta | avant-boss | prepared | oui | Ruta, cinq terminaux et unité centrale prête |
| `ruta-ombre-arc` | ruta | avant-boss | prepared | oui | Ruta, début du combat avec arc multiple et carquois corrigé |
| `ruta-ombre-debut` | ruta | avant-boss | prepared | oui | Ruta, sauvegardes automatiques du combat de l’Ombre d’eau |
| `ruta-ombre-equipe` | ruta | avant-boss | prepared | non | Ruta, début du combat avec armure et arc multiple |
| `ruta-liberee-mipha` | ruta | apres-liberation | prepared | oui | Ruta libérée à deux, cinq cœurs et Prière de Mipha au domaine Zora |
| `ruta-roi-automatique` | ruta | apres-liberation | prepared | oui | Retour auprès de Dorefah, même module et sélection automatique des scènes |
| `ruta-roi-deux` | ruta | apres-liberation | prepared | oui | Retour auprès de Dorefah et trident de Mipha chez les deux joueurs |
| `ruta-roi-j1` | ruta | apres-liberation | prepared | non | Retour de J1 auprès de Dorefah, quête et lance acquises |
| `medoh-depart` | medoh | avant-quete | relocated | non | Ecurie des Rito, avant la quete de Teba |
| `medoh-depart-equipe` | medoh | avant-quete | prepared | oui | Ecurie des Rito, avant la quete de Teba, inventaire de combat prepare |
| `medoh-apres-saki` | medoh | avant-approche | prepared | non | Village Piaf, après Kaneli et le souvenir de Revali chez Saki |
| `medoh-avant-teba` | medoh | avant-approche | prepared | oui | Village Piaf, avant Teba, équipement contre le froid |
| `medoh-epreuve-teba` | medoh | avant-approche | prepared | oui | Terrain de vol, cinq cibles et récompense de Teba |
| `medoh-rencontre-teba` | medoh | avant-approche | prepared | non | Terrain de vol, Teba avant son dialogue |
| `medoh-couloir-ouvert` | medoh | interieur | prepared | oui | Medoh, premier œil de Malice détruit par J2 |
| `medoh-entree-apres-canons` | medoh | interieur | prepared | oui | Vah Medoh après le vol et les quatre canons |
| `medoh-cinq-terminaux` | medoh | avant-boss | prepared | non | Medoh, cinq terminaux actives (J1 : B, D, E ; J2 : C, A) |
| `medoh-fleau-arc` | medoh | avant-boss | prepared | non | Medoh, avant Windblight, arc multiple et carquois |
| `medoh-fleau-vaincu` | medoh | avant-boss | prepared | oui | Medoh, Fleau du Vent vaincu par chacun (dernier coup individuel), avant receptacle et activation finale |
| `medoh-liberee` | medoh | apres-liberation | prepared | oui | Medoh liberee par chacun (activation finale et scene de Revali individuelles), Village Piaf |
| `rudania-depart` | rudania | avant-quete | relocated | non | Mine du sud, avant la quete de Yunobo |
| `rudania-depart-ignifuge` | rudania | avant-quete | prepared | oui | Mine du sud, avant la quete de Yunobo, inventaire de combat et armure ignifugee prepares |
| `rudania-apres-bludo` | rudania | avant-approche | prepared | non | Cite goron, apres le dialogue de Bludo (Fire_Relic_Activated chez chacun) |
| `rudania-apres-daruk` | rudania | avant-approche | prepared | oui | Après le souvenir de Daruk, vers le pont |
| `rudania-apres-yunobo` | rudania | avant-approche | prepared | oui | Mine du nord après la rencontre de Yunobo |
| `rudania-canon1-j1` | rudania | avant-approche | natural | non | Rudania : premier tir de canon reussi chez J1 |
| `rudania-canon2-j1` | rudania | avant-approche | prepared | non | Rudania, J1 après le deuxième tir sur Rudania |
| `rudania-canons-2-1` | rudania | avant-approche | prepared | non | Rudania, J1 au canon 2 et J2 au canon 1 |
| `rudania-corniche-j1` | rudania | avant-approche | prepared | non | J1 au premier canon après la quatrième sentinelle |
| `rudania-escorte-fleches` | rudania | avant-approche | prepared | non | Escorte de Yunobo, apres le pont (fleches explosives) |
| `rudania-moblins-vaincus` | rudania | avant-approche | prepared | oui | Pont d’Ordinn, Moblins vaincus, Yunobo au canon |
| `rudania-patrouille-j2` | rudania | avant-approche | prepared | non | Rudania, J1 au canon 2 et J2 après le choix du sifflet |
| `rudania-pont-abaisse` | rudania | avant-approche | prepared | oui | Pont d'Ordinn abaisse par chacun (canon de Yunobo) |
| `rudania-pont-yunobo` | rudania | avant-approche | prepared | oui | Pont d’Ordinn après l’appel de Yunobo |
| `rudania-retour-bludo` | rudania | avant-approche | prepared | oui | Sortie de la mine avant le retour à Bludo |
| `rudania-sentinelle5-j1` | rudania | avant-approche | prepared | non | Rudania, J1 après la cinquième sentinelle |
| `rudania-sentinelle7-j1` | rudania | avant-approche | prepared | non | Rudania, J1 après les sentinelles 6 et 7 et J2 au canon 1 |
| `rudania-sortie-hangar` | rudania | avant-approche | prepared | oui | Yunobo reparti vers la cité goron |
| `naboris-apres-rudania` | naboris | avant-quete | prepared | non | Bazar de Kara Kara devant Vilia, apres la liberation de Rudania |
| `naboris-depart` | naboris | avant-quete | relocated | non | Ecurie du canyon Gerudo, avant la quete de Riju |
| `naboris-depart-equipe` | naboris | avant-quete | prepared | oui | Ecurie du canyon Gerudo, avant la quete de Riju, inventaire de combat prepare |
| `naboris-retour-riju` | naboris | avant-quete | relocated | non | Devant Riju avec le casque (J1) et l'etape partagee (J2) |
| `naboris-salle-kohga` | naboris | avant-quete | relocated | non | Naboris : salle du casque, repaire yiga |
| `naboris-tenue-gerudo` | naboris | avant-quete | prepared | non | Naboris : tenue gerudo, devant Riju |
| `naboris-poste-de-guet` | naboris | avant-approche | relocated | non | Poste de guet : Riju attend pour l'assaut (casque remis) |
| `naboris-interieur-entree` | naboris | interieur | natural | non | Naboris : entree commune apres l'assaut |
| `naboris-kohga-renfort` | naboris | avant-boss | prepared | non | Kohga, debut du combat (J1 13 coeurs + nourriture) |
| `naboris-kohga-renfort2` | naboris | avant-boss | prepared | non | Kohga, debut du combat (J1 13 coeurs, nourriture, arcs) |
| `chateau-saas-kosah-equipe` | chateau | avant-boss | prepared | oui | Chateau d'Hyrule, entree du sanctuaire interieur, inventaire de combat |
| `ganon-entree-fleaux-arc` | chateau | avant-boss | prepared | non | Entree haute du Sanctuaire (zone BossRoom0) : Fleaux puis Ganon, 20 coeurs et fleches normales equipees |
| `ganon-entree-fleaux-arcs` | chateau | avant-boss | prepared | oui | Entree haute du Sanctuaire (zone BossRoom0) : Fleaux puis Ganon, 20 coeurs, 4 arcs et fleches normales equipees |
| `ganon-fleau-eau-arcs` | chateau | avant-boss | prepared | oui | Entree haute du Sanctuaire : Fleau de l'Eau d'abord (Fleau du Vent marque vaincu dans Medoh), 20 coeurs, 4 arcs |
| `ganon-fleau-feu-arcs` | chateau | avant-boss | prepared | non | Entree haute du Sanctuaire : Fleau du Feu d'abord (Fleaux du Vent et de l'Eau marques vaincus dans leurs Creatures), 20 coeurs, 4 arcs |
| `ganon-fleau-feu-fees` | chateau | avant-boss | prepared | oui | Entree haute du Sanctuaire : Fleau du Feu d'abord, 20 coeurs, 4 arcs, 5 fees et vivres |
| `ganon-fleau-foudre-fees` | chateau | avant-boss | prepared | oui | Entree haute du Sanctuaire : Fleau de la Foudre (trois autres Fleaux marques vaincus dans leurs Creatures), 20 coeurs, 4 arcs, 5 fees et vivres |
| `ganon-fleau-foudre-isolant` | chateau | avant-boss | prepared | oui | Entree haute du Sanctuaire : Fleau de la Foudre, tenue isolante complete portee, 20 coeurs, 4 arcs, 5 fees et vivres |
| `ganon-bossroom0-arc-ancien` | ganon | avant-boss | prepared | non | Entree haute du Sanctuaire devant Ganon, trois arcs anciens et 600 fleches |
| `ganon-bossroom0-prepare` | ganon | avant-boss | prepared | oui | Entree haute du Sanctuaire, reprise independante devant Ganon |
| `ganon-sanctum-20coeurs` | ganon | avant-boss | prepared | oui | Sanctum du chateau, devant Ganon, inventaire de combat et 20 coeurs prepares |
| `ganon-sanctum-equipe` | ganon | avant-boss | prepared | oui | Sanctum du chateau, devant Ganon, inventaire de combat |
| `bete-ciblage-direct` | bete | avant-boss | prepared | oui | Plaine de la Bete du Fleau, point de test des yeux |
| `bete-poste-ouest` | bete | avant-boss | prepared | oui | Bete du Fleau au poste ouest |
| `sanctuaire-shoda-sah` | sanctuaire | interieur | relocated | oui | Sanctuaire Shoda Sah (Dungeon061), J2 naturel, J1 amene sur l'ascenseur d'entree |

## bete-ciblage-direct

- Plaine de la Bete du Fleau, point de test des yeux (prepared, bete, avant-boss), cree le 2026-12-08, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copies au sol pour viser les yeux. Apparition et arc prepares. Vie des boss et fin de jeu intactes. La transition et la remise par Zelda exigent leur propre essai.
- **J1** : source `build/checkpoints/ganon-bossroom0-arc-ancien/j1/01007EF00011E000/coop/0` (SHA-256 `e981fb75a2fddcf2...`), copie SHA-256 `5b3cf720e18ef40270e94a090bbac0773f08343ccd7763c7095d2526bd25d663`.
  Carte MainField/E-5 [-239.19, 125.69, 536.44], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_071 10000 (equipe), NormalArrow 600 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/E-3 [-253.9, 294.6, -1049.5] -> MainField/E-5 [-239.193, 125.686, 536.439].
  Changement : LastBossGanonBeastGenerateFlag: 0 -> 1.
  Changement : objets ajoutes : Weapon_Bow_071:10000:e.
- **J2** : source `build/checkpoints/ganon-bossroom0-arc-ancien/j2/01007EF00011E000/coop/0` (SHA-256 `39bccdf6c6b38c6b...`), copie SHA-256 `4013bb6ccec1434b84ca196158578c5a04bc45007b20cab8677d9e39f9317655`.
  Carte MainField/E-5 [-231.39, 125.75, 535.89], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_071 10000 (equipe), NormalArrow 600 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/E-3 [-253.9, 294.6, -1049.5] -> MainField/E-5 [-231.387, 125.753, 535.886].
  Changement : LastBossGanonBeastGenerateFlag: 0 -> 1.
  Changement : objets ajoutes : Weapon_Bow_071:10000:e.
- Valide en jeu le 2026-12-08 : Charge sur deux profils Eden. La Bete apparait a huit PV et ouvre une rencontre commune. Le point valide la presence du boss. Les yeux restent a activer. ([preuve](evidence/2026-12-08_bete-reprise-directe_j1.png))

## bete-poste-ouest

- Bete du Fleau au poste ouest (prepared, bete, avant-boss), cree le 2026-12-09, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Positions seules reprises de la tentative documentee du 9 decembre. Arc et apparition conserves depuis bete-ciblage-direct. Aucun changement de vie ni de drapeau pour ce point.
- **J1** : source `build/checkpoints/bete-ciblage-direct/j1/01007EF00011E000/coop/0` (SHA-256 `5b3cf720e18ef402...`), copie SHA-256 `a9a8c67d3dfc1112add5ded352cc1b635258f81b165857726219970fae04d503`.
  Carte MainField/E-5 [-312.5, 126.9, 546.0], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_071 10000 (equipe), NormalArrow 600 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/E-5 [-239.19, 125.69, 536.44] -> MainField/E-5 [-312.5, 126.9, 546.0].
- **J2** : source `build/checkpoints/bete-ciblage-direct/j2/01007EF00011E000/coop/0` (SHA-256 `4013bb6ccec1434b...`), copie SHA-256 `b3710f3787a8a0eed6e589a63924740d9f2df029c1ce65a87a876e4d3dadf6b2`.
  Carte MainField/E-5 [-308.28, 127.55, 525.79], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_023 12000, Weapon_Bow_071 10000 (equipe), NormalArrow 600 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/E-5 [-231.39, 125.75, 535.89] -> MainField/E-5 [-308.27984, 127.54743, 525.79101].
- Valide en jeu le 2026-12-09 : Charge sur deux Eden avec deux profils jetables. La Bete apparait a huit PV. Après une courte approche avec la manette, les deux instances rejoignent la meme tentative. ([preuve](../evidence/2026-12-09_bete-poste-ouest_j2.png))

## chateau-saas-kosah-equipe

- Chateau d'Hyrule, entree du sanctuaire interieur, inventaire de combat (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Position sur l'ascenseur de sanctuaire du chateau (E-4) ; montee vers le Sanctuaire a faire en jeu.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `c588f0501f1badc39fd9d36f44783dfa3c8f0f267b1e108caa2c9c230df80d46`.
  Carte MainField/E-3 [-147.4, 144.8, -1159.3], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-147.4, 144.8, -1159.3].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `1737bf835f68a7e1dc868c2ee9662f720a462c4b40218ae99e00a47d0138b64b`.
  Carte MainField/E-3 [-147.4, 144.8, -1159.3], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-147.4, 144.8, -1159.3].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo : J1 et J2 chargent sur l'ascenseur du sanctuaire du chateau (-147; 143; -1159), acteurs DgnObj_EntranceElevatorSP/TerminalSP presents, les deux joueurs rejoignent le terminal (-155; -1159), J1 voit J2. Lizalfos et Gardiens a proximite. ([preuve](evidence/2026-12-07_checkpoint-chateau-saas-kosah_j1-voit-j2_eden.png))

## ganon-bossroom0-arc-ancien

- Entree haute du Sanctuaire devant Ganon, trois arcs anciens et 600 fleches (prepared, ganon, avant-boss), cree le 2026-12-08, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copie de ganon-bossroom0-prepare. Les arcs de garde royal (20 tirs) sont remplaces a la main par trois arcs anciens (120 tirs, objet du jeu) et 400 fleches normales sont ajoutees : un combat complet contre Ganon (8000 PV) demande plus de tirs que le premier equipement. Les quatre Die_PGanon* restent prepares. Preparation, pas une progression naturelle.
- **J1** : source `build/checkpoints/ganon-bossroom0-prepare/j1/01007EF00011E000/coop/0` (SHA-256 `f307c035efc7ab59...`), copie SHA-256 `e981fb75a2fddcf224bbe27e8f62f114feed492efbfdf7940b87358f1e810c5a`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_023 12000 (equipe), Weapon_Bow_023 12000, Weapon_Bow_023 12000, NormalArrow 600 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : objets retires : Weapon_Bow_033 x4.
  Changement : objets ajoutes : Weapon_Bow_023:12000:e Weapon_Bow_023:12000 Weapon_Bow_023:12000 NormalArrow:400.
- **J2** : source `build/checkpoints/ganon-bossroom0-prepare/j2/01007EF00011E000/coop/0` (SHA-256 `d27dccce1f5672aa...`), copie SHA-256 `39bccdf6c6b38c6b2d5720917e95950736cd7631d55a73fbfe46c995c641fb42`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_023 12000 (equipe), Weapon_Bow_023 12000, Weapon_Bow_023 12000, NormalArrow 600 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : objets retires : Weapon_Bow_033 x4.
  Changement : objets ajoutes : Weapon_Bow_023:12000:e Weapon_Bow_023:12000 Weapon_Bow_023:12000 NormalArrow:400.

## ganon-bossroom0-prepare

- Entree haute du Sanctuaire, reprise independante devant Ganon (prepared, ganon, avant-boss), cree le 2026-12-08, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copie de ganon-fleau-foudre-isolant a l entree de BossRoom0. Les quatre drapeaux Die_PGanon* sont prepares pour isoler Ganon. Les drapeaux de creation de Ganon, sa vie et l arc de lumiere restent au jeu. Cette preparation ne prouve aucune victoire contre les Fleaux. Declenchement de Demo142_0 a verifier.
- **J1** : source `build/checkpoints/ganon-fleau-foudre-isolant/j1/01007EF00011E000/coop/0` (SHA-256 `3da433e614db4de6...`), copie SHA-256 `f307c035efc7ab5998a71862ccc96f491099a04015f7f9274c673e268ce9bc00`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : Die_PGanonElectric: 0 -> 1.
- **J2** : source `build/checkpoints/ganon-fleau-foudre-isolant/j2/01007EF00011E000/coop/0` (SHA-256 `3d2cbb341b0c5b17...`), copie SHA-256 `d27dccce1f5672aaca453d522108cb1f726550fb9161f28af5e7c11932989607`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : Die_PGanonElectric: 0 -> 1.
- Valide en jeu le 2026-12-08 : Charge sur deux profils Eden. Le jeu declenche BossRoom0 puis la cinematique native de Ganon chez les deux joueurs. ([preuve](evidence/2026-12-08_ganon-intro_j1_eden.png))

## ganon-entree-fleaux-arc

- Entree haute du Sanctuaire (zone BossRoom0) : Fleaux puis Ganon, 20 coeurs et fleches normales equipees (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme l'ancien ganon-entree-fleaux-20coeurs (retire), avec 200 fleches normales equipees chez les deux joueurs. Le jeu lance lui-meme BossRoom0 puis les Fleaux ; drapeaux de progression naturels.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `1dfdebbca702f3828e0120e5388371a3e21fde928433ff321e4406df360f3ed4`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `59ccac3ca0ea1e3f6fca2253a9964c9f9b081b5019edf4368eb863217ff40367`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.

## ganon-entree-fleaux-arcs

- Entree haute du Sanctuaire (zone BossRoom0) : Fleaux puis Ganon, 20 coeurs, 4 arcs et fleches normales equipees (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-entree-fleaux-arc, avec 4 arcs Weapon_Bow_033 (20 tirs chacun) : essai aim2, un seul arc par joueur cassait avant la mort du Fleau du vent. Inventaire prepare ; drapeaux de progression naturels, le jeu lance lui-meme BossRoom0 puis les Fleaux.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `b14ed7b59a0dcfcdaeec5773c549aa96528580bdf63454862cda5d6ba54461f7`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `5a36f97f9ca3a3cb1cc79c51a3a8853bc1c8a58a3850bb79be89fb544a93ce73`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo (essai aim3) : les deux profils chargent l'entree de BossRoom0, le jeu lance le Fleau du vent ; combat a l'arc pilote (combat_aim) jusqu'a la mort du Fleau puis passage au Fleau de l'eau chez les deux joueurs. Point prepare : n'est pas une victoire naturelle. ([preuve](evidence/2026-12-07_fleau-eau-apres-fleau-vent_j1_eden.png))

## ganon-fleau-eau-arcs

- Entree haute du Sanctuaire : Fleau de l'Eau d'abord (Fleau du Vent marque vaincu dans Medoh), 20 coeurs, 4 arcs (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-entree-fleaux-arcs, avec Die_PGanonWind leve a la main : le chateau ne cree plus le Fleau du Vent et commence par celui de l'Eau. Le Fleau du Vent du chateau a ete vaincu en coop dans l'essai aim3 (NOTES 6.89), sans sauvegarde du jeu ensuite. Preparation, pas une progression naturelle.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `0dbe854e72496b5c8a77eff272af902b1999b0d4706acffcaeaad8a931befc6d`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `7e4c17a2cb9d41c3648aedfd0807c2c388903989a7ed7c22ffb98797a9f4b76e`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Essai aim5 : chargement dans le combat du Fleau de l'Eau chez les deux, combat mene a deux jusqu'a la mort (J1 40 coups, J2 10, dernier coup J1), drapeau 2b707a3c leve chez les deux, Fleau du Feu cree chez les deux. Point prepare, pas une progression naturelle. ([preuve](evidence/2026-12-07_fleau-eau_mort-coop_aim5.log))

## ganon-fleau-feu-arcs

- Entree haute du Sanctuaire : Fleau du Feu d'abord (Fleaux du Vent et de l'Eau marques vaincus dans leurs Creatures), 20 coeurs, 4 arcs (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-fleau-eau-arcs, avec Die_PGanonWater leve aussi a la main : le chateau commence par le Fleau du Feu. Les Fleaux du Vent et de l'Eau du chateau ont ete vaincus en coop (essais aim3 et aim5), sans sauvegarde du jeu ensuite. Preparation, pas une progression naturelle.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `c886f8a63f4b8b23effc3bb61181d7d077034fc6f690524623f8c874b6a79f40`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `98fb455b84aba9db36e20117288a19c175c4ab8649f473d8d8a52bde8dbcd6b1`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.

## ganon-fleau-feu-fees

- Entree haute du Sanctuaire : Fleau du Feu d'abord, 20 coeurs, 4 arcs, 5 fees et vivres (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-fleau-feu-arcs, avec 5 fees (reanimation automatique) et plus de vivres par joueur : la seconde phase du Fleau du Feu tuait les joueurs pilotes plusieurs fois (essai aim6), et chaque Game Over imposait de refaire conseils, rune et menu a la main. Preparation, pas une progression naturelle.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `bb48ae8c80ab6f2541358958fbd402ae244a1821c23c3de5713fff3c8ef39cd1`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `9a422cdc178d082d08ea26782838d74dbf7db20065ff19b49911cef402937507`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- Valide en jeu le 2026-12-07 : Essai aim7 : chargement dans le combat du Fleau du Feu chez les deux, combat mene a deux jusqu'a la mort (J1 891 points, J2 1109), seconde phase par bombe telecommandee, dernier coup J1, drapeau 6624f816 leve chez les deux, Fleau de la Foudre cree chez les deux. Point prepare (fees, vivres), pas une progression naturelle. ([preuve](evidence/2026-12-07_fleau-feu_mort-coop_aim7.log))

## ganon-fleau-foudre-fees

- Entree haute du Sanctuaire : Fleau de la Foudre (trois autres Fleaux marques vaincus dans leurs Creatures), 20 coeurs, 4 arcs, 5 fees et vivres (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-fleau-feu-fees, avec Die_PGanonFire leve aussi a la main : le chateau commence par le Fleau de la Foudre. Les Fleaux du Vent, de l'Eau et du Feu du chateau ont ete vaincus en coop (essais aim3, aim5, aim7), sans sauvegarde du jeu ensuite. Preparation, pas une progression naturelle.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `81a52d3118f0b33cc321d7b564dd481b2545ec05278845a0a5bee17fb1380dac`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : Die_PGanonFire: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `84bdd28b7bc4b5289f2991a90e92c04a0f5c0e33ba5a1e42047206dd434eaca9`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : Die_PGanonFire: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- Valide en jeu le 2026-12-07 : aim8 : chargement chez les deux joueurs et ouverture du combat, premiers tirs a 2000 PV ([preuve](evidence/2026-12-07_fleau-foudre_degats-melee_eden.log))

## ganon-fleau-foudre-isolant

- Entree haute du Sanctuaire : Fleau de la Foudre, tenue isolante complete portee, 20 coeurs, 4 arcs, 5 fees et vivres (prepared, chateau, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-fleau-foudre-fees, avec la tenue isolante (Armor_106_Head/Upper/Lower, protection electrique) portee par les deux joueurs : essai aim8, les decharges du Fleau de la Foudre font lacher l'arc. Equipement ajoute a la main ; Die_PGanonWind/Water/Fire leves a la main. Preparation, pas une progression naturelle.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `3da433e614db4de6bba84e6dd071fdc0fcd986ac46b97b2ce5b4bfd443c3f76e`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 1, BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : Die_PGanonFire: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `3d2cbb341b0c5b17df247594b60d0853a9915dd1750abd85567aaac8f98f24d1`.
  Carte MainField/E-3 [-253.9, 294.6, -1049.5], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 200 (equipe), ElectricArrow 20, BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x30, Item_Mushroom_N x20, Item_Fruit_A x20, Animal_Insect_F x5, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-253.9, 294.6, -1049.5].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : Die_PGanonWind: 0 -> 1.
  Changement : Die_PGanonWater: 0 -> 1.
  Changement : Die_PGanonFire: 0 -> 1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow:20 Weapon_Shield_003:2300:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e Item_Fruit_D:30 Item_Mushroom_N:20 Item_Fruit_A:20 Animal_Insect_F:5.
- Valide en jeu le 2026-12-07 : aim9 : chargement chez les deux joueurs, PV partages de 2000 a 1000 sous leurs coups, apparition des piliers de la deuxieme phase chez J1 et J2 ; victoire a verifier ([preuve](evidence/2026-12-07_fleau-foudre_degats-melee_eden.log))

## ganon-sanctum-20coeurs

- Sanctum du chateau, devant Ganon, inventaire de combat et 20 coeurs prepares (prepared, ganon, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme ganon-sanctum-equipe, avec 20 coeurs (MaxHartValue/CurrentHart = 80 quarts) : profil de combat prepare, pas une progression. Arc de lumiere non ajoute (il doit venir du combat).
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `86480a81ebcde59611a94b2cd3658b3c007952e09a3ab66d0322efe1bc7b21a8`.
  Carte MainField/E-3 [-254.0, 193.0, -1030.0], coeurs 80/80 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-254.0, 193.0, -1030.0].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 12 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `ce67c359e7e45d94d61f3a0d3457e2eee6f1b3c19aae94d31f84fc2d8410abe4`.
  Carte MainField/E-3 [-254.0, 193.0, -1030.0], coeurs 80/80 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-254.0, 193.0, -1030.0].
  Changement : MaxHartValue: 16 -> 80.
  Changement : CurrentHart: 16 -> 80.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo : chargement dans le Sanctuaire, 20 coeurs affiches (drapeaux prepares), equipement visible. Les tutoriels d'equipement (arme, arc, fleches) se succedent pendant ~40 s apres le chargement. ([preuve](evidence/2026-12-07_checkpoint-ganon-sanctum-20coeurs_j1_eden.png))

## ganon-sanctum-equipe

- Sanctum du chateau, devant Ganon, inventaire de combat (prepared, ganon, avant-boss), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Position deduite de Enemy_Ganon (-254 ; 191 ; -1061,4) ; a valider en jeu (declenchement du combat).
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `8118a2a6768a368747da245f08094f0c0f8b595505b6cf676004ed59e079e8d3`.
  Carte MainField/E-3 [-254.0, 193.0, -1030.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/E-3 [-254.0, 193.0, -1030.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `8ab310514695e4305484c9b17ce3a3289ecc545539365d25288195a19af0c2d7`.
  Carte MainField/E-3 [-254.0, 193.0, -1030.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/E-3 [-254.0, 193.0, -1030.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo : les deux profils chargent l'emplacement coop 0 dans le Sanctuaire (-254; 191; -1030), equipement visible (bouclier, epee, arc), J2 voit J1. Ganon pas encore declenche (combat non teste). J1 3 coeurs, J2 4 coeurs : trop peu pour Ganon. ([preuve](evidence/2026-12-07_checkpoint-ganon-sanctum_j2-voit-j1_eden.png))

## medoh-apres-saki

- Village Piaf, après Kaneli et le souvenir de Revali chez Saki (prepared, medoh, avant-approche), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : mdh12a. Profils équipés medoh-depart-equipe, placements assistés, conversations et souvenir par les commandes du jeu. Points automatiques J1 et J2 après le retour de Saki. Wind_Relic_Activated et Wind_Relic_Saki à 1. Ancienne préparation avec BombArrow incorrect, à remplacer sur une copie de combat.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `6feed3de8ddbf961...`), copie SHA-256 `6feed3de8ddbf961f7f9959bd452b25a3e670374cd0b5e9835b6d9c86088125e`.
  Carte MainField/B-3 [-3608.4, 323.63, -1822.31], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `cf483f02b91acbf8...`), copie SHA-256 `cf483f02b91acbf84227967b5f1483ad47afde5f2ed643cf8c673536b45bce43`.
  Carte MainField/B-3 [-3608.4, 323.63, -1822.31], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.

## medoh-avant-teba

- Village Piaf, avant Teba, équipement contre le froid (prepared, medoh, avant-approche), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copie de medoh-apres-saki. Armure Piaf contre le froid, remplacement de la référence de flèches invalide et sélection des flèches normales. Ni déplacement, ni modification de la vie ou des quêtes.
- **J1** : source `build/checkpoints/medoh-apres-saki/j1/01007EF00011E000/coop/0` (SHA-256 `6feed3de8ddbf961...`), copie SHA-256 `2d0bd008f50e66dcf06864352f5d2cb11cb71704b4346c116b2c8f31f9ea5c78`.
  Carte MainField/B-3 [-3608.4, 323.63, -1822.31], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60 (equipe), ElectricArrow 1, BombArrow_A 20, Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets retires : BombArrow x1.
  Changement : objets ajoutes : BombArrow_A:20 NormalArrow:0:e Armor_009_Head:0:e Armor_009_Upper:0:e Armor_009_Lower:0:e.
- **J2** : source `build/checkpoints/medoh-apres-saki/j2/01007EF00011E000/coop/0` (SHA-256 `cf483f02b91acbf8...`), copie SHA-256 `13690238f5bef3f6dfc59bf3e6deb95e8ebc33d09f4f72a5a37237e91610f7ff`.
  Carte MainField/B-3 [-3608.4, 323.63, -1822.31], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets retires : BombArrow x1.
  Changement : objets ajoutes : BombArrow_A:20 NormalArrow:0:e Armor_009_Head:0:e Armor_009_Upper:0:e Armor_009_Lower:0:e.
- Valide en jeu le 2026-12-12 : mdh12b, deux Eden au Village Piaf après rechargement. Froid protégé. Transfert de développement vers le terrain d’exercice, chutes et sauvetage réciproque, puis rencontre Demo174_0 acceptée chez chacun. ([preuve](evidence/2026-12-12_medoh-arrivee-teba_eden.jpg))

## medoh-cinq-terminaux

- Medoh, cinq terminaux actives (J1 : B, D, E ; J2 : C, A) (prepared, medoh, avant-boss), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Issu de medoh-couloir-ouvert ; placements assistes (tp) vers chaque terminal et vers le point de tir de l'oeil de Malice du terminal A ; fleches normales equipees par l'inventaire chez J1.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `d15f02798af82289...`), copie SHA-256 `d15f02798af82289a5473e1e24f8e73f9883c4a3b6cf4c9654c9f8bc5165389c`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 300 (equipe), NormalArrow 51 (equipe), ElectricArrow 1, BombArrow_A 32, Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `5515bf0920dd1831...`), copie SHA-256 `5515bf0920dd18315547b09c2b5186be5cc7912b6fafa05a8e2f68415d0c49b5`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 8/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 200 (equipe), NormalArrow 52, ElectricArrow 20, BombArrow_A 30 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.

## medoh-couloir-ouvert

- Medoh, premier œil de Malice détruit par J2 (prepared, medoh, interieur), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : mdh12c, profils préparés avant le vol. Œil 7e560512 retiré chez J1 et J2, carte à obtenir.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `4ce83dfc06f406e6...`), copie SHA-256 `4ce83dfc06f406e64fe5d03ea10a8338890c8d4d5467d15c323438d495933154`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 600 (equipe), NormalArrow 54, ElectricArrow 1, BombArrow_A 32 (equipe), Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `3355ecd0f7e2e561...`), copie SHA-256 `3355ecd0f7e2e561905922546c5e4582b5c315aa32eb7aa33e695f6feaf8d2e2`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 8/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 200 (equipe), NormalArrow 52, ElectricArrow 20, BombArrow_A 30 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : mdh12c, rechargement des deux sauvegardes manuelles de 20 h 00. Les deux joueurs retrouvent le couloir sans Malice. ([preuve](evidence/2026-12-12_medoh-malice_eden.jpg))

## medoh-depart

- Ecurie des Rito, avant la quete de Teba (relocated, medoh, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes naturelles d'East Reservoir Lake (J1 07/12 09:46, J2 05/12 14:43) deplacees ; aucun drapeau ni objet modifie.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `a2f6d81520fee83e4a1e0b8c26142f63a85276a3e9000f7c0d81b477b6ae62f6`.
  Carte MainField/B-3 [-3260.0, 225.5, -1768.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2000 (equipe), ElectricArrow 1 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/B-3 [-3260.0, 225.5, -1768.0].
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `51217b850f26e70eb2fb10090d3e25cba7960e3040ccb43b919e28ec67aa1410`.
  Carte MainField/B-3 [-3260.0, 225.5, -1768.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 20 (equipe). Soins : Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/B-3 [-3260.0, 225.5, -1768.0].

## medoh-depart-equipe

- Ecurie des Rito, avant la quete de Teba, inventaire de combat prepare (prepared, medoh, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme medoh-depart, avec l'inventaire de combat prepare.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `5bb7c7f6ad75cd672529ef9d0d95afa1d4c89e44c9a382a4faf6772354cf83d6`.
  Carte MainField/B-3 [-3260.0, 225.5, -1768.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/B-3 [-3260.0, 225.5, -1768.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `99004e9734cd51ee49dcadf4a8eb64282bad1f75b68b97acb2da3fb1d3437b9c`.
  Carte MainField/B-3 [-3260.0, 225.5, -1768.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/B-3 [-3260.0, 225.5, -1768.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo (tools/checkpoint-smoke.ps1) : J1 et J2 chargent a l'ecurie Rito (-3260; 225; -1768), equipement visible. Quete Medoh non commencee. ([preuve](evidence/2026-12-07_checkpoint-medoh-depart-equipe_j2_eden.png))

## medoh-entree-apres-canons

- Vah Medoh après le vol et les quatre canons (prepared, medoh, interieur), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : mdh12c, profils préparés avant le vol. Huit flèches explosives par joueur, point de téléportation enregistré, carte à obtenir.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/4` (SHA-256 `287fad68c2767924...`), copie SHA-256 `287fad68c2767924f38e39c1a8528aa3f8f5c939e0da99adf05b23c62e0baf1d`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 600 (equipe), NormalArrow 54, ElectricArrow 1, BombArrow_A 32 (equipe), Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/4` (SHA-256 `4c19cccd3152aa68...`), copie SHA-256 `4c19cccd3152aa68d9856ebb4e37621989d57eb2cececc6ea660b6e55579608e`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 8/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 400 (equipe), NormalArrow 52, ElectricArrow 20, BombArrow_A 32 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : mdh12c, retour des deux joueurs dans RemainsWind via Charger sur les sauvegardes automatiques de 19 h 50 et 19 h 56, identiques aux copies du point. ([preuve](evidence/2026-12-12_medoh-canons_eden.jpg))

## medoh-epreuve-teba

- Terrain de vol, cinq cibles et récompense de Teba (prepared, medoh, avant-approche), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : mdh12b, équipement préparé et trajet assisté avant la rencontre. Cinq cibles en vol chez chacun puis 20 flèches explosives reçues par joueur. Sauvegardes manuelles à la cabane avant le départ.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `0f8a44f0b8a7119e...`), copie SHA-256 `0f8a44f0b8a7119e3f14cb388da205c994a27f989e6b62866f851b768f149554`.
  Carte MainField/B-2 [-3800.25, 267.35, -2314.58], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1400 (equipe), NormalArrow 54 (equipe), ElectricArrow 1, BombArrow_A 40, Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `7e23db39b7eac349...`), copie SHA-256 `7e23db39b7eac34988554fa7c9691b032c7d69e9968b13ae368cd05406fc1c21`.
  Carte MainField/B-2 [-3800.25, 267.35, -2314.58], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1200 (equipe), NormalArrow 52 (equipe), ElectricArrow 20, BombArrow_A 40, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : mdh12b, rechargement des deux sauvegardes manuelles d’origine de 19 h 24. Les deux dialogues de Teba reprennent aux consignes du combat. ([preuve](evidence/2026-12-12_medoh-epreuve-teba_eden.jpg))

## medoh-fleau-arc

- Medoh, avant Windblight, arc multiple et carquois (prepared, medoh, avant-boss), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Depuis medoh-cinq-terminaux : arc Lynel x3, 200 fleches normales, 30 explosives, bouclier ajoutes a la main (comme ruta-ombre-arc). Aucun PV, coeur, drapeau ou terminal modifie.
- **J1** : source `build/checkpoints/medoh-cinq-terminaux/j1/01007EF00011E000/coop/0` (SHA-256 `d15f02798af82289...`), copie SHA-256 `45e68bea55f87f3378664e214875b38e0cb0b9e166e7067cc2d78985c7d19b44`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 300, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 251 (equipe), ElectricArrow 1, BombArrow_A 62, Weapon_Shield_003 2000, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow_A:30 Weapon_Shield_003:2300:e.
- **J2** : source `build/checkpoints/medoh-cinq-terminaux/j2/01007EF00011E000/coop/0` (SHA-256 `5515bf0920dd1831...`), copie SHA-256 `353da5ff3f337cee21fc25c7e34ef80421238ad2396022035bc8f145747063ea`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 8/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 200, Weapon_Bow_033 2000 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 252 (equipe), ElectricArrow 20, BombArrow_A 60, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Bow_033:2000:e Weapon_Bow_033:2000 Weapon_Bow_033:2000 NormalArrow:200:e BombArrow_A:30 Weapon_Shield_003:2300:e.

## medoh-fleau-vaincu

- Medoh, Fleau du Vent vaincu par chacun (dernier coup individuel), avant receptacle et activation finale (prepared, medoh, avant-boss), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes manuelles coop/2 de mdh13 (11:06) apres le combat avec equipement prepare ; Link reapparait a l'entree de la Creature
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `91cdc30546b54814...`), copie SHA-256 `91cdc30546b54814a1ee376e180530f22e3a343d16868aae0b22e90e6caa15ef`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 300, Weapon_Bow_033 1600 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 247 (equipe), ElectricArrow 1, BombArrow_A 62, Weapon_Shield_003 2000, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `1c6554badb2ba3a0...`), copie SHA-256 `1c6554badb2ba3a09980e1aa152172c35521e840817310625fb17f6940ec37bf`.
  Carte MainFieldDungeon/RemainsWind [3.84, 3.08, -76.95], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 200, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 232 (equipe), ElectricArrow 20, BombArrow_A 60, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x9, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : repris en mdh14 : receptacles et activations finales individuelles ([preuve](evidence/2026-12-13_medoh-liberation-rafale-rechargement_eden.log))

## medoh-liberee

- Medoh liberee par chacun (activation finale et scene de Revali individuelles), Village Piaf (prepared, medoh, apres-liberation), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes manuelles de mdh14 apres liberation ; rechargees et Rafale utilisee par les deux en mdh15
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `01ef64a404ad0ea7...`), copie SHA-256 `01ef64a404ad0ea702df7cb251010af48a6e005b6a10198d9363758f137a8e17`.
  Carte MainField/B-3 [-3589.79, 317.95, -1802.25], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 300, Weapon_Bow_033 1600 (equipe), Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 247 (equipe), ElectricArrow 1, BombArrow_A 62, Weapon_Shield_003 2000, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `4a496636bfd69df1...`), copie SHA-256 `4a496636bfd69df1847485828fc2c7f8d1232f1230e8a2fef3920b608da06de3`.
  Carte MainField/B-3 [-3589.79, 317.95, -1802.25], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 0, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 200, Weapon_Bow_033 2000, Weapon_Bow_033 2000, NormalArrow 232 (equipe), ElectricArrow 20, BombArrow_A 60, Weapon_Shield_002 2000, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x9, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rechargement des deux Eden (mdh15), Rafale utilisee par J1 et J2 ([preuve](evidence/2026-12-13_medoh-liberation-rafale-rechargement_eden.log))

## medoh-rencontre-teba

- Terrain de vol, Teba avant son dialogue (prepared, medoh, avant-approche), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Deux sauvegardes automatiques mdh12b après la présentation de Teba. IsPlayed_Demo174_0 actif chez chacun. Approche assistée depuis le village et sauvetage réciproque après deux chutes. Aucune intervention sur la quête.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `c26d2cb3862d9b7a...`), copie SHA-256 `c26d2cb3862d9b7addc907501eb6a6d77f0a5ee80653f3ff99d37ec0a7940b10`.
  Carte MainField/B-2 [-3789.0, 267.41, -2319.6], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60 (equipe), ElectricArrow 1, BombArrow_A 20, Weapon_Shield_003 2000, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `42cbddc39db966c6...`), copie SHA-256 `42cbddc39db966c63732db7a115ad52a05911015c2659e6a40a2eb17e2d794fd`.
  Carte MainField/B-2 [-3788.98, 267.41, -2319.58], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.

## naboris-apres-rudania

- Bazar de Kara Kara devant Vilia, apres la liberation de Rudania (prepared, naboris, avant-quete), cree le 2026-12-19, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes de jeu apres Rudania (rdn34-35, victoire collective). Rubis prepares pour la tenue gerudo (600 chez Vilia), position deplacee de Goron au bazar. Aucun drapeau de quete modifie.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `6d7cab9320792df9...`), copie SHA-256 `33bce32f57517cf8a7dccca9b5ed3c7e4deafd274e447e4b37c76fc04235d486`.
  Carte MainField/B-7 [-3264.0, 130.0, 2581.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400 (equipe), Weapon_Bow_033 2000, NormalArrow 35, IceArrow 84 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x20, Animal_Insect_F x7, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/G-2 [1589.77, 485.5, -2427.16] -> MainField/B-7 [-3264.0, 130.0, 2581.0].
  Changement : CurrentRupee: 0 -> 1000.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `8b1bda294bb1658d...`), copie SHA-256 `375c783b3bffa38f98e7fa272773e7a4991a757dc875356cc6a0796b816625ff`.
  Carte MainField/B-7 [-3266.0, 130.0, 2578.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000 (equipe), Weapon_Bow_033 2000, NormalArrow 60, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x2, Item_Mushroom_N x10, Item_Fruit_A x20, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/G-2 [1589.82, 485.41, -2427.18] -> MainField/B-7 [-3266.0, 130.0, 2578.0].
  Changement : CurrentRupee: 0 -> 1000.

## naboris-depart

- Ecurie du canyon Gerudo, avant la quete de Riju (relocated, naboris, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes naturelles d'East Reservoir Lake (J1 07/12 09:46, J2 05/12 14:43) deplacees devant l'ecurie (ancre des chevaux) ; aucun drapeau ni objet modifie. Desert : pas de protection chaleur/froid ni tenue Gerudo.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `4c65413599a3be7fbf0e8049fcb8e954ff42c2e90951c5068b52ddf1e21518a4`.
  Carte MainField/C-7 [-2792.4, 135.6, 2237.7], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2000 (equipe), ElectricArrow 1 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/C-7 [-2792.4, 135.6, 2237.7].
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `4bdbae6221d8a8866abee10184b5b4021f72552be06a5ed43e6d49d30b5a4c66`.
  Carte MainField/C-7 [-2792.4, 135.6, 2237.7], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 20 (equipe). Soins : Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/C-7 [-2792.4, 135.6, 2237.7].

## naboris-depart-equipe

- Ecurie du canyon Gerudo, avant la quete de Riju, inventaire de combat prepare (prepared, naboris, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Comme naboris-depart, avec l'inventaire de combat prepare (bouclier metallique).
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `c7a36a65f84423e8f1c7da1a4b1d2cea15bcff57c24efb4ae6890957199ee477`.
  Carte MainField/C-7 [-2792.4, 135.6, 2237.7], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/C-7 [-2792.4, 135.6, 2237.7].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `10745268edbc148387eea8ac065f4b2f88c2fb8ef4065b6c1bed441e3e13ed93`.
  Carte MainField/C-7 [-2792.4, 135.6, 2237.7], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/C-7 [-2792.4, 135.6, 2237.7].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo : J1 et J2 chargent devant l'ecurie du canyon Gerudo (-2792; 135; 2238), equipement visible, J1 se deplace librement (8 m vers l'est). ([preuve](evidence/2026-12-07_checkpoint-naboris-depart-equipe_j2_eden.png))

## naboris-interieur-entree

- Naboris : entree commune apres l'assaut (natural, naboris, interieur), cree le 2026-12-20, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : nab16-17 : assaut exterieur gagne par J1 (combat a dos de phoque joue a la main par Dorian), etape collective recue par J2, entree commune Demo706_0 de J2 (stick gauche maintenu). Sauvegardes manuelles des deux joueurs dans la Creature.
- **J1** : source `build/eden/t_nab_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `d18e0883b38dcc31...`), copie SHA-256 `d18e0883b38dcc3167970566aac5f879f74e9890c4661d5a67beff04be19ae29`.
  Carte MainFieldDungeon/RemainsElectric [0.0, 71.9, 3.7], coeurs 20/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Sword_018 1300, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 1200 (equipe), Weapon_Bow_014 2000, NormalArrow 134, IceArrow 65, ElectricArrow 0, BombArrow_A 27 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x40, Animal_Insect_F x2, Item_Fruit_D x5, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_nab_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `4646e8728c817905...`), copie SHA-256 `4646e8728c8179051b1943416e4dba72d829fdfc139b72fbfe6017d185aaafc7`.
  Carte MainFieldDungeon/RemainsElectric [0.0, 71.9, 3.7], coeurs 42/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000, Weapon_Bow_033 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_014 2000, NormalArrow 159, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x12, Item_Mushroom_N x10, Item_Fruit_A x40, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## naboris-kohga-renfort

- Kohga, debut du combat (J1 13 coeurs + nourriture) (prepared, naboris, avant-boss), cree le 2026-12-20, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Aide : J1 avait 5 coeurs et aucune nourriture ; la boule de fer de Kohga en retire 3 par coup (3 morts). Seuls coeurs max/actuels et nourriture modifies ; PV de Kohga et drapeaux de quete inchanges.
- **J1** : source `build/eden/t_nab_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `db1ff439e6d45e55...`), copie SHA-256 `19a20b888a545ba902af1564a3288b0260486e3cb2c0f34cef17c95df3427035`.
  Carte MainField/B-6 [-3462.09, 440.72, 1321.82], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400 (equipe), Weapon_Bow_033 2000, NormalArrow 35, IceArrow 84 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x40, Animal_Insect_F x7, Item_Fruit_D x10, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : MaxHartValue: 20 -> 52.
  Changement : CurrentHart: 8 -> 52.
  Changement : objets ajoutes : Item_Fruit_D:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_nab_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `b1f8a0235cacfe43...`), copie SHA-256 `cbc1914de631e8a1736804f1e012462a9142e508e5977b686de55390b999f651`.
  Carte MainField/B-6 [-3482.0, 441.5, 1325.0], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000 (equipe), Weapon_Bow_033 2000, NormalArrow 60, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x12, Item_Mushroom_N x10, Item_Fruit_A x40, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : MaxHartValue: 20 -> 52.
  Changement : CurrentHart: 20 -> 52.
  Changement : objets ajoutes : Item_Fruit_D:10 Item_Fruit_A:20.

## naboris-kohga-renfort2

- Kohga, debut du combat (J1 13 coeurs, nourriture, arcs) (prepared, naboris, avant-boss), cree le 2026-12-20, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Aide : comme naboris-kohga-renfort, plus deux arcs et 99 fleches (les arcs de J1 se sont casses pendant les essais). PV de Kohga et drapeaux de quete inchanges.
- **J1** : source `build/checkpoints/naboris-kohga-renfort/j1/01007EF00011E000/coop/0` (SHA-256 `19a20b888a545ba9...`), copie SHA-256 `185caf51fb026f0f7af116d4cefa4b46aa47f2b73f43b23592c8e40cf2e2eb8f`.
  Carte MainField/B-6 [-3462.09, 440.72, 1321.82], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400, Weapon_Bow_033 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_014 2000, NormalArrow 134, IceArrow 84 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x40, Animal_Insect_F x7, Item_Fruit_D x10, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Bow_033:2000:e Weapon_Bow_014:2000 NormalArrow:99.
- **J2** : source `build/checkpoints/naboris-kohga-renfort/j2/01007EF00011E000/coop/0` (SHA-256 `cbc1914de631e8a1...`), copie SHA-256 `39dc6062b36b8a428ca350eebf92a5ad4a67e42232a7dc16de2db648a2649abd`.
  Carte MainField/B-6 [-3482.0, 441.5, 1325.0], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000, Weapon_Bow_033 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_014 2000, NormalArrow 159, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x12, Item_Mushroom_N x10, Item_Fruit_A x40, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Bow_033:2000:e Weapon_Bow_014:2000 NormalArrow:99.

## naboris-poste-de-guet

- Poste de guet : Riju attend pour l'assaut (casque remis) (relocated, naboris, avant-approche), cree le 2026-12-20, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes nab14 (J1 apres reception de la remise) et nab13 (J2 apres la remise). Seule la position change : palais -> poste de guet (B-8).
- **J1** : source `build/eden/t_nab_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `9e8353aab1dcfb2d...`), copie SHA-256 `af799ca3caedf04b073e01d56724238a37d56aabac6e0fcd30a498f7c61eacc9`.
  Carte MainField/B-8 [-3254.0, 124.0, 3284.0], coeurs 28/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Sword_018 1300, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400, Weapon_Bow_033 2000, Weapon_Bow_033 700 (equipe), Weapon_Bow_014 2000, NormalArrow 134, IceArrow 71 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x40, Animal_Insect_F x7, Item_Fruit_D x9, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-7 [-3857.9, 155.33, 2943.53] -> MainField/B-8 [-3254.0, 124.0, 3284.0].
- **J2** : source `build/eden/t_nab_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `b76eea2df880a05a...`), copie SHA-256 `c0ceb2fed6394c2a6bbabcd2f632bd37e86d0e2490f013ecf90ac0d78cc270aa`.
  Carte MainField/B-8 [-3256.0, 124.0, 3282.0], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000, Weapon_Bow_033 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_014 2000, NormalArrow 159, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x12, Item_Mushroom_N x10, Item_Fruit_A x40, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-7 [-3856.0, 157.0, 2942.0] -> MainField/B-8 [-3256.0, 124.0, 3282.0].

## naboris-retour-riju

- Devant Riju avec le casque (J1) et l'etape partagee (J2) (relocated, naboris, avant-quete), cree le 2026-12-20, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes nab11 (J1 apres le coffre) et nab12 (J2 apres reception de l'etape casque recupere). Seule la position change : trajet repaire Yiga -> palais gerudo saute.
- **J1** : source `build/eden/t_nab_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `f0a6b33e0f1abc27...`), copie SHA-256 `a8367e6a3cfb8bee51282ac76212fb8b69abb0f460f5e76947c4f575f2218157`.
  Carte MainField/B-7 [-3858.0, 157.0, 2944.0], coeurs 28/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Sword_018 1300, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400, Weapon_Bow_033 2000, Weapon_Bow_033 700 (equipe), Weapon_Bow_014 2000, NormalArrow 134, IceArrow 71 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x40, Animal_Insect_F x7, Item_Fruit_D x9, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-6 [-3452.1, 440.75, 1331.26] -> MainField/B-7 [-3858.0, 157.0, 2944.0].
- **J2** : source `build/eden/t_nab_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `60830e1fb3fb584e...`), copie SHA-256 `e82faac3eac3e6e83f4f6491d1744e8d888689cb8a6a941ab182e2588b79a9bf`.
  Carte MainField/B-7 [-3856.0, 157.0, 2942.0], coeurs 52/52 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000, Weapon_Bow_033 2000, Weapon_Bow_033 2000 (equipe), Weapon_Bow_014 2000, NormalArrow 159, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x12, Item_Mushroom_N x10, Item_Fruit_A x40, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-6 [-3482.0, 441.5, 1325.0] -> MainField/B-7 [-3856.0, 157.0, 2942.0].

## naboris-salle-kohga

- Naboris : salle du casque, repaire yiga (relocated, naboris, avant-quete), cree le 2026-12-19, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Apres l'audience de Riju jouee par chaque joueur (nab2) ; traversee du repaire yiga sautee (placement assiste)
- **J1** : source `build/eden/t_nab_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `4d2c742bb2e53d42...`), copie SHA-256 `6cbecc2f997d9f0a517b27519823911c36351b748b9d5fadb481251ea02e19f6`.
  Carte MainField/B-6 [-3480.0, 441.5, 1328.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400 (equipe), Weapon_Bow_033 2000, NormalArrow 35, IceArrow 84 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x20, Animal_Insect_F x7, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-7 [-3873.44, 156.3, 2951.93] -> MainField/B-6 [-3480.0, 441.5, 1328.0].
- **J2** : source `build/eden/t_nab_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `d331886d16cefa50...`), copie SHA-256 `b1f8a0235cacfe43a992dc12109067fb1deaca8226dc8f4563ee75b5eb19bc5b`.
  Carte MainField/B-6 [-3482.0, 441.5, 1325.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000 (equipe), Weapon_Bow_033 2000, NormalArrow 60, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x2, Item_Mushroom_N x10, Item_Fruit_A x20, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/B-7 [-3856.0, 157.0, 2942.0] -> MainField/B-6 [-3482.0, 441.5, 1325.0].

## naboris-tenue-gerudo

- Naboris : tenue gerudo, devant Riju (prepared, naboris, avant-quete), cree le 2026-12-19, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Tenue gerudo ajoutee (Vilia invisible sur le toit de Kara Kara en nab1) ; joueurs places dans la ville gerudo pres du palais de Riju
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `6d7cab9320792df9...`), copie SHA-256 `c3a9446f0415261368fc48bae8174548e0cf7e80b1f24bfb6d51a71742b39959`.
  Carte MainField/B-7 [-3858.0, 157.0, 2944.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500, Weapon_Lsword_054 6000, Weapon_Bow_014 1400, Weapon_Bow_033 400 (equipe), Weapon_Bow_033 2000, NormalArrow 35, IceArrow 84 (equipe), ElectricArrow 0, BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_N x3, Item_Fruit_A x20, Animal_Insect_F x7, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/G-2 [1589.77, 485.5, -2427.16] -> MainField/B-7 [-3858.0, 157.0, 2944.0].
  Changement : CurrentRupee: 0 -> 1000.
  Changement : objets ajoutes : Armor_053_Head:1:e Armor_053_Upper:1:e Armor_053_Lower:1:e.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `8b1bda294bb1658d...`), copie SHA-256 `4554dc5efae6c32742cc50b04d40620cedc594cef761686a34bce585cde0a5ae`.
  Carte MainField/B-7 [-3856.0, 157.0, 2942.0], coeurs 20/20 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 0, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 1000 (equipe), Weapon_Bow_033 2000, NormalArrow 60, IceArrow 90 (equipe), ElectricArrow 20, BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x2, Item_Mushroom_N x10, Item_Fruit_A x20, Animal_Insect_F x11, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : position MainField/G-2 [1589.82, 485.41, -2427.18] -> MainField/B-7 [-3856.0, 157.0, 2942.0].
  Changement : CurrentRupee: 0 -> 1000.
  Changement : objets ajoutes : Armor_053_Head:1:e Armor_053_Upper:1:e Armor_053_Lower:1:e.

## rudania-apres-bludo

- Cite goron, apres le dialogue de Bludo (Fire_Relic_Activated chez chacun) (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes manuelles rdn2 ; trajets assistes par teleportation planee depuis la mine du sud
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `73eee7f46104d87f...`), copie SHA-256 `73eee7f46104d87fe9d352b8b47d86f2a845fa1929a37117ba9de13b65122068`.
  Carte MainField/G-2 [1709.6, 496.8, -2450.54], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `9bd90ee1ba516da5...`), copie SHA-256 `9bd90ee1ba516da5a882e22094a1d376a76eef7b53a85d0dffb3187014a28162`.
  Carte MainField/G-2 [1710.1, 496.89, -2447.44], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.

## rudania-apres-daruk

- Après le souvenir de Daruk, vers le pont (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn3, équipement préparé et déplacement assisté. Après le retour à Bludo et le souvenir de Daruk, GoDeathMt. Retrouver Yunobo au pont.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `b0138a5577fb56f1...`), copie SHA-256 `b0138a5577fb56f1c8c07b795142da848ba50be06ba3c640e678b76c35f5cb11`.
  Carte MainField/G-2 [1705.16, 496.02, -2448.75], coeurs 2/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `287a0f64cb04ecdd...`), copie SHA-256 `287a0f64cb04ecdd3b7b5641e7ae261e541523e8e24166e7a33222340c5ec908`.
  Carte MainField/G-2 [1705.16, 496.02, -2448.75], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn5, deux Eden devant Bludo à la cité goron. Le dialogue GoDeathMt oriente les deux joueurs vers le pont d’Ordinn. ([preuve](evidence/2026-12-13_rudania-reprise-daruk_eden.jpg))

## rudania-apres-yunobo

- Mine du nord après la rencontre de Yunobo (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn2, trajets assistés, tenue ignifuge préparée. Chaque joueur a ouvert le hangar et rencontré Yunobo. Revenir auprès de Bludo.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `205c74c0693caa33...`), copie SHA-256 `205c74c0693caa33622e4020d9a775f889ea37ecff308f76b2a17ee60e8d6dd3`.
  Carte MainField/G-2 [1627.96, 560.46, -2937.97], coeurs 2/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `5722fb5da26c17be...`), copie SHA-256 `5722fb5da26c17bea42e6feab416a6898f43491900c0a925b7ae45df997f8e78`.
  Carte MainField/G-2 [1627.96, 560.46, -2937.97], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn2, rechargement des deux sauvegardes manuelles de 13 h 10 dans le hangar ouvert, après la rencontre de Yunobo. ([preuve](evidence/2026-12-13_rudania-yunobo_eden.jpg))

## rudania-canon1-j1

- Rudania : premier tir de canon reussi chez J1 (natural, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : J1 : drones 1 et 2 passes (abri sous l'arche, rocher pousse sur le drone 2), rochers ecartes a la bombe, canon 1 tourne de 45 deg (85 -> 130) puis tir : Battle1stAttack=1. J2 reste au pont abaisse (coop/0).
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `a63ba804ce6dd477...`), copie SHA-256 `a63ba804ce6dd477fda2b3a02490a16710b6d2d115e6d6d672d8ddb988eb2130`.
  Carte MainField/H-2 [2491.29, 667.15, -2283.68], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x7, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `66ab014081f2ff80...`), copie SHA-256 `66ab014081f2ff80dc3a372d8cb2ff5c77d6cc89fa297b5453270ce3df3554b0`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-canon2-j1

- Rudania, J1 après le deuxième tir sur Rudania (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7, équipement préparé et déplacements assistés. Moblin vaincu et deuxième tir avec Yunobo par les commandes du jeu. J2 reste au pont.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `464e67ec00a07159...`), copie SHA-256 `464e67ec00a07159d3858b2906b687bfe50147f22cdc92a6fcb4bda70b123b98`.
  Carte MainField/H-2 [2685.98, 725.89, -2370.13], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `66ab014081f2ff80...`), copie SHA-256 `66ab014081f2ff80dc3a372d8cb2ff5c77d6cc89fa297b5453270ce3df3554b0`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-canons-2-1

- Rudania, J1 au canon 2 et J2 au canon 1 (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7, J1 deux tirs et J2 un tir. Équipement préparé. Placements assistés sur corniches et canons. Tir et sauvegarde par commandes du jeu.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `464e67ec00a07159...`), copie SHA-256 `464e67ec00a07159d3858b2906b687bfe50147f22cdc92a6fcb4bda70b123b98`.
  Carte MainField/H-2 [2685.98, 725.89, -2370.13], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `c72e5b5b364f5f2b...`), copie SHA-256 `c72e5b5b364f5f2b9cdaf8f335921d44c4765a1f102326453d0ad6eb4255fc8d`.
  Carte MainField/H-2 [2491.29, 667.15, -2283.68], coeurs 13/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-corniche-j1

- J1 au premier canon après la quatrième sentinelle (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7, équipement préparé et déplacement assisté sur la corniche. J1 a détruit la quatrième sentinelle avec Polaris. J2 reste au pont. Au rechargement du point 3, J1 revient au canon 1. Les caisses reviennent et la sentinelle 74230c18 reste inactive. J2 non rechargé.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `c5f323e2223afd11...`), copie SHA-256 `c5f323e2223afd11d551448ac2306e77c63805ba244c1949a40011984f0a81ad`.
  Carte MainField/H-2 [2491.29, 667.15, -2283.68], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `66ab014081f2ff80...`), copie SHA-256 `66ab014081f2ff80dc3a372d8cb2ff5c77d6cc89fa297b5453270ce3df3554b0`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-depart

- Mine du sud, avant la quete de Yunobo (relocated, rudania, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes naturelles d'East Reservoir Lake (J1 07/12 09:46, J2 05/12 14:43) deplacees ; aucun drapeau ni objet modifie.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `28feb2a0487cdff4833b38116ce478f17b7bbcc47869955f25fe17e20c987881`.
  Carte MainField/G-3 [1652.0, 431.0, -1968.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2000 (equipe), ElectricArrow 1 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/G-3 [1652.0, 431.0, -1968.0].
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `d034d30bda7d4dd3fad9dcc5efe0f0b875fe96ae59b9972eeecdaa1b70d60a16`.
  Carte MainField/G-3 [1652.0, 431.0, -1968.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 20 (equipe). Soins : Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/G-3 [1652.0, 431.0, -1968.0].

## rudania-depart-ignifuge

- Mine du sud, avant la quete de Yunobo, inventaire de combat et armure ignifugee prepares (prepared, rudania, avant-quete), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Base comme rudania-depart. Armure ignifugee complete (Armor_011) et bouclier metallique (Weapon_Shield_003) equipes : le bouclier de bois et l'absence de protection faisaient bruler J2.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `d4cf272175ed4fccce6fcbc464cb5031c76e010743aa51b3418351c7bd838231`.
  Carte MainField/G-3 [1652.0, 431.0, -1968.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> MainField/G-3 [1652.0, 431.0, -1968.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Armor_011_Head:0:e Armor_011_Upper:0:e Armor_011_Lower:0:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/5` (SHA-256 `a2a31b7801f2a189...`), copie SHA-256 `93d5db0fbee9290a44ae13542a11d50f78dd2d16244aad2bcd08e0c772a5cb6d`.
  Carte MainField/G-3 [1652.0, 431.0, -1968.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3755.99, 640.8, -425.28] -> MainField/G-3 [1652.0, 431.0, -1968.0].
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_003:2300:e Armor_011_Head:0:e Armor_011_Upper:0:e Armor_011_Lower:0:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- Valide en jeu le 2026-12-07 : Eden duo : J1 et J2 chargent a la mine du Sud (1652; 430; -1968) en armure ignifugee, aucun feu, J2 garde 4 coeurs. Sans cette armure (ancien point retire), J2 brulait : docs/evidence/2026-12-07_checkpoint-rudania-sans-protection_j2-brule_eden.png. Horloges differentes entre instances (02:35 / 02:45). ([preuve](evidence/2026-12-07_checkpoint-rudania-depart-ignifuge_j2_eden.png))

## rudania-escorte-fleches

- Escorte de Yunobo, apres le pont (fleches explosives) (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : J1 : sauvegarde automatique apres traversee du pont, Demo346_4 et choix du sifflet (YunboStopGo=1). J2 : pont abaisse, traversee a faire. Ajout de 20 fleches explosives chacun pour abattre les sentinelles (degats de bombe x50, vie 1000). Deux Game Over de J1 sous le premier drone (crete a ~645, drone a 666,4, detection a 6 m).
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/4` (SHA-256 `7924f7ef5ba65c61...`), copie SHA-256 `168ffe1d3f0e85bd104dd4ae5dfbf956bd6af2bec12275624fa9728651a22cb2`.
  Carte MainField/H-2 [2246.3, 633.54, -2376.77], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x8, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : objets ajoutes : BombArrow:20.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `5fe0f20d1c8d1a80...`), copie SHA-256 `66ab014081f2ff80dc3a372d8cb2ff5c77d6cc89fa297b5453270ce3df3554b0`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
  Changement : objets ajoutes : BombArrow:20.

## rudania-moblins-vaincus

- Pont d’Ordinn, Moblins vaincus, Yunobo au canon (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn6, équipement préparé. Moblins vaincus par chacun (J1 en commun, J2 seul après Game Over et relève). GoDeathMt_EnemyDie à 1 chez les deux. Pont encore levé.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `d04847c993e1bd44...`), copie SHA-256 `d04847c993e1bd44a01f647ca5c38abed52140f572ee6fcd0e7bd8537989dac3`.
  Carte MainField/H-2 [2160.45, 636.18, -2303.53], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x8, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `c02cd1717a247437...`), copie SHA-256 `c02cd1717a247437f49da8d0023117b3c3b335f59586287cddcad621690feebe`.
  Carte MainField/H-2 [2138.28, 632.97, -2285.4], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn6 : victoire de chacun, sauvegardes manuelles des deux joueurs ([preuve](evidence/2026-12-13_rudania-moblins-pont_eden.jpg))

## rudania-patrouille-j2

- Rudania, J1 au canon 2 et J2 après le choix du sifflet (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7. Équipement préparé. J1 après deux tirs avec placements assistés. Sauvegarde J2 effectuée après la première patrouille, le jeu décide de la position de reprise.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `464e67ec00a07159...`), copie SHA-256 `464e67ec00a07159d3858b2906b687bfe50147f22cdc92a6fcb4bda70b123b98`.
  Carte MainField/H-2 [2685.98, 725.89, -2370.13], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `e70c3752a1881036...`), copie SHA-256 `e70c3752a18810367d9488c0a487cb885f73184e8bc879509661015a5ff2e2bf`.
  Carte MainField/H-2 [2246.3, 633.54, -2376.77], coeurs 13/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-pont-abaisse

- Pont d'Ordinn abaisse par chacun (canon de Yunobo) (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn6, equipement prepare (herite de rudania-moblins-vaincus). Chacun a tourne le canon (coup ZL+Y sur le levier, +45 deg), depose une bombe telecommandee dans l'ouverture arriere du canon (A, pas lancer) et l'a fait exploser : Demo346_3, Fire_Relic_Bridge et DeathBridgeONOFF a 1 chez les deux. Escorte et sentinelles a faire.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `ad310933ac27dece...`), copie SHA-256 `ad310933ac27deceec615bcc6bd835ea2bbe9cc257df1a4774306544a058df90`.
  Carte MainField/H-2 [2158.21, 634.5, -2297.89], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x8, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `5fe0f20d1c8d1a80...`), copie SHA-256 `5fe0f20d1c8d1a80b10d760696fca989dd42f3dcacb612cd9dee0268f83da423`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn6 : pont abaisse par chacun (Demo346_3, Fire_Relic_Bridge=1), sauvegardes manuelles des deux joueurs ; rechargement de ce point pas encore teste ([preuve](evidence/2026-12-13_rudania-pont-abaisse_eden.jpg))

## rudania-pont-yunobo

- Pont d’Ordinn après l’appel de Yunobo (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn5, équipement préparé, approche assistée depuis la cité. GoDeathMt_Enemy et talk121 chez chacun. Deux Moblins à combattre, pont encore levé.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `59b24f490ae808fa...`), copie SHA-256 `59b24f490ae808fa04293945bd4febca6b7d16fb4fb9d431a285ba8b1407e6c9`.
  Carte MainField/H-2 [2157.76, 632.1, -2322.24], coeurs 2/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `a8e6d6f783d20ce0...`), copie SHA-256 `a8e6d6f783d20ce0566453c28fa52e8eda14708ff52b56d36190219960291d57`.
  Carte MainField/H-2 [2160.19, 632.11, -2320.13], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn5, lecture du point 1 chez les deux joueurs. Deux rencontres communes rouvertes à 360 PV. Combat à faire. ([preuve](evidence/2026-12-13_rudania-pont_eden.jpg))

## rudania-retour-bludo

- Sortie de la mine avant le retour à Bludo (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn3, équipement préparé, déplacement assisté. Les sauvegardes automatiques prises en route replacent les joueurs à la sortie de la mine. Storage acquis, avant la récompense et le souvenir de Daruk.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `400f813e80fc5039...`), copie SHA-256 `400f813e80fc50397f83a47853aa9d83dfcf4dbe4103ad8d0feb971a89de7f02`.
  Carte MainField/G-2 [1628.21, 555.09, -2912.77], coeurs 2/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `6c448421194a942d...`), copie SHA-256 `6c448421194a942dc98e5d9175b22a9fc1d1c67028162d6edca17a74b58dd26d`.
  Carte MainField/G-2 [1628.21, 555.09, -2912.77], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn4, deux Eden. Les deux joueurs reprennent à la sortie de la mine, puis rejoignent Bludo par déplacement assisté. ([preuve](evidence/2026-12-13_rudania-banque-pnj_eden.jpg))

## rudania-sentinelle5-j1

- Rudania, J1 après la cinquième sentinelle (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7, équipement préparé et déplacement assisté sur la corniche. J1 a détruit la cinquième sentinelle avec Polaris. J2 reste au pont.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `a7eb45a2075b1cb5...`), copie SHA-256 `a7eb45a2075b1cb5e2de50bb95e5825b007e28eed962ff054cdea49bc1e6c4a4`.
  Carte MainField/H-2 [2491.29, 667.15, -2283.68], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 3200 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `66ab014081f2ff80...`), copie SHA-256 `66ab014081f2ff80dc3a372d8cb2ff5c77d6cc89fa297b5453270ce3df3554b0`.
  Carte MainField/H-2 [2143.77, 634.57, -2297.08], coeurs 9/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-sentinelle7-j1

- Rudania, J1 après les sentinelles 6 et 7 et J2 au canon 1 (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn7. Équipement préparé. J1 placé sur corniche, deux sentinelles désactivées à la bombe ronde. J2 au premier canon après rechargement. Persistance du passage J1 à vérifier.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `e561f63893d5638f...`), copie SHA-256 `e561f63893d5638f7e72251025bba85d6e3f811fb190b6af0a67447476930631`.
  Carte MainField/H-2 [2685.98, 725.89, -2370.13], coeurs 15/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2500 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 1900 (equipe), NormalArrow 60, ElectricArrow 0 (equipe), BombArrow_A 20, Weapon_Shield_003 2300, Weapon_Shield_003 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `c72e5b5b364f5f2b...`), copie SHA-256 `c72e5b5b364f5f2b9cdaf8f335921d44c4765a1f102326453d0ad6eb4255fc8d`.
  Carte MainField/H-2 [2491.29, 667.15, -2283.68], coeurs 13/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 2700 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow_A 20, Weapon_Shield_003 2200 (equipe). Soins : Item_Fruit_D x6, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1, Item_Cook_C_17 x1.

## rudania-sortie-hangar

- Yunobo reparti vers la cité goron (prepared, rudania, avant-approche), cree le 2026-12-13, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rdn2, trajets assistés, tenue ignifuge préparée. Chaque joueur a terminé le dialogue de Yunobo (Fire_Relic_Storage). Revenir auprès de Bludo.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `a54186e92a3a6ca0...`), copie SHA-256 `a54186e92a3a6ca003412f279066cd7febc59a1f3053e3ad48efcaeaaa40295b`.
  Carte MainField/G-2 [1628.21, 555.09, -2912.77], coeurs 2/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), Weapon_Shield_003 2300, Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `78f3a37016e9850a...`), copie SHA-256 `78f3a37016e9850a80f7aa421b8517de6c64f9d0de30dc566770265f7ff0d749`.
  Carte MainField/G-2 [1628.21, 555.09, -2912.77], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-13 : rdn2, les deux sauvegardes rechargées replacent les joueurs dehors, étape Storage validée. ([preuve](evidence/2026-12-13_rudania-sortie_eden.jpg))

## ruta-apres-gardien-j1

- Ruta : deux terminaux, Gardien vaincu dans la sauvegarde de J1 (prepared, ruta, avant-mecanisme), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copies intactes de deux points equipes de ruta_equipe_c1. Inventaire de depart prepare, victoire de J1 obtenue a la manette. Les deux reprises sont a l entree, avec trois terminaux restants. Drapeau du Gardien 304e22a6 a 1 chez J1 et 0 chez J2. Le Gardien chez J2 doit etre verifie apres redemarrage du relais. La grille de la grande roue reste a jouer.
- **J1** : source `build/eden/t_ruta_equipe_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `4a3a098f7fcbaf3f...`), copie SHA-256 `4a3a098f7fcbaf3f33f7afad2ba2e73d04d7fe46496ae7654c7b5063ea156a4f`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 10/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 2000 (equipe), NormalArrow 30, ElectricArrow 1 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_ruta_equipe_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `d4393a8eae6ada89...`), copie SHA-256 `d4393a8eae6ada895b885a2bd01738d0733d00d8a100b818ab906c81bc970f3f`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-09 : Charge sur deux profils Eden. Le profil de J1 a rejoint la salle au pied des roues depuis la rampe ouest. Grille et troisieme terminal a valider. ([preuve](evidence/2026-12-09_ruta-reprise-grille_eden.log))

## ruta-avant-ombre

- Ruta, cinq terminaux et unité centrale prête (prepared, ruta, avant-boss), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw2. Suite préparée de ruta-trompe-terminal4. Approche assistée. Tir sur l’œil et trois tours de manivelle avec Polaris par J1. Trompe à −92,5° et A sur le dernier terminal par J2. Chaque partie possède les cinq terminaux, accès ouvert, aucun pouvoir et aucune libération.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `981cb9a1d5ea702e...`), copie SHA-256 `981cb9a1d5ea702e7c96b390abfc2e9549ceab33a3195f27627125705d775f3f`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 12/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 1900 (equipe), NormalArrow 30, ElectricArrow 0 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `b26c80841335f19b...`), copie SHA-256 `b26c80841335f19b637475c02c54592f3b87264f6648837fcfcb985177d87b74`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Les révisions 18 et 13 sont rechargées, chaque carte affiche uniquement la nouvelle cible de l’unité centrale. ([preuve](evidence/2026-12-12_ruta-cinq-terminaux_eden.log))

## ruta-cartes-individuelles

- Ruta, deux cartes téléchargées séparément (prepared, ruta, interieur), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrm3. Deux copies du point réparé de J1, identités distinctes. Placement assisté devant le socle, deux DownloadApp natifs. Cinq terminaux restants.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `074bbaa5028bc8b0...`), copie SHA-256 `074bbaa5028bc8b06ccb7190dee9a74961811cf45f313af4e43afcfa728f9767`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2500 (equipe), ElectricArrow 5 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `d7b7c01f46354c90...`), copie SHA-256 `d7b7c01f46354c901f2857ffc2b2f5c0e8b911b7729b06a90f747e40f41924c1`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Bow_014 2500 (equipe), ElectricArrow 5 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Les deux points sources rechargés sous Eden affichent leur carte 3D. Déplacement assisté jusqu’au socle. ([preuve](evidence/2026-12-12_ruta-cartes-individuelles_eden.log))

## ruta-interieur-debut

- Ruta, entree de la creature, aucun terminal active (natural, ruta, interieur), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Sauvegardes naturelles prises a l'entree de Ruta (J1 06/12 12:00, J2 05/12 18:49), 5 terminaux restants, 4 coeurs pleins.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `1c72db2c14b98073...`), copie SHA-256 `1c72db2c14b980730ddd458af020a1da75b27804dbe321ba38e1afabbe50fc86`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2500 (equipe), ElectricArrow 5 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `14256c9ac650b11e...`), copie SHA-256 `14256c9ac650b11ee8362eea5194c3328c4a7b0b364ad9a572db6a7c10d03e99`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 16/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 20 (equipe). Soins : Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-07 : Eden duo : les deux joueurs chargent sur le socle d'entree de Ruta (48; 6; 3-6), J2 voit J1, Link repond aux commandes. Attention : A sur le socle = Quitter. ([preuve](evidence/2026-12-07_checkpoint-ruta-interieur-debut_j2-voit-j1_eden.png))

## ruta-liberee-mipha

- Ruta libérée à deux, cinq cœurs et Prière de Mipha au domaine Zora (prepared, ruta, apres-liberation), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Suite de ruta-ombre-arc sur rrw4. Équipement de test et placement assisté en début de combat. Chacun a vaincu son boss, pris un cœur et confirmé son unité centrale. Les cinématiques ont été jouées. Sauvegardes manuelles au domaine, position, PV et progression laissés au jeu.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `b8ec61329ec3be76...`), copie SHA-256 `b8ec61329ec3be76ccb77c2d9c32330bf66fed193ac44daf7a0cea137c658d7b`.
  Carte MainField/I-4 [3283.87, 244.86, -430.41], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 3700 (equipe), Weapon_Bow_014 1900, Weapon_Bow_032 4000 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 35 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `ef9cce5f1f18c6d6...`), copie SHA-256 `ef9cce5f1f18c6d68fcc4e145841b50db009eed41be28ce734cc6d1edb5f76c9`.
  Carte MainField/I-4 [3283.87, 244.86, -430.41], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 3700 (equipe), Weapon_Bow_001 2000, Weapon_Bow_032 3800 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 33 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Deux Eden. Rechargement des révisions 22 et 17 au domaine Zora, cinq cœurs et un exemplaire équipé de la Prière de Mipha chez chacun. ([preuve](evidence/2026-12-12_ruta-liberee-mipha_eden.log))

## ruta-ombre-arc

- Ruta, début du combat avec arc multiple et carquois corrigé (prepared, ruta, avant-boss), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copies des sauvegardes automatiques de ruta-ombre-debut. Même équipement de combat que ruta-ombre-equipe avec le nom natif BombArrow_A. Seuls les champs de la sacoche changent.
- **J1** : source `build/checkpoints/ruta-ombre-debut/j1/01007EF00011E000/coop/0` (SHA-256 `17feb299a2b50e9c...`), copie SHA-256 `66598dd0f134fff3f0b9b8bbdd816ae0d8006cc713fef03bae18b2907ef4e698`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 12/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 4100 (equipe), Weapon_Bow_014 1900, Weapon_Bow_032 4500 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 40 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Bow_032:4500:e BombArrow_A:40:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e.
- **J2** : source `build/checkpoints/ruta-ombre-debut/j2/01007EF00011E000/coop/0` (SHA-256 `a3d894b21772f7b0...`), copie SHA-256 `3c3ade63535a5e050ab6fb27f1711f89ab1606aa9c52e7983b4e20e308b866ff`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 4100 (equipe), Weapon_Bow_001 2000, Weapon_Bow_032 4500 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 40 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Bow_032:4500:e BombArrow_A:40:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e.
- Valide en jeu le 2026-12-12 : Les deux jeux chargent le point, affichent 40 flèches équipées et reprennent le combat à 800 PV sur rrw4. Victoire et deux réceptacles individuels. ([preuve](evidence/2026-12-12_ruta-ombre-vaincue_eden.log))

## ruta-ombre-debut

- Ruta, sauvegardes automatiques du combat de l’Ombre d’eau (prepared, ruta, avant-boss), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw2. Suite préparée de ruta-avant-ombre. Appui simultané sur les deux unités centrales et lancement natif de la première tentative à 800 PV. Points automatiques écrits avant les premiers coups. Aucun PV ni drapeau modifié par le pilote.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `17feb299a2b50e9c...`), copie SHA-256 `17feb299a2b50e9ca1287f98e239575a4fe3d25d9a7e76499fd1aa56cc7fd722`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 12/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 1900 (equipe), NormalArrow 30 (equipe), ElectricArrow 0, Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `a3d894b21772f7b0...`), copie SHA-256 `a3d894b21772f7b0c7c5a4b7a2dc9df3fcef9a6d26351799122fd48c4eaeb96c`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Continuer sur les deux Eden recharge les révisions 19 et 14. Les joueurs reviennent à l'entrée. Le retour dans l'arène ouvre une nouvelle tentative à 800 PV chacun. Montée des eaux commune vérifiée à la septième tentative. ([preuve](evidence/2026-12-12_ruta-ombre-deux-phases_eden.log))

## ruta-ombre-equipe

- Ruta, début du combat avec armure et arc multiple (prepared, ruta, avant-boss), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Copies des points automatiques de ruta-ombre-debut. Ajouts dans la sacoche pour éprouver la deuxième phase. Aucune modification de vie, de position ni de progression.
- **J1** : source `build/checkpoints/ruta-ombre-debut/j1/01007EF00011E000/coop/0` (SHA-256 `17feb299a2b50e9c...`), copie SHA-256 `13f1b7d514b739e2c32893f345ccef2bf450a6f048216a6b46f901d7346bb63f`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 12/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 4100 (equipe), Weapon_Bow_014 1900, Weapon_Bow_032 4500 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow 40 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Bow_032:4500:e BombArrow:40:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e.
- **J2** : source `build/checkpoints/ruta-ombre-debut/j2/01007EF00011E000/coop/0` (SHA-256 `a3d894b21772f7b0...`), copie SHA-256 `a61d803cb007cad5a8a76ec462bf4f91ebe1b8cd7e37f4d76507bd32197edc25`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 4100 (equipe), Weapon_Bow_001 2000, Weapon_Bow_032 4500 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow 40 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Bow_032:4500:e BombArrow:40:e Armor_106_Head:0:e Armor_106_Upper:0:e Armor_106_Lower:0:e.

## ruta-ombre-vaincue

- Ruta, Ombre vaincue et deux réceptacles individuels (prepared, ruta, interieur), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw4. Reprise équipée de ruta-ombre-arc, rapprochement assisté. Les deux combats se terminent par des tirs et la séquence Die dans chaque partie. J1 puis J2 prennent le réceptacle avant la libération. Aucune vie ni progression modifiée par le pilote.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `648facc045e9c840...`), copie SHA-256 `648facc045e9c840d12227217bc496372f6c671c91f071c71df0cfff8cec4079`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 3700 (equipe), Weapon_Bow_014 1900, Weapon_Bow_032 4000 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 35 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `a27d67847b8592ce...`), copie SHA-256 `a27d67847b8592ce0b3bfe8a2e02396c0a214dd83a4da2a262e4ddf0ae2ae707`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 3700 (equipe), Weapon_Bow_001 2000, Weapon_Bow_032 3800 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 33 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.

## ruta-plateforme-ouest-j1

- Ruta : deux terminaux, J1 soigne 4/4 coeurs (reprise a l'entree) (prepared, ruta, avant-mecanisme), cree le 2026-12-10, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Derive de ruta-apres-gardien-j1. J1 a marche jusqu'a la plateforme ouest (-16.62, 30.00, -12.94) aux commandes du jeu, mange six pommes, sauvegarde manuelle. Le jeu reprend une sauvegarde de Creature divine a l'entree : verifie le 2026-12-10 par un chargement en jeu, J1 en (47.72, 6.00, 6.30). Seul gain : 4/4 coeurs. J2 a l'entree. Aucun drapeau ni position modifies.
- **J1** : source `build/eden/t_lib_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `fc36e4be718080f6...`), copie SHA-256 `fc36e4be718080f630ede3b88b758f212adeffdd11bfb1674e974e1cc425586f`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 2000 (equipe), NormalArrow 30, ElectricArrow 1 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x22, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_lib_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `d4393a8eae6ada89...`), copie SHA-256 `d4393a8eae6ada895b885a2bd01738d0733d00d8a100b818ab906c81bc970f3f`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.

## ruta-roi-automatique

- Retour auprès de Dorefah, même module et sélection automatique des scènes (prepared, ruta, apres-liberation), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw16. Les deux joueurs repartent de ruta-liberee-mipha, placements assistés, puis marchent vers la cour. Sélection automatique du scénario, répliques et ouverture des coffres par le jeu. Armure et équipement de test. Étapes 2 et 4 de J2 toujours absentes.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `5ce1d98d0263acb6...`), copie SHA-256 `5ce1d98d0263acb6596d950c0304928d0297c13a0c94aec91672fca8f95bf8a0`.
  Carte MainField/I-4 [3333.17, 270.16, -541.83], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 3700 (equipe), Weapon_Spear_050 7000, Weapon_Bow_014 1900, Weapon_Bow_032 4000 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 35 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `ae06904f41f9f7c5...`), copie SHA-256 `ae06904f41f9f7c5b7871555e32f57e12510a30fd0e198a1e7adc21735495138`.
  Carte MainField/I-4 [3333.17, 270.16, -541.83], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 3700 (equipe), Weapon_Spear_050 7000, Weapon_Bow_001 2000, Weapon_Bow_032 3800 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 33 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : rrw16. Rechargement des sauvegardes manuelles 24 et 19, un trident dans chaque inventaire, retour automatique au scénario original chez les deux. ([preuve](evidence/2026-12-12_ruta-sidon-automatique_eden.jpg))

## ruta-roi-deux

- Retour auprès de Dorefah et trident de Mipha chez les deux joueurs (prepared, ruta, apres-liberation), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw5 puis rrw11. Équipement de test, marche depuis les escaliers après placement assisté. Scène d’origine chez J1. Variante locale de Sidon chez J2, sans écriture de progression. Chaque joueur a ouvert son coffre.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `e8e482957b7126da...`), copie SHA-256 `e8e482957b7126da22c1982ed21bfb3ccec6f0f6ff6835b971079e9943196275`.
  Carte MainField/I-4 [3333.16, 270.16, -541.84], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 3700 (equipe), Weapon_Spear_050 7000, Weapon_Bow_014 1900, Weapon_Bow_032 4000 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 35 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `cbe2094f7e684bb0...`), copie SHA-256 `cbe2094f7e684bb01897d4e39b40e343a645ec0a8decd96b41c49cc8e9c3f34a`.
  Carte MainField/I-4 [3333.17, 270.16, -541.83], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 3700 (equipe), Weapon_Spear_050 7000, Weapon_Bow_001 2000, Weapon_Bow_032 3800 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 33 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : rrw12. Retour au palais et trident dans les deux inventaires, jeu rechargé sans variante de scène. ([preuve](evidence/2026-12-12_ruta-retour-dorefah_eden.jpg))

## ruta-roi-j1

- Retour de J1 auprès de Dorefah, quête et lance acquises (prepared, ruta, apres-liberation), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw5. Copie des points manuels de la même campagne équipée. J1 a achevé la scène avec le jeu d’origine. J2 a uniquement libéré Ruta. Son retour reste à tester avec les prérequis locaux manquants.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `e8e482957b7126da...`), copie SHA-256 `e8e482957b7126da22c1982ed21bfb3ccec6f0f6ff6835b971079e9943196275`.
  Carte MainField/I-4 [3333.16, 270.16, -541.84], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100, Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Sword_018 3700 (equipe), Weapon_Spear_050 7000, Weapon_Bow_014 1900, Weapon_Bow_032 4000 (equipe), NormalArrow 30, ElectricArrow 0, BombArrow_A 35 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/1` (SHA-256 `ef9cce5f1f18c6d6...`), copie SHA-256 `ef9cce5f1f18c6d68fcc4e145841b50db009eed41be28ce734cc6d1edb5f76c9`.
  Carte MainField/I-4 [3283.87, 244.86, -430.41], coeurs 20/20 quarts, terminaux restants {'Water': 0, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Sword_018 3700 (equipe), Weapon_Bow_001 2000, Weapon_Bow_032 3800 (equipe), NormalArrow 30, ElectricArrow 20, BombArrow_A 33 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.

## ruta-roue-terminal3

- Ruta, troisième terminal de la grande roue activé (prepared, ruta, avant-mecanisme), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw2. Suite de ruta-apres-gardien-j1. Placement assisté au moyeu, trompe à −125°, Cinétis de J1 sur la boule, entrée et A Examiner sur le terminal. J2 reçoit le troisième terminal. Deux restants dans les deux points manuels.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `373fa4081dbf3cce...`), copie SHA-256 `373fa4081dbf3cce406c6cc3a885e7bd4f940be7acda40ca05405dff72de1cfd`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 10/16 quarts, terminaux restants {'Water': 2, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 2000 (equipe), NormalArrow 30, ElectricArrow 1 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `3e7f1af5f1ccdc54...`), copie SHA-256 `3e7f1af5f1ccdc54743909b2790410e66f6d8aa42ef7b180cdffc4cee8aff037`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 2, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Révisions 15 et 10 rechargées depuis le menu Système sur deux Eden. Les deux cartes montrent les deux terminaux restants. ([preuve](evidence/2026-12-12_ruta-troisieme-terminal_eden.log))

## ruta-t2-equipe

- Ruta, deux terminaux, inventaire de combat prepare (prepared, ruta, avant-mecanisme), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Meme progression que ruta-t2-naturel ; armes, arcs, fleches, bouclier et soins ajoutes.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `382281804fc7f81b...`), copie SHA-256 `61dc1466dbd4827987477f0295f89f8033a0e4248cb5d2e8b47615b873938ba3`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 4/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_014 2000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 1 (equipe), BombArrow 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `6a4e7c76d22ab822...`), copie SHA-256 `be589110f45f91319bdfe8cdcba4a3fc0203b8c3c249f3f537840f2eb39a091b`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_018 4100 (equipe), Weapon_Lsword_054 6000, Weapon_Bow_033 2000 (equipe), NormalArrow 60, ElectricArrow 20 (equipe), BombArrow 20, Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_D x10, Item_Mushroom_N x10, Item_Fruit_A x20, Item_Cook_C_17 x1.
  Changement : objets ajoutes : Weapon_Sword_018:4100:e Weapon_Lsword_054:6000 Weapon_Bow_033:2000:e NormalArrow:60 BombArrow:20 Weapon_Shield_002:2000:e Item_Fruit_D:10 Item_Mushroom_N:10 Item_Fruit_A:20.

## ruta-t2-naturel

- Ruta, deux terminaux actives, avant la grande roue (natural, ruta, avant-mecanisme), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : Points coop naturels des 06/12 21:11 et 21:12. Reprise a l'entree de Ruta ; torche seulement.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `382281804fc7f81b...`), copie SHA-256 `382281804fc7f81b7489fb227bcd4e7a5589fc8e477f81b9907a289547ff7321`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 4/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2000 (equipe), ElectricArrow 1 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `6a4e7c76d22ab822...`), copie SHA-256 `6a4e7c76d22ab822cb96e55d3947e5df1ca28ebb31abc4fe6f496bf3419265e0`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 16/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 20 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.

## ruta-trompe-terminal4

- Ruta, quatre terminaux dont le bout de la trompe (prepared, ruta, avant-mecanisme), cree le 2026-12-12, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : rrw2. Suite préparée de ruta-roue-terminal3. J2 choisit le cran −125°. J1 rejoint le bout de la trompe par placement assisté, puis active le terminal par A. Seul le terminal des flammes reste à faire.
- **J1** : source `build/eden/t_rr12_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `449744f246e7f3e9...`), copie SHA-256 `449744f246e7f3e919b00cdcf45fdca3349084f481c72aacf7e156cb0d41319b`.
  Carte MainFieldDungeon/RemainsWater [47.72, 6.05, 6.3], coeurs 12/16 quarts, terminaux restants {'Water': 1, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700, Weapon_Sword_003 2100 (equipe), Weapon_Spear_027 2000, Weapon_Sword_013 1700, Weapon_Bow_014 2000 (equipe), NormalArrow 30, ElectricArrow 1 (equipe), Weapon_Shield_002 1900 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x28, Item_Cook_C_17 x1.
- **J2** : source `build/eden/t_rr12_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/0` (SHA-256 `b84a7b7feab2d292...`), copie SHA-256 `b84a7b7feab2d292928a14b2bbd555a2395de816601b987726ae67b767f20d3d`.
  Carte MainFieldDungeon/RemainsWater [48.0, 6.3, 3.0], coeurs 14/16 quarts, terminaux restants {'Water': 1, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800, Weapon_Sword_027 2700 (equipe), Weapon_Sword_003 2500, Weapon_Spear_027 2000, Weapon_Bow_001 2000 (equipe), NormalArrow 30, ElectricArrow 20 (equipe), Weapon_Shield_002 2000 (equipe). Soins : Item_Mushroom_J x1, Item_Fruit_A x30, Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-12 : Révisions 17 et 11 rechargées depuis le menu Système sur deux Eden. ([preuve](evidence/2026-12-12_ruta-quatrieme-terminal_eden.log))

## sanctuaire-shoda-sah

- Sanctuaire Shoda Sah (Dungeon061), J2 naturel, J1 amene sur l'ascenseur d'entree (relocated, sanctuaire, interieur), cree le 2026-12-07, BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee).
- Conditions : J2 : sauvegarde naturelle dans Shoda Sah (04/12 20:06). J1 : sauvegarde naturelle d'East Reservoir Lake (07/12 09:46) placee sur l'ascenseur d'entree (meme position que la sauvegarde de J2) ; aucun drapeau ni objet modifie.
- **J1** : source `build/eden/t_ruta_roue_reprise_1/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/2` (SHA-256 `f8c13c5ea6079836...`), copie SHA-256 `da326ce2f4e179cc547234de948ce955cff3ae1ebbaf01e6c31a6e5188e57099`.
  Carte CDungeon/Dungeon061 [0.0, 16.0, 26.0], coeurs 12/16 quarts, terminaux restants {'Water': 3, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), Weapon_Bow_014 2000 (equipe), ElectricArrow 1 (equipe), Weapon_Shield_003 2300 (equipe). Soins : Item_Mushroom_J x1, Item_Cook_C_17 x1.
  Changement : position MainField/I-4 [3549.26, 317.38, -393.43] -> CDungeon/Dungeon061 [0.0, 16.0, 26.0].
- **J2** : source `build/eden/t_ruta_roue_reprise_2/user/nand/user/save/0000000000000000/0902CF08B0B0D70FDC610FD481C9B6CB/01007EF00011E000/coop/3` (SHA-256 `242e1b5bc1cb17fe...`), copie SHA-256 `242e1b5bc1cb17fe709b559026d31ac731fadfed0a5c896061aef445461a9cb1`.
  Carte CDungeon/Dungeon061 [0.0, 16.0, 26.0], coeurs 12/16 quarts, terminaux restants {'Water': 5, 'Wind': 5, 'Fire': 5, 'Electric': 5}.
  Equipement : Weapon_Sword_043 800 (equipe), ElectricArrow 1 (equipe). Soins : Item_Cook_C_17 x1.
- Valide en jeu le 2026-12-07 : Eden duo : les deux joueurs chargent sur l'ascenseur de Shoda Sah, descendent (y 16 -> 6) et se rejoignent dans la salle d'entree ; J2 voit J1. Enigme non tentee. ([preuve](evidence/2026-12-07_checkpoint-sanctuaire-shoda-sah_j2-voit-j1_eden.png))
