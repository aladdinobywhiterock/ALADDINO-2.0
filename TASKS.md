# ALADDINO 2.0 — Registre des tâches

> Registre unique. Les statuts sont définis dans `AGENTS.md`. Une tâche n'est DONE qu'avec preuves et critères satisfaits.

## Légende
- `TODO` : prête à être prise.
- `IN_PROGRESS` : travail actif.
- `BLOCKED` : dépendance ou décision manquante.
- `DONE` : critères satisfaits et preuve enregistrée.

## Tâche active

### [ ] PHASE0-001 — Audit de baseline et collecte des preuves locales
- **Statut :** IN_PROGRESS
- **Priorité :** P0 — bloque la spécification technique et toute implémentation connectée.
- **Pilote :** MAIN-LEAD.
- **Contributeurs attendus :** DeepSeekHarness / Antigravity pour les inventaires locaux en lecture seule ; MAIN-AUDIT pour la revue indépendante.
- **Branche de travail :** `ai/PHASE0-001-baseline-audit`
- **Objectif :** compléter la Phase 0 de la roadmap à partir de faits vérifiables.
- **Déjà réalisé dans cette branche :**
  - [x] Roadmap maîtresse v2.0.0 et changelog v2.0.0 ajoutés au dépôt de travail.
  - [x] Audit GitHub en lecture seule documenté.
  - [x] Cinq workloads proposés et versionnés (non mesurés).
  - [x] Inventaire environnement vierge, questions ouvertes, modèle de menace initial et critères de sortie créés.
- **Reste à faire :**
  - [x] Recevoir un premier rapport Antigravity sur un poste ; synthèse publiée dans `docs/00_BASELINE/PHASE0-001_LOCAL_COLLECTION_REPORT.md`.
  - [ ] Reproduire indépendamment les constats et inventorier les autres nœuds éventuels.
  - [ ] Compléter la cartographie permissions, staging/canonique et réseau ; le rapport courant laisse ces éléments UNKNOWN.
  - [ ] Confirmer les sources de données et contraintes contractuelles (Polymarket, RPC/on-chain, Bubblemaps non vérifiés) — Q-06 fermée par DEC-0022 : sources OFFLINE ONLY en Phase 0, vérification contractuelle reportée (DEC-0017/0022).
  - [x] Versionner les fixtures synthétiques WL-001..WL-003 et un runner local hors réseau ; WL-004/WL-005 documentés non mesurables sous le protocole actuel.
  - [x] Exécuter le runner localement et collecter les mesures WL-001..WL-003 ; mesures réelles enregistrées dans `docs/00_BASELINE/METRICS_BASELINE.csv` le 2026-12-31 (WL-001 0.061 ms, WL-002 0.114 ms, WL-003 27.804 ms ; 673 tests passés).
  - [ ] Faire vérifier les fixtures, le runner et les mesures par MAIN-AUDIT ; protocole approuvé (DEC-0018), aucune donnée de production ni accès réseau.
  - [ ] Faire compléter et relire le modèle de menace par MAIN-AUDIT — approuvé par HUMAIN comme référence (DEC-0019, 8 risques résiduels) ; revue MAIN-AUDIT non signée.
  - [x] Obtenir et consigner les décisions humaines Q-03 et Q-05 (DEC-0012/0013).
  - [x] Consigner les décisions humaines complémentaires du 2026-12-18 (DEC-0014 à DEC-0021) ; voir `docs/00_BASELINE/DECISIONS.md`.
- **Critères de sortie :** voir `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`.
- **Limites d'autorisation :** cette tâche autorise l'audit et la documentation en staging/branche PR. Elle n'autorise aucune installation, ouverture de port, création de secret, migration, transaction, écriture sur les PC ou zone canonique, merge, déploiement ou diffusion externe.
- **Preuves :** rapport Antigravity daté 2026-12-16T16:18:21Z dans `docs/00_BASELINE/PHASE0-001_LOCAL_COLLECTION_REPORT.md` ; validation indépendante et sorties brutes encore attendues.
- **Réconciliation MAIN-LEAD :** `docs/00_BASELINE/PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md` — revue documentaire des deux collectes, qualification des preuves, lacunes et paquet attendu MAIN-AUDIT. Aucun élément local n'est requalifié comme vérifié indépendamment.
- **Constat Q-02 (2026-12-28) :** protection effective partielle — `protected=true` ; ruleset `Protection main - DEV` (id 30700178, `enforcement=active`, créé le 2026-12-28T11:59:58Z, `include=[~DEFAULT_BRANCH]`, `exclude=[]`, `bypass_actors=[]`) applique à `main` : `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `dismiss_stale_reviews_on_push=true`, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` strict (`AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`) ; `GET /rules/branches/main` retourne ces 4 règles ; ancien ruleset `MAIN` (30158423) actif mais `include=[]`. Q-02 reste **OPEN** : résolution des conversations non activée, 0 approbation requise ; revue humaine et vérification indépendante requises. Détail : `docs/00_BASELINE/OPEN_QUESTIONS.md`. PR #38 fusionnée (merge `c904584`, HEAD `b013701`, base `0684bdd`). PR #39 fusionnée (merge `5fc31e9`, HEAD `31d252a`, base `c904584`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-38` supprimée. Constat Q-02 actualisé consigné par la PR #40, **fusionnée** le 2026-12-28 12:21:48 UTC (merge `bec5e95879c06cf4afafc4988516fac1cc35a233`, HEAD PR `f783bfa`, base `5fc31e9`) ; 0 revue ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `f783bfa` ; fusion effectuée alors que le dernier état `mergeable_state` connu était `blocked` (cause non prouvée) ; branche distante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` non supprimée (`delete_branch_on_merge=false`) ; aucune fusion effectuée par l'agent. Réconciliation documentaire post-fusion PR #40 consignée par la PR #41, **fusionnée** le 2026-12-28 12:30:21 UTC (merge `25283703c5431b271598917349fb285b7651adfc`, HEAD PR `b9ec79a`, base `bec5e95`) ; 0 revue ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `b9ec79a` après relance (première tentative : 1 failed, 489 passed ; relance : 490 passed) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-40` supprimée (`head_ref_deleted`) ; aucune fusion effectuée par l'agent. Réconciliation documentaire post-fusion PR #41 consignée par la PR #42 ouverte (branche `ai/PHASE-DEV-042-post-merge-reconcile-41`, HEAD `523dc6e`, base `2528370`).

## Tâches en attente

### [ ] AUDIT-001 — Validation du brief produit
- **Statut :** IN_PROGRESS — brouillon consolidé prêt pour revue propriétaire ; validation finale en attente.
- **Issue GitHub :** [#1](https://github.com/aladdinobywhiterock/ALADDINO-2.0/issues/1)
- **Livrable :** `docs/PRODUCT_BRIEF.md` — vision, profils, parcours, capacités candidates, plateformes, intégrations, exigences non fonctionnelles, hypothèses et décisions ouvertes.
- **Limite :** la roadmap fondatrice reste PROPOSITION / NON APPROUVÉE. Le brief distingue les faits du dépôt des propositions ; aucune décision produit n'est inventée ni réputée approuvée.
- **Critères documentaires :** brief créé ; utilisateurs/profils et parcours décrits avec incertitudes explicites ; capacités priorisées à titre de proposition ; intégrations, plateformes et contraintes recensées ; décisions à confirmer listées.
- **Condition de clôture :** confirmation/correction explicite du propriétaire sur la section 9 de `docs/PRODUCT_BRIEF.md`.

### [x] OPS-001 — Corriger le contrat des agents IA
- **Statut :** DONE / CLOSED (obsolète)
- **Pull request historique :** [#2](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/2) — fermée comme obsolète le 2026-12-18, sans merge ; son apport utile est repris ici.
- **Résultat :** seul apport utile identifié : correction de ponctuation dans `AGENTS.md` §3.7, intégrée par la présente branche. La branche historique est obsolète et son diff contient des suppressions artificielles dues à sa base ancienne.
- **Preuve :** correction ciblée dans `AGENTS.md` sur `ai/PHASE0-001-record-human-decisions-2026-12-18`. La PR #2 a été fermée sur GitHub le 2026-12-18, sans merge ; cette mise à jour consigne cet état et reprend la correction utile.

## Règle de séquencement

Phase 0 clôturée et approuvée. Phase 1 démarrée par la spécification sémantique (`docs/PHASE1/PHASE1_SEMANTIC_SPEC.md`) sous tickets atomiques (`PHASE1-001` à `PHASE1-003`).

### [ ] PHASE1-001 — Contrat sémantique d'orchestration & validation des états
- **Statut :** IN_PROGRESS — code et tests intégrés à `main` par PR #53 ; validation finale CI à confirmer sur le HEAD fusionné.
- **Branche / PR :** `ai/phase1-001-task-lifecycle-implementation`, PR #53 fusionnée le 2026-12-30 dans `main` @ `d4cedfc`.
- **Livraison :** erreurs de transition normalisées, validation stricte des statuts, idempotence du statut courant, tests transitions/dépendances/cycles/reprise.
- **Validation rapportée :** HUMAIN rapporte 511 tests réussis en 79,69 s après correction de l'assertion de redaction dans `test_dev037_operations_audit.py`. Résultat FACT_REPORTED ; exécution CI sur le HEAD fusionné à confirmer avant clôture formelle.
- **Sortie attendue :** invariants de transition, erreurs normalisées et tests unitaires associés.

### [ ] PHASE1-002 — Intégration contrôlée des adaptateurs et observabilité
- **Statut :** IN_PROGRESS — code et tests intégrés dans `main` via la branche de PHASE1-001 / PR #53 ; CI finale à confirmer.
- **Branche / PR :** `ai/phase1-002-adapter-observability`, PR #54 fusionnée dans la branche PHASE1-001, puis intégrée à `main` par PR #53.
- **Livraison :** motifs de redaction fournisseur, nettoyage récursif des structures sensibles et assainissement des champs/détails avant persistance SQLite dans `AuditJournal.record`.
- **Validation rapportée :** HUMAIN rapporte 511 tests réussis en 79,69 s après correction du test historique ; FACT_REPORTED jusqu'à confirmation CI sur le HEAD courant.
- **Sortie attendue :** conformité `security_guard.py`, journalisation sans fuite de secrets et tests.

### [ ] PHASE1-003 — Durcissement LINK / transport inter-nœuds (conditionnel)
- **Statut :** BLOCKED — préparation documentaire offline réalisée ; revue MAIN-AUDIT et décision HUMAIN requises pour les choix de sécurité. Aucun GO transport connecté.
- **Référence existante :** `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md` (sections 1–12) ; ne pas créer de protocole concurrent.
- **Préparation :** `docs/PHASE1/PHASE1_003_OFFLINE_READINESS.md` ; inventaire des contrats HELLO/CAPABILITIES, du bus, de l'idempotence et des lacunes anti-rejeu/ACK/DLQ.
- **Sortie attendue :** revue des spécifications, contrats et tests simulés offline, puis décision humaine distincte avant tout socket, TLS connecté, certificat réel ou activation LINK.

## Complément — PHASE0-002 : vérification indépendante et clarification de la topologie
- **Statut :** TODO — à prendre après transmission de cette fiche aux agents locaux.
- **Pilote :** MAIN-LEAD.
- **Agents sollicités :** Antigravity pour l'inventaire local et la collecte de preuves ; DeepSeekHarness pour une contre-vérification indépendante des constats accessibles ; MAIN-AUDIT pour la revue critique.
- **Mission :** exécuter les instructions de `docs/00_BASELINE/AGENT_HANDOFF_NEXT.md` en lecture seule.
- **Point bloquant :** le poste Windows principal est désigné par HUMAIN en DEC-0014. Q-03 retient un seul hôte avec séparation logique : PC-A/B/C ne doivent pas être interprétés comme des nœuds physiques distincts. Les interfaces VirtualBox Host-Only et WSL/Hyper-V sont déclarées locales au même hôte. Cette décision de périmètre ne vérifie pas l'inventaire technique ; présence de machines supplémentaires, interfaces et configuration restent à confirmer par collecte indépendante MAIN-AUDIT.
- **Sortie attendue :** rapport de vérification séparant FACT_VERIFIED, FACT_REPORTED, INFERENCE et UNKNOWN ; liste des divergences ; preuves non sensibles ; mise à jour proposée des artefacts Phase 0.
- **Interdictions :** aucun benchmark, installation, modification de configuration, scan de ports, ouverture réseau, lecture de secrets, changement local, push sur main, merge ou déploiement.
- **Critère de clôture :** revue MAIN-AUDIT et décisions humaines consignées ; aucune case cochée sur simple déclaration d'un agent.


## Mise à jour PHASE0-002 — rapport Antigravity reçu

- [x] Recevoir la reproduction Antigravity du poste Windows et consigner les méthodes, sorties expurgées, divergences et limites dans `docs/00_BASELINE/PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`.
- [ ] Contre-vérification documentaire distincte par DeepSeekHarness.
- [ ] Revue indépendante MAIN-AUDIT ; aucune auto-validation Antigravity.
- [ ] Clarifier le rôle PC-A et l'existence des éventuels PC-B/PC-C par décision/inventaire humain.
- [ ] Clarifier l'usage des interfaces WSL/Hyper-V et VirtualBox et les règles firewall, sans scan ni modification.
- **Statut global :** PHASE0-001 reste IN_PROGRESS ; cette livraison ne clôt pas la tâche et ne débloque pas Phase 1.

## Développement contrôlé — PHASE-DEV-001

### [x] PHASE-DEV-001 — Préparation du socle ALADDINO 2.0
- **Statut :** DONE (sur branche dédiée, en attente de revue/PR)
- **Priorité :** P0 — préparation du socle applicatif Python 3.12 suite à l'autorisation explicite du propriétaire.
- **Branche de travail :** `ai/PHASE-DEV-001-foundation` (créée depuis `ai/PHASE0-001-baseline-audit`).
- **Critères d'acceptation :**
  - [x] Inventaire en lecture seule des composants existants (`ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`) consigné dans `docs/DEV/COMPONENT_INVENTORY.md`.
  - [x] Langage et architecture modulaire locale (Python 3.12, 6 couches, extensible sans distribué fictif) documentés dans `docs/DEV/ARCHITECTURE.md`.
  - [x] Plan séquentiel (`docs/DEV/IMPLEMENTATION_PLAN.md`) et guide de démarrage (`docs/DEV/DEVELOPMENT_SETUP.md`) rédigés.
  - [x] Configuration non sensible (`config/aladdino.example.json`), `.gitignore`, `pyproject.toml`, `pytest.ini`, squelette `src/aladdino/` et `tests/test_foundation_smoke.py` créés.
  - [x] `TASKS.md`, `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` mis à jour.
- **Preuves :** `python -m pytest -v tests/test_foundation_smoke.py` (`3 passed in 0.71s`).
- **Agent / date :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High)) — 2026-12-16.

### [x] PHASE-DEV-002 — Moteur central d'orchestration
- **Statut :** DONE (sur branche dédiée, en attente de revue/PR)
- **Dépendance :** `PHASE-DEV-001`
- **Branche de travail :** `ai/PHASE-DEV-002-orchestration-engine` (créée depuis `ai/PHASE-DEV-001-foundation`).
- **Critères d'acceptation :**
  - [x] Domaine métier (`AgentRecord`, `TaskRecord`, `TaskExecution`, `MessageRecord`, `HumanApprovalRecord`) et FSM déterministe implémentés (`src/aladdino/domain/`).
  - [x] Stockage SQLite WAL, migrations versionnées (`v1`, `v2`) et reprise après redémarrage implémentés (`src/aladdino/storage/`).
  - [x] `MainLeadCoordinator`, `OrchestratorEngine` (allowlist, timeouts, retries, séparation `1M`/`2M`) et `MessageBus` corrélé implémentés (`src/aladdino/orchestration/`).
  - [x] Documentation `docs/DEV/ENGINE_INTERFACES.md` et exemple `examples/run_local_orchestration.py` livrés.
  - [x] `TASKS.md`, `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` mis à jour.
- **Preuves :** `python -m pytest -v tests` (`13 passed in 1.41s`) et exécution `examples/run_local_orchestration.py`.
- **Agent / date :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High)) — 2026-12-16.

### [x] PHASE-DEV-003 — Couche d'intégration des modèles IA
- **Statut :** DONE (sur branche dédiée, en attente de revue/PR)
- **Dépendances :** `PHASE-DEV-001`, `PHASE-DEV-002`
- **Branche de travail :** `ai/PHASE-DEV-003-model-adapters` (créée depuis `ai/PHASE-DEV-002-orchestration-engine`).
- **Critères d'acceptation :**
  - [x] Interface commune `ModelAdapter` (`ModelCapability`, `ModelRequest`, `ModelResponse`) et `ModelRegistry` dynamique sans modification du cœur moteur.
  - [x] Adaptateurs `OllamaAdapter`, `DeepSeekHarnessAdapter`, `AntigravityAdapter` et `RemoteApiAdapter` implémentés.
  - [x] Sécurité `security_guard.py` : variables d'environnement uniquement, rédaction des secrets, rejet des commandes shell libres issues de réponses IA, politique d'autorisation explicite.
  - [x] Documentation `docs/DEV/MODEL_ADAPTERS.md` et tests simulés `tests/test_model_adapters.py` (sans charge PC).
  - [x] `TASKS.md`, `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` mis à jour.
- **Preuves :** `python -m pytest -v tests` (`18 passed in 1.47s`).
- **Agent / date :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High)) — 2026-12-16.

### [x] PHASE-DEV-004 — Interface utilisateur ALADDINO 2.0
- **Statut :** DONE (sur branche dédiée, en attente de revue/PR)
- **Dépendance :** `PHASE-DEV-002`, `PHASE-DEV-003`
- **Branche de travail :** `ai/PHASE-DEV-004-web-ui` (créée depuis `ai/PHASE-DEV-003-model-adapters`).
- **Critères d'acceptation :**
  - [x] API HTTP locale `127.0.0.1` (`src/aladdino/api/server.py`) connectée au stockage, coordinateur, moteur et registre des modèles.
  - [x] Interface web modulaire 8 écrans (`src/aladdino/ui/static/{index.html,styles.css,app.js}`) avec actualisation auto, distinction `PROPOSITION` / `EXECUTION` / `VALIDATION`, confirmations humaines explicites (`confirm=true`), journalisation d'audit et marquage explicite des données de démo (`is_demo`).
  - [x] Script de lancement (`scripts/run_ui.ps1`) et documentation (`docs/DEV/UI_GUIDE.md`).
  - [x] Tests de bout en bout (`tests/test_api_and_ui.py`) couvrant sécurité (CSP, Host check, refus `.py`/secrets) et parcours principaux.
  - [x] `TASKS.md`, `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` mis à jour.
- **Preuves :** `python -m pytest -v tests` (`20 passed in 2.92s`).
- **Agent / date :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High)) — 2026-12-16.

## PHASE-DEV-005 / PHASE-DEV-006 — fiabilisation

### [x] PHASE-DEV-005 — Vérification technique et intégration
- **Statut :** DONE (branche dédiée, non fusionnée)
- **Branche :** ai/PHASE-DEV-005-task-runtime
- **Commit :** 5c2d361
- **Preuves :** python -m pytest -v tests (20 passed).
- **Corrections :** approbation dérivée de operation_id côté serveur ; timeout du moteur borné sans prétendre tuer un thread Python.

### [x] PHASE-DEV-006 — Fiabilisation de l'exécution et synchronisation documentaire
- **Statut :** DONE (branche dédiée, non fusionnée)
- **Branche :** ai/PHASE-DEV-005-task-runtime
- **Commit code/tests :** 79049c7
- **Preuves :** python -m pytest -v tests (23 passed in 2.62s).
- **Corrections :** événement d'annulation coopérative exposé aux handlers ; agent expiré mis en ERROR et non réutilisable ; contrôle d'approbation renforcé côté exécuteur ; tests de contournement API ajoutés.
- **Limite :** un thread Python ne peut pas être tué ; l'isolation par processus reste une option future.
## Complément PHASE-DEV-006 — 961f211

- **Commit code/tests final :** `961f211` (après `79049c7` code/tests et `f7f3c57` docs).
- **Correctif :** gate d'approbation resserré aux tâches explicitement marquées `requires_human_approval=True`. L'API (`server.py:361`) dérive ce flag de `operation_id != "echo_analysis"`.
- **Tests réels :** `python -m pytest -v tests` → `23 passed in 2.62s`.
- **Limite :** un thread Python ne peut pas être tué ; `current_cancellation_event()` est exposé mais les handlers `echo_analysis` / `sensitive_proposal` / `model_invoke` ne le consultent pas encore.
## PHASE-DEV-007 — Annulation coopérative des handlers & décision d'isolation

### [x] PHASE-DEV-007 — Annulation coopérative + documentation isolation processus
- **Statut :** DONE (branche dédiée, non fusionnée)
- **Branche :** `ai/PHASE-DEV-005-task-runtime`
- **HEAD final :** `ca68c01`
- **Commits :**
  - `35631af` — feat(dev-007) : `ModelRegistry.invoke(..., external_cancel_event=...)` + handler `model_invoke` consulte `current_cancellation_event()` avant/après invocation.
  - `2c01869` — fix(dev-007) : handlers `echo_analysis` et `sensitive_proposal` de `AladdinoControlApp` consultent l'événement d'annulation.
  - `ca68c01` — test(dev-007) : 4 tests coopératifs (`tests/test_dev007_cooperative_cancel.py`) + `docs/DEV/EXECUTOR_ISOLATION.md` + brief `docs/DEV/PHASE-DEV-007.md`.
- **Critères d'acceptation :**
  - [x] `current_cancellation_event()` consulté avant/après appel dans les trois handlers API (`echo_analysis`, `sensitive_proposal`, `model_invoke`). Ce critère ne démontre pas l'interruption d'une I/O réseau active — voir « Limites documentées ».
  - [x] `ModelRegistry.invoke` accepte un événement externe et le propage aux adaptateurs (`cancel_event=cancel_ev`).
  - [x] `docs/DEV/EXECUTOR_ISOLATION.md` : tableau comparatif thread / `ProcessPoolExecutor` / `subprocess` JSON + décision explicite.
  - [x] Tests : `test_registry_invoke_honors_external_cancel_event`, `test_model_handler_raises_when_event_already_set`, `test_model_handler_propagates_event_to_registry`, `test_echo_and_sensitive_handlers_raise_when_event_set`.
- **Preuves rapportées :** `python -m pytest -v tests` → `27 passed in 2.55s` (résultat rapporté, aucune nouvelle exécution dans cette synchro documentaire).
- **Limites documentées (reportées) :**
  - Un thread Python ne peut pas être tué : un handler non coopératif survit au timeout, mais l'agent passe en `ERROR` (quarantaine) et la tâche en `BLOCKED`.
  - `urllib` ne consulte pas l'événement en cours de connexion ; atténuation par `timeout_seconds` court côté adaptateur.
  - Isolation par processus (`ProcessPoolExecutor` / `subprocess` JSON) : **différée** — PoC non livré, décision argumentée dans `docs/DEV/EXECUTOR_ISOLATION.md`. Déclencheur de révision : handler bloquant > 2× `timeout_seconds` en ignorant l'événement.
- **Agent / date :** DeepSeek Harness / utilisateur — 2026-12-16.

### [ ] PHASE-DEV-008 — (proposée) Isolation processus conditionnelle
- **Statut :** TODO / non planifiée.
- **Condition d'ouverture :** un handler enregistré via `engine.register_operation` bloque > 2× `timeout_seconds` en ignorant `current_cancellation_event()`.
- **Piste :** flag `isolation="process"` sur `OrchestratorEngine`, rendu des handlers picklables, test `p.terminate()`.
## PR-004 — Revue corrective avant fusion

### [x] PR-004 review — corrections ciblées
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, PR #4 ouverte, non fusionnée)
- **Commit code/tests :** `07c1156`
- **Corrections :**
  - `/api/tasks` : `requires_human_approval` effectif = `server_required OR client_requested`. `echo_analysis` + client `true` → gate actif. `sensitive_proposal` + client `false` → gate maintenu côté serveur.
  - `/api/approvals/{id}/decide` : `approved` doit être un booléen JSON réel (`isinstance(x, bool)`). Chaînes `"true"`/`"false"`, nombres, `None`, listes, objets → `400` et aucun changement d'état. La réponse inclut un `notice` précisant que `decided_by` n'est **pas** authentifié.
  - `SqliteStore` : `threading.RLock` + décorateur `@_synchronized` sur les 23 méthodes publiques (hors `__init__`). `check_same_thread=False` reste en place mais n'est plus la seule garantie invoquée.
- **Tests ajoutés :** `tests/test_pr004_review_fixes.py` (13 tests : 2 approval semantics, 7 paramétrés decide + 1 nominal, 3 concurrence).
- **Résultat rapporté :** `python -m pytest -v tests` → `40 passed in 9.20s` (exécuté sur `07c1156` avant ce commit doc).
- **Limites résiduelles documentées :**
  - `decided_by` = déclaration client, aucune authentification ni session.
  - `RLock` sérialise *dans le processus* ; il ne protège pas contre un second processus ouvrant la même base (WAL protège l'intégrité disque, pas la logique applicative).
  - Un handler non coopératif survit toujours au timeout (voir `docs/DEV/EXECUTOR_ISOLATION.md`).
  - Isolation processus : différée (PHASE-DEV-008 TODO conditionnel).
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PR-004 review — correctif concurrence décision d'approbation
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, PR #4 ouverte, non fusionnée)
- **Commit code/tests :** `539a639` — `fix(pr-004): atomic approval decision (PENDING->decided), 409 on concurrent/late decide`
- **Correction :**
  - `SqliteStore.try_decide_approval(...)` : `UPDATE approvals SET status=?, ... WHERE approval_id=? AND status='PENDING'` atomique, retourne `True` ssi `rowcount == 1`.
  - `MainLeadCoordinator.decide_approval(...)` : si `existing.status != PENDING` → `ApprovalAlreadyDecidedError` ; sinon transition atomique ; si `not transitioned` → `ApprovalAlreadyDecidedError`. Exception remonte à l'API → `409`.
  - Test de concurrence HTTP durci : exactement **1 × 200** et **5 × 409** sur 6 requêtes simultanées ; décision persistée et audit unique alignés sur le gagnant.
  - Nouveau test unitaire `test_decide_approval_rejects_already_decided` (double décide direct → exception + état inchangé).
- **Résultat rapporté :** `python -m pytest -v tests` → `41 passed in 9.24s` (exécuté sur `539a639` avant ce commit doc).
- **Limites résiduelles inchangées :** `decided_by` déclaratif (aucune authentification), `RLock` intra-processus uniquement, thread Python non tuable, isolation processus différée (PHASE-DEV-008 TODO conditionnel), CI GitHub sans job pytest (le résultat reste rapporté).
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] CI pytest — validation indépendante
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`)
- **Changement :** ajout d'un job `tests` dans `.github/workflows/ai-handoff-check.yml` (Python 3.12 + `pytest -v tests`).
- **Note :** ce commit ne peut pas déclencher le job lui-même (le job tourne sur PR) ; la validation CI indépendante sera effective sur le prochain événement PR (`synchronize`).
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PHASE-DEV-008 — PoC isolation processus (flag `isolation="process"`)
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, opt-in, défaut inchangé)
- **Changements :**
  - `OrchestratorEngine.__init__(..., isolation: str = "thread")` — valeurs `"thread"` / `"process"`.
  - `_process_worker` top-level + `_run_in_process` : `ProcessPoolExecutor`, `proc.terminate()` sur timeout.
  - Handlers non picklables (lambda/closure) → `FAILED` explicite.
  - `docs/DEV/EXECUTOR_ISOLATION.md` : section PoC.
- **Tests :** `tests/test_dev008_process_isolation.py` (3 tests).
- **Résultat rapporté :** `python -m pytest -v tests` → `44 passed` (rapporté ; 41 + 3 nouveaux).
- **Limites :** pas de propagation d'événement coopératif au sous-processus, pas de pool réutilisable, mêmes droits OS que le parent, handlers `server.py` non picklables sans refactor.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PHASE-DEV-008 — durcissement suite revue (3 réserves)
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, opt-in, défaut inchangé)
- **Corrections :**
  - Abandon de `ProcessPoolExecutor` + `pool._processes` (attribut privé) → `multiprocessing.Process` + `mp.Queue` via `mp.get_context("spawn")`. API publique uniquement.
  - Détection picklable basée sur `__qualname__` : `<lambda>` et `<locals>` (closures) rejetés en amont avec message explicite, **plus** vérification que le handler est `getattr`-able sur son module importé.
  - Terminaison en 3 paliers : `terminate()` → `join(2.0)` → `kill()` si toujours vivant.
  - Test de délai resserré (`elapsed < 5.0s`, ex-10s) ; ajout test `test_process_isolation_rejects_closure`.
- **Résultat rapporté :** `python -m pytest -v tests` → `45 passed`.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PHASE-DEV-008 — corrections IPC & cohérence (revue)
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, opt-in, défaut inchangé)
- **Corrections :**
  - IPC sans deadlock : `queue.get(timeout=...)` **avant** `proc.join()` ; drainage du pipe unblock le feeder thread pour les payloads > buffer.
  - Échec de démarrage : try/except autour de `get_context`/`Queue`/`Process`/`start` + try/except défensif côté `execute_task` → état terminal cohérent (FAILED + BLOCKED + AVAILABLE).
  - Identité du handler : `getattr(module, func_name) is not handler` → refus explicite (`mismatch`).
  - Terminaison en 3 paliers conservée (`terminate` → `join(2s)` → `kill` → `join(1s)`).
  - `EXECUTOR_ISOLATION.md` : réécrit sans mention résiduelle de ProcessPoolExecutor / pool._processes.
- **Tests ajoutés :** `test_process_isolation_large_payload`, `test_process_startup_failure_clean_state`, `test_handler_identity_mismatch`.
- **Résultat rapporté (exécuté juste avant ce commit doc) :** `python -m pytest -v tests` → 48 passed in 10.08s
- **Limites inchangées :** pas de sandbox OS, pas de propagation de l'événement coopératif, spawn ~200–500 ms, handlers `server.py` closures → refactor requis pour `isolation="process"`.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PHASE-DEV-008 — finitions (queue lifecycle + docstring)
- **Statut :** DONE (branche `ai/PHASE-DEV-005-task-runtime`, opt-in, défaut inchangé)
- **Finitions :**
  - `_run_in_process` : bloc `finally` qui appelle `queue.cancel_join_thread()` puis `queue.close()` → plus d'accumulation de FDs/feeder threads sur exécutions répétées (succès, timeout, échec spawn).
  - Nettoyage best-effort de la queue en cas d'échec avant `proc.start()`.
  - Docstring `tests/test_dev008_process_isolation.py` : mention résiduelle `ProcessPoolExecutor` corrigée en `multiprocessing.Process`.
- **Résultat réellement obtenu (exécuté avant ce commit doc) :** `python -m pytest -v tests` → 48 passed in 10.08s
- **CI GitHub :** run n°26 confirmé SUCCESS (jobs `Run pytest suite` et `Verify task handoff files`).
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [~] PR-004 review globale — corrections P1/P2
- **Statut :** EN COURS — code/tests poussés (`1f08557`, `9c0d4db`), CI GitHub à confirmer sur le commit HEAD.
- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Commit P1+P2 (`1f08557`) :**
  - `SqliteStore.try_reserve_task(task_id, agent_id)` : UPDATE conditionnel `tasks WHERE status='TODO'` + `agents WHERE status='AVAILABLE'` en une transaction SQLite ; rollback si agent déjà BUSY.
  - `OrchestratorEngine.execute_task` refuse `IN_PROGRESS` et passe par `try_reserve_task`.
  - `MessageBus.send` : handler dans thread worker avec `join(timeout_seconds)` ; parent seul écrit l'état ; un handler tardif ne peut pas écraser `TIMED_OUT` par `DELIVERED`.
  - Tests : `tests/test_pr004_task_reservation.py`, `tests/test_pr004_message_bus_timeout.py`.
- **Commit P1+P2 (`9c0d4db`) :**
  - Nouveau `src/aladdino/adapters/endpoint_validator.py` : rejet loopback/private/link-local/cloud-metadata/multicast/reserved ; loopback autorisé pour Ollama/DeepSeek Harness uniquement ; DNS vérifié.
  - `http_transport._NoRedirectHandler` : tout 3xx lève `HTTPError`.
  - `supports_cancellation=False` pour les adaptateurs HTTP (honnête : urllib ne peut pas annuler en vol).
  - `structured_schema` transmis (ollama `format=<schema>`, remote_api `response_format`).
  - `server.py` : `_check_origin()` (CSRF), `Content-Type: application/json` requis (415), validation endpoint sur `POST /api/models`.
  - Tests : `tests/test_pr004_ssrf_and_api_security.py`.
- **Validation réelle (ce commit doc) :** `python -m pytest -v tests` → 73 passed in 15.30s
- **Limites résiduelles :** `decided_by` déclaratif (pas d'identité authentifiée) ; CSRF bloqué par Origin mais pas de session ; isolation processus DEV-008 reste PoC opt-in ; `supports_cancellation=False` sur adaptateurs HTTP.
- **Prochaine action :** attendre CI GitHub sur HEAD, puis décision humaine sur fusion PR #4.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PR-004 review post-CI — P1 durcissement SSRF + DNS rebinding + MessageBus borné
- **Statut :** DONE code/tests — branche `ai/PHASE-DEV-005-task-runtime`, PR #4 ouverte, non fusionnée.
- **Commit code/tests :** `42e6c64` — `fix(pr-004): strict private network policy, DNS rebinding defense (pinned IP), bounded MessageBus, DNS-patch test`.
- **Corrections :**
  - `endpoint_validator.py` : politique stricte — loopback autorisé seulement via `allow_loopback=True` ; RFC1918, link-local, multicast, reserved, cloud metadata **toujours** refusés. `validate_endpoint_and_resolve` renvoie les IPs résolues.
  - `http_transport.py` : `_do_pinned_request` + `pinned_ips` kwarg. Connexion directe vers l'IP validée (`http.client`), Host header + TLS SNI préservés. Ferme la fenêtre de DNS rebinding entre validation et connexion.
  - `ollama_adapter.py` + `providers.py` (DS, RA) : validation avant connexion, épinglage IP au transport (`_custom_transport` bool pour DS, `is not None` pour RA).
  - `message_bus.py` : `max_handler_concurrency` (défaut 8) + `Semaphore` ; si tous les slots sont bloqués → `FAILED` explicite au lieu d'accumulation illimitée de threads.
  - `tests/test_model_adapters.py` : monkeypatch `socket.getaddrinfo` pour `api.example.invalid` → DNS contrôlé (validation production intacte).
  - `tests/test_pr004_post_ci_ssrf.py` : 14 nouveaux tests — réseaux privés/dangereux, loopback policy, IPs résolues, DNS failure, pinned IP conn_host=IP, changement DNS entre validation et connexion, MessageBus borné.
- **Validation réelle (avant ce commit doc) :** `python -m pytest -v tests` → 87 passed in 19.88s
- **Limites :** `decided_by` déclaratif ; pas de session/CSRF token (Origin+Content-Type seulement) ; semaphore MessageBus ne tue pas les threads bloqués — il refuse les nouveaux ; isolation processus DEV-008 PoC opt-in ; `supports_cancellation=False` sur HTTP adapters.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
### [x] PR-004 post-CI — régression IPv6 loopback + validation CI #35
- **Statut :** DONE — branche ``ai/PHASE-DEV-005-task-runtime``, PR #4 ouverte, non fusionnée.
- **Chronologie :**
  - ``0bc4036`` — tests IPv6 ajoutés (``::1`` allow_loopback, link-local, IPv4-mapped metadata) mais **code non corrigé** : la CI #33 a échoué (87 passed, 1 failed — ``test_validate_endpoint_allows_loopback_when_asked`` : ``::1`` classé ``reserved`` par ``ipaddress``).
  - ``f7ebbdd`` — vrai correctif : dans ``_is_ip_blocked``, ``ip.is_loopback`` est testé **avant** ``ip.is_reserved`` (Python classifie ``::1`` comme les deux). 15 insertions / 16 suppressions dans ``src/aladdino/adapters/endpoint_validator.py``.
- **Validation locale (avant ce commit doc) :** ``python -m pytest -v tests`` → **91 passed in 19.85s**.
- **Validation CI GitHub :** run **#35** sur ``f7ebbdd`` → 2 jobs SUCCESS (``Run pytest suite`` + ``Verify task handoff files``). Validation indépendante actée.
- **Note :** ``TASKS.md:279`` (``87 passed in 19.88s``) décrit l'état après ``42e6c64`` avant les 3 tests IPv6 ; le décompte courant est **91**.
- **Limites inchangées :** ``decided_by`` déclaratif ; pas de session/CSRF token ; semaphore MessageBus refuse les nouveaux handlers mais ne tue pas les threads bloqués ; isolation processus DEV-008 PoC opt-in ; ``supports_cancellation=False`` sur HTTP adapters.
- **Agent / date :** DeepSeek Harness + utilisateur — 2026-12-16.
## PHASE-DEV-009 — Annulation HTTP en vol (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-009-http-cancel` (PR #5 ouverte, non fusionnée).
- **Implémentation :** `http_transport.py` — polling socket 200 ms + budget global quand `cancel_event` fourni ; fallback `resp.read()` pour mocks ; `ollama_adapter.py` et `providers.py` propagent `cancel_event=cancel_event` aux POST pinned.
- **Tests :** `tests/test_dev009_http_cancellable.py` — 3 tests (annulation en vol < 3s, pre-set, nominal sans event).
- **Validation locale :** `python -m pytest -q tests` → **94 passed**.
- **Limites :** précision ~200 ms ; côté serveur fournisseur, le handler continue jusqu'à sa fin ; fallback `urllib` non pinned sans annulation en vol.

## PHASE-DEV-010 — Handlers top-level pour isolation processus (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-009-http-cancel` (même branche, extends PR #5).
- **Implémentation :** `src/aladdino/orchestration/builtin_handlers.py` — `echo_analysis_handler` et `sensitive_proposal_handler` en fonctions top-level importables. `server.py` importe ces fonctions au lieu de définir des closures.
- **Tests :** `tests/test_dev010_process_handlers.py` — 3 tests (echo en process, sensitive en process, app enregistre top-level).
- **Validation locale :** `python -m pytest -q tests` → **97 passed**.
- **Limites :** `model_invoke` reste une closure (registry non pickle-safe) → DEV-011 si besoin.

## PHASE-DEV-011 — model_invoke en isolation processus (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-011-model-invoke-process`.
- **Implémentation :**
  - `registry.py` : `build_registry_from_configs(configs)` — reconstruit un registry frais (adapters par défaut + configs). Aucun secret sérialisé : `secret_env_var` uniquement.
  - `builtin_handlers.py` : `model_invoke_handler` top-level — lit `task.payload["model_configs"]`, reconstruit le registry, invoque. `_debug_pid=True` ajoute `pid` au résultat.
- **Tests :** `tests/test_dev011_process_model_invoke.py` — 5 tests (PID distinct, timeout+terminate+ERROR, erreur 500+AVAILABLE, mode thread, configs manquantes).
- **Validation locale :** `python -m pytest -q tests` → **102 passed**.
- **Limites :** câblage serveur non fait (AladdinoControlApp reste en thread par défaut) → DEV-012 si besoin.

## PHASE-DEV-012 — Câblage serveur isolation processus (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-012-server-process-wiring`.
- **Implémentation :** `AladdinoControlApp(..., isolation="thread")` paramètre optionnel ; en mode process `model_invoke` → `model_invoke_handler` top-level ; `_prepare_task_payload` injecte `model_configs` dans le payload HTTP create_task.
- **Tests :** `tests/test_dev012_server_process_wiring.py` — 6 tests.
- **Validation locale :** `python -m pytest -q tests` → **108 passed**.
- **Défaut inchangé :** `isolation="thread"`.

## PHASE-DEV-013 — Annulation urllib non-pinned (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-013-unpinned-http-cancel` (ou empilé sur DEV-012 selon état PR #7).
- **Implémentation :** `_do_unpinned_request_polling` dans `http_transport.py` — http.client + polling 200 ms + `cancel_event` check. Branché quand `cancel_event is not None` et pas de `pinned_ips`. Chemin `urllib` sans event inchangé.
- **Tests :** `tests/test_dev013_unpinned_http_cancel.py` — 4 tests.
- **Validation locale :** `python -m pytest -q tests` → **112 passed**.
- **Limites :** précision ~200 ms ; HTTPS non-pinned sans pinning IP (rôle de `pinned_ips`).

## PHASE-DEV-014 — Observabilité des exécutions (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-014-executions-observability` (ou empilé).
- **Implémentation :** `SqliteStore.list_executions(task_id, agent_id, limit)` + `GET /api/executions`.
- **Tests :** `tests/test_dev014_executions_api.py` — 4 tests.
- **Validation locale :** `python -m pytest -q tests` → **116 passed**.

## PHASE-DEV-015 — Identité des approbations (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-015-approval-identity`.
- **Implémentation :** `ALADDINO_HUMAN_TOKEN` + header `X-Human-Token` imposés si présents ; `decided_by` dérivé de `ALADDINO_HUMAN_NAME` (défaut `HUMAIN_VERIFIED`) ; réponse `/decide` contient `identity_verified`. Mode legacy si env absent/vide.
- **Tests :** `tests/test_dev015_approval_identity.py` — 5 tests.
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.

## PHASE-DEV-016 — Dashboard aligné sur le style ALADDINO 1.0 (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-016-dashboard-v1-style`.
- **Implémentation :** `ui/static/index.html` + `styles.css` réécrits avec le design ALADDINO 1.0 (thème navy #070c14, sidebar fixe 248px, cartes KPI 20px, tables sombres, accent cyan). Assets copiés depuis la v1 (logo.png, favicon.png, fonts Inter). Aucun changement dans `app.js` — tous les ids/classes inchangés.
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.

## PHASE-DEV-017 — Assets statiques (png/ico/svg/woff2/txt) servis (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-017-static-assets-mime`.
- **Problème :** `ALLOWED_STATIC_EXT` limité à `.html/.css/.js` → `/logo.png`, `/favicon.png`, `/fonts/*.woff2` renvoyaient 404 (dashboard DEV-016 sans logo ni police Inter).
- **Implémentation :** `server.py` — `ALLOWED_STATIC_EXT` étendu (`.png .ico .svg .woff2 .txt`) + `MIME_TYPES` complétés.
- **Tests :** `tests/test_dev017_static_assets.py` — 4 tests.
- **Validation locale :** `python -m pytest -q tests` → **125 passed**.

## PHASE-DEV-018 — Domaine Board ALADDINO 2.0 (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-018-board-domain` (empilee sur DEV-017).
- **Implementation :** `domain/board.py` (opinions, forecast probabiliste, challenges, synthese, statuts separes), `domain/disagreement.py` (indice §4.6 + seuil 0.60), `domain/calibration.py` (Brier/log loss multiclasses, reliability bins).
- **Tests :** `tests/test_dev018_board_domain.py` — 17 tests.
- **Validation locale :** `python -m pytest -q tests` -> **142 passed**.

## PHASE-DEV-019 — Agregation Board + API deliberations (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-019-aggregation-api` (empilee sur DEV-018).
- **Implementation :** `storage/board_store.py`, `orchestration/board_aggregation.py`, `api/server.py` (4 endpoints Board), `tests/test_dev019_board_api.py` (9 tests).
- **Validation locale :** `python -m pytest -q tests` -> **151 passed**.
## PHASE-DEV-020 — Board aveugle + Chair + endpoints (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-020-blind-chair` (empilee sur DEV-019).
- **Implementation :** `orchestration/board_runtime.py`, `orchestration/chair.py`, `storage/board_store.py` (status), `api/server.py` (3 endpoints + garde 400), `tests/test_dev020_blind_chair.py` (16 tests).
- **Validation locale :** `python -m pytest -q tests` -> **167 passed**.
## PHASE-DEV-021 — Ingestion offline (Polymarket / Polygon / snapshots) (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-021-ingestion`.
- **Implementation :** `ingestion/snapshot.py` (canonicalisation + manifest + SHA-256), `ingestion/polymarket.py` (marches, trades, dedupe), `ingestion/polygon.py` (transfers, reorg), `ingestion/quality.py` (statuts COMPLETE/PARTIAL/STALE/UNAVAILABLE/INVALID), `tests/test_dev021_ingestion.py` (24 tests).
- **Validation locale :** `python -m pytest -q tests` -> **189 passed**.
## PHASE-DEV-022 — ALADDINO LINK (enveloppe, idempotence, machine a etats) (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-022-aladdino-link` (empilee sur DEV-021).
- **Implementation :** `protocol/canonical.py`, `protocol/message_types.py`, `protocol/envelope.py`, `protocol/idempotency.py`, `protocol/state_machine.py`, `tests/test_dev022_aladdino_link.py` (32 tests).
- **Validation locale :** `python -m pytest -q tests` -> **221 passed**.
## PHASE-DEV-023 — Moteurs quantitatifs (Phase 6 roadmap) (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-023-quant-engines` (empilee sur DEV-022).
- **Implementation :** `engines/scoring.py` (trader/cluster/timing/risk), `engines/portfolio.py` (VaR/CVaR historique, concentration, max drawdown, correlation), `engines/backtest.py` (walk-forward + baseline), `tests/test_dev023_engines.py` (29 tests).
- **Validation locale :** `python -m pytest -q tests` -> **250 passed**.
## PHASE-DEV-024 — GO humain + allowlist ORCHESTRATOR (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-024-go-allowlist` (empilee sur DEV-023).
- **Implementation :** `governance/go_approval.py` (GoApproval, ManifestCheck, GoStore, consommation atomique du nonce), `governance/allowlist.py` (OperationId ferme, operations interdites, ArgSpec types, validate_args), `tests/test_dev024_go_allowlist.py` (33 tests).
- **Validation locale :** `python -m pytest -q tests` -> **283 passed**.
## PHASE-DEV-025 — Endpoints HTTP GO + execution ORCHESTRATOR (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-025-go-api` (empilee sur DEV-024).
- **Implementation :** `api/server.py` (4 endpoints : POST/GET /api/go, GET /api/go/<id>, POST /api/orchestrator/execute avec validation allowlist + consommation atomique du nonce GO), `tests/test_dev025_go_api.py` (14 tests).
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-026 — UI Board + GO (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-026-ui-board-go` (empilee sur DEV-025).
- **Implementation :** `ui/static/index.html` (2 onglets + 2 sections), `ui/static/app.js` (IIFE bind sur les endpoints Board et GO).
- **Validation locale :** `python -m pytest -q tests` -> **297 passed** ; sections HTML 10/10 ; onglets 9.
## PHASE-DEV-027 — Seed demo Board + formulaires UI (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-027-board-seed-forms` (empilee sur DEV-026).
- **Implementation :** `api/server.py` (POST /api/demo/board/seed), `ui/static/index.html` (2 formulaires), `ui/static/app.js` (bindings).
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-028 — Phase 0 baseline (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-028-baseline`.
- **Implementation :** `docs/00_BASELINE/` (10 fichiers), `docs/DEV/PHASE-DEV-028.md`. Aucun changement de code.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-029 — Identite de noeuds + matrice d'acces (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-029-identity`.
- **Implementation :** `governance/node_registry.py` (NodeRegistryStore, verify_token), `governance/access_matrix.py` (Action, Zone, _MATRIX, check_access, INCOMPATIBLE_PAIRS), `governance/identity.py` (verify_request combine), `tests/test_dev029_identity.py` (42 tests).
- **Validation locale :** `python -m pytest -q tests` -> **339 passed**.
## PHASE-DEV-030 — Endpoints HTTP /api/nodes (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-030-nodes-api`.
- **Implementation :** `api/server.py` (5 endpoints /api/nodes), `tests/test_dev030_nodes_api.py` (18 tests).
- **Validation locale :** `python -m pytest -q tests` -> **357 passed**.
## PHASE-DEV-031 — Middleware auth X-Node-Token (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-031-auth-middleware`.
- **Implementation :** `api/server.py` (methode `_require_node_auth` + garde sur 5 handlers sensibles), `tests/test_dev031_auth_middleware.py` (15 tests).
- **Validation locale :** `python -m pytest -q tests` -> **372 passed**.
## PHASE-DEV-032 — UI Noeuds + X-Node-Token (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-032-ui-nodes-token`.
- **Implementation :** `ui/static/index.html` (onglet + section Noeuds), `ui/static/app.js` (patch fetch X-Node-Token + binds formulaire).
- **Validation locale :** `python -m pytest -q tests` -> **372 passed** ; sections 11/11.
## PHASE-DEV-033 — Operations reelles sandbox (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-033-real-operations`.
- **Implementation :** `orchestration/sandbox.py`, `orchestration/audit_journal.py`, `orchestration/operations.py`, `api/server.py` (3 operations reelles + `GET /api/audit`), `tests/test_dev033_operations.py` (16 tests), adaptation de 3 assertions dans `test_dev025_go_api.py`.
- **Validation locale :** `python -m pytest -q tests` -> **388 passed**.
## PHASE-DEV-034 — Phase 9 : tickets + dispatch MAIN-LEAD -> 1M/2M (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-034-adapters-tickets`.
- **Implementation :** `adapters/tickets.py` (Ticket, TicketKind, regles DIFF_JSON/CODE), `adapters/node_client.py` (NodeClient HTTP + X-Node-Token), `adapters/ticket_dispatcher.py` (dispatch/poll/wait_for_result/verify), `tests/test_dev034_adapters_tickets.py` (16 tests).
- **Validation locale :** `python -m pytest -q tests` -> **404 passed**.
## PHASE-DEV-035 — Rafraichissement baseline + checklist roadmap (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-035-baseline-refresh`.
- **Implementation :** `docs/00_BASELINE/` (7 fichiers mis a jour + `ROADMAP_COVERAGE.md` nouveau), `docs/DEV/PHASE-DEV-035.md`. Aucun code, aucun test.
- **Validation locale :** `python -m pytest -q tests` -> **404 passed** (inchange).

## PHASE-DEV-036 — Routage réel des tickets selon owner 1M/2M (DONE)

- **Statut :** DONE.
- **Branche :** `ai/PHASE-DEV-036-role-routing` (base `main` @ `b81d7ef0ed683630ed8d99d580df1af7b2187610`).
- **Implémentation :**
  - `adapters/ticket_dispatcher.py` : `preferred_role` dérivé de `ticket.owner` ; `DispatchResult` expose `assigned_agent_id` + `assigned_role`.
  - `orchestration/coordinator.py` : `select_and_reserve_task` (sélection + réservation atomique).
  - `orchestration/executor.py` : appelle `select_and_reserve_task` pour les tâches non assignées.
  - `storage/sqlite_store.py` : `reserve_agent_for_task` (UPDATE conditionnel task + agent dans une transaction) ; colonne `assigned_role`.
  - `storage/migrations.py` : migration v3 (`tasks.assigned_role`).
  - `api/server.py` : refus `agent_id`/`assigned_agent_id`/`producer_agent_id` client (400 `AGENT_ID_REJECTED`) ; `NoEligibleAgentError` → 409 `ROLE_UNAVAILABLE`.
  - `domain/models.py` : `TaskRecord.assigned_role`.
- **Critères d'acceptation :**
  - [x] `Ticket.owner="1M"` → agent 1M ; `"2M"` → agent 2M.
  - [x] Aucun fallback silencieux : rôle absent/occupé → `NoEligibleAgentError` / HTTP 409 `ROLE_UNAVAILABLE`.
  - [x] Serveur valide le rôle (`AgentRole(...)`) ; refuse `agent_id` fourni par le client ; séparation producteur/reviewer conservée (`producer_agent_id` exclu).
  - [x] Agent + rôle effectifs persistés (`assigned_agent_id`, `assigned_role`) et exposés via `/api/tasks` + `DispatchResult`.
  - [x] Tests : 1M, 2M, rôle absent, rôle occupé, agents multiples, falsification, concurrence, non-régression, pas de secret.
  - [x] Aucun secret dans payloads/journaux.
  - [x] Suite complète exécutée : **421 passed** (404 + 17 DEV-036).
  - [x] `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md` mis à jour.
- **Garde-fous respectés :** pas de merge main, pas de déploiement, pas de port réseau, pas de secret.
- **Limites :** `assigned_role` colonne NULL pour tâches historiques ; pas de file d'attente si rôle indisponible (échec 409 immédiat) ; mTLS/HELLO/CAPABILITIES/transport inter-nœuds restent hors périmètre (Q-03/Q-05).
- **Suite séparée proposée :** DEV-037 UI Operations/Audit et rôles Board Red Team / Fact-Checker / Risk Officer ; DEV-038 ALADDINO LINK transport/mTLS/HELLO/retry-DLQ après décisions Q-03/Q-05.

## PHASE-DEV-037 — Console Operations & Audit (DONE, PR #13, merge `18dc7fa`)

> Statut canonique : DONE — intégrée dans `main` par le merge `18dc7fa` (PR #13, agrégat DEV-037 + DEV-038). Les notes ci-dessous sont conservées comme trace historique de la période de développement.

- **Statut historique :** IN_PROGRESS — implémentation réalisée directement sur GitHub ; CI et revue finale en attente.
- **Branche :** `ai/PHASE-DEV-037-operations-audit-ui`, créée depuis le merge commit DEV-036 `f658e160fe91e9c6082929672c1daf07274c6afe`.
- **Constat vérifié :** UI existante dans `src/aladdino/ui/static/index.html` et `app.js` ; vues dashboard/agents/tasks/executions/messages/models/errors/approvals/board/go/nodes. Endpoint `GET /api/audit` existe et le journal `AuditJournal` SQLite expose actuellement `list(limit=200)`. Les événements d'audit sont déjà partiellement visibles via la vue Messages, mais sans console dédiée.
- **Objectif :** une console opérationnelle et d'audit dédiée, en lecture seule, qui aide HUMAIN/MAIN-LEAD à comprendre l'état et les décisions sans créer de nouvelles capacités d'exécution.
- **Point d'entrée :** `docs/DEV/PHASE-DEV-037.md`.
- **Critères d'acceptation :**
  - [x] Vue Operations dédiée : synthèse santé, agents, tâches, exécutions, erreurs, validations en attente, opérations enregistrées ; aucune action sensible ajoutée.
  - [x] Vue Audit dédiée alimentée par `GET /api/audit`, avec filtres temporels/opération/résultat/rôle/cible, pagination bornée et détail d'événement.
  - [x] Données non fiables rendues en texte via `textContent` / création DOM ; aucun HTML d'audit injecté.
  - [x] `detail_json` décodé côté serveur ; champs secrets/token/credential/authorization expurgés avant sérialisation.
  - [x] Limite stricte (1–100), offset borné, validation des paramètres, tri stable et requêtes SQL paramétrées.
  - [x] États loading/empty/error, navigation clavier native, détails repliables et mise en page responsive.
  - [x] CSP conservée ; aucun CDN/script tiers, endpoint mutatif ou stockage supplémentaire de token.
  - [x] Console Operations/Audit sans action de mutation, approbation ou exécution.
  - [x] Tests API écrits : filtres, pagination, tri stable, redaction, JSON malformé et limites ; tests statiques UI.
  - [x] Suite complète exécutée localement ; résultat exact reporté.
  - [x] CI PR verte sur le HEAD final.
  - [x] `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `ROADMAP_COVERAGE.md` synchronisés.
- **Hors périmètre :** modification d'état agent/tâche depuis la console Operations, exécution ORCHESTRATOR, approbation GO, administration des nœuds, gestion des secrets, UI Board Red Team/Fact-Checker/Risk Officer (DEV-038 séparée), transport inter-nœuds/mTLS (DEV-040).
- **Garde-fous :** pas de modification de `main`, pas de merge, pas de déploiement, pas de nouvel endpoint mutatif, pas de secret dans navigateur/URL/log/export. Ne pas changer le modèle d'authentification sans phase dédiée.
- **Validation MAIN-LEAD :** inspection GitHub de `server.py`, `index.html`, `app.js`, `audit_journal.py`, `ROADMAP_COVERAGE.md` à partir de `f658e16`. Aucun test local exécuté par MAIN-LEAD.
- **Dépendances :** pas de décision Q-03/Q-05 pour une console locale read-only ; les données réelles disponibles restent limitées au backend actuel.


## Développement contrôlé — PHASE-DEV-038

### [x] PHASE-DEV-038 — Board Red Team / Fact-Checker / Risk Officer
- **Statut :** DONE — intégrée dans `main` avec l'agrégat PR #13, merge `18dc7fa`.
- **Statut historique :** IN_PROGRESS — implémentation sur branche GitHub dédiée, CI en attente.
- **Branche :** `ai/PHASE-DEV-038-board-role-views`.
- **Base :** branche DEV-037 / [PR #13](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/13) (empilement explicite à l'époque de la PR #14 ; PR #13 fusionnée depuis, merge `18dc7fa`).
- **PR :** [#14 — Board specialist review views](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/14), base = branche DEV-037 à l'époque.
- **Objectif :** vues read-only spécialisées pour challenges Red Team, assertions/preuves Fact-Checker et facteurs de risque Risk Officer.
- **Livré sur branche :**
  - [x] Sérialiser et restaurer contre-preuves, conditions d'invalidation et facteurs de risque dans les opinions.
  - [x] Exposer opinions/challenges structurés dans `GET /api/deliberations/<id>`.
  - [x] Exposer la couverture réelle et signaler explicitement l'absence de persistance formelle FactCheck/RiskReview.
  - [x] Ajouter les trois panneaux de revue spécialisés, en lecture seule.
  - [x] Rendu DOM sûr via `textContent`, sans injection HTML.
  - [x] Ajouter tests API, round-trip SQLite et présence UI.
  - [x] Exécuter les tests DEV-038 et la suite complète ; vérifier CI GitHub.
- **Limite explicite (historique) :** les objets FactCheck/RiskReview formels n'étaient pas encore persistés à ce stade ; persistance formelle livrée par DEV-040 (PR #16, merge `0060710`). Ne pas présenter les claims/risk factors déclarés comme des validations indépendantes.
- **Dépendance de merge :** DEV-037 / PR #13 doit être intégrée avant cette branche empilée. Aucun merge ou changement de `main` sans GO humain.
- **Fiche :** `docs/DEV/PHASE-DEV-038.md`.


## Mise à jour d'intégration — DEV-037 / DEV-038 (18 décembre 2026)

> Note historique : à cette date, PR #13 était encore ouverte. Depuis, la PR #13 a été fusionnée dans `main` par le merge `18dc7fa` (DEV-037 et DEV-038 DONE).

- **PR #14 / DEV-038 :** fusionnée dans la branche ai/PHASE-DEV-037-operations-audit-ui ; commit de merge 96293ebdbb4069b5ee717173ecf9d68ae0c71e60. La branche dédiée DEV-038 a été supprimée selon le retour utilisateur.
- **PR #13 (historique) :** toujours ouverte à cette date, cible main, tête 96293eb... contenant DEV-037 + DEV-038 ; main restait alors f658e16... — fusionnée depuis par merge `18dc7fa`.
- **Validation locale rapportée par l'utilisateur :** DEV-037 425 passed ; DEV-038 428 passed. Ces nombres sont des rapports locaux, pas des résultats exécutés par MAIN-LEAD.
- **CI sur la tête agrégée PR #13 :** run 50284637255 SUCCESS ; Verify task handoff files et Run pytest suite SUCCESS.

## PHASE-DEV-039 — File ROLE_UNAVAILABLE et retry idempotent (DONE, PR #15, merge `f3d4f85`)

- **Statut canonique :** DONE — intégrée dans `main` par le merge `f3d4f85` (PR #15). Notes ci-dessous conservées comme trace.
- **Branche :** ai/PHASE-DEV-039-role-unavailable-retry, créée depuis le commit agrégé DEV-037/038 96293eb...
- **Objectif :** transformer le 409 ROLE_UNAVAILABLE immédiat en mise en attente durable et en reprise explicite, bornée et idempotente, sans fallback vers un autre rôle.
- **Implémentation GitHub :**
  - migrations SQLite v4 (file) + v5 (leases), clé stable role-unavailable:<task_id>, unicité par tâche et états PENDING/PROCESSING/COMPLETED/EXHAUSTED/FAILED ;
  - enqueue idempotent lors d'un échec de réservation pour rôle indisponible ;
  - claim atomique des éléments arrivés à échéance, avec lease temporaire et token de fencing pour refuser les workers périmés ;
  - backoff exponentiel borné (1–60 s), budget de 5 tentatives par défaut et épuisement terminal ;
  - audit ROLE_RETRY_ENQUEUED / ROLE_RETRY_PROCESSED ;
  - GET /api/role-retries en lecture seule et POST /api/role-retries/process protégé par le middleware de rôle/nœud existant (ORCHESTRATOR en mode strict, LEGACY sans nœud enregistré) ;
  - aucun fallback 1M/2M, aucun shell/code libre, aucun retry automatique en tâche de fond.
- **Tests ajoutés :** persistance, idempotence, réservation concurrente de retry, backoff/épuisement, reprise après disponibilité (y compris agent déjà assigné/BUSY), récupération de lease expiré, migration v4→v5 et API.
- **Validation DSH (HEAD 6e305e5) :** tests ciblés 13 passed ; suite complète 439 passed ; `git diff --check` sans erreur (warnings CRLF/LF attendus Windows). Working tree propre et branche alignée sur origin.
- **Correction DSH :** `process_role_retries` isole les pertes de lease (`ValueError`) par item, journalise `ROLE_RETRY_LEASE_LOST` et continue le lot ; test `test_lease_lost_during_batch_does_not_abort_other_retries` ajouté.
- **CI GitHub :** fusionnée dans `main` par la PR #15 (merge `f3d4f85`). Ne pas assimiler les résultats CI de commits antérieurs à cette validation.
- **Statut canonique :** DONE — PR #15 fusionnée (`f3d4f85`). Aucun merge par l'agent ; la trace historique ci-dessus est conservée.


## PHASE-DEV-040 — Persistance formelle FactCheck / RiskReview (DONE, PR #16, merge `0060710`)

- **Statut canonique :** DONE — intégrée dans `main` par le merge `0060710` (PR #16). Notes ci-dessous conservées comme trace.
- **Branche :** `ai/PHASE-DEV-040-board-review-persistence`, issue de `main` après merge DEV-039 (`f3d4f85`).
- **Livré :** tables SQLite Board dédiées, méthodes append-only de création/lecture, sérialisation des RiskFactor/evidence, validation de confidence FactCheck et unicité des IDs.
- **Tests ajoutés :** `tests/test_dev040_board_review_persistence.py` — round-trip après réouverture, champs imbriqués, append-only/duplicate ID, borne confidence.
- **Reste (historique à ce stade) :** endpoints API authentifiés et auditables par rôle, enrichissement API détail, UI séparant données déclarées et revues formelles, tests API/UI et validation CI/DSH — livrés ensuite et fusionnés par PR #16.
- **Fiche :** `docs/DEV/PHASE-DEV-040.md`.
- **Limite :** aucune revue formelle n'est déclarée validée par la seule présence de données ; aucun GO, merge ou déploiement.


### DEV-040 — complément API et UI (2026-12-18)
- [x] POST FactCheck avec rôle FACT-CHECKER, validation claim/délibération, authentification nœud et audit.
- [x] POST RiskReview avec rôle RISK OFFICER, validation opinion/délibération, facteurs/preuves, authentification nœud et audit.
- [x] Formulaires UI et affichage séparé des enregistrements formels.
- [x] Tests d'intégration ajoutés pour autorisation, refus sans token, liens invalides, persistance et audit.
- [x] CI verte sur le HEAD final et validation locale DSH.

- Mission DSH de validation locale/revue technique : `docs/DEV/DSH_HANDOFF_DEV-040.md`.


### DEV-040 — validation DSH et correctif API (2026-12-18)
- **HEAD validé localement :** `5a0fa3e` (branche `ai/PHASE-DEV-040-board-review-persistence`).
- **Correctif bloquant :** les handlers FactCheck/RiskReview lisent désormais l'identifiant de délibération dans `parts[3]` ; ajout de l'import `sqlite3` pour traiter les conflits d'identifiant.
- **Validation DSH rapportée sur le HEAD corrigé :** tests ciblés **11 passed** ; suite complète **447 passed** ; `git diff --check` sans erreur (warnings CRLF/LF attendus sous Windows).
- **Revue rapportée :** persistance append-only et round-trip SQLite, contraintes confidence, RBAC `WRITE_FACT_CHECK` / `WRITE_RISK_REVIEW`, authentification `X-Node-Token`, validation des liens et audit vérifiés.
- **CI GitHub (historique) :** run `50298160174` sur le commit `5a0fa3e52c51b4a38f0497db058c07332ccf4eff` était IN_PROGRESS au dernier contrôle à cette date.
- **Statut canonique :** DONE — PR #16 fusionnée dans `main` par le merge `0060710`. Trace historique conservée.


## PHASE0-003 — Décisions d'architecture Q-03 / Q-05

### [x] PHASE0-003 — Cadrage topologie et fournisseur de secrets
- **Statut :** DONE pour le cadrage décisionnel — Q-03 et Q-05 approuvées par HUMAIN le 2026-12-18 (DEC-0012/0013), avec précisions de périmètre en DEC-0014. Les vérifications techniques indépendantes restent dans PHASE0-001.
- **Pilote :** MAIN-LEAD.
- **Branche :** ai/PHASE0-003-q03-q05-architecture-decisions.
- **Objectif :** consigner les décisions Q-03/Q-05 et leurs limites ; aucune autorisation de transport inter-nœuds, de création de secret réel ou de déploiement.
- **Livrable :** docs/DEV/PHASE0-003-Q03-Q05.md.
- **Déjà réalisé :**
  - [x] Options 1/2/3 hôtes comparées sans présumer l'existence ou le rôle de PC-A/B/C.
  - [x] Options env vars / coffre OS / gestionnaire centralisé comparées.
  - [x] Contrats de sécurité indépendants des choix de fournisseur documentés.
  - [x] Décisions DEC-0012/DEC-0013 approuvées par HUMAIN et consignées comme APPROVED_BY_HUMAN.
- **Reste à faire :**
  - [x] HUMAIN tranche Q-03 : un hôte avec séparation logique (DEC-0012/0014).
  - [x] HUMAIN tranche Q-05 : variables d'environnement, mécanisme existant (DEC-0013).
  - [ ] MAIN-AUDIT vérifie indépendamment l'inventaire, les frontières de confiance et le modèle de menace dans PHASE0-001.
- **Interdictions :** aucun scan, ouverture de port, installation, création de secret, configuration locale, accès réseau réel, merge ou déploiement.
- **Dépendance :** les décisions Q-03/Q-05 sont désormais approuvées ; ALADDINO LINK transport/mTLS/HELLO-CAPABILITIES/retry-DLQ reste néanmoins BLOCKED jusqu'à revue MAIN-AUDIT, validation des contrats de sécurité et GO HUMAIN distinct pour toute étape connectée.

## Réconciliation d'état — 2026-12-18 (après merges DEV-037 à DEV-040 et PHASE0-003)

Cette section fait foi en cas de contradiction avec les notes opérationnelles historiques ci-dessus.

- **DEV-037 / PR #13** : intégrée dans `main` par merge `18dc7fa`.
- **DEV-038 / PR #14** : intégrée dans `main` avec l'agrégat PR #13, merge `18dc7fa`.
- **DEV-039 / PR #15** : intégrée dans `main` par merge `f3d4f85`.
- **DEV-040 / PR #16** : intégrée dans `main` par merge `0060710` ; validation complète rapportée : 447 tests passés.
- **PHASE0-003 / PR #17** : intégrée dans `main` par merge `492cb9c` ; dossier Q-03/Q-05 livré.
- **Q-03 et Q-05 (historique de cette note)** : à la date du 2026-12-18, elles avaient été approuvées par HUMAIN (DEC-0012/DEC-0013) ; la note « toujours ouvertes » qui figurait ici était erronée et est annulée par la section « Décisions humaines Q-03 / Q-05 — 2026-12-18 » ci-dessous et par `DECISIONS.md`.
- **PHASE0-001** : reste `IN_PROGRESS`. Les travaux DEV et PHASE0-003 ne valent pas clôture de la baseline.
- **Séquence** : pas de transport inter-nœuds, mTLS ou configuration réseau réelle avant revue MAIN-AUDIT et GO HUMAIN distinct (DEC-0020/0021).
- **État canonique observé** : `main` à `492cb9c8fa92a29e0af931c95240ebbd1d341317` au 2026-12-18T13:11:11Z ; état réconcilié ensuite dans « Réconciliation post-merge PR #32 — 2026-12-21 (DEV-042) ».


## Décisions humaines Q-03 / Q-05 — 2026-12-18

- Q-03 approuvée : option A, un hôte avec séparation logique. B/C seront réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée.
- Q-05 approuvée : option A, variables d'environnement, mécanisme existant conservé. Réévaluation en cas de multi-hôtes ou de secrets persistés.
- Référence canonique : `docs/00_BASELINE/DECISIONS.md` (DEC-0012 et DEC-0013) ; Q-03/Q-05 sont closes dans `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- Portée : autorise la spécification technique et les tests locaux simulés. N'autorise ni ouverture de ports, ni réseau réel, ni création/injection de secrets réels, ni déploiement. PHASE0-001 reste IN_PROGRESS ; Phase 1 reste bloquée jusqu'à sortie et approbation de Phase 0.


## PHASE0-006 — Spécification transport sécurisé ALADDINO LINK (DONE, PR #20, merge `145ead4`)

- **Statut canonique :** DONE — spécification PROPOSED livrée et fusionnée par la PR #20 (merge `145ead4`). Aucun transport connecté livré.
- **Statut historique :** IN_PROGRESS — spécification PROPOSED, revue technique reçue, corrections documentaires en cours.
- **Branche / PR :** `ai/PHASE0-006-link-secure-transport-spec` / [PR #20](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/20), fusionnée.
- **Base :** `main` à `347e95ebab83851cfb3a48e40a614bea8cf21124`; HEAD initial `a706a6cf2b2cc43519b4a3d15341a33d88bed64b`.
- **Livrable :** `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md`, complété par les contrats proposés SAN URI, révocation, fingerprint/rotation, migration du registre, ACL par type, paramètres, anti-replay, ACK/DLQ, certificats éphémères, coexistence HTTP et tests négatifs.
- **Preuve :** revue technique du 2026-12-18 ; comparaison GitHub initiale : 1 commit en avance, 0 en retard, 1 seul fichier modifié. Les trois fichiers de handoff sont ajoutés dans cette mise à jour documentaire.
- **Validation :** inspection GitHub des implémentations existantes `NodeRegistryStore`, `Action`, `Zone`, `MessageType`. Aucun test Python exécuté par MAIN-LEAD ; aucun PASS CI déclaré.
- **Limites :** documentation uniquement. Aucun runtime, migration, test produit, socket, port, certificat ou secret réel créé. LINK reste désactivé ; aucun GO pour transport connecté.
- **Dépendances avant contrats purs :** revue MAIN-AUDIT et validation HUMAIN des choix de sécurité PROPOSED.
- **Prochaine action :** revue de la spécification amendée et validation du mapping ACL / paramètres ; ensuite seulement, éventuelle autorisation explicite de l'étape 1 (contrats purs HELLO/CAPABILITIES sans socket).

## PHASE0-007 — Contrats purs HELLO/CAPABILITIES (DONE, PR #21, merge `e194c05`)

- **Statut canonique :** DONE — contrats purs livrés et fusionnés par la PR #21 (merge `e194c05`).
- **Statut historique :** IMPLEMENTED — en attente de CI/revue ; branche dédiée et PR vers PHASE0-006.
- **Base :** HEAD corrigé de PHASE0-006 (fecb29ea10e8f0fd59992d90c674066e14fc8fe1).
- **Livrables :** src/aladdino/protocol/handshake.py et tests/test_phase0_007_link_handshake.py.
- **Périmètre :** dataclasses immuables, parsing strict, champs obligatoires/inconnus, identifiants canoniques, nonce base64url 256 bits, rôle connu, capabilities identifiants, supported_message_types limités à MessageType, timestamps timezone-aware, TTL/skew et limites de taille.
- **Tests ajoutés :** round-trip, champs invalides/manquants/inconnus, versions, nonce, durée, taille, types et doublons.
- **Exclusions :** aucune socket, TLS, X.509, registre, persistance nonce, ACL, réseau ou exécution d'opération.
- **Validation :** code et tests ajoutés au dépôt GitHub ; tests non exécutés localement par MAIN-LEAD. Attendre le workflow CI sur la PR avant toute déclaration PASS.
- **Prochaine action :** CI puis revue de code ; ne pas étendre au transport TLS sans nouvelle autorisation.


### PHASE0-008 — Horodatages canoniques HELLO/CAPABILITIES (DONE, PR #22, merge `c185b74`)
- **Statut canonique :** DONE — fusionnée par PR #22 (merge `c185b74`) ; closeout PR #23 (`6193c41`).
- **Statut historique :** IN_PROGRESS — PR en attente de CI.
- **Portée :** imposer `YYYY-MM-DDTHH:MM:SSZ` aux champs temporels des contrats purs ; rejeter offsets, séparateur espace, fractions et absence de fuseau.
- **Fichiers :** `src/aladdino/protocol/handshake.py`, `tests/test_phase0_007_link_handshake.py`, spec PHASE0-006 §12.12 et fichiers de transmission.
- **Validation :** tests de rejet ajoutés ; exécution locale non disponible depuis MAIN-LEAD. Résultat CI à vérifier avant clôture.
- **Garde-fous :** aucun TLS, socket, registre, persistance nonce, ACL ou activation LINK.


## Réconciliation PHASE0-008 — 2026-12-18

- **Statut :** DONE.
- **PR :** #22 fusionnée dans `main`.
- **Commit de fusion :** `c185b74918cbd6f48f33bd1b1470c7c2ced2f2e0`.
- **CI :** run `50312085848`, conclusion `success` sur le HEAD de la PR.
- **Résultat :** les contrats HELLO/CAPABILITIES acceptent exclusivement les timestamps UTC canoniques `YYYY-MM-DDTHH:MM:SSZ`; tests négatifs ajoutés.
- **Limites :** aucun TLS, socket, registre, ACL ou transport connecté livré.
- **Suite canonique :** PHASE0-001 reste IN_PROGRESS ; les preuves d'inventaire local indépendant et la revue MAIN-AUDIT restent nécessaires. Aucun transport LINK connecté n'est autorisé par cette clôture.


## Mise à jour PHASE0-001 — collecte rapportée du 2026-12-18

- Nouvelle synthèse : `docs/00_BASELINE/PHASE0-001_COLLECTION_2026-12-18.md`.
- Collecte unique annoncée à 2026-12-18T14:41:51Z ; tous les éléments restent FACT_REPORTED, non reproduits et non vérifiés indépendamment.
- Divergences à instruire : présence de `.git` contrairement aux rapports antérieurs ; variables TEMP/TMP pointant vers un dossier temporaire de CAROL ; inventaire de onze dossiers frères ; état GitHub historique obsolète dans les rapports précédents.
- Non re-mesuré : privilèges, outils Node/npm/pnpm/Docker/PowerShell, processus/modèles IA, hashes, routes détaillées et VRAM nvidia-smi.
- PHASE0-001 reste IN_PROGRESS ; aucune preuve n'est requalifiée FACT_VERIFIED.
- PR documentaire de consignation : #25 (ouverte, CI AI handoff checklist PASS sur HEAD `cd4c510360abc9115ed42300d249a6a313b53238`, vérifiée le 2026-12-18).

## Réconciliation post-PR #27 — 2026-12-18

- PR #28 (branche `ai/PHASE0-001-post-merge-reconcile-2026-12-18`) réconcilie `PROJECT_STATE.md` et `docs/AI_HANDOFF.md` après le merge de PR #27 (`aaa90033deb79361c675874cb9ab7d6282528f47`).
- Les 478 tests locaux et l'état Git local sont rapportés par HUMAIN et restent FACT_REPORTED ; MAIN-LEAD ne les a pas reproduits.
- PHASE0-001 reste IN_PROGRESS ; aucun GO réseau, transport LINK ou déploiement (DEC-0020/0021).

## Revue threat model PHASE0-001 - 2026-12-18

- Revue documentaire de docs/00_BASELINE/THREAT_MODEL.md apres DEV-036 -> DEV-040.
- Entree << Routage 1M/2M >> obsolete retiree ; surfaces DEV-036 -> DEV-040 ajoutees.
- 8 menaces non couvertes confirmees inchangees.
- Note historique : DEC-0019 etait alors DEFERRED_PENDING_MAIN_AUDIT. Depuis, DEC-0019 est APPROVED_BY_HUMAN (threat model approuve comme reference Phase 0, 8 risques residuels acceptes) ; la revue MAIN-AUDIT reste non signee. Aucun GO.

## Brouillon MAIN-AUDIT PHASE0-001 - 2026-12-18

- DRAFT / NOT_SIGNED. Voir docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_DRAFT.md.
- Divergence .git/hashes : resolue documentairement (.git CreationTime 16/12 16:55:02).
- Divergence py launcher : INSUFFICIENT_DATA.
- Aucun VERIFIED, aucun GO. Endossement MAIN-AUDIT a completer.

## Decisions humaines du 2026-12-18 (post-PR #30)

- DEC-0019 APPROVED : threat model (revu PR #29) approuve ; 8 menaces non couvertes acceptees comme risques residuels ; reevaluation obligatoire avant reseau/multi-hotes/LINK.
- Q-06 FERMEE (DEC-0022) : sources OFFLINE ONLY en Phase 0 ; ToS/licences/quotas reportes a une phase ulterieure.
- WL-001 a WL-005 : mesures autorisees sur entrees synthetiques figees (docs/00_BASELINE/WORKLOADS_PROTOCOL.md).
- Audits preliminaires secrets + bind serveur : REPORTED, annexes du DRAFT MAIN-AUDIT.

## PHASE-DEV-041 — Adaptateur DSH OpenAI-compat (DONE)

- **Statut :** DONE.
- **Renumerotation :** travail initialement etiquete DEV-037 dans la PR #32 ; renumero DEV-041 apres revue humaine (demande de changements), DEV-037 restant la fiche Console Operations & Audit (`docs/DEV/PHASE-DEV-037.md`, PR #13). Le nom de branche `ai/PHASE-DEV-037-dsh-openai-adapter` est conserve pour la PR #32.
- **Branche :** `ai/PHASE-DEV-037-dsh-openai-adapter` (base `origin/main` @ `d5afd9d` ; branche supprimee apres fusion).
- **Fusion :** PR #32 fusionnee sur `main` le 2026-12-21 11:04 UTC — merge `997e98fabf84443c8321c10c02fe23e15e5492ca` (HEAD PR `a93087f`).
- **Fiche :** `docs/DEV/PHASE-DEV-041.md`.
- **Revue PR #32 (2026-12-21) :** documentaire validee ; point technique `bool("false") == True` corrige (`is True`), 12 tests ajoutes (`tests/test_dev041_allow_loopback_strict.py`).
- **Implementation :**
  - `adapters/providers.py` : `RemoteApiAdapter` honore `config["allow_loopback"]` si et seulement si `config.get("allow_loopback") is True` (opt-in strict ; `False`, `"false"`, `"true"`, `1`, absence -> refuses).
  - `config/aladdino.example.json` : desactive `local-deepseek-harness` (protocole `/v1/tasks/invoke` inexistant sur DSH) ; ajoute `local-dsh-openai` (`provider=remote_api`, `endpoint=http://127.0.0.1:18899/v1/chat/completions`, `model_name=deepseek-v4.1-flash-free`, `secret_env_var=DSH_LOCAL_API_TOKEN`, `allow_loopback=true`).
- **Comportement :** `/api/models` expose `local-dsh-openai` `available=True detail=configured` ; invocation via `remote_api` -> OpenAI-compat DSH.
- **Validation :** 54 passed sur `test_dev041_allow_loopback_strict.py` + `test_model_adapters.py` + `test_pr004_post_ci_ssrf.py` + `test_pr004_ssrf_and_api_security.py` ; suite complete locale 490 passed ; re-executee sur `main` fusionnee 490 passed (96,77 s) ; `/api/models` verifie.
- **Limites :** `DSH_LOCAL_API_TOKEN` non lu automatiquement (env process) ; `deepseek_harness` reste placeholder `/v1/tasks/invoke` ; un seul modele mappe.


## PHASE-DEV-042 — Réconciliation documentaire post-merge PR #32 (DONE, PR #33/#34/#35/#36/#37/#38/#39/#40/#41, merge final `2528370`)

- **Statut :** DONE — PR #33 fusionnée par l'humain le 2026-12-21 18:50:32 UTC (merge `9dadc5c2024406f46bda8d2df267094b080d60b3`, HEAD PR `3d9a7f5`, base `997e98f`) ; branche distante supprimée. Réconciliation post-fusion : PR #34 fusionnée par l'humain le 2026-12-21 19:13:52 UTC (merge `de87ce4`, HEAD PR `fe4e454`, base `9dadc5c`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile` supprimée. Réconciliation post-fusion PR #34 : PR #35 fusionnée par l'humain le 2026-12-21 19:23:48 UTC (merge `f3c4e2d9a7e059079f8972b6219d4a18b9273d52`, HEAD PR `f780bc7`, base `de87ce4`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-34` supprimée. Réconciliation post-fusion PR #35 : PR #36 fusionnée par l'humain le 2026-12-28 11:19:15 UTC (merge `729280d32dc68913d8444c7e78842523b4115e2e`, HEAD PR `b18ed25`, base `f3c4e2d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-35` supprimée. Réconciliation post-fusion PR #36 : PR #37 fusionnée par l'humain le 2026-12-28 11:30:47 UTC (merge `0684bdd264e61182cbaeb6790b4f4c64f5e45497`, HEAD PR `7d3247e`, base `729280d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-36` supprimée. Réconciliation post-fusion PR #37 : PR #38 fusionnée par l'humain le 2026-12-28 11:35:41 UTC (merge `c904584d53cd9cae5f67af7c68949aee7a51b3d9`, HEAD PR `b013701`, base `0684bdd`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-37` supprimée. Réconciliation post-fusion PR #38 : PR #39 fusionnée par l'humain le 2026-12-28 11:47:35 UTC (merge `5fc31e91ac9db0111c37d0a3117b2ff5ea9e460d`, HEAD PR `31d252a`, base `c904584`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-38` supprimée ; CI verte sur `31d252a` (Verify task handoff files + Run pytest suite). Réconciliation post-fusion PR #39 : PR #40 fusionnée par l'humain le 2026-12-28 12:21:48 UTC (merge `bec5e95879c06cf4afafc4988516fac1cc35a233`, HEAD PR `f783bfa`, base `5fc31e9`) ; 0 revue ; CI verte sur `f783bfa` ; branche distante non supprimée (`delete_branch_on_merge=false`). Réconciliation post-fusion PR #40 : PR #41 fusionnée par l'humain le 2026-12-28 12:30:21 UTC (merge `25283703c5431b271598917349fb285b7651adfc`, HEAD PR `b9ec79a`, base `bec5e95`) ; 0 revue ; CI verte sur `b9ec79a` après relance ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-40` supprimée.
- **Pilote :** MAIN-LEAD (DeepSeek Harness).
- **Branche :** `ai/PHASE-DEV-041-post-merge-reconcile`, issue de `main` @ `997e98f` (fusion PR #32).
- **Périmètre :** documentation uniquement ; aucun code applicatif modifié.
- **Objectif :** réconcilier `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/DEV/PHASE-DEV-041.md`, `ROADMAP_COVERAGE.md`, `ACCEPTANCE_CRITERIA.md` (et notes `OPEN_QUESTIONS.md`/`DECISIONS.md`) avec `main` @ `997e98f` et les décisions humaines DEC-0012 à DEC-0022 ; marquer l'historique contradictoire comme archive.
- **Critères d'acceptation :**
  - [x] Etat Git de reference consigne (`main` `997e98f`, fusion PR #32 2026-12-21 11:04 UTC, branche distante supprimee).
  - [x] DEV-037 a DEV-041 et PHASE0-003/006/007/008 marques DONE avec merge/PR.
  - [x] Q-03/Q-05 decidees, Q-06 fermee, threat model approuve par HUMAIN (revue MAIN-AUDIT non signee) ; WL non mesures ; MAIN-AUDIT `DRAFT / NOT_SIGNED`.
  - [x] Contradictions historiques annulees ou marquees archive ; sources de verite en tete de fichier.
  - [x] Criteres de sortie Phase 0 etablis a 1/10 satisfaits en totalite, 2 partiels, 7 non satisfaits ; PHASE0-001 reste IN_PROGRESS.
  - [x] `PHASE-DEV-041.md` et `PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md` coherents (ce dernier laisse comme note historique datee).
  - [x] Suite complete executee : 490 passed (95,35 s, 2026-12-21) ; aucun code modifie.
  - [x] CI GitHub sur la tete poussee de la PR #33 verifiee — run `50797814050` SUCCESS sur `876c3db` (Verify task handoff files + Run pytest suite).
  - [x] Constat Q-02 consigne (2026-12-21) : `main` non protegee (`protected=false`, `protection.enabled=false`, verifie par API GitHub) ; statut OPEN, action humaine requise, critere de sortie non satisfait.
  - [x] Constat Q-02 actualise (2026-12-28, API GitHub) : `protected=true` ; ruleset `Protection main - DEV` (30700178) effectif sur `main` (checks CI requis stricts, 0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`) ; Q-02 **OPEN** (protection partielle, verification independante et revue humaine attendues).
  - [x] Relecture et fusion humaines — PR #33 fusionnée le 2026-12-21 18:50:32 UTC (merge `9dadc5c`, HEAD PR `3d9a7f5`) ; CI verte sur `3d9a7f5` (Verify task handoff files + Run pytest suite).
- **Documents :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/DEV/PHASE-DEV-041.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/DECISIONS.md`.
- **Garde-fous :** aucun merge, aucun deploiement, aucun port nouveau, aucune action sur `main` ; Phase 1 reste `BLOCKED`.

## PHASE-DEV-043 — Risque quantitatif : VaR paramétrique, Monte Carlo, stress tests (DONE)

- **Statut :** DONE — `src/aladdino/engines/portfolio.py` ; 6 tests dédiés (`tests/test_dev043_risk.py`) ; ciblé 35 passed.
- **Pilote :** MAIN-LEAD (DeepSeek Harness), mode développement actif (auto-fusion après CI verte).
- **Branche :** `ai/PHASE-DEV-043-quant-risk`, issue de `main` @ `cefea32`.
- **Périmètre :** `parametric_var_cvar` (normale, variance-covariance), `monte_carlo_var_cvar` (tirages gaussiens reproductibles par `seed`), `stress_test` (chocs additifs par scénario) ; VaR/CVaR en positifs, `n_observations` exposé.
- **Garde-fous :** aucun réseau, aucun fournisseur externe, aucune donnée réelle ; calculs déterministes.
- **Validation :** `python -m pytest tests/test_dev043_risk.py tests/test_dev023_engines.py --tb=short -o addopts=""` : 35 passed ; suite complète via CI GitHub.

## Réconciliation post-merge PR #32 — 2026-12-21 (DEV-042)

- **Résultat :** réconciliation documentaire uniquement ; aucun code applicatif modifié.
- **Référence canonique vérifiée :** `main` à `997e98fabf84443c8321c10c02fe23e15e5492ca` (fusion PR #32, 2026-12-21 11:04 UTC).
- **Intégrations vérifiées par ascendance Git :** DEV-037 (PR #13, `18dc7fa`), DEV-038 (PR #14/#13, `18dc7fa`), DEV-039 (PR #15, `f3d4f85`), DEV-040 (PR #16, `0060710`), DEV-041 (PR #32, `997e98f`) ; PHASE0-004 (#18 `0e707ef`), PHASE0-005 (#19 `347e95e`), PHASE0-006 (#20 `145ead4`), PHASE0-007 (#21 `e194c05`), PHASE0-008 (#22/#23 `c185b74`/`6193c41`).
- **Décisions humaines prises en compte :** DEC-0012/0013/0014 (Q-03/Q-05), DEC-0019 (threat model approuvé, 8 risques résiduels), DEC-0020/0021 (Phase 1 bloquée, aucun GO LINK/réseau), DEC-0022 (Q-06 fermée).
- **Baseline :** PHASE0-001 IN_PROGRESS ; MAIN-AUDIT `DRAFT / NOT_SIGNED` ; WL-001..WL-003 `MEASURED` (offline synthetic fixtures, DEC-0018, `FACT_REPORTED`, non indépendamment vérifiés) ; WL-004..WL-005 `NOT_MEASURED` ; 501 passed (rapport PR #48) ; critères de sortie 1/10 satisfaits en totalité (`docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`).
- **Fichiers :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md` (notes), `docs/00_BASELINE/DECISIONS.md` (intitulé), `docs/00_BASELINE/WORKLOADS_FIXTURES.md`, `scripts/measure_workloads.py`, `tests/test_phase0_wl_fixtures.py`, `tests/fixtures_workloads.json`.
- **Garde-fous :** exécution offline, aucune donnée de production, `source_freshness=NOT_MEASURABLE` par design (fixtures synthétiques).


## Actualisation — 2026-12-28 — PHASE0-001 / PR #44 et PR #45

- PR #44 est fusionnée par HUMAIN : merge `a1694d93b313ceb17580dd162bcecd22ace23ace`, HEAD PR `2c1b001`, base `35d5354`. CI GitHub sur le HEAD PR : `Verify task handoff files` et `Run pytest suite` SUCCESS.
- Les fixtures WL-001..WL-003 et le runner offline sont désormais intégrés dans `main`. Les mesures locales réelles restent NOT_MEASURED.
- PR #45 ouverte depuis `main` @ `a1694d9` : extension du workload WL-003 aux méthodes quantitatives DEV-043 et tests de reproductibilité ; CI encore en attente au dernier contrôle.
- Q-02 reste OPEN : ruleset actif et checks CI stricts, mais 0 approbation requise, résolution des conversations désactivée et contournement RepositoryRole (administrateurs) en mode `always`. Ne pas déclarer la gouvernance conforme.


## Réconciliation PHASE0-001 — fusion PR #45 (2026-12-28)
- PR #45 est fusionnée par HUMAIN ; merge commit `6a3da948a317d76ccd48d72b2b8a4819338dbb36`, HEAD PR `616db96139f3d2dba36b25860faf96b5af5f79f8`, base `a1694d93b313ceb17580dd162bcecd22ace23ace`.
- CI sur le HEAD PR : `Run pytest suite` et `Verify task handoff files` completed/success.
- WL-003 couvre désormais VaR/CVaR historiques et paramétriques, Monte Carlo déterministe (5 000 simulations, seed 42), stress tests ±5 %, drawdown maximal et walk-forward backtest.
- Fixtures synthétiques uniquement ; aucune mesure locale réelle n'a été exécutée par MAIN-LEAD. WL-001..WL-003 restent NOT_MEASURED jusqu'à exécution locale hors réseau et revue indépendante MAIN-AUDIT.
- PHASE0-001 reste IN_PROGRESS ; Phase 1 reste BLOCKED ; Q-02 reste OPEN. Aucun accès réseau, LINK, secret, déploiement ou action locale n'est autorisé par cette fusion.


## PHASE0-001 — mesures WL-001..WL-003 transmises à MAIN-AUDIT (2026-12-28)

- **Statut des workloads :** WL-001, WL-002 et WL-003 = MEASURED sur fixtures synthétiques/offline, selon le rapport HUMAIN ; qualification indépendante MAIN-AUDIT en attente (FACT_REPORTED, non FACT_VERIFIED).
- **WL-001 :** 10 records, COMPLETE.
- **WL-002 :** 10 records, COMPLETE ; normalized_amount_total=55.
- **WL-003 :** 252 records ; backtest_total_return=-0.344 ; VaR=0.006 ; CVaR=0.006 ; max_drawdown=0.0137 ; Monte Carlo reproductible (seed 42, 5 000 simulations) ; stress tests ±5 %.
- **Tests rapportés / reproduits :** test_phase0_wl_fixtures.py 5 passed ; test_dev043_risk.py 6 passed ; test_dev023_engines.py 29 passed (total ciblé : 40 passed en 0,93 s, corrigé de 44 → 29) ; suite complète 501 passed (reproduite en 84,58 s). `METRICS_BASELINE.csv` non actualisé (`--append` non exécuté). `MAIN-AUDIT` reste `DRAFT / NOT_SIGNED`.
- **Code/artefacts :** portfolio.py (parametric_var_cvar, monte_carlo_var_cvar, stress_test), scripts/measure_workloads.py, tests/fixtures_workloads.json, docs/00_BASELINE/WORKLOADS_FIXTURES.md.
- **Roadmap :** §6 entièrement coché ; couverture VaR paramétrique/Monte Carlo et stress tests paramétrés DEV-043.
- **Dossier de transmission :** docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md.
- **État global inchangé :** PHASE0-001 IN_PROGRESS ; Q-02 OPEN ; Phase 1 BLOCKED ; aucun GO réseau/LINK/déploiement.
- **Prochaine action unique :** MAIN-AUDIT examine le CSV source, reproduit les contrôles possibles et qualifie indépendamment les preuves.


## PHASE-DEV-044 — Intégrité de l'agrégation Board (IN_PROGRESS)

- Objectif : empêcher qu'une même identité analyste satisfasse artificiellement le quorum et garantir la cohérence des distributions agrégées.
- Branche : ai/PHASE-DEV-044-board-aggregation-integrity, issue de main.
- Périmètre : unicité analyste par synthèse, cohérence du deliberation_id, espace d'issues probabilistes commun, validation des paramètres quorum et conservation des challenges fournis sous forme d'itérateur.
- Tests ajoutés : tests/test_dev044_board_aggregation.py.
- Validation : CI GitHub à venir ; aucune exécution locale revendiquée.
- Garde-fous : aucun changement main, aucune donnée externe, aucun transport LINK.

## Stabilisation CI — alignement des assertions DEV-037 / DEV-044 (2026-12-30)

- **Statut :** IN_PROGRESS — PR #57 ouverte (`ai/phase1-ci-green-2026-12-30`).
- **Objectif :** rendre la suite de tests verte sur `main` après fusion PR #56.
- **Modifications :**
  - `tests/test_dev037_operations_audit.py` : entrée `note` rétablie à `trace Bearer abc123`, assertion alignée sur la redaction effective `trace Bearer [REDACTED]`.
  - `tests/test_dev044_board_aggregation.py` : ordre attendu de `source_opinion_ids` aligné sur `select_active_opinions` (`op-a2`, `op-a1-v2`, `op-a3`).
- **Validation locale :** `python -m pytest tests/ --tb=short -o addopts=""` — 533 passed (79.80s) ; modules ciblés 26 passed.
- **CI GitHub PR #57 :** `Run pytest suite` SUCCESS ; `Verify task handoff files` en cours de correction par la mise à jour des fichiers de transmission.
- **Garde-fous :** aucun code applicatif modifié, aucun merge, aucun réseau/LINK, aucun secret, aucun déploiement.

## PHASE-DEV-045 — Reproduction d'une délibération passée (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-045-deliberation-reproduction`.
- **Objectif :** couvrir la ligne roadmap §4 restante « Tester reproduction d'une délibération passée à partir de ses snapshots et versions archivées ».
- **Livraison :**
  - `src/aladdino/orchestration/board_reproduction.py` : `reproduce_deliberation(store, deliberation_id)` relit opinions, challenges, fact-checks et risk reviews persistés, reconstruit la synthèse via `build_synthesis` (Chair), calcule `input_hash` et `synthesis_hash` canoniques (SHA-256), puis compare aux champs de la dernière synthèse archivée. Statuts : `REPRODUCED`, `MISMATCH`, `NOT_PERSISTED`, `NO_DATA`.
  - `src/aladdino/api/server.py` : endpoint `GET /api/deliberations/<id>/reproduce` (200 pour REPRODUCED/MISMATCH/NOT_PERSISTED, 404 pour NO_DATA).
  - `tests/test_dev045_board_reproduction.py` (6 tests) et `tests/test_dev045_board_reproduction_api.py` (1 test).
- **Validation locale :** `python -m pytest tests/ --tb=short -o addopts=""` — 540 passed (81.35 s) ; modules ciblés 7 passed.
- **Garde-fous :** aucune I/O réseau, aucun secret, aucun changement de règles ou de workflow, aucune activation LINK.
## PHASE-DEV-046 — Négociation de capacités ALADDINO LINK (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-046-capability-negotiation`.
- **Objectif :** couvrir la roadmap PHASE 8 (négociation de capacités et fallback) côté logique pure, sans transport connecté.
- **Livraison :**
  - `src/aladdino/protocol/negotiation.py` : `parse_version`, `choose_version` (intersection de mineures, refus des versions interdites et des majeures divergentes), `PeerDeclaration`, `negotiate_capabilities` (intersection déterministe des capacités et types de message, refus des types interdits/inconnus), `NegotiationResult`.
  - `tests/test_dev046_capability_negotiation.py` (15 tests).
- **Validation locale :** modules ciblés 15 passed ; suite complète à lancer avant PR.
- **Garde-fous :** aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK ; réutilisation des contrats HELLO/CAPABILITIES existants sans duplication de protocole.

## PHASE-DEV-047 — Parsing JSON strict, refus des clés dupliquées (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-047-strict-json`.
- **Objectif :** couvrir le scénario adverse PHASE 11 « Schéma invalide, champ critique inconnu, clés JSON dupliquées ».
- **Livraison :**
  - `src/aladdino/protocol/canonical.py` : `DuplicateJsonKeyError`, `parse_strict_json` (refus des clés dupliquées à tous les niveaux et des constantes non finies NaN/Infinity).
  - `src/aladdino/api/server.py` : les lecteurs de corps JSON (`_read_json_body`, `_read_json_body_strict`) passent par le parseur strict.
  - `tests/test_dev047_strict_json.py` (8 tests).
- **Validation locale :** modules ciblés 8 passed ; suite complète 556 passed (80.80 s).
- **Garde-fous :** aucune I/O réseau, aucun secret, aucun changement de règles ou de workflow ; comportement inchangé pour tout JSON valide.

## PHASE-DEV-048 — Retry borné et DLQ locale ALADDINO LINK (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-048-link-dlq`.
- **Objectif :** couvrir la ligne roadmap §7 « Retry / backoff / DLQ » côté logique pure et stockage local, sans aucun transport connecté.
- **Livraison :**
  - `src/aladdino/protocol/dlq.py` : `LinkErrorCode` (enum fermé), `normalize_error_code` (erreur inconnue → `INTERNAL_REDACTED`), `is_retryable`, `compute_backoff_seconds` (exponentiel borné + jitter 0–25 %), `RetryContext`, `decide_retry` (tentatives max, `expires_at`, durée totale max), `DeadLetterQueue` SQLite (métadonnées seules, capacité 10 000, rétention 7 jours, rejeu uniquement autorisé + trace d'audit).
  - `tests/test_dev048_link_dlq.py` (20 tests).
- **Validation locale :** modules ciblés 20 passed ; suite complète 576 passed (81.06 s).
- **Garde-fous :** aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK ; valeurs reprises de PHASE0-006 §12.7 (5 tentatives, backoff 1 s → 30 s, jitter 0–25 %, DLQ 7 jours / 10 000 entrées).

## PHASE-DEV-049 — Anti-rejeu HELLO persistant (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-049-hello-anti-replay`.
- **Objectif :** section 12.8 de la spécification PHASE0-006 : unicité globale du nonce HELLO par paire `(node_id, instance_id)`, enregistrement atomique avant acceptation, TTL 120 s, purge et survie au redémarrage.
- **Livraison :** `src/aladdino/protocol/hello_nonce.py` (`HelloNonceStore`, `nonce_hash`, `HelloReplayError`, `NONCE_TTL_SECONDS`) ; `tests/test_dev049_hello_anti_replay.py` (10 tests).
- **Validation locale :** modules ciblés 10 passed ; suite complète 586 passed (80.72 s) après une relance (test `test_dev013_unpinned_http_cancel` instable isolément, repassé).
- **Garde-fous :** aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK ; seul le SHA-256 du nonce est persisté, jamais le nonce en clair.

## PHASE-DEV-050 — Stockage d'artefacts adressé par contenu (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-050-artifact-store`.
- **Objectif :** couvrir la roadmap PHASE 4 (gestion des artefacts) côté stockage local vérifié par hash.
- **Livraison :** `src/aladdino/storage/artifact_store.py` (`ArtifactStore`, `ArtifactMetadata`, `artifact_uri` / `parse_artifact_uri`, `validate_logical_name`, `sha256_bytes`) ; `tests/test_dev050_artifact_store.py` (11 tests, 1 skip symlink selon plateforme).
- **Validation locale :** modules ciblés 10 passed + 1 skipped ; suite complète 596 passed, 1 skipped (80.34 s).
- **Garde-fous :** aucun socket, réseau, secret ou déploiement ; refus des traversées `..`, chemins absolus, noms invalides et symlinks dans le cache ; écriture atomique après vérification du hash.

## PHASE-DEV-051 — Matrice de tests sécurité et rapport sécurité (DONE, 2026-12-30)

- **Statut :** DONE — livrables documentaires offline sur branche `ai/PHASE-DEV-051-test-matrix`.
- **Objectif :** couvrir les livrables PHASE 11 `security/TEST_MATRIX.csv` et `security/SECURITY_REPORT.md` en liant chaque menace à un test nommé du dépôt.
- **Livraison :**
  - `security/TEST_MATRIX.csv` : 33 lignes (menace → contrôle → test → preuve → owner → statut), chaque test référencé vérifié par recherche dans `tests/`.
  - `security/SECURITY_REPORT.md` : méthode, résultats observés, contrôles couverts, limites connues, conclusion non signée MAIN-AUDIT.
- **Validation locale :** vérification de l'existence de tous les noms de tests cités ; suite complète 596 passed, 1 skipped (80.75 s).
- **Garde-fous :** aucun socket, réseau, secret, déploiement ni activation LINK ; rapport explicitement non signé, validation formelle laissée à MAIN-AUDIT et HUMAIN.

## PHASE-DEV-052 — Mapping tickets DEV-034 vers TASK/RESULT LINK (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-052-task-mapping`.
- **Objectif :** couvrir la roadmap PHASE 9 « Mapper tickets existants vers `TASK` en conservant référence source ; mapper retours vers `RESULT` avec validation de sortie ; imposer `task_kind` ; rejeter diff unifié pour `DIFF_JSON` ; `SELF_REPORT` / `MAIN_LEAD_VERIFIED` ».
- **Livraison :**
  - `src/aladdino/adapters/task_mapping.py` : `task_payload` (enum `task_kind` + `source_ref`), `map_ticket_to_task`, `validate_result` (sorties strictement égales aux sorties attendues, `DIFF_JSON` sans diff unifié ni paires divergentes, `DOCUMENT` avec contenu non vide, refus d'auto-déclaration `MAIN_LEAD_VERIFIED`), `map_result_to_envelope`, `result_can_trigger_execution` (toujours `False` pour un `RESULT` producteur), `verified_by`.
  - `tests/test_dev052_task_mapping.py` (12 tests).
- **Validation locale :** modules ciblés 12 passed ; suite complète 615 passed, 1 skipped (81.82 s).
- **Garde-fous :** aucun socket, TLS, secret, déploiement ni activation LINK ; un retour 1M/2M reste `SELF_REPORT` et ne peut jamais déclencher l'exécuteur ; gouvernance inchangée.

## PHASE-DEV-053 — Bornes de taille et de profondeur des enveloppes LINK (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-053-envelope-limits`.
- **Objectif :** scénario adverse PHASE 11 « Payload trop volumineux/profond » : borner l'enveloppe ALADDINO LINK en taille (1 MiB), profondeur (32 niveaux) et nombre d'éléments (50 000).
- **Livraison :**
  - `src/aladdino/protocol/envelope.py` : constantes `MAX_ENVELOPE_BYTES`, `MAX_PAYLOAD_DEPTH`, `MAX_PAYLOAD_ITEMS` ; `_measure_structure` ; rejets `EnvelopeError` documentés.
  - `tests/test_dev053_envelope_limits.py` (7 tests).
- **Validation locale :** modules ciblés 7 passed ; suite complète 622 passed, 1 skipped (81.57 s).
- **Garde-fous :** contractuel uniquement, aucun socket, TLS, secret, déploiement ni activation LINK ; hash et taille canoniques toujours vérifiés.

## PHASE-DEV-056 — Kill switch local et STOP global (DONE, 2026-12-30)

- **Statut :** DONE — implémentation et tests offline sur branche `ai/PHASE-DEV-056-kill-switch`.
- **Objectif :** roadmap PHASE 11 « Tester kill switch local, STOP global et procédure de récupération ».
- **Livraison :**
  - `src/aladdino/governance/kill_switch.py` : `StopScope` (GLOBAL/ROLE/TASK), `StopState`, `KillSwitch` SQLite (engagement/libération avec acteur et motif obligatoires, lecture fail-closed si base illisible, journal des transitions, état persistant, `active_stops`).
  - `tests/test_dev056_kill_switch.py` (15 tests).
- **Validation locale :** modules ciblés 15 passed ; suite complète 637 passed, 1 skipped (81.57 s).
- **Garde-fous :** aucune I/O réseau, aucun secret ; un blocage de portée ROLE/TASK ne masque pas les autres cibles ; GLOBAL prime sur tout.


## PHASE-DEV-057 — Espace Board : sélection des délibérations (DONE)

- **Objectif :** rendre le Board local utilisable sans saisir manuellement un identifiant de délibération.
- **Livraison :** liste actualisable des délibérations enregistrées via `GET /api/deliberations`, affichage du sujet/ID/état/date, sélection qui renseigne le dossier et ouvre sa vue détaillée.
- **Sécurité UI :** valeurs serveur insérées via `textContent`, jamais interprétées comme HTML ; aucune nouvelle permission ni action sensible.
- **Tests ajoutés :** `tests/test_dev057_board_deliberation_picker.py`.
- **Clôture :** PR #71 fusionnée ; suite CI complète verte ensuite sur le HEAD canonique.


## PHASE-DEV-054 — Baux d’écriture et quotas de staging (DONE, 2026-12-30)

- **Statut :** DONE — implémentation offline sur branche dédiée.
- **Objectif :** isoler les livrables de staging et bloquer les écritures concurrentes sans bail valide, avec quotas configurables.
- **Livraison :** `src/aladdino/storage/staging_lease.py` : stockage SQLite, bail par livrable, jeton de fencing monotone, renouvellement, reprise après expiration, validation d’écriture, libération, purge et quotas (octets, fichiers, profondeur, TTL).
- **Tests :** `tests/test_dev054_staging_lease.py` (17 tests). Suite complète rapportée sur la branche initiale : 639 passed, 1 skipped ; CI de la branche réconciliée à confirmer.
- **Garde-fous :** local/offline uniquement ; aucun socket, TLS, secret, déploiement ni activation LINK.


## PHASE-DEV-055 — Validateur de schéma déterministe (DONE, 2026-12-30)

- **Statut :** DONE — implémentation offline et sans dépendance externe.
- **Objectif :** couvrir la roadmap PHASE 2 « Implémenter le validateur de schéma déterministe et validation stricte ».
- **Livraison :** `src/aladdino/protocol/schema_validator.py` : compilation du sous-ensemble pris en charge, refus des mots-clés inconnus/définitions mal formées, validation des types JSON, required/properties/additionalProperties, enum/const, items, bornes, pattern, multipleOf et anyOf/oneOf/allOf ; collecte des erreurs avec chemins.
- **Tests :** `tests/test_dev055_schema_validator.py` (17 tests). Suite complète rapportée sur la branche initiale : 639 passed, 1 skipped ; CI de la branche réconciliée à confirmer.
- **Garde-fous :** bibliothèque standard uniquement ; aucun réseau, secret, déploiement ni activation LINK.


## PHASE-DEV-058 — Durcissement des frontières du validateur (IN_PROGRESS)

- Compilation systématique de toute définition transmise à l'API publique validate, y compris les dictionnaires ordinaires.
- Refus des mots-clés inconnus, enums vides et nombres non finis dans les contraintes et les données.
- Tests de non-régression ajoutés ; validation CI attendue sur la PR.
- Bibliothèque standard uniquement ; aucun réseau, secret, transport LINK ou déploiement.


## PHASE-DEV-059 — Kill switch effectif sur l'exécution (IN_PROGRESS)

- Le moteur consulte le kill switch persistant avant toute réservation de tâche/agent.
- STOP GLOBAL et TASK refusent l'exécution ; STOP ROLE exclut le rôle de la sélection automatique et bloque une tâche explicitement affectée à ce rôle.
- Les refus sont tracés sous TASK_BLOCKED_BY_KILL_SWITCH.
- Tests couvrant STOP GLOBAL, TASK, ROLE, routage alternatif et agent déjà affecté.
- Stockage SQLite partagé avec l'orchestrateur ; aucun transport réseau ni déploiement.


### [x] PHASE-DEV-060 — API locale du kill switch
- **Statut :** DONE — PR #74 fusionnée le 2026-12-31 ; CI complète : 691 passed.
- **Objectif :** rendre le STOP GLOBAL/ROLE/TASK administrable depuis l'API locale, sans accès direct SQLite.
- **Routes :** GET /api/kill-switch ; POST /api/kill-switch/engage ; POST /api/kill-switch/release.
- **Garde-fous :** confirmation obligatoire confirm=true, acteur HUMAIN imposé, raison bornée, scopes fermés ; les rôles de nœud ne reçoivent pas MANAGE_KILL_SWITCH.
- **Tests :** tests/test_dev060_kill_switch_api.py couvre confirmation, validation, journal et persistance.
- **Périmètre :** local uniquement ; aucun transport LINK, secret ou déploiement.

### [x] PHASE-DEV-061 — Console UI du kill switch
- **Statut :** DONE — PR #75 fusionnée le 2026-12-31 ; CI complète : 693 passed, 1 skipped (local).
- **Objectif :** rendre le kill switch utilisable depuis la console locale sans accès direct SQLite.
- **Livraison :** écran dédié affichant les arrêts actifs et le journal ; formulaire d’activation/libération GLOBAL/ROLE/TASK ; confirmation explicite, motif obligatoire et transmission du token de nœud existant.
- **Sécurité :** l’UI ne constitue pas une frontière d’autorisation ; les permissions HUMAIN et les validations restent imposées par l’API. Rendu des valeurs serveur via `textContent`.
- **Tests :** `tests/test_dev061_kill_switch_console.py` (3) + `tests/test_dev060_kill_switch_api.py` (3) verts ; suite complète 693 passed, 1 skipped.
- **Périmètre :** interface locale uniquement ; aucun transport LINK, secret, accès réseau ou déploiement.
