# Audit audio de BOTW Coop

Étude du 2026-12-08, faite en lisant le code du module, `tools/build_puppet.py` et la documentation. Aucun son n’a encore été écouté ou enregistré en jeu : chaque point ci-dessous indique s’il vient du code ou d’un essai.

## Ce que fait le module

Le module ne contient aucun code audio. Il ne joue, ne coupe et ne transmet aucun son. Ce qu’un joueur entend dépend des acteurs présents dans sa partie et des liens sonores (SLink) que le jeu leur associe.

| Élément partagé | Comment il apparaît chez le partenaire | Son attendu | Source |
| --- | --- | --- | --- |
| Link du partenaire | Pantin `CoopPlayer`, `CoopPlayer2` ou `CoopPlayerS` | **Aucun son propre** : l’ActorLink a `SlinkUser = Dummy`, et la clé `slink` est retirée de son ActorInfo | `build_puppet.py`, `actor_link()` et l’entrée d’ActorInfo |
| Effets des Prodiges sur le pantin | ELink `Player_GameRom`, XLink `Player` | Effets visuels vérifiés en jeu ; leur son n’a pas été contrôlé | `build_puppet.py` (`player_fx=True`), NOTES |
| Bombes du partenaire | Acteurs natifs `RemoteBomb*` créés localement | Sons natifs de la bombe et de l’explosion | `bombs.cpp` |
| Piliers de Cryonis | Acteur natif `Obj_IceMakerBlock` | Sons natifs | `ice.cpp` |
| Départs de feu | Acteur natif `FireRodLv1Fire` | Sons natifs | `fire.cpp` |
| Ennemis et boss | IA locale dans chaque partie | Chaque jeu joue ses propres attaques ; les sons peuvent différer entre les deux parties | `FIN_DU_JEU.md`, essais Ganon |
| Musique (BGM) | Locale | Chaque partie suit ses propres événements. Le passage de Ganon en seconde phase (`Demo717_0`, `GanonBgm_Start_LatterHalf`) arrive maintenant dans les deux parties au même seuil de vie partagé | NOTES 6.95 |
| Cinématiques | Locales, jamais imposées au partenaire | Audio de la cinématique seulement chez le joueur qui la joue | `cutscene.cpp`, NOTES |
| Bandeaux du module (dialogue annoncé, repas partagé, joueur en danger) | Message du jeu | Aucun son ajouté | `notify.cpp` |
| HUD Windows du partenaire | Fenêtre séparée | Aucun son | lanceur |

## Écarts à traiter

1. **Partenaire muet.** Ses pas, ses attaques, son arc, sa paravoile et sa voix ne s’entendent pas. Piste : donner au pantin l’utilisateur SLink du vrai Link (`GameROMPlayer`). Comme pour l’ELink, l’ActorLink et l’ActorInfo devraient pointer vers le même utilisateur. Il faudra prévoir de la mémoire en plus (comme `CHAMPION_FX_HEAP_EXTRA`) et vérifier que les déclencheurs propres au joueur ne se répètent pas : voix de dégâts, alerte de vie basse, musique de danger. À essayer d’abord dans une variante de développement.
2. **Sons d’ennemis différents d’une partie à l’autre.** C’est une conséquence directe de l’IA locale. Aucun correctif n’est prévu tant que les attaques ne sont pas partagées.
3. **Effets des Prodiges.** Leur son reste à contrôler sur le pantin.

## Variante de développement

Le générateur accepte `--experimental-player-audio` pour `CoopPlayer`, `CoopPlayer2` et `CoopPlayerS`. Le paramètre `SlinkUser` et l’entrée `slink` reprennent la valeur native `GameROMPlayer`. Le tas réserve au minimum les 1 594 312 octets du vrai Link. Les équipements et les autres acteurs conservent leurs références d’origine.

```powershell
& 'build/venv/Scripts/python.exe' -I tools/build_puppet.py build/romfs-1.9.0 build/audio-puppet-slink --experimental-player-audio
```

J’ai généré et relu les deux variantes à partir de la RomFS locale 1.9.0. Les 1 183 fichiers générés avec les options habituelles sont identiques octet pour octet à ceux du générateur précédent. Dans la variante audio, seules les trois entrées du pantin et leur pack portent la nouvelle référence. L’audibilité, l’atténuation et les éventuels sons personnels répétés restent à vérifier par une capture en jeu.

## Vérification en jeu proposée

Deux instances Eden sur la même machine mélangent leurs sons. Pour isoler l’écoute :

1. Baisser à zéro le volume de l’instance J2 dans Eden, garder J1 audible.
2. Enregistrer la sortie audio de Windows (capture en boucle WASAPI) pendant que J2 marche, attaque et lance une bombe à moins de 10 m de J1.
3. Comparer avec un enregistrement où J2 reste immobile. Une différence doit apparaître pour les bombes (son natif attendu), et aucune pour les pas tant que l’écart n°1 n’est pas corrigé.

L’enregistreur de développement `tools/record_wasapi.py` écrit un WAV PCM depuis la sortie WASAPI par défaut. L’option `--device` accepte aussi l’indice d’une sortie en boucle. Utiliser un fichier différent pour chaque mesure.

```powershell
python -m pip install PyAudioWPatch
python tools/record_wasapi.py build/runs/audio-j1-reference.wav --seconds 12
python tools/record_wasapi.py build/runs/audio-j1-mouvement-j2.wav --seconds 12
```

Le premier contrôle du périphérique a produit un WAV stéréo à 48 kHz contenant 48 000 trames pour une seconde. L’acquisition seule ne permet pas d’attribuer un son au pantin.

Ces essais se font sur deux instances locales ; les écoutes sur deux PC reviennent au mainteneur.

## Essai WASAPI sur deux instances Eden du 8 décembre

Les deux profils de test utilisent les trois pantins `GameROMPlayer`. J1 reste immobile sur le Plateau. Sa sortie est active. J2 est muet dans sa configuration Eden. Le premier enregistrement de 21 s contient une plage de référence puis neuf secondes de commandes chez J2. Les positions locales et distantes confirment les déplacements à moins de 3 m et la création de `CoopPlayer` chez J1. Le pantin disparaît lorsque les positions se recouvrent puis réapparaît au passage suivant.

Les deux WAV contiennent chacun 1 008 000 trames stéréo à 48 kHz. Durant le premier essai, le niveau mesuré pendant le déplacement recoupe celui du témoin immobile. Le second déplacement, perpendiculaire au premier, mène J2 hors de la plateforme : sa hauteur passe de 246,4 m à 181,1 m. Les prises confirment l’acquisition de la sortie et l’exécution des commandes en jeu. L’audibilité des pas reste indéterminée.

Les prises locales sont `build/runs/audio-wasapi_pas-j2.wav` et `build/runs/audio-wasapi_pas-stable-j2.wav`. Pour reprendre, choisir un terrain plat avec les deux personnages initialement séparés de quelques mètres, puis comparer le même parcours avec `Dummy` et `GameROMPlayer` chez J1. Les enregistrements restent dans le dossier d’essais local.

## Comparaison Dummy et GameROMPlayer du 9 décembre

Deux instances locales d’Eden chargent `medoh-depart-equipe`. J1 reste immobile sur le terrain de l’Écurie de la Piste des Piafs. J2 est muet dans sa configuration Eden et effectue le même aller-retour suivant l’axe Z. La distance observée va de 3,46 à 4,34 m. L’altitude de J2 varie de 4 cm au plus par prise. Le pantin `GameROMPlayer` alterne `Wait` et `Walk` dans le journal du receveur.

Chaque prise dure 22 s. Les plages de référence précèdent et suivent le mouvement. Les niveaux RMS médians des fenêtres d’une seconde passent de 414,5 à 536,4 avec `Dummy` et de 467,2 à 320,5 avec `GameROMPlayer`. Les plages de niveau se recoupent, et la sortie WASAPI reste la sortie Windows commune. Ces mesures n’isolent pas un transitoire attribuable aux pas du pantin.

Le journal donne les plages, les positions et les empreintes des deux WAV. Les WAV sont conservés localement. Les modes de jeu et les sons autres que les pas restent à vérifier sur ce terrain. [Journal et mesures](evidence/2026-12-09_audio-ab_eden.log)

## Sauts locaux et distants horodatés

Une prise de 27 s utilise le pantin `GameROMPlayer` chez J1 et coupe la sortie de J2. À 6,1 m de distance, chaque joueur effectue trois sauts sur place. Les six sauts font monter Link de 0,677 m. Le journal de J1 confirme ses trois actions natives et les trois animations distantes. L’enregistreur sauvegarde l’instant de départ du flux pour comparer des fenêtres de 20 ms autour des commandes.

Dans la bande de 1 à 8,5 kHz, les trois sauts de Link chez J1 donnent des pics précoces. Les trois sauts du pantin ne reproduisent pas ce motif temporel. Cet essai ne confirme pas l’audibilité du saut distant. Pour la suite, isoler un terrain plus calme et ajouter la bombe distante comme témoin. [Journal et mesures](evidence/2026-12-09_audio-sauts-horodates_eden.log)
