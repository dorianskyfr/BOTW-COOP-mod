# Parcours de Vah Ruta sur deux émulateurs

Essai du 7 décembre 2026 sur un seul PC, Ryzen 5 5600X, RTX 3070 et 32 Go de RAM. Deux instances locales par essai, successivement sous Eden 0.2.1 puis Ryujinx 1.3.3. BOTW 1.9.0, Vulkan, console en mode docké à l’échelle 1×.

Les quatre instances utilisent le même module de développement et les deux copies exactes du point au deuxième terminal. Le journal de Ryujinx confirme les révisions 9 et 8. Son relais vide reçoit le drapeau du deuxième terminal. Voir les [sommes des points](2026-12-06_ruta-second-terminal_eden.log).

Les deux joueurs suivent les mêmes étapes, de l’entrée de Ruta au seuil de la petite roue par la rampe extérieure. La fin du parcours ajoute sept allers-retours sur le seuil. Eden termine en 59,0 s et 58,0 s. Ryujinx termine en 58,5 s et 57,5 s. Les durées partent après l’entrée en jeu.

| Émulateur | Joueur | FPS sur les fenêtres conservées | P95 des intervalles | Plus grand intervalle | Coût moyen du module par image |
|---|---:|---:|---:|---:|---:|
| Eden | J1 | 28,5–29,9 | 36,10–38,65 ms | 310,6 ms | 0,77–0,90 ms |
| Eden | J2 | 28,7–29,9 | 33,91–36,25 ms | 286,9 ms | 0,17–0,97 ms |
| Ryujinx | J1 | 25,4 | 68,57 ms | 635,2 ms | 1,81 ms |
| Ryujinx | J2 | 27,2–29,3 | 39,04–45,74 ms | 1 018,8 ms | 1,52–1,62 ms |

| Émulateur | Joueur | CPU en cœurs équivalents | Moteur GPU 3D | RAM résidente | RAM privée | VRAM dédiée |
|---|---:|---:|---:|---:|---:|---:|
| Eden | J1 | 2,22 | 34 % | 6 198 Mio | 7 246 Mio | 1 052 Mio |
| Eden | J2 | 1,96 | 21 % | 6 207 Mio | 7 376 Mio | 1 200 Mio |
| Ryujinx | J1 | 2,43 | 21 % | 7 651 Mio | 4 213 Mio | 698 Mio |
| Ryujinx | J2 | 2,38 | 18 % | 7 640 Mio | 4 134 Mio | 644 Mio |

Les fenêtres de 900 images viennent du module. La première peut recouvrir une partie du chargement ou de l’attente initiale. Il y a deux et trois fenêtres pour les deux joueurs sous Eden, une et deux sous Ryujinx. Les ressources indiquent la médiane de onze relevés par joueur, dix pour le CPU. Les compteurs GPU sont ceux de Windows par processus.

Eden présente des intervalles plus réguliers sur cet essai. Les deux émulateurs suivent un parcours de durée comparable. Le coût inclut le module de développement employé pour le pilotage. Les caches des émulateurs et leurs modes de présentation restent propres à chaque installation. Les combats, sanctuaires, voyages rapides, transferts, reconnexions, l’endurance en build de production et la recherche de fuites restent à mesurer sur un parcours prolongé.
