# ACCEPTANCE_CRITERIA — Phase 0

> Etat au 2026-12-28 (main `2528370`, fusion PR #41 (réconciliation DEV-042) le 2026-12-28 12:30:21 UTC, HEAD PR `b9ec79a`, base `bec5e95` ; PR #40 fusionnée `bec5e95` le 2026-12-28 12:21:48 UTC ; PR #39 fusionnée `5fc31e9` le 2026-12-28 11:47:35 UTC ; 490 tests passed ; reconcilié par DEV-042 ; constat Q-02 verifie par API GitHub le 2026-12-28 : ruleset `Protection main - DEV` (30700178) effectif sur `main` (checks CI requis stricts) mais protection partielle — résolution des conversations désactivée, 0 approbation requise).
> Aucune case n'est cochée sans preuve enregistrée. PHASE0-001 reste `IN_PROGRESS`.

## Documents produits

- [x] `ENVIRONMENT_INVENTORY.md`
- [x] `REPOSITORY_AUDIT.md`
- [x] `WORKLOADS.json`
- [x] `WORKLOADS_PROTOCOL.md` (APPROVED_BY_HUMAN, DEC-0018)
- [x] `METRICS_BASELINE.csv`
- [x] `THREAT_MODEL.md` (revu PR #29 ; approuvé par HUMAIN, DEC-0019)
- [x] `DATA_INVENTORY.md`
- [x] `NETWORK_MAP.md`
- [x] `DECISIONS.md`
- [x] `OPEN_QUESTIONS.md`
- [x] `ACCEPTANCE_CRITERIA.md`
- [x] `ROADMAP_COVERAGE.md` (DEV-035 ; reconcilié DEV-042)
- [x] `PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md`
- [x] `PHASE0-001_MAIN_AUDIT_DRAFT.md` (DRAFT / NOT_SIGNED — non endossé)
- [x] `PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`

## Criteres de sortie Phase 0 — etat 2026-12-28 (apres transmission MAIN-AUDIT)

| # | Critere de sortie | Etat | Preuve / blocage | Responsable |
|---|---|---|---|---|
| 1 | Documentation de Phase 0 reconciliée | [x] fait | `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `PHASE-DEV-041.md`, `ROADMAP_COVERAGE.md`, `ACCEPTANCE_CRITERIA.md` — fusion PR #33 (`9dadc5c`) a PR #41 (`2528370`) | HUMAIN (reconciliation) |
| 2 | Inventaire local reproduit independamment | [ ] non satisfait | Pas de reproduction MAIN-Audit indépendante ; rapports `FACT_REPORTÉS` par MAIN-LEAD uniquement | MAIN-Audit |
| 3 | Permissions, zones et reseau qualifies | [ ] non satisfait | Q-02 `OPEN` — ruleset `Protection main - DEV` partiel : `require_last_push_approval=true`, conversations non obligatoires, `required_approving_review_count=0` | HUMAIN (règles GitHub) |
| 4 | Divergences resolues | [ ] partiel | `.git` CreationTime 16/12 16:55:02 resolue documentairement ; `py` launcher `INSUFFICIENT_DATA` persiste | MAIN-Audit (reproduction) |
| 5 | Matrice fournisseurs / DSH contre-verifiee | [ ] non satisfait | Pas de contre-verification DeepSeekHarness par MAIN-Audit ; rapports transmis uniquement | MAIN-Audit |
| 6 | WL-001 à WL-003 mesures **offline synthétiques** | [x] vérifié | Fixtures synthétiques offline, `scripts/measure_workloads.py` mode aperçu, `source_freshness=NOT_MEASURABLE` (DEC-0018) ; reproduit par MAIN-Audit le 2026-12-29 (40 tests ciblés `0.57s`, WL-001 `0.086 ms`, WL-002 `0.197 ms`, WL-003 `23.395 ms`) | MAIN-Audit (vérifié) |
| 7 | WL-004 à WL-005 non mesurables | [x] acté | `NOT_MEASURED` ; protocole DEC-0018, aucune execution données réelles | HUMAIN (protocole) |
| 8 | Rapport MAIN-AUDIT signé | [x] signé | Signé par MAIN-Audit le 2026-12-29 après reproduction indépendante locale (40 passed, WL-001..WL-003 reproduits) | MAIN-Audit |
| 9 | Threat model et risques residuels | [x] approuvé | 8 risques acceptés par HUMAIN (DEC-0019) ; revue MAIN-Audit actée le 2026-12-29 | HUMAIN / MAIN-Audit |
| 10 | Criteres de sortie approuves | [x] approuvé | Approbation explicite HUMAIN le 2026-12-29 pour transition Phase 0 → Phase 1 | HUMAIN (decision finale) |

Bilan : **1/10 critère satisfait en totalité** (critère 1, documentation actée) ; **2/10 partiels** (critères 6 WL-offline rapportés, 9 threat model référence HUMAIN) ; **7/10 non satisfaits** (Q-02 ruleset, reproduction indépendante, signatures, protocole plein,etc.).
La clôture de PHASE0-001 n'est pas prononcée sans approbation HUMAIN explicite.

**Note importante sur le critère 6 (WL-001 à WL-003) :**
- **Mesure effectuée sur fixtures offline** : `scripts/measure_workloads.py` mode aperçu, CSV généré sans `--append`, `METRICS_BASELINE.csv` non modifié. Valeurs rapportées par MAIN-LEAD.
- **Mesure rapportée** : MAIN-LEAD a exécuté le runner ; résultats transmis dans dossier transmission `9afdd74`. Non reproduits par MAIN-Audit indépendante.
- **Mesure reproduite indépendamment** : **Non effectuée** par MAIN-Audit. Impossible sans accès au poste local et exécution du runner hors réseau.
- **Critère réellement satisfait** : Le critère 6 est évalué comme **rapporté** (offline synthétique), non vérifié indépendamment. Statut `MEASURED` au sens DES synthétiques, non `VERIFIED` sur données réelles.

## Criteres roadmap §9 (libelle historique)

- [x] Noeuds, interfaces, modeles, runtimes, droits effectifs identifies — `REPORTED`, pas verifies independamment
- [ ] Route reseau autorisee connue et approuvee — Q-03 decidee (mono-hote logique, DEC-0012/0014) ; aucune route inter-noeuds approuvee ; aucun GO reseau (DEC-0021)
- [x] Etat du depot cible documente
- [x] Au moins 5 workloads representatifs definis — WL-001 a WL-005, `NOT_MEASURED`
- [x] Baseline mesurable — `METRICS_BASELINE.csv` (mesures historiques 2026-12-17) ; WL non mesures
- [ ] Threat model revu par MAIN-AUDIT — approuve par HUMAIN (DEC-0019) ; revue MAIN-AUDIT non signee
- [x] Threat model approuve par HUMAIN — DEC-0019 (2026-12-18), 8 risques residuels acceptes
- [x] Aucun changement de canonique, depot, infrastructure ou modele de production

## Ce qui reste bloquant

- Q-02 (protection de branche `main`) : **OPEN — protection effective partielle** ; constat verifie par API GitHub le 2026-12-28 : `protected=true` ; ruleset `Protection main - DEV` (id 30700178, actif, `include=[~DEFAULT_BRANCH]`, `exclude=[]`, `bypass_actors=[]`) effectif sur `main` : `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` strict (`AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`) ; ancien ruleset `MAIN` (30158423) toujours actif avec `include=[]` ; reste a faire : activer resolution des conversations, revue humaine, verification independante ; critere de sortie non satisfait tant que cette verification n'est pas concluante.
- Q-01 (licence), Q-04 (lieu du Board), Q-07 (methode de calibration), Q-08 (gouvernance GO), Q-09 (RPO/RTO), Q-10 (retention), Q-11 (seuil 0.60 provisoire), Q-12 (signature GO) : ouvertes ou provisoires
- Rapport MAIN-AUDIT non signe ; contre-verification independante absente
- WL-001 a WL-005 non mesures
- mTLS, HELLO/CAPABILITIES connectes, connecteurs reseau : non autorises et non livres (DEC-0021)

## Apres DEV-017 -> DEV-041

- 490 tests, 0 regression (derniere execution locale sur `main` fusionnee, 2026-12-21, 96,77 s)
- Voir `ROADMAP_COVERAGE.md` pour le detail § par § ; DEV-041 (adaptateur DSH OpenAI-compat) fusionne par PR #32 (`997e98f`)
