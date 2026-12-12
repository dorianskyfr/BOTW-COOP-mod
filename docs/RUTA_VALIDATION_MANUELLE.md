# Vah Ruta à deux joueurs : procédure de validation manuelle

Cette procédure sert quand le pilote automatique ne réussit pas un passage. Un humain joue les deux instances, ou une instance chacun en LAN. Le mod reste observé par ses journaux. Elle ne force aucun drapeau, aucune vie et aucun terminal.

## Ce qui est déjà vérifié par le pilote (branche `main`)

- Terminaux 1 et 2 activés en jeu, à deux (voir `NOTES.md`, section Ruta).
- La trompe se règle depuis la carte d’un joueur. L’angle est appliqué chez l’autre, y compris après un rechargement.
- La grille du terminal de la grande roue (`DgnObj_ShutterFence_B_03`) s’ouvre naturellement environ 44 s par tour quand la trompe est au cran du haut. L’ouverture (`SWAI 7c8019ae 1`) est transmise une fois à l’autre joueur, sans écho.
- La grande roue fait un tour en environ 92 s d’horloge murale (Eden, environ 13 images/s). Le terminal tourne à environ 3 m du moyeu (0 ; 42,5 ; 6,5) ; son point bas est vers (0,5 ; 39,5 ; 6,3).

## Route du troisième terminal d’après les guides publics (2026-12-10)

Les extraits de recherche des guides s’accordent sur trois points. Ils contredisent la piste du « troisième cran » notée plus tôt :

1. Trompe au **cran du haut** : l’eau tombe sur la grande roue, qui tourne.
2. La boule orange descend vers le logement au centre de la roue. La grille s’ouvre tant qu’elle y est. Juste avant qu’elle ne reparte du centre, **Cinétis (Stasis) sur la boule** la retient.
3. Entrer **aussitôt** sur le terminal, avant la fin du gel : la grille se referme quand la boule repart.

Le texte complet des guides n’a pas pu être lu automatiquement. Il reste donc à identifier sur place la position de Link au pied du moyeu : passerelle, rebord ou plateforme proches de y ≈ 39 à 40.

Relevés du 2026-12-12 (essai `tr1`, placements de J1 **assistés** par la commande d’essai `tp`) :
- Le treillis de la grande roue s’escalade. Lâché au-dessus du moyeu, Link s’y accroche vers (3,2 ; 32,8 ; 13,4) et la roue l’entraîne vers le haut. [Capture](evidence/2026-12-12_ruta-treillis-roue_eden.png)
- Il n’y a pas de palier à l’est en (9,2 ; 38,5 ; 13) : Link tombe à l’étage y ≈ 12. Au sud, un sol existe vers (0 ; 36,8 ; −9,6), près d’une zone de Malice en (1,4 ; 41,5 ; −9). J1 y a perdu la vie.
- Posé sur le boîtier du terminal pendant l’ouverture de la grille, à 2,5 m de `e725babb`, Link est entraîné par la roue. A n’active rien. Le terminal doit être pris de face, par le côté de la grille (x ≈ 2), pendant les 5 s de `SwitchTimeLimited` ou le gel de Cinétis.
- Ce passage relève du pilotage. Rien dans les journaux n’indique un défaut du module. La validation à la main suit la procédure ci-dessous.

Commande pilotée de la trompe (2026-12-12, vérifiée en jeu) : `python tools/drive.py <session> to 2 , trunk top`. Elle fait MOINS, HAUT ×9, A, puis B, et attend que l’angle soit stable dans le journal du jeu. Mesures : cran du haut à −150°, J1 reçoit « angle rejoint … −150,00 ». `trunk down 2` donne le troisième cran (−125°, relevé ruta20).

## Procédure (deux joueurs, branche `main`, RC5 ou module de développement)

1. Lancer la session par le launcher, avec le même relais. Charger le point `ruta-apres-gardien-j1` (ou une sauvegarde personnelle dans Ruta).
2. J2 met la trompe au cran du haut depuis sa carte (MOINS, HAUT jusqu’en butée, A, B). J1 doit voir la grande roue tourner. Journal : « angle rejoint ».
3. J1 monte à l’étage 30 par l’ouest (trajet de `NOTES.md`, « Reprise précise »), puis cherche l’accès au moyeu de la grande roue. Piste : escalader le treillis de la roue.
4. Observer le cycle de la boule. Lancer Cinétis dessus quand elle touche le logement central ; la grille s’ouvre (`SWAI 7c8019ae 1` dans le relais).
5. Entrer et activer le terminal. Contrôles :
   - le relais journalise le drapeau du terminal une seule fois ;
   - l’autre joueur voit le compteur de terminaux passer à 3/5 ;
   - aucune lecture `Unmapped` dans `build/eden/<dossier>/user/log/eden_log.txt`.
6. Terminaux 4 et 5 : même méthode d’observation. Le joueur qui manipule la trompe annonce son cran, et l’autre vérifie l’angle reçu.
7. Après le 5e terminal : unité de contrôle principale, Fléau de l’Eau, Grâce de Mipha, libération. À la fin, sauvegarder et recharger chez les deux joueurs, puis vérifier le compteur, la Grâce et l’absence de divergence dans le journal des transferts.

## Ce qu’il faut rapporter

- Pour chaque étape : l’heure, le joueur, le cran de la trompe, la ligne du relais et une capture.
- Si un terminal s’active chez un seul joueur, ou si la grille ne s’ouvre que chez l’un : noter l’heure exacte. Les journaux des deux Eden et du relais permettent ensuite de séparer un défaut du mod d’une erreur de manœuvre.
- Distinguer : réussite du pilote, réussite manuelle, défaut du mod.
