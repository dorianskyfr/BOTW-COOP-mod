# Roadmap de BOTW Coop

L’objectif est de rendre **toute l’histoire principale jouable à deux**, du Plateau du Prélude au combat final. Le mod partage la progression et les récompenses. Chaque joueur conserve son inventaire, son équipement et sa santé.

La version **1.0** vise le parcours principal complet à deux. Sa validation finale inclut les essais du mainteneur sur deux PC physiques. Les essais de développement se font avec deux instances locales. Les versions déjà disponibles sont indiquées dans les [Releases](https://github.com/dorianskyfr/BOTW-COOP-mod/releases).

Suivez les jalons et les validations en jeu sur le [tableau Trello public](https://trello.com/b/AAx38QaO/botw-coop-roadmap).

## Déjà vérifié

- **Jouer ensemble à deux** · Link du partenaire visible et animé, équipement affiché, ennemis et progression partagés dans les scénarios testés.
- **Exploration et sanctuaires** · voyages, récompenses, interrupteurs au sol, cristaux, torches et plusieurs mécanismes vérifiés à deux. L’état de certains mécanismes est restauré quand le partenaire rejoint ou recharge le sanctuaire.
- **Pouvoirs** · bombes, piliers de Cryonis et effets visuels de Revali, Urbosa et Daruk vérifiés en jeu dans les scénarios décrits dans le [journal d’avancement](PROGRESS.md).
- **Tours après la paravoile** · le relief des Collines apparaît pendant la consultation. Une réouverture de la carte rend le voyage rapide disponible. L’arrivée au sommet dans la même partie est vérifiée sous Eden. [Suivi Trello](https://trello.com/c/1hI8rQcX).

- **Plateau du Prélude** · chacun a obtenu les quatre runes, les quatre emblèmes et la paravoile dans sa propre partie. Le roi a joué sa scène dans chaque jeu. Les deux joueurs ont quitté le Plateau à des moments différents et sauvegardé en plaine d’Hyrule. Certains trajets ont été assistés sous Eden. [Journal d’essai](docs/evidence/2026-12-04_paravoile-et-cinematiques_eden.log).

- **Géminés et Cocorico** · J1 active la tour, J2 voyage au sommet après réouverture de la carte. Chacun termine son entretien d’Impa à son rythme. La reprise après refus, le saut de la tapisserie et la sauvegarde de la progression sont vérifiés en local sous Eden. [Journal d’essai](docs/evidence/2026-12-04_gemines-cocorico_eden.log).

## En cours

- **Isolation entre cartes** · bombes, Cryonis et départs de feu portent leur carte. Les bombes sont vérifiées dans un même sanctuaire et entre deux sanctuaires sous Eden. Côté relais, les baux, positions, animations et PV des ennemis, les positions des objets mobiles, les annonces de lâcher et les effets visuels des Prodiges suivent la dernière pose valide. Le rattrapage des PV est limité à la carte annoncée. Le module écarte les PV de la visite précédente, avec un essai à deux sous Eden utilisant des PV transmis par un client de diagnostic. L’isolation des projectiles et les combats natifs avec changements de carte restent à éprouver. [Bombes sous Eden](docs/evidence/2026-12-04_isolation-bombes-cartes_eden.log) · [Essais du relais et d’Eden](docs/evidence/2026-12-04_baux-objets-prodiges-cartes_relais.log).
- **Énigmes de sanctuaire** · les 120 cartes de base sont inventoriées. Priorité au réceptacle électrique chez le partenaire, au capteur de mouvement et à la reprise des énigmes après rechargement. [Audit et preuves](docs/AUDIT_SANCTUAIRES.md) · [Suivi Trello](https://trello.com/c/kkZLLivD).
- **Créatures divines** · les quatre points faibles de Ruta et son entrée ont été obtenus avec les commandes du jeu et l’outil de pleine vie. Dans Ruta, la carte 3D individuelle, la trompe à −20° et le premier terminal sont vérifiés sous Eden. Les deux joueurs ont atteint la petite roue par la rampe extérieure et se sont relevés lors d’essais distincts. Le jet reste à geler et les deux points coop conservent quatre terminaux restants. [Montée et réanimation](docs/evidence/2026-12-06_ruta-montee-et-sauvetages_eden.log) Les quatre Fléaux ont été raccordés aux rencontres communes. Le rejet de leurs drapeaux de retrait a été vérifié sur deux instances, et les véritables combats et changements de phase restent à valider. [Ruta](docs/evidence/2026-12-06_ruta-carte_eden.log) · [Retrait des Fléaux](docs/evidence/2026-12-06_fleaux-retrait-local_eden.log) · [Suivi Trello](https://trello.com/c/ebq36FEW).
- **Sauvegarde et reconnexion** · la reprise après redémarrage du relais et la sauvegarde d’un sanctuaire reçu sont vérifiées sur un PC. Il reste à valider les reprises aux étapes clés de l'histoire sur deux installations.
- **Échanges d’objets durables** · les commandes manette ont transféré un matériau et une torche, dont la durabilité a été conservée. SQLite confirme le débit et le crédit sur les sauvegardes engagées. La préparation de J2 et l’annonce tardive de son identité ont été vérifiées sous Eden. Le crédit du 513e transfert a persisté au rechargement et un lot de deux matériaux a été livré en un seul transfert. Un arc, un bouclier et une épée Attaque +10 préparés pour l’essai ont été transférés sous Eden. Les bonus de durabilité et les inventaires pleins restent à éprouver en jeu. [Équipements](docs/evidence/2026-12-06_arcs-boucliers-bonus_eden.log) [Capacité et lots](docs/evidence/2026-12-06_credit-513-et-lot_eden.log) [Commandes](docs/TRANSACTIONS_OBJETS.md) · [Torche](docs/evidence/2026-12-06_echanges-equipements_eden.log) · [Profils](docs/evidence/2026-12-06_rc1-duo-profils_eden.log).
- **Launcher** · retour à la version précédente du mod et présentation Vulkan Immediate facultative pour Eden, vérifiés hors jeu.
- **Performances** · deux instances Eden tiennent 30 images/s pendant 30 minutes au Domaine Zora avec la présentation Immediate à vitesse normale. Les mesures dynamiques et la comparaison avec Ryujinx restent à faire aux mêmes points de sauvegarde. [Endurance statique](docs/evidence/2026-12-06_endurance-statique_eden.log).
- **Souvenirs** · le souvenir de la source de la Force apparaît dans les deux journaux d’aventure après fermeture des jeux et rechargement. J1 laisse sa projection se terminer et J2 saute la sienne. L’essai couvre le point manuel de J1 et le point automatique de J2. [Journal d’essai](docs/evidence/2026-12-04_souvenir-source-force_eden.log).
- **Laboratoire d’Elimith** · chaque joueur a pris sa torche de prêt et allumé son propre fourneau sous Eden, l’un après l’autre. Les objets de quête de tout le jeu suivent désormais une règle commune, qui garde à chaque joueur son exemplaire. La tablette a ensuite été réparée et l’appareil photo déverrouillé dans chaque partie, à des moments différents. Chacun a pris et montré sa propre photo à Pru’ha puis rechargé sa partie avec son album intact. Le retour auprès d’Impa clôt la quête du laboratoire dans chaque partie. Le souvenir de la forêt se déclenche séparément chez les deux joueurs. Le saut de J2 laisse le film de J1 se poursuivre. Chacun reçoit ensuite sa tunique dans son propre dialogue avec Impa et la conserve dans sa sauvegarde coop. [Tunique](docs/evidence/2026-12-04_tunique-impa_eden.log) · [Fourneaux](docs/evidence/2026-12-04_flamme-bleue-fourneaux_eden.log) · [Réparation](docs/evidence/2026-12-04_elimith-tablette-appareil-photo_eden.log).

## À venir

- **Essai sur deux PC** · réservé au mainteneur, en LAN puis par VPN. Valider l’installation, le voyage et la reconnexion avec conservation de la progression.
- **Château d’Hyrule et fin de l’histoire** · couvrir les événements du château, finir le combat à l’arc de lumière et vérifier l’état des deux sauvegardes après le générique.
- **Parcours complet** · rejouer l’histoire principale du début à la fin sur deux installations, avec des interruptions, des rechargements et des choix d’ordre différents. Publier les scénarios vérifiés et les limites restantes.
- **Paquet 1.0 RC1** · vérifier l’installation vierge, la mise à jour et le retour arrière, le protocole et l’isolation des sauvegardes. Contrôler que les outils de pilotage, de télémétrie et de pleine vie sont absents des fichiers distribués. Consigner les limites et la reprise après la fin avant de proposer le paquet aux essais du mainteneur.
- **HUD du partenaire** · intégrer progressivement les cœurs, le pseudonyme et les pings à l’interface du jeu. Le marqueur natif, le voyage de groupe et la réanimation servent de base. [Étude](docs/HUD_PARTENAIRE.md).

## À étudier ensuite

Les contenus additionnels, les outils de communication et les activités annexes seront évalués séparément. Les propositions de la communauté sont regroupées dans [l’issue des idées](https://github.com/dorianskyfr/BOTW-COOP-mod/issues/3).

[Discussion de la roadmap](https://github.com/dorianskyfr/BOTW-COOP-mod/issues/1) · [État détaillé du mod](PROGRESS.md)
