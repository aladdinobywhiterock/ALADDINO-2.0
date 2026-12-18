# ROADMAP_COVERAGE — ALADDINO 2.0

 > Etat de référence : main à f658e16 (DEV-036). DEV-037/038 sont intégrées sur la branche PR #13 ; DEV-039 en implémentation.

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
- [x] Vues read-only Red Team / Fact-Checker / Risk Officer (DEV-038) — persistance formelle FactCheck/RiskReview encore manquante
- [ ] Reproduction deliberation passee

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
- [ ] Stress tests parametres
- [ ] VaR parametrique / Monte Carlo

## §7 ALADDINO LINK — PARTIEL

- [x] Enveloppe signee (DEV-022)
- [x] Canonical JSON + SHA-256 (DEV-022)
- [x] Idempotence durable (DEV-022)
- [x] Machine a etats (DEV-022)
- [ ] HELLO / CAPABILITIES
- [ ] Retry / backoff / DLQ
- [ ] Serveur/client HTTPS inter-noeuds

## §8 Statuts / GO — DONE

- [x] Statuts separes (DEV-018)
- [x] GO manifest-binding + nonce atomique (DEV-024)
- [x] Endpoints /api/go (DEV-025)
- [x] UI GO (DEV-026, 032)

## §9 Phases roadmap

| Phase | Etat | DEV |
|---|---|---|
| 0 Cadrage baseline | fait | DEV-028, 035 |
| 1 Specification | partiel | DEV-022, 034 |
| 2 Prototype JSON | partiel | DEV-018->020 |
| 3 Identite | partiel (sans mTLS) | DEV-029, 030, 031 |
| 4 Artefacts | partiel | DEV-021 |
| 5 Ingestion | offline only | DEV-021 |
| 6 Moteurs quant | fait | DEV-023 |
| 7 Board complet | partiel (Red/Fact/Risk modeles) | DEV-018->020 |
| 8 Capacites/fallback | non fait | — |
| 9 Adaptateurs | partiel (routage role fait) | DEV-034, 036 |
| 10 GO + allowlist | fait | DEV-024, 025, 033 |

DEV-036 (DONE) : routage effectif 1M/2M - owner -> preferred_role, reservation atomique, 409 ROLE_UNAVAILABLE sans fallback, 17 tests dedies (total 421).

## §10 Allowlist ORCHESTRATOR — DONE

- [x] Enum fermee (DEV-024)
- [x] Operations interdites refusees (DEV-024)
- [x] Arguments types (DEV-024)
- [x] Sandbox fichier (DEV-033)
- [x] Journal d'audit + endpoint /api/audit (DEV-033)

## Synthese

- Base main vérifiée à DEV-036 ; DEV-037/038/039 sont suivies sur branches/PR et ne sont pas déclarées intégrées à main.
- Couvert : Board (sans UI Red/Fact/Risk), ingestion offline, moteurs quant, ALADDINO LINK enveloppe/FSM/idempotence, GO, allowlist, identite/ACL, sandbox + audit, routage role 1M/2M.
- Manquant : connecteurs réseau réels, mTLS, HELLO/CAPABILITIES, retry/DLQ inter-nœuds, stress tests paramètres, persistance formelle FactCheck/RiskReview.


## §11 Console Operations & Audit — DEV-037 (implémentée, PR #13 ouverte)
- [x] Vue Operations dédiée, read-only, synthèse état système.
- [x] Vue Audit dédiée via `GET /api/audit`.
- [x] Filtres bornés, pagination stable et détails expurgés côté serveur.
- [x] Rendu DOM sûr, CSP conservée, auth existante et aucun token ajouté au navigateur.
- [x] Tests API/UI ajoutés. Tests locaux rapportés : 425 passed ; CI run #50 SUCCESS sur le HEAD DEV-037 antérieur. CI sur le HEAD agrégé DEV-037/038 : run #50284637255 SUCCESS (pytest et contrôle des fichiers).

## Prochain séquencement proposé
- DEV-037 : console Operations/Audit.
- DEV-038 : UI Board Red Team / Fact-Checker / Risk Officer.
- DEV-039 : file d'attente de rôle et retry contrôlé après 409 ROLE_UNAVAILABLE.
- DEV-040 : ALADDINO LINK, HELLO/CAPABILITIES, retry/backoff/DLQ et mTLS après décisions Q-03/Q-05.


## §12 Board — vues spécialisées DEV-038 (fusionnée dans la branche PR #13)
- [x] Vue Red Team : challenges, reviewer, statut, justification et résolution.
- [x] Vue Fact-Checker : claims/contre-preuves, source déclarée et statut de preuve.
- [x] Vue Risk Officer : facteurs de risque, sévérité, mitigation et conditions d'invalidation.
- [x] API détail enrichie et sérialisation SQLite des éléments structurés.
- [x] Indicateurs explicites lorsque FactCheck/RiskReview formels ne sont pas persistés.
- [x] Tests locaux rapportés : 428 passed. CI de la tête agrégée DEV-037/038 en cours au dernier contrôle.


## §13 File de reprise ROLE_UNAVAILABLE — DEV-039 (IN_PROGRESS)
- [x] Migrations SQLite v4/v5 : file persistante, unicité par tâche, états terminaux et leases de worker.
- [x] Enqueue idempotent lors de l'absence d'agent disponible pour le rôle demandé.
- [x] Claim atomique des retries échus, lease + token de fencing, reprise des leases expirés, backoff exponentiel borné et budget de tentatives.
- [x] Audit de l'enqueue et du traitement.
- [x] GET de consultation et POST de traitement protégée par le middleware de nœud/rôle + confirmation explicite.
- [ ] Exécution locale DSH et non-régression complète.
- [ ] CI verte sur le HEAD final de DEV-039.
- [ ] Revue sécurité/architecture avant merge.


## §14 Board — persistance formelle DEV-040 (IN_PROGRESS)
- [x] Tables SQLite dédiées FactCheck et RiskReview dans BoardStore.
- [x] API de stockage append-only, lecture ordonnée, identifiants uniques et validation de confidence.
- [x] Tests de round-trip après redémarrage et contraintes ajoutés (exécution CI/DSH en attente).
- [ ] Endpoints authentifiés par rôle, audit et validation stricte.
- [ ] API détail + UI enrichies en distinguant déclarations et revues formelles.
- [ ] Tests d'autorisation, API/UI et CI verte sur HEAD final.

- [x] DEV-040 : API d'écriture FactCheck/RiskReview protégée par les rôles FACT-CHECKER / RISK OFFICER et token de nœud, validation des liens et audit.
- [x] DEV-040 : formulaires UI dédiés et affichage séparé des revues formelles.
- [ ] DEV-040 : CI verte sur HEAD final, exécution locale DSH et revue sécurité.


## PHASE0-003 — arbitrage des prérequis inter-nœuds
- [x] Dossier comparatif Q-03 (topologie 1/2/3 hôtes) et Q-05 (gestion des secrets) préparé.
- [x] Propositions consignées sans les présenter comme approuvées.
- [ ] Inventaire physique/logique des hôtes confirmé par HUMAIN.
- [ ] Décisions Q-03/Q-05 approuvées et enregistrées.
- [ ] Modèle de menace et frontières de confiance revus.
- **Blocage maintenu :** transport ALADDINO LINK, mTLS, HELLO/CAPABILITIES et retry/DLQ inter-nœuds ne sont pas autorisés avant arbitrage et revue.

## État canonique réconcilié — 2026-12-18

Mise à jour de référence après intégration dans `main` :
- DEV-037 Console Operations & Audit — DONE, PR #13, merge `18dc7fa`.
- DEV-038 Vues Board Red Team / Fact-Checker / Risk Officer — DONE, intégrée avec PR #13 (PR #14), merge `18dc7fa`.
- DEV-039 reprise ROLE_UNAVAILABLE — DONE, PR #15, merge `f3d4f85`.
- DEV-040 persistance formelle FactCheck/RiskReview — DONE, PR #16, merge `0060710` ; 447 tests rapportés passés.
- PHASE0-003 — dossier Q-03/Q-05 intégré par PR #17, merge `492cb9c` ; les décisions elles-mêmes restent ouvertes (`PROPOSED / PENDING_HUMAN`).

Le statut global Phase 0 reste IN_PROGRESS : PHASE0-001 n'est pas clôturée. Les connecteurs réseau réels, le transport inter-nœuds, mTLS, HELLO/CAPABILITIES et retry/DLQ inter-nœuds restent non autorisés tant que les arbitrages et la revue de sécurité requis ne sont pas terminés.


## Décisions humaines Q-03 / Q-05 — 2026-12-18

- Q-03 approuvée : option A, un hôte avec séparation logique. B/C seront réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée.
- Q-05 approuvée : option A, variables d'environnement, mécanisme existant conservé. Réévaluation en cas de multi-hôtes ou de secrets persistés.
- Référence canonique : `docs/00_BASELINE/DECISIONS.md` (DEC-0012 et DEC-0013) ; Q-03/Q-05 sont closes dans `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- Portée : autorise la spécification technique et les tests locaux simulés. N'autorise ni ouverture de ports, ni réseau réel, ni création/injection de secrets réels, ni déploiement. PHASE0-001 reste IN_PROGRESS ; Phase 1 reste bloquée jusqu'à sortie et approbation de Phase 0.
