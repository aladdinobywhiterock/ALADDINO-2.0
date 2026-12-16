# EXECUTOR_ISOLATION — Décision & limites (PHASE-DEV-007 + DEV-008)

## Contexte

`OrchestratorEngine` exécute les handlers via `ThreadPoolExecutor(max_workers=1)` par défaut,
avec un timeout via `future.result(timeout=...)`.

Un thread Python **ne peut pas être tué**. Si le handler ignore l'événement d'annulation
(`current_cancellation_event()`), il continue jusqu'à sa propre fin.

PHASE-DEV-008 a livré un PoC d'isolation processus **opt-in** (`isolation="process"`)
utilisant `multiprocessing.Process` (API publique), qui permet de tuer un worker bloqué.

## Options

| Option | Coût démarrage | Kill effectif | Handler requis | Statut |
|---|---|---|---|---|
| `ThreadPoolExecutor` + annulation coopérative | ~0 | non | aucun | **défaut** |
| `multiprocessing.Process` | ~200–500 ms (spawn Windows) | oui (`terminate`/`kill`) | top-level picklable | opt-in, PoC |
| `ProcessPoolExecutor` | n/a | n/a | n/a | **rejeté** (accès à `pool._processes`, attribut privé) |
| `subprocess` JSON | ~100 ms + IPC | oui | commande + stdin | écarté (overkill) |

## Décision

1. **Défaut inchangé** : `isolation="thread"` (ThreadPoolExecutor + événement coopératif).
2. **`isolation="process"`** : PoC expérimental, opt-in, non recommandé pour handlers de production.
3. **ProcessPoolExecutor** : rejeté — l'implémentation initiale accédait à `pool._processes`
   (attribut privé, fragile).
4. **Déclencheur de révision** : si un handler non coopératif bloque > 2× `timeout_seconds`.

## Implémentation du PoC (`isolation="process"`)

### API utilisée

- `multiprocessing.get_context("spawn")`
- `ctx.Process(target=_process_worker_q, args=(module_name, func_name, task, agent, queue), daemon=True)`
- `ctx.Queue()` pour le résultat
- Aucun attribut privé

### Validation du handler (avant spawn)

Rejet immédiat (`ExecutionStatus.FAILED` + `TaskStatus.BLOCKED`) si :
- `__name__ == "<lambda>"` (lambda)
- `"<locals>"` dans `__qualname__` (closure)
- `__module__` ou `__name__` manquant
- `getattr(module, func_name)` n'existe pas
- **`getattr(module, func_name) is not handler`** (mismatch d'identité)

### IPC — pas de deadlock

Le parent lit `queue.get(timeout=task.timeout_seconds)` **avant** `proc.join()`.
Drainer le pipe libère le buffer du worker, ce qui lui permet de terminer proprement
même avec un payload volumineux (> buffer pipe, ~64 KB Linux / ~8 KB Windows).
Le `join()` est appelé après réception du résultat (reap propre).

### Terminaison en trois paliers

1. `proc.terminate()`
2. `proc.join(timeout=2.0)`
3. Si toujours vivant : `proc.kill()`, `proc.join(timeout=1.0)`

### Échec de démarrage

Toute exception de `get_context` / `Queue` / `Process` / `start` → `ExecutionStatus.FAILED`.
Le site d'appel (`execute_task`) est aussi enveloppé d'un `try/except` défensif : l'état
terminal est toujours cohérent — `ExecutionStatus.FAILED`, `TaskStatus.BLOCKED` (avec
`max_retries=0`) ou `TODO` (retries restants), `AgentStatus.AVAILABLE`. Aucun résidu
`IN_PROGRESS` / `BUSY`.

## Limites

- **Pas de sandbox OS** : le sous-processus conserve les droits du parent.
- **Pas de propagation de l'événement coopératif** : `current_cancellation_event()` n'est
  pas visible dans le sous-processus (barrière mémoire). C'est `terminate()` qui coupe.
- **Coût spawn** : ~200–500 ms par exécution (pas de pool réutilisable).
- **Handlers `server.py` non picklables** : `echo_analysis` / `sensitive_proposal` sont
  des closures ; les passer en mode `process` exige un refactor en fonctions top-level
  importables.

## Tests

`tests/test_dev008_process_isolation.py` — 7 tests :
- `test_process_isolation_success` — handler top-level, dict
- `test_process_isolation_terminates_uncooperative_handler` — timeout + terminate en < 5s
- `test_process_isolation_rejects_unpicklable_lambda`
- `test_process_isolation_rejects_closure`
- `test_process_isolation_large_payload` — 2 MB, draine IPC sans deadlock
- `test_process_startup_failure_clean_state` — spawn KO → FAILED + task BLOCKED + agent AVAILABLE
- `test_handler_identity_mismatch` — attribut module ≠ handler → FAILED