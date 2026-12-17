# PHASE-DEV-014 — Observabilité des exécutions

## Objectif

Exposer les exécutions de tâches via `GET /api/executions` (filtres `task_id`,
`agent_id`, `limit`), et ajouter `SqliteStore.list_executions(...)`.

## Changements

1. `sqlite_store.py` : `list_executions(*, task_id=None, agent_id=None, limit=100)` —
   SELECT récents (tri `started_at DESC`), filtres optionnels, `limit` borné.
2. `server.py` : route `GET /api/executions?task_id=&agent_id=&limit=` → JSON
   `{"executions": [...]}` via `_serialize` (Decimal/Enum/enum/dataclass).

## Tests

`tests/test_dev014_executions_api.py` — 4 tests store (rows, filtre task, filtre agent, limit).

## Limites

- `limit` plafonné à 500.
- Pas de pagination par curseur — suffisant pour le volume local actuel.
- Endpoint HTTP : si le routeur actuel n'a pas de helper `_send_json` nommé tel quel,
  adapter le nom local lors de l'intégration.
