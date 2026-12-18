# THREAT_MODEL — ALADDINO 2.0

## Actifs

| Actif | Sensibilite | Proprietaire |
|---|---|---|
| Opinions Board + syntheses Chair | elevee | MAIN-LEAD |
| Snapshots (donnees + manifestes) | moyenne-elevee | MAIN-LEAD |
| GO humains (nonce, manifest_hash) | critique | HUMAIN |
| Allowlist ORCHESTRATOR | critique | HUMAIN |
| Tokens de noeuds (hashes) | critique | MAIN-LEAD |
| Bases SQLite (`data/*.db`) | elevee | MAIN-LEAD |
| Tokens d'acces modeles (env) | critique | HUMAIN |
| Journal d'audit (`audit.db`, `AI_HANDOFF`, `TASKS`) | moyenne | MAIN-LEAD |

## Frontieres de confiance

1. **Navigateur <-> serveur local** : HTTP 127.0.0.1, CSP stricte, Origin + Host check, `X-Node-Token` en mode strict (DEV-031).
2. **Serveur <-> adaptateurs modeles** : HTTP sortant, validateur d'endpoint + security_guard + pinning IP.
3. **MAIN-LEAD <-> 1M/2M/Board** : HTTP via le serveur local, `X-Node-Token` + matrice Action x Zone x Role (DEV-029, 031, 034).
4. **Staging <-> canonique** : sandbox + allowlist + GO humain (DEV-024, 025, 033).
5. **Sortie externe** : aucun canal ouvert.

## Adversaires identifies

| Acteur | Capacite | Objectif |
|---|---|---|
| Contenu LLM hostile | redige des payloads | executer hors allowlist, exfiltrer un secret |
| Message forge ALADDINO LINK | JSON | contourner allowlist, rejouer GO, usurper un role |
| Noeud compromis (futur) | acces reseau | lire opinions non soumises, alterer snapshot |
| Analyste Board | ecrit opinion | voir les opinions des pairs avant cloture |
| Operateur local | acces machine | editer SQLite, contourner l'allowlist |
| Attaquant reseau (futur) | MITM / replay | intercepter un GO, rejouer une tache |

## Menaces couvertes

- [x] Allowlist fermee + `RUN_SHELL`/`MERGE_CANONICAL` refuses (DEV-024)
- [x] GO humain lie au manifeste exact + nonce atomique (DEV-024, 025)
- [x] Idempotence durable ALADDINO LINK (DEV-022)
- [x] Board aveugle runtime (DEV-020)
- [x] Statuts separes, `INSUFFICIENT_DATA` jamais assimile a `NEUTRAL` (DEV-018)
- [x] CSP + Origin + Host check (DEV-005/007)
- [x] SSRF guard + pinning IP modeles (DEV-003/004)
- [x] Identite de noeud, roles, matrice ACL (DEV-029, 030)
- [x] Middleware `X-Node-Token` sur routes sensibles, mode LEGACY si base vide (DEV-031)
- [x] Sandbox fichier + refus path traversal (DEV-033)
- [x] Journal d'audit SQLite (DEV-033)

## Menaces NON couvertes

- [ ] **mTLS / certificats de noeuds** : le `certificate_fingerprint` est stocke mais pas verifie.
- [ ] **Signature cryptographique du GO** : stockage SQLite seulement.
- [ ] **Operateur local hostile** : acces direct a `go.db`/`board.db`/`nodes.db` possible.
- [ ] **Rotation/expiration des tokens modeles** : simple variable d'environnement.
- [ ] **HELLO/CAPABILITIES / retry / DLQ** cote ALADDINO LINK.
- [ ] **Journal d'audit append-only protege** : les journaux Git sont reecrits en cas de force push.
- [ ] **Replay de tache au-dela de l'idempotence** : pas de verification `expires_at` systematique cote serveur.
- [ ] **Surfaces DEV-036 -> DEV-040** (revue 2026-12-18) :
  - **Routage 1M/2M (DEV-036/039)** : routage effectif par `owner -> preferred_role` avec reservation atomique, 409 `ROLE_UNAVAILABLE` sans fallback, file de retry idempotente bornee (`role_retry_queue`, leases, max 5 tentatives). L'entree historique << premier agent disponible >> est obsolete.
  - **File `role_retry_queue` (DEV-039)** : file persistee avec lease tokens ; claim atomique multi-workers ; surface d'abus = saturation par enqueue idempotent (borne par task_id unique).
  - **Persistance formelle `FactCheck` / `RiskReview` (DEV-040)** : tables Board append-only, IDs uniques. Surface : pollution de l'historique formel par role `FACT-CHECKER` / `RISK OFFICER` mal authentifie (X-Node-Token requis, audit `BOARD_FACT_CHECK_CREATED` / `BOARD_RISK_REVIEW_CREATED`).
  - **Console Operations/Audit (DEV-037)** : read-only, redaction serveur (`detail_json` expurge avant serialisation). Aucun endpoint mutatif ajoute.

## Revue du threat model - 2026-12-18

Revue documentaire PHASE0-001 (Mission C partielle) :
- L'entree historique << Routage role 1M/2M : le serveur assigne au premier agent disponible, pas selon owner >> est obsolete depuis DEV-036 (routage par owner, reservation atomique, 409 ROLE_UNAVAILABLE sans fallback, renforce par DEV-039 retry borne et DEV-040 FactCheck/RiskReview persistes).
- Les 8 menaces non couvertes restent non couvertes apres DEV-036 -> DEV-040.
- 3 surfaces nouvelles identifiees et ajoutees : role_retry_queue, FactCheck/RiskReview persistes, Console Operations/Audit.
- Aucun GO : DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT ; Phase 1 bloquee ; LINK non active.
