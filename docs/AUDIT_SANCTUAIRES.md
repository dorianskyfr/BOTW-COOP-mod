# Audit des 120 sanctuaires de base

Le relevé couvre les cartes `Dungeon000` à `Dungeon119` de BOTW Switch 1.9.0. Le script produit une ligne par sanctuaire et donne les noms des acteurs candidats dans chacune des cinq familles. Les listes se recoupent. Elles servent à choisir les scénarios d’essai, car certains acteurs repérés servent aussi de décor, de source ou d’obstacle.

```powershell
build/venv/Scripts/python.exe tools/audit_shrines.py build/romfs-1.9.0
```

## Inventaire et preuves

| Famille | Sanctuaires repérés | Implémentation et essais Eden consignés |
| --- | --- | --- |
| Circuits électriques | **7** · 003, 010, 030, 032, 060, 063, 064 | La position de la boule électrique suit le partenaire dans le 010 lors d’un déplacement assisté. Il reste à observer l’activation du réceptacle et de sa porte dans les deux jeux. [Journal](evidence/2026-11-24_boule-electrique_eb1.log) |
| Hydraulique | **9** · 003, 005, 016, 023, 026, 028, 029, 030, 038 | Dans le 026, la grille se lève et redescend dans les deux sens via la minuterie de la roue. La boule a été placée avec l’outil d’essai. Les pompes et le trajet de la boule avec les commandes du jeu restent à essayer. [Journal](evidence/2026-11-27_roue026_eden.log) |
| Gyroscope | **6** · 013, 015, 030, 039, 040, 048 | Les plateaux du 015 et les deux clubs du 013 ont reçu les rotations assistées. L’entrée tardive a repris la dernière rotation et le déplacement de Link sur un plateau a été observé. Le capteur natif, le marteau et la prise simultanée restent à tester. [Plateau](evidence/2026-11-24_gyro_gy1-gy2.log) · [Clubs](evidence/2026-11-25_gyro-putter-sanctuaire-013_putter2511.log) |
| Plateformes mobiles | **28** · 001, 003, 004, 006, 008, 010, 013, 017, 020, 025, 028, 030, 032, 034, 037, 041, 044, 046, 047, 051, 053, 056, 059, 061, 062, 064, 066, 069 | Le mod réplique certains contrôles et laisse le jeu animer les plateformes liées. Dans le 061 la minuterie autonome se synchronise. Dans le 036, hors de la liste de préfixes des plateformes, le bloc lié à un cristal monte et descend après des frappes natives. Les plateformes autonomes, leur phase après rechargement et le transport simultané des deux Link restent à vérifier. [Cristaux et minuteries](evidence/2026-11-27_cristal-et-minuteries_swai.log) |
| Torches et réactions élémentaires | **11** · 000, 002, 016, 018, 026, 028, 030, 040, 043, 051, 058 | Les journaux du 016 et du 028 montrent l’allumage et l’extinction, avec déclenchements assistés. Le 016 a aussi servi à vérifier le rattrapage d’une torche déjà allumée. La grille des cinq flammes, la combustion du lierre et le rétablissement après rechargement demandent leurs propres essais. [Torches](evidence/2026-11-25_torches-bleues-et-extinction_torchebleue2511.log) · [Arrivée tardive](evidence/2026-11-24_torche-arrivee-tardive_tc6.log) |

## Scénarios transversaux

- **Interactions simultanées.** Dans le 004, l’appui de Link est transmis dès le premier relevé. Dans le 008, les contrôles du jeu ont ouvert les grilles aux deux canons. Vérifier deux actions opposées sans pause entre les envois, puis le passage des deux Link avant la fermeture. [Interrupteur](evidence/2026-11-25_interrupteur-premier-releve_swloadfirst2511.log) · [Canons](evidence/2026-11-28_canon008_eden.log)
- **Rechargement et arrivée tardive.** La restauration est prouvée pour le cristal du 036, les rotations du 011, du 016 et du 035, ainsi que la bascule assistée du 027. Le 035 couvre aussi la récompense après reconnexion au relais. Répéter avec l’émetteur absent, en inversant les joueurs, puis après un redémarrage du relais pour distinguer l’état retenu en jeu de celui réellement sauvegardé. [Monya Toma](evidence/2026-11-28_monya-toma_eden.log) · [Rucco Maag](evidence/2026-11-28_rucco-maag_eden.log) · [Akh Va’quot](evidence/2026-11-28_akh-vaquot-demi-tour_eden.log) · [Rota Ooh](evidence/2026-11-28_rota-ooh_eden.log) · [Relais](evidence/2026-11-28_reconnexion-relais_eden.log)

Pour chaque nouvel essai, relever la commande utilisée, le résultat chez chaque joueur et l’état après rechargement. Le contrôle final d’un sanctuaire comprend l’entrée, les mécanismes nécessaires, le moine, l’emblème et le retour. Voir le [journal d’avancement](../PROGRESS.md) pour les parcours du Plateau déjà rejoués.
