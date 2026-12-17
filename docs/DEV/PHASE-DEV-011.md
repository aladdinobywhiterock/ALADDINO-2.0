# PHASE-DEV-011 — model_invoke en isolation processus

## Problème

PHASE-DEV-010 a extrait `echo_analysis` et `sensitive_proposal` en fonctions top-level.
`model_invoke` reste une closure créée par `create_model_operation_handler(registry)` :
non picklable → rejeté en `isolation="process"`.

## Solution

1. **`build_registry_from_configs(configs)`** dans `registry.py` : reconstruit un registry
   frais (adapters par défaut + configs).  Aucun secret sérialisé : les configs ne
   contiennent que `secret_env_var` (nom de variable).  Les valeurs sont résolues dans
   le processus enfant depuis l'environnement hérité par `spawn`.
2. **`model_invoke_handler`** top-level dans `builtin_handlers.py` :
   - lit `task.payload["model_configs"]` (obligatoire, pas de fallback silencieux)
   - appelle `current_cancellation_event()` (None en process mode — attendu)
   - reconstruit le registry, invoque, retourne dict
   - `task.payload["_debug_pid"] = True` ajoute `"pid"` au résultat (test PID)
3. **Tests** `tests/test_dev011_process_model_invoke.py` (5 tests)

## Hors périmètre

- Câblage serveur : `AladdinoControlApp` reste en `isolation="thread"` par défaut,
  `create_model_operation_handler` inchangé pour compat.  Le passage à `isolation="process"`
  au niveau API + injection configs dans le payload sera fait si besoin (DEV-012).
- Pas de wrapper pickle-safe du registry lui-même (adapters contiennent des lambdas
  non picklables) → reconstruction côté enfant.

## Critères d'acceptation

- `python -m pytest -q tests` → **102 passed** (97 + 5).
- PID distinct prouvé par test.
- Timeout + terminate + agent AVAILABLE prouvés.
- Aucun secret dans le payload.
