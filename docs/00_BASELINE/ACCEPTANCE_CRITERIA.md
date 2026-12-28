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

## Criteres de sortie Phase 0 — etat 2026-12-21

| # | Critere de sortie | Etat | Preuve / blocage |
|---|---|---|---|
| 1 | Documentation de Phase 0 reconciliée | [x] fait | DEV-042 : `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `PHASE-DEV-041.md`, `ROADMAP_COVERAGE.md`, `ACCEPTANCE_CRITERIA.md` — PR #33 fusionnée (`9dadc5c`) ; réconciliation post-fusion PR #34 fusionnée (`de87ce4`) ; PR #35 fusionnée (`f3c4e2d`) ; PR #36 fusionnée (`729280d`) ; PR #37 fusionnée (`0684bdd`) ; PR #38 fusionnée (`c904584`) ; PR #39 fusionnée (`5fc31e9`) ; PR #40 fusionnée (`bec5e95`, HEAD PR `f783bfa`) ; PR #41 fusionnée (`2528370`, HEAD PR `b9ec79a`) |
| 2 | Inventaire local reproduit independamment | [ ] non satisfait | PHASE0-002 = meme agent Antigravity ; contre-verification DeepSeekHarness et revue MAIN-AUDIT attendues |
| 3 | Permissions, zones et reseau qualifies | [ ] non satisfait | droits effectifs, firewall, TEMP/TMP et `.git` restent `REPORTED`/`UNKNOWN` |
| 4 | Divergences resolues | [ ] partiel | `.git` (CreationTime 16/12 16:55:02) resolue documentairement ; py launcher `INSUFFICIENT_DATA` |
| 5 | Matrice fournisseurs / DSH contre-verifiee | [ ] non satisfait | rapport independant DeepSeekHarness attendu |
| 6 | WL-001 a WL-005 mesures ou declares non mesurables | [ ] non satisfait | `NOT_MEASURED` ; protocole approuve (DEC-0018), aucune execution |
| 7 | Rapport MAIN-AUDIT signe | [ ] non satisfait | brouillon `DRAFT / NOT_SIGNED` |
| 8 | Threat model et risques residuels | [ ] partiel | approuve par HUMAIN comme reference (DEC-0019, 8 risques residuels acceptes) ; revue MAIN-AUDIT non signee |
| 9 | Questions bloquantes traitees | [ ] partiel | Q-03/Q-05 decidees (DEC-0012/0013, precisees DEC-0014) ; Q-06 fermee (DEC-0022) ; Q-01, Q-04, Q-07, Q-08, Q-09, Q-10, Q-11, Q-12 restent ouvertes ; **Q-02 OPEN** — constat verifie par API GitHub le 2026-12-28 : `protected=true` ; ruleset `Protection main - DEV` (id 30700178, actif, `include=[~DEFAULT_BRANCH]`, `bypass_actors=[]`) applique `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` strict (`AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`) ; ancien ruleset `MAIN` (30158423) inchange (`include=[]`) ; reste : resolution des conversations, revue humaine et verification independante |
| 10 | Criteres de sortie approuves | [ ] non satisfait | approbation HUMAIN explicite attendue |

Bilan : **1/10 critere satisfait en totalite** (critere 1, documentation) ; 2 partiels (divergences, threat model) ; les 7 autres restent non satisfaits. La cloture de PHASE0-001 n'est pas prononcee.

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
