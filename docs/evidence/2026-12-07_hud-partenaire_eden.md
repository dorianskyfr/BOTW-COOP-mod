# Panneau partenaire et reprise de Ruta sous Eden

Essai du 7 décembre 2026 avec BOTW 1.9.0, deux instances locales d’Eden 0.2.1 et deux profils coop isolés. Le module de développement reçoit les commandes de manette par le pilote. La vie, la progression et les positions de sauvegarde sont celles du jeu. Les deux parties chargent le point 2 à trois terminaux restants.

## Ce qui apparaît dans la partie

- J2 voit son partenaire Farore à 11 m à l’ouest. J1 mange un Champi silencio dans son inventaire et passe de 4 à 6 quarts de cœur. Le panneau de J2 suit le changement de `1 / 4` à `1,5 / 4`. La mini-carte, l’horloge et la commande « Leave » restent visibles. [Capture](2026-12-07_hud-partenaire-j2_eden.png)
- Le Gardien touche J1 près de `(-24,30 ; 30,03 ; -34,01)`. À 08:59:07, le relais annonce que J2 relève J1 à 84 m. Le module de J1 enregistre `vie 0 -> 12 quarts`. Le panneau de J2 affiche « Réanimé » en même temps que le bandeau de sauvetage. La capture précède l’annonce suivante des cœurs. [Capture](2026-12-07_hud-reanimation-j2_eden.png)
- J2 ouvre son inventaire. Le panneau disparaît et revient à la fermeture de l’inventaire. [Capture dans l’inventaire](2026-12-07_hud-inventaire-j2_eden.png)
- Lorsque J1 quitte Eden, J2 voit « Hors ligne ». Après la relance et le chargement du point coop, J1 voit Nayru « En ligne », à 3 m au nord, avec 4 cœurs sur 4. Le port de J1 avait aussi reçu `HUD1 2 16 16 11 2 0` à 2 Hz avant l’approche du Gardien. [Déconnexion chez J2](2026-12-07_hud-deconnexion-j2_eden.png) · [Panneau chez J1 après reconnexion](2026-12-07_hud-partenaire-j1_eden.jpg)

## Progression dans Ruta

Lors d’un essai précédent, J2 emprunte le passage ouest par `(-30 ; 30 ; -34)`. Le relais voit une attaque du Gardien et un sauvetage à 12 m par J1. Le coup suivant provoque un Game Over chez J2. Après la relance pour le panneau, J1 atteint le seuil de la salle et tente l’approche à son tour. J2 le relève à 84 m. La tentative de sauvetage suivante est refusée par le délai de réanimation, puis le jeu de J1 affiche Game Over. Les deux points coop gardent leur empreinte de départ, `Counter_TerminalWater=3`, `15da6f8c=1` et `ba2edb7f=0`. L’ouverture de la grille, l’activation du troisième terminal et l’Ombre d’eau restent à jouer.

## Vérifications du code

- 251 essais du relais, 44 du journal, 26 des règles de partage, 17 des pilotes et 3 vérifications C++ réussis. Un test du relais attend désormais les poses fraîches des deux joueurs avant de vérifier les PV ennemis.
- Builds de développement, de production et du lanceur compilés. Le rendu ci-dessus a été observé avec le module de développement. Le lancement automatique du panneau par une RC installée, son cycle pendant les cinématiques et le rendu sous Ryujinx restent à valider.
- Après recompilation du module de développement et du lanceur, les deux instances rechargent les mêmes points. Chez J2, le panneau est visible en jeu, masqué sur la carte de Ruta, puis visible à la fermeture de la carte.
- SHA-256 du module de développement `34029c22824235df373e94ad14cd0b6b3d83dd6fdff5acc2473eb41f05758700`.
- SHA-256 du module de production `65d273ccb044987eddd117a47e1d11e4b2fab35faaa04485ccf86b8e67b0fc9`.
