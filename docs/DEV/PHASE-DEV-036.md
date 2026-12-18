# PHASE-DEV-036 — Routage effectif des tickets selon owner 1M/2M

**Statut :** DONE
**Branche :** `ai/PHASE-DEV-036-role-routing`
**Base :** `main` @ `b81d7ef0ed683630ed8d99d580df1af7b2187610`

## 1. Resume

Le routage effectif par owner est implemente : `Ticket.owner` est transmis comme
`preferred_role` par le dispatcher, valide et applique cote serveur, sans fallback
silencieux, avec reservation atomique. L'agent et le role effectivement assignes sont
persistes (`tasks.assigned_role`) et exposes via `/api/tasks` et `DispatchResult`.

## 2. Changements (code)

- `src/aladdino/adapters/ticket_dispatcher.py` : `dispatch()` transmet
  `preferred_role: ticket.owner` (1M/2M). `DispatchResult` expose `assigned_agent_id`
  et `assigned_role`. `poll()` les lit depuis la tache.
- `src/aladdino/api/server.py` :
  - POST `/api/tasks` refuse tout `assigned_agent_id`, `agent_id` ou `producer_agent_id`
    fourni par le client (400 `AGENT_ID_REJECTED`).
  - `preferred_role` est deja valide par `AgentRole(...)` (400 si invalide).
  - `NoEligibleAgentError` (exception du coordinateur) est mappee en 409
    `ROLE_UNAVAILABLE` (au lieu d'un 409 generique).
- `src/aladdino/storage/sqlite_store.py` :
  - Nouvelle methode `reserve_agent_for_task(task_id, *, role, producer_agent_id,
    required_capabilities)` : filtre (role, exclusion producteur, capabilities),
    trie (cost, latency, local-first, agent_id), puis reserve **atomiquement**
    task TODO->IN_PROGRESS + agent AVAILABLE->BUSY dans la meme transaction.
  - Migration v3 : colonne `tasks.assigned_role`.
  - `create_task` / `update_task` / `_row_to_task` propagent `assigned_role`.
- `src/aladdino/orchestration/coordinator.py` :
  - `assign_task` ecrit aussi `assigned_role`.
  - Nouvelle methode `select_and_reserve_task(task_id)` utilisee par l'executeur
    quand la tache n'a pas d'agent assigne : selection + reservation atomique.
- `src/aladdino/orchestration/executor.py` : `execute_task` appelle
  `select_and_reserve_task` pour une tache non assignee ; sinon conserve la
  reservation atomique `try_reserve_task`.
- `src/aladdino/domain/models.py` : `TaskRecord.assigned_role: AgentRole | None`.
- `src/aladdino/storage/migrations.py` : `_migrate_v3` (colonne `assigned_role`).

## 3. Comportement de routage

- `owner=1M` -> agent de role `1M` uniquement (jamais `2M`).
- `owner=2M` -> agent de role `2M` uniquement (jamais `1M`).
- Role absent ou occupe : `NoEligibleAgentError` -> HTTP 409 `ROLE_UNAVAILABLE`.
  **Aucun fallback** vers l'autre role ni vers le "premier agent libre".
- Plusieurs agents du meme role : selection deterministe
  `(cost_per_1k_tokens, avg_latency_ms, local, agent_id)` + reservation atomique :
  deux taches concurrentes ne reservent pas le meme agent.
- Client ne peut pas fournir d'`agent_id` : refus 400 `AGENT_ID_REJECTED`.
- Separation producteur/reviewer : `producer_agent_id` exclu de la selection.
- Sans `preferred_role` explicite (compat DEV-034, appels legacy), le comportement
  reste celui d'avant : selection sur (capabilities, producer, statut).

## 4. Tests

`tests/test_dev036_role_routing.py` — 17 tests :

- `test_dispatch_sends_owner_as_preferred_role` — owner -> preferred_role transmis.
- `test_owner_1m_routes_to_1m_agent_app` — owner 1M -> agent 1M.
- `test_owner_2m_routes_to_2m_agent_app` — owner 2M -> agent 2M.
- `test_missing_role_agent_raises_no_eligible` — role absent -> NoEligibleAgentError.
- `test_missing_role_http_returns_409_role_unavailable` — HTTP 409 ROLE_UNAVAILABLE.
- `test_busy_role_raises_no_eligible` — role BUSY -> NoEligibleAgentError.
- `test_multiple_1m_agents_deterministic` — 2 agents 1M -> selection stable.
- `test_multiple_agents_reservation_is_atomic` — 2 reservations -> 2 agents distincts.
- `test_concurrent_dispatch_no_double_reservation` — 3 threads -> 1 seule execution.
- `test_unknown_preferred_role_rejected` — role inconnu -> 400.
- `test_client_cannot_force_agent_id` — `assigned_agent_id` client -> 400.
- `test_client_cannot_supply_agent_id_field` — `agent_id` client -> 400.
- `test_producer_excluded_from_role_selection` — producteur exclu.
- `test_api_tasks_exposes_assigned_agent_and_role` — `/api/tasks` expose les deux.
- `test_task_without_role_still_routes` — non-regression sans preferred_role.
- `test_no_secret_leaked_in_audit` — pas de secret dans les journaux.
- `test_dispatcher_poll_exposes_agent_and_role` — poll expose agent+role.

`tests/test_persistence_migrations.py` : `[1, 2]` -> `[1, 2, 3]` (migration v3).

## 5. Validation

- Suite ciblee : `python -m pytest tests/test_dev036_role_routing.py --tb=short -o addopts=""` -> **17 passed**.
- Suite complete : `python -m pytest tests --tb=short -o addopts=""` -> **421 passed** (404 + 17).
- Aucune regression : les 404 tests existants passent toujours.

## 6. Limites

- `assigned_role` est une colonne `tasks` nouvelle (migration v3) : bases existantes
  migrent automatiquement (ALTER TABLE ADD COLUMN), valeur NULL pour taches historiques.
- Pas de file d'attente : quand le role est indisponible, le dispatch echoue (409),
  il ne reste pas en attente. Le retry/enqueue reste hors perimetre.
- mTLS, HELLO/CAPABILITIES, transport inter-noeuds et cycle complet de tickets
  DISTANTS restent hors perimetre (Q-03/Q-05).
- Le client peut fournir un `preferred_role` valide, mais ne peut pas fournir
  d'`agent_id`. C'est une contrainte, pas une identite : le serveur decide de l'agent.
- Isolation processus : selection + reservation faites dans le processus parent
  (RLock intra-processus). Un second processus ouvrant la meme base beneficierait
  de la meme contrainte SQLite atomique (WAL) mais pas du RLock.

## 7. Rapport final

- **Commits :** voir `git log --oneline main..HEAD` sur `ai/PHASE-DEV-036-role-routing`.
- **Fichiers touches :** `src/aladdino/{adapters/ticket_dispatcher.py,
  api/server.py, orchestration/coordinator.py, orchestration/executor.py,
  domain/models.py, storage/sqlite_store.py, storage/migrations.py}`,
  `tests/test_dev036_role_routing.py`, `tests/test_persistence_migrations.py`,
  `docs/DEV/PHASE-DEV-036.md`, `TASKS.md`, `PROJECT_STATE.md`,
  `docs/AI_HANDOFF.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`.
- **Tests :** 17 cibles + 421 complets, 0 echec.
- **Working tree :** propre apres commit.
- **Aucune fusion main, aucun deploiement, aucun port reseau.**