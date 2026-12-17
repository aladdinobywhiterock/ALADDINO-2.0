# ACCEPTANCE_CRITERIA — Phase 0

> Etat au 2026-12-17 (HEAD `9e34064`, 404 tests).

## Documents produits

- [x] `ENVIRONMENT_INVENTORY.md`
- [x] `REPOSITORY_AUDIT.md`
- [x] `WORKLOADS.json`
- [x] `METRICS_BASELINE.csv`
- [x] `THREAT_MODEL.md`
- [x] `DATA_INVENTORY.md`
- [x] `NETWORK_MAP.md`
- [x] `DECISIONS.md`
- [x] `OPEN_QUESTIONS.md`
- [x] `ACCEPTANCE_CRITERIA.md`
- [x] `ROADMAP_COVERAGE.md` (DEV-035)

## Criteres de sortie Phase 0 (roadmap §9)

- [x] Noeuds, interfaces, modeles, runtimes, droits effectifs identifies
- [ ] Route reseau autorisee connue et approuvee -> Q-03 ouverte
- [x] Etat du depot cible documente
- [x] Au moins 5 workloads representatifs definis
- [x] Baseline mesurable
- [ ] Threat model revu par MAIN-AUDIT (non operationnel)
- [ ] Threat model approuve par HUMAIN
- [x] Aucun changement de canonique, depot, infrastructure ou modele de production

## Ce qui reste bloquant

- Q-01 (licence), Q-03 (topologie), Q-05 (secrets) : ouvertes
- Q-12 (signature GO) : ouverte
- mTLS, HELLO/CAPABILITIES, connecteurs reseau : non implementes

## Apres DEV-017 -> DEV-034

- 404 tests, 0 regression
- 11 modules ajoutes (domain/board, disagreement, calibration, protocol, ingestion, engines, governance, adapters/tickets, orchestration/sandbox, audit_journal, operations)
- Voir `ROADMAP_COVERAGE.md` pour le detail § par §
