# PHASE0-001 - Fixtures synthetiques WL-001..WL-003

**Statut :** fixtures creees le 2026-12-18
**Base :** `docs/00_BASELINE/WORKLOADS_PROTOCOL.md` (APPROVED_BY_HUMAN)

## 1. Fichier fixture

`tests/fixtures_workloads.json` - fixtures synthetiques figees :

- `wl001_markets` : 10 marches Polymarket synthetiques.
- `wl002_transfers` : 10 transferts Polygon synthetiques.
- `wl003_returns_spec` : spec deterministe (`n=252`, `formula="round(((i*7)%13-6)*0.001, 4)"`) ; les rendements sont generes a l'execution.

## 2. Mesurables sous protocole §2

| WL | Mesurable | Metriques mesurables | Metriques non mesurables |
|---|---|---|---|
| WL-001 | partiel | `latency`, `payload_bytes`, `missing_fields` | `source_freshness` |
| WL-002 | partiel | `latency`, `payload_bytes`, `completeness` | `source_freshness` |
| WL-003 | complet | `latency`, `calculation_runtime`, `payload_bytes`, `reproducibility` | - |
| WL-004 | NON | - | toutes (necessite modele) |
| WL-005 | NON | - | toutes (necessite modele) |

## 3. WL-004 et WL-005 - NOT_MEASURABLE sous protocole actuel

Le protocole §2 indique : « Aucun acces reseau (aucun appel Ollama distant, aucun endpoint modele, aucun Polymarket/RPC/Bubblemaps). » Par lecture stricte, tout appel modele - local ou distant - est exclu. WL-004 et WL-005 necessitent un appel modele ; ils sont donc documentes `NOT_MEASURABLE` sous protocole actuel.

Options HUMAIN :
- (a) `NOT_MEASURABLE` (statu quo) - pas de changement de protocole.
- (b) Amender le protocole (DEC-0023) pour autoriser Ollama local uniquement (pas distant), avec modele deterministe (temperature=0) et note explicite sur la non-reproductibilite stricte.

## 4. Script de mesure

`scripts/measure_workloads.py` - lecture locale, hors reseau :
python scripts/measure_workloads.py # dry-run : imprime les lignes CSV
python scripts/measure_workloads.py --append # ajoute les lignes a METRICS_BASELINE.csv

Le script :
1. Charge `tests/fixtures_workloads.json`.
2. Mesure WL-001, WL-002, WL-003 (latence via `time.perf_counter`).
3. Emet les lignes CSV au format existant (`metric,value,unit,method,date`).
4. Le champ `method` porte `run_id`, `input_hash`, `payload_bytes` et les metriques specifiques.

## 5. Convention CSV

Le CSV existant a un schema `metric,value,unit,method,date` (une ligne par metrique). Le protocole §4 dit « une ligne par execution ». Convention retenue : **une ligne par metrique transversale**, avec `run_id` + `input_hash` dans le champ `method`. Pas de changement de schema.

## 6. Etat

- Fixtures : creees (`tests/fixtures_workloads.json`).
- Script : cree (`scripts/measure_workloads.py`).
- Test : cree (`tests/test_phase0_wl_fixtures.py`).
- Mesures : **aucune executee** (`NOT_MEASURED`).
- `METRICS_BASELINE.csv` : aucune ligne WL ajoutee.
- Prochaine action : executer le script localement, coller la sortie, ajouter les lignes au CSV.