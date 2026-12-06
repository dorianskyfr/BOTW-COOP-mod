# Transactions d’objets et sauvegardes coop

## Ce que le code peut garantir aujourd’hui

Le numéro de l’objet lâché est attribué en mémoire par le module. Le relais réutilise les identifiants de joueur libérés et transmet les annonces `GDRP`, `GPCK` et `GIFT` sans les journaliser. Le module réconcilie les ramassages simultanés à partir de la copie locale et d’un historique court. Un chargement efface cet historique et les acteurs qui y sont associés. [Chemin des objets](../plugin/overlay/source/program/weapons.cpp) · [Relais](../tools/relay.py).

`SavePouchToGameData` reporte l’inventaire en mémoire dans les données du jeu. Le succès de cette fonction ou l’envoi de `GPCK` ne prouve pas l’écriture durable d’un point de sauvegarde. La protection de `save:/coop/` est déjà en place. Il reste à observer l’achèvement d’une sauvegarde du jeu et à identifier le point chargé avant toute réconciliation. [Inventaire](../plugin/overlay/source/program/game.cpp) · [Sauvegardes](../plugin/overlay/source/program/saves.cpp).

## Contrat proposé

- Attribuer une identité durable à la partie coop et à chaque profil. Le relais utilise un identifiant unique de transfert et lie ce dernier aux deux profils et aux caractéristiques de l’objet. Un identifiant de connexion reste un identifiant de routage.
- Enregistrer l’intention au relais avant d’accepter la remise. Une copie au sol peut guider le partenaire pendant cette étape. Elle ne doit pas pouvoir ajouter un second exemplaire à l’inventaire.
- Confirmer le débit après une sauvegarde réussie qui associe l’identifiant du transfert à la révision du profil donneur. Le relais garde alors l’objet en dépôt. Il enregistre durablement une seule attribution au receveur avant d’autoriser le retrait.
- Confirmer la livraison après une sauvegarde réussie du crédit chez le receveur. Une confirmation répétée est idempotente et retourne l’état enregistré. Une retransmission seule ne crédite aucun inventaire.
- Lors d’un chargement, faire correspondre le point choisi et ses marqueurs de transfert avant d’autoriser les nouveaux échanges. Une révision antérieure au débit ou au crédit se traite comme un état à réconcilier. Si le jeu ne permet pas de reconnaître l’exemplaire ou de distinguer deux objets identiques, garder le dépôt récupérable et demander une résolution explicite de la divergence.

Le relais peut persister chaque transition dans une transaction SQLite et répondre après son commit. Cela rend ses décisions durables indépendamment du jeu. Le module doit encore prouver le lien entre le marqueur local, l’inventaire et l’engagement de la sauvegarde. Un journal indépendant des fichiers du jeu peut aider à diagnostiquer une coupure. Seul, il laisse une fenêtre entre l’écriture de l’inventaire et celle du marqueur. Ce chemin ne doit pas être utilisé pour recréditer automatiquement un objet.

## Ordre d’intégration

1. Instrumenter en développement la génération du point coop, le résultat de l’engagement et l’identification du point chargé. Relever les fichiers et leurs empreintes après sauvegarde, arrêt et restauration d’un point antérieur.
2. Tester le journal du relais avec deux profils stables et des messages réessayés. Simuler l’arrêt avant et après chaque transition, deux demandes concurrentes et l’attribution d’un même identifiant réseau à un autre profil. À ce stade, le journal n’a aucun effet sur le jeu.
3. Raccorder le débit et le crédit au premier type d’objet dont l’identité peut être vérifiée dans la sauvegarde. Activer le chemin transactionnel uniquement après négociation de la capacité chez les deux joueurs. Garder les anciennes sessions compatibles avec le protocole qu’elles utilisaient.
4. Rejouer sous Eden un rechargement du donneur avant le lâcher, un rechargement du receveur avant le ramassage, les deux ramassages au même instant, une déconnexion à chaque phase et un arrêt brutal du relais. Une transaction réussie doit toujours laisser une seule attribution durable. En cas de divergence non résolue, l’objet doit rester récupérable sans écriture sur les sauvegardes solo.

## Implémenté (2026-12-06)

Étape 2 de l’ordre d’intégration : [journal du relais](../tools/coop_ledger.py), ses [essais](../tools/test_coop_ledger.py) et les essais de bout en bout de `ledger_tests` dans [test_relay.py](../tools/test_relay.py). Le protocole des lignes `PROF`, `TX*` et `CAP TXN` est décrit en tête de `LedgerProtocol`. Le journal n’a encore aucun effet sur le jeu : le plugin n’envoie pas `PROF`.

Le relais traite les écritures SQLite dans sa boucle principale. Un commit en synchronisation complète prend quelques millisecondes ; les transferts sont rares, mais un essai prolongé doit le confirmer.
