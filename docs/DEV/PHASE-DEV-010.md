# PHASE-DEV-010 — Handlers top-level pour isolation processus

## Problème

PHASE-DEV-008 a introduit `isolation="process"` (multiprocessing.Process + terminate/kill).
Mais `AladdinoControlApp.__init__` enregistre `echo_analysis` et `sensitive_proposal` comme
closures (`<locals>`) : elles ne sont pas picklables, donc `_run_in_process` les rejette
avec `Handler non picklable (lambda ou closure)`.

## Solution

1. **Extraction** dans `src/aladdino/orchestration/builtin_handlers.py` :
   - `echo_analysis_handler(task, agent) -> dict`
   - `sensitive_proposal_handler(task, agent) -> dict`
   - Toutes deux consultent `current_cancellation_event()` (no-op en process mode —
     ContextVar non propagé à travers spawn ; `terminate()` coupe).
2. **server.py** : remplace les closures par import des fonctions top-level.
3. **Tests** : `tests/test_dev010_process_handlers.py` — 3 tests :
   - `echo_analysis` en `isolation="process"` → DONE
   - `sensitive_proposal` en `isolation="process"` → DONE
   - `AladdinoControlApp` enregistre bien les fonctions top-level (pas de `<locals>`)

## Hors périmètre

- `model_invoke` (closure créée par `create_model_operation_handler(registry)`) : refactor
  plus complexe car `ModelRegistry` n'est pas pickle-safe ; à traiter en DEV-011 si besoin.
- Pas de changement par défaut : `isolation="thread"` reste le mode par défaut.

## Critères d'acceptation

- `python -m pytest -q tests` → 97 passed (94 + 3).
- `echo_analysis` et `sensitive_proposal` exécutables en `isolation="process"`.
- `test_dev007_cooperative_cancel.py` reste vert (handlers toujours appelables en thread).
