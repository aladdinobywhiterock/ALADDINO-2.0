# ROADMAP_COVERAGE — ALADDINO 2.0

 > Etat de référence : main à `5fc31e9` (fusion PR #39 (réconciliation post-fusion DEV-042) le 2026-12-28 11:47:35 UTC ; PR #38 `c904584` ; PR #37 `0684bdd` ; PR #36 `729280d` ; PR #35 `f3c4e2d` ; PR #34 `de87ce4` ; PR #33 `9dadc5c` ; DEV-041 fusionnée par PR #32 `997e98f` ; 490 tests). DEV-037/038/039/040 sont intégrées dans `main` (PR #13/#15/#16) ; DEV-041 est fusionnée par PR #32 ; DEV-042 (réconciliation documentaire) fusionnée par PR #33, réconciliée post-fusion par PR #34, PR #35, PR #36, PR #37, PR #38 puis PR #39. Réconcilié par DEV-042.

## §1 Principes non negociables

- [x] Separation des autorites — roles DEV-029
- [x] Moindre privilege — matrice Action x Zone x Role DEV-029
- [x] Refus par defaut — allowlist DEV-024, middleware token DEV-031
- [x] Preuve avant PASS — tests + audit journal DEV-033
- [x] Snapshot isole — DEV-021 (canonical JSON + manifest)
- [x] Production aveugle — DEV-020
- [x] Desaccord preserve — DEV-018 + DEV-020
- [x] Tracabilite — audit.db, board.db, go.db, nodes.db
- [x] Mesure avant optimisation — CBOR non active, baseline metriques
- [x] Echecs conserves — statuts separes, self_report
- [x] Pas d'execution implicite — allowlist fermee

## §4 Board — DONE

- [x] Quorum 3 analystes (DEV-019)
- [x] Production aveugle runtime (DEV-020)
- [x] Schema d'opinion + forecast probabiliste (DEV-018)
- [x] Indice de desaccord + seuil 0.60 (DEV-018)
- [x] Calibration Brier / log loss (DEV-018)
- [x] Synthese Chair (DEV-020)
- [x] Vues read-only Red Team / Fact-Checker / Risk Officer (DEV-038, PR #13/#14) — persistance formelle FactCheck/RiskReview livrée (DEV-040, PR #16)
- [x] Reproduction deliberation passee — DEV-045 (`board_reproduction.py`, endpoint `GET /api/deliberations/<id>/reproduce`, tests offline ; reconstruction déterministe et détection d'écart sur synthèse archivée)

## §5 Ingestion — OFFLINE ONLY

- [x] Normalisation Polymarket (DEV-021)
- [x] Normalisation Polygon + reorg (DEV-021)
- [x] Snapshots canonicalises + SHA-256 (DEV-021)
- [x] Statuts qualite (DEV-021)
- [ ] Connecteurs reseau reels
- [ ] Bubblemaps

## §6 Moteurs quant — DONE

- [x] Scoring trader/cluster/timing/risk (DEV-023)
- [x] VaR/CVaR historique (DEV-023)
- [x] Concentration + correlation + drawdown (DEV-023)
- [x] Backtest walk-forward + baseline (DEV-023)
- [x] Stress tests parametres (DEV-043)
- [x] VaR parametrique / Monte Carlo (DEV-043)

## §7 ALADDINO LINK — PARTIEL

- [x] Enveloppe signee (DEV-022)
- [x] Canonical JSON + SHA-256 (DEV-022)
- [x] Idempotence durable (DEV-022)
- [x] Machine a etats (DEV-022)
- [x] HELLO / CAPABILITIES — contrats purs PHASE0-007 (`handshake.py`) + anti-rejeu persistant DEV-049 (`protocol/hello_nonce.py`) ; **transport toujours non connecté, aucun GO**
- [x] Retry / backoff / DLQ — DEV-048 (`protocol/dlq.py` : décision de retry bornée, backoff exponentiel + jitter, DLQ SQLite locale sans payload ni secret, rejeu via opération typée autorisée) ; **hors transport connecté**
- [ ] Serveur/client HTTPS inter-noeuds

## §8 Statuts / GO — DONE

- [x] Statuts separes (DEV-018)
- [x] GO manifest-binding + nonce atomique (DEV-024)
- [x] Endpoints /api/go (DEV-025)
- [x] UI GO (DEV-026, 032)

## §9 Phases roadmap

| Phase | Etat | DEV |
|---|---|---|
| 0 Cadrage baseline | partiel (PHASE0-001 IN_PROGRESS) | DEV-028, 035 |
| 1 Specification | partiel | DEV-022, 034 |
| 2 Prototype JSON | partiel | DEV-018->020 |
| 3 Identite | partiel (sans mTLS) | DEV-029, 030, 031 |
| 4 Artefacts | partiel — stockage adressé par contenu offline (DEV-050) ; transfert inter-nœuds non connecté | DEV-021, DEV-050 |
| 5 Ingestion | offline only | DEV-021 |
| 6 Moteurs quant | fait | DEV-023 |
| 7 Board complet | partiel (Red/Fact/Risk modeles) | DEV-018->020 |
| 8 Capacites/fallback | partiel — négociation pure offline (DEV-046) ; aucun transport connecté | DEV-046 |
| 9 Adaptateurs | partiel (routage role fait ; adaptateur DSH OpenAI-compat DEV-041) | DEV-034, 036, 041 |
| 10 GO + allowlist | fait | DEV-024, 025, 033 |

DEV-036 (DONE) : routage effectif 1M/2M - owner -> preferred_role, reservation atomique, 409 ROLE_UNAVAILABLE sans fallback, 17 tests dedies (total 421).

## §10 Allowlist ORCHESTRATOR — DONE

- [x] Enum fermee (DEV-024)
- [x] Operations interdites refusees (DEV-024)
- [x] Arguments types (DEV-024)
- [x] Sandbox fichier (DEV-033)
- [x] Journal d'audit + endpoint /api/audit (DEV-033)

## Synthese

- Base main vérifiée à `997e98f` (2026-12-21) : DEV-037/038/039/040 intégrées dans `main` (PR #13/#15/#16, merges `18dc7fa`/`f3d4f85`/`0060710`) ; DEV-041 (adaptateur DSH OpenAI-compat, PR #32) fusionnée par merge `997e98f`.
- Couvert : Board (UI Red/Fact/Risk et persistance formelle FactCheck/RiskReview livrées par DEV-038/DEV-040), ingestion offline, moteurs quant, ALADDINO LINK enveloppe/FSM/idempotence, GO, allowlist, identite/ACL, sandbox + audit, routage role 1M/2M, file de reprise ROLE_UNAVAILABLE (DEV-039), adaptateur DSH OpenAI-compat (DEV-041).
- Manquant : connecteurs réseau réels, mTLS, serveur/client HTTPS inter-nœuds, transport LINK connecté. Côté offline, DEV-046 (négociation de capacités), DEV-048 (retry/DLQ), DEV-049 (anti-rejeu HELLO) et DEV-050 (artefacts adressés par contenu) sont livrés ; la reproduction de délibération passée (DEV-045) est livrée par PR #58. Stress tests paramètres, VaR paramétrique et Monte Carlo livrés par DEV-043.


## §11 Console Operations & Audit — DEV-037 (DONE, PR #13, merge `18dc7fa`)
- [x] Vue Operations dédiée, read-only, synthèse état système.
- [x] Vue Audit dédiée via `GET /api/audit`.
- [x] Filtres bornés, pagination stable et détails expurgés côté serveur.
- [x] Rendu DOM sûr, CSP conservée, auth existante et aucun token ajouté au navigateur.
- [x] Tests API/UI ajoutés. Tests locaux rapportés : 425 passed ; CI run #50 SUCCESS sur le HEAD DEV-037 antérieur. CI sur le HEAD agrégé DEV-037/038 : run #50284637255 SUCCESS (pytest et contrôle des fichiers).

## Séquencement — état au 2026-12-21
- DEV-037 : console Operations/Audit — DONE, PR #13 (`18dc7fa`).
- DEV-038 : UI Board Red Team / Fact-Checker / Risk Officer — DONE, PR #14/#13 (`18dc7fa`).
- DEV-039 : file d'attente de rôle et retry contrôlé après 409 ROLE_UNAVAILABLE — DONE, PR #15 (`f3d4f85`).
- DEV-040 : persistance formelle FactCheck/RiskReview — DONE, PR #16 (`0060710`).
- DEV-041 : adaptateur DSH OpenAI-compat — DONE, PR #32 (`997e98f`).
- Blocage restant : PHASE0-001 IN_PROGRESS ; pas de transport LINK connecté, mTLS, HELLO/CAPABILITIES connectés ni retry/DLQ inter-nœuds avant revue MAIN-AUDIT et GO HUMAIN distinct (DEC-0020/0021).


## §12 Board — vues spécialisées DEV-038 (DONE, PR #14 fusionnée avec PR #13, merge `18dc7fa`)
- [x] Vue Red Team : challenges, reviewer, statut, justification et résolution.
- [x] Vue Fact-Checker : claims/contre-preuves, source déclarée et statut de preuve.
- [x] Vue Risk Officer : facteurs de risque, sévérité, mitigation et conditions d'invalidation.
- [x] API détail enrichie et sérialisation SQLite des éléments structurés.
- [x] Indicateurs explicites lorsque FactCheck/RiskReview formels ne sont pas persistés (état antérieur à DEV-040, désormais persistés).
- [x] Tests locaux rapportés : 428 passed. CI de la tête agrégée DEV-037/038 vérifiée SUCCESS avant fusion.


## §13 File de reprise ROLE_UNAVAILABLE — DEV-039 (DONE, PR #15, merge `f3d4f85`)
- [x] Migrations SQLite v4/v5 : file persistante, unicité par tâche, états terminaux et leases de worker.
- [x] Enqueue idempotent lors de l'absence d'agent disponible pour le rôle demandé.
- [x] Claim atomique des retries échus, lease + token de fencing, reprise des leases expirés, backoff exponentiel borné et budget de tentatives.
- [x] Audit de l'enqueue et du traitement.
- [x] GET de consultation et POST de traitement protégée par le middleware de nœud/rôle + confirmation explicite.
- [x] Exécution locale DSH et non-régression complète : 439 passed (rapport DSH, HEAD 6e305e5).
- [x] CI verte sur le HEAD final de DEV-039 et fusion PR #15.
- [x] Revue sécurité/architecture avant merge.


## §14 Board — persistance formelle DEV-040 (DONE, PR #16, merge `0060710`)
- [x] Tables SQLite dédiées FactCheck et RiskReview dans BoardStore.
- [x] API de stockage append-only, lecture ordonnée, identifiants uniques et validation de confidence.
- [x] Tests de round-trip après redémarrage et contraintes ajoutés (exécutés puis validés par CI verte PR #16, merge `0060710`).
- [x] Endpoints authentifiés par rôle, audit et validation stricte (livrés, DEV-040).
- [x] API détail + UI enrichies en distinguant déclarations et revues formelles (livrées, DEV-040).
- [x] Tests d'autorisation, API/UI et CI verte sur HEAD final (PR #16, merge `0060710`).

- [x] DEV-040 : API d'écriture FactCheck/RiskReview protégée par les rôles FACT-CHECKER / RISK OFFICER et token de nœud, validation des liens et audit.
- [x] DEV-040 : formulaires UI dédiés et affichage séparé des revues formelles.
- [x] DEV-040 : CI verte sur HEAD final, exécution locale DSH (447 passed rapportés) et revue sécurité avant fusion PR #16.


## PHASE0-003 — arbitrage des prérequis inter-nœuds
- [x] Dossier comparatif Q-03 (topologie 1/2/3 hôtes) et Q-05 (gestion des secrets) préparé.
- [x] Propositions consignées sans les présenter comme approuvées.
- [ ] Inventaire physique/logique des hôtes confirmé par HUMAIN.
- [x] Décisions Q-03/Q-05 approuvées et enregistrées (DEC-0012/DEC-0013).
- [ ] Modèle de menace et frontières de confiance revus par MAIN-AUDIT (approuvé par HUMAIN, DEC-0019 ; revue MAIN-AUDIT non signée).
- **Blocage maintenu :** transport ALADDINO LINK, mTLS, HELLO/CAPABILITIES connectés et retry/DLQ inter-nœuds ne sont pas autorisés sans revue MAIN-AUDIT et GO HUMAIN distinct (DEC-0020/0021).

## État canonique réconcilié — 2026-12-28 (DEV-042, PR #41 fusionnée `2528370`)

Mise à jour de référence après fusion PR #32 (`main` @ `997e98f`), PR #33 (`main` @ `9dadc5c` le 2026-12-21 18:50:32 UTC), PR #34 (`main` @ `de87ce4` le 2026-12-21 19:13:52 UTC), PR #35 (`main` @ `f3c4e2d` le 2026-12-21 19:23:48 UTC), PR #36 (`main` @ `729280d` le 2026-12-28 11:19:15 UTC), PR #37 (`main` @ `0684bdd` le 2026-12-28 11:30:47 UTC) PR #38 (`main` @ `c904584` le 2026-12-28 11:35:41 UTC), PR #39 (`main` @ `5fc31e9` le 2026-12-28 11:47:35 UTC), PR #40 (`main` @ `bec5e95` le 2026-12-28 12:21:48 UTC) puis PR #41 (`main` @ `2528370` le 2026-12-28 12:30:21 UTC) :
- DEV-037 à DEV-041 : DONE et intégrées dans `main` (merges `18dc7fa`, `f3d4f85`, `0060710`, `997e98f`).
- DEV-042 (réconciliation documentaire post-merge) : DONE, PR #33 fusionnée (`9dadc5c`, HEAD PR `3d9a7f5`), réconciliation post-fusion PR #34 fusionnée (`de87ce4`, HEAD PR `fe4e454`), réconciliation post-fusion PR #35 fusionnée (`f3c4e2d`, HEAD PR `f780bc7`), réconciliation post-fusion PR #36 fusionnée (`729280d`, HEAD PR `b18ed25`), réconciliation post-fusion PR #37 fusionnée (`0684bdd`, HEAD PR `7d3247e`), réconciliation post-fusion PR #38 fusionnée (`c904584`, HEAD PR `b013701`), réconciliation post-fusion PR #39 fusionnée (`5fc31e9`, HEAD PR `31d252a`), réconciliation post-fusion PR #40 fusionnée (`bec5e95`, HEAD PR `f783bfa`, base `5fc31e9`) ; aucun code applicatif modifié. PR #40 fusionnée par `aladdinobywhiterock` le 2026-12-28 12:21:48 UTC (0 revue, CI verte sur `f783bfa`, dernier état `mergeable_state` connu `blocked`, cause non prouvée) ; branche distante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` non supprimée (`delete_branch_on_merge=false`). Réconciliation post-fusion PR #40 : PR #41 fusionnée (`2528370`, HEAD PR `b9ec79a`, base `bec5e95`) le 2026-12-28 12:30:21 UTC par `aladdinobywhiterock` (0 revue, CI verte sur `b9ec79a` après relance, branche distante `ai/PHASE-DEV-042-post-merge-reconcile-40` supprimée). Réconciliation documentaire post-fusion PR #41 consignée par la PR #42 ouverte (HEAD `523dc6e`, base `2528370`). Q-02 reste **OPEN** (protection partielle : ruleset `Protection main - DEV` 30700178 effectif sur `main`, checks CI requis stricts ; résolution des conversations désactivée, 0 approbation requise).
- PHASE0-001 : IN_PROGRESS. Baseline : Q-03/Q-05 décidées (DEC-0012/0013/0014), Q-06 fermée (DEC-0022), threat model approuvé par HUMAIN (DEC-0019) mais revue MAIN-AUDIT non signée ; WL-001..WL-005 `NOT_MEASURED`.
- Décisions documentaires historiques (Q-03/Q-05 ouvertes, PR #13 ouverte, DEV-039/040 en cours) : périmées, conservées comme trace uniquement.
- Aucun GO réseau, transport LINK connecté, socket, certificat réel ou déploiement (DEC-0020/0021) ; sources externes OFFLINE ONLY (DEC-0017/0022).


## Décisions humaines Q-03 / Q-05 — 2026-12-18

- Q-03 approuvée : option A, un hôte avec séparation logique. B/C seront réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée.
- Q-05 approuvée : option A, variables d'environnement, mécanisme existant conservé. Réévaluation en cas de multi-hôtes ou de secrets persistés.
- Référence canonique : `docs/00_BASELINE/DECISIONS.md` (DEC-0012 et DEC-0013) ; Q-03/Q-05 sont closes dans `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- Portée : autorise la spécification technique et les tests locaux simulés. N'autorise ni ouverture de ports, ni réseau réel, ni création/injection de secrets réels, ni déploiement. PHASE0-001 reste IN_PROGRESS ; Phase 1 reste bloquée jusqu'à sortie et approbation de Phase 0.


## Complément de traçabilité — PHASE0-001 / DEV-043 (2026-12-28)

Le §6 ci-dessus est entièrement coché pour les moteurs quant : stress tests paramétrés et VaR paramétrique / Monte Carlo (DEV-043). Le workload WL-003 inclut également ces méthodes dans le runner offline. Résultats rapportés par HUMAIN : 252 records, VaR=0.006, CVaR=0.006, max_drawdown=0.0137, Monte Carlo reproductible (seed=42, 5 000 simulations), stress tests ±5 %, backtest_total_return=-0.344. Qualification FACT_REPORTED en attente de revue indépendante MAIN-AUDIT ; ces résultats sur fixtures synthétiques ne valent pas mesure de performance sur données réelles.
