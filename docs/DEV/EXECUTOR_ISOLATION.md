# EXECUTOR_ISOLATION — Décision & limites (PHASE-DEV-007)

## Contexte

`OrchestratorEngine` exécute les handlers dans un `ThreadPoolExecutor(max_workers=1)`
et applique un timeout via `future.result(timeout=task.timeout_seconds)`.
Au timeout :

1. `cancel_event.set()` (annulation coopérative),
2. `future.cancel()`,
3. `pool.shutdown(wait=False)`.

Un thread Python **ne peut pas être tué**. Si le handler ignore l'événement
d'annulation (ex. `urllib.request.urlopen` bloqué), il continue jusqu'à sa
propre fin de socket. C'est la limite structurelle du modèle « thread ».

## Options évaluées

| Option | Coût démarrage | Kill effectif | Sérialisation handler | Verdict |
|---|---|---|---|---|
| `ThreadPoolExecutor` (actuel) | ~0 | non | aucune (closure Python libre) | **défaut** |
| `ProcessPoolExecutor` | ~100–500 ms / worker | oui (`Process.terminate()`) | handlers picklables obligatoires | PoC derrière flag |
| `subprocess` JSON (worker externe) | ~100 ms + IPC | oui | commande + stdin JSON | overkill ici |
| Refus explicite | 0 | n/a | n/a | **retenu si PoC non concluant** |

## Décision (PHASE-DEV-007)

1. **Défaut inchangé** : `ThreadPoolExecutor` + annulation coopérative.
2. **Annulation coopérative étendue** à tous les handlers enregistrés dans
   `server.py` (`echo_analysis`, `sensitive_proposal`) et à `model_invoke` via
   `ModelRegistry.invoke(..., external_cancel_event=...)`.
3. **Isolation processus** : implémentable plus tard via un flag
   `isolation="process"` sur `OrchestratorEngine`. **Non livré** dans cette phase
   car :
   - les handlers actuels sont des closures (non picklables) → refactor
     obligatoire pour un gain limité (les handlers actuels ne font aucune I/O
     réseau en dehors des adaptateurs, qui gèrent déjà leur propre timeout) ;
   - `ProcessPoolExecutor` n'est réellement utile que pour un handler qui
     contourne l'événement coopératif **et** dont on veut le tuer ;
   - un `subprocess` JSON worker serait nécessaire pour les adaptateurs HTTP
     (le socket dans le process fils doit être fermé par le fils lui-même).
4. **Déclencheur de révision** : si un handler enregistré (via
   `engine.register_operation`) peut bloquer > 2× `timeout_seconds` en ignorant
   `current_cancellation_event()`, ouvrir une phase dédiée pour le PoC
   `ProcessPoolExecutor` ou `subprocess`.

## Limites résiduelles documentées

- **Thread non tuable** : un handler non coopératif survit au timeout, mais
  l'agent est quarantaine (`AgentStatus.ERROR`) et la tâche est `BLOCKED`.
  Aucun nouvel appel n'est routé sur l'agent (test
  `test_timed_out_non_cooperative_handler_quarantines_agent`).
- **I/O socket** : `urllib` ne consulte pas l'événement coopératif en cours de
  connexion. Il faut attendre le `socket` timeout ou la fin du `read()`.
  Atténuation : les adaptateurs HTTP découpent par `timeout_seconds` court.
- **Coût process** : un `ProcessPoolExecutor` par tâche coûte ~200 ms
  (spawn Windows), incompatible avec les tâches < 1 s fréquentes dans ALADDINO.

## Références

- `src/aladdino/orchestration/executor.py` — `current_cancellation_event()`,
  gestion `TimeoutError` (commit `5c2d361`), quarantaine agent (`79049c7`).
- `src/aladdino/adapters/registry.py` — `external_cancel_event` (ce commit).
- `src/aladdino/adapters/base.py` — `AdapterCancelledError`.
- Tests : `tests/test_orchestration_engine.py` (timeout coopératif / non coopératif),
  `tests/test_dev007_cooperative_cancel.py` (ce commit).
## PoC livré — PHASE-DEV-008 (`isolation="process"`)

- Option `isolation` sur `OrchestratorEngine` : `"thread"` (défaut, comportement inchangé) ou `"process"`.
- En mode `process` :
  - `ProcessPoolExecutor(max_workers=1)` + worker top-level `_process_worker` (importe `module.handler` par nom).
  - Handler requis : **top-level picklable**. Lambdas, closures et bound methods renvoient `ExecutionStatus.FAILED` avec un message explicite (pas de tentative de sérialisation).
  - Sur timeout : `proc.terminate()` de chaque worker (via `pool._processes`), `future.cancel()`, `pool.shutdown(wait=False)`. La main est rendue en ~1–2 s côté Windows même si le handler dort 30 s.
  - L'événement coopératif `current_cancellation_event()` n'est **pas** propagé au sous-processus (barrière mémoire par conception) ; c'est `terminate()` qui coupe.
- Limites du PoC :
  - Les handlers actuels de `server.py` sont des **closures** → inutilisables en mode `process` sans refactor en fonctions top-level picklables.
  - Pas de pool réutilisable : chaque exécution crée un pool (coût spawn Windows ~100–500 ms).
  - Le sous-processus tourne dans le même interpréteur Python (pas de sandbox OS) : il voit les mêmes variables d'environnement et le même disque.
- Défaut (`thread`) : inchangé — `ThreadPoolExecutor` + annulation coopérative + agent `ERROR` + tâche `BLOCKED` sur timeout.
- Tests : `tests/test_dev008_process_isolation.py` (3 tests : succès, terminaison effective, refus lambda).
## Durcissement du PoC — mise à jour (post-revue)

- **API publique uniquement** : `multiprocessing.Process` + `mp.Queue` via `mp.get_context("spawn")`. Plus de `ProcessPoolExecutor` ni d'accès à `pool._processes` (attribut privé).
- **Détection picklable renforcée** : rejet en amont si `__name__ == "<lambda>"` ou `"<locals>"` dans `__qualname__` ; vérification supplémentaire que le handler est `getattr`-able sur son module importé. Message d'erreur explicite → `ExecutionStatus.FAILED`, `TaskStatus.BLOCKED`.
- **Terminaison en 3 paliers** : `proc.terminate()` → `join(2.0)` → `proc.kill()` si toujours vivant → `join(1.0)`.
- **Délai** : test resserré à `elapsed < 5.0s` (avec spawn ~200–500 ms + timeout 0.3 s + terminate ~100 ms, largement en dessous en pratique).
- **Statut recommandation** : PoC expérimental. `isolation="process"` reste désactivé par défaut ; ne pas activer en production sans refactor des handlers en fonctions top-level picklables.