# Matrice de validation

[Rotations différées](evidence/2026-12-13_rotation-commandes.log) · contrôle statique et compilations uniquement. Aucun critère de parcours supplémentaire.

État du 13 décembre 2026. La référence « avant » est reconstruite à partir des preuves de `1f7152a` (duo) et `ea3b28f` (multijoueur). La matrice de ces commits ne donnait pas de pourcentages. La colonne « actuel » mesure la part des critères démontrés, pas le temps de développement écoulé. La variation est en points. Aucun crédit pour un commit, une tentative infructueuse ou une victoire forcée. Les critères sont propres à chaque ligne. Les additionner donnerait un total trompeur.

## Lecture des preuves

- **I** indique du code implémenté, **C** un module compilé et **A** un test automatique réussi. Un contrôle C++ par compilation vérifie les assertions statiques.
- **S** indique un partenaire simulé. **E2** et **E3** indiquent deux ou trois jeux réels sur le même PC. **E2 + S** désigne deux jeux et un ou plusieurs partenaires simulés. Les déplacements et équipements préparés sont signalés dans les relevés.
- **M** indique des actions à la manette sans commande de test pendant le passage. Le point de départ peut être préparé. **L** et **V** demandent un essai LAN ou VPN par le mainteneur. **—** signifie qu'aucune validation de ce niveau n'est disponible.
- La colonne « branche 4 » précise le plus grand essai utile. **Aucun scénario n'est validé avec quatre parties réelles.** Une quatrième instance Eden dépasserait la mémoire disponible. Les preuves propres à cette branche se trouvent dans [ses journaux](https://github.com/dorianskyfr/BOTW-COOP-mod/tree/feature/multiplayer-4/docs/evidence).

Les essais en jeu ont été réalisés sur Eden 0.2.1, jeu 1.9.0. Ryujinx 1.3.3 doit encore atteindre un monde jouable. Aucun scénario n’a reçu les niveaux L ou V. Les essais entre plusieurs PC sont réservés au mainteneur.

## Contrôles de régression

| Branche | Tests Python | Essais du relais | Contrôles C++ | Portée |
| --- | ---: | ---: | ---: | --- |
| `main`, protocole 7 | 196 | 300 | 11 | Banc local du 13 décembre (libération de Medoh, report de la libération reçue dans la Créature) |
| `feature/multiplayer-4`, protocole 8 | 160 | 356 | 15 | Référence initiale de la branche |

## Aventure principale

Chaque Créature a dix critères à 10 points. Pour Ruta, ils sont détaillés dans le tableau. Pour les trois autres, on compte la quête initiale, le partenaire de l'approche, la bataille extérieure, les deux cartes, les mécanismes en situation, les cinq terminaux, les deux phases et derniers coups du Fléau, le don et la libération, les deux rechargements, puis le parcours continu sans assistance. Un essai isolé de rotation figure à part. Les autres lignes annoncent leurs critères en clair, de même poids.

| Fonction | Avant | Actuel | Δ | Duo | Branche 4 | Dernière preuve | Critères acquis | Reste et blocage |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| Ruta | 10 % | 80 % (8/10) | +70 | E2 assisté | — | [Cinq terminaux](evidence/2026-12-12_ruta-cinq-terminaux_eden.log) · [Ombre](evidence/2026-12-12_ruta-ombre-vaincue_eden.log) · [Reprise](evidence/2026-12-12_ruta-liberee-mipha_eden.log) | Deux premiers socles, [cartes individuelles](evidence/2026-12-12_ruta-cartes-individuelles_eden.log), troisième, quatrième, cinquième, deux phases avec dernier coup par joueur, don et libération, deux rechargements | Approche sans aide de santé et parcours continu sans placement assisté. Écart de position du boss en phase 2. |
| Retour chez Dorefah | 0 % | 83 % (5/6) | +83 | E2 assisté | — | [Choix et reprise](evidence/2026-12-12_ruta-sidon-automatique_eden.log) | Scène J1, scène J2, deux coffres, reprise sans variante, sélection automatique | Enchaîner dès la libération sans chargement intermédiaire. |
| Medoh | 0 % | 80 % (8/10) | +80 | E2 assisté | — | [Libération, Rafale, rechargement](evidence/2026-12-13_medoh-liberation-rafale-rechargement_eden.log) · [Cinq terminaux](evidence/2026-12-13_medoh-cinq-terminaux_eden.log) · [Carte, inclinaison](evidence/2026-12-13_medoh-carte-inclinaison-terminaux_eden.log) | [Kaneli et Saki](evidence/2026-12-12_medoh-kaneli-saki_eden.log), Teba et vol, quatre canons chacun, deux cartes individuelles, cinq terminaux partagés, Windblight (800 PV, dégâts partagés, dernier coup par joueur), don et libération individuels avec la Rafale, deux rechargements | L'inclinaison partagée n'a pas encore servi à résoudre une salle. Parcours continu sans placement assisté ni équipement préparé. Les phases du Fléau n'ont pas été relevées une à une. Rafale absente chez J2 avant rechargement, une fois, cause inconnue. |
| Rudania | 0 % | 0 % (0/10) | 0 | E2 assisté | — | [Mine du nord](evidence/2026-12-13_rudania-yunobo_eden.log) | Bludo, ouverture individuelle du hangar, présentation de Yunobo et rechargement. Le [second dialogue avec Yunobo](evidence/2026-12-13_rudania-sortie_eden.log) valide Storage dans les deux sauvegardes. [Huit TLINE et fermeture dans chaque sens](evidence/2026-12-13_rudania-dialogue_eden.log), panneau spectateur à contrôler. [Trois répliques reçues par joueur pendant deux conversations locales](evidence/2026-12-13_rudania-banque-pnj_eden.log). [Récompense de Bludo et souvenir de Daruk](evidence/2026-12-13_rudania-bludo_eden.log). [Reprise au pont et deux rencontres rouvertes](evidence/2026-12-13_rudania-pont_eden.log). [Moblins du pont vaincus par chacun](evidence/2026-12-13_rudania-moblins-pont_eden.log). [Pont abaissé par chacun au canon de Yunobo](evidence/2026-12-13_rudania-pont-abaisse_eden.log), placements assistés. [Premier tir de canon sur Rudania, J1 seul](evidence/2026-12-13_rudania-canon1-j1_eden.log), escorte pilotée sans téléportation. Ensuite J1 seul, placements assistés, [sentinelles 4 et 5 inactives après rechargement](evidence/2026-12-13_rudania-sentinelle5_eden.log). [Moblin vaincu, deuxième tir et reprise de J1](evidence/2026-12-13_rudania-canon2-j1_eden.log). [Patrouille de J2](evidence/2026-12-13_rudania-patrouille-j2_eden.log), puis [premier tir de J2 et rechargement](evidence/2026-12-13_rudania-canon1-j2_eden.log), avec placements assistés. [Deux sentinelles après le canon 2 de J1](evidence/2026-12-13_rudania-sentinelles67_eden.log) encore inactives après reprise. [Trois patrouilles détruites par lâcher de caisse](evidence/2026-12-16_rudania-patrouilles-canon3_eden.log) (tp de J1). [Moblins, troisième tir et entrée de J1 dans Rudania](evidence/2026-12-16_rudania-canon3-entree_eden.log) : `Fire_Relic_Battle3rdAttack = 1` dans la sauvegarde, sans tp sur ce segment. | Bataille extérieure faite par J1 seul (3/3), J2 à 1/3 : le critère reste non acquis en duo. Tirs 2 et 3 de J2, puis intérieur (carte, 5 terminaux), Fireblight et libération. |
| Naboris | 0 % | 0 % (0/10) | 0 | Point préparé | — | [Relais](CHECKPOINTS.md#naboris-depart-equipe) | Aucune étape de quête démontrée par le point préparé | Riju, approche, circuits, intérieur et libération. |
| Fléaux des Créatures | 0 % | 25 % (1/4) | +25 | E2 | — | [Eau](evidence/2026-12-12_ruta-ombre-vaincue_eden.log) | Une victoire par Créature. Eau confirmée | Vent, Feu, Foudre sans intervention sur les PV. |
| Fléaux du château | 75 % | 75 % (3/4) | 0 | M sur points préparés | — | [Phase des piliers](evidence/2026-12-07_fleau-foudre_degats-melee_eden.log) | Une victoire par Fléau. Vent, Eau, Feu confirmés | Foudre à 1 000 PV, saisir le pilier avec Polaris et conclure. |
| Ganon | 80 % | 80 % (4/5) | 0 | E2, M sur point préparé | — | [Victoire](evidence/2026-12-08_ganon14-victoire_eden.log) | Dégâts communs, transition, derniers coups, passage en plaine | Enchaîner à deux après les Fléaux restants sans point préparé. |
| Bête du Fléau | 40 % | 40 % (2/5) | 0 | E2 partiel | — | [Tir réel](evidence/2026-12-09_bete-oeil09-tir-reel_eden.log) · [Production](evidence/2026-12-09_bete-rencontre-production_eden.log) | Arrivée avec arc de lumière, tir réel sur œil identifié | Yeux et PV cohérents en production, changement de phase, derniers tirs individuels. |
| Épilogue | 0 % | 0 % (0/5) | 0 | — | — | [Limites des anciens essais](FIN_DU_JEU.md) | Aucun critère sans intervention sur les PV | Scellement, dialogue, générique, deux étoiles avec GameClear, deux rechargements. |

## Réseau et sauvegardes

| Fonction | Avant | Actuel | Δ | Duo | Branche 4 | Dernière preuve | Critères acquis | Reste et blocage |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| Reconnaissance des profils après coupure | 20 % | 20 % (1/5) | 0 | E2 reconnexion | E3, échec d1 | [d1][d1] | Reconnexion TCP automatique | Numéros stables après arrêt, refus des doublons, permutations avec journal et sans journal, attribution vérifiée sur trois jeux. |
| Butin partagé | 40 % | 40 % (2/5) | 0 | Branche 4 seulement | E3 | [Ramassage][ram] · [d1][d1] | Copie partagée, une seule attribution simultanée dans les sauvegardes | Sac plein, objets identiques avec bonus ou usure distincts, coupure et reprise intercartes. Cinq minerais disparus dans d1. Conserver `loot_share=0` en secours. |
| Pilotage hors relais | 0 % | 67 % (2/3) | +67 | A, E2 | A | [Essai hors relais](evidence/2026-12-12_eden-commandes-locales-hors-relais.log) | Outil indépendant du relais, menus contrôlés pendant la coupure | Conserver un vrai ramassage après redémarrage. |
| Échanges ciblés | 60 % | 60 % (3/5) | 0 | A, E2 | E3 + S | [Échanges][echange] | Journal SQLite et TXU, dons entre partenaires secondaires, affichage du donneur | Offres croisées et refus simultanés, conservation après coupure ou restauration pour toutes les catégories. |
| Notifications | 67 % | 67 % (2/3) | 0 | A, E2 | E3 + S | [Bandeau][bandeau] | Nom du donneur et découpe des textes longs | Vérifier le chevauchement de trois offres et le choix du destinataire. |
| Règles de progression | 50 % | 75 % (3/4) | +25 | A, E2 | A | [Cartes de Ruta](evidence/2026-12-12_ruta-cartes-individuelles_eden.log) | Audit des 811 drapeaux, régressions automatiques, deux téléchargements personnels après audit | Vérifier les trois autres cartes avec les mêmes protections. |
| Sauvegardes isolées | 75 % | 75 % (3/4) | 0 | E2 | E3 | [RC5](evidence/2026-12-09_rc5-archive-local.log) · [Duo rechargé](evidence/2026-12-12_ruta-sidon-automatique_eden.log) | Racine coop distincte, profils séparés, rechargement | Restauration ancienne et coupure aux limites du commit avec plusieurs offres. |
| Choix du nombre de joueurs | 50 % | 50 % (2/4) | 0 | E2 | A, E3 + S | [Présence][mp] | Sélecteur 2/3/4, trois jeux et un partenaire simulé | Installation alpha et retour arrière, validation quatre jeux par le mainteneur. |

## Combat et physique

| Fonction | Avant | Actuel | Δ | Duo | Branche 4 | Dernière preuve | Critères acquis | Reste et blocage |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| Partenaires visibles | 75 % | 75 % (3/4) | 0 | E2 | E3 + S | [Duo](../README.md) · [Équipement][armures] | Déplacement, animations, équipement par partenaire | Quatre jeux réels et regroupement après séparation. |
| Ennemis et autorité | 60 % | 60 % (3/5) | 0 | E2 | E3, S pour la migration | [Combat][combat] · [Migration][bail] | Vie, source unique des animations, migration avec simulation | Plusieurs ennemis avec coups superposés, départ du propriétaire réel sans dégât doublé. |
| Réanimation | 50 % | 50 % (2/4) | 0 | E2 | E3 et S | [Sauvetage][sauvetage] | Duo, trois jeux | Deux sauveteurs concurrents, indicateurs chez les trois partenaires. |
| Projectiles et éléments | 25 % | 25 % (1/4) | 0 | E2 partiel | — | [Flèches à deux](evidence/2026-12-08_ganon-degats-coop_eden.log) | Dégâts de tirs observés à deux | Trajectoires et impacts distants, états élémentaires, tirs concurrents à plusieurs. |
| Mécanismes des Créatures | 100 % | 100 % (4/4) | 0 | E2 | — | [Commandes des quatre Créatures](../README.md) · [Trompe](evidence/2026-12-12_ruta-trompe-drive_eden.log) | Une commande propagée par Créature | Ce périmètre couvre uniquement rotation ou inclinaison. Reste la concurrence à plusieurs. |
| Cryonis et hydraulique | 50 % | 50 % (2/4) | 0 | E2 | E2 avant correction, S après | [Roue](evidence/2026-12-06_ruta-phase-hydraulique_eden.log) · [Casse][cryonis] | Arrêt et reprise de la roue, casse des deux côtés sur le banc duo | Casse par un vrai partenaire sur le dernier module à quatre, essai après reconnexion. |
| Grille de Ruta sous Cinétis | 25 % | 100 % (4/4) | +75 | E2 assisté | — | [Passage](evidence/2026-12-12_ruta-troisieme-terminal_eden.log) · [Maintien et reprise](evidence/2026-12-12_ruta-grille-cinetis_eden.log) | Signal transmis, passage et activation à −125°, maintien dans les deux sens à −150°, fermeture sans rejeu après rechargement | Hors de ce scénario, la sphère distante se déplace encore. Passage à −150° à essayer. |
| Polaris | 0 % | 33 % (1/3) | +33 | E2 | — | [Volets de Ruta](evidence/2026-12-12_ruta-cinq-terminaux_eden.log) | Manivelle et extinction des flammes | Piliers de la Foudre, prise concurrente. |
| Sanctuaires | 25 % | 25 % (1/4) | 0 | E2 partiel | — | [Audit des 120](AUDIT_SANCTUAIRES.md) | Familles recensées | Couvrir les familles en duo, les actions simultanées et les reprises. Circuits, gyroscope, torches, plaques, plateformes et minuteries prioritaires. |
| Pouvoirs des Prodiges | 0 % | 25 % (1/4) | +25 | E2 pour le don | — | [Mipha](evidence/2026-12-12_ruta-liberee-mipha_eden.log) | Un don obtenu en jeu et rechargé sur quatre | Trois autres dons. Vérifier séparément les déclenchements et les effets distants. |
| Montures | 0 % | 0 % (0/3) | 0 | — | — | [Périmètre](../ROADMAP.md) | Aucun scénario complet retenu | Déplacement monté, changement de cavalier, reprise après séparation. |

## Immersion et préparation des versions

| Fonction | Avant | Actuel | Δ | Duo | Branche 4 | Dernière preuve | Critères acquis | Reste et blocage |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| Audio distant | 20 % | 20 % (1/5) | 0 | E2, résultat négatif | — | [WASAPI](AUDIT_AUDIO.md) | Capteur horodaté et témoin de saut local | Événement distant identifié, émetteur par joueur, atténuation selon la distance, absence de doublons. Les variations de volume sont insuffisantes. |
| Dialogue spectateur | 40 % | 40 % (2/5) | 0 | A, E2 | — | [Défilement](evidence/2026-12-09_dialogue-defilement_eden.log) · [Deux conversations](evidence/2026-12-12_medoh-kaneli-saki_eden.log) | Annonce et texte localisé, défilement dans le panneau Windows | Sous-pages et variables, choix avec contrôle de l'initiateur, trois spectateurs indépendants avec reprise. |
| Cinématiques | 20 % | 20 % (1/5) | 0 | A, E2 partiel | — | [Paravoile](evidence/2026-12-04_paravoile-et-cinematiques_eden.log) · [Scène individuelle](evidence/2026-12-12_ruta-sidon-automatique_eden.log) | Diffusion de scènes autorisées | Préparation et démarrage commun, synchronisation temporelle, vote et reprise, interruption indépendante à plusieurs. |
| HUD et invitations | 40 % | 40 % (2/5) | 0 | E2 | S | [Panneau](HUD_PARTENAIRE.md) · [Trois partenaires][hud] | Panneau Windows, trois pseudonymes simulés | Noms et marqueurs individuels intégrés, pings, sélection et invitation ciblées. |
| Chat existant | — | — | — | En attente | En attente | Consigne du mainteneur | Emplacement à confirmer | Aucune nouvelle recherche ni seconde implémentation. |
| RC6 en duo | 20 % | 20 % (1/5) | 0 | RC5 en E2 | Hors cible | [Contrôle de la RC5](evidence/2026-12-09_rc5-archive-local.log) | Base installée et retour arrière RC5 | Parcours principal, Ryujinx jusqu'au monde jouable, endurance dynamique, archive RC6 contrôlée. |
| Alpha 1.1 | 20 % | 20 % (1/5) | 0 | Branche 4 en E2 | E3 + S | [Banc à plusieurs][echange] | Sélecteur et banc 3 + 1 | Identités et économie durables, production stable, installation et retour arrière, validation par quatre joueurs. |
| Stabilité GPU | 25 % | 25 % (1/4) | 0 | E2 | E3 | [Arrêts comparés][gpu] | Essais comparables consignés | Cause des anciens arrêts, endurance Eden, comparaison Ryujinx. Les essais sans arrêt ne suffisent pas. |

La fraction donne le nombre de critères acquis sur le périmètre de la ligne. Quand un critère comporte plusieurs conditions, toutes doivent être démontrées. Les pourcentages sont arrondis au point le plus proche. Les épreuves additionnelles et les DLC restent différés. Aucune publication stable n’est engagée.

[d1]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-12_mp4-coupure-relais-ramassage_eden.log
[ram]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-12_mp4-ramassage-simultane_eden.log
[echange]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-12_mp4-butin-echange-quatre_eden.log
[bandeau]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-12_mp4-offre-donneur-bandeau_eden.log
[mp]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-trois-instances-reelles_eden.log
[armures]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-armures-partenaires-simules_eden.log
[combat]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-combat-reel-deux-instances_eden.log
[bail]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-ennemi-source-unique_eden.log
[sauvetage]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-sauvetage-quatre-joueurs_eden.log
[cryonis]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-cryonis-unmapped-corrige_eden.log
[hud]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-10_mp4-panneau-trois-partenaires_eden.log
[gpu]: https://github.com/dorianskyfr/BOTW-COOP-mod/blob/7973693735ee5ec93a7f0ec35d58efb1bf4d8876/docs/evidence/2026-12-12_mp4-butin-arrets-comparatif_eden.log
