# Panneau partenaire et pseudonymes sous Ryujinx (module de production)

Essai du 2026-12-07 sur deux instances Ryujinx 1.3.3 (Vulkan, fenêtré, 1×) lancées par le code du lanceur (`Setup.StartGame`, harnais local `LauncherHudSmoke`). Les profils `t_ruta_walk_benchmark_1` et `_2` chargent les points coop de Ruta au deuxième terminal. Le module installé est le build de production `nickname-final-production` (aucune option d’essai). Le relais est `tools/relay.py` du dépôt, protocole v7. Les sauvegardes solo ne sont pas touchées.

Réglages du harnais : pseudonyme envoyé par J1 « Éclat de l’eau », par J2 « Orée », taille 125 %, position 47 % / 75 %, opacité 84 %. Aucun alias local.

- Le lanceur réécrit `botw-coop.txt` avec `desktop_hud_port=` et `nickname_hex=` pour chaque profil.
- J2 voit « Éclat de l’eau », 1 cœur sur 4, 3 m au sud. J1 voit « Orée », 4 cœurs sur 4, 3 m au nord. Les deux panneaux sont affichés en même temps, le focus étant sur J2. [Capture J1](2026-12-07_hud-pseudonyme-j1_ryujinx-production.png) · [Capture J2](2026-12-07_hud-pseudonyme-j2_ryujinx-production.png)
- Fermeture de J1 : son panneau disparaît, le relais annonce le départ et le panneau de J2 passe à « Partenaire — Hors ligne ». [Capture J2](2026-12-07_hud-hors-ligne-j2_ryujinx-production.png)
- Fermeture de J2 : son panneau disparaît et le harnais se termine.

Correctifs apportés pendant l’essai :

- Le panneau de la fenêtre sans focus restait caché en duo local. Il reste maintenant affiché tant que le focus est sur l’autre fenêtre de jeu du même lanceur.
- Un pseudonyme effacé ou un panneau désactivé laissait l’ancienne ligne dans `botw-coop.txt`. Le lanceur réécrit toujours ces deux lignes.
- La fenêtre de mise à jour de Ryujinx bloquait le chargement des profils d’essai. Elle est désactivée dans ces deux profils.

Limites : l’écran titre a été franchi par des appuis clavier envoyés à la fenêtre, le module de production n’ayant pas de pilote. Le plein écran exclusif et une mise à l’échelle Windows différente de celle du poste n’ont pas été essayés.
