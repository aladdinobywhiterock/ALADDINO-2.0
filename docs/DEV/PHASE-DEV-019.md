# PHASE-DEV-019 — Agregation Board + API deliberations

## Contenu

- `src/aladdino/storage/board_store.py` : `BoardStore` (SQLite WAL) pour deliberations, opinions, challenges, syntheses.
- `src/aladdino/orchestration/board_aggregation.py` : `aggregate_deliberation` deterministe.
- `src/aladdino/api/server.py` : 4 endpoints Board (`POST /api/opinions`, `GET /api/deliberations`, `GET /api/deliberations/<id>`, `POST /api/deliberations/aggregate`).
- `tests/test_dev019_board_api.py` : 9 tests.

## Regles

- Statuts Board : `BOARD_INCOMPLETE` (quorum < 3 ou opinions valides < 3), `BOARD_BLOCKED` (indice >= 0.60), `SYNTHESIS_WITH_RESERVATIONS` (au moins 1 `INSUFFICIENT_DATA`), `SYNTHESIS_VALIDATED` sinon.
- `INSUFFICIENT_DATA` n'est jamais assimile a `NEUTRAL`.

## Validation

- `python -m pytest -q tests` -> **151 passed**.
