# BOTW Coop

Mod coopératif à deux joueurs pour *The Legend of Zelda: Breath of the Wild* 1.9.0 (Switch), sur émulateur (Eden ou Ryujinx). Les deux joueurs partagent le même monde : chacun voit l'autre, les ennemis, la progression, l'heure et la météo sont communs, et certaines récompenses restent individuelles. Au [terrain de vol](docs/evidence/2026-12-12_medoh-epreuve-teba_eden.jpg), chacun doit réussir l’épreuve de Teba pour obtenir ses flèches. Lors de l’[approche de Medoh](docs/evidence/2026-12-12_medoh-canons_eden.jpg), chaque joueur a dû détruire les quatre canons de sa partie. Le mod est un plugin (`subsdk9`) qui ne modifie pas le jeu. **Aucun fichier du jeu n'est dans ce dépôt** : tout ce dont le mod a besoin est fabriqué sur votre PC à partir de votre propre copie.

![Deux joueurs dans le même monde : le joueur 2 voit le Link du joueur 1 à gauche](docs/evidence/2026-11-13_pantin-link_deux-instances_J2-voit-J1.png)

*Le joueur 2 (au centre) voit le joueur 1 (à gauche) dans son monde.*

**Roadmap publique** · [Tableau Trello](https://trello.com/b/AAx38QaO/botw-coop-roadmap) · [Feuille de route dans le dépôt](ROADMAP.md)

**Sommaire** : [Installation](#installation-simple--le-launcher) · [Fonctionnalités](#ce-que-fait-la-version-actuelle) · [État et limites](#état-vérifié-et-limites) · [Captures](#captures) · [Développeurs](#jouer-à-deux-à-la-main)

**Téléchargement** : onglet [Releases](https://github.com/dorianskyfr/BOTW-COOP-mod/releases/latest) (`BotwCoopLauncher.exe`).

La candidate `1.0.0-rc.3` a été fabriquée pour les essais locaux. Elle intègre la synchronisation hydraulique de Ruta, les pseudonymes réseau et le HUD Windows. Son lanceur, le HUD, les sauvegardes et un transfert ont été testés sur deux profils Eden. Le parcours complet reste en cours de validation. [Journal RC3 et empreintes SHA-256](docs/evidence/2026-12-08_rc3-archive-local.log)

La candidate interne `1.0.0-rc.4` ajoute le panneau spectateur des dialogues, les impacts indexés de la Bête sur activation explicite et la protection des interrupteurs temporisés au rechargement. Le lanceur permet de revenir à la RC3. Les choix de dialogue et l’audio du partenaire restent en cours. [Journal et empreintes de la RC4](docs/evidence/2026-12-09_rc4-archive-local.log)

La candidate interne `1.0.0-rc.5` ajoute la relance immédiate du duo Eden, la protection des cinématiques et des interrupteurs après changement de visite, et la reprise du panneau de dialogue après reconnexion. Deux profils Eden chargent Vah Ruta, sauvegardent un transfert et rechargent leurs points avec son module distribué. Les archives de la RC4 et le retour à cette version sont vérifiés. [Journal et empreintes de la RC5](docs/evidence/2026-12-09_rc5-archive-local.log)

## Captures

**Vah Ruta à deux le 12 décembre 2026.** Les cinq terminaux, le combat contre l'Ombre d'eau avec un dernier coup par joueur, les deux réceptacles et la Prière de Mipha ont été vérifiés sur deux Eden. Les deux sauvegardes rechargent au domaine Zora avec le pouvoir. Ces essais de développement utilisent des profils équipés et des déplacements assistés. Le parcours intégral depuis une nouvelle partie et le jeu sur deux PC restent à vérifier. [Étapes et limites](docs/RUTA_VALIDATION_MANUELLE.md) · [Retour au domaine en images](docs/evidence/2026-12-12_ruta-liberee-mipha_eden.jpg)

Images prises pendant les essais à deux instances (toutes les preuves : [`docs/evidence/`](docs/evidence/)).

| | |
|---|---|
| ![Le joueur 2 voit le joueur 1 grimper](docs/evidence/2026-11-13_pantin-link_J2-voit-J1-grimper.png) | ![Le joueur 2 voit l'armure et les armes du joueur 1](docs/evidence/2026-11-14_equipement_deux-instances_J2-voit-J1-equipe.png) |
| L'autre joueur est un Link animé : il grimpe, nage, plane comme le vrai | Son armure et ses armes |
| ![Alerte : le partenaire est en danger](docs/evidence/2026-11-13_coeurs_alerte-chez-J1.png) | ![Message à l'entrée en jeu](docs/evidence/2026-11-13_bandeau_connecte-a-l-entree-en-jeu.png) |
| Alerte quand le partenaire n'a presque plus de cœurs | Messages dans le bandeau du jeu |
| ![Objet ramassé par le joueur 1](docs/evidence/2026-11-11_phaseC_J1-ramasse-le-champignon.png) | ![Le joueur 2 voit la tenue teinte en bleu du joueur 1](docs/evidence/2026-11-15_teinture-vue-par-J2_zoom_dy5.png) |
| Un objet ramassé par l'un disparaît chez l'autre | Les teintures de l'armure sont transmises |
| ![Le Bokoblin vu par le joueur 1](docs/evidence/2026-11-15_ennemi-anime-par-J1_vu-par-J1_eb3.png) | ![Le même Bokoblin vu par le joueur 2](docs/evidence/2026-11-15_ennemi-anime-par-J1_vu-par-J2_eb3.png) |
| Un Bokoblin attaque : vu par le joueur 1… | … et par le joueur 2, même place, même animation |

Journal d'avancement : [`PROGRESS.md`](PROGRESS.md). Détails techniques : [`NOTES.md`](NOTES.md), [`ARCHITECTURE.md`](ARCHITECTURE.md). Décisions : [`DECISIONS.md`](DECISIONS.md).

## Ce que fait la version actuelle

Sur la branche `main`, le protocole 7 exige de mettre à jour le relais et le plugin des deux joueurs ensemble. Il conserve les sauvegardes coop et leurs catalogues de synchronisation.

Le relais arbitre la position des ennemis et des objets mobiles par carte. Les PV et animations des ennemis, les annonces de lâcher d’objet et les effets visuels des Prodiges sont relayés aux jeux dont la dernière pose, reçue depuis moins de trois secondes, indique la même carte. Le rattrapage des PV à la reconnexion suit la carte du destinataire. Le relais revérifie les visites avant de commencer l’envoi d’une annonce différée. Les drapeaux de progression restent partagés à l’échelle de la session.

- Chaque joueur voit l'autre dans son monde sous la forme d'un Link animé (attente, marche, course, sprint, escalade, nage, vol plané, chute, surf, saut, coups d'épée, tir à l'arc, parade), avec son armure (tête, torse, jambes, teintures comprises) et ses armes, bouclier, arc et carquois.
- Heure de la session (elle ne recule jamais ; un joueur en pause ne retient pas l'autre), jours, minuteur de lune de sang, météo (quand les deux joueurs sont dans le même climat).
- Drapeaux de la liste blanche : progression (sanctuaires, tours, Créatures divines, Koroks) et objets de carte (ramassés, ennemis tués). Les coffres, les étapes de quête, l'inventaire et le Compendium restent à chacun.
- **Inclinaison des Créatures divines** : quand un joueur fait pencher Vah Medoh, lève la trompe de Vah Ruta, fait tourner Vah Rudania ou un tambour de Vah Naboris avec sa tablette, la Créature bouge pareil chez l'autre, qui peut ensuite la commander à son tour. Dans Vah Rudania, si l'autre joueur tombe pendant la rotation, il est replacé au point sûr comme celui qui a commandé. Vérifié dans Vah Medoh dans les deux sens, dans Vah Ruta, dans Vah Rudania et dans Vah Naboris (journaux et captures pour Medoh et Ruta, journaux seuls pour Rudania et Naboris). `beast_rotate=0` coupe ce partage.
- **Récompenses pour les deux** : quand l'autre joueur termine un sanctuaire, vous recevez aussi un emblème du triomphe (chacun choisit ensuite cœur ou endurance à la statue) ; quand il libère une Créature divine, vous recevez aussi la compétence du Prodige. Dans les deux sens. Vérifié par un essai (2 sanctuaires et Vah Ruta annoncés : emblème ×2 et Grâce de Mipha dans les objets clés). Koroks : quand l'autre en trouve un, vous recevez aussi sa graine (vérifié : « Korok Seed » dans les objets clés). Réceptacles de cœur posés dans le monde et dans les Créatures divines : un chacun (celui ramassé par l'autre reste chez vous). `rewards=0` coupe les récompenses.
- Ennemis : points de vie, position et animations (le joueur le plus proche de l'ennemi fait foi, l'autre voit la même chose ; vérifié sur des Bokoblin, combat à l'épée compris : coups, fuite et mort vus par les deux joueurs). `enemy_pos=0` et `enemy_anim=0` dans `romfs\botw-coop.txt` coupent ces partages.
- **Cinématiques partagées**. La liste est générée depuis votre jeu à l’installation. Une scène de la liste peut démarrer chez le partenaire s’il est dans la même carte à 50 m ou moins. Dans la même carte, le mod peut d’abord le rapprocher. Si la position du partenaire est indisponible ou que le rapprochement échoue, un bandeau signale la scène. Les scènes du roi au Temple du Temps se déclenchent dans chaque partie pendant la remise de la paravoile. `cutscene=0` désactive le partage, `cutscene_range=<mètres>` règle la distance et `cutscene_tp=0` désactive le rapprochement.
- **Dialogues des PNJ, mode spectateur expérimental**. Avec le panneau Windows activé, le mode Partage affiche les répliques dans la langue du partenaire présent sur la même carte à 50 m ou moins. En mode Invitation, Ctrl+J rejoint la conversation. Ctrl+K refuse ou quitte l’affichage. Le mode Individuel désactive les échanges de dialogue. L’initiateur garde les commandes et les validations de quête de sa propre partie. Le panneau suit le défilement de la réplique depuis la boîte native quand le relais et les deux modules prennent en charge `TREAD`. Les anciens clients continuent de recevoir les répliques entières. Le module reconnaît aussi les [répliques de Bludo](docs/evidence/2026-12-13_rudania-banque-pnj_eden.log) dont la banque porte le nom du PNJ au lieu du nom de la quête. Les sous-pages et les choix restent à développer.
- **Coffres : un chacun.** Chaque joueur ouvre son propre coffre et en reçoit le contenu ; un coffre ouvert par l'autre reste fermé chez soi. Avec `share_groups=1,2,4,6,8`, on revient au coffre commun : ouvert par l'un, il apparaît ouvert chez l'autre et disparaît à moins de 3 m.
- **Camps d'ennemis** : quand un joueur nettoie un camp, les ennemis disparaissent chez l'autre et son coffre du camp s'ouvre aussi ; chacun prend le sien. Vérifié à l'image sur deux camps (Bokoblins et Lézalfos).
- **Journaux** : en cas de souci, bouton « Journaux à envoyer » du launcher : une archive est créée sur le Bureau (journaux du jeu et du serveur, sans le mot de passe).
- Messages dans le bandeau du jeu quand l'autre joueur arrive ou part, et à la connexion.
- **Téléportation vers l'autre joueur** : maintenir le clic du stick gauche 1,5 s. Jusqu'à 250 m, Link arrive à côté de lui ; plus loin, le jeu fait un voyage (chargement) vers le sanctuaire ou la tour le plus proche de lui, puis Link le rejoint. Un clic court accroupit Link comme d'habitude.
- **Sauvegardes coop séparées** : au premier lancement avec le mod, vos sauvegardes sont copiées dans un dossier `coop` des données de sauvegarde du jeu (les originales sont seulement lues) ; ensuite le jeu ne lit et n'écrit que cette copie. Retirer le mod rend vos sauvegardes normales, inchangées.
- **Sauvetage par le partenaire** : à votre mort, si aucune fée ni la Grâce de Mipha ne vous sauve et que l'autre joueur est en jeu, vivant et à moins de 150 m, vous repartez avec 3 cœurs (au plus une fois toutes les 2 minutes) ; votre partenaire en est averti. Réglages dans `romfs\botw-coop.txt` : `revive=0` pour couper, `revive_delay=<secondes>`, `revive_range=<mètres>`.
- **Candidate 1.0.0-rc.2** — son lanceur a installé deux profils locaux Eden. Après relance, les profils gardent leur identité et reprennent leurs sauvegardes. Le paquet reconstruit intègre la correction de réception lors d’une reprise chargée. [Essais et périmètre](docs/evidence/2026-12-06_rc2-reception-archive_eden.log)
- **Cryonis à Vah Ruta** — dans le code de développement après la RC2, un pilier placé sur la buse de la petite roue immobilise le mécanisme et le terminal s’aligne sur deux instances Eden. La roue repart chez les deux joueurs quand l’un brise le pilier. Le deuxième terminal a été activé avec les commandes du jeu et les deux profils ont sauvegardé trois terminaux restants. [Phase et casse](docs/evidence/2026-12-06_ruta-phase-hydraulique_eden.log) · [Deuxième terminal](docs/evidence/2026-12-06_ruta-second-terminal_eden.log)
- **Grande roue de Vah Ruta** — J1 a gelé la boule avec Cinétis, franchi la grille et activé le troisième terminal. Les deux sauvegardes conservent l'activation. Avec le module et le relais de développement à jour, la grille reste désormais ouverte pendant le gel chez les deux joueurs. La boule peut encore bouger dans la partie du partenaire. [Terminal](docs/evidence/2026-12-12_ruta-troisieme-terminal_eden.log) · [Durée et reprise](docs/evidence/2026-12-12_ruta-grille-cinetis_eden.log)
- **Retour auprès de Dorefah** — les deux joueurs ont terminé la quête et rechargé avec le trident de Mipha. Le module de développement a reconnu un ancien profil où deux étapes de Sidon manquaient et choisi la variante locale uniquement chez ce joueur. Le jeu a conservé la scène d'origine chez son partenaire et l'a reprise chez les deux après la quête. [Conditions de l'essai](docs/evidence/2026-12-12_ruta-sidon-automatique_eden.log)
- **Dons entre joueurs** — L+R+gauche/droite sélectionne un objet, L+R+haut/bas règle la quantité de matériaux et L+R+Y propose le don. Le partenaire accepte avec L+R+A. Chaque joueur sauvegarde pour confirmer son côté du transfert. [Commandes et reprise des échanges](docs/TRANSACTIONS_OBJETS.md)
- **Objets lâchés partagés** : une arme ou un bouclier lâché (menu « Lâcher »), ou un matériau posé (menu, « Tenir », fermer le menu, puis A), reste par terre et apparaît au même endroit chez l'autre joueur s'il est à moins de 120 m, avec la même usure. Le premier qui le ramasse le garde : la copie de l'autre disparaît (aussi si l'objet est détruit, une arme en bois qui brûle par exemple). Le bonus d'une arme (« Attaque + »…) suit la copie, y compris après une sauvegarde. Ramassé par les deux au même instant : celui qui l'a lâché le garde, l'autre le perd. Si vous rechargez une partie après avoir lâché un objet, vous le retrouvez dans votre inventaire et la copie de l'autre joueur reste au sol.
- **Épée de légende** : chacun la retire du socle dans son propre monde (elle ne disparaît plus chez l'autre).
- **Bombes de la tablette** : la bombe ronde ou cube d'un joueur (tenue, posée, lancée, qui roule) apparaît au même endroit chez l'autre (vu à l'image) et explose chez lui au même moment, avec la sphère bleue de l'explosion (vue à 13 m, NOTES 6.22) et son souffle (le joueur proche est projeté). Attention : chez l'autre, l'explosion peut aussi le blesser s'il est trop près.
- **Serveur arbitre** : pour chaque ennemi, le serveur décide quel joueur fait foi (le plus proche, avec 2 m de marge) et l'annonce aux deux jeux, qui suivent la même décision.
- **Repas partagés** : ce que vous mangez depuis le menu soigne aussi l'autre joueur, du même nombre de cœurs (`meal=0` pour couper). Les effets des plats ne sont pas partagés.
- **L'autre joueur sur la carte** : un tampon du jeu marque sa position et le suit ; il disparaît quand il quitte la partie (`map=0` pour couper). Vu sur l'écran de la carte.
- **Panneau partenaire (Eden et Ryujinx)** · Dans les paramètres du lanceur, « Panneau partenaire… » active le panneau et règle le pseudonyme envoyé, la taille, la position et l’opacité. Le panneau Windows suit la fenêtre de jeu et affiche le pseudonyme du partenaire, ses cœurs, la distance, le cap, la connexion et les réanimations. Il se ferme avec le jeu. La mini-carte et l’horloge restent visibles à côté. [Réglages et captures](docs/HUD_PARTENAIRE.md)
- **Contrôle de version** : le relais refuse un jeu dont le mod n'a pas la même version que lui (et inversement) ; un message l'indique dans le jeu, qui réessaie toutes les minutes. Mettre à jour le mod et le relais ensemble.
- Inventaire, santé et équipement restent individuels.

## État vérifié et limites

Vérifié avec deux instances de Ryujinx 1.3.3, et avec deux instances d'Eden v0.2.1, **sur un même PC** (journaux et captures : `docs/evidence/`, détail dans `PROGRESS.md` et `NOTES.md`). Résumé par fonction et par niveau de preuve : [matrice de validation](docs/MATRICE_VALIDATION.md).

- **Ennemis** : Bokoblin, Moblin (vie, attaques, dégâts), Lézalfos (animations), Lynel (vie, position, animations, y compris celles de son second créneau : cri, dégainer, charge), Hinox (vie, réveil, animations), Gardiens volants (vie et position, vus au même endroit dans les deux jeux), Gardiens fixes et Tourelles du château (suivis ; leurs mouvements dépendent de chaque jeu), Gardiens : leur rayon ne touche que le joueur le plus proche (vu à l'image). Le monstre vise le joueur le plus proche de lui. Un ennemi vaincu chez l'un est retiré chez l'autre, y compris quand le jeu l'a fait monter de rang (mode expert, progression de la partie) : le mod lit le drapeau exact de son objet de carte.
- **Mode expert** : vérifié (parties chargées depuis une sauvegarde en mode expert).
- **Lune de sang** : déclenchée par le jeu chez les deux joueurs au même minuit.
- **Créatures divines** : les deux joueurs entrent ensemble ; énigmes, bornes, coffres et ennemis vaincus partagés (Vah Medoh). Pour les quatre Créatures, le Fléau apparaît et meurt chez les deux, et la libération passe chez l'autre, qui reçoit le pouvoir du Prodige (essais avec outil, NOTES 6.18, 6.19).
- **Sanctuaires** : les deux joueurs entrent ensemble, ennemis vaincus partagés ; les objets qu'on déplace (blocs, boules, bougies…) se déplacent chez les deux (le joueur le plus proche fait foi, NOTES 6.23) ; la fin du sanctuaire est partagée.
- **DLC** : Épreuve de l'épée et sanctuaires de la Ballade des Prodiges, les deux joueurs entrent ensemble, ennemis vaincus partagés.
- **Réseau** : relais protégé (mot de passe, connexions limitées, messages invalides ignorés, client trop lent déconnecté).

- **Boss du château**. Le Vent, l’Eau et le Feu ont été vaincus sous Eden à la manette depuis des points préparés. La Foudre atteint la phase des piliers électriques. Ganon a été vaincu à deux et chaque joueur a porté son propre dernier coup. Le relais v7 garde les reprises hors phase individuelles. Sur la Bête du Fléau, un tir sur l’œil 09 a confirmé son retrait entre deux groupes chez le partenaire en développement. En production, `beast_eyes=1` active la synchronisation indexée avec un relais v7 compatible. `beast_intercycle=1` permet en plus l’essai de réapplication entre groupes. Ces réglages sont désactivés par défaut. Deux Eden ont ouvert une rencontre commune à 8 PV avec le module de production. Les tirs indexés mesurés restent ceux du module de développement. Le dernier tir reste individuel. La victoire contre la Bête, le générique et la reprise depuis les sauvegardes étoilées restent à valider. [État de la fin du jeu](docs/FIN_DU_JEU.md)

Pas encore vérifié : une partie **entre deux PC** et **par VPN** ; à l'image : un vrai combat contre les Fléaux dans les Créatures divines (abattus par un outil d'essai, NOTES 6.19), une épreuve de l'épée complète, la Ballade des Prodiges jouée. Les tirs du Gardien volant et des Tourelles sont vus dans les journaux, et retirés chez celui qui suit. Limites détaillées : `PROGRESS.md`, « Limites connues ».

**Limites connues, gardées volontairement** :
- **Deux joueurs** au plus.
- **Pouvoirs** : les bombes et les piliers de glace de Cryonis se voient chez l'autre dans la même carte ; un objet déplacé par Magnétisme ou Stasis bouge chez les deux. Le tourbillon de Revali, les éclairs d'Urbosa et le bouclier de Daruk se voient quand le partenaire apparaît sous la forme de Link. Le rayon de Magnétisme et la Grâce de Mipha restent individuels. Les effets sur les ennemis sont partagés par la synchronisation des combats.
- **Feu** : un feu allumé par une flèche de feu ou un bâton de feu démarre aussi chez l'autre dans la même carte, et son jeu le propage ; l'étendue brûlée peut différer un peu. Les autres feux (silex, torche, foudre, ennemis) restent propres à chacun.
- **Énigmes de sanctuaire**. Les objets qu'on déplace (blocs, boules, caisses de métal, boules électriques), les objets détruits (lierre brûlé, caisse cassée, bloc fissuré), les interrupteurs au sol et l'inclinaison des labyrinthes sont partagés. L'allumage et l'extinction des torches sont partagés, y compris pour la flamme bleue du sanctuaire 028. À Shimo'Itose (026), la grille commandée par la roue à eau s'ouvre et se referme chez les deux joueurs.
- **Cristaux et minuteries**. À Shi'Jito, frapper le cristal change sa couleur et actionne le bloc mobile chez les deux joueurs. À Shoda'Sah, un seul joueur annonce l'état de la minuterie autonome. `switch_ai=0` désactive ce partage.
- **Le Link du partenaire a une collision** : on ne le traverse pas.
- **Le Link du partenaire s’efface pendant vos scènes** : il disparaît pendant les cinématiques et événements de votre partie, ainsi que lorsqu’il se trouve exactement à votre place (voyage vers le même point). Il réapparaît ensuite avec son équipement. `partner_hide=0` le laisse affiché.
- **Chacun garde** son inventaire, sa santé, son équipement et l'épée de légende.
- **Bombes** : l'explosion de la bombe de l'autre est une vraie explosion dans votre monde ; son souffle peut vous projeter et vous blesser.
- **Pare-feu Windows** : au premier lancement du relais, Windows demande d'autoriser Python ; sans cela, un second PC ne peut pas le joindre.

## Installation simple : le launcher

`BotwCoopLauncher.exe` (onglet Releases du dépôt) installe, met à jour et lance le mod. Interface sombre : l'image du jeu affichée en haut est lue dans **votre** `.nsp` (icône du jeu), et les captures du carrousel viennent de ce dépôt ; aucune image du jeu n'est livrée dans l'exe.

1. **Paramètres** (ouverts d'office au premier lancement) : l'émulateur (`Ryujinx.exe` ou `eden.exe`), le jeu de base (`.nsp`) et la mise à jour 1.9.0 (`.nsp`). L'émulateur doit déjà avoir vos clés (`prod.keys`) et son firmware.
   **Eden** : le launcher installe la mise à jour 1.9.0 dans la NAND d'Eden (sans elle, Eden démarre le jeu 1.0.0 et le mod se coupe), et le mod dans `user\load` (Eden portable) ou `%APPDATA%\eden\load`. À deux sur ce PC, le joueur 2 a sa propre copie d'Eden (`%LOCALAPPDATA%\BotwCoop\joueur2-eden`, quelques Go la première fois) : Eden verrouille ses fichiers, deux fenêtres ne peuvent pas partager les mêmes.
2. Choisir « J'héberge » (votre adresse s'affiche, à donner à l'autre joueur), « Je rejoins un ami » (avec son adresse) ou **« À deux sur ce PC »**, et un mot de passe si vous voulez. « À deux sur ce PC » ouvre deux fenêtres reliées sur `127.0.0.1`. Le joueur 2 a son propre dossier, préparé la première fois à partir du vôtre. L’option de copie des sauvegardes initialise le profil coop de J2 depuis les points solo de J1. Il faut une manette par joueur : la première fois, réglez celle du joueur 2 dans sa fenêtre (Options > Paramètres > Entrées).
   **Par internet** : installez tous les deux un VPN privé gratuit, **Tailscale** ou **ZeroTier**, et rejoignez le même réseau. L'hôte coche « Jouer par internet avec un VPN » dans les Paramètres : son serveur écoute alors aussi sur son adresse VPN (affichée sous « J'héberge »), que l'autre joueur saisit dans « Je rejoins un ami ». Seuls les appareils de votre VPN peuvent s'y connecter : rien n'est ouvert sur internet (pas de redirection de port). Détection : carte réseau Tailscale ou ZeroTier, ou adresse dans 100.64.0.0/10 (RFC 6598). Non essayé avec un vrai VPN (vérifié : le serveur écoute sur deux adresses à la fois).
   Invité : le bouton **Tester** vérifie que le serveur de l'hôte répond (l'hôte doit avoir cliqué sur « Jouer ») ; « Jouer » fait la même vérification et prévient en cas d'échec. Hôte : la première fois, Windows peut demander d'autoriser « Python » sur le réseau : cliquer sur « Autoriser » (réseaux privés), sinon l'autre PC ne pourra pas se connecter.
3. **Installer / Mettre à jour** : le launcher télécharge la dernière version du mod, lit dans votre jeu les fichiers dont il a besoin (lecture seule), fabrique le Link de l'autre joueur, la liste des drapeaux partagés, etc. (Python portable de python.org et paquets `oead`, `rstb` de PyPI, dans `%LOCALAPPDATA%\BotwCoop`), puis copie le tout dans le dossier des mods de l'émulateur. Avec Ryujinx, il active « Ignorer les services manquants » et sélectionne la mise à jour 1.9.0 dans Ryujinx (copies de sécurité `*.avant-botw-coop`). Environ une minute la première fois.
4. **Sauvegarde de la partie coop** : le relais de l'hôte garde la progression partagée (sanctuaires, tours, Koroks, objets pris, ennemis vaincus), l'heure et le jour de la session dans `%LOCALAPPDATA%\BotwCoop\parties\partie-coop.json`, et la redonne à chaque joueur qui entre en jeu. En entrant en jeu, chaque jeu lui renvoie aussi sa propre progression : si c'est l'autre joueur qui héberge la fois suivante, sa partie se reconstruit à partir des deux jeux. Rien n'est jamais retiré. Le pied de page du launcher en donne l'état.
5. **Jouer** : installe le mod s'il ne l'est pas encore, ou la dernière version si elle a changé (les deux joueurs doivent avoir la même, le relais refuse deux versions différentes), puis lance le relais (pour l'hôte, sur le réseau local, ou aussi sur le VPN si la case est cochée) et l'émulateur.

Au démarrage, le launcher se remplace lui-même s'il existe un launcher plus récent : il compare sa version à `launcher.json` de la dernière release, qui ne change que si le launcher a changé (sinon pas de nouveau téléchargement de 52 Mo). Aucun fichier du jeu n'est distribué : tout est fabriqué sur votre PC, à partir de votre copie. Préparer une release : `tools\make-release.ps1 -Version a.b.c` (trois fichiers dans `build\release` : `botw-coop-mod.zip`, `BotwCoopLauncher.exe`, `launcher.json`, à publier comme release `va.b.c` du dépôt public ; la version du launcher est gardée dans `tools\launcher\RELEASED`).

## Jouer à deux (à la main)

Il faut, sur chaque PC : BOTW avec la mise à jour 1.9.0, Ryujinx, et ce dépôt compilé (voir plus bas).

1. **Sur le PC hôte, lancer le relais** :
   ```
   python tools\relay.py --host <adresse LAN du PC hôte> --password <mot de passe>
   ```
   Sans `--host`, le relais n'écoute que sur 127.0.0.1 (deux instances sur le même PC). Windows demandera d'autoriser Python dans le pare-feu : c'est nécessaire pour qu'un autre PC se connecte. Ne pas rediriger de port vers Internet.
   `--password` est conseillé sur un réseau partagé : seuls les jeux qui ont le même mot de passe entrent dans la partie. Il ne passe jamais en clair sur le réseau (défi + SHA-256). Sans `--password`, tout jeu du réseau peut entrer.
2. **Générer les fichiers du mod tirés de votre jeu** (une fois, sur chaque PC ; voir « Liste blanche » plus bas) : liste blanche des drapeaux et Link de l'autre joueur. Sans eux, rien n'est partagé à part la présence, l'heure et les ennemis, et l'autre joueur est un villageois.
3. **Installer le mod dans Ryujinx**, sur chaque PC :
   ```
   powershell -ExecutionPolicy Bypass -File tools\install-mod.ps1 -DataDir "<dossier de données Ryujinx>" -Relay <adresse LAN du PC hôte>:47800 -Password <mot de passe>
   ```
   (`-Password` : le même que celui du relais ; 63 caractères au plus, sans espace ni accent.)
   Le dossier de données est celui qui contient `mods`, `bis`, `system` (installation standard : `%APPDATA%\Ryujinx`). Dans la configuration de Ryujinx, « Ignorer les services manquants » doit être activé (sinon le jeu 1.9.0 s'arrête après environ 2 minutes).
4. Lancer le jeu sur les deux PC et charger une partie. Le personnage de l'autre joueur apparaît une vingtaine de secondes après l'entrée en jeu, s'il est à moins de 120 m.

Désinstaller : `tools\install-mod.ps1 -DataDir "<dossier>" -Uninstall`.

Essai à deux fenêtres sur un seul PC, sans toucher à l'installation réelle de Ryujinx : `tools\play-duo.ps1` (dossiers de données de test dans `build\ryu\`).

## Compiler
Prérequis : MSYS2 avec devkitPro (devkitA64, libnx), exlaunch dans `third_party\exlaunch` (voir NOTES.md pour les versions et les sources).
```
bash plugin/build.sh "<chemin du projet>"
```
Résultat : `build\deploy\subsdk9`.

## Liste blanche des drapeaux

Le mod ne partage que les drapeaux d'une liste générée depuis **votre** copie du jeu (rien de Nintendo n'est dans ce dépôt). Tout reste dans `build\` :

1. SDK .NET portable (script officiel de Microsoft, sans rien installer dans le système) :
   ```
   powershell -ExecutionPolicy Bypass -File build\tools\dotnet-install.ps1 -Channel 10.0 -InstallDir build\tools\dotnet -NoPath
   ```
   (`dotnet-install.ps1` se télécharge depuis `https://dot.net/v1/dotnet-install.ps1`.)
2. Outil de lecture de la RomFS (`tools\romfs-extract`, bibliothèque `Ryujinx.LibHac`) :
   ```
   build\tools\dotnet\dotnet.exe build tools\romfs-extract\RomfsExtract.csproj -c Release -o build\tools\romfs-extract
   build\tools\romfs-extract\RomfsExtract.exe "%APPDATA%\Ryujinx\system\prod.keys" "<jeu de base .nsp>" "<mise à jour 1.9.0 .nsp>" build\romfs-1.9.0 /Pack/Bootup.pack /Pack/TitleBG.pack /Map/MainField/
   ```
   Clés et NSP sont seulement lus. Pour le DLC (outil d'essai seulement) : `RomfsExtract.exe <prod.keys> --aoc "<DLC The Master Trials .nsp>" build\romfs-aoc /Map/AocField/` (ou `--list <filtre>`).
3. Catalogue des drapeaux puis liste blanche (Python avec le paquet `oead` de PyPI) :
   ```
   python -m venv build\venv
   build\venv\Scripts\python.exe -m pip install oead
   build\venv\Scripts\python.exe -I tools\gamedata_names.py build\romfs-1.9.0 build\gamedata\flags.tsv
   build\venv\Scripts\python.exe -I tools\audit_quest_objects.py build\romfs-1.9.0 - build\gamedata\flags.tsv build\gamedata\quest-local.tsv
   build\venv\Scripts\python.exe -I tools\build_sync_flags.py build\gamedata\flags.tsv build\deploy\romfs\botw-coop\sync-flags.bin build\gamedata\quest-local.tsv
   build\venv\Scripts\python.exe -I tools\build_travel_points.py build\romfs-1.9.0 build\deploy\romfs\botw-coop\travel-points.txt
   ```
   La dernière ligne liste les sanctuaires et tours (voyage vers un partenaire à plus de 250 m).
4. Le Link qui représente l'autre joueur (acteur `CoopPlayer`) et ses pièces d'armure (acteurs `CoopGear_*`), à partir de quelques fichiers de plus :
   ```
   build\tools\romfs-extract\RomfsExtract.exe "%APPDATA%\Ryujinx\system\prod.keys" "<jeu de base .nsp>" "<mise à jour 1.9.0 .nsp>" build\romfs-1.9.0 /Actor/Pack/Npc_DungeonPriest001.sbactorpack /Actor/Pack/PauseMenuPlayer.sbactorpack /Actor/Pack/Armor_ /Actor/Pack/Weapon_ /Model/Armor_ /Actor/ActorInfo.product.sbyml /System/Resource/ResourceSizeTable.product.srsizetable
   build\venv\Scripts\python.exe -m pip install rstb
   build\venv\Scripts\python.exe -I tools\build_puppet.py build\romfs-1.9.0 build\deploy\romfs
   ```
   Pour afficher les effets des Prodiges, régénérez le Link du partenaire avec la commande `build_puppet.py` ci-dessus. Sans ces fichiers, l'autre joueur apparaît sous la forme d'un villageois. Sans les `Armor_*` / `Weapon_*`, il apparaît sans armure / sans armes. Sans les modèles `Model/Armor_*`, ses pièces teintes gardent leur couleur d'origine.
5. Noms des objets dans les bandeaux de don (textes français du jeu) :
   ```
   build\tools\romfs-extract\RomfsExtract.exe "%APPDATA%\Ryujinx\system\prod.keys" "<jeu de base .nsp>" "<mise à jour 1.9.0 .nsp>" build\romfs-1.9.0 /Pack/Bootup_EUfr.pack
   build\venv\Scripts\python.exe -I tools\build_item_names.py build\romfs-1.9.0 EUfr build\deploy\romfs
   ```
   Sans ce fichier, le bandeau dit « une arme », « un bouclier », « un arc » ou « un objet ».

6. Sur la branche de développement, le lanceur génère une variante de la rencontre avec Sidon à partir du jeu installé. Pour la produire manuellement dans un dossier de mod neuf, après extraction de `/Event/Demo344_4.sbeventpack` de la version 1.9.0, utilisez les commandes suivantes.
   ```
   build\venv\Scripts\python.exe -m pip install evfl==1.3.0
   build\venv\Scripts\python.exe -I tools\build_ruta_return.py build\romfs-1.9.0 build\deploy\romfs
   ```
   Gardez `botw-coop-ruta.sbeventpack` à la racine du dossier RomFS du mod. Ne remplacez jamais l'événement d'origine dans `Event/`. Le script refuse tout écrasement. Le fichier produit reste sur votre machine.

`install-mod.ps1` et `run-live.ps1` copient ensuite `build\deploy\romfs` dans le mod.

Groupes (réglage `share_groups=` dans `romfs\botw-coop.txt`, par défaut `1,2,6,8`) : 1 progression (430 drapeaux : sanctuaires, Créatures divines, tours), 2 objets de carte (y compris dans les sanctuaires et les Créatures divines), 3 camps d'ennemis nettoyés (485 portes logiques `LinkTag` : coffre du camp débloqué chez l'autre ; inactif par défaut, non vérifié), 4 coffres (1 608, inactif par défaut : un coffre chacun), 6 Koroks (900, graine donnée aux deux), 7 réceptacles de cœur (22, inactif par défaut : un chacun), 8 énigmes des Créatures divines (29 : portes, volets, fissures, raccourcis). Tant qu'un joueur n'a pas la paravoile, la progression reçue attend (les sanctuaires du plateau donnent les runes).

Les objets dont le fonctionnement dépend d’une quête individuelle restent propres à chaque partie. Cela couvre les articles de boutique, les outils de quête et certains ennemis. Ces ennemis conservent leurs points de vie, leurs mouvements et leurs animations dans chaque jeu. Le module applique cette protection aussi avec une ancienne liste de drapeaux.

## Outils de test
`tools\run-live.ps1` et `tools\drive.py` lancent une ou deux instances (Ryujinx, ou Eden avec `-Emu eden`) et les pilotent par le réseau (déplacements, voyages, boutons, captures d'écran). Ils demandent une build de test (`-Defines '-DCOOP_REMOTE_PAD'`), à ne pas utiliser pour jouer ; une build de release n'en contient aucun. Autres options d'essai : `-DCOOP_TEST_GODMODE` (vie de Link maintenue), `-DCOOP_TEST_SETLOCAL=0x<hachage>` (le joueur 1 pose un drapeau), `-DCOOP_TEST_LOG_ALL_SEQ` (toutes les animations d'ennemis au journal). Options d'essai de l'armure : `-DCOOP_TEST_SPAWN -DCOOP_TEST_GEAR` (Link témoin à 3 m, en tenue hylienne), `-DCOOP_TEST_WEAR` (deux instances : J1 annonce la tenue 001, J2 la tenue 005), `-DCOOP_TEST_GIVE` (ajoute pommes, armure hylienne, épée, bouclier et arc à l'inventaire de la copie de test, à équiper par le menu ; avec `-DCOOP_TEST_BONUS`, l'épée a le bonus « Attaque + » 10). `drive.py <nom> lift` soulève Link de 50 m (essai du sauvetage). Réseau dégradé : `relay.py --lag 150 --jitter 50` retarde chaque message de 150 à 200 ms (`run-live.ps1 -RelayArgs '--lag 150 --jitter 50'`) ; `--pretend-version 99` fait passer le relais pour une autre version.

## Licence
Le code de ce dépôt est sous licence MIT (fichier [LICENSE](LICENSE)) : réutilisation et portage libres, avec mention de l'auteur. Exceptions (fichier [NOTICE](NOTICE)) : le plugin repose sur [exlaunch](https://github.com/shadowninja108/exlaunch) (GPL-2.0, non inclus dans le dépôt). `plugin/overlay/config.mk` et `plugin/overlay/source/lib/log/svc_logger.cpp` remplacent des fichiers d'exlaunch et restent sous GPL-2.0. Le plugin compilé (subsdk9) intègre exlaunch et relève donc de la GPL-2.0. Aucun fichier du jeu n'est inclus ; ce projet n'est pas affilié à Nintendo.
