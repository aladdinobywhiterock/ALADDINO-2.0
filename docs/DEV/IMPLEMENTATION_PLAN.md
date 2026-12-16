# Plan d'implémentation — ALADDINO 2.0

Ce plan ordonne les lots séquentiels de développement contrôlé, chacun livré sur une branche et une PR dédiée sans fusion automatique.

| Lot | Branche dédiée | Périmètre principal | Dépendances | Critère de validation |
|---|---|---|---|---|
| **PHASE-DEV-001** | `ai/PHASE-DEV-001-foundation` | Inventaire réutilisable, architecture, config non sensible, squelette `src/aladdino/`, documentation de dev et smoke tests | `ai/PHASE0-001-baseline-audit` | `pytest` passe, arborescence modulaire créée, handoff mis à jour |
| **PHASE-DEV-002** | `ai/PHASE-DEV-002-orchestration-engine` | Domaine métier, FSM, migrations SQLite WAL, `MainLeadCoordinator`, `OrchestratorEngine`, bus corrélé, exemple local | `PHASE-DEV-001` | Tests unitaires transitions, dépendances, routage, retries, reprises |
| **PHASE-DEV-003** | `ai/PHASE-DEV-003-model-adapters` | `ModelAdapter`, `ModelRegistry`, adaptateurs Ollama, DeepSeek Harness, Antigravity, API distante, `SecurityGuard` | `PHASE-DEV-001`, `PHASE-DEV-002` | Tests avec fournisseurs simulés (sans charge PC), rédaction secrets, timeouts/annulation |
| **PHASE-DEV-004** | `ai/PHASE-DEV-004-web-ui` | API HTTP `127.0.0.1`, 8 écrans UI, données de démo marquées, confirmations humaines et audit | `PHASE-DEV-002`, `PHASE-DEV-003` | Tests API/UI de bout en bout sur port éphémère, CSP et parcours complets |

## Garde-fous transverses

- Aucune modification directe de `main` ; aucune fusion automatique des PR.
- Aucune installation de paquets système ni exécution de benchmark lourd sans autorisation.
- Les décisions d'infrastructure multi-PC (`PC-A`/`PC-B`/`PC-C`) et de gouvernance Phase 0 restent sous autorité humaine.
