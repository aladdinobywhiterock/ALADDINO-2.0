# PHASE-DEV-041 — Adaptateur DSH OpenAI-compat (opt-in loopback)

**Statut :** DONE — fusionnée sur `main` par la PR #32 (merge `997e98fabf84443c8321c10c02fe23e15e5492ca`, 2026-12-21 11:04 UTC ; HEAD PR `a93087f`). Identifiant renuméroté DEV-041 après revue ; DEV-037 reste la fiche Console Operations & Audit.
**Branche :** `ai/PHASE-DEV-037-dsh-openai-adapter` (nom historique, branche supprimée après fusion)
**Base :** `main` @ `997e98f` (base de la PR : `d5afd9d`)

## 1. Contexte

Le provider `deepseek_harness` (DEV-003) suppose un endpoint `/v1/tasks/invoke`
qui n'existe pas sur le serveur DSH local (`127.0.0.1:18899`, plugin `our-free-model`).
DSH expose en revanche une API **OpenAI-compatible** :
- `GET  /v1/models` (Bearer requis)
- `POST /v1/chat/completions` (Bearer requis)
- `GET  /health` (sans auth, 200)

Le token attendu est la clé `forwardKey` de la configuration locale du plugin
`our-free-model` (hors dépôt ; exportée en `DSH_LOCAL_API_TOKEN`). Aucun provider
ALADDINO n'acceptait un endpoint loopback en `remote_api` (politique SSRF
`allow_loopback=False`).

## 2. Changements

### `src/aladdino/adapters/providers.py`
`RemoteApiAdapter.probe_capabilities` et `RemoteApiAdapter.invoke` honorent
`config["allow_loopback"]` avec opt-in **strict** : `config.get("allow_loopback") is True`
(les valeurs `False`, `"false"`, `"true"`, `1` ou l'absence du champ n'autorisent pas le
loopback). Defaut `False` inchange : politique SSRF (PR-004) intacte pour toute config
non annotee.

### `config/aladdino.example.json`
- `local-deepseek-harness` : `enabled=false` (protocole `/v1/tasks/invoke`
  inexistant sur DSH, conserve pour un futur DSH conforme).
- Nouvelle entree `local-dsh-openai` :
  - `provider=remote_api`
  - `endpoint=http://127.0.0.1:18899/v1/chat/completions`
  - `model_name=deepseek-v4.1-flash-free`
  - `secret_env_var=DSH_LOCAL_API_TOKEN`
  - `allow_loopback=true`
  - `capabilities=["review","analysis","synthesis"]`

## 3. Comportement

- DSH joignable via `/v1/chat/completions` avec `Authorization: Bearer <forwardKey>`.
- ALADDINO : `GET /api/models` -> `local-dsh-openai available=True detail=configured`.
- Invocation : tache `operation_id=model_invoke` avec
  `payload.model_id="local-dsh-openai"` -> `RemoteApiAdapter.invoke` ->
  `/v1/chat/completions` -> `ModelResponse`.
- Modele retenu : `deepseek-v4.1-flash-free` (parmi les 37 exposes, premier match
  `^deepseek` dans `/v1/models`).

## 4. Validation

- Suite ciblee : `python -m pytest tests/test_dev041_allow_loopback_strict.py
  tests/test_model_adapters.py tests/test_pr004_post_ci_ssrf.py
  tests/test_pr004_ssrf_and_api_security.py --tb=short -o addopts=""`
  -> **54 passed** (12 nouveaux tests `allow_loopback` : `true` autorise ;
  `false`, `"false"`, `"true"`, `1`, absence -> refuses).
- Suite complete locale : **490 passed** (execution du 2026-12-21, Windows /
  Python 3.12.10 / pytest 9.1.1) ; re-executee sur `main` fusionnee
  (`997e98f`) : **490 passed** en 96,77 s.
- `/api/models` -> `local-dsh-openai => available=True detail=configured`.
- Aucune regression SSRF : `allow_loopback=False` par defaut, seules les configs
  opt-in (ex. `local-dsh-openai`) passent en loopback.

## 5. Limites

- `DSH_LOCAL_API_TOKEN` doit etre exporte au lancement du serveur ALADDINO
  (persiste User scope, non lu automatiquement par `Start-Process`).
- `deepseek_harness` (DEV-003) reste un placeholder `/v1/tasks/invoke` : un DSH
  conforme devra etre fourni avant reactivation, ou le provider sera supprime.
- Un seul modele DSH est mappe (`deepseek-v4.1-flash-free`) ; les 36 autres
  necessiteraient une entree `models[]` par variante.
- `allow_loopback=true` est un opt-in local strict (`True` litteral uniquement)
  a ne jamais activer pour un endpoint distant ; toute autre valeur est refusee.
- Pas de test de bout en bout `POST /api/tasks/<id>/run` sur DSH (depend d'un
  DSH up + token live) : verifie manuellement via `/api/models` + appel HTTP
  direct a DSH `/v1/chat/completions`.

## 6. Rapport final

- **Fichiers :** `src/aladdino/adapters/providers.py`, `config/aladdino.example.json`,
  `tests/test_dev041_allow_loopback_strict.py`, `docs/DEV/PHASE-DEV-041.md`,
  `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Tests :** 54 passed (cibles) ; 490 passed (suite complete locale, dont une
  execution sur `main` fusionnee).
- **Working tree :** propre apres commit.
- **Fusion :** PR #32 fusionnee sur `main` le 2026-12-21 11:04 UTC (merge
  `997e98f`) ; aucune fusion effectuee par l'agent ; aucun deploiement, aucun
  port reseau nouveau.