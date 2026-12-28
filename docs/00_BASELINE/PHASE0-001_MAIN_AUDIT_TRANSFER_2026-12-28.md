# PHASE0-001 — Dossier de transmission MAIN-AUDIT

**Date :** 2026-12-28  
**Émetteur :** MAIN-LEAD (ChatGPT)  
**Destinataire :** MAIN-AUDIT  
**État du dossier :** TRANSFER_READY — revue indépendante demandée  
**Qualification des résultats locaux :** FACT_REPORTED (rapport transmis par HUMAIN, non reproduit par MAIN-LEAD)

## 1. Résultats du runner de mesures

Résumé des résultats CSV de `scripts/measure_workloads.py`, communiqué par HUMAIN :

| Workload | Entrées | Résultat rapporté |
|---|---:|---|
| WL-001 | 10 records | COMPLETE |
| WL-002 | 10 records | COMPLETE ; `normalized_amount_total=55` |
| WL-003 | 252 records | `backtest_total_return=-0.344` ; VaR=0.006 ; CVaR=0.006 ; `max_drawdown=0.0137` ; Monte Carlo reproductible (seed=42, 5 000 simulations) ; stress tests ±5 % |

**Limite de preuve :** ces valeurs proviennent du rapport HUMAIN. MAIN-LEAD n'a pas exécuté le runner sur le poste local et ne prétend pas avoir reproduit les mesures. Les workloads utilisent les fixtures synthétiques/offline prévues pour Phase 0 ; ils ne démontrent pas les performances sur données de production ni la fraîcheur de données réelles.

## 2. Tests rapportés

- `tests/test_phase0_wl_fixtures.py` : 5 passed.
- `tests/test_dev043_risk.py` : 6 passed.
- `tests/test_dev023_engines.py` : 29 passed *(corrigé : 44 → 29 ; total ciblé : 5 + 6 + 29 = 40 passed en 0,93 s)*.
- Suite complète : 501 passed (reproduite en 84,58 s sur `main` @ `210dc94`).

### 2.1 Valeurs détaillées reproduites en mode aperçu (Antigravity, sans `--append`)

Exécution locale hors modification de `scripts/measure_workloads.py` (mode aperçu CSV ; `docs/00_BASELINE/METRICS_BASELINE.csv` non actualisé) :
- **WL-001 :** `10` records, `completeness="COMPLETE"`, `missing_fields=0`, `source_freshness="NOT_MEASURABLE"`, `payload_size_bytes=2041`.
- **WL-002 :** `10` records, `completeness="COMPLETE"`, `normalized_amount_total="55"`, `source_freshness="NOT_MEASURABLE"`, `payload_size_bytes=4602`.
- **WL-003 :** `252` observations, `backtest_total_return="-0.3442682153747541066030653780"` (~`-0.344`), `backtest_trades=232`, `historical_var="0.006"`, `historical_cvar="0.006"`, `parametric_var="0.006212"`, `parametric_cvar="0.007778"`, `monte_carlo_var="0.006179016985518399"`, `monte_carlo_cvar="0.007733174935281448606772908367"`, `monte_carlo_simulations=5000`, `monte_carlo_seed=42`, `monte_carlo_reproducible=true`, `max_drawdown="0.0136757792731942055032020985"` (~`0.0137`), `stress_tests`: `market_down_5pct` (`var="0.056"`, `cvar="0.056"`) et `market_up_5pct` (`var="0"`, `cvar="0"`).

Note : le dossier `MAIN-AUDIT` (`docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_DRAFT.md`) reste `DRAFT / NOT_SIGNED`, `PHASE0-001` reste `IN_PROGRESS` et `Q-02` reste `OPEN`.

Ces résultats sont rapportés par HUMAIN. Ils ne constituent pas une exécution indépendante de MAIN-AUDIT. Le total de la suite complète est rapporté séparément des résultats ciblés.

## 3. Code et artefacts présents sur la branche canonique examinée

- `src/aladdino/engines/portfolio.py` — fonctions `parametric_var_cvar`, `monte_carlo_var_cvar`, `stress_test`.
- `scripts/measure_workloads.py`.
- `tests/fixtures_workloads.json`.
- `docs/00_BASELINE/WORKLOADS_FIXTURES.md`.
- `tests/test_phase0_wl_fixtures.py`.
- `tests/test_dev043_risk.py`.
- `tests/test_dev023_engines.py`.

Les chemins ci-dessus ont été retrouvés sur `main` au commit de base `210dc9483afee41bd4a0ad9c1eb75d0b5a941f8c`. La présence des fichiers a été contrôlée via GitHub ; les résultats d'exécution restent FACT_REPORTED.

## 4. États documentaires réconciliés dans cette PR

- `TASKS.md` : WL-001 à WL-003 consignés MEASURED (mesures synthétiques offline rapportées), qualification indépendante MAIN-AUDIT en attente.
- `PROJECT_STATE.md` : état daté du 2026-12-28 ; PHASE0-001 reste IN_PROGRESS, Phase 1 BLOCKED, Q-02 OPEN.
- `docs/AI_HANDOFF.md` : entrée de transmission append-only ajoutée.
- `docs/00_BASELINE/ROADMAP_COVERAGE.md` : §6 reste entièrement coché ; complément de traçabilité vers les mesures WL-003 et les méthodes DEV-043 ajouté.

## 5. Revue demandée à MAIN-AUDIT

1. Examiner la cohérence des valeurs WL-001..WL-003 avec le CSV source et les fixtures.
2. Reproduire indépendamment les contrôles possibles et qualifier les mesures FACT_VERIFIED ou conserver FACT_REPORTED avec les écarts précis.
3. Vérifier les résultats de tests et la cohérence du décompte de suite complète (501).
4. Vérifier l'intégration des fonctions de risque et la couverture de §6.
5. Mettre à jour le dossier MAIN-AUDIT et sa signature uniquement après contrôle indépendant.

## 6. Statut et garde-fous

- PHASE0-001 : IN_PROGRESS.
- WL-001..WL-003 : MEASURED au sens de l'exécution rapportée sur fixtures synthétiques offline ; validation indépendante en attente.
- Q-02 : OPEN.
- Phase 1 : BLOCKED.
- LINK et sources externes : OFFLINE ONLY / non activés.
- Aucun GO réseau, transport connecté, socket/port, certificat réel, secret réel ou déploiement n'est accordé par ce transfert.
- Ce dossier ne signe pas le MAIN-AUDIT et ne clôture pas Phase 0.

**Action attendue :** revue indépendante MAIN-AUDIT et retour de qualification, sans auto-approbation par MAIN-LEAD.
