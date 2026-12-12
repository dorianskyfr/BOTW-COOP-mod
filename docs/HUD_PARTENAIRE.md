# HUD du partenaire

## Panneau Windows (Eden et Ryujinx)

Dans les paramètres du lanceur, le bouton « Panneau partenaire… » ouvre les réglages : affichage en jeu, pseudonyme envoyé par chaque joueur, alias local facultatif, taille (70 à 150 %), position horizontale et verticale (en % de l’image) et opacité (40 à 100 %). Garder le lanceur ouvert pendant la partie. Le panneau donne le nombre de cœurs et le maximum, la distance à vol d’oiseau en mètres, le cap cardinal, la connexion et le statut de réanimation. « Réanimé » reste visible quelques secondes après un sauvetage. Le panneau se ferme avec la fenêtre de jeu qu’il suit.

**Pseudonymes.** Le pseudonyme (24 caractères au plus, UTF-8) est écrit en hexadécimal dans la configuration du module (`nickname_hex=`). Après `WELCOME`, le module l’envoie au relais par la ligne facultative `NICK <hex>`. Le relais vérifie l’UTF-8, rejette les caractères de contrôle et les noms trop longs, puis le diffuse sous la forme `NICK <id> <hex>`, y compris au joueur qui arrive plus tard. Un ancien relais ignore cette ligne, donc le protocole reste en version 7. Le nom appartient à la connexion et disparaît au départ du joueur. Un alias local (`PartnerHudName`, `PartnerHudSecondName`) reste prioritaire. Sans alias ni pseudonyme, le panneau affiche le numéro du joueur.

**Affichage.** Le lanceur réserve un port UDP sur `127.0.0.1` par fenêtre et indique ce port au module du profil. Le jeu envoie des instantanés et le pseudonyme reçu au panneau. Le panneau expire si les données s’arrêtent et se masque dans les menus, sur la carte et pendant les cinématiques. Il s’affiche quand la fenêtre de jeu a le focus, ou, en duo local, quand le focus est sur l’autre fenêtre de jeu du même lanceur. Il se masque si la fenêtre est réduite. Le rendu Windows a été retenu après l’essai infructueux du texte de l’horloge.

Vérifié en jeu : Eden en fenêtré ([captures dans Ruta](evidence/2026-12-07_hud-partenaire_eden.md)) et Ryujinx 1.3.3 en fenêtré avec le module de production ([pseudonymes et fermeture](evidence/2026-12-07_hud-pseudonyme_ryujinx-production.md)). Le plein écran exclusif, les écrans à mise à l’échelle différente et l’intégration au layout natif, l’affichage au-dessus de Link et les pings restent ouverts.

## Historique du layout natif

Étude en lecture seule du 2026-12-06 (GPT Plus, relue par l’agent principal). Les adresses sont des décalages depuis `main` 1.9.0 ; elles sont des pistes tant qu’aucun essai sous Eden ne les a validées.

## Existant (vérifié dans le code)

- Partenaire sur la carte et la mini-carte : tampon natif (`map_marker.cpp`), déjà vu sur la mini-carte à 55 m et sur la carte à ~440 m (NOTES §5.50).
- Cœurs : alerte ponctuelle dans le bandeau d’information quand le partenaire est bas (`status.cpp`, `notify.cpp` : `+0xe7a780`, crochet `+0xe84870`). Ce bandeau est trop lent et trop occupé pour un indicateur permanent.
- Réanimation par le partenaire (`revive.cpp`), voyage rapide en groupe, lissage du personnage distant : présents.
- Aucun chat n’a été trouvé dans le code du plugin, du relais ni du launcher.
- 2026-12-07, nouvelle recherche après l’indication du mainteneur qu’un chat existe : toujours aucun.
  - Recherche des mots « chat » et « tchat » dans les sources Python, C++, PowerShell et C# de toutes les branches locales et distantes (`main`, `codex/*`, `prodiges`, `sauvegarde-historique-complet`, `wip/enemy-pos-convergence`, `origin/main`), dans les worktrees `wt/` et `codex-partage/`, et dans l’historique des messages de commit.
  - Le relais n’a aucun type de message texte libre : ses lignes sont en ASCII, avec des champs typés.
  - Seuls messages affichés en jeu : les bandeaux du module (repas partagé, partenaire en danger, réanimation), qui ne sont pas saisis par le joueur.
  - Rien n’a été recréé. Si ce chat est dans un autre dépôt ou un outil externe (Discord, par exemple), il faut en indiquer l’emplacement.
- 2026-12-12, nouvelle recherche demandée (section HUD/chat) : toujours aucun chat. Elle a porté sur main et `feature/multiplayer-4`, sur les worktrees `wt/aoc`, `wt/relay` (modifications non commitées comprises) et `wt/mp4-launcher`, et sur les fichiers `relay.py` et `ruta_aim.py` du dossier `Documents\ChatGPT\Zelda coop`. Comme demandé, aucun second système n'a été créé. L'adaptation à quatre joueurs attend que l'emplacement du chat soit indiqué.

## Pistes classées (rapport coût / risque / rendu)

1. **Distance et direction** : garder le tampon natif et afficher la distance dans un élément voisin. Gestionnaire de marqueurs `+0x1e17ef8`, ajout `+0xd8aaa0`, déplacement `+0xd7b528`, conversion monde → carte `+0xdc2a20`, `N_MiniMap_00` cherché à `+0xdef350`. Effort faible à moyen, risque faible.
2. **Cœurs du partenaire** : élément d’interface propre au mod, sur le modèle natif de la jauge de cœurs de Link loup (`LayoutMsg/WolfLinkHeartGauge_00`). Premier essai : un cœur fixe et « 2¾ / 3 », relié à une perte d’un quart de cœur de J2, disparition à la déconnexion.
3. **Pseudonyme au-dessus du personnage** : ancrage par `MainScreen3D_00` ; la bulle de parole des PNJ (`Message3D_00`, `Pa_Balloon_00` vers `+0xe04e14`) relancerait des animations ou concurrencerait les PNJ. Entrée 1.9.0 utilisable pour `CoopPlayer` encore à établir.
4. **Ping partagé** : observer la pose native d’un repère (menu de carte `+0xd8ac88` → `+0xdc2ac4` → `+0xd8a960`, table `+0x16d9f78`, icônes 37–41 de catégorie `0x16`, activation `+0xd8abd8`, aussi appelée par le chargeur `+0xd8b6b8`), transmettre un ping temporaire (auteur, identifiant, carte, XYZ, durée) et l’afficher par un marqueur détenu par le mod, jamais écrit dans la sauvegarde.
5. **Dessin direct** (`sead::TextWriter`, `PrimitiveDrawer`) : à éviter, aucun point de dessin 1.9.0 validé.


## Essai à deux sous Eden du texte natif de l’horloge (2026-12-06)

La routine de l’écran principal 1.9.0 à `main+0xe21e00` met à jour `T_Time_00` par
`main+0xe849a0`. La sonde de développement, placée à `+0xe21f28`, a construit un texte
avec l’identifiant du partenaire, ses cœurs et sa distance. Le journal des deux fenêtres
confirme le passage dans le crochet et le calcul des valeurs (`J1 1/4 0m` et `J2 1/4 0m`).
Les captures en jeu montrent que l’horloge devient vide sous cette substitution. Le rendu
du panneau et le maintien de l’heure ne sont donc pas validés. La sonde est conservée
localement avec les captures dans `build/rc2-hud-layout-probe/`. Le développement du panneau
indépendant du texte de l’horloge se poursuit à partir de la mini-carte native.


## Comparaison des voies pour un panneau indépendant

- **Élément du layout natif**. Ajouter un panneau propre au mod dans `MainScreen_00`,
  près de `N_MiniMap_00`, permettrait de suivre la visibilité et les transitions natives.
  La recherche du conteneur de mini-carte à `main+0xdef350` couvre un élément déjà
  chargé. La création, l’attachement et la libération d’un nouveau panneau en 1.9.0
  restent à établir avant un essai du cycle jeu, menu, chargement et cinématique.
- **Dessin dans une passe d’interface**. Un point de dessin séparé permettrait de
  positionner un panneau sans modifier le layout. Cette voie dépend d’un contexte de
  dessin et d’une police accessibles dans le module utilisé par BOTW 1.9.0, ainsi que
  d’un contrôle explicite de la visibilité. Aucun appel de dessin vérifié en jeu
  n’est disponible pour l’instant.

### Vérification statique sur le module 1.9.0

À `main+0xdef350`, le jeu charge la chaîne `N_MiniMap_00` à
`main+0x15cce84`, appelle le chercheur virtuel du layout (entrée `+0x60`),
puis range le pointeur retourné dans l’écran principal à `+0x3650`.
Cette routine donne un point d’observation du conteneur pendant sa création.
Le cycle de vie d’un panneau ajouté reste à vérifier sous Eden.

La table de symboles dynamiques de `main` ne contient ni `TextWriter`,
ni `PrimitiveDrawer`, ni `DrawContext`, ni `TextBox`. La piste du dessin
direct exige encore de localiser ces appels dans le code ou d’examiner
les exports du SDK chargé avec le jeu.

Le premier essai visuel du panneau indépendant doit conserver visibles l’horloge et
la mini-carte. Les deux options conservent les repères natifs déjà utilisés par le mod.
