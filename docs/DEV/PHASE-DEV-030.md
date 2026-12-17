# PHASE-DEV-030 — Endpoints HTTP /api/nodes (identite)

## Contenu

- `src/aladdino/api/server.py` :
  - `POST /api/nodes` : enregistre un noeud (node_id, roles, instance_id, expires_at optionnels). Retourne 201 avec le token EN CLAIR **une seule fois** (stocke hashe cote SQLite). 409 si node_id deja pris ou role inconnu, 400 si champ manquant.
  - `GET /api/nodes` : liste 200 derniers noeuds (sans token).
  - `GET /api/nodes/<id>` : detail (sans token).
  - `POST /api/nodes/<id>/revoke` : revoque un noeud (reason obligatoire). 404 si inconnu ou deja revoque.
  - `POST /api/nodes/verify` : verifie un token + une action + une zone (+ required_role optionnel). 200 si OK, 403 sinon (raison dans le body : `MISSING / UNKNOWN / REVOKED / EXPIRED / ROLE_FORBIDDEN / ACCESS_DENIED`).
- `tests/test_dev030_nodes_api.py` : 18 tests.

## Regles

- Le token n'est jamais relu (stocke hashe SHA-256 dans `nodes.db`).
- La revocation est irreversible et exige une raison.
- `verify` combine identite + acces (matrice DEV-029).
- Aucune route existante n'est modifiee : les endpoints /api/nodes sont purement additifs.

## Limites

- Les routes sensibles existantes (`/api/deliberations`, `/api/go`, `/api/orchestrator/execute`) ne verifient **pas encore** de token : c'est le prochain lot (integration middleware).
- Pas encore d'UI pour /api/nodes.
- Pas de mTLS (le `certificate_fingerprint` n'est pas verifie).

## Validation

- ``python -m pytest -q tests`` -> **357 passed**.
