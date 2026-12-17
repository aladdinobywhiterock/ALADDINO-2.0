# PHASE-DEV-033 — Operations reelles (merge / deploy / rollback) dans un sandbox

## Contenu

- `src/aladdino/orchestration/sandbox.py` : `Sandbox` (sous-dossiers `staging/`, `canonical/`, `deploy/`, `deploy_backup/`), `resolve_inside(rel)` refuse tout path hors racine (path traversal).
- `src/aladdino/orchestration/audit_journal.py` : `AuditJournal` (SQLite WAL) — `record(operation_id, outcome, role, go_id, target, detail)`, `list(limit)`, `388()`.
- `src/aladdino/orchestration/operations.py` : 3 operations reelles :
  - `op_merge_staging_to_canonical(args, sandbox, audit)` : copie `staging_path` -> `canonical/<canonical_branch>/`. Refuse path hors sandbox, staging introuvable.
  - `op_deploy_pilot(args, sandbox, audit)` : cherche l'artefact dans `canonical/` (par prefixe sha256 ou par nom), cree un backup horodate dans `deploy_backup/` s'il existe deja une version, copie vers `deploy/<target>`.
  - `op_rollback_deploy(args, sandbox, audit)` : restaure `deploy_backup/<target>.<to_version>` vers `deploy/<target>`.
- `src/aladdino/api/server.py` :
  - `POST /api/orchestrator/execute` execute les 3 operations reelles (au lieu du 202 ACCEPTED) apres garde GO + consommation du nonce. Retourne 200 EXECUTED avec detail + audit_id, ou 400 REJECTED avec error.
  - `GET /api/audit` liste les 200 derniers evenements d'audit.
- `tests/test_dev033_operations.py` : 16 tests (unitaires sandbox/audit/operations + end-to-end HTTP).
- `tests/test_dev025_go_api.py` : 3 assertions mises a jour (202 ACCEPTED -> 400 REJECTED sur staging invalide, puisque l'operation s'execute maintenant reellement).

## Regles

- Sandbox = seul perimetre d'ecriture. Tout `staging_path` ou `target` hors sandbox est refuse avant toute action.
- Le GO est consomme AVANT l'execution ; un GO consomme n'est jamais reutilisable (comportement inchange depuis DEV-024).
- Chaque execution reussie ecrit un evenement dans `audit.db` (operation, role, go_id, target, detail, timestamp).
- Un echec d'operation (path hors sandbox, fichier introuvable) renvoie 400 REJECTED sans ecrire dans le sandbox.
- Les tests DEV-025 sont adaptes : le GO est bien consomme, mais l'operation n'aboutit pas (path invalide), donc 400 + `go_consumed_nonce`.

## Limites

- Sandbox uniquement : aucune ecriture dans le vrai depot Git, aucun `git merge`, aucun `git push`. Les operations "merge" / "deploy" / "rollback" copient des fichiers dans `data/sandbox/`.
- Pas d'annulation d'operation en cours (les copies sont synchrones, atomiques du point de vue appelant).
- Pas de verification de hash du contenu pour `deploy_pilot` (matching par prefixe de nom).
- Pas d'UI pour lancer les operations (endpoints HTTP seulement).

## Validation

- ``python -m pytest -q tests`` -> **388 passed**.
