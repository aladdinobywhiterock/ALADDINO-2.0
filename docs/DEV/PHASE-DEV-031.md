# PHASE-DEV-031 — Middleware auth X-Node-Token (Phase 3 roadmap)

## Contenu

- `src/aladdino/api/server.py` :
  - `_require_node_auth(action, zone) -> (authorized, role, mode)` :
    - `LEGACY` si aucun noeud n'est enregistre (compatibilite tests existants) ;
    - `401 AUTH_REQUIRED` si aucun header `X-Node-Token` et au moins un noeud existe ;
    - `403 AUTH_REJECTED` si token invalide / revoque / expire / role insuffisant (raison dans le body) ;
    - `OK` sinon.
  - Applique aux handlers sensibles :
    - `POST /api/opinions` -> `(WRITE_OPINION, STAGING_BOARD)`
    - `POST /api/deliberations/<id>/close` -> `(CLOSE_DELIBERATION, ANALYTIC)`
    - `POST /api/deliberations/<id>/synthesize` -> `(SYNTHESIZE, ANALYTIC)`
    - `POST /api/go` -> `(CREATE_GO, CANONICAL)`
    - `POST /api/orchestrator/execute` -> `(EXECUTE_ALLOWLISTED, CANONICAL)`
  - Les GET (`/api/nodes`, `/api/go`, `/api/deliberations`, ...) restent publics (lecture seule locale).
- `tests/test_dev031_auth_middleware.py` : 15 tests.

## Regles

- **Mode LEGACY** : tant qu'aucun noeud n'est enregistre, le serveur reste ouvert (compat tests DEV-020/025, dev local).
- **Mode STRICT** : des qu'un noeud existe, toutes les routes sensibles exigent `X-Node-Token` et verifient `(action, zone)` via la matrice DEV-029.
- Le token n'est jamais logge ni renvoye (deja hashe en base).
- ANALYST peut ecrire opinion mais pas fermer une deliberation ni synthetiser.
- MAIN-LEAD peut fermer/synthetiser/creer GO mais pas executer l'allowlist.
- ORCHESTRATOR peut executer l'allowlist mais pas ecrire d'opinion.
- Un token revoque renvoie `REVOKED`, un token inconnu `UNKNOWN`, un role insuffisant `ACCESS_DENIED`.

## Limites

- Pas encore de middleware sur les GET (lecture locale consideree non sensible).
- Pas d'UI pour saisir le token (a ajouter : champ header X-Node-Token dans les formulaires Board/GO).
- Pas de mTLS ni de verification de certificat.
- Pas de rate limit par noeud.

## Validation

- ``python -m pytest -q tests`` -> **372 passed**.
