# PHASE-DEV-025 — Endpoints HTTP GO + execution ORCHESTRATOR

## Contenu

- `src/aladdino/api/server.py` :
  - `POST /api/go` : cree un GO humain (manifest canonicalise -> SHA-256, approver, expiration, nonce). Renvoie 201 avec `go_id`, `manifest_hash`, `nonce`. Refuse 409 si `go_id` ou `nonce` deja present.
  - `GET /api/go` : liste 200 derniers GO.
  - `GET /api/go/<id>` : detail d'un GO.
  - `POST /api/orchestrator/execute` :
    - valide `operation_id` via allowlist + arguments types (`validate_args`) ;
    - pour les operations marquees `OPS_REQUIRING_GO` (`merge_staging_to_canonical`, `deploy_pilot`, `rollback_deploy`) : exige `go_id` + `manifest` dans le body, calcule le `manifest_hash` canonical, et consomme le nonce atomiquement via `GoStore.consume` ;
    - `echo_analysis` execute et renvoie 200 ; autres ops -> 202 ACCEPTED (side effects hors perimetre DEV-025) ;
    - codes d'erreur explicites : `ALLOWLIST_REJECTED` (400), `GO_MISSING` (400), `GO_REJECTED` (403, avec `NOT_FOUND` / `ALREADY_CONSUMED` / `EXPIRED` / `MANIFEST_MISMATCH`).
- `tests/test_dev025_go_api.py` : 14 tests.

## Regles

- Un `MANIFEST_MISMATCH` ne consomme PAS le nonce : le GO reste rejouable sur le bon manifeste.
- Un `ALREADY_CONSUMED` est definitif (nonce a usage unique).
- Un `expires_at` passe est refuse meme si le nonce n'a jamais ete consomme.
- Les operations hors allowlist (`RUN_SHELL`, `MERGE_CANONICAL`, ...) sont refusees en 400 avant toute autre verification.
- `validate_args` refuse `bool` pour `int` (piege Python).

## Limites

- Les side effects des operations non-test (merge, deploy, rollback) ne sont pas encore executes : 202 ACCEPTED seulement.
- Pas d'UI pour creer/lister les GO.
- Pas de signature cryptographique (juste stockage + nonce).
- Preconditions des `OperationSpec` non evaluees (audit par operation a faire).

## Validation

- ``python -m pytest -q tests`` -> **297 passed**.
