# Interfaces du moteur d'orchestration — ALADDINO 2.0 (PHASE-DEV-002)

## 1. Domaine (`aladdino.domain`)

- **Rôles (`AgentRole`) :** `MAIN_LEAD`, `ORCHESTRATOR`, `1M`, `2M`, `ANALYST`, `CHAIR`, `RED_TEAM`, `FACT_CHECKER`, `RISK_OFFICER`.
- **États agent (`AgentStatus`) :** `AVAILABLE`, `BUSY`, `UNAVAILABLE`, `ERROR`.
- **États tâche (`TaskStatus`) :** `TODO`, `IN_PROGRESS`, `BLOCKED`, `DONE`.
  - Transitions autorisées (`validate_task_transition`) :
    - `TODO -> IN_PROGRESS | BLOCKED`
    - `IN_PROGRESS -> DONE | BLOCKED | TODO`
    - `BLOCKED -> TODO | IN_PROGRESS`
    - `DONE -> {}` (état terminal)
- **Dépendances :** `validate_no_dependency_cycle` rejette les auto-dépendances et cycles transitifs ; `dependencies_satisfied` exige que toutes les dépendances soient à `DONE`.

## 2. Stockage durable (`aladdino.storage`)

- `apply_migrations(conn)` : active `PRAGMA journal_mode=WAL`, `PRAGMA foreign_keys=ON` et applique les migrations versionnées dans `schema_migrations`.
- `SqliteStore(db_path)` : persiste `agents`, `tasks`, `task_dependencies`, `task_executions`, `messages`, `approvals`, `audit_events`, `model_configs`.

## 3. Coordination & Exécution (`aladdino.orchestration`)

- **`MainLeadCoordinator` :**
  - `register_agent(...)` / `set_agent_status(...)`
  - `create_task(...)` (priorités, dépendances, `requires_human_approval`)
  - `select_agent_for_task(task)` : filtre par disponibilité, rôle, capacités, séparation `producer_agent_id != assigned_agent_id` (séparation `1M`/`2M`), puis trie par coût (`Decimal`), latence (`avg_latency_ms`) et localité.
  - `assign_task(task_id, agent_id=None)`
  - `decide_approval(approval_id, approved=..., decided_by=...)`
- **`OrchestratorEngine` :**
  - `register_operation(operation_id, handler)` : allowlist fermée ; toute opération non enregistrée lève `DisallowedOperationError`.
  - `execute_task(task_id)` : exécute avec timeout, historise dans `task_executions`, gère `max_retries`, débloque automatiquement les tâches dépendantes après `DONE`.
  - `run_next()` : sélectionne la tâche `TODO` la plus prioritaire.
  - `recover_interrupted_tasks()` : remet en état sain les tâches restées `IN_PROGRESS` après redémarrage.
- **`MessageBus` :**
  - `send(..., correlation_id=..., timeout_seconds=...)`
  - `expire_timed_out_messages(...)`
