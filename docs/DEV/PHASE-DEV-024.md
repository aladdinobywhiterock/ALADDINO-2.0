# PHASE-DEV-024 — GO humain + allowlist ORCHESTRATOR (Phase 10 roadmap)

## Contenu

- `src/aladdino/governance/go_approval.py` :
  - `ManifestCheck` : repo, branche, commit parent, fichiers, action, portee + `manifest_hash` SHA-256.
  - `GoApproval` : decision humaine hors bande, liee a un manifeste exact, avec `approver`, `justification`, `nonce`, `created_at`, `expires_at`.
  - `GoStore` (SQLite WAL) : `create`, `get`, `get_by_nonce`, `consume(nonce, manifest, now)`. Ordre des verifications : existence -> non deja consomme -> non expire -> manifeste identique. Consommation atomique (`UPDATE ... WHERE consumed_at IS NULL`).
- `src/aladdino/governance/allowlist.py` :
  - `OperationId` ferme (6 ops : `echo_analysis`, `sensitive_proposal`, `model_invoke`, `merge_staging_to_canonical`, `deploy_pilot`, `rollback_deploy`).
  - `FORBIDDEN_OPERATION_IDS` (`RUN_SHELL`, `RUN_POWERSHELL`, `EXECUTE_COMMAND`, `MERGE_CANONICAL`, `FORCE_PUSH`, `DROP_DATABASE`, ...).
  - `OperationSpec` + `ArgSpec` (arguments types : str/int/bool/list_str/dict ; `int` refuse `bool`).
  - `is_allowed`, `get_spec`, `validate_args`.
- `tests/test_dev024_go_allowlist.py` : 33 tests.

## Regles

- Un GO est a usage unique : un nonce ne peut etre consomme qu'une seule fois.
- Une erreur de manifeste (mismatch) ne consomme PAS le nonce : le GO reste valide pour le bon manifeste.
- Un GO expire est refuse meme s'il n'a jamais ete consomme.
- Aucune commande libre : toute operation hors allowlist est refusee.
- `bool` n'est pas accepte comme `int` (piege Python).

## Limites

- Pas encore d'endpoint HTTP pour `/api/go` ni de UI.
- Pas de signature cryptographique du GO (juste stockage SQLite + nonce).
- Preconditions declarees mais pas encore evaluees au runtime (audit par operation a faire).

## Validation

- ``python -m pytest -q tests`` -> **283 passed**.
