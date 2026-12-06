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

## Engagement des sauvegardes 1.9.0 (analyse GPT Plus en lecture seule, 2026-12-06, à vérifier sous Eden)

Offsets depuis le début de `main` (dump SHA-256 `a0bbb2ce…6295`).

- Fil `SaveMgrThread` initialisé à `0x1151b0c` ; répartiteur `0x1151d58`. Demande de sauvegarde `0x1152054` / `0x11520d4` (`SaveMgr+0x38` = 2, dossier dans `SaveMgr+0x148`), travail de sauvegarde `0x11529e8` (commande 2), chargement `0x1152418` puis `0x1152c4c` (commande 1).
- Écriture : `0xe91b80` → `0xe8fe98` → `nn::fs::WriteFile` (PLT `0x15a0750`) ; fermeture `0xe8fcb8` avec `FlushFile`.
- Engagement : `0xe906d4` appelle `nn::fs::CommitSaveData("save")` à `0xe906f8` (PLT `0x15a07b0`, GOT `0x1d784a0`) et rend `Result == 0`. Échec traité à `0x1155934` (`SaveMgr+0x3c` = 3) ; `SaveMgr+0x38` revient à 0 à `0x1153838`.
- Type de point : `IsSaveByAuto` (CRC32 `4acb5004`) dans `caption.sav` ; horodatage `LastSaveTime_Lower/Upper`. Le numéro physique de dossier sert aux deux types.
- Révision : un compteur coop persistant par profil, au maximum conservé hors du point chargé ; l’horloge et `PlayReport_PlayTime` peuvent reculer.

Liaison des marqueurs, de la plus sûre à la moins sûre : dans le même `game_data.sav` que l’inventaire (format à valider) ; annexe dans `save:/coop/<N>/` écrite et fermée avant le commit natif (même montage, atomicité côté Eden à mesurer) ; annexe engagée après le commit (diagnostic seulement). Un point sans annexe lisible est de provenance inconnue : le plugin envoie `TXU`, le relais ne réconcilie rien et suspend les dons et réclamations de ce profil jusqu’au prochain point identifié.

Étape suivante : traces de développement sur ces fonctions (travail, chemins, écritures, commit), puis arrêt brutal à quatre frontières sous Eden.

## Annexe de transfert (implémentée, vérifiée sous Eden sans objet)

`saves.cpp` écrit `save:/coop/<N>/coop_tx.txt` à la fermeture de `game_data.sav`, avant le commit natif : `COOPTX 1`, profil, révision (compteur `save:/coop/revision.max`, jamais décroissant), puis `D|C <transfert>`. Après un commit réussi et au chargement d’un point, le plugin envoie `TXL`/`TXM`/`TXE` (ou `TXU`) ; la réconciliation du relais confirme ainsi débits et crédits sans message séparé. Les marqueurs ne sont jamais évincés (512 au plus) : un marqueur retiré ferait croire à un crédit perdu.

Condition avant de raccorder un objet : figer la liste des marqueurs à la demande de sauvegarde (`main+0x1152054`), pas à la fermeture du fichier.

## Premier objet raccordé : les matériaux (vérifié sous Eden, 2026-12-06)

Module `plugin/.../transfers.cpp` : un exemplaire de matériau quitte l’inventaire avec le marqueur `D <id> <nom>` et l’intention `TXO` ; le dépôt s’ouvre à la sauvegarde engagée du donneur ; le partenaire réclame (`TXC`), reçoit l’objet avec le marqueur `C`, livré à sa sauvegarde. Rien ne change pendant `SaveBusy()`. Après un chargement, les intentions des débits du point sont renvoyées ; une offre sans marqueur C relance la réclamation ; une attribution antérieure au chargement est abandonnée. Le relais renvoie à `PROF` dépôts et attributions en cours, et livre un objet en dépôt dont un point engagé porte le crédit. Récupération explicite : `tools/ledger_admin.py` (état, historique, résolution).

Vérifié avec deux instances lors de l’intégration : transfert complet, redémarrage, arrêt du relais, du receveur et du donneur. [Journal](evidence/2026-12-06_transferts-objets_eden.log).

## Échanger depuis la manette

Il faut un relais avec journal et un point de sauvegarde coop connu chez chaque joueur. Le lanceur active le journal lorsqu’il installe le module SQLite. Les commandes se font en jeu, hors des menus et des cinématiques.

| Commande | Effet |
|---|---|
| `L + R + ←` ou `L + R + →` | Parcourir les matériaux de son inventaire. Le bandeau affiche le nom et le stock. |
| `L + R + Y` | Proposer un exemplaire du matériau sélectionné. Sauvegarder pour le rendre disponible au partenaire. |
| `L + R + A` | Accepter la plus ancienne offre affichée. Sauvegarder pour confirmer sa livraison. |
| `L + R + B` | Refuser l’offre affichée. Le donneur reçoit un message et le dépôt reste récupérable. |
| `L + R + X` | Reprendre son plus ancien dépôt disponible. Sauvegarder pour confirmer la reprise. |

Un refus retire l’offre de la liste de ce joueur pour sa session. Le dépôt peut reparaître après reconnexion tant qu’il reste disponible. Si l’inventaire ne peut pas recevoir l’objet, l’attribution reste en attente et la livraison attend une sauvegarde portant le crédit. Les matériaux peuvent être proposés par lots. Les armes, arcs et boucliers non équipés se transfèrent à l’unité.

Un rechargement antérieur au débit peut faire réapparaître un exemplaire chez le donneur après livraison. Le relais enregistre alors une divergence et prévient les joueurs. Il ne modifie aucun inventaire pour la résoudre. L’hôte peut examiner le journal avec `tools/ledger_admin.py <journal.sqlite3> etat` et `historique <identifiant>` avant de confirmer la décision avec `resoudre`. L’option `objet_rendu` enregistre une restitution déjà effectuée dans le jeu. `garder_les_deux` enregistre une décision explicite de conserver les deux exemplaires. Sauvegarder les deux parties et conserver une copie du journal avant toute intervention.

## Équipements, lots, parties et solde des marqueurs (2026-12-06)

- **Équipements** : armes, arcs et boucliers non équipés, un exemplaire par transfert ; le débit retire l’exemplaire exact (nom, durabilité, bonus) et le crédit le recrée avec les mêmes caractéristiques. Vérifié sous Eden avec une torche (durabilité 800), un arc, un bouclier et une épée Attaque +10 préparés pour l’essai. Les caractéristiques ont été relues dans les sauvegardes. [Arc, bouclier et bonus](evidence/2026-12-06_arcs-boucliers-bonus_eden.log) [Journal](evidence/2026-12-06_echanges-equipements_eden.log)
- **Lots de matériaux** : L+R+haut/bas règle la quantité (1 à 99, au plus la pile). Un lot de deux Champis silencio a été débité chez J2 puis crédité chez J1, avec un seul transfert confirmé après les deux sauvegardes. [Preuves](evidence/2026-12-06_credit-513-et-lot_eden.log)
- **Parties et rechargement** : chaque marqueur porte sa partie. Un point utilisé avec un autre journal ne rejoue pas ses anciens transferts. Les marqueurs conservent leur quantité, leur durabilité et leur bonus au rechargement. [Vérification sous Eden](evidence/2026-12-06_annexes-rechargees_eden.log)
- **Solde** — Un marqueur présent dans tous les points existants du profil est proposé au relais (`TXS`). La confirmation durable `TXZ` libère la place pour les sauvegardes suivantes. Le jeu doit encore pouvoir vérifier tous ses points après un chargement ancien. Sous Eden, une table remplie de 512 marqueurs synthétiques a été libérée et suivie d’un nouveau débit réel sauvegardé. [Journal et limites](evidence/2026-12-06_solde-512-marqueurs_eden.log)
