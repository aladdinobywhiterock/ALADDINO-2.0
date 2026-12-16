# Inventaire des composants logiciels — ALADDINO 2.0 (PHASE-DEV-001)

- **Date :** 2026-12-16
- **Auditeur :** Antigravity IDE (`2.10.0`) — inspection en lecture seule des répertoires locaux autorisés par le propriétaire (`ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`) et du dépôt `ALADDINO-2.0`.
- **Objectif :** identifier sans invention les langages, composants réutilisables et manques avant d'implémenter le socle.

## 1. État du dépôt `ALADDINO-2.0` avant `PHASE-DEV-001`

Sur `main` et `ai/PHASE0-001-baseline-audit`, le dépôt ne contenait aucun code applicatif, aucun manifeste de build (`pyproject.toml`, `package.json`), aucun test produit et aucun schéma JSON. Il s'agissait uniquement d'un dépôt de gouvernance, d'audit Phase 0 et de spécification (`ROADMAP_ALADDINO_2.0.md`, `CHANGELOG_ALADDINO_2.0.md`, `AGENTS.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/`).

## 2. Langage et stack réellement observés dans l'existant local

L'ensemble des briques applicatives présentes dans les répertoires frères repose sur **Python `>=3.10`** (`Python 3.12.10` vérifié sur le poste) avec `pytest` (`9.1.1`) / `unittest` stdlib, complété par quelques scripts PowerShell (`5.1`).

Bibliothèques Python notables déjà installées sur le poste (aucune installation requise pour le cœur stdlib) :
- `pytest 9.1.1`, `fastapi 0.162.0`, `uvicorn 0.54.0`, `pydantic 2.14.1`, `jsonschema 4.26.0`, `httpx 0.28.1`, `ollama 0.6.3`.

## 3. Composants existants réutilisables (par provenance)

| Source locale (lecture seule) | Modules observés | Capacité technique réutilisable | Statut pour ALADDINO 2.0 |
|---|---|---|---|
| `V:\10_PROJECTS\ALADDINO\01_APP` | `pyproject.toml`, `ALADDINO_APP\src\aladdino\v8\risk_engine.py`, `dashboard\dashboard_server.py` | Arithmétique financière stricte en `decimal.Decimal` (`RiskEngine`), serveur HTTP local `127.0.0.1` lecture seule avec CSP stricte et protection anti-DNS-rebinding (`dashboard_server.py`). | Modèles de conception à reprendre dans le package `aladdino` (sans copier les scripts de trading/bots). |
| `V:\10_PROJECTS\ALADDINO\ALINK\01_SOURCES\V4.4` | `orchestrator\engine.py`, `queue_manager.py`, `nonce_store.py`, `transaction_manager.py`, `ticket_validator.py`, `observability\event_logger.py`, `metrics.py`, `daemon_server.py` | File SQLite persistante, atomicité `PREPARE -> os.rename -> LIVE`, anti-rejeu par nonce/expiration, métriques et daemon HTTP `127.0.0.1`. | Référence de conception pour la persistance durable et l'anti-rejeu. |
| `V:\10_PROJECTS\ALADDINO 1.0\01_CANONICAL_SRC\modules\agp` | `control_ledger.py`, `policy_gate.py`, `model_gateway.py`, `v3_gate.py`, `tests\test_agp_core.py`, `test_orch04_adversarial.py` | Ledger de contrôle, circuit breaker, budgets, allowlist modèles/hôtes, DLP pré-egress et garde d'autorisation. | Référence directe pour la gouvernance `PolicyGate`, les budgets et le routage sécurisé des modèles. |
| `V:\10_PROJECTS\ORCHESTRATOR` | `patch_pipeline\patchpipeline\{fsm,gate,apply,taskq,resume,router}.py`, `src\{ollama_bridge,sidecar_security,_redact}.py` | FSM déterministe, SQLite WAL, journal JSONL append-only, masquage de secrets (`_redact.py`), client stdlib Ollama. | Référence directe pour la FSM des tâches, le journal d'audit et la rédaction des secrets. |

> **Précision :** les composants ci-dessus proviennent de dépôts/dossiers frères hétérogènes et figés par leurs propres règles historiques. Plutôt que de coupler `ALADDINO 2.0` à des chemins locaux absolus (`V:\...`), le socle `ALADDINO 2.0` unifie ces concepts dans un package Python propre et autonome sous `src/aladdino/`.

## 4. Composants manquants à construire

| Composant manquant | Rôle cible | Phase prévue |
|---|---|---|
| Structure Python modulaire (`pyproject.toml`, `src/aladdino/`, `tests/`) | Socle testable, découplé et versionné dans `ALADDINO-2.0` | `PHASE-DEV-001` |
| Domaine métier unifié (`Agent`, `Task`, `Execution`, `Message`, `Approval`) + FSM | Contrat central indépendant des fournisseurs | `PHASE-DEV-002` |
| Couche de persistance SQLite WAL + migrations de schéma versionnées | Reprise après redémarrage, historique durable | `PHASE-DEV-002` |
| Coordinateur `MAIN-LEAD` + exécuteur `ORCHESTRATOR` + routage multi-agents | Attribution 1M/2M, dépendances, retries, corrélation | `PHASE-DEV-002` |
| Adaptateurs modèles (`ModelAdapter`, `Ollama`, `DeepSeekHarness`, `Antigravity`, API distante) | Abstraction unifiée, timeouts, annulation, rédaction secrets | `PHASE-DEV-003` |
| API locale sécurisée & Interface utilisateur 8 écrans | Console de pilotage, journalisation et validations humaines | `PHASE-DEV-004` |
| Schémas JSON complets `ALADDINO LINK` + Board 3+ analystes + connecteurs Polymarket/on-chain | Spécification sémantique Phase 1+ et ingestion | Après validation Phase 0/1 |
