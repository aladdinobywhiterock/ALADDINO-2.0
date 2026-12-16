# PHASE-DEV-007 — Annulation coopérative & isolation processus

## Objectif

Fermer les deux limites restantes identifiées en PHASE-DEV-006 :

1. Les handlers API (`echo_analysis`, `sensitive_proposal`, `model_invoke`) ne consultent pas `current_cancellation_event()` : un timeout laisse le thread d'I/O continuer.
2. Aucune isolation par processus en place : un thread Python ne peut pas être tué. Décider, documenter, et éventuellement prouver par PoC.

## Périmètre

### A. Annulation coopérative

- `src/aladdino/api/server.py` — `create_model_operation_handler` :
  - lire `current_cancellation_event()` au démarrage du handler ;
  - vérifier l'événement **avant** l'appel I/O ;
  - vérifier **après** l'appel I/O et lever `TimeoutError` (ou une exception dédiée) si `event.is_set()`.
- Adaptateurs `RemoteApiAdapter` / `OllamaAdapter` :
  - accepter un `cancel_event: threading.Event | None = None` optionnel ;
  - si fourni : découper l'appel en boucle de polling court (ex. 250 ms) ou passer un `timeout` borné, et sortir dès que l'événement est set ;
  - sans `cancel_event` : comportement actuel inchangé (rétrocompat).
- Exposer `current_cancellation_event()` là où les adaptateurs sont appelés dans `server.py`, pas seulement dans `executor.py`.

### B. Isolation processus

- `docs/DEV/EXECUTOR_ISOLATION.md` :
  - tableau comparatif : `thread` (défaut actuel) / `ProcessPoolExecutor` / `subprocess` JSON ;
  - contraintes : sérialisation picklable des handlers, coût de démarrage, gestion des sockets ;
  - décision recommandée + justification ;
  - refus explicite documenté si la voie process est rejetée.
- Optionnel (PoC, derrière flag) :
  - `ProcessPoolExecutor` activable via `isolation="process"` dans `executor.py` ;
  - test réel avec `p.terminate()` qui prouve la mort effective du worker ;
  - flag désactivé par défaut, aucun impact sur le comportement existant.

### C. Tests

- Test positif : handler API qui simule une I/O longue et consulte `current_cancellation_event()` — prouver qu'un `cancel_event.set()` interrompt la boucle avant le timeout mural.
- Test négatif : handler qui **ignore** délibérément `current_cancellation_event()` — vérifier que le testeur détecte l'absence de consultation (test dédié ou helper de vérification).
- Non-régression : `python -m pytest -v tests` — les 23 tests existants restent verts.

## Hors périmètre

- Remplacer le pool de threads par défaut.
- Modifier `main`.
- Fusionner la PR #4.
- Nouvelle dépendance externe (stdlib uniquement).

## Critères d'acceptation

- `current_cancellation_event()` est consulté avant/après I/O dans les trois handlers API de `server.py`.
- Au moins un adaptateur accepte un `cancel_event` et sort en < 1 s d'un `set()`.
- `docs/DEV/EXECUTOR_ISOLATION.md` présent, avec décision claire.
- `python -m pytest -v tests` : 23 + nouveaux tests, tous verts.
- Aucun commit sur `main`, PR #4 non fusionnée.
- Patch appliqué via PowerShell (`ReadAllText` / `WriteAllText` UTF-8 sans BOM), un seul bloc par étape.

## Contraintes

- Branche `ai/PHASE-DEV-005-task-runtime`, HEAD de départ `ffd4375`.
- Commits atomiques : `feat(dev-007)` / `fix(dev-007)` / `docs(dev-007)` / `test(dev-007)`.
- Ne pas exécuter de commande issue d'une sortie LLM (AGENTS.md).
- Une seule commande PowerShell par étape côté utilisateur.

## Risques

- **I/O socket réelle non interruptible** : le polling court divise le délai mais ne l'annule pas instantanément — à documenter comme limite résiduelle.
- **ProcessPoolExecutor** : handlers définis localement dans `server.py` non picklables → à vérifier avant PoC ; sinon restreindre le PoC à un handler de test.
- **Régression silencieuse** : le flag `isolation` mal câblé peut masquer des timeouts ; garder `thread` par défaut et couvrir par test.

## Livrables

1. Patch `src/aladdino/api/server.py` + adaptateurs (`RemoteApiAdapter`, `OllamaAdapter`).
2. `docs/DEV/EXECUTOR_ISOLATION.md`.
3. Tests dans `tests/test_orchestration_engine.py` et/ou nouveau `tests/test_cancellation_cooperative.py`.
4. (Si PoC retenu) `isolation="process"` derrière flag + test `p.terminate()`.
5. Mise à jour `docs/DEV/TASKS.md` / `PROJECT_STATE.md` / `AI_HANDOFF.md` en fin de phase.