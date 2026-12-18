# PHASE-DEV-037 — Console Operations & Audit

**Statut :** IN_PROGRESS — implémentation GitHub publiée, validation CI en attente  
**Branche :** `ai/PHASE-DEV-037-operations-audit-ui`  
**Base :** merge DEV-036 / PR #12, `f658e160fe91e9c6082929672c1daf07274c6afe`  
**PR :** [#13 — Console Operations & Audit](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/13)

## 1. Constat vérifié

La console actuelle comprend déjà les écrans Dashboard, Agents, Tâches, Exécutions, Messages & Décisions, Modèles, Erreurs, Validations humaines, Board, GO et Nœuds.

Le backend possède :
- `GET /api/audit` dans `src/aladdino/api/server.py` ;
- `AuditJournal` dans `src/aladdino/orchestration/audit_journal.py`, avec stockage SQLite séparé et méthode `list(limit=200)` ;
- des événements d'audit partiellement présentés dans la vue Messages, sans console dédiée.

Le besoin n'est donc pas de recréer un backend d'audit. Il s'agit de rendre l'information exploitable dans une interface Operations/Audit dédiée et sûre.

## 2. Objectif produit

Permettre à HUMAIN et MAIN-LEAD de répondre rapidement à :
- Le système est-il sain ? Quels agents/tâches/exécutions sont bloqués ou en erreur ?
- Quelles opérations ont été demandées, avec quel rôle, quelle cible, quel résultat et quel GO ?
- Quelle est la chronologie d'un incident ou d'une décision ?
- Quelles preuves sont disponibles et quelles données restent inconnues ?

La console doit être **strictement consultative**. Elle ne doit pas introduire de capacité d'exécution, de validation GO, de modification d'agent, ni de contournement de l'authentification.

## 3. Périmètre fonctionnel

### A. Operations
- Une vue de synthèse distincte du Dashboard si cela apporte une réelle valeur ; sinon, enrichir le Dashboard existant plutôt que dupliquer les cartes.
- État des agents et de leurs rôles, tâches par statut, exécutions récentes, erreurs, validations humaines en attente, opérations enregistrées.
- Filtres de période/statut si les API existantes le permettent sans requêtes non bornées.
- Liens internes consultatifs vers les vues Agents/Tâches/Exécutions/Validations.
- États explicites : chargement, vide, erreur, données de démonstration.

### B. Audit
- Onglet dédié « Audit » et navigation accessible.
- Utiliser d'abord `GET /api/audit` existant ; ne pas créer un second journal.
- Liste chronologique stable : date, operation_id, rôle, GO, cible, résultat.
- Détail repliable d'un événement ; `detail` est aujourd'hui une chaîne JSON dans le retour du journal, à traiter explicitement.
- Filtrage par date, operation_id, rôle, résultat et cible ; pagination bornée.
- Afficher clairement les champs absents/legacy sans les inventer.
- L'export n'est pas obligatoire ; si proposé, export local explicite, filtré, expurgé et sans secret.

### C. Sécurité et robustesse
- Considérer tout contenu issu de SQLite/API comme non fiable.
- Construire le DOM avec `textContent` et API DOM sûres ; ne jamais interpoler de détails d'audit dans `innerHTML`.
- Examiner `detail_json` et ajouter une expurgation côté serveur si des champs sensibles peuvent s'y retrouver. Ne pas se contenter de masquer visuellement un secret.
- Paramètres validés, limites de page strictes (maximum 100), tri stable (timestamp + event_id), aucune requête non bornée.
- Préserver CSP et le mécanisme `X-Node-Token` existant. Ne pas déplacer le token vers URL, DOM, export, logs ou nouvel espace de stockage.
- Pas de CDN, script distant ou dépendance UI externe.
- Ne pas élargir les origines CORS ni exposer le serveur au réseau.

## 4. Hors périmètre explicite

- Toute action mutative depuis la console Operations (basculer agent, relancer tâche, exécuter opération, approuver/refuser GO).
- Nouvelle gestion de rôles ou de permissions.
- UI Board Red Team / Fact-Checker / Risk Officer et reproduction de délibération (DEV-038).
- File d'attente/retry de rôle (DEV-039).
- Transport inter-nœuds, mTLS, HELLO/CAPABILITIES, retry/DLQ (DEV-040, bloqué par Q-03/Q-05).
- Refonte de l'authentification navigateur.

## 5. Critères d'acceptation

- [ ] Une vue Operations/Audit dédiée est accessible depuis la navigation.
- [ ] La synthèse Operations utilise les endpoints existants et n'affiche pas de statut inventé.
- [ ] Audit est alimenté par `GET /api/audit`, sans journal parallèle.
- [ ] Filtres et pagination sont validés côté serveur ; page size bornée à 100 au maximum.
- [ ] Ordre stable et pagination cohérente lorsque plusieurs événements partagent le même timestamp.
- [ ] Détail JSON affiché de manière sûre, avec états malformed/legacy.
- [ ] Les secrets/tokens/credentials ne sont pas renvoyés dans les détails ni dans les exports ; tests de redaction.
- [ ] Protection XSS testée avec payloads hostiles dans operation_id, target et detail.
- [ ] CSP et X-Node-Token restent actifs ; aucune nouvelle action mutative.
- [ ] UI responsive et clavier ; états loading/empty/error/demo traités.
- [ ] Tests ciblés API et UI, non-régression ; suite complète exécutée localement avec compte exact.
- [ ] CI GitHub verte sur le HEAD final de PR.
- [ ] TASKS, PROJECT_STATE, AI_HANDOFF et ROADMAP_COVERAGE synchronisés avec les preuves.

## 6. Approche technique conseillée

1. Vérifier le contrat réel de `GET /api/audit` et ses tests existants avant de le modifier.
2. Ajouter pagination/filtres au backend uniquement si nécessaire, avec paramètres validés et limites strictes.
3. Garder la vue Operations en lecture seule ; réutiliser les endpoints déjà présents.
4. Ajouter un écran Audit dans `index.html` et le rendu/bindings dans `app.js`.
5. Ajouter tests de contrat API, bornes, tri, XSS/redaction et tests UI adaptés au dispositif actuel.
6. Revoir la gestion du token existante uniquement pour s'assurer qu'aucune donnée sensible n'est exposée par la nouvelle UI ; ne pas changer le protocole d'auth.

## 7. Livrables

- Modifications ciblées de `src/aladdino/ui/static/index.html`, `app.js`, et `styles.css` si nécessaire.
- Modifications serveur limitées à l'API audit si pagination/filtrage/redaction sont nécessaires.
- Tests ciblés dans `tests/test_dev037_operations_audit.py` ou fichiers cohérents avec les conventions.
- Cette fiche mise à jour avec résultats réels.
- TASKS, PROJECT_STATE, AI_HANDOFF et ROADMAP_COVERAGE mis à jour.
- Commit(s) sur la branche dédiée ; PR après tests.

## 8. Rapport final DSH

Fournir uniquement :
- commits et fichiers touchés ;
- fonctionnalités livrées ;
- endpoints et paramètres ajoutés/modifiés ;
- tests ciblés et suite complète (résultats exacts) ;
- vérifications sécurité XSS/redaction/CSP/auth ;
- limites restantes ;
- état du working tree ;
- confirmation aucune fusion, aucun changement main, aucun déploiement.



## 8. Implémentation publiée — 2026-12-18

- Vue Operations read-only : état API, agents, tâches par statut, exécutions consultées, erreurs, validations en attente et opérations enregistrées.
- Vue Audit : filtres opération/résultat/rôle/cible/période, pagination de 50 éléments, détails repliables.
- API : limite stricte 1–100, offset 0–10000, validation ISO avec fuseau, tri stable `ts DESC, event_id DESC`, total et indicateur `has_more`.
- Sécurité : SQL paramétré, parsing JSON défensif, expurgation serveur des clés sensibles et des valeurs Bearer, rendu DOM par `textContent`, CSP inchangée, aucune action mutative.
- Tests ajoutés : filtres, cible exacte, pagination/ordre stable, expurgation, JSON malformé, bornes de paramètres et présence des vues UI.
- **Validation :** aucun test local exécuté par MAIN-LEAD ; tests DEV-037 et suite complète en attente de CI GitHub sur la PR #13.
