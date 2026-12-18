# PHASE-DEV-038 — Board Red Team / Fact-Checker / Risk Officer

**Statut :** IN_PROGRESS — implémentation GitHub publiée, validation CI en attente  
**Branche :** `ai/PHASE-DEV-038-board-role-views`  
**Base empilée :** `ai/PHASE-DEV-037-operations-audit-ui` ([PR #13](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/13), non fusionnée)  
**PR DEV-038 :** [#14](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/14), base = branche DEV-037  
**Dépendance :** DEV-037 ; ne pas fusionner cette phase avant intégration de sa base.

## 1. Objectif
Donner à HUMAIN/MAIN-LEAD une lecture séparée des éléments de revue Board :
- Red Team : challenges, gravité, justification, preuves, reviewer, statut et résolution.
- Fact-Checker : assertions et contre-preuves, source déclarée et statut de preuve.
- Risk Officer : facteurs de risque, gravité, description, mitigation et conditions d'invalidation.

Les vues sont strictement read-only. Elles n'ajoutent aucune action d'exécution, d'approbation GO, de clôture de délibération ou de synthèse.

## 2. Constat de données
Le modèle contient `Challenge`, `FactCheck`, `RiskReview`, `KeyClaim`, `CounterEvidence`, `RiskFactor` et `InvalidationCondition`.
- Les challenges sont stockés dans `board.db`, avec reviewer, statut et résolution.
- Les claims et counter-evidence peuvent être portés par les opinions.
- Les risk factors et invalidation conditions n'étaient pas tous sérialisés dans `Opinion.to_dict()` ni restaurés par `BoardStore`.
- Les objets `FactCheck` et `RiskReview` formels ne disposent pas encore de tables de persistance ni d'endpoints dédiés.

Cette phase rend les données existantes visibles et traçables ; elle n'invente pas de revue formelle lorsqu'aucun enregistrement n'existe.

## 3. Implémentation
- Extension de la sérialisation des opinions pour inclure contre-preuves, conditions d'invalidation et facteurs de risque.
- Restauration de ces éléments par `BoardStore` afin d'assurer le round-trip SQLite.
- Extension de `GET /api/deliberations/<id>` pour exposer les opinions et challenges structurés et un indicateur explicite de couverture/persistance.
- Trois panneaux UI dédiés Red Team, Fact-Checker et Risk Officer, alimentés par le détail de délibération.
- Rendu des valeurs distantes via création DOM et `textContent`; aucun HTML distant injecté.
- Aucun endpoint mutatif supplémentaire et aucune modification des règles d'autorisation.

## 4. Sécurité et limites
- Les vues sont read-only et réutilisent l'authentification existante.
- Les champs affichés proviennent du stockage Board ; ils sont considérés comme données non fiables.
- La vue Fact-Checker expose les statuts de preuve déclarés dans les claims, pas une certification indépendante.
- La vue Risk Officer expose les facteurs déclarés dans les opinions, pas un `RiskReview` formel.
- La persistance des objets `FactCheck` et `RiskReview` est reportée à une phase distincte, qui devra définir rôles autorisés, identité reviewer, horodatage, statut et immutabilité/historique.

## 5. Tests
- Round-trip SQLite des facteurs de risque.
- API détail de délibération : claims, contre-preuves, risques, challenges, reviewer/résolution et indicateurs de persistance.
- Présence des trois panneaux et absence d'injection HTML.
- Suite complète + CI GitHub attendues ; aucun test local exécuté par MAIN-LEAD.

## 6. Garde-fous
- Pas de merge, pas de modification de `main`, pas de déploiement.
- PR empilée sur PR #13 ; ne pas retargeter vers `main` avant merge de DEV-037.
- Pas de nouvelle capacité mutative, d'approbation ou d'exécution.
