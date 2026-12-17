# PHASE-DEV-012 — Câblage serveur pour isolation processus

## Problème

DEV-010 et DEV-011 ont rendu les 3 handlers (`echo_analysis`, `sensitive_proposal`, `model_invoke`)
top-level et picklables. Mais `AladdinoControlApp` reste en `isolation="thread"` et
`model_invoke` est enregistré via la factory closure (`create_model_operation_handler`).

## Solution

1. `AladdinoControlApp.__init__(..., isolation="thread")` — paramètre optionnel transmis à `OrchestratorEngine`.
2. En mode `process` : `model_invoke` enregistré avec `model_invoke_handler` (top-level).
3. `_prepare_task_payload(operation_id, payload)` — en mode process + op `model_invoke`,
   injecte `task.payload["model_configs"] = registry.list_configs()` (aucun secret — `secret_env_var` seulement).
4. Endpoint HTTP `create_task` : passe désormais par `_prepare_task_payload`.

## Défaut inchangé

`isolation="thread"` reste le défaut → aucun changement de comportement pour les clients existants.

## Tests

`tests/test_dev012_server_process_wiring.py` — 6 tests.

## Limites

- Seul l'endpoint HTTP générique de création de tâche injecte `model_configs`. Un futur endpoint dédié devra appeler `_prepare_task_payload`.
- Les démos au démarrage restent en thread (echo/sensitive) — non concernées.
