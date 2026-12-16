# Questions ouvertes — Phase 0

Toutes les réponses ci-dessous sont inconnues tant qu'une preuve ou une décision explicite ne les accompagne pas.

## Environnement et nœuds
1. Quels PC constituent les nœuds réels (PC-A / PC-B / PC-C) et quel rôle est attribué à chacun ?
2. Quels OS, architectures CPU/GPU, RAM, VRAM et espaces disque sont disponibles ?
3. Quelles versions de DeepSeekHarness, Antigravity, runtimes et modèles sont installées ?
4. Pour chaque modèle, l'interface est-elle API, runtime local, application graphique ou session manuelle ?
5. Quelles tâches peuvent être automatisées de façon supportée, et lesquelles nécessitent une intervention humaine ?

## Réseau et sécurité
6. Quelle route réseau est autorisée entre les nœuds : LAN, VPN ou autre ?
7. Quelles identités de service et permissions existent déjà ?
8. Où se trouvent les répertoires staging et les données canoniques ?
9. Quel mécanisme hors bande est prévu pour les GO humains ?
10. Quelles exigences de sauvegarde, rétention, RPO/RTO et restauration s'appliquent ?

## Données et fournisseurs
11. Quelles sources Polymarket, RPC/on-chain et fournisseurs de données sont déjà accessibles ?
12. Un accès Bubblemaps est-il prévu, et avec quelles limites contractuelles ?
13. Quels actifs, chaînes, marchés et horizons sont prioritaires ?
14. Quelles données peuvent être conservées localement et pour combien de temps ?

## Gouvernance et produit
15. Qui exerce les rôles HUMAIN, MAIN-LEAD et MAIN-AUDIT en pratique ?
16. Quelle topologie indépendante est acceptable pour 1M, 2M et le Board ?
17. Quels seuils de criticité et critères HIGH_STAKES sont retenus ?
18. Quelles règles de résolution des forecasts seront utilisées par classe de marché ?
19. Quelles décisions de la roadmap v2.0.0 le propriétaire souhaite-t-il approuver, modifier ou rejeter ?

## Dépôt
20. La PR #2 doit-elle être fusionnée après revue ? Elle est actuellement ouverte et non fusionnée.
21. La protection de `main` doit être vérifiée par un administrateur GitHub ; l'intégration de lecture n'a pas accès à cet état.
