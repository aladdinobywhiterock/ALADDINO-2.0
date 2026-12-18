# PHASE0-001 — Réconciliation des preuves et lacunes

- **Référence canonique examinée :** `main` à `6193c4158c3ce692ed0d9e75f4410820e50dea9c`.
- **Nature du travail :** revue documentaire GitHub uniquement ; aucune machine locale interrogée, aucune commande locale exécutée, aucun benchmark lancé.
- **Conclusion :** PHASE0-001 reste `IN_PROGRESS`. Les rapports Antigravity apportent deux collectes déclarées, mais ne constituent pas une reproduction indépendante MAIN-AUDIT.

## 1. Éléments disponibles et niveau de preuve

| Sujet | État disponible | Qualification / limite |
|---|---|---|
| Poste Windows observé | OS, CPU, RAM, GPU, disques, outils et runtimes décrits dans le rapport PHASE0-001 | `FACT_REPORTED` par Antigravity ; sorties brutes incomplètes dans le rapport initial |
| Relevé complémentaire | RAM, GPU, disques, adaptateurs et routes décrits dans le rapport PHASE0-002 | seconde collecte Antigravity ; pas une contre-vérification indépendante |
| PC-A / autres nœuds | PC-A non confirmé ; autres machines/VM non inventoriées | `UNKNOWN` jusqu'à décision/inventaire humain |
| Permissions locales | compte standard rapporté ; accès à certains fichiers Docker refusé | droits effectifs, ACL et frontières de privilèges non établis ; ne pas contourner les refus |
| Réseau | interfaces et routes observées, aucune connectivité inter-nœuds démontrée | règles firewall, ports autorisés et route approuvée restent inconnus |
| Dépôts / zones | workspace ALADDINO 2.0 signalé sans `.git`, dossiers frères listés | rôle staging/canonique et statut des répertoires à confirmer par le propriétaire |
| Sources externes | Polymarket, RPC/on-chain et Bubblemaps non vérifiés | ToS, licences, fournisseur, quotas et droits d'accès non confirmés |
| Workloads WL-001 à WL-005 | définis, non mesurés | aucune performance ne peut être déduite des instantanés de ressources |
| Menaces | modèle initial versionné | revue MAIN-AUDIT et approbation HUMAIN non consignées |

Les valeurs matérielles et versions détaillées restent dans `PHASE0-001_LOCAL_COLLECTION_REPORT.md` et `PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`. Cette note ne les requalifie pas en faits indépendamment vérifiés.

## 2. Lacunes bloquantes restantes

1. **Reproduction indépendante :** MAIN-AUDIT doit reproduire les constats accessibles, documenter les écarts et qualifier chaque élément `FACT_VERIFIED`, `FACT_REPORTED`, `INFERENCE` ou `UNKNOWN`. Une seconde collecte du même agent ne satisfait pas ce critère.
2. **Périmètre des hôtes :** le propriétaire doit confirmer le rôle de la machine observée et déclarer s'il existe d'autres machines physiques ou VM dans le périmètre. Ne pas déduire PC-A de l'étiquette proposée dans le rapport.
3. **Permissions et frontières :** documenter les comptes, droits effectifs, frontières staging/canonique et règles de pare-feu accessibles en lecture seule. Les refus d'accès restent des limites ; aucun contournement, scan ou élévation.
4. **Dépôts et zones :** attribuer explicitement les rôles legacy/staging/canonique aux répertoires signalés et identifier le dépôt canonique réellement utilisé. Aucune copie, migration ou modification locale n'est autorisée par cette tâche.
5. **Données et contrats :** identifier pour chaque source envisagée le fournisseur, l'API, le réseau/chain_id le cas échéant, les ToS/licences, quotas et droits lecture seule. Aucun compte, secret ou accès de production à inspecter.
6. **Workloads :** soit obtenir une autorisation distincte pour mesurer les cinq workloads sur entrées synthétiques figées, soit documenter pour chacun pourquoi la mesure n'est pas possible et quelles métriques manquent. Les relevés RAM ponctuels ne sont pas une baseline.
7. **Menace et approbation :** MAIN-AUDIT doit revoir le modèle de menace et ses hypothèses ; HUMAIN doit ensuite approuver explicitement le résultat et les risques résiduels.

## 3. Réconciliation avec les décisions et documents existants

- Q-03=A et Q-05=A sont désormais des décisions humaines enregistrées : un hôte avec séparation logique ; variables d'environnement selon le mécanisme existant. Elles ne prouvent pas que le poste observé est le seul hôte et n'autorisent ni réseau réel, ni secrets réels, ni déploiement.
- `NETWORK_MAP.md` contient encore une cible multi-hôtes PC-A/PC-B/PC-C et indique que la topologie est à décider. Cette partie est une cible historique/proposée, pas une architecture approuvée. Elle doit être lue à la lumière de Q-03=A.
- `THREAT_MODEL.md` contient des cases de menaces couvertes liées aux livraisons applicatives. Elles ne valent pas revue indépendante du modèle de menace de Phase 0 ; plusieurs menaces LINK restent non couvertes.
- `ACCEPTANCE_CRITERIA.md` contient des références historiques (Q-03/Q-05 ouvertes, mTLS non implémenté) qui ne reflètent plus les décisions récentes. Les critères non satisfaits — revue/approbation du modèle de menace et preuve réseau approuvée si nécessaire — restent bloquants. Cette note ne modifie pas rétroactivement les critères canoniques.
- `DATA_INVENTORY.md` confirme que les ToS/licences, la rétention, RPO et RTO restent à décider ou vérifier.

## 4. Paquet de preuve attendu pour la clôture

MAIN-AUDIT doit remettre un rapport daté qui contient :
- méthode et périmètre de reproduction ;
- commandes ou sources consultées et sorties non sensibles expurgées ;
- tableau des divergences avec les deux rapports Antigravity ;
- inventaire des hôtes et statut explicite des éléments inconnus ;
- matrice permissions / dépôts / zones / réseau, sans secret ni donnée personnelle ;
- matrice des sources de données et contraintes contractuelles ;
- statut de chaque workload : mesuré sous autorisation, ou non mesurable avec justification ;
- revue des menaces, risques résiduels et recommandation motivée.

HUMAIN doit ensuite confirmer les décisions de périmètre et approuver explicitement le modèle de menace et les critères de sortie.

## 5. Garde-fous inchangés

Cette réconciliation est documentaire. Elle n'autorise aucune installation, modification de poste, lecture de secrets, élévation de privilèges, scan réseau, ouverture de port, connexion inter-nœuds, migration, transaction, écriture canonique, merge, déploiement ou activation LINK. PHASE0-006 reste `PROPOSED` pour l'implémentation de transport sécurisé ; les contrats purs HELLO/CAPABILITIES ne changent pas ces limites.
