# Questions ouvertes — Phase 0

Toutes les réponses ci-dessous sont inconnues tant qu'une preuve ou une décision explicite ne les accompagne pas.

## Environnement et nœuds
1. Quels PC constituent les nœuds réels (PC-A / PC-B / PC-C) et quel rôle est attribué à chacun ?
2. Quels OS, architectures CPU/GPU, RAM, VRAM et espaces disque sont disponibles ?
3. Quelles versions de DeepSeekHarness, Antigravity, runtimes et modèles sont installées ?
4. Pour chaque modèle, l'interface est-elle API, runtime local, application graphique ou session manuelle ?
5. Quelles tâches peuvent être automatisées de façon supportée, et lesquelles nécessitent une intervention humaine ?
6. Le poste Windows décrit dans le rapport Antigravity doit-il être désigné PC-A, ou reçoit-il un autre rôle ? Aucune désignation n'est acquise.

## Réseau et sécurité
7. Quelle route réseau est autorisée entre les nœuds : LAN, VPN ou autre ?
8. Quelles identités de service et permissions existent déjà ?
9. Où se trouvent les répertoires staging et les données canoniques ?
10. Quel mécanisme hors bande est prévu pour les GO humains ?
11. Quelles exigences de sauvegarde, rétention, RPO/RTO et restauration s'appliquent ?

## Données et fournisseurs
12. Quelles sources Polymarket, RPC/on-chain et fournisseurs de données sont déjà accessibles ?
13. Un accès Bubblemaps est-il prévu, et avec quelles limites contractuelles ?
14. Quels actifs, chaînes, marchés et horizons sont prioritaires ?
15. Quelles données peuvent être conservées localement et pour combien de temps ?

## Gouvernance et produit
16. Qui exerce les rôles HUMAIN, MAIN-LEAD et MAIN-AUDIT en pratique ?
17. Quelle topologie indépendante est acceptable pour 1M, 2M et le Board ?
18. Quels seuils de criticité et critères HIGH_STAKES sont retenus ?
19. Quelles règles de résolution des forecasts seront utilisées par classe de marché ?
20. Quelles décisions de la roadmap v2.0.0 le propriétaire souhaite-t-il approuver, modifier ou rejeter ?

## Dépôt
21. La PR #2 doit-elle être fusionnée après revue ? Elle est actuellement ouverte et non fusionnée.
22. La protection de `main` doit être vérifiée par un administrateur GitHub ; l'intégration de lecture n'a pas accès à cet état.


## Compléments issus de PHASE0-002

23. Quel rôle prévu pour les réseaux virtuels VirtualBox Host-Only et WSL/Hyper-V observés sur le poste ? Sont-ils destinés à l'isolation locale, à des tests ou à un autre usage ?
24. Existe-t-il des règles firewall Windows/WSL/VirtualBox qui autorisent ou interdisent les flux entre ces interfaces ? À documenter par une méthode autorisée, sans scan ni modification.
25. Quel est le rôle exact de chacun des dépôts/dossiers frères `ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`, `SANDBOX` et répertoires de test ? Leur contenu reste non inspecté.
26. Qui peut fournir une vérification administrateur de la protection effective de `main` et des règlesets GitHub ?
