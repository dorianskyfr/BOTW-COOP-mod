# Vah Ruta à deux joueurs : procédure de validation manuelle

Cette procédure sert quand le pilote automatique ne réussit pas un passage. Un humain joue les deux instances, ou une instance chacun en LAN. Le mod reste observé par ses journaux. Elle ne force aucun drapeau, aucune vie et aucun terminal.

## Contrôle de la grille après correction

À −150°, placer les deux joueurs près du moyeu et viser la partie de la boule qui dépasse du treillis. Sur le banc, `python tools/puzzle_aim.py NOM 1 --seconds 65 --stasis --top` déclenche le gel quand la boule devient verte entre 145 et 140° sur la rotation décroissante. L'autre jeu enregistre simultanément les mesures avec `python tools/puzzle_aim.py NOM 2 --seconds 65`. Inverser les rôles puis recharger le point du gardien depuis les deux menus. Une cible verte sans immobilisation ne valide pas l'étape.

Sur les deux Eden du dernier essai, le passage reste ouvert environ dix secondes dans les deux sens et se referme à la fin de Cinétis. La minuterie ne se réactive pas au rechargement. L'entrée du capteur est partagée. La boule poursuit son trajet chez le partenaire. Le franchissement validé reste celui à −125° décrit ci-dessous. [Mesures comparées](evidence/2026-12-12_ruta-grille-cinetis_eden.log) · [Captures](evidence/2026-12-12_ruta-grille-cinetis_eden.jpg)

## Parcours reproduit sur deux Eden le 12 décembre 2026

La session `rrw2` part de deux profils jetables préparés avec `ruta-apres-gardien-j1`. Les téléportations de développement rapprochent Link des énigmes. Les gestes de jeu déclenchent eux-mêmes les activations. Le parcours à pied depuis l'entrée reste à vérifier.

1. Rejoindre la passerelle côté est du moyeu. Après `tp 4 47 7`, le sol fixe est à y = 45,33. Le terminal est droit au sommet de sa trajectoire. Le point bas le présente à l'envers.
2. Depuis le cran supérieur, J2 exécute `python tools/drive.py rrw2 to 2 , trunk down 2` et vérifie −125°. La rotation s'inverse. Les deux jeux ont retrouvé la même phase. À 30 images/s un tour prend environ 40 s.
3. J1 sélectionne Cinétis avec la croix, puis vise avec L. Lorsque la boule verte atteint la butée en (0 / 43,3 / 10), bloquer la boule. Sur le banc, Link se trouvait en (3,20 / 45,46 / 8,16). Revenir vers z = 6, puis avancer vers −X à travers la grille. Le sol de la cabine entraîne Link. Attendre « A Examiner ». Valider le message de la tablette puis celui de Mipha.
4. Pour reproduire la manœuvre sur le banc de développement, laisser la fenêtre de J1 visible en 1280 × 810. Utiliser une capture du libellé « A Examiner » du même jeu, même langue et cadrage. La commande `python tools/puzzle_aim.py rrw2 1 --seconds 60 --stasis --approach --reference build/runs/rrm3_j1_socle.png` reprend la visée, le déplacement et la reconnaissance d'image de l'essai. Elle ne sélectionne pas la rune et ne modifie aucun drapeau.
5. Le troisième terminal est confirmé par `Demo044_0 / Access03`, le drapeau `ba2edb7f` et le compteur à deux restants chez chacun. Au cran supérieur −150°, une fermeture de J2 a écourté la fenêtre de J1 malgré Cinétis. Ce défaut a aussi été observé derrière Link après son entrée réussie à −125°. [Relevé et limites](evidence/2026-12-12_ruta-troisieme-terminal_eden.log) · [Captures](evidence/2026-12-12_ruta-troisieme-terminal_eden.jpg)
6. Après rechargement au cran bas, J2 fait `trunk up 7`. Le socle de la trompe monte de (0 / 9,70 / 209,26) à (0 / 150,33 / 93,94). J1 perd son appui en chemin. Au cran −125° stabilisé, le placement de test `tp 0 154 92` donne accès à la plateforme. Avancer de 0,7 m vers +Z puis ZL et A. L'événement `Access01` active `41ac752f`. Il reste un terminal sur les deux cartes après rechargement. [Relevé](evidence/2026-12-12_ruta-quatrieme-terminal_eden.log) · [Captures](evidence/2026-12-12_ruta-quatrieme-terminal_eden.jpg)

7. Recharger `ruta-trompe-terminal4`. Depuis le niveau inférieur de la salle des flammes, viser l'œil au plafond vers (0 / 87,18 / 79,5). Le tir de J1 supprime l'œil chez les deux. À l'étage supérieur, saisir avec Polaris la poignée en (0 / 80,48 / 86,5) et faire trois tours. Observer les deux volets ouverts, puis relâcher avec B. J2 choisit le cinquième cran depuis le bas, soit −92,5°. Les deux jeux montrent l'eau qui éteint les flammes.
8. Descendre sur le côté du socle, le contourner à x = −2,2, puis regarder vers +Z depuis (0 / 68,05 / 71,44). A par J2 lance `Access02`. Vérifier `1cc64a4e` chez J1 et le compteur à zéro dans les deux points manuels. Les cartes ne doivent plus indiquer que l'unité centrale. Reprise `ruta-avant-ombre`. [Journal](evidence/2026-12-12_ruta-cinq-terminaux_eden.log) · [Captures](evidence/2026-12-12_ruta-cinq-terminaux_eden.jpg)
9. À l'unité centrale (0 / 3 / −59,5), attendre « A Examiner » dans chaque fenêtre puis valider chez les deux joueurs. Chacun doit lancer `ClearRemainsWater`. Après une défaite, « Continuer » charge `ruta-ombre-debut` à l'entrée. Revenir près du centre de l'arène vers z = −35 relance le combat à 800 PV.
10. Lors de l'essai 7, les joueurs ont mangé les pommes de leur inventaire puis combattu au contact après rapprochement assisté. Les deux jeux lancent `Demo712_3` à 384 PV et finissent la transition à 358 PV. Vérifier séparément les dégâts, la position du boss et les récompenses. [Journal](evidence/2026-12-12_ruta-ombre-deux-phases_eden.log) · [Captures](evidence/2026-12-12_ruta-ombre-deux-phases_eden.jpg)

11. Pour isoler le combat avec l'équipement du banc, utiliser le couple `ruta-ombre-arc` dérivé des sauvegardes automatiques. Vérifier les 40 flèches sélectionnées dans chaque menu. Après la montée des eaux, nager vers la plateforme en (12 / 6 / −30). Les tirs de chaque joueur comptent. Le coup fatal distant laisse 1 PV. Chaque partie doit accepter `Demo712_3 / Die`. J1 et J2 peuvent alors prendre séparément le réceptacle en (0 / 2,3 / −47,5). Vérifier que le premier ramassage laisse l'invite disponible chez le partenaire. [Combat et points](evidence/2026-12-12_ruta-ombre-vaincue_eden.log) · [Captures](evidence/2026-12-12_ruta-ombre-vaincue_eden.jpg)

12. Après avoir pris le réceptacle, rejoindre le socle en marchant vers −Z. À z = −58,4, chaque joueur confirme la libération dans sa fenêtre en choisissant la réponse du haut. Laisser jouer les cinématiques. Au domaine Zora, sauvegarder puis recharger chaque partie et contrôler la sacoche. Le point `ruta-liberee-mipha` contient les deux sauvegardes. Contrôle en lecture seule avec `python tools/beast_progress.py ruta --after-clear J1/game_data.sav J2/game_data.sav`. [Journal](evidence/2026-12-12_ruta-liberee-mipha_eden.log) · [Captures](evidence/2026-12-12_ruta-liberee-mipha_eden.jpg)

### Suivi de la manivelle par le pilote

Avec le module de développement et la télémétrie locale, saisir la poignée avec Polaris à l'étape 7. Puis lancer `python tools/puzzle_aim.py rrw2 1 --crank --seconds 25` en remplaçant le nom de session et le numéro du joueur. Le stick droit suit la rotation observée du pivot. Le pilote s'arrête si le partenaire prend la main, si la poignée n'avance plus, si la visite change ou si le suivi s'interrompt. Après confirmation des deux volets, relâcher avec B. Vérifier visuellement l'extinction des flammes avant la descente. La commande ne valide aucun terminal.

Les étapes précédentes sont archivées ci-dessous pour les repères et les essais à la main. Le pilote attend désormais la ligne finale de l'angle envoyée par le jeu.

## Premiers essais du pilote (branche `main`)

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

## Procédure manuelle à comparer avec le parcours assisté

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
