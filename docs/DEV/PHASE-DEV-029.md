# PHASE-DEV-029 — Identite de noeuds, matrice d'acces, verification combinee (Phase 3 roadmap)

## Contenu

- `src/aladdino/governance/node_registry.py` :
  - `NodeRole` (enum ferme : HUMAIN, MAIN-LEAD, ORCHESTRATOR, 1M, 2M, MAIN-AUDIT, ANALYST, CHAIR, RED TEAM, FACT-CHECKER, RISK OFFICER).
  - `NodeRecord` (node_id, instance_id, roles, token_hash, certificate_fingerprint, created_at, expires_at, revoked_at).
  - `NodeRegistryStore` (SQLite WAL) : `register` (retourne secret une seule fois, stocke hashe), `get`, `get_by_token_hash`, `revoke` (raison obligatoire), `list_nodes`, `339`.
  - `verify_token(store, token, required_role, now)` : retourne `(ok, reason, record)` avec raisons `MISSING / UNKNOWN / REVOKED / EXPIRED / ROLE_FORBIDDEN / OK`.
- `src/aladdino/governance/access_matrix.py` :
  - `Action` (18 actions) + `Zone` (10 zones : INGEST_RAW, NORMALIZED, ANALYTIC, SNAPSHOT, STAGING_1M, STAGING_2M, STAGING_BOARD, ARTIFACT_STORE, AUDIT_LOG, CANONICAL).
  - `_MATRIX` : role -> set de (action, zone) autorisees. HUMAIN = tout.
  - `check_access(role, action, zone)`.
  - `INCOMPATIBLE_PAIRS` + `check_role_incompatibility(roles)` : ANALYST+CHAIR, ANALYST+RED TEAM, ANALYST+FACT-CHECKER, ANALYST+RISK OFFICER, MAIN-LEAD+ANALYST, MAIN-LEAD+CHAIR, MAIN-LEAD+RED TEAM, ORCHESTRATOR+ANALYST, ORCHESTRATOR+CHAIR, 1M+2M.
- `src/aladdino/governance/identity.py` : `IdentityDecision`, `verify_request` (combine verify_token + check_access, retourne OK / MISSING / UNKNOWN / REVOKED / EXPIRED / ROLE_FORBIDDEN / ACCESS_DENIED).
- `tests/test_dev029_identity.py` : 42 tests.

## Regles

- Secret de token retourne UNE seule fois, stocke en SHA-256 (pas de recuperation possible).
- Revocation irreversible, raison obligatoire.
- Separation stricte : ANALYST ne peut pas WRITE_CANONICAL ni READ_OPINIONS ; ORCHESTRATOR ne peut pas READ_OPINIONS ; 1M ne peut pas WRITE_STAGING_2M.
- Paires de roles incompatibles listees et verifiables (ANALYST+CHAIR, 1M+2M, MAIN-LEAD+ANALYST, ...).
- `verify_request` combine identite + acces en une seule decision.

## Limites

- Pas encore d'endpoint HTTP `/api/nodes` ni d'UI.
- Pas de mTLS ni de verification de certificat (le `certificate_fingerprint` est stocke mais pas verifie).
- Pas d'integration dans le serveur HTTP existant (les routes actuelles ne verifient pas encore le token).
- Pas de rotation de token (seule la revocation est supportee).

## Validation

- ``python -m pytest -q tests`` -> **339 passed**.
