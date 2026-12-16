# Architecture du socle — ALADDINO 2.0 (PHASE-DEV-001)

- **Statut :** socle local initial approuvé pour développement contrôlé (`PHASE-DEV-001`). Les extensions multi-nœuds, transports réseau distants et connecteurs de données externes restent des **PROPOSITIONS** soumises à validation humaine et Phase 0/1.
- **Langage retenu :** **Python 3.12** (`requires-python >= 3.10`), aligné à 100 % avec les composants existants (`ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`) et le runtime installé (`Python 3.12.10`, `pytest 9.1.1`).

## 1. Principes directeurs

1. **Monolithe modulaire local d'abord (pas de distribué fictif) :** tant que les nœuds `PC-A` / `PC-B` / `PC-C` ne sont pas officiellement attribués, le socle s'exécute sur un nœud local unique en processus contrôlé (`127.0.0.1`), sans supposer de topologie multi-machine.
2. **Extensibilité par interfaces :** les rôles (`MAIN-LEAD`, `ORCHESTRATOR`, `1M`, `2M`, analystes) et les fournisseurs de modèles (`Ollama`, `DeepSeek Harness`, `Antigravity`, APIs distantes) passent par des contrats abstraits permettant d'ajouter ultérieurement plusieurs nœuds ou adaptateurs HTTP/ALADDINO LINK.
3. **Séparation stricte en 6 couches :** aucune logique métier ne dépend d'un fournisseur LLM, d'SQLite en direct ou du transport HTTP.
4. **Dépendances minimales :** cœur écrit en bibliothèque standard Python (`sqlite3` WAL, `decimal.Decimal`, `http.server`, `urllib.request`, `dataclasses`, `hashlib`), testable hors ligne avec `pytest`.
5. **Sécurité par défaut :**
   - Aucun secret en code, config exemple ou log (`secret_env_var` uniquement).
   - Aucune exécution de commande shell issue d'une sortie IA.
   - Toute action sensible requiert une validation humaine explicite (`HumanApprovalRecord`).

## 2. Découpage en couches (`src/aladdino/`)

```text
+-----------------------------------------------------------------------+
|  ui/         Interface web statique (HTML/CSS/JS, 8 écrans)           |
+-----------------------------------+-----------------------------------+
                                    | HTTP/JSON (127.0.0.1, CSP stricte)
+-----------------------------------v-----------------------------------+
|  api/        Serveur HTTP local, validation entrées, endpoints REST   |
+-----------------------------------+-----------------------------------+
                                    |
+-----------------------------------v-----------------------------------+
|  orchestration/  MainLeadCoordinator, OrchestratorEngine, MessageBus  |
|                  (routage capacité/coût/latence, séparation 1M/2M)    |
+--------------------+---------------------------------+----------------+
                     |                                 |
+--------------------v----------------+  +-------------v----------------+
|  domain/     Modèles, statuts,      |  |  adapters/   ModelAdapter,   |
|              FSM, dépendances       |  |  Ollama, DeepSeek, Antigrav.,|
|              (zéro dépendance I/O)  |  |  RemoteAPI, SecurityGuard    |
+--------------------+----------------+  +------------------------------+
                     |
+--------------------v--------------------------------------------------+
|  storage/    SQLite WAL, migrations versionnées, reprise après crash  |
+-----------------------------------------------------------------------+
```

## 3. Contrats entre composants (interfaces cibles)

- **`domain` :** entités immuables/typées (`AgentRecord`, `TaskRecord`, `TaskExecution`, `MessageRecord`, `HumanApprovalRecord`), FSM déterministe des transitions (`TODO -> IN_PROGRESS | BLOCKED -> DONE`) et règles d'éligibilité des dépendances.
- **`storage` :** interface `StoreProtocol` implémentée par `SqliteStore` avec migrations versionnées (`schema_migrations`) et journal d'audit append-only (`audit_events`).
- **`adapters` :** interface `ModelAdapter` (`probe_capabilities()`, `invoke(ModelRequest)`, `cancel(request_id)`) + `ModelRegistry` piloté par configuration JSON non sensible.
- **`orchestration` :**
  - `MainLeadCoordinator` : enregistrement d'agents, création de tâches, résolution de dépendances, sélection de l'agent selon capacités, coût (`Decimal`), latence et disponibilité, garantie de séparation `producer != reviewer`.
  - `OrchestratorEngine` : exécution bornée d'opérations typées, gestion des tentatives/erreurs/timeouts, reprise des tâches interrompues au redémarrage, publication des messages corrélés.
- **`api` & `ui` :** exposition lecture/action contrôlée sur `127.0.0.1` avec distinction explicite entre `PROPOSITION`, `EXECUTION` et `VALIDATION` humaine.

## 4. Propositions différées (`PROPOSAL` — non activées)

- Transport inter-nœuds HTTPS/mTLS `ALADDINO LINK` et encodage CBOR : `PROPOSAL` (attend la fin de Phase 0/1 et l'attribution des machines).
- Base PostgreSQL distribuée : `PROPOSAL` future ; SQLite en mode WAL est retenu pour le socle local V1.
- Connecteurs Polymarket, RPC on-chain et Bubblemaps : `PROPOSAL` derrière interfaces dédiées après autorisation explicite.
