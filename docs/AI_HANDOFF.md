# Journal de transmission entre IA

Ce journal est append-only : chaque agent ajoute une entrée à la fin. Ne pas recopier ici tout le code ou l'historique Git. Le résumé courant reste dans `PROJECT_STATE.md`, le travail planifié dans `TASKS.md`.

## Procédure de fin de session

Avant de céder la main, l'agent doit :
1. Enregistrer le statut et cocher uniquement les critères effectivement validés dans `TASKS.md`.
2. Mettre à jour `PROJECT_STATE.md` avec une prochaine tâche unique.
3. Ajouter une entrée au journal ci-dessous.
4. Committer les changements de sa tâche et mentionner le SHA ou le lien de PR.
5. Signaler les tests réellement exécutés et les tests non exécutés.
6. Si la tâche est bloquée, décrire la décision ou dépendance exacte nécessaire.

## Format obligatoire d'une entrée

### YYYY-MM-DD — TASK-ID — DONE / IN_PROGRESS / BLOCKED
- **Agent / modèle :**
- **Résumé :**
- **Fichiers modifiés :**
- **Validation exécutée :**
- **Résultat / preuves :**
- **Commit / PR :**
- **Risques ou points d'attention :**
- **Prochaine action recommandée :**

---

## Journal

### 2026-12-16 — INIT-001 — DONE
- **Agent / modèle :** Assistant IA (initialisation du processus)
- **Résumé :** inspection du dépôt initial et création du système de suivi multi-IA.
- **Fichiers modifiés :** `README.md`, `AGENTS.md`, `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/workflows/ai-handoff-check.yml`.
- **Validation exécutée :** lecture des métadonnées du dépôt et du README initial ; aucune suite de tests produit disponible à ce stade.
- **Résultat / preuves :** le dépôt initial ne contenait qu'un README avec le titre du projet ; aucune fonctionnalité produit n'a été déclarée terminée.
- **Commit / PR :** commits d'initialisation sur `main` : `dd4ba67`, `84a9d68`, `3c2a0cd`, `71c1547`, `9003263`, `0c43823` ; workflow `ai-handoff-check.yml` : `16bab5a` ; mise à jour du journal : `14199a8`. Issue de départ : [#1](https://github.com/aladdinobywhiterock/ALADDINO-2.0/issues/1).
- **Risques ou points d'attention :** périmètre produit, stack et fonctionnalités encore inconnus.
- **Prochaine action recommandée :** prendre `AUDIT-001` et recueillir les exigences du propriétaire.

### 2026-12-16 — PHASE0-001 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT), avec inventaire local à déléguer à DeepSeekHarness / Antigravity.
- **Résumé :** intégration proposée de la roadmap et du changelog v2.0.0 ; audit GitHub ; création des premiers artefacts de baseline Phase 0.
- **Fichiers modifiés :** `ROADMAP_ALADDINO_2.0.md`, `CHANGELOG_ALADDINO_2.0.md`, `docs/00_BASELINE/REPOSITORY_AUDIT.md`, `ENVIRONMENT_INVENTORY.md`, `WORKLOADS.json`, `OPEN_QUESTIONS.md`, `THREAT_MODEL.md`, `ACCEPTANCE_CRITERIA.md`, `DECISIONS.md`, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** lecture GitHub des branches, PR, issues, fichiers de pilotage et arborescence main ; lecture des deux documents fournis ; hashes SHA-256 déjà relevés côté fichiers sources dans la conversation.
- **Résultat / preuves :** main observée à `a7b52078b842d55677f560836d28ee64f699b19e` ; PR #2 ouverte/non fusionnée ; code applicatif et stack non repérés sur main ; baseline locale et mesures non disponibles.
- **Commit / PR :** branche `ai/PHASE0-001-baseline-audit` ; PR à créer après synchronisation des fichiers de transmission.
- **Risques ou points d'attention :** ne pas déclarer la Phase 0 terminée ; environnement local, réseau, permissions et validation indépendante restent à obtenir. Pas d'installation, merge ni action canonique.
- **Prochaine action recommandée :** exécuter la fiche de collecte locale en lecture seule avec DeepSeekHarness / Antigravity, puis revue MAIN-AUDIT.

### 2026-12-16 — PHASE0-001 — IN_PROGRESS (complément)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** ajout d'une mission de collecte locale en lecture seule, prête à être transmise à DeepSeekHarness et Antigravity.
- **Fichiers modifiés :** `docs/00_BASELINE/LOCAL_COLLECTION_TASK.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** vérification du contenu de la branche et de la PR #3 via API GitHub ; le diff contient les livrables attendus.
- **Résultat / preuves :** mission locale documentée ; aucun accès local direct ni commande locale exécutée par MAIN-LEAD.
- **Commit / PR :** branche `ai/PHASE0-001-baseline-audit`, PR #3.
- **Risques ou points d'attention :** ne pas transmettre de secret ; ne pas lancer de benchmark ou modification de configuration.
- **Prochaine action recommandée :** faire exécuter la mission de collecte en lecture seule par les agents locaux et remettre le rapport à MAIN-LEAD.

### 2026-12-16 — PHASE0-001 — rapport local Antigravity reçu
- **Agent / modèle :** rapport produit par Antigravity ; consolidation par MAIN-LEAD.
- **Résumé :** collecte factuelle déclarée en lecture seule sur un poste Windows 11 Famille ; aucun changement local, installation, ouverture de port ou benchmark déclaré.
- **Fichiers modifiés :** `docs/00_BASELINE/PHASE0-001_LOCAL_COLLECTION_REPORT.md`, `ENVIRONMENT_INVENTORY.md`, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** le rapport fourni a été structuré dans le dépôt de travail ; PR #2 et #3 contrôlées comme ouvertes/non fusionnées et mergeable au moment de la vérification.
- **Résultat / preuves :** Windows 11, i7-10750H, 31,77 GB RAM, RTX 2070 Max-Q 8 GiB ; Antigravity, DeepSeek Harness et Ollama cohabitent sur le même hôte ; 1,4 GB RAM libre au relevé ; workloads non mesurés ; sources de données non vérifiées.
- **Commit / PR :** branche `ai/PHASE0-001-baseline-audit`, PR #3.
- **Risques ou points d'attention :** données de collecte rapportées, non reproduites indépendamment ; PC-A reste une proposition ; isolation, réseau, sources et zones canoniques inconnus ; pas de merge autorisé.
- **Prochaine action recommandée :** MAIN-AUDIT reproduit les constats non sensibles et le propriétaire tranche les décisions de topologie et de gouvernance.

### 2026-12-16 — PHASE0-002 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT), transmission à Antigravity et DeepSeekHarness ; revue attendue de MAIN-AUDIT.
- **Résumé :** préparation d'une vérification indépendante et d'une clarification de la topologie à partir du rapport local existant. Cette entrée ne confirme pas le rôle PC-A.
- **Fichiers modifiés :** `docs/00_BASELINE/AGENT_HANDOFF_NEXT.md`, `TASKS.md`, `PROJECT_STATE.md`, `OPEN_QUESTIONS.md`, `DECISIONS.md`, `ENVIRONMENT_INVENTORY.md`.
- **Validation exécutée :** lecture des versions actuelles de ces fichiers sur la branche PR #3 et inspection des PR/issues ouvertes ; aucune commande locale ni benchmark exécuté.
- **Résultat / preuves :** les constats matériels restent FACT_REPORTED ; topologie, réseau inter-nœuds, permissions, zones canoniques et sources de données restent UNKNOWN.
- **Commit / PR :** branche `ai/PHASE0-001-baseline-audit`, PR #3 ; commit de création de la fiche de mission : `a33bfd9374eb94f3ea81fa6facefa703796ec4d1`.
- **Risques ou points d'attention :** Antigravity et DeepSeekHarness partagent le même hôte/session selon le rapport ; leur indépendance technique n'est pas acquise. Aucun agent ne peut s'auto-approuver.
- **Prochaine action recommandée :** transmettre la fiche `AGENT_HANDOFF_NEXT.md`, récupérer les rapports séparés, puis demander la revue MAIN-AUDIT.


### 2026-12-16 — PHASE0-002 — rapport Antigravity reçu
- **Agent / modèle :** Antigravity IDE 2.10.0 ; session déclarée Gemini 4 Hydrogen (High).
- **Résumé :** seconde collecte locale en lecture seule du poste Windows ; reproduction des principaux éléments matériels/logiciels et ajout des routes IPv4/adaptateurs complets.
- **Fichiers modifiés :** `docs/00_BASELINE/PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`, `ENVIRONMENT_INVENTORY.md`, `OPEN_QUESTIONS.md`, `DECISIONS.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** rapport et sorties expurgées intégrés dans la branche PR #3 ; aucun benchmark, scan ou changement local effectué.
- **Résultat / preuves :** Windows 11 build 26300, i7-10750H, 31,77 GiB RAM avec 4,7 GiB disponibles à 16:34:41Z, RTX 2070 Max-Q avec 8192 MiB via nvidia-smi ; routes Wi-Fi, VirtualBox et WSL/Hyper-V observées ; workspace ALADDINO 2.0 sans .git ; hashes locaux reproduits.
- **Commit / PR :** branche `ai/PHASE0-001-baseline-audit`, PR #3 ; rapport créé au commit `da2d1831e8f6fa3a673d89652f8033324f9e6ec3`.
- **Risques ou points d'attention :** mesures RAM instantanées ; présence d'interfaces virtuelles ne prouve pas une isolation sécurisée ; PC-A non attribué ; DeepSeekHarness et MAIN-AUDIT restent à faire ; pas de GO Phase 1.
- **Prochaine action recommandée :** demander à DeepSeekHarness une contre-vérification documentaire distincte, puis faire examiner les preuves par MAIN-AUDIT.

### 2026-12-16 — PHASE-DEV-001 — DONE
- **Agent / modèle :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High))
- **Résumé :** audit en lecture seule des répertoires locaux réutilisables (`ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`), définition de l'architecture modulaire Python 3.12 et création du socle initial `src/aladdino/`.
- **Fichiers modifiés :** `.gitignore`, `pyproject.toml`, `pytest.ini`, `config/aladdino.example.json`, `scripts/dev_check.ps1`, `docs/DEV/COMPONENT_INVENTORY.md`, `docs/DEV/ARCHITECTURE.md`, `docs/DEV/IMPLEMENTATION_PLAN.md`, `docs/DEV/DEVELOPMENT_SETUP.md`, `src/aladdino/__init__.py`, `src/aladdino/{domain,orchestration,adapters,storage,api,ui}/__init__.py`, `tests/test_foundation_smoke.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests/test_foundation_smoke.py`.
- **Résultat / preuves :** `3 passed in 0.71s` ; aucune installation système, aucun secret écrit, aucune modification de `main`.
- **Commit / PR :** branche `ai/PHASE-DEV-001-foundation` (créée depuis `ai/PHASE0-001-baseline-audit`).
- **Risques ou points d'attention :** le compte Git local `Vronnie1990` n'a pas de droit d'écriture sur `aladdinobywhiterock/ALADDINO-2.0.git` (`403` au dry-run) ; les choix futurs multi-nœuds restent marqués `PROPOSAL`.
- **Prochaine action recommandée :** exécuter `PHASE-DEV-002` (moteur central d'orchestration) sur une branche dédiée issue de `ai/PHASE-DEV-001-foundation`.

### 2026-12-16 — PHASE-DEV-002 — DONE
- **Agent / modèle :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High))
- **Résumé :** implémentation du moteur central d'orchestration (domaine métier, FSM, persistance SQLite WAL + migrations v1/v2, reprise après redémarrage, `MainLeadCoordinator`, `OrchestratorEngine`, `MessageBus` corrélé, documentation et exemple local).
- **Fichiers modifiés :** `src/aladdino/domain/{models,state_machine}.py`, `src/aladdino/storage/{migrations,sqlite_store}.py`, `src/aladdino/orchestration/{message_bus,coordinator,executor}.py`, `docs/DEV/ENGINE_INTERFACES.md`, `examples/run_local_orchestration.py`, `tests/test_{state_machine,persistence_migrations,orchestration_engine}.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` et `python examples/run_local_orchestration.py`.
- **Résultat / preuves :** `13 passed in 1.41s` ; exécution locale bout en bout `T1 -> T2` avec 4 messages enregistrés.
- **Commit / PR :** branche `ai/PHASE-DEV-002-orchestration-engine` (issue de `ai/PHASE-DEV-001-foundation`).
- **Risques ou points d'attention :** moteur découplé des fournisseurs ; l'intégration réelle des modèles (`Ollama`, `DeepSeek Harness`, `Antigravity`, APIs distantes) est portée par `PHASE-DEV-003`.
- **Prochaine action recommandée :** exécuter `PHASE-DEV-003` (couche d'intégration des modèles IA) sur une branche dédiée issue de `ai/PHASE-DEV-002-orchestration-engine`.

### 2026-12-16 — PHASE-DEV-003 — DONE
- **Agent / modèle :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High))
- **Résumé :** implémentation de la couche unifiée des modèles IA (`ModelAdapter`, `ModelRegistry`, `OllamaAdapter`, `DeepSeekHarnessAdapter`, `AntigravityAdapter`, `RemoteApiAdapter`, `SecurityGuard`) avec tests simulés.
- **Fichiers modifiés :** `src/aladdino/adapters/{base,http_transport,ollama_adapter,providers,registry,security_guard}.py`, `docs/DEV/MODEL_ADAPTERS.md`, `tests/test_model_adapters.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` (fournisseurs simulés, aucune charge locale).
- **Résultat / preuves :** `18 passed in 1.47s`.
- **Commit / PR :** branche `ai/PHASE-DEV-003-model-adapters` (issue de `ai/PHASE-DEV-002-orchestration-engine`).
- **Risques ou points d'attention :** `DeepSeekHarnessAdapter` et `AntigravityAdapter` restent en mode `UNAVAILABLE` sans endpoint configuré/pont documenté ; aucun secret stocké.
- **Prochaine action recommandée :** exécuter `PHASE-DEV-004` (interface utilisateur ALADDINO 2.0) sur une branche dédiée issue de `ai/PHASE-DEV-003-model-adapters`.

### 2026-12-16 — PHASE-DEV-004 — DONE
- **Agent / modèle :** Antigravity IDE `2.10.0` (Gemini 4 Hydrogen (High))
- **Résumé :** implémentation de l'API HTTP locale `127.0.0.1` (`AladdinoControlApp`, `ControlApiHandler`), de l'interface web modulaire 8 écrans, des données de démo marquées `is_demo`, des validations humaines avec confirmation explicite et du script de lancement.
- **Fichiers modifiés :** `src/aladdino/api/server.py`, `src/aladdino/ui/static/{index.html,styles.css,app.js}`, `src/aladdino/adapters/{ollama_adapter,providers}.py`, `scripts/run_ui.ps1`, `docs/DEV/UI_GUIDE.md`, `tests/test_api_and_ui.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` (tous les lots `PHASE-DEV-001` à `004`).
- **Résultat / preuves :** `20 passed in 2.92s` ; aucune modification de `main`, aucune fusion.
- **Commit / PR :** branche `ai/PHASE-DEV-004-web-ui` (issue de `ai/PHASE-DEV-003-model-adapters`).
- **Risques ou points d'attention :** push vers GitHub bloqué côté credentials locaux (`Vronnie1990` → `403`) ; les PR restent à pousser/ouvrir après authentification autorisée sur `aladdinobywhiterock/ALADDINO-2.0.git`.
- **Prochaine action recommandée :** pousser les 4 branches `ai/PHASE-DEV-001`..`004` avec un compte autorisé, ouvrir les 4 PR séquentielles et soumettre à revue humaine / `MAIN-AUDIT`.

### 2026-12-16 — PHASE-DEV-006 — DONE
- **Agent / modèle :** DeepSeek Harness.
- **Résumé :** fiabilisation des timeouts (annulation coopérative, agent expiré mis en ERROR et non réutilisable), renforcement de l'approbation humaine côté serveur et côté exécuteur, ajout de tests de non-contournement API.
- **Fichiers modifiés :** src/aladdino/orchestration/executor.py, src/aladdino/api/server.py, 	tests/test_orchestration_engine.py, 	tests/test_api_and_ui.py, TASKS.md, PROJECT_STATE.md, docs/AI_HANDOFF.md.
- **Validation exécutée :** python -m pytest -v tests.
- **Résultat / preuves :** 23 passed in 2.62s.
- **Commit / PR :** branche ai/PHASE-DEV-005-task-runtime, commit code/tests 79049c7.
- **Risques ou points d'attention :** un thread Python ne peut pas être tué ; l'agent expiré reste ERROR jusqu'à intervention/reprise explicite ; l'isolation par processus reste à étudier.
- **Prochaine action recommandée :** revue humaine du diff et des tests, puis décision sur l'isolation par processus et la reprise des agents ERROR.
### 2026-12-16 — PHASE-DEV-006 — complément (correctif 961f211)
- **Agent / modèle :** DeepSeek Harness.
- **Résumé :** le gate ajouté en `79049c7` était trop large (bloquait toute opération hors `echo_analysis`, cassait 6 tests). Le correctif `961f211` scope le gate aux tâches explicitement marquées `requires_human_approval=True`. L'API dérive ce flag de `operation_id != "echo_analysis"`, donc « aucune opération non explicitement non sensible ne s'exécute sans approbation » reste satisfait au niveau API.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `23 passed in 2.62s`.
- **Commit / PR :** `961f211` sur `ai/PHASE-DEV-005-task-runtime`.
- **Défauts résiduels :** (1) annulation coopérative non consommée par les handlers du serveur ; (2) appel direct à `engine.execute_task` sur tâche `requires_human_approval=False` non gaté (acceptable : API = façade externe) ; (3) docs référençaient `79049c7` (corrigé par ce complément).
- **Prochaine action recommandée :** revue humaine du diff `5c2d361..961f211` et décision sur l'isolation par processus.
### 2026-12-16 — PHASE-DEV-007 — DONE
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** extension de l'annulation coopérative aux handlers du serveur (`echo_analysis`, `sensitive_proposal`, `model_invoke` via `ModelRegistry.invoke(..., external_cancel_event=...)`) ; décision documentée de différer l'isolation processus.
- **Fichiers modifiés :** `src/aladdino/adapters/registry.py`, `src/aladdino/api/server.py`, `tests/test_dev007_cooperative_cancel.py`, `docs/DEV/EXECUTOR_ISOLATION.md`, `docs/DEV/PHASE-DEV-007.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `27 passed in 2.55s` (résultat rapporté, aucune nouvelle exécution lors de la synchro documentaire).
- **Commits / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; `35631af`, `2c01869`, `ca68c01` ; PR #4 ouverte, non fusionnée.
- **Limites documentées :** thread Python non tuable ; `urllib` ne consulte pas l'événement en cours de connexion ; isolation processus différée (déclencheur de révision dans `EXECUTOR_ISOLATION.md`).
- **Prochaine action recommandée :** revue humaine de `ffd4375..ca68c01`, puis décision sur PHASE-DEV-008 (isolation processus) et reprise des agents `ERROR`.
### 2026-12-16 — PHASE-DEV-007 — clôture documentaire — 450ac64
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** synchronisation documentaire post-clôture de PHASE-DEV-007 (TASKS/PROJECT_STATE/AI_HANDOFF).
- **Distinction commits :**
  - Code + tests : `35631af` (registry), `2c01869` (server.py), `ca68c01` (tests coopératifs + `EXECUTOR_ISOLATION.md` + brief `PHASE-DEV-007.md`).
  - Documentation seule : `450ac64` (clôture DEV-007 dans `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`).
- **Fichiers modifiés :** `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md` — aucun fichier de code.
- **Validation exécutée :** aucune nouvelle exécution de tests ; `27 passed in 2.55s` reste un résultat rapporté de `ca68c01`.
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; HEAD `450ac64` ; PR #4 ouverte, non fusionnée ; `main` intacte (`a7b5207`).
- **Limites documentées :** inchangées — thread Python non tuable, `urllib` ne consulte pas l'événement en cours de connexion, isolation processus différée (PHASE-DEV-008 TODO conditionnel non planifié).
- **Prochaine action recommandée :** revue humaine de `ffd4375..450ac64`, puis décision sur PHASE-DEV-008.
### 2026-12-16 — PR-004 review — corrections ciblées — 07c1156
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** corrections issues de la revue PR-004 : sémantique d'approbation (`OR` serveur/client), validation booléenne stricte de `approved` sur `/api/approvals/{id}/decide`, sérialisation `RLock` de la connexion SQLite partagée, tests de concurrence reproductibles.
- **Fichiers modifiés :** `src/aladdino/api/server.py`, `src/aladdino/storage/sqlite_store.py`, `tests/test_pr004_review_fixes.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `40 passed in 9.20s` (avant ce commit doc ; résultat rapporté).
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime`, commit code/tests `07c1156` ; PR #4 ouverte, non fusionnée ; `main` intacte (`a7b5207`).
- **Limites documentées :** `decided_by` non authentifié (déclaration client) ; `RLock` intra-processus uniquement ; thread Python non tuable ; isolation processus différée.
- **Prochaine action recommandée :** revue humaine de `a16a748..07c1156`, décision sur PHASE-DEV-008 et sur la fusion éventuelle de PR #4.
### 2026-12-16 — PR-004 review — atomicité décision — 539a639
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** décision d'approbation rendue atomique (`UPDATE ... WHERE status='PENDING'`), `ApprovalAlreadyDecidedError` remontée en `409`, test de concurrence HTTP durci (1 × 200, 5 × 409, audit unique), test unitaire du double décide.
- **Fichiers modifiés :** `src/aladdino/orchestration/coordinator.py`, `src/aladdino/storage/sqlite_store.py`, `tests/test_pr004_review_fixes.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `41 passed in 9.24s` (avant ce commit doc ; résultat rapporté, pas de job pytest en CI GitHub).
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime`, commit code/tests `539a639` ; PR #4 ouverte, non fusionnée ; `main` intacte (`a7b5207`).
- **Limites documentées :** `decided_by` non authentifié ; `RLock` intra-processus ; thread Python non tuable ; isolation processus différée ; pas de validation CI indépendante.
- **Prochaine action recommandée :** revue humaine de `4fa94b0..539a639`, décision sur PHASE-DEV-008 et sur la fusion éventuelle de PR #4.
### 2026-12-16 — CI pytest — job ajouté au workflow
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** ajout d'un job `tests` dans le workflow `AI handoff checklist` pour exécuter `pytest` en CI GitHub (Python 3.12).
- **Fichiers modifiés :** `.github/workflows/ai-handoff-check.yml`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** aucune (pas de changement de code). Le job CI sera visible sur le prochain `synchronize` de PR #4.
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Prochaine action recommandée :** ouvrir PHASE-DEV-008 (isolation processus).
### 2026-12-16 — PHASE-DEV-008 — PoC isolation processus — livré
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** PoC `isolation="process"` sur `OrchestratorEngine` : `ProcessPoolExecutor` + `_process_worker` top-level + `terminate()` sur timeout. Défaut `"thread"` inchangé. Lambda/closure → `FAILED` explicite.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `tests/test_dev008_process_isolation.py`, `docs/DEV/EXECUTOR_ISOLATION.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `44 passed` (rapporté ; 41 + 3 nouveaux).
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Limites :** pas de propagation d'événement coopératif au sous-processus ; pas de pool réutilisable ; mêmes droits OS ; handlers `server.py` non picklables sans refactor.
- **Prochaine action recommandée :** revue humaine du diff DEV-008, puis décision sur la fusion éventuelle de PR #4.
### 2026-12-16 — PHASE-DEV-008 — durcissement (revue)
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** réponse aux 3 réserves de revue DEV-008 : migration vers `multiprocessing.Process` + `mp.Queue` (API publique), détection amont lambda/closure par `__qualname__` + importabilité, test de délai resserré + test closure.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `tests/test_dev008_process_isolation.py`, `docs/DEV/EXECUTOR_ISOLATION.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → `45 passed`.
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Limites :** pas de propagation de l'événement coopératif au sous-processus (terminate fait office) ; `isolation="process"` non recommandé pour handlers de production (PoC expérimental) ; mêmes droits OS que le parent.
### 2026-12-16 — PHASE-DEV-008 — corrections IPC/cohérence (revue)
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** corrections finales DEV-008 — IPC drain-before-join (`queue.get` avant `proc.join`), encapsulation spawn + garde-fou d'état terminal, vérification d'identité (`is not handler`), doc réécrite sans contradictions.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `tests/test_dev008_process_isolation.py`, `docs/DEV/EXECUTOR_ISOLATION.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → 48 passed in 10.08s
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Limites :** pas de sandbox OS, pas de propagation de l'événement coopératif (terminate coupe), spawn ~200–500 ms, handlers `server.py` closures.
- **Prochaine action recommandée :** revue humaine du diff, décision sur fusion PR #4.
### 2026-12-16 — PHASE-DEV-008 — finitions post-CI
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** fermeture explicite de la `multiprocessing.Queue` (`cancel_join_thread` + `close` en `finally`) ; docstring tests sans `ProcessPoolExecutor`.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `tests/test_dev008_process_isolation.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → 48 passed in 10.08s
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Limites :** pas de sandbox OS, pas de propagation de l'événement coopératif (terminate coupe), spawn ~200–500 ms, handlers `server.py` closures.
- **Prochaine action recommandée :** revue globale de PR #4 (67 fichiers), sans nouvelle fonctionnalité.
### 2026-12-16 — PR-004 review globale — P1/P2 + doc cleanup
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** corrections issues de la revue globale PR-004 (réservation atomique, frontière API, SSRF, MessageBus timeout, contrats adaptateurs) + nettoyage documentaire.
- **Commits code/tests associés :** `1f08557` (réservation + MessageBus), `9c0d4db` (SSRF + API security + contrats).
- **Fichiers modifiés (ce commit doc) :** `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → 73 passed in 15.30s (avant ce commit doc).
- **Doc cleanup :** corrigé les variables PowerShell non résolues historiques, les concaténations de résumé et les préfixes tronqués. Preuves historiques conservées.
- **Limites résiduelles :** `decided_by` déclaratif ; CSRF Origin seul sans session ; isolation processus DEV-008 PoC opt-in ; `supports_cancellation=False` sur adaptateurs HTTP.
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte (`a7b5207`).
- **Prochaine action recommandée :** CI GitHub sur HEAD, puis décision humaine fusion PR #4.
### 2026-12-16 — PR-004 review post-CI — SSRF durci + DNS rebinding + MessageBus borné — 42e6c64
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** corrections post-CI — politique réseau stricte, défense DNS rebinding (connexion IP épinglée), MessageBus concurrence bornée (Semaphore).
- **Commit code/tests :** `42e6c64` — `fix(pr-004): strict private network policy, DNS rebinding defense (pinned IP), bounded MessageBus, DNS-patch test`.
- **Fichiers modifiés :** `src/aladdino/adapters/endpoint_validator.py`, `http_transport.py`, `ollama_adapter.py`, `providers.py`, `src/aladdino/orchestration/message_bus.py`, `tests/test_model_adapters.py`, `tests/test_pr004_post_ci_ssrf.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest -v tests` → 87 passed in 19.88s (avant ce commit doc).
- **Commit / PR :** branche `ai/PHASE-DEV-005-task-runtime` ; PR #4 ouverte, non fusionnée ; `main` intacte.
- **Limites :** `decided_by` déclaratif ; pas de session/CSRF token ; semaphore MessageBus ne tue pas les threads — refuse les nouveaux ; isolation processus DEV-008 PoC opt-in ; `supports_cancellation=False` sur HTTP adapters.
### 2026-12-16 — PR-004 post-CI — régression IPv6 loopback + CI #35 verte — f7ebbdd
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** correction de la classification IPv6 ``::1`` (testé ``is_loopback`` avant ``is_reserved``). Validation locale 91 passed ; validation CI indépendante run #35 (2 jobs SUCCESS).
- **Chronologie :**
  - ``0bc4036`` — ajout des 3 tests IPv6 (allow_loopback ``::1``, link-local ``fe80::/10``, IPv4-mapped metadata), code non corrigé → CI #33 rouge (87 passed, 1 failed).
  - ``f7ebbdd`` — fix ``src/aladdino/adapters/endpoint_validator.py`` : ordre ``loopback`` avant ``reserved``.
- **Fichiers modifiés (commit ``f7ebbdd``) :** ``src/aladdino/adapters/endpoint_validator.py`` (+15/−16).
- **Validation exécutée localement :** ``python -m pytest -v tests`` → **91 passed in 19.85s** (avant ce commit doc).
- **Validation CI :** GitHub Actions run #35 sur ``f7ebbdd`` — ``Run pytest suite`` SUCCESS, ``Verify task handoff files`` SUCCESS.
- **Commit / PR :** branche ``ai/PHASE-DEV-005-task-runtime`` ; PR #4 ouverte, non fusionnée ; ``main`` intacte (``a7b5207``).
- **Limites inchangées :** ``decided_by`` déclaratif ; pas de session/CSRF token ; semaphore MessageBus ne tue pas les threads bloqués ; isolation processus DEV-008 PoC opt-in ; ``supports_cancellation=False`` sur HTTP adapters.
- **Prochaine action recommandée :** décision humaine sur la fusion de PR #4 (aucune fusion effectuée).
## 2026-12-17 — PHASE-DEV-009 (HTTP mid-flight cancellation)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-009-http-cancel` ; PR #5 ouverte, non fusionnée.
- **Commits :** `1c0ab24` (feat), `f383af4` (docs).
- **Fichiers :** `src/aladdino/adapters/http_transport.py`, `src/aladdino/adapters/ollama_adapter.py`, `src/aladdino/adapters/providers.py`, `tests/test_dev009_http_cancellable.py`, `docs/DEV/PHASE-DEV-009.md`.
- **Validation locale :** `python -m pytest -q tests` → **94 passed**.
- **Problème résolu :** un `cancel_event.set()` pendant un `recv()` bloquant en mode `pinned_ips` n'interrompait rien avant le timeout mural. Solution : socket timeout 200 ms + polling `cancel_event` + deadline globale. Compatibilité mocks préservée par fallback `resp.read()` sur `TypeError`.
- **Limites :** précision ~200 ms ; pas de kill côté fournisseur ; fallback `urllib` non pinned non annulable en vol.
- **Prochaine action recommandée :** CI PR #5 verte → PHASE-DEV-010 (handlers top-level pour `isolation="process"`).

## 2026-12-17 — PHASE-DEV-009 fix (providers.py cancellation propagation)

- **Agent :** DeepSeek Harness + utilisateur.
- **Problème :** le premier patch de DEV-009 n'avait pas propagé `cancel_event` dans `DeepSeekHarnessAdapter.invoke` (L153) et `RemoteApiAdapter.invoke` (L311) à cause d'une regex qui exigeait `pinned_ips=ips)` (avec paren) au lieu de `pinned_ips=ips,` (avec virgule).
- **Fix :** `cancel_event=cancel_event` ajouté sur les deux appels POST pinned dans `providers.py`.
- **Validation locale :** `python -m pytest -q tests` → **94 passed**.

## 2026-12-17 — PHASE-DEV-009 fix (providers.py cancellation propagation)

- **Agent :** DeepSeek Harness + utilisateur.
- **Problème :** le premier patch de DEV-009 n'avait pas propagé `cancel_event` dans `DeepSeekHarnessAdapter.invoke` (L153) et `RemoteApiAdapter.invoke` (L311) à cause d'une regex qui exigeait `pinned_ips=ips)` (avec paren) au lieu de `pinned_ips=ips,` (avec virgule).
- **Fix :** `cancel_event=cancel_event` ajouté sur les deux appels POST pinned dans `providers.py`.
- **Validation locale :** `python -m pytest -q tests` → **94 passed**.

## 2026-12-17 — PHASE-DEV-010 (handlers top-level pour isolation processus)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-009-http-cancel` ; PR #5 étendue.
- **Fichiers :** `src/aladdino/orchestration/builtin_handlers.py` (nouveau), `src/aladdino/api/server.py`, `tests/test_dev010_process_handlers.py`, `docs/DEV/PHASE-DEV-010.md`.
- **Validation locale :** `python -m pytest -q tests` → **97 passed**.
- **Problème résolu :** les closures `_echo_handler` / `_sensitive_handler` étaient rejetées par `_run_in_process` (`<locals>`). Extraction en fonctions top-level → picklables. `echo_analysis` et `sensitive_proposal` fonctionnent maintenant en `isolation="process"`.
- **Limite :** `model_invoke` (closure créée par `create_model_operation_handler`) reste non picklable.

## 2026-12-17 — PHASE-DEV-011 (model_invoke en isolation processus)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-011-model-invoke-process` (depuis `main` @ `d4a23a8`).
- **Fichiers :** `src/aladdino/adapters/registry.py`, `src/aladdino/orchestration/builtin_handlers.py`, `tests/test_dev011_process_model_invoke.py`, `docs/DEV/PHASE-DEV-011.md`.
- **Validation locale :** `python -m pytest -q tests` → **102 passed**.
- **Problème résolu :** `model_invoke` était une closure (non picklable) → `isolation="process"` le rejetait. Solution : handler top-level qui reconstruit un `ModelRegistry` frais dans l'enfant à partir de `task.payload["model_configs"]` (aucun secret sérialisé, `secret_env_var` résolu depuis l'env hérité). Test PID distinct + timeout/terminate + erreur/AVAILABLE + mode thread + configs manquantes.
- **Note :** un timeout en process quarantaine l'agent (`AgentStatus.ERROR`, comportement DEV-006) — pas `AVAILABLE`. Test corrigé en conséquence.
- **Limites :** câblage serveur non fait — `AladdinoControlApp` reste en `isolation="thread"` par défaut. Si l'API doit passer en process, DEV-012 devra injecter `model_configs` dans le payload côté `server.py`.
- **Prochaine action recommandée :** PR dédiée, CI verte, décision humaine sur merge.

## 2026-12-17 — PHASE-DEV-012 (câblage serveur isolation processus)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-012-server-process-wiring` (depuis `main` @ `4d4a4ff`).
- **Fichiers :** `src/aladdino/api/server.py`, `tests/test_dev012_server_process_wiring.py`, `docs/DEV/PHASE-DEV-012.md`.
- **Validation locale :** `python -m pytest -q tests` → **108 passed**.
- **Problème résolu :** `AladdinoControlApp` était verrouillé en thread ; en mode process `model_invoke` restait une closure rejetée. `_prepare_task_payload` injecte `model_configs` (aucun secret) côté HTTP create_task.
- **Défaut inchangé :** `isolation="thread"`.
- **Prochaine action recommandée :** PR dédiée, CI verte, décision humaine.

## 2026-12-17 — PHASE-DEV-013 (annulation urllib non-pinned)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-013-unpinned-http-cancel` (ou empilé).
- **Fichiers :** `src/aladdino/adapters/http_transport.py`, `tests/test_dev013_unpinned_http_cancel.py`, `docs/DEV/PHASE-DEV-013.md`.
- **Validation locale :** `python -m pytest -q tests` → **112 passed**.
- **Problème résolu :** le fallback `urllib` (sans `pinned_ips`) n'était pas annulable en vol. `_do_unpinned_request_polling` (http.client + polling 200 ms) prend le relais quand `cancel_event` est fourni.
- **Prochaine action recommandée :** PR / CI / décision humaine.

## 2026-12-17 — PHASE-DEV-014 (observabilité des exécutions)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-014-executions-observability` (ou empilé).
- **Fichiers :** `src/aladdino/storage/sqlite_store.py`, `src/aladdino/api/server.py`, `tests/test_dev014_executions_api.py`, `docs/DEV/PHASE-DEV-014.md`.
- **Validation locale :** `python -m pytest -q tests` → **116 passed**.
- **Prochaine action recommandée :** PR / CI / décision humaine.

## 2026-12-17 — PHASE-DEV-015 (identité des approbations via token env)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-015-approval-identity`.
- **Fichiers :** `src/aladdino/api/server.py`, `tests/test_dev015_approval_identity.py`, `docs/DEV/PHASE-DEV-015.md`.
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.
- **Problème résolu :** `decided_by` était une déclaration client. `ALADDINO_HUMAN_TOKEN` (env) + header `X-Human-Token` imposent une identité serveur (`ALADDINO_HUMAN_NAME`). `identity_verified` exposé dans la réponse. Mode legacy conservé quand env absent.
- **Prochaine action recommandée :** PR / CI / décision humaine.

## 2026-12-17 — PHASE-DEV-016 (dashboard style ALADDINO 1.0)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-016-dashboard-v1-style`.
- **Fichiers :** `src/aladdino/ui/static/index.html`, `styles.css`, assets (logo.png, favicon.png, fonts/*).
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.
- **Note :** aucun changement JS — app.js reste compatible (mêmes ids, mêmes classes .tab/.screen/.card/.badge/.btn).

## 2026-12-17 — PHASE-DEV-017 (assets statiques : png/ico/svg/woff2/txt)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-017-static-assets-mime`.
- **Fichiers :** `src/aladdino/api/server.py`, `tests/test_dev017_static_assets.py`.
- **Validation locale :** `python -m pytest -q tests` → **125 passed**.
- **Problème résolu :** le serveur statique n'autorisait que `.html/.css/.js` ; le logo, le favicon et les polices Inter (`.woff2`) ajoutés en DEV-016 renvoyaient 404. `ALLOWED_STATIC_EXT` et `MIME_TYPES` étendus.
- **Prochaine action recommandée :** PR / CI / décision humaine.

## 2026-12-17 — PHASE-DEV-018 (domaine Board ALADDINO 2.0)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-018-board-domain` (empilee sur DEV-017).
- **Fichiers :** `src/aladdino/domain/board.py`, `disagreement.py`, `calibration.py`, `tests/test_dev018_board_domain.py`, `docs/DEV/PHASE-DEV-018.md`.
- **Validation locale :** `python -m pytest -q tests` -> **142 passed**.
- **Probleme resolu :** le depot n'avait aucune notion de Board/opinion/calibration. Ajout des modeles (Forecast probabiliste, Opinion, Challenge, Synthesis, statuts separes §8.1), de l'indice de desaccord (§4.6, seuil 0.60) et de la calibration Brier/log loss (§4.7).
- **Prochaine action recommandee :** lot B — agregation deterministe + stockage SQLite + endpoint `/api/deliberations`.

## 2026-12-17 — PHASE-DEV-019 (agregation Board + API deliberations)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-019-aggregation-api`.
- **Fichiers :** `storage/board_store.py`, `orchestration/board_aggregation.py`, `api/server.py`, `tests/test_dev019_board_api.py`, `docs/DEV/PHASE-DEV-019.md`.
- **Validation locale :** `python -m pytest -q tests` -> **151 passed**.
## 2026-12-17 — PHASE-DEV-020 (Board aveugle + Chair + endpoints)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-020-blind-chair`.
- **Fichiers :** `orchestration/board_runtime.py`, `orchestration/chair.py`, `storage/board_store.py`, `api/server.py`, `tests/test_dev020_blind_chair.py`, `docs/DEV/PHASE-DEV-020.md`.
- **Validation locale :** `python -m pytest -q tests` -> **167 passed**.
- **Probleme resolu :** les opinions n''etaient pas isolees en phase aveugle et il n''y avait pas de synthese Chair. Ajout runtime de phases (OPEN/COLLECTING/CLOSED/AGGREGATED), vue aveugle par analyste, verrouillage des soumissions apres cloture, synthese structuree avec preuves convergentes/divergentes, incertitudes, challenges, fact-check, risk review, dissent record.
- **Prochaine action recommandee :** lot D — ingestion Polymarket/Polygon (snapshots synthetiques, tests offline).
## 2026-12-17 — PHASE-DEV-021 (ingestion offline Polymarket / Polygon / snapshots)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-021-ingestion`.
- **Fichiers :** `ingestion/snapshot.py`, `polymarket.py`, `polygon.py`, `quality.py`, `tests/test_dev021_ingestion.py`, `docs/DEV/PHASE-DEV-021.md`.
- **Validation locale :** `python -m pytest -q tests` -> **189 passed**.
- **Probleme resolu :** aucune normalisation ni controle d'integrite des donnees externes. Ajout canonicalisation JSON + manifeste SHA-256 (snapshot), normalisation Polymarket (marches/trades Decimal + dedupe) et Polygon (transfers Decimal, block_hash, reorg), statuts qualite.
- **Prochaine action recommandee :** Phase 0 audit du depot cible + threat model (docs/00_BASELINE) puis Phase 1 schemas formels.
## 2026-12-17 — PHASE-DEV-022 (ALADDINO LINK : enveloppe + idempotence + FSM)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-022-aladdino-link`.
- **Fichiers :** `protocol/canonical.py`, `message_types.py`, `envelope.py`, `idempotency.py`, `state_machine.py`, `tests/test_dev022_aladdino_link.py`, `docs/DEV/PHASE-DEV-022.md`.
- **Validation locale :** `python -m pytest -q tests` -> **221 passed**.
- **Probleme resolu :** roadmap §7 (protocole ALADDINO LINK) non implemente. Ajout enveloppe signee (hash canonical SHA-256 sur payload + taille recalculee), enum fermee avec refus des types interdits (`RUN_SHELL`, `EXECUTE_COMMAND`, `MERGE_CANONICAL`...), stockage d'idempotence durable (meme cle + meme hash -> existant, hash diff -> conflit, ACK apres insert), machine a etats 18 etats avec transitions interdites (ERROR->VERIFIED, CANCELLED->RUNNING).
- **Prochaine action recommandee :** Phase 0 (docs/00_BASELINE : audit depot + threat model) ou Phase 3 (identite/mTLS) ou Phase 6 (moteurs quant).
## 2026-12-17 — PHASE-DEV-023 (moteurs quantitatifs)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-023-quant-engines`.
- **Fichiers :** `engines/scoring.py`, `portfolio.py`, `backtest.py`, `tests/test_dev023_engines.py`, `docs/DEV/PHASE-DEV-023.md`.
- **Validation locale :** `python -m pytest -q tests` -> **250 passed**.
- **Probleme resolu :** roadmap §6 (moteurs quant) non implemente. Ajout scoring trader/cluster/timing/risk (Decimal, seuils d'echantillon, notes "hypothese"), VaR/CVaR historique, concentration, correlation, max drawdown, backtest walk-forward avec preuve par test qu'aucune donnee future n'entre dans le signal, baseline buy-and-hold.
- **Prochaine action recommandee :** Phase 0 (docs/00_BASELINE : audit depot + threat model) ou Phase 3 (mTLS/identite) ou Phase 9 (adaptateurs MAIN-LEAD/1M/2M/ORCHESTRATOR).
## 2026-12-17 — PHASE-DEV-024 (GO humain + allowlist ORCHESTRATOR)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-024-go-allowlist`.
- **Fichiers :** `governance/go_approval.py`, `allowlist.py`, `tests/test_dev024_go_allowlist.py`, `docs/DEV/PHASE-DEV-024.md`.
- **Validation locale :** `python -m pytest -q tests` -> **283 passed**.
- **Probleme resolu :** roadmap §8.3 (GO humain) et §O-2 (allowlist ORCHESTRATOR) non implementes. Ajout manifest binding (repo/branche/commit/fichiers/action/portee + SHA-256), nonce a usage unique consomme atomiquement en SQLite, expiration verifiee ; allowlist fermee avec refus des operations interdites (`RUN_SHELL`, `MERGE_CANONICAL`...), arguments types (`bool` refuse pour `int`).
- **Prochaine action recommandee :** Phase 0 (docs/00_BASELINE) ou Phase 3 (mTLS/identite) ou endpoints HTTP /api/go + UI.
## 2026-12-17 — PHASE-DEV-025 (endpoints HTTP GO + execution ORCHESTRATOR)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-025-go-api`.
- **Fichiers :** `api/server.py`, `tests/test_dev025_go_api.py`, `docs/DEV/PHASE-DEV-025.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
- **Probleme resolu :** la gouvernance GO + allowlist (DEV-024) n'etait pas branchable par HTTP. Ajout des endpoints /api/go, /api/go/<id>, /api/orchestrator/execute avec validation allowlist, binding manifest -> SHA-256, consommation atomique du nonce, codes d'erreur explicites (ALLOWLIST_REJECTED, GO_MISSING, GO_REJECTED/NOT_FOUND/ALREADY_CONSUMED/EXPIRED/MANIFEST_MISMATCH).
- **Prochaine action recommandee :** Phase 0 (docs/00_BASELINE) ou UI Board (tab dediee pour /api/deliberations et /api/go) ou mTLS/identite de noeuds.
## 2026-12-17 — PHASE-DEV-026 (UI Board + GO)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-026-ui-board-go`.
- **Fichiers :** `ui/static/index.html`, `ui/static/app.js`, `docs/DEV/PHASE-DEV-026.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
- **Probleme resolu :** aucune UI pour piloter les deliberations, la vue aveugle, la synthese Chair, ni lister les GO. Ajout de 2 onglets + 2 sections + bindings JS vers les endpoints DEV-020 et DEV-025.
- **Prochaine action recommandee :** Phase 0 (docs/00_BASELINE) ou creation d'opinion/GO depuis l'UI (formulaires) ou mTLS/identite de noeuds.
## 2026-12-17 — PHASE-DEV-027 (seed demo Board + formulaires UI)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-027-board-seed-forms`.
- **Fichiers :** `api/server.py`, `ui/static/index.html`, `ui/static/app.js`, `docs/DEV/PHASE-DEV-027.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
- **Probleme resolu :** le Board n'etait pas testable au navigateur (pas de seed, pas de formulaire). Ajout de `POST /api/demo/board/seed` (3 opinions convergentes, phase COLLECTING) + formulaires UI pour creer opinion (stance/P(YES)) et GO (manifest complet).
- **Prochaine action recommandee :** test manuel sur http://127.0.0.1:8090/ ou Phase 0 (docs/00_BASELINE) ou mTLS/identite.
## 2026-12-17 — PHASE-DEV-028 (Phase 0 baseline)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-028-baseline`.
- **Fichiers :** `docs/00_BASELINE/*`, `docs/DEV/PHASE-DEV-028.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
- **Probleme resolu :** Phase 0 roadmap (audit depot + threat model + inventaires) manquante. Ajout baseline complete.
- **Prochaine action recommandee :** trancher Q-01 (licence), Q-03 (topologie), Q-05 (secrets).
## 2026-12-17 — PHASE-DEV-029 (identite de noeuds + matrice d'acces)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-029-identity`.
- **Fichiers :** `governance/node_registry.py`, `access_matrix.py`, `identity.py`, `tests/test_dev029_identity.py`, `docs/DEV/PHASE-DEV-029.md`.
- **Validation locale :** `python -m pytest -q tests` -> **339 passed**.
- **Probleme resolu :** Phase 3 roadmap (identite/roles/ACL) manquante. Ajout registre de noeuds (token secret une seule fois, stocke hashe, revocation avec raison), matrice Action x Zone x Role (HUMAIN = tout, ANALYST ne peut pas WRITE_CANONICAL ni READ_OPINIONS, ORCHESTRATOR ne peut pas READ_OPINIONS, 1M/2M separes), paires de roles incompatibles, verification combinee `verify_request`.
- **Prochaine action recommandee :** endpoints HTTP /api/nodes + integration du token dans les routes sensibles, ou mTLS, ou Phase 9 adaptateurs MAIN-LEAD/1M/2M.
## 2026-12-17 — PHASE-DEV-030 (endpoints HTTP /api/nodes)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-030-nodes-api`.
- **Fichiers :** `api/server.py`, `tests/test_dev030_nodes_api.py`, `docs/DEV/PHASE-DEV-030.md`.
- **Validation locale :** `python -m pytest -q tests` -> **357 passed**.
- **Probleme resolu :** la gouvernance d'identite (DEV-029) n'etait pas branchable en HTTP. Ajout des endpoints /api/nodes (register retourne le token une seule fois, list, get, revoke, verify qui combine identite + matrice d'acces).
- **Prochaine action recommandee :** middleware token sur les routes sensibles existantes (/api/deliberations, /api/go, /api/orchestrator/execute) OU UI onglet Noeuds OU Phase 9 adaptateurs MAIN-LEAD/1M/2M.
## 2026-12-17 — PHASE-DEV-031 (middleware auth X-Node-Token)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-031-auth-middleware`.
- **Fichiers :** `api/server.py`, `tests/test_dev031_auth_middleware.py`, `docs/DEV/PHASE-DEV-031.md`.
- **Validation locale :** `python -m pytest -q tests` -> **372 passed**.
- **Probleme resolu :** la gouvernance d'identite (DEV-029/030) n'etait pas appliquee aux routes sensibles. Ajout middleware `X-Node-Token` sur `POST /api/opinions`, `close`, `synthesize`, `POST /api/go`, `POST /api/orchestrator/execute`. Mode LEGACY quand aucun noeud n'existe (compat tests). Mode STRICT : 401 sans token, 403 si token invalide/revoque/expire ou role insuffisant.
- **Prochaine action recommandee :** UI champ token (Board/GO) OU onglet Noeuds OU Phase 9 adaptateurs MAIN-LEAD/1M/2M OU side effects reels merge/deploy.
## 2026-12-17 — PHASE-DEV-032 (UI Noeuds + X-Node-Token)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-032-ui-nodes-token`.
- **Fichiers :** `ui/static/index.html`, `ui/static/app.js`, `docs/DEV/PHASE-DEV-032.md`.
- **Validation locale :** `python -m pytest -q tests` -> **372 passed**.
- **Probleme resolu :** le middleware X-Node-Token (DEV-031) n'etait pas exploitable depuis l'UI. Ajout d'un onglet Noeuds (enregistrement, listage), d'un champ token global persiste en localStorage, et d'un patch `window.fetch` qui injecte le header sur toutes les requetes. Les formulaires Board/GO existants beneficient du mode STRICT sans modification.
- **Prochaine action recommandee :** side effects reels merge/deploy/rollback (DEV-033) OU Phase 9 adaptateurs MAIN-LEAD/1M/2M OU mTLS.
## 2026-12-17 — PHASE-DEV-033 (operations reelles sandbox)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-033-real-operations`.
- **Fichiers :** `orchestration/sandbox.py`, `audit_journal.py`, `operations.py`, `api/server.py`, `tests/test_dev033_operations.py`, `tests/test_dev025_go_api.py`, `docs/DEV/PHASE-DEV-033.md`.
- **Validation locale :** `python -m pytest -q tests` -> **388 passed**.
- **Probleme resolu :** roadmap §10 / §0.3 — les operations sensibles renvoyaient un 202 ACCEPTED sans rien faire. Ajout d'un sandbox (staging/canonical/deploy/deploy_backup avec refus de path traversal), de l'execution reelle des 3 operations (merge, deploy, rollback), d'un journal d'audit SQLite, et d'un endpoint `GET /api/audit`. Les tests DEV-025 sont adaptes : le GO est bien consomme, l'operation s'execute et renvoie 200 EXECUTED ou 400 REJECTED.
- **Prochaine action recommandee :** Phase 9 adaptateurs MAIN-LEAD/1M/2M (operations ORCHESTRATOR en tant que noeuds distincts) OU UI pour lancer les operations + voir l'audit OU mTLS.
## 2026-12-17 — PHASE-DEV-034 (Phase 9 : tickets + dispatch MAIN-LEAD -> 1M/2M)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-034-adapters-tickets`.
- **Fichiers :** `adapters/tickets.py`, `node_client.py`, `ticket_dispatcher.py`, `tests/test_dev034_adapters_tickets.py`, `docs/DEV/PHASE-DEV-034.md`.
- **Validation locale :** `python -m pytest -q tests` -> **404 passed**.
- **Probleme resolu :** Phase 9 roadmap (adaptateurs MAIN-LEAD / 1M / 2M) absente. Ajout du modele Ticket (9 kinds, DIFF_JSON par paires find/replace, CODE avec criteres d'acceptation, owner 1M/2M uniquement), NodeClient HTTP avec X-Node-Token, TicketDispatcher avec dispatch/poll/wait/verify (SELF_REPORT vs MAIN_LEAD_VERIFIED).
- **Prochaine action recommandee :** routage reel par owner (creation d'agents 1M et 2M distincts cote serveur + assignation selon preferred_role), OU UI Operations/Audit, OU mTLS.
## 2026-12-17 — PHASE-DEV-035 (rafraichissement baseline + checklist roadmap)

- **Agent :** DeepSeek Harness + utilisateur.
- **Branche :** `ai/PHASE-DEV-035-baseline-refresh`.
- **Fichiers :** `docs/00_BASELINE/ROADMAP_COVERAGE.md` (nouveau), `ACCEPTANCE_CRITERIA.md`, `REPOSITORY_AUDIT.md`, `DATA_INVENTORY.md`, `THREAT_MODEL.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `docs/DEV/PHASE-DEV-035.md`.
- **Validation locale :** `python -m pytest -q tests` -> **404 passed**.
- **Probleme resolu :** la baseline Phase 0 datee du HEAD 1aa258a ne refletait plus l'etat apres DEV-017 -> DEV-034. Ajout d'une checklist roadmap § par § (ROADMAP_COVERAGE.md) et actualisation des inventaires, du threat model (menaces couvertes / non couvertes), des decisions (D-14 a D-21) et des questions ouvertes.
- **Prochaine action recommandee :** trancher Q-01 / Q-03 / Q-05 / Q-12, ou DEV-036 (routage role 1M/2M, UI Operations+Audit, ou mTLS).

### 2026-12-18 — PHASE-DEV-036 — IN_PROGRESS (brief préparé par MAIN-LEAD)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** reprise fondée sur l'état réel du dépôt ; détection d'un décalage entre le PROJECT_STATE historique et le contenu de main jusqu'à DEV-035. Inspection ciblée de `TicketDispatcher`, `Ticket`, `AladdinoControlApp`, TASKS et de la checklist roadmap.
- **Fichiers modifiés :** `docs/DEV/PHASE-DEV-036.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Constat technique :** `Ticket.owner` est validé 1M/2M, mais `TicketDispatcher.dispatch()` transmet `preferred_role: None`; le serveur n'effectue donc pas le routage selon le propriétaire du ticket.
- **Validation exécutée :** lecture des fichiers GitHub sur la branche dédiée ; comparaison GitHub confirmant `main` identique au commit `b81d7ef0ed683630ed8d99d580df1af7b2187610`. Aucun test local exécuté par MAIN-LEAD.
- **Résultat / preuves :** branche `ai/PHASE-DEV-036-role-routing` créée depuis main ; brief et critères d'acceptation préparés. La phase reste TODO jusqu'à implémentation et tests locaux.
- **Commit / PR :** branche dédiée ; PR non créée à ce stade.
- **Risques ou points d'attention :** ne pas supposer que le champ `preferred_role` suffit ; validation/assignation doit être serveur-side, sans fallback silencieux ni fuite de token. mTLS et topologie multi-nœuds restent bloqués par Q-03/Q-05.
- **Prochaine action recommandée :** transmettre `docs/DEV/PHASE-DEV-036.md` à DSH/Antigravity pour implémentation locale, tests, revue du diff et rapport exact ; ensuite synchroniser les commits sur cette branche et ouvrir une PR après vérification.

### 2026-12-18 — PHASE-DEV-036 — DONE
- **Agent / modèle :** DeepSeek Harness + utilisateur.
- **Résumé :** routage effectif des tickets MAIN-LEAD vers 1M/2M. `TicketDispatcher.dispatch()` transmet `Ticket.owner` comme `preferred_role` ; le serveur valide le rôle et refuse tout `agent_id`/`assigned_agent_id`/`producer_agent_id` client ; la sélection + réservation d'agent est atomique (`reserve_agent_for_task`) ; `assigned_role` est persisté et exposé.
- **Fichiers modifiés :** `src/aladdino/adapters/ticket_dispatcher.py`, `src/aladdino/api/server.py`, `src/aladdino/orchestration/coordinator.py`, `src/aladdino/orchestration/executor.py`, `src/aladdino/domain/models.py`, `src/aladdino/storage/sqlite_store.py`, `src/aladdino/storage/migrations.py`, `tests/test_dev036_role_routing.py` (nouveau, 17 tests), `tests/test_persistence_migrations.py` ([1, 2] → [1, 2, 3]), `docs/DEV/PHASE-DEV-036.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev036_role_routing.py --tb=short -o addopts=""` → **17 passed** ; `python -m pytest tests --tb=short -o addopts=""` → **421 passed**.
- **Résultat / preuves :** owner 1M → agent 1M ; owner 2M → agent 2M ; rôle absent/occupé → `NoEligibleAgentError` / HTTP 409 `ROLE_UNAVAILABLE` ; plusieurs agents du même rôle → sélection déterministe + réservation atomique (pas de double réservation) ; `assigned_agent_id` + `assigned_role` exposés ; `agent_id`/`assigned_agent_id`/`producer_agent_id` client refusés (400 `AGENT_ID_REJECTED`) ; séparation producteur/reviewer conservée.
- **Commit / PR :** sur `ai/PHASE-DEV-036-role-routing` ; PR à ouvrir après revue du diff.
- **Risques ou points d'attention :** `assigned_role` colonne v3 (NULL pour tâches historiques) ; pas de file d'attente si rôle indisponible (échec 409 immédiat) ; mTLS/HELLO/CAPABILITIES/transport inter-nœuds restent hors périmètre (Q-03/Q-05) ; isolation processus : sélection dans le processus parent (RLock intra-processus), mais la contrainte SQLite `UPDATE ... WHERE status` reste atomique inter-processus (WAL).
- **Prochaine action recommandée :** revue humaine du diff + ouverture PR ; ensuite DEV-037 (UI Operations/Audit) ou décisions Q-03/Q-05.

### 2026-12-18 — PHASE-DEV-037 — IN_PROGRESS (cadrage MAIN-LEAD)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** après merge DEV-036/PR #12, inspection ciblée de l'UI existante, de `GET /api/audit`, de `AuditJournal`, des routes serveur et du registre roadmap. Choix d'un lot UI Operations & Audit dédié, read-only ; Board Red Team/Fact-Checker/Risk Officer isolé dans DEV-038.
- **Fichiers préparés :** `docs/DEV/PHASE-DEV-037.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Constats :** `GET /api/audit` et journal SQLite existent ; la UI a déjà des vues opérationnelles et montre des événements d'audit dans Messages, mais ne dispose pas d'une console audit dédiée avec filtres/pagination/détail. La UI doit rester read-only et préserver CSP/X-Node-Token.
- **Validation :** inspection de fichiers sur GitHub au commit merge DEV-036 `f658e160fe91e9c6082929672c1daf07274c6afe`. 421 tests est un résultat local rapporté dans le handoff utilisateur ; MAIN-LEAD n'a pas exécuté les tests.
- **Branche :** `ai/PHASE-DEV-037-operations-audit-ui`, créée depuis `f658e16`. Aucun changement sur main.
- **Prochaine action :** transmettre la fiche à DSH/Antigravity pour implémentation locale, tests, revue du diff et push sur cette branche.


### 2026-12-18 — PHASE-DEV-037 — IN_PROGRESS (implémentation GitHub)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** implémentation directe sur la branche dédiée : console Operations read-only, console Audit avec filtres et pagination, validation stricte des paramètres et expurgation serveur des détails sensibles.
- **Fichiers modifiés :** `src/aladdino/orchestration/audit_journal.py`, `src/aladdino/api/server.py`, `src/aladdino/ui/static/index.html`, `src/aladdino/ui/static/app.js`, `src/aladdino/ui/static/styles.css`, `tests/test_dev037_operations_audit.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** inspection des fichiers et vérification des commits via GitHub ; aucun test Python local exécuté par MAIN-LEAD. Tests DEV-037 ajoutés mais pas encore exécutés.
- **Résultat / preuves :** API `GET /api/audit` avec filtres exacts, dates ISO timezone-aware, limite 1–100, offset 0–10000, total/has_more et ordre stable `ts DESC, event_id DESC`. Les détails JSON malformés sont neutralisés et les champs secrets/token/password/credential/authorization/API key sont expurgés. UI read-only, rendu de nouvelles données via `textContent` et DOM.
- **Commit / PR :** branche `ai/PHASE-DEV-037-operations-audit-ui` ; PR #13 ouverte : https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/13 ; HEAD initial PR `cddfdde7b19bd7223ce87d22fb053bed02f6ffb1`.
- **Risques ou points d'attention :** la suite complète et les tests DEV-037 doivent être exécutés par la CI GitHub ; l'environnement local n'a pas été utilisé. L'expurgation par nom de champ ne peut pas détecter une valeur secrète arbitrairement incorporée dans un champ métier non sensible.
- **Prochaine action recommandée :** vérifier les jobs CI de la PR #13, corriger toute régression et ne clôturer DEV-037 qu'après validation.


### 2026-12-18 — PHASE-DEV-038 — IN_PROGRESS (implémentation GitHub)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Base / branche :** branche `ai/PHASE-DEV-038-board-role-views`, empilée sur `ai/PHASE-DEV-037-operations-audit-ui` (PR #13 ouverte, validée CI, non fusionnée).
- **Résumé :** panneaux read-only Red Team, Fact-Checker et Risk Officer ; enrichissement du détail de délibération ; sérialisation/restauration SQLite des contre-preuves, conditions d'invalidation et facteurs de risque.
- **Fichiers modifiés :** `src/aladdino/domain/board.py`, `src/aladdino/storage/board_store.py`, `src/aladdino/api/server.py`, `src/aladdino/ui/static/index.html`, `src/aladdino/ui/static/app.js`, `src/aladdino/ui/static/styles.css`, `tests/test_dev038_board_role_views.py`, `docs/DEV/PHASE-DEV-038.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation :** aucun test local exécuté par MAIN-LEAD ; tests DEV-038 ajoutés, CI en attente.
- **Limites / risques :** les challenges Red Team sont persistés ; les claims/preuves et facteurs de risque sont portés par les opinions. Les objets FactCheck/RiskReview formels ne sont pas encore persistés ; la UI le signale explicitement et ne les invente pas.
- **Garde-fous :** aucun endpoint mutatif ajouté, aucun changement main, aucun merge, aucun déploiement.
- **PR :** [#14 — Board specialist review views](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/14), base = branche DEV-037. Run CI #51 en cours à l'ouverture.\n- **Prochaine action :** vérifier la CI, corriger les régressions et attendre l'intégration humaine de DEV-037 avant tout merge de DEV-038.


### 2026-12-18 — DEV-039 — file ROLE_UNAVAILABLE et retry idempotent (implémentation GitHub)
- **Base :** branche agrégée DEV-037/038, commit 96293ebdbb4069b5ee717173ecf9d68ae0c71e60 ; PR #13 toujours ouverte, main inchangée à f658e16.
- **Branche :** ai/PHASE-DEV-039-role-unavailable-retry.
- **Changements :** migrations SQLite v4/v5 et table role_retry_queue ; enqueue idempotent par task_id ; claim atomique avec lease_until + lease_token ; récupération des leases expirés ; fencing empêchant un worker périmé de finaliser ; index d'expiration ; backoff exponentiel borné 1–60 s ; budget par défaut de 5 tentatives ; statuts PENDING/PROCESSING/COMPLETED/EXHAUSTED/FAILED ; événements d'audit ; endpoints GET /api/role-retries et POST /api/role-retries/process avec middleware existant.
- **Tests ajoutés :** tests/test_dev039_role_retry_queue.py : absence de rôle, idempotence, disponibilité ultérieure, backoff/épuisement, claim concurrent, récupération de lease, fencing, persistance après redémarrage et API ; test_persistence_migrations.py vérifie l'upgrade v4→v5.
- **Garde-fous :** pas de fallback vers l'autre rôle ; pas de worker de fond ni retry automatique non supervisé ; traitement explicite d'une file bornée ; aucune opération shell/code arbitraire ; aucun merge main.
- **Validation initiale :** MAIN-LEAD a inspecté les sources GitHub mais n'a pas exécuté les tests Python localement.
- **Rapport DSH sur HEAD 6e305e5 :** tests ciblés 13 passed (2.09 s), suite complète 439 passed (79.17 s), `git diff --check` sans erreur hors warnings CRLF/LF attendus Windows ; working tree propre et branche alignée.
- **Correction DSH :** extraction de `_run_and_finish_role_retry`; `ValueError` de fencing isolée par retry, audit `ROLE_RETRY_LEASE_LOST`, résultat `LEASE_LOST`, poursuite du lot. Test `test_lease_lost_during_batch_does_not_abort_other_retries` ajouté.
- **CI GitHub :** à vérifier spécifiquement sur le HEAD 6e305e5 ; aucun statut vert n'est présumé.
- **Intégration précédente :** PR #14 / DEV-038 fusionnée dans la branche DEV-037 au commit 96293eb ; PR #13 agrège désormais DEV-037/038 et reste ouverte. CI agrégée #50284637255 SUCCESS sur le HEAD 96293eb (pytest et contrôle des fichiers).
- **Prochaine action :** transmettre à DSH pour exécution complète, revue du diff et corrections ; attendre CI, puis retargeter DEV-039 sur main après intégration de PR #13.


### 2026-12-18 — PHASE-DEV-040 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT), implémentation GitHub directe.
- **Résumé :** première tranche de persistance formelle des revues Board FactCheck et RiskReview.
- **Fichiers modifiés :** `src/aladdino/storage/board_store.py`, `tests/test_dev040_board_review_persistence.py`, `docs/DEV/PHASE-DEV-040.md`, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** inspection statique des modèles `FactCheck`/`RiskReview` et du stockage Board existant ; aucun test Python exécuté par MAIN-LEAD.
- **Résultat / preuves :** tables dédiées avec index, insertions append-only, lecture déterministe, round-trip des RiskFactor/evidence, contrôles d'identifiant unique et confidence [0,1]. Tests ajoutés mais non encore exécutés.
- **Commit / PR :** branche `ai/PHASE-DEV-040-board-review-persistence`; commits de la tranche : `b798246` (stockage), `e814fb5` (tests), `65b6553` (fiche), `05716a1` (TASKS), `84c146e` (PROJECT_STATE).
- **Risques ou points d'attention :** les endpoints authentifiés, l'audit et l'intégration UI ne sont pas encore implémentés ; la phase reste IN_PROGRESS.
- **Prochaine action recommandée :** compléter l'API avec autorisation par rôle et audit, puis tests d'intégration et CI.


### DEV-040 — complément API/UI (2026-12-18)
- POST FactCheck et RiskReview ajoutés avec les actions/ zones RBAC existantes, vérification du token de nœud, liens vers claim/opinion appartenant à la délibération, validation des payloads et événements d'audit.
- Formulaires UI ajoutés ; affichage formel distinct des données déclarées dans les opinions.
- Tests d'intégration ajoutés pour rôle autorisé/refusé, absence de token, persistance, validation des références et audit.
- MAIN-LEAD n'a pas exécuté les tests localement. CI du HEAD final et rapport DSH restent requis.

- Mission DSH-DEV-040-VALIDATION préparée dans `docs/DEV/DSH_HANDOFF_DEV-040.md` : tests ciblés, suite complète, diff-check et revue RBAC/API/SQLite/UI sur la branche dédiée ; aucun merge.


### 2026-12-18 — DEV-040 — IN_PROGRESS (validation DSH et correctif)
- **Agent / modèle :** DeepSeek Harness + utilisateur ; synchronisation par MAIN-LEAD.
- **Résumé :** validation locale de DEV-040 et correction de deux erreurs bloquantes dans les handlers POST FactCheck/RiskReview.
- **Fichiers modifiés par le correctif :** `src/aladdino/api/server.py` ; import `sqlite3` ajouté et `deliberation_id` extrait de `parts[3]` dans les deux handlers.
- **Validation exécutée (rapport DSH) :** tests ciblés `test_dev040_board_review_api.py`, `test_dev040_board_review_persistence.py` et `test_dev038_board_role_views.py` : **11 passed in 2.84s** ; suite `python -m pytest tests` : **447 passed in 79.75s** ; `git diff --check` sans erreur (warnings CRLF/LF attendus Windows).
- **Résultat / preuves :** les deux POST renvoient désormais le chemin d'identifiant attendu ; revue DSH rapporte append-only, unicité, round-trip SQLite, bornage de confidence, RBAC/token, validation des liens et audit conformes.
- **Commit / PR :** `5a0fa3e52c51b4a38f0497db058c07332ccf4eff` (`fix(dev-040): read deliberation_id from path segment 3 for review writes`) poussé sur `ai/PHASE-DEV-040-board-review-persistence` ; PR #16 reste ouverte et non fusionnée.
- **Risques ou points d'attention :** CI GitHub run `50298160174` encore `in_progress` au dernier contrôle ; le comportement de la fixture `tmp_path` / `nodes.db` est signalé comme dépendant du partage de répertoire dans les tests.
- **Prochaine action recommandée :** attendre la CI sur le HEAD corrigé ; corriger tout échec sur la même branche. Aucun merge.


### 2026-12-18 — PHASE0-003 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** ouverture du cadrage Q-03/Q-05 après clôture DEV-040 ; comparaison des topologies 1/2/3 hôtes et des modèles de gestion des secrets.
- **Fichiers modifiés :** docs/DEV/PHASE0-003-Q03-Q05.md, docs/00_BASELINE/OPEN_QUESTIONS.md, docs/00_BASELINE/DECISIONS.md, TASKS.md, PROJECT_STATE.md, docs/00_BASELINE/ROADMAP_COVERAGE.md.
- **Validation exécutée :** inspection documentaire de la branche créée depuis main ; aucune commande locale ni test produit requis pour ce cadrage documentaire.
- **Résultat / preuves :** options, critères et garde-fous publiés ; DEC-0012/0013 sont PROPOSED/PENDING_HUMAN. Q-03/Q-05 restent ouvertes ; aucun rôle PC-A/B/C ni fournisseur de secrets n'est présumé.
- **Commit / PR :** branche ai/PHASE0-003-q03-q05-architecture-decisions ; PR #17 ouverte vers main, en draft.
- **Risques ou points d'attention :** ne pas lancer le transport réseau/mTLS ni créer/configurer de secrets avant arbitrage explicite et revue du modèle de menace.
- **Prochaine action recommandée :** revue HUMAIN des options et décisions explicites Q-03/Q-05, puis MAIN-AUDIT.

## Transmission — état canonique au 2026-12-18T13:11Z

- HEAD `main` observé : `492cb9c8fa92a29e0af931c95240ebbd1d341317` (merge PHASE0-003 / PR #17).
- DEV-037/038 intégrées via PR #13 (`18dc7fa`), DEV-039 via PR #15 (`f3d4f85`), DEV-040 via PR #16 (`0060710`). DEV-040 : 447 tests passés rapportés.
- PHASE0-003 est un dossier documentaire intégré ; Q-03/Q-05 restent ouvertes. DEC-0012/DEC-0013 ne sont pas approuvées.
- PHASE0-001 reste IN_PROGRESS. Ne pas déclarer Phase 0 terminée.
- Aucun transport réseau inter-nœuds, mTLS, ouverture de port, installation, création de secret, configuration d'hôte, merge additionnel ou déploiement n'est autorisé par cette transmission.
- Avant toute implémentation connectée : arbitrage HUMAIN Q-03/Q-05, compléments PHASE0-001, puis revue de sécurité indépendante.


## Décisions humaines Q-03 / Q-05 — 2026-12-18

- Q-03 approuvée : option A, un hôte avec séparation logique. B/C seront réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée.
- Q-05 approuvée : option A, variables d'environnement, mécanisme existant conservé. Réévaluation en cas de multi-hôtes ou de secrets persistés.
- Référence canonique : `docs/00_BASELINE/DECISIONS.md` (DEC-0012 et DEC-0013) ; Q-03/Q-05 sont closes dans `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- Portée : autorise la spécification technique et les tests locaux simulés. N'autorise ni ouverture de ports, ni réseau réel, ni création/injection de secrets réels, ni déploiement. PHASE0-001 reste IN_PROGRESS ; Phase 1 reste bloquée jusqu'à sortie et approbation de Phase 0.


## Transmission active — PHASE0-006 / PR #20 (mise à jour 2026-12-18)

- **État GitHub vérifié avant correction :** PR #20 ouverte, draft, non fusionnée ; base `main` à `347e95ebab83851cfb3a48e40a614bea8cf21124`, branche `ai/PHASE0-006-link-secure-transport-spec`, HEAD `a706a6cf2b2cc43519b4a3d15341a33d88bed64b`.
- **Revue reçue :** spécification documentaire jugée cohérente avec Q-03=A / Q-05=A, mais incomplète pour les contrats/tests ; le diff initial ne contenait que la spec et ne satisfaisait pas le contrôle des trois fichiers de handoff.
- **Correction documentaire :** ajout des détails PROPOSED dans `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md) et mise à jour de `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Éléments techniques inspectés :** `governance/node_registry.py` expose déjà `NodeRegistryStore` avec `certificate_fingerprint`, `revoked_at`, `revoked_reason`; `access_matrix.py` expose `Action`, `Zone`, `check_access`; `protocol/message_types.py` expose `MessageType`. Les champs LINK complémentaires et les actions LINK dédiées proposés ne sont pas encore implémentés.
- **Validation :** lecture des sources et comparaison GitHub uniquement. Aucun test local exécuté par MAIN-LEAD, aucun résultat CI affirmé.
- **Limites impératives :** doc-only ; pas de code runtime, migration, socket, port, certificat réel, secret réel, déploiement ou activation. Aucun GO pour transport connecté.
- **Prochaine action :** MAIN-AUDIT/HUMAIN relisent les propositions de sécurité et le mapping ACL. Étape 1 éventuelle limitée aux contrats purs HELLO/CAPABILITIES, après validation explicite. Ne pas passer à TLS, registre migré ou sockets sur la seule base de cette PR.
- **Historique :** les notes antérieures de ce handoff décrivant Q-03/Q-05 comme ouvertes sont historiques ; les décisions humaines sont désormais approuvées et consignées via PR #19 / DEC-0012 et DEC-0013.

## PHASE0-007 — Transmission contrats purs HELLO/CAPABILITIES

- Branche : ai/PHASE0-007-link-handshake-contracts, basée sur le HEAD de la branche PHASE0-006 fecb29ea10e8f0fd59992d90c674066e14fc8fe1.
- Fichiers ajoutés : src/aladdino/protocol/handshake.py, tests/test_phase0_007_link_handshake.py.
- Contrat HELLO : protocole/version, node_id, instance_id, rôle, capabilities (identifiants), supported_message_types, nonce base64url canonique 256 bits, issued_at, expires_at.
- Contrat CAPABILITIES : identité déclarative, capabilities au format strict, supported_message_types limités à MessageType, timestamps et TTL.
- Limites : HELLO 8 KiB, CAPABILITIES 16 KiB, TTL maximal 120 s, skew 30 s.
- Aucune opération réseau ou sécurité de transport n'est implémentée. L'anti-rejeu persistant, la validation SAN/certificat, la révocation et les ACL restent hors périmètre.
- Les tests sont écrits mais non exécutés localement ; ne pas annoncer PASS avant retour CI.
- PR à ouvrir en draft vers ai/PHASE0-006-link-secure-transport-spec, afin que la tranche reste isolée et ne touche pas main.


### 2026-12-18 — PHASE0-008 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT), modification GitHub sur branche dédiée.
- **Résumé :** normalisation canonique des timestamps HELLO/CAPABILITIES pour éviter plusieurs représentations du même instant avant canonicalisation/signature.
- **Fichiers modifiés :** `src/aladdino/protocol/handshake.py`, `tests/test_phase0_007_link_handshake.py`, `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md`, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** tests négatifs ajoutés ; aucun pytest local exécuté par MAIN-LEAD. CI à contrôler.
- **Résultat / preuves :** parseur limité à `YYYY-MM-DDTHH:MM:SSZ`; `to_dict()` restitue la chaîne canonique conservée.
- **Commit / PR :** branche `ai/PHASE0-008-hello-timestamp-canonical`, issue de `main` à `e194c05`; PR à ouvrir après contrôle du diff.
- **Risques ou points d'attention :** changement volontairement strict : les producteurs de contrats devront émettre UTC avec suffixe Z et secondes entières.
- **Prochaine action :** contrôler le diff, ouvrir la PR et attendre la CI ; aucune extension transport avant revue MAIN-AUDIT.


### 2026-12-18 — PHASE0-008 — DONE
- **Agent / modèle :** MAIN-LEAD (ChatGPT), opérations GitHub sur branche dédiée.
- **Résumé :** horodatages HELLO/CAPABILITIES limités au format UTC canonique `YYYY-MM-DDTHH:MM:SSZ`.
- **Fichiers livrés par PHASE0-008 :** `src/aladdino/protocol/handshake.py`, `tests/test_phase0_007_link_handshake.py`, spec PHASE0-006 §12.12, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** CI GitHub run `50312085848` — SUCCESS ; aucun test local revendiqué par MAIN-LEAD.
- **Résultat / preuves :** PR #22 fusionnée ; commit `c185b74918cbd6f48f33bd1b1470c7c2ced2f2e0`.
- **Commit / PR :** [PR #22](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/22).
- **Risques ou points d'attention :** les producteurs doivent émettre UTC avec suffixe Z et secondes entières. Pas de TLS/socket/registre/ACL/transport connecté.
- **Prochaine action :** reprendre PHASE0-001 ; obtenir les preuves locales indépendantes et la revue MAIN-AUDIT requises. PHASE0-006 demeure PROPOSED et bloquée pour tout développement connecté.


## Transmission active — PHASE0-001 (2026-12-18)

- La note `docs/00_BASELINE/PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md` réconcilie les deux rapports Antigravity et les documents de baseline.
- Qualification : les deux rapports sont des collectes Antigravity ; aucune reproduction indépendante MAIN-AUDIT n'est démontrée.
- Restent requis : périmètre des hôtes confirmé par HUMAIN, reproduction indépendante, permissions/zones/réseau, statut des dépôts, sources et contraintes contractuelles, mesures autorisées ou limites documentées, revue MAIN-AUDIT et approbation HUMAIN du modèle de menace.
- Q-03=A / Q-05=A restent les décisions approuvées ; elles n'activent pas le réseau et ne prouvent pas la topologie physique.
- Garde-fous : aucune installation, lecture de secret, élévation, scan, port, transport connecté, migration ou déploiement. PHASE0-006 reste PROPOSED et LINK non activé.
- PHASE0-001 reste IN_PROGRESS. Ne pas cocher les critères sur la base de cette note documentaire.


### 2026-12-18 — PHASE0-001 — collecte locale complémentaire rapportée — IN_PROGRESS
- **Agent / modèle :** synthèse transmise par l'opérateur ; consolidation MAIN-LEAD.
- **Résumé :** consignation d'une collecte annoncée à 2026-12-18T14:41:51Z et comparaison avec les rapports Antigravity du 16/12.
- **Fichiers modifiés :** `docs/00_BASELINE/PHASE0-001_COLLECTION_2026-12-18.md`, `TASKS.md`, `PROJECT_STATE.md`, présent journal.
- **Validation exécutée :** consultation GitHub en lecture seule ; contrôle du diff documentaire. CI PR #25 `AI handoff checklist` terminée avec succès sur HEAD `cd4c510360abc9115ed42300d249a6a313b53238` (vérifiée le 2026-12-18).
- **Résultat / preuves :** tous les constats de la collecte restent FACT_REPORTED. Divergences majeures .git et TEMP/TMP consignées ; identifiants nominaux de compte/profil omis du document public.
- **Commit / PR :** branche `ai/PHASE0-001-collection-2026-12-18`, PR #25.
- **Risques ou points d'attention :** ne pas modifier TEMP/TMP, permissions, réseau ou dossiers frères ; ne pas requalifier les constats sans MAIN-AUDIT. Aucun test applicatif exécuté.
- **Prochaine action :** obtenir la revue indépendante MAIN-AUDIT et les décisions HUMAIN sur le périmètre hôtes, chronologie .git, TEMP/TMP, topologie, rôles des dossiers et isolation des agents.


## 2026-12-18 — PHASE0-001 / décisions humaines complémentaires et OPS-001

- **Agent :** MAIN-LEAD.
- **Base vérifiée :** `main` à `bdc5d6a46fd59105b7f463a9db9130e71ee7e748`, après fusion de PR #25.
- **Branche :** `ai/PHASE0-001-record-human-decisions-2026-12-18`.
- **Décisions consignées :** DEC-0014 à DEC-0021 dans `docs/00_BASELINE/DECISIONS.md` : poste principal mono-hôte ; attribution déclarative des zones de dossiers ; séparation TEMP/TMP à terme ; sources externes OFFLINE ONLY ; mesures WL synthétiques seulement ; threat model différé à MAIN-AUDIT ; Phase 1 bloquée ; aucun GO LINK/transport connecté.
- **Questions :** Q-03/Q-05 sont déjà closes par DEC-0012/0013. Q-06 reste ouverte pour ToS/licences/quotas et toute ingestion réelle. Les autres questions non tranchées restent ouvertes.
- **OPS-001 :** correction de ponctuation dans `AGENTS.md` §3.7 ; tâche marquée DONE/CLOSED (obsolète) dans `TASKS.md`. PR #2 fermée comme obsolète le 2026-12-18, sans merge ; commentaire de clôture publié.
- **Fichiers modifiés :** `AGENTS.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/DECISIONS.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- **Validation :** inspection documentaire GitHub uniquement ; aucun test applicatif exécuté. CI à contrôler sur la PR.
- **Limites :** aucune action sur `main`, aucun merge, aucune activation réseau, aucun changement local TEMP/TMP, aucune clôture de Phase 0.
- **Suite :** rapports Antigravity, DeepSeekHarness et MAIN-AUDIT ; revue indépendante des divergences et du threat model.


## 2026-12-18 — PHASE0-001 — réconciliation après fusion PR #26
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** PR #26 fusionnée ; décisions DEC-0014 à DEC-0021 désormais sur main. Réconciliation des mentions obsolètes dans TASKS.md et ajout de l'état courant du projet.
- **Fichiers modifiés :** TASKS.md, PROJECT_STATE.md, docs/AI_HANDOFF.md.
- **Validation exécutée :** inspection GitHub du merge commit `41a234774f1b38cf4237cc95f2fb1d084900a69e`, des fichiers courants et de l'état PR #26. CI AI handoff checklist PASS sur le HEAD de PR #26 (`ec6abba3c55dc781a3ef097ab8c9ad78ab5482d8`). Aucun test applicatif exécuté.
- **Résultat / preuves :** Q-03/Q-05 approuvées ; un seul hôte avec séparation logique ; aucun changement de qualification FACT_REPORTED ; PHASE0-001 reste IN_PROGRESS.
- **Commit / PR :** branche `ai/PHASE0-001-reconcile-current-state-2026-12-18`, PR #27.
- **Risques ou points d'attention :** inventaire local, divergences .git/TEMP/TMP, permissions, réseau et threat model restent à vérifier par MAIN-AUDIT. MAIN-LEAD n'a pas accès à l'environnement local pour exécuter Antigravity ou DeepSeekHarness.
- **Prochaine action recommandée :** HUMAIN transmet la mission locale aux agents Antigravity et DeepSeekHarness, puis fait réaliser la revue indépendante MAIN-AUDIT ; transmettre les trois rapports pour réconciliation. Aucun accès réseau réel, transport LINK ou déploiement.


### 2026-12-18 — PHASE0-001 — réconciliation après fusion PR #27
- **Agent / modèle :** MAIN-LEAD (ChatGPT), inspection GitHub et compte rendu HUMAIN.
- **Résumé :** PR #27 fusionnée dans `main` au commit `aaa90033deb79361c675874cb9ab7d6282528f47`. Le compte rendu HUMAIN indique que le dépôt local est synchronisé et propre et rapporte 478 tests réussis ; ces observations locales restent FACT_REPORTED, faute de reproduction indépendante par MAIN-LEAD.
- **Fichiers mis à jour :** `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** inspection GitHub : PR #27 merged ; CI « AI handoff checklist » SUCCESS sur le HEAD de PR `76eb4301e6a6516247b812400a5c4c0f2f52f0ac` ; `main` identique au merge commit. Aucun test local exécuté par MAIN-LEAD.
- **Résultat / preuves :** état courant réconcilié avec PR #27 et rapport local HUMAIN explicitement qualifié FACT_REPORTED.
- **Commit / PR :** branche documentaire dédiée issue de `aaa90033deb79361c675874cb9ab7d6282528f47` ; PR de réconciliation à relire avant merge.
- **Risques ou points d'attention :** les 478 tests et le status Git local n'ont pas été reproduits par MAIN-LEAD. PHASE0-001 reste IN_PROGRESS ; aucune preuve locale n'est requalifiée FACT_VERIFIED.
- **Prochaine action :** HUMAIN transmet les rapports Antigravity et DeepSeekHarness, puis fait réaliser la revue indépendante MAIN-AUDIT. Aucun transport connecté, réseau réel ou déploiement.

### 2026-12-18 - PHASE0-001 - revue documentaire du threat model
- **Agent :** assistant (revue documentaire ; a endosser par MAIN-AUDIT).
- **Resume :** THREAT_MODEL.md confronte aux 9 items du brief PHASE0-001 Mission C. Entree historique << routage 1M/2M >> obsolete depuis DEV-036 -> retiree. Surfaces DEV-036 -> DEV-040 ajoutees (role_retry_queue, FactCheck/RiskReview, Console Operations/Audit).
- **Validation :** lecture seule, aucun test execute, aucun code modifie.
- **Resultat :** document de reference ; DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT.
- **Commit / PR :** branche $branch ; PR a ouvrir.
- **Prochaine action :** revue MAIN-AUDIT signee + decision HUMAIN sur DEC-0019.

### 2026-12-18 - PHASE0-001 - brouillon MAIN-AUDIT
- **Statut :** DRAFT / NOT_SIGNED. Document produit par l'assistant a partir des collectes et rapports disponibles ; endossement MAIN-AUDIT a completer.
- **Resultat :** divergence .git/hashes resolue documentairement (.git CreationTime 16/12 16:55:02) ; divergence py launcher INSUFFICIENT_DATA ; aucun VERIFIED ; aucun GO.
- **Validation :** aucun test execute ; document uniquement.
- **Commit / PR :** branche $branch ; PR a ouvrir.
- **Prochaine action :** endossement MAIN-AUDIT ; puis DEC-0019 et Q-06 par HUMAIN.

### 2026-12-18 - PHASE0-001 - decisions humaines + protocole WL + annexes audits
- **Agent :** HUMAIN (decisions) + assistant (redaction).
- **Resume :** DEC-0019 APPROVED ; Q-06 FERMEE (DEC-0022) ; WL-001..005 mesures autorisees sur synthetiques figes (WORKLOADS_PROTOCOL.md) ; audits preliminaires secrets + bind serveur ajoutes en annexes du DRAFT MAIN-AUDIT.
- **Validation :** document uniquement ; aucun test execute.
- **Commit / PR :** branche $branch ; PR a ouvrir.
- **Prochaine action :** endossement MAIN-AUDIT du DRAFT (annexes A et B incluses) ; DeepSeekHarness matrice signee.

### 2026-12-20 — PHASE-DEV-041 — DONE (renumérotee depuis DEV-037 après revue PR #32)
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** integration du serveur DSH local (`127.0.0.1:18899`, plugin `our-free-model`, API OpenAI-compat) via `RemoteApiAdapter` avec opt-in explicite `allow_loopback`. Le provider `deepseek_harness` (DEV-003) attend `/v1/tasks/invoke` (inexistant) ; DSH expose `/v1/chat/completions` uniquement. Token = `forwardKey` de la configuration locale du plugin `our-free-model` (hors dépôt, exportee en `DSH_LOCAL_API_TOKEN`).
- **Fichiers modifies :** `src/aladdino/adapters/providers.py`, `config/aladdino.example.json`, `docs/DEV/PHASE-DEV-041.md` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** 42 passed sur `test_model_adapters.py` + `test_pr004_post_ci_ssrf.py` + `test_pr004_ssrf_and_api_security.py` ; suite complete locale 478 passed ; `/api/models` retourne `local-dsh-openai available=True detail=configured`.
- **Resultat / preuves :** DSH `/v1/models` expose 37 modeles dont `deepseek-v4.1-flash-free` retenu ; `POST /v1/chat/completions` -> 200.
- **Commit / PR :** branche `ai/PHASE-DEV-037-dsh-openai-adapter`, PR #32 ouverte (revue humaine : changements demandes, non fusionnée).
- **Risques ou points d'attention :** `DSH_LOCAL_API_TOKEN` requis au lancement (non lu auto) ; `allow_loopback=true` opt-in strict ; `deepseek_harness` reste desactive ; pas de test de bout en bout `run` (depend d'un DSH up + token live).
- **Prochaine action recommandee :** revue humaine du diff de correction et fusion eventuelle de la PR #32 ; puis DEV-037 Console Operations & Audit (PR #13) ou décisions Q-03/Q-05.

### 2026-12-21 — PHASE-DEV-041 — correction revue PR #32
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** corrections demandees en revue de la PR #32 : renumerotation du dossier DSH en DEV-041 (`docs/DEV/PHASE-DEV-041.md`), restauration de `docs/DEV/PHASE-DEV-037.md` (Console Operations & Audit, contenu d'origine), `PROJECT_STATE.md` aligne sur 478 tests, suppression du chemin local personnel du journal de transmission.
- **Fichiers modifies :** `docs/DEV/PHASE-DEV-037.md` (restaure), `docs/DEV/PHASE-DEV-041.md` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** suite complete locale 478 passed (2026-12-21, Windows, Python 3.12.10, pytest 9.1.1) ; diff verifie (aucun secret, aucun chemin local).
- **Commit / PR :** commit de correction pousse sur `ai/PHASE-DEV-037-dsh-openai-adapter` (PR #32) ; aucune fusion main.
- **Risques ou points d'attention :** le nom de branche conserve `DEV-037` pour la PR #32 alors que la fiche est DEV-041 ; ne pas confondre avec la branche `ai/PHASE-DEV-037-operations-audit-ui` (PR #13).
- **Prochaine action recommandee :** re-revue humaine de la PR #32.

### 2026-12-21 — PHASE-DEV-041 — correctif opt-in strict allow_loopback
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** point technique de revue PR #32 corrige : `allow_loopback` n'est actif que si la valeur est litteralement `True` (`config.get("allow_loopback") is True`) dans `probe_capabilities` et `invoke` ; `"false"`, `"true"`, `1`, `False` et l'absence du champ n'autorisent plus le loopback (`bool("false") == True` supprime).
- **Fichiers modifies :** `src/aladdino/adapters/providers.py`, `tests/test_dev041_allow_loopback_strict.py` (nouveau, 12 tests), `docs/DEV/PHASE-DEV-041.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** 54 passed cibles (`test_dev041_allow_loopback_strict.py` + `test_model_adapters.py` + `test_pr004_post_ci_ssrf.py` + `test_pr004_ssrf_and_api_security.py`) ; suite complete locale 490 passed en 79,76 s.
- **Commit / PR :** commit de correctif pousse sur `ai/PHASE-DEV-037-dsh-openai-adapter` (PR #32) ; aucune fusion main.
- **Prochaine action recommandee :** re-revue humaine de la PR #32.

### 2026-12-21 — PHASE-DEV-041 — fusion PR #32 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** PR #32 fusionnee sur `main` par l'humain le 2026-12-21 11:04 UTC (merge `997e98fabf84443c8321c10c02fe23e15e5492ca`, HEAD PR `a93087f`, base `d5afd9d`) ; branche distante `ai/PHASE-DEV-037-dsh-openai-adapter` supprimee. Reconciliation documentaire post-fusion : `main` et PR #32 marques fusionnes dans `PROJECT_STATE.md`, `TASKS.md`, `docs/DEV/PHASE-DEV-041.md` ; description PR #32 mise a jour par l'utilisateur (54 cibles / 490 complets).
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/DEV/PHASE-DEV-041.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** suite complete locale sur `main` fusionnee : 490 passed en 96,77 s (2026-12-21, Windows, Python 3.12.10, pytest 9.1.1) ; aucun changement de code dans cette reconciliation.
- **Commit / PR :** branche `ai/PHASE-DEV-041-post-merge-reconcile`, PR #33 ouverte (base `main` `997e98f`).
- **Risques ou points d'attention :** la fusion a ete effectuee par l'humain (pas par l'agent) ; la PR #33 poursuit la reconciliation documentaire au-dela de cette premiere passe.
- **Prochaine action recommandee :** fusion humaine de la PR #33 ; puis ne pas demarrer les missions suivantes (collecte Antigravity, contre-verification DSH, signature MAIN-AUDIT, cloture Phase 0) sans GO HUMAIN explicite.

### 2026-12-21 — DEV-042 — reconciliation documentaire post-merge PR #32
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** reconciliation documentaire de `PROJECT_STATE.md`, `TASKS.md`, `docs/DEV/PHASE-DEV-041.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md` et `docs/00_BASELINE/DECISIONS.md` sur `main` @ `997e98fabf84443c8321c10c02fe23e15e5492ca` (fusion PR #32). Contradictions historiques annulees ou marquees archive : DEV-037/038/039/040/041 DONE et fusionnees (PR #13/#14/#15/#16/#32, merges `18dc7fa`, `f3d4f85`, `0060710`, `997e98f`) ; PHASE0-006/007/008 DONE (PR #20/#21/#22/#23) ; Q-03/Q-05 decidees (DEC-0012/0013/0014), Q-06 fermee (DEC-0022), threat model approuve par HUMAIN (DEC-0019) mais revue MAIN-AUDIT non signee ; WL-001..WL-005 `NOT_MEASURED` ; MAIN-AUDIT `DRAFT / NOT_SIGNED` ; criteres de sortie Phase 0 : 1/10 satisfaits en totalite. Aucun code applicatif modifie.
- **Fichiers modifies (8) :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/DEV/PHASE-DEV-041.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/DECISIONS.md`.
- **Validation executee :** suite complete locale sur la branche de reconciliation : `python -m pytest tests --tb=short -o addopts=""` → **490 passed** en 95,35 s (2026-12-21, Windows, Python 3.12.10) ; aucun code applicatif modifie ; `git diff --check` et `git status` executes ; CI GitHub run `50797814050` SUCCESS sur `876c3db` (Verify task handoff files + Run pytest suite).
- **Commit / PR :** branche `ai/PHASE-DEV-041-post-merge-reconcile`, PR #33 ouverte (base `main` `997e98f`), titre mis a jour en `docs(dev-042): reconciliation documentaire post-merge PR #32` ; commits `859cfbd` (reconciliation initiale post-fusion, 4 fichiers dont `docs/DEV/PHASE-DEV-041.md`), `876c3db` (DEV-042, 7 fichiers de baseline et handoff), `001ced5` (consignation CI) pousses ; aucune modification directe de `main`, aucun merge.
- **Risques ou points d'attention :** Phase 0 reste `IN_PROGRESS` ; Phase 1 `BLOCKED` ; aucun GO LINK/socket/certificat/reseau/deploiement (DEC-0020/0021) ; les sources externes restent OFFLINE ONLY (DEC-0017/0022) ; Q-02 (protection de branche `main`) reste a verifier par HUMAIN.
- **Prochaine action recommandee :** relecture humaine de la PR #33 puis suite du plan propose par HUMAIN (collecte PHASE0-001 en lecture seule, contre-verification DSH independante, finalisation MAIN-AUDIT, cloture Phase 0) sur autorisation explicite.

### 2026-12-21 — DEV-042 — consignation du constat Q-02 (protection de `main`)
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** consignation documentaire du constat verifie par API GitHub : `main` non protegee (`protected=false`, `protection.enabled=false`) ; Q-02 **OPEN** — protection effective non configuree ; configuration humaine des regles de protection GitHub requise, puis verification independante ; critere de sortie Phase 0 non satisfait tant que cette verification n'est pas concluante. Aucune modification de parametres GitHub, aucun merge, `main` inchangee a `997e98f`.
- **Fichiers modifies :** `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** aucun test relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle tete.
- **Commit / PR :** commit pousse sur `ai/PHASE-DEV-041-post-merge-reconcile` (PR #33) ; aucune modification directe de `main`.
- **Risques ou points d'attention :** une modification documentaire ne clot pas Q-02 ; la configuration GitHub doit preceder la fusion de la PR #33 selon la recommandation humaine.
- **Prochaine action recommandee :** configuration humaine de la protection de `main`, verification independante, puis mise a jour des documents avec la preuve obtenue.

### 2026-12-21 — DEV-042 — fusion PR #33 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** PR #33 fusionnee par l'humain le 2026-12-21 18:50:32 UTC (merge `9dadc5c2024406f46bda8d2df267094b080d60b3`, HEAD PR `3d9a7f5`, base `997e98f`) ; branche distante `ai/PHASE-DEV-041-post-merge-reconcile` supprimee. Reconciliation documentaire post-fusion : `main` et PR #33 marques fusionnes, DEV-042 passe `DONE` dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; `docs/DEV/PHASE-DEV-041.md` inchange. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile`, issue de `main` @ `9dadc5c`, commit `356cbee` pousse, PR #34 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** — `main` non protegee (`protected=false`, protection GitHub 404 le 2026-12-21 18:50 UTC) ; la fusion PR #33 n'a pas ete conditionnee a la protection de branche ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** configuration humaine de la protection de `main` dans GitHub, verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-21 — DEV-042 — fusion PR #34 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** PR #34 fusionnee par l'humain le 2026-12-21 19:13:52 UTC (merge `de87ce4c5346d10dec53ce3a8ee013e4dc5e31c0`, HEAD PR `fe4e454`, base `9dadc5c`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile` supprimee. Reconciliation documentaire post-fusion : `PROJECT_STATE.md` et documents de reference pointent sur `main` @ `de87ce4`, PR #34 marquee fusionnee, DEV-042 `DONE` inchange. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-34`, issue de `main` @ `de87ce4`, commit `9f834a7` pousse, PR #35 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** — `main` non protegee (`protected=false`, protection GitHub 404 le 2026-12-21 19:14 UTC) ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** configuration humaine de la protection de `main` dans GitHub, verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-21 — DEV-042 — fusion PR #35 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness + utilisateur.
- **Resume :** PR #35 fusionnee par l'humain le 2026-12-21 19:23:48 UTC (merge `f3c4e2d9a7e059079f8972b6219d4a18b9273d52`, HEAD PR `f780bc7`, base `de87ce4`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-34` supprimee. Reconciliation documentaire post-fusion : `main` @ `f3c4e2d` et PR #35 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-35`, issue de `main` @ `f3c4e2d` ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** — `main` non protegee (`protected=false`, protection GitHub 404 le 2026-12-21 19:24 UTC) ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** configuration humaine de la protection de `main` dans GitHub, verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — constat Q-02 actualise (ruleset MAIN non cible)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** controle API GitHub en lecture seule le 2026-12-28 : `branches/main` `protected=false` ; protection classique 404 ; `rulesets` retourne 1 ruleset `MAIN` (id 30158423, `target=branch`, `enforcement=active`, cree le 2026-12-21T21:14:24Z) avec `conditions.ref_name.include=[]`, `exclude=[]` ; `GET /rules/branches/main` = `[]` ; regles definies : `deletion`, `non_fast_forward`, `required_status_checks` (`required_status_checks=[]`), `pull_request` (1 approbation, `dismiss_stale_reviews_on_push=true`, `required_review_thread_resolution=false`). Le ruleset existe mais ne cible aucune branche : Q-02 reste **OPEN** ; la protection n'est pas effective sur `main`.
- **Fichiers modifies :** `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; controle API en lecture seule ; aucun changement de parametres GitHub, aucun merge.
- **Commit / PR :** commits `f876beb` (réconciliation post-fusion PR #35) et `c50ad8d` (constat Q-02) poussés sur `ai/PHASE-DEV-042-post-merge-reconcile-35` (issue de `origin/main` @ `f3c4e2d`) ; PR #36 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** la protection n'est pas effective : le ruleset `MAIN` ne cible aucune branche (`include=[]`) ; resolution des conversations desactivee ; aucun check CI requis ; Q-02 **OPEN**, Phase 0 `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** modification humaine du ruleset `MAIN` : cibler `refs/heads/main` (`include`), activer resolution des conversations, ajouter les checks `AI handoff checklist / Verify task handoff files` et `AI handoff checklist / Run pytest suite` ; puis verification independante et mise a jour documentaire avec preuve ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — fusion PR #36 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #36 fusionnee par l'humain le 2026-12-28 11:19:15 UTC (merge `729280d32dc68913d8444c7e78842523b4115e2e`, HEAD PR `b18ed25`, base `f3c4e2d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-35` supprimee. Reconciliation documentaire post-fusion : `main` @ `729280d` et PR #36 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange ; Q-02 **OPEN** inchange (ruleset `MAIN` id 30158423 toujours `include=[]`, `/rules/branches/main`=`[]`, `protected=false`). Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-36`, issue de `main` @ `729280d` ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** modification humaine du ruleset `MAIN` (cibler `refs/heads/main`, resolution des conversations, checks CI requis), verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — reconciliation post-fusion PR #36 (PR #37)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #36 fusionnee par l'humain le 2026-12-28 11:19:15 UTC (merge `729280d32dc68913d8444c7e78842523b4115e2e`, HEAD PR `b18ed25`, base `f3c4e2d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-35` supprimee. Reconciliation documentaire post-fusion : `main` @ `729280d` et PR #36 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange ; Q-02 **OPEN** inchange (ruleset `MAIN` id 30158423 toujours `include=[]`, `/rules/branches/main`=`[]`, `protected=false`). Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-36`, issue de `main` @ `729280d`, commit `863c40e` pousse, PR #37 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** modification humaine du ruleset `MAIN` (cibler `refs/heads/main`, resolution des conversations, checks CI requis), verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — fusion PR #37 et reconciliation post-fusion
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #37 fusionnee par l'humain le 2026-12-28 11:30:47 UTC (merge `0684bdd264e61182cbaeb6790b4f4c64f5e45497`, HEAD PR `7d3247e`, base `729280d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-36` supprimee. Reconciliation documentaire post-fusion : `main` @ `0684bdd` et PR #37 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange ; Q-02 **OPEN** inchange (ruleset `MAIN` id 30158423 toujours `include=[]`, `/rules/branches/main`=`[]`, `protected=false`). Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-37`, issue de `main` @ `0684bdd` ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022). La chaine de PR de reconciliation est close : aucune nouvelle PR de reconciliation ne sera ouverte tant que Q-02 n'est pas traite par HUMAIN.

### 2026-12-28 — DEV-042 — reconciliation post-fusion PR #37 (PR #38, cloture de la chaine)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #37 fusionnee par l'humain le 2026-12-28 11:30:47 UTC (merge `0684bdd264e61182cbaeb6790b4f4c64f5e45497`, HEAD PR `7d3247e`, base `729280d`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-36` supprimee. Reconciliation documentaire post-fusion : `main` @ `0684bdd` et PR #37 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange ; Q-02 **OPEN** inchange (ruleset `MAIN` id 30158423 toujours `include=[]`, `/rules/branches/main`=`[]`, `protected=false`). Aucun changement de code applicatif. PR #38 ouverte (HEAD `016a703`, base `0684bdd`) pour consigner cet etat et cloturer la chaine de reconciliation.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-37`, issue de `main` @ `0684bdd`, commit `016a703` pousse, PR #38 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 reste **OPEN** ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022). Apres fusion de la PR #38, aucune autre PR de reconciliation ne sera ouverte tant que Q-02 n'est pas traite par HUMAIN.
- **Prochaine action recommandee :** modification humaine du ruleset `MAIN` (cibler `refs/heads/main`, resolution des conversations, checks CI requis), verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — fusion PR #38 et cloture definitive de la chaine de reconciliation
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #38 fusionnee par l'humain le 2026-12-28 11:35:41 UTC (merge `c904584d53cd9cae5f67af7c68949aee7a51b3d9`, HEAD PR `b013701`, base `0684bdd`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-37` supprimee. Reconciliation documentaire post-fusion : `main` @ `c904584` et PR #38 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md` ; DEV-042 `DONE` inchange ; Q-02 **OPEN** inchange (ruleset `MAIN` id 30158423 toujours `include=[]`, `/rules/branches/main`=`[]`, `protected=false`). Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-38`, issue de `main` @ `c904584`, commit `3b4c266` pousse, PR #39 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge. PR #39 est la derniere PR de reconciliation de la chaine DEV-042 : aucune autre PR de reconciliation ne sera ouverte ensuite tant que Q-02 n'est pas traite par HUMAIN.
- **Risques ou points d'attention :** Q-02 reste **OPEN** ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022). La chaine de PR de reconciliation est close apres fusion de la PR #39 : seule une action HUMAIN (Q-02) ou une nouvelle tache substantive justifie une nouvelle PR.
- **Prochaine action recommandee :** modification humaine du ruleset `MAIN` (cibler `refs/heads/main`, resolution des conversations, checks CI requis), verification independante, puis mise a jour documentaire avec la preuve obtenue ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — fusion PR #39 et constat Q-02 actualise (ruleset Protection main - DEV)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #39 fusionnee par l'humain le 2026-12-28 11:47:35 UTC (merge `5fc31e91ac9db0111c37d0a3117b2ff5ea9e460d`, HEAD PR `31d252a`, base `c904584`) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-38` supprimee ; CI verte sur `31d252a` (`Verify task handoff files`, `Run pytest suite`). Reconciliation documentaire post-fusion : `main` @ `5fc31e9` et PR #39 marquee fusionnee dans `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md`. Constat Q-02 actualise par API GitHub en lecture seule (2026-12-28 apres 12:00 UTC) : `branches/main` `protected=true` ; nouveau ruleset `Protection main - DEV` (id 30700178, `enforcement=active`, cree et mis a jour le 2026-12-28T11:59:58Z, `include=[~DEFAULT_BRANCH]`, `exclude=[]`, `bypass_actors=[]`) ; regles effectives sur `main` (`GET /rules/branches/main`) : `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `dismiss_stale_reviews_on_push=true`, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` (`strict_required_status_checks_policy=true` ; `AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`). Ancien ruleset `MAIN` (id 30158423) toujours actif avec `include=[]`. Q-02 reste **OPEN** : protection effective partielle, resolution des conversations desactivee, revue humaine et verification independante attendues. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-q02-recheck-2026-12-28`, issue de `main` @ `5fc31e9`, commit `10ab7fd` pousse, PR #40 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 **OPEN** (protection partielle) ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022).
- **Prochaine action recommandee :** activer `Require conversation resolution` (ou statuer explicitement), statuer sur le nombre d'approbations requis, puis verification independante et cloture de Q-02 par HUMAIN ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-042 — PR #40 : constat de blocage de fusion (CI verte)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #40 (branche `ai/PHASE-DEV-042-q02-recheck-2026-12-28`, HEAD `ad30f3b`, base `5fc31e9`) verifiee par API GitHub le 2026-12-28 apres-midi : statut **OPEN**, `mergeable_state=blocked`, 0 revue, `reviewDecision` nul ; checks `Verify task handoff files` et `Run pytest suite` `completed/success` sur `ad30f3b` ; ruleset `Protection main - DEV` inchange (`required_approving_review_count=0`, `require_last_push_approval=true`, `required_review_thread_resolution=false`, `strict_required_status_checks_policy=true`) ; `main` inchangee (`5fc31e9`, `protected=true`). Cause exacte du blocage de fusion non prouvee (documentation GitHub consultee sans conclusion ; aucune fusion ni modification de parametres effectuee). Q-02 reste **OPEN**. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle tete poussee.
- **Commit / PR :** mise a jour de la branche existante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` (PR #40, base `main`) ; aucun push direct sur `main`, aucun merge, aucune nouvelle PR.
- **Risques ou points d'attention :** Q-02 **OPEN** (protection partielle) ; PR #40 bloquee en fusion malgre une CI verte ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED`.
- **Prochaine action recommandee :** revue humaine de la configuration Q-02 (resolution des conversations, nombre d'approbations, verification independante) et diagnostic cote GitHub du motif de blocage de la PR #40.

### 2026-12-28 — DEV-042 — fusion PR #40 et cloture de la reconciliation DEV-042
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #40 (branche `ai/PHASE-DEV-042-q02-recheck-2026-12-28`, HEAD `f783bfa`, base `5fc31e9`) **fusionnee** par `aladdinobywhiterock` le 2026-12-28 12:21:48 UTC (merge `bec5e95879c06cf4afafc4988516fac1cc35a233`) ; 0 revue ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `f783bfa` ; fusion effectuee alors que le dernier etat `mergeable_state` connu etait `blocked` (cause non prouvee) ; branche distante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` non supprimee (`delete_branch_on_merge=false`). `main` = `bec5e95`, `protected=true`. Rulesets inchanges : `MAIN` (30158423) `include=[]` ; `Protection main - DEV` (30700178) `enforcement=active`, 0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`, `strict_required_status_checks_policy=true`. Q-02 reste **OPEN** (protection partielle). Reconciliation documentaire : `PROJECT_STATE.md`, `TASKS.md`, `ACCEPTANCE_CRITERIA.md`, `ROADMAP_COVERAGE.md`, `OPEN_QUESTIONS.md`. Aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** nouvelle branche `ai/PHASE-DEV-042-post-merge-reconcile-40`, issue de `main` @ `bec5e95`, commit `45c015a` pousse, PR #41 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 **OPEN** (protection partielle) ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022). PR #40 etait la derniere PR de reconciliation de la chaine DEV-042 : aucune autre PR de reconciliation ne sera ouverte ensuite tant que Q-02 n'est pas traitee par HUMAIN.
- **Prochaine action recommandee :** action humaine Q-02 (resolution des conversations, nombre d'approbations requis, verification independante) ; ne pas demarrer les missions 2 a 5 sans GO HUMAIN explicite.

### 2026-12-28 — DEV-043 — risque quantitatif (VaR parametrique, Monte Carlo, stress tests)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** roadmap §6 completee — `parametric_var_cvar`, `monte_carlo_var_cvar` (seed deterministe), `stress_test` dans `src/aladdino/engines/portfolio.py` ; 6 tests dans `tests/test_dev043_risk.py`. Cible : 35 passed. Aucun code reseau, aucune donnee reelle. Mode developpement actif : auto-fusion apres CI verte, regles finales de protection a remettre en fin de projet.
- **Fichiers modifies :** `src/aladdino/engines/portfolio.py`, `tests/test_dev043_risk.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** `python -m pytest tests/test_dev043_risk.py tests/test_dev023_engines.py --tb=short -o addopts=""` : 35 passed (0.41 s) ; CI GitHub sur la PR.
- **Prochaine action recommandee :** poursuivre les items §5/§7/§8 hors reseau.

### 2026-12-28 — DEV-042 — fusion PR #41 (reconciliation post-fusion PR #40)
- **Agent / modele :** DeepSeek Harness.
- **Resume :** PR #41 (branche `ai/PHASE-DEV-042-post-merge-reconcile-40`, HEAD `b9ec79a`, base `bec5e95`) **fusionnee** par `aladdinobywhiterock` le 2026-12-28 12:30:21 UTC (merge `25283703c5431b271598917349fb285b7651adfc`) ; 0 revue ; CI `Verify task handoff files` success et `Run pytest suite` success sur `b9ec79a` apres relance du run 52294329467 (premiere tentative : 1 failed sur `tests/test_dev039_role_retry_queue.py::test_role_retry_api_lists_queue_and_requires_orchestrator_token`, 489 passed ; relance : 490 passed) ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-40` supprimee (`head_ref_deleted`). `main` = `2528370`, `protected=true`. Rulesets inchanges : `MAIN` (30158423) `include=[]` ; `Protection main - DEV` (30700178) `enforcement=active`, 0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`, `strict_required_status_checks_policy=true`. Q-02 reste **OPEN** (protection partielle). Reconciliation documentaire uniquement ; aucun changement de code applicatif.
- **Fichiers modifies :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation executee :** aucun test applicatif relance (documentation uniquement) ; `git diff --check` execute ; CI GitHub a verifier sur la nouvelle branche/PR.
- **Commit / PR :** branche `ai/PHASE-DEV-042-post-merge-reconcile-41`, issue de `main` @ `2528370`, commit `523dc6e` pousse, PR #42 ouverte (base `main`) ; aucun push direct sur `main`, aucun merge.
- **Risques ou points d'attention :** Q-02 **OPEN** (protection partielle) ; Phase 0 reste `IN_PROGRESS`, Phase 1 `BLOCKED` ; sources externes OFFLINE ONLY (DEC-0017/0022). Test CI `test_role_retry_api_lists_queue_and_requires_orchestrator_token` sensible a l'horloge (delai par defaut 1 s) : echec intermittent observe en CI puis succes apres relance, sans modification de code.
- **Prochaine action recommandee :** action humaine Q-02 (resolution des conversations, nombre d'approbations requis, verification independante) ; aucune autre PR de reconciliation tant que Q-02 n'est pas traitee par HUMAIN.

### 2026-12-28 — PHASE0-001 — IN_PROGRESS (fixtures et runner WL-001..WL-003)
- Agent / modèle : MAIN-LEAD (ChatGPT).
- Résumé : fixtures synthétiques reprises après inspection ; nouvelle branche créée depuis le HEAD courant de main. Runner local hors réseau ajouté pour normaliser les fixtures et mesurer durée, taille du payload, SHA-256, complétude, reproductibilité et erreurs. WL-004/WL-005 restent non mesurables sous DEC-0018.
- Fichiers modifiés : tests/fixtures_workloads.json, scripts/measure_workloads.py, tests/test_phase0_wl_fixtures.py, docs/00_BASELINE/WORKLOADS_FIXTURES.md, TASKS.md, PROJECT_STATE.md, docs/AI_HANDOFF.md.
- Validation exécutée : aucune suite pytest ni mesure locale exécutée par MAIN-LEAD ; validation CI attendue sur la PR. Aucun résultat de performance fabriqué ni ajouté au CSV.
- Résultat / preuves : fixtures WL-001 (10 marchés synthétiques), WL-002 (10 transferts synthétiques), WL-003 (252 rendements générés par formule figée). Runner en aperçu par défaut ; écriture CSV uniquement avec --append.
- Commit / PR : PR #44 ouverte (https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/44), branche ai/PHASE0-001-wl-fixtures-runner-2026-12-28, base 35d53545b02f341a4c8742b579b4eefc4821ae30.
- Risques : mesures locales toujours NOT_MEASURED ; fraîcheur source et mémoire/VRAM non observables avec les fixtures ; WL-004/WL-005 exigent une décision distincte avant tout appel modèle.
- Prochaine action : CI sur la PR, puis exécution humaine locale du runner hors réseau et revue indépendante MAIN-AUDIT.

### 2026-12-28 — PHASE0-001 — fusion PR #44 et extension WL-003 (PR #45)
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** PR #44 fusionnée par HUMAIN ; merge `a1694d9`, HEAD PR `2c1b001`, base `35d5354`. CI GitHub sur le HEAD PR : `Verify task handoff files` et `Run pytest suite` SUCCESS. Après inspection du runner, extension de WL-003 pour couvrir les moteurs quantitatifs DEV-043 (historique, paramétrique, Monte Carlo seedé, stress tests), plus drawdown et backtest.
- **Fichiers modifiés dans PR #45 :** `scripts/measure_workloads.py`, `tests/test_phase0_wl_fixtures.py`, `docs/00_BASELINE/WORKLOADS_FIXTURES.md`, `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** aucune exécution locale par MAIN-LEAD ; CI PR #45 pas encore démarrée au dernier contrôle. Aucun résultat de performance produit ou ajouté au CSV.
- **Résultat / preuves :** WL-003 configure Monte Carlo à 5 000 simulations avec seed 42 et deux stress scenarios ±5 % ; le test vérifie les clés de métriques et la reproductibilité.
- **Commit / PR :** branche `ai/PHASE0-001-wl003-risk-engine-coverage-2026-12-28`, PR #45, HEAD initial observé `3b18cfe`.
- **Risques ou points d'attention :** mesures locales WL-001..WL-003 NOT_MEASURED ; fraîcheur source, RAM/VRAM et tokens non mesurés ; aucun modèle autorisé pour WL-004/WL-005. Q-02 demeure OPEN.
- **Prochaine action recommandée :** laisser la CI de PR #45 fournir les preuves ; après fusion humaine, exécution locale hors réseau puis revue MAIN-AUDIT.


### 2026-12-28 — PHASE0-001 — réconciliation après fusion PR #45
- PR #45 fusionnée par HUMAIN : merge `6a3da948a317d76ccd48d72b2b8a4819338dbb36`, HEAD PR `616db96139f3d2dba36b25860faf96b5af5f79f8`, base `a1694d93b313ceb17580dd162bcecd22ace23ace`.
- CI sur le HEAD PR : `Run pytest suite` et `Verify task handoff files` completed/success.
- WL-003 comprend désormais VaR/CVaR historiques et paramétriques, Monte Carlo déterministe (5 000 simulations, seed 42), stress tests ±5 %, drawdown maximal et walk-forward backtest.
- Les fixtures sont synthétiques et offline. Aucune mesure locale réelle n'a été exécutée par MAIN-LEAD ; WL-001..WL-003 restent NOT_MEASURED jusqu'à exécution humaine locale hors réseau et revue MAIN-AUDIT.
- État inchangé : PHASE0-001 IN_PROGRESS, Phase 1 BLOCKED, Q-02 OPEN, LINK non activé. Aucun réseau, secret, déploiement ou changement local autorisé.


### 2026-12-28 — PHASE0-001 — TRANSFER_READY (MAIN-AUDIT)
- **Agent / modèle :** MAIN-LEAD (ChatGPT), à partir du rapport HUMAIN.
- **Résumé :** dossier de transmission des résultats WL-001..WL-003, tests rapportés, artefacts DEV-043 et couverture roadmap §6 à MAIN-AUDIT.
- **Fichiers modifiés :** `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Validation exécutée :** présence des chemins code/tests/fixtures contrôlée via GitHub sur la base `210dc9483afee41bd4a0ad9c1eb75d0b5a941f8c` ; §6 de la roadmap déjà entièrement coché. Aucune exécution locale ni rerun de tests par MAIN-LEAD.
- **Résultat / preuves :** valeurs WL et décomptes de tests consignés FACT_REPORTED conformément au rapport HUMAIN ; WL-001..WL-003 notés MEASURED sur fixtures synthétiques/offline, validation indépendante en attente.
- **Commit / PR :** branche `ai/PHASE0-001-main-audit-transfer-2026-12-28` ; PR #47 ouverte : https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/47.
- **Risques ou points d'attention :** ne pas confondre MEASURED sur fixtures synthétiques avec performances sur données réelles ; Q-02 OPEN ; Phase 1 BLOCKED ; aucun GO réseau/LINK/déploiement.
- **Prochaine action recommandée :** MAIN-AUDIT examine le CSV source, reproduit les contrôles possibles et qualifie les preuves indépendamment.

### 2026-12-28 — PHASE0-001 — correction décompte & consignation valeurs reproduites
- **Agent / modèle :** Antigravity IDE (reproduction locale sur `main` @ `210dc94`).
- **Résumé :** correction du décompte ciblé (`test_dev023_engines.py` : `44` → `29`, total ciblé `5 + 6 + 29 = 40`) et consignation des valeurs détaillées reproduites par `scripts/measure_workloads.py` en mode aperçu (sans `--append`).
- **Fichiers modifiés :** `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_phase0_wl_fixtures.py tests/test_dev043_risk.py tests/test_dev023_engines.py -v -o addopts=""` (`40 passed in 0.93s`) ; `python -m pytest tests --tb=short -o addopts=""` (`501 passed in 84.58s`) ; `python scripts/measure_workloads.py` (mode aperçu, sans `--append`).
- **Résultat / preuves :** `METRICS_BASELINE.csv` non actualisé ; modifications locales non committées sur `main` (`PROJECT_STATE.md`, `TASKS.md`) préservées ; `PHASE0-001` reste `IN_PROGRESS`, `Q-02` reste `OPEN`, `MAIN-AUDIT` reste `DRAFT / NOT_SIGNED`.
- **Commit / PR :** branche `ai/PHASE0-001-audit-recount-2026-12-28` (issue de `ai/PHASE0-001-main-audit-transfer-2026-12-28`).
- **Prochaine action recommandée :** revue humaine de la PR documentaire (et mise à jour dédiée de `METRICS_BASELINE.csv` sur branche séparée si souhaitée), puis signature `MAIN-AUDIT`.


### 2026-12-28 — PHASE0-001 — réconciliation documentaire post-PR #48
- **Agent / modèle :** MAIN-LEAD (Gemini Hydrogen (Low)).
- **Résumé :** réconciliation de `PROJECT_STATE.md` et `TASKS.md` avec `origin/main` (`e69a0b8`, PR #44..#48 fusionnées) tout en préservant les précisions locales sur WL-001..WL-003 (`MEASURED` offline, `FACT_REPORTED`, non indépendamment vérifiés).
- **Fichiers modifiés :** `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** vérification Git (`git fetch origin main`, `git log origin/main -n 10 --oneline`, `git diff --check`). Aucune exécution de tests applicatifs ou modification de `METRICS_BASELINE.csv`.
- **Résultat / preuves :** branche `ai/phase0-state-reconciliation-2026-12-28` créée depuis `origin/main` (`e69a0b8`). Sauvegarde locale préalable conservée.
- **Risques ou points d'attention :** `PHASE0-001` reste `IN_PROGRESS`, `Phase 1` reste `BLOCKED`, `Q-02` reste `OPEN`, `MAIN-AUDIT` reste `DRAFT / NOT_SIGNED`.
- **Prochaine action recommandée :** revue et signature indépendante `MAIN-AUDIT` sur `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md`.


### 2026-12-29 — PHASE1-SPEC — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (Gemini Hydrogen (Low)).
- **Résumé :** préparation de la spécification sémantique Phase 1 (`docs/PHASE1/PHASE1_SEMANTIC_SPEC.md`) et création des tickets atomiques `PHASE1-001` à `PHASE1-003` dans `TASKS.md`.
- **Fichiers modifiés :** `docs/PHASE1/PHASE1_SEMANTIC_SPEC.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `git diff --check` (documentaire uniquement, aucun code applicatif modifié).
- **Commit / PR :** branche `ai/phase1-semantic-spec-2026-12-29`.
- **Prochaine action recommandée :** relecture de `docs/PHASE1/PHASE1_SEMANTIC_SPEC.md` et lancement de `PHASE1-001`.

### 2026-12-29 — PHASE1-001 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** démarrage de l'implémentation offline du contrat de cycle de vie déjà présent dans le domaine ; erreurs de transition désormais identifiables par code stable et répétition du statut courant explicitement idempotente.
- **Fichiers modifiés :** `src/aladdino/domain/state_machine.py`, `tests/test_phase1_001_task_lifecycle.py`, `TASKS.md`, `PROJECT_STATE.md`.
- **Validation exécutée :** revue des sources et des règles du dépôt via GitHub ; tests unitaires ajoutés mais non exécutés localement par MAIN-LEAD.
- **Résultat / preuves :** commits de branche créés par l'API GitHub ; CI run #183 sur le HEAD `76d841d`, contrôles en cours au dernier relevé.
- **Commit / PR :** branche `ai/phase1-001-task-lifecycle-implementation` ; PR #53 ouverte.
- **Risques ou points d'attention :** ne pas déclarer DONE avant CI verte ; aucun transport connecté ni opération réelle.
- **Prochaine action recommandée :** revue du diff et exécution CI, puis corriger tout échec avant de passer PHASE1-001 à DONE.

### 2026-12-30 — PHASE1-002 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (ChatGPT).
- **Résumé :** durcissement de la redaction des secrets et intégration de l'assainissement des détails structurés avant persistance dans le journal d'audit.
- **Fichiers modifiés :** `src/aladdino/adapters/security_guard.py`, `src/aladdino/orchestration/audit_journal.py`, `tests/test_phase1_002_security_observability.py`, `TASKS.md`, `PROJECT_STATE.md`.
- **Tests ajoutés :** formats de jetons, secrets explicites, structures imbriquées et absence de secret dans les détails persistés.
- **Validation :** pas encore exécutée ; CI à obtenir sur la PR #54.
- **Dépendance :** branche empilée sur `ai/phase1-001-task-lifecycle-implementation` (PR #53, CI #184 SUCCESS, fusion humaine en attente).
- **Limites :** offline uniquement ; aucun secret réel, appel réseau, socket, LINK ou déploiement.
- **Prochaine action :** CI complète, correction des échecs, puis revue humaine des PR #53 et #54.


### 2026-12-30 — Réconciliation PHASE1-001/002 et préparation PHASE1-003
- **Agent :** MAIN-LEAD (ChatGPT).
- **État Git vérifié :** `main` @ `d4cedfca00c3b5f2bcae4e5136ae959a9a5e1068`, PR #53 fusionnée ; PR #54 a été fusionnée dans la branche PHASE1-001 puis incluse dans la fusion #53. La branche de travail PHASE1-002 n'existe plus sur GitHub.
- **PHASE1-001/002 :** code et tests présents sur `main`. HUMAIN rapporte 511 tests réussis en 79,69 s après correction du test historique ; cette preuve reste FACT_REPORTED jusqu'à une CI verte sur le HEAD fusionné. Le run GitHub #52730462220 observé avant cette correction a échoué sur l'ancienne assertion de format de redaction.
- **PHASE1-003 :** inventaire des actifs existants effectué. Les contrats purs HELLO/CAPABILITIES et tests sont déjà présents ; la spécification PHASE0-006 section 12 reste PROPOSED pour ses choix de sécurité. Création de `docs/PHASE1/PHASE1_003_OFFLINE_READINESS.md` pour consolider les écarts et le séquencement.
- **Validation exécutée par MAIN-LEAD :** lecture des fichiers GitHub et comparaison de commits ; aucune exécution pytest locale disponible dans cette session.
- **Garde-fous :** aucune I/O, aucun socket, aucun TLS connecté, aucun certificat/secret réel, aucun déploiement. PHASE1-003 reste BLOCKED en attente de revue MAIN-AUDIT et décision HUMAIN.
- **Prochaine action :** obtenir CI verte sur la base fusionnée et revue indépendante de la spécification avant d'implémenter les tranches supplémentaires.



### 2026-12-30 — PHASE-DEV-044 — IN_PROGRESS
- Agent / modèle : MAIN-LEAD (ChatGPT).
- Résumé : durcissement applicatif de l'agrégation Board : quorum non falsifiable par doublons d'analystes, cohérence des délibérations et des espaces probabilistes, prise en charge correcte des générateurs de challenges.
- Fichiers modifiés : src/aladdino/orchestration/board_aggregation.py, tests/test_dev044_board_aggregation.py, TASKS.md, PROJECT_STATE.md, docs/AI_HANDOFF.md.
- Validation exécutée : non exécutée localement ; CI GitHub attendue.
- Résultat / preuves : contrôles déterministes ajoutés ; tests de régression dédiés.
- Commit / PR : branche ai/PHASE-DEV-044-board-aggregation-integrity.
- Risques : les soumissions multiples d'un même analyste devront être traitées comme une révision explicite dans un futur lot ; cette tranche refuse les doublons lors d'une agrégation.
- Prochaine action : CI complète, puis poursuivre le flux Board (historique des révisions et résolution des challenges).

### 2026-12-30 — Stabilisation CI post-DEV-044 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** alignement de deux assertions de tests sur les implémentations courantes de `main` (redaction d'audit et ordre de sélection des opinions), suite pytest verte.
- **Fichiers modifiés :** `tests/test_dev037_operations_audit.py`, `tests/test_dev044_board_aggregation.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev037_operations_audit.py tests/test_dev044_board_aggregation.py -o addopts="" -q` (26 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (533 passed, 79.80 s).
- **Résultat / preuves :** CI PR #57 : `Run pytest suite` SUCCESS ; `Verify task handoff files` FAILURE avant mise à jour des fichiers de transmission, corrigé dans ce commit.
- **Commit / PR :** branche `ai/phase1-ci-green-2026-12-30`, commit `5d356be`, PR #57.
- **Risques ou points d'attention :** aucun code applicatif modifié ; les assertions reflètent le comportement actuel ; revue humaine requise avant fusion.
- **Prochaine action recommandée :** vérifier CI verte complète sur PR #57 puis fusion.

### 2026-12-30 — PHASE-DEV-045 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** reproduction déterministe d'une délibération archivée (opinions, challenges, fact-checks, risk reviews) via la chaîne Chair ; comparaison champ par champ avec la synthèse persistée et API en lecture.
- **Fichiers modifiés :** `src/aladdino/orchestration/board_reproduction.py` (nouveau), `src/aladdino/api/server.py`, `tests/test_dev045_board_reproduction.py`, `tests/test_dev045_board_reproduction_api.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev045_board_reproduction.py tests/test_dev045_board_reproduction_api.py -o addopts="" -q` (7 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (540 passed, 81.35 s).
- **Résultat / preuves :** statuts `REPRODUCED`, `MISMATCH`, `NOT_PERSISTED`, `NO_DATA` couverts ; hashes canoniques SHA-256 calculés sans dépendance réseau.
- **Commit / PR :** branche `ai/PHASE-DEV-045-deliberation-reproduction` (à pousser).
- **Risques ou points d'attention :** la comparaison porte sur la dernière synthèse archivée ; les synthèses créées avant l'ajout des champs comparés seraient signalées `MISMATCH`. Aucun réseau/LINK/secret.
- **Prochaine action recommandée :** CI verte sur la PR, puis poursuite roadmap §4 (comparaison de synthèse Board avec référence humaine indépendante) ou §7 (retry/backoff/DLQ LINK, always offline).
### 2026-12-30 — PHASE-DEV-046 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** négociation déterministe des capacités et types de messages ALADDINO LINK (roadmap PHASE 8) : intersection sûre, refus des versions majeures divergentes et des versions interdites, downgrade mineur explicite, refus des types de message interdits ou inconnus.
- **Fichiers modifiés :** `src/aladdino/protocol/negotiation.py` (nouveau), `tests/test_dev046_capability_negotiation.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev046_capability_negotiation.py -o addopts="" -q` (15 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (548 passed, 79.50 s).
- **Résultat / preuves :** sélection déterministe et indépendante de l'ordre ; aucun I/O.
- **Commit / PR :** branche `ai/PHASE-DEV-046-capability-negotiation` (empilée sur PR #57).
- **Risques ou points d'attention :** les contrats HELLO/CAPABILITIES actuels imposent une version exacte ; la négociation inter-versions passe par `PeerDeclaration` sans modifier le contrat de transport.
- **Prochaine action recommandée :** revue humaine et fusion après CI verte ; poursuivre PHASE 8 (politique de versions interdites configurable) ou durcir PHASE 7/11 (tests adverses offline).

### 2026-12-30 — PHASE-DEV-047 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** parsing JSON strict côté API : refus des clés dupliquées (tous niveaux) et des constantes non finies NaN/Infinity, afin de fermer l'ambiguïté de parsing entre le stockage et les consommateurs.
- **Fichiers modifiés :** `src/aladdino/protocol/canonical.py`, `src/aladdino/api/server.py`, `tests/test_dev047_strict_json.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev047_strict_json.py -o addopts="" -q` (8 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (556 passed, 80.80 s).
- **Résultat / preuves :** requête HTTP POST avec clé dupliquée refusée en 400 ; JSON valide inchangé.
- **Commit / PR :** branche `ai/PHASE-DEV-047-strict-json` (empilée sur DEV-046).
- **Risques ou points d'attention :** les clients qui envoyaient volontairement des clés dupliquées sont désormais rejetés — comportement attendu par la roadmap.
- **Prochaine action recommandée :** CI et revue ; poursuivre les tests adverses PHASE 11 ou le retry/backoff/DLQ offline PHASE 7.

### 2026-12-30 — PHASE-DEV-048 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** retry borné et DLQ locale LINK (roadmap §7) : codes d'erreur fermés, backoff exponentiel borné avec jitter, refus des erreurs terminales et des messages expirés, DLQ SQLite de métadonnées sans payload ni secret, rejeu par opération typée auditée.
- **Fichiers modifiés :** `src/aladdino/protocol/dlq.py` (nouveau), `tests/test_dev048_link_dlq.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev048_link_dlq.py -o addopts="" -q` (20 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (576 passed, 81.06 s).
- **Résultat / preuves :** décisions de retry déterministes avec RNG injecté ; DLQ bornée, purgée et rejouable uniquement avec autorisation explicite.
- **Commit / PR :** branche `ai/PHASE-DEV-048-link-dlq` (empilée sur PR #57).
- **Risques ou points d'attention :** composant pur et stockage local uniquement ; aucune connexion LINK, aucun TLS, aucun port ouvert.
- **Prochaine action recommandée :** revue humaine ; poursuivre avec l'anti-rejeu HELLO persistant (PHASE0-006 §12.8) ou les tests adverses PHASE 11.

### 2026-12-30 — PHASE-DEV-049 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** anti-rejeu HELLO persistant : empreinte SHA-256 du nonce, unicité globale, enregistrement atomique avant acceptation, TTL 120 s, purge des expirés, refus au redémarrage.
- **Fichiers modifiés :** `src/aladdino/protocol/hello_nonce.py` (nouveau), `tests/test_dev049_hello_anti_replay.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev049_hello_anti_replay.py -o addopts="" -q` (10 passed) ; suite complète 585/586 puis 586 passed (80.72 s) après relance — `test_dev013_unpinned_http_cancel` instable isolément mais vert au rejeu.
- **Résultat / preuves :** rejeu refusé avant et après réouverture de la base ; nonce jamais stocké en clair.
- **Commit / PR :** branche `ai/PHASE-DEV-049-hello-anti-replay` (empilée sur PR #57).
- **Risques ou points d'attention :** le test réseau préexistant `test_dev013_unpinned_http_cancel` peut échouer sporadiquement en suite complète (déjà documenté dans l'historique du dépôt).
- **Prochaine action recommandée :** CI et revue ; prochaine tranche possible : serveur/client HTTPS inter-nœuds (bloqué par GO HUMAIN) ou tests adverses PHASE 11.

### 2026-12-30 — PHASE-DEV-050 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** stockage local d'artefacts adressé par contenu : URI stable `artifact://sha256/<hex>`, vérification du hash à l'écriture et à la lecture, écriture atomique, refus des traversées, chemins absolus, noms invalides et symlinks dans le cache.
- **Fichiers modifiés :** `src/aladdino/storage/artifact_store.py` (nouveau), `tests/test_dev050_artifact_store.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev050_artifact_store.py -o addopts="" -q` (10 passed, 1 skipped — symlink non supporté) puis `python -m pytest tests/ --tb=short -o addopts=""` (596 passed, 1 skipped, 80.34 s).
- **Résultat / preuves :** corruption du cache détectée ; artefact absent ou hash malformé jamais résolu.
- **Commit / PR :** branche `ai/PHASE-DEV-050-artifact-store` (empilée sur PR #57).
- **Risques ou points d'attention :** les transferts inter-nœuds d'artefacts restent non implémentés (pas de transport connecté).
- **Prochaine action recommandée :** CI et revue ; poursuivre les tests adverses PHASE 11 ou le manifeste de snapshot multi-fichiers.

### 2026-12-30 — PHASE-DEV-051 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** rédaction de la matrice menace → contrôle → test → preuve → owner (`security/TEST_MATRIX.csv`) et du rapport de synthèse (`security/SECURITY_REPORT.md`), sans revendication de validation MAIN-AUDIT.
- **Fichiers modifiés :** `security/TEST_MATRIX.csv` (nouveau), `security/SECURITY_REPORT.md` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** vérification programmatique de l'existence de tous les tests cités + `python -m pytest tests/ --tb=short -o addopts=""` (596 passed, 1 skipped, 80.75 s).
- **Résultat / preuves :** 33 lignes de matrice ; aucune ligne sans test existant ; périmètres non couverts marqués `NON COUVERT (bloqué)` ou `accepté`.
- **Commit / PR :** branche `ai/PHASE-DEV-051-test-matrix` (empilée sur PR #57).
- **Risques ou points d'attention :** rapport non signé MAIN-AUDIT ; aucun test de charge ni scan de vulnérabilités.
- **Prochaine action recommandée :** revue humaine du rapport, puis arbitrage MAIN-AUDIT sur les risques résiduels.

### 2026-12-30 — PHASE-DEV-052 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** mapping pur et offline des tickets DEV-034 vers messages ALADDINO LINK `TASK`/`RESULT` : enum `task_kind`, référence source `TASKS.md` conservée, validation stricte des sorties, rejet des diffs unifiés pour `DIFF_JSON`, contenu obligatoire pour `DOCUMENT`, `SELF_REPORT` distinct de `MAIN_LEAD_VERIFIED`, un `RESULT` ne peut jamais déclencher l'exécuteur.
- **Fichiers modifiés :** `src/aladdino/adapters/task_mapping.py` (nouveau), `tests/test_dev052_task_mapping.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev052_task_mapping.py -o addopts="" -q` (12 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (615 passed, 1 skipped, 81.82 s).
- **Résultat / preuves :** enveloppes `TASK`/`RESULT` valides avec hash de payload ; producteur ne peut pas s'auto-vérifier.
- **Commit / PR :** branche `ai/PHASE-DEV-052-task-mapping`.
- **Risques ou points d'attention :** aucun transport n'est implémenté ; le mapping reste une couche contractuelle.
- **Prochaine action recommandée :** CI et revue ; poursuivre PHASE 9 (adaptateurs MAIN-LEAD/1M/2M par rôle avec staging isolé) ou PHASE 11 (tests adverses restants).

### 2026-12-30 — AUDIT-001 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** consolidation du brief produit à partir de la roadmap fondatrice et des décisions/contraintes déjà consignées. Les propositions sont distinguées des faits établis ; aucune décision produit n'est inventée.
- **Fichiers modifiés :** `docs/PRODUCT_BRIEF.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** contrôle documentaire des sections attendues et cohérence des références ; aucune suite applicative exécutée (documentation uniquement).
- **Résultat / preuves :** brief prêt pour revue propriétaire ; AUDIT-001 reste IN_PROGRESS jusqu'à confirmation explicite de la vision, des utilisateurs, des parcours et des priorités.
- **Commit / PR :** branche `ai/AUDIT-001-product-brief-draft` ; PR à créer.
- **Risques ou points d'attention :** la roadmap source est toujours PROPOSITION / NON APPROUVÉE ; aucune fonctionnalité, intégration ou autorisation différée n'est réputée validée.
- **Prochaine action recommandée :** revue propriétaire du brief et correction des décisions ouvertes.

### 2026-12-30 — PHASE-DEV-053 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** bornes contractuelles des enveloppes ALADDINO LINK : taille canonique max 1 MiB, profondeur max 32 niveaux, max 50 000 éléments ; refus explicites `EnvelopeError` (scénario adverse PHASE 11 « Payload trop volumineux/profond »).
- **Fichiers modifiés :** `src/aladdino/protocol/envelope.py`, `tests/test_dev053_envelope_limits.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev053_envelope_limits.py -o addopts="" -q` (7 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (622 passed, 1 skipped, 81.57 s).
- **Résultat / preuves :** enveloppe normale acceptée ; payload profond, trop grand ou trop d'éléments refusé avant tout I/O ; hash et taille canoniques toujours contrôlés.
- **Commit / PR :** branche `ai/PHASE-DEV-053-envelope-limits`.
- **Risques ou points d'attention :** limites contractuelles uniquement ; aucune évaluation de charge réelle.
- **Prochaine action recommandée :** CI et revue ; poursuivre PHASE 11 (chemins abusifs, injections) ou PHASE 9 (adaptateurs par rôle).

### 2026-12-30 — PHASE-DEV-056 — DONE
- **Agent / modèle :** MAIN-LEAD.
- **Résumé :** kill switch local persistant (GLOBAL, ROLE, TASK) avec acteur et motif obligatoires, journal des transitions, persistance après redémarrage et lecture fail-closed si la base est illisible.
- **Fichiers modifiés :** `src/aladdino/governance/kill_switch.py` (nouveau), `tests/test_dev056_kill_switch.py` (nouveau), `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** `python -m pytest tests/test_dev056_kill_switch.py -o addopts="" -q` (15 passed) puis `python -m pytest tests/ --tb=short -o addopts=""` (637 passed, 1 skipped, 81.57 s).
- **Résultat / preuves :** GLOBAL prime sur ROLE/TASK ; un ROLE/TASK bloqué ne masque pas les autres cibles ; état conservé après réouverture.
- **Commit / PR :** branche `ai/PHASE-DEV-056-kill-switch`.
- **Risques ou points d'attention :** composant de gouvernance local, non encore câblé dans l'exécuteur ou l'API.
- **Prochaine action recommandée :** CI et revue ; câbler `is_blocked()` dans `execute_task` et exposer un endpoint read/write protégé.


### 2026-12-30 — PHASE-DEV-057 — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (GPT-6).
- **Résumé :** ajout d'un espace de sélection des délibérations existantes dans l'interface Board : liste actualisable, état/sujet/date et ouverture de la vue détaillée par sélection.
- **Fichiers modifiés :** `src/aladdino/ui/static/index.html`, `src/aladdino/ui/static/app.js`, `src/aladdino/ui/static/styles.css`, `tests/test_dev057_board_deliberation_picker.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** aucune exécution locale ; tests de contrat UI ajoutés ; CI GitHub attendue.
- **Résultat / preuves :** la liste consomme le endpoint existant `GET /api/deliberations` et utilise `textContent` pour les valeurs serveur.
- **Commit / PR :** à créer.
- **Risques ou points d'attention :** ne crée pas de nouvelle délibération ; le flux d'écriture reste protégé par les contrôles d'authentification existants.
- **Prochaine action recommandée :** vérifier les deux contrôles CI puis traiter les parcours locaux Board.



### 2026-12-31 — PHASE-DEV-054 — DONE / PR réconciliée
- **Agent / modèle :** MAIN-LEAD (GPT-6).
- **Résumé :** baux de staging par livrable avec jeton de fencing monotone, reprise après expiration, libération contrôlée, purge et quotas configurables.
- **Fichiers modifiés :** `src/aladdino/storage/staging_lease.py`, `tests/test_dev054_staging_lease.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation :** 17 tests ciblés et 639 passed / 1 skipped rapportés sur la branche initiale ; exécution CI sur la branche réconciliée en cours.
- **Garde-fous :** stockage local uniquement ; aucune activation LINK, I/O réseau, secret ou déploiement.


### 2026-12-31 — PHASE-DEV-055 — DONE / PR réconciliée (empilée après DEV-054)
- **Agent / modèle :** MAIN-LEAD (GPT-6).
- **Résumé :** validateur de schéma déterministe offline, sans dépendance externe, avec compilation stricte et diagnostics localisés.
- **Fichiers modifiés :** `src/aladdino/protocol/schema_validator.py`, `tests/test_dev055_schema_validator.py`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation :** 17 tests ciblés et 639 passed / 1 skipped rapportés sur la branche initiale ; exécution CI sur la branche réconciliée en cours.
- **Garde-fous :** aucun réseau, secret, déploiement ou activation LINK ; sous-ensemble de schéma explicitement limité.


### 2026-12-31 — PHASE-DEV-058 — Durcissement du validateur
- Fermeture du contournement où validate sautait compile_schema pour les dictionnaires ; refus explicite des enums vides et nombres non finis.
- Fichiers : src/aladdino/protocol/schema_validator.py, tests/test_dev055_schema_validator.py, TASKS.md, PROJECT_STATE.md.
- Tests ciblés ajoutés ; CI requise, aucune exécution locale revendiquée.
- Aucun réseau, secret, déploiement ou activation LINK.


### 2026-12-31 — PHASE-DEV-059 — Kill switch effectif sur l'exécution
- Objectif : rendre DEV-056 opérant au point d'entrée d'exécution, plutôt que de laisser le composant isolé.
- Implémentation : OrchestratorEngine partage le stockage SQLite avec KillSwitch ; vérification GLOBAL/TASK avant réservation, filtrage ROLE dans le routage, blocage des tâches à rôle préféré/agent affecté ; audit TASK_BLOCKED_BY_KILL_SWITCH.
- Tests : tests/test_dev059_executor_kill_switch.py (5 scénarios).
- Garde-fous : aucune action réseau, aucun secret, aucun transport LINK ni déploiement.
- Validation : CI requise avant fusion.


### 2026-12-31 — PHASE-DEV-060 — API locale du kill switch — IN_PROGRESS
- **Agent / modèle :** MAIN-LEAD (GPT-6).
- **Résumé :** exposition de l'état et du journal du kill switch, ainsi que des transitions engage/release, via l'API HTTP locale.
- **Fichiers modifiés :** src/aladdino/api/server.py, src/aladdino/governance/access_matrix.py, tests/test_dev060_kill_switch_api.py, TASKS.md, PROJECT_STATE.md, docs/AI_HANDOFF.md.
- **Validation exécutée :** non exécutée localement ; CI requise.
- **Garde-fous :** Action MANAGE_KILL_SWITCH sans attribution aux rôles de nœuds ; actor HUMAIN et confirm=true obligatoires ; motif borné ; audit SQLite.
- **Commit / PR :** branche ai/PHASE-DEV-060-kill-switch-api ; commit à créer.
- **Prochaine action :** CI complète, revue de diff et correction des éventuels échecs.

### 2026-12-31 — PHASE-DEV-061 — Console UI du kill switch — DONE
- **Agent / modèle :** MAIN-LEAD (GPT-6), transmission confirmée ; suite complète exécutée localement sur main @ `85030e2`.
- **Résumé :** DEV-060 et DEV-061 fusionnés via PR #75 (`4f5f652`). La console expose les arrêts actifs, le journal et le formulaire GLOBAL/ROLE/TASK avec confirmation et motif ; l'API reste l'autorité RBAC.
- **Fichiers modifiés :** `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Validation exécutée :** suite complète `tests/` : 693 passed, 1 skipped en 85,01 s ; tests dev060/dev061 : 7 passed.
- **Résultat / preuves :** tous les commits liés au kill switch sont sur main ; `PHASE-DEV-058`, `PHASE-DEV-059`, `PHASE-DEV-061` passés DONE dans `TASKS.md`.
- **Commit / PR :** PR #75 fusionnée par le propriétaire (`4f5f652`) ; modifications de registre non commitées ici (`85030e2` est HEAD, une modification `TASKS.md` en attente).
- **Risques ou points d'attention :** PHASE0-001 (runner/baseline) reste IN_PROGRESS en attente de PR ; MAIN-AUDIT reste DRAFT / NOT_SIGNED ; Phase 1 verrouillée ; DEV-062 à DEV-066 non définis — pas de périmètre inventé.
- **Prochaine action recommandée :** propriétaire valide MAIN-AUDIT / débloque Phase 1, ou définit l'évolution atomique suivante (DEV-062+ ou résolution PHASE0-001).
