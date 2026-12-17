# PHASE-DEV-020 — Board aveugle + Chair + endpoints

## Contenu

- `src/aladdino/orchestration/board_runtime.py` : phases (`OPEN`, `COLLECTING`, `CLOSED`, `AGGREGATED`), `is_blind_phase`, `visible_opinions_for`, `can_submit_opinion`, `assert_submit_allowed`.
- `src/aladdino/orchestration/chair.py` : `build_synthesis` (distribution, desaccord, preuves convergentes/divergentes, incertitudes, challenges ouverts, fact-check, risk review, conditions d'invalidation, note de calibration, dissent record, `not_concluded`).
- `src/aladdino/storage/board_store.py` : `get_deliberation_status`, `update_deliberation_status`.
- `src/aladdino/api/server.py` :
  - `GET /api/deliberations/<id>/for-analyst/<analyst_id>` (vue aveugle : seulement ses opinions tant que phase ouverte).
  - `POST /api/deliberations/<id>/close` (ferme la phase aveugle, toutes les opinions deviennent visibles).
  - `POST /api/deliberations/<id>/synthesize` (Chair, passe la phase a `AGGREGATED`).
  - `POST /api/opinions` refuse 400 si la deliberation est `CLOSED` ou `AGGREGATED`.
- `tests/test_dev020_blind_chair.py` : 16 tests.

## Regles

- Isolation aveugle = runtime (pas une declaration).
- Chair ne modifie jamais les opinions sources ; il les reference par ID.
- Une `FactCheck` `REFUTED` degrade en `SYNTHESIS_WITH_RESERVATIONS`.
- `INSUFFICIENT_DATA` n'est jamais assimile a `NEUTRAL`.

## Validation

- `python -m pytest -q tests` -> **167 passed**.
