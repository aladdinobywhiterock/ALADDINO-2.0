# État courant — 2026-12-30 — DEV-057 espace Board utilisable

- Branche : `ai/PHASE-DEV-057-board-workspace`, issue de `main` @ `41c0b23e063e4e6513a9bc5463a30f96b04970d3`.
- Objectif : faciliter l'usage local du Board en listant les délibérations persistées et en permettant leur sélection directe.
- Livraison : panneau actualisable dans l'interface, sélection d'un dossier existant et ouverture de sa vue détaillée.
- Sécurité : rendu des champs distants avec `textContent` ; aucune modification des contrôles d'autorisation.
- Tests ajoutés : `tests/test_dev057_board_deliberation_picker.py`.
- Validation : CI à exécuter sur la PR ; aucune exécution locale revendiquée.
- Limites : ne crée pas de délibération et ne déclenche aucune action d'analyse ou d'exécution.
- Prochaine action : vérifier la CI puis poursuivre les parcours V1 Board.

---

# État courant — 2026-12-30 — DEV-056 kill switch local et STOP global

- `main` vérifiée : `fefb023` (DEV-053 fusionnée via PR #67).
- Branche : `ai/PHASE-DEV-056-kill-switch`.
- Tâche : PHASE-DEV-056 — interrupteur d'arrêt persistant GLOBAL/ROLE/TASK, journal des transitions, lecture fail-closed (roadmap PHASE 11), strictement offline.
- Livraison : `src/aladdino/governance/kill_switch.py`, `tests/test_dev056_kill_switch.py` (15 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 637 passed, 1 skipped (81.57 s).
- Périmètre : aucun socket, TLS, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — DEV-053 bornes de taille et profondeur des enveloppes

- `main` vérifiée : `e4f660f` (DEV-052 fusionnée via PR #66).
- Branche : `ai/PHASE-DEV-053-envelope-limits`.
- Tâche : PHASE-DEV-053 — bornes size/depth/items des enveloppes ALADDINO LINK (scénario adverse PHASE 11), strictement offline.
- Livraison : `src/aladdino/protocol/envelope.py` (`MAX_ENVELOPE_BYTES`, `MAX_PAYLOAD_DEPTH`, `MAX_PAYLOAD_ITEMS`), `tests/test_dev053_envelope_limits.py` (7 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 622 passed, 1 skipped (81.57 s).
- Périmètre : contractuel uniquement ; aucun socket, TLS, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — DEV-052 mapping tickets vers TASK/RESULT LINK

- `main` vérifiée : `fa6b440` (PR #57 et #58 fusionnées), puis `24860e7` (PR #65 AUDIT-001) après réconciliation sur la branche.
- Branche : `ai/PHASE-DEV-052-task-mapping`.
- Tâche : PHASE-DEV-052 — mapping des tickets DEV-034 vers messages LINK `TASK`/`RESULT` avec validation de sortie (roadmap PHASE 9), strictement offline.
- Livraison : `src/aladdino/adapters/task_mapping.py`, `tests/test_dev052_task_mapping.py` (12 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 615 passed, 1 skipped (81.82 s).
- Périmètre : aucun socket, TLS, secret, déploiement ni activation LINK ; un `RESULT` producteur reste un `SELF_REPORT` non exécutable.

---

# État courant — 2026-12-30 — AUDIT-001 brief produit en revue

- Branche : `ai/AUDIT-001-product-brief-draft`, créée depuis `main` @ `fa6b440998f69a22f8cf0c4c8297af097d3171b6`.
- Livrable : `docs/PRODUCT_BRIEF.md`, brouillon consolidé à partir de la roadmap fondatrice et de l'architecture existante.
- Statut : prêt pour revue propriétaire ; la roadmap source reste PROPOSITION / NON APPROUVÉE.
- Décisions ouvertes : confirmation de la vision, des utilisateurs, des parcours, des priorités V1, des intégrations et des objectifs mesurables.
- Aucun GO supplémentaire : pas de transport connecté, source externe, transaction, secret de production ou déploiement.
- Prochaine action : revue propriétaire du brief ; clôture AUDIT-001 uniquement après confirmation explicite.

---

# État courant — 2026-12-30 — DEV-045 reproduction de délibération

- Branche : `ai/PHASE-DEV-045-deliberation-reproduction`, issue de `main` @ `64f9752` (fusion PR #56).
- Tâche : PHASE-DEV-045 — couverture de la ligne roadmap §4 « Reproduction d'une délibération passée ».
- Livraison : `src/aladdino/orchestration/board_reproduction.py` (`reproduce_deliberation`) ; endpoint `GET /api/deliberations/<id>/reproduce` ; tests offline dédiés.
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 540 passed (81.35 s).
- Périmètre : offline uniquement ; aucun réseau, socket, secret, déploiement ou activation LINK.

---

# État courant — 2026-12-30 — DEV-051 matrice de tests de sécurité et rapport

- Branche : `ai/PHASE-DEV-051-test-matrix`, issue de `origin/ai/phase1-ci-green-2026-12-30` (`851296a`, DEV-046 à DEV-050 fusionnés).
- Tâche : PHASE-DEV-051 — livrables PHASE 11 `security/TEST_MATRIX.csv` et `security/SECURITY_REPORT.md`.
- Livraison : matrice menace → contrôle → test → preuve → owner (33 lignes) et rapport de synthèse non signé.
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 596 passed, 1 skipped (80.75 s).
- Périmètre : documentaire uniquement ; aucun socket, réseau, secret ni déploiement.

---

# État courant — 2026-12-30 — DEV-050 stockage d'artefacts adressé par contenu

- Branche : `ai/PHASE-DEV-050-artifact-store`, issue de `origin/ai/phase1-ci-green-2026-12-30` (`f6cc6f5`, DEV-046 à DEV-049 fusionnés).
- Tâche : PHASE-DEV-050 — stockage d'artefacts adressé par contenu (roadmap PHASE 4), strictement offline.
- Livraison : `src/aladdino/storage/artifact_store.py` (`ArtifactStore`, URI `artifact://sha256/...`, vérification au hit), `tests/test_dev050_artifact_store.py` (11 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 596 passed, 1 skipped (80.34 s).
- Périmètre : aucun socket, réseau, secret ni déploiement.

---

# État courant — 2026-12-30 — DEV-049 anti-rejeu HELLO persistant

- Branche : `ai/PHASE-DEV-049-hello-anti-replay`, issue de `origin/ai/phase1-ci-green-2026-12-30` (`082a1fa`, DEV-046/047/048 fusionnés).
- Tâche : PHASE-DEV-049 — anti-rejeu HELLO persistant (PHASE0-006 §12.8), strictement offline.
- Livraison : `src/aladdino/protocol/hello_nonce.py` (`HelloNonceStore`, `nonce_hash`), `tests/test_dev049_hello_anti_replay.py` (10 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 586 passed (80.72 s) ; un test réseau préexistant a échoué une fois puis est repassé (relance complète verte).
- Périmètre : aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — DEV-048 retry borné et DLQ locale LINK

- Branche : `ai/PHASE-DEV-048-link-dlq`, issue de `origin/ai/phase1-ci-green-2026-12-30` (`03db0fd`, DEV-046 et DEV-047 fusionnés).
- Tâche : PHASE-DEV-048 — retry borné, backoff avec jitter et DLQ locale (roadmap §7), strictement offline.
- Livraison : `src/aladdino/protocol/dlq.py` (`LinkErrorCode`, `decide_retry`, `compute_backoff_seconds`, `DeadLetterQueue`), `tests/test_dev048_link_dlq.py` (20 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 576 passed (81.06 s).
- Périmètre : aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — DEV-047 parsing JSON strict

- Branche : `ai/PHASE-DEV-047-strict-json`, issue de `origin/ai/phase1-ci-green-2026-12-30` (`3ad733f`, DEV-046 fusionné).
- Tâche : PHASE-DEV-047 — refus des clés JSON dupliquées et des constantes non finies (scénario adverse PHASE 11).
- Livraison : `src/aladdino/protocol/canonical.py` (`parse_strict_json`, `DuplicateJsonKeyError`), lecture des corps JSON de l'API via parseur strict, `tests/test_dev047_strict_json.py` (8 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 556 passed (80.80 s).
- Périmètre : offline uniquement ; aucun socket, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — DEV-046 négociation de capacités (PHASE 8)

- Branche : `ai/PHASE-DEV-046-capability-negotiation`, empilée sur la stabilisation CI (PR #57, HEAD `9488d29`).
- Tâche : PHASE-DEV-046 — négociation pure de capacités et types de messages (roadmap PHASE 8), sans transport.
- Livraison : `src/aladdino/protocol/negotiation.py` ; `tests/test_dev046_capability_negotiation.py` (15 tests).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 548 passed (79.50 s).
- Périmètre : offline uniquement ; aucun socket, TLS, certificat réel, secret, déploiement ni activation LINK.

---

# État courant — 2026-12-30 — stabilisation CI post-DEV-044

- main : `64f9752` (fusion PR #56, DEV-044).
- Tâche active : stabilisation CI — alignement de deux assertions de tests sur les implémentations courantes.
- Branche : `ai/phase1-ci-green-2026-12-30` (PR #57).
- Livraison : `tests/test_dev037_operations_audit.py` (entrée `trace Bearer abc123`, assertion `trace Bearer [REDACTED]`) et `tests/test_dev044_board_aggregation.py` (ordre `source_opinion_ids` conforme à `select_active_opinions`).
- Validation locale : `python -m pytest tests/ --tb=short -o addopts=""` — 533 passed (79.80s).
- CI GitHub PR #57 : `Run pytest suite` SUCCESS ; `Verify task handoff files` FAILURE avant mise à jour des fichiers de transmission.
- Périmètre : tests uniquement ; aucun code applicatif modifié ; aucun merge, aucun réseau/LINK, aucun secret, aucun déploiement.

---

# État courant — 2026-12-30 — développement DEV-044

- main : 365298933c441d5ebcac33c151746b891617bdd8 (fusion humaine PR #55).
- Tâche active : PHASE-DEV-044 — intégrité de l'agrégation Board.
- Branche : ai/PHASE-DEV-044-board-aggregation-integrity.
- Livraison : contrôle de l'unicité des analystes, de l'appartenance à la délibération, de l'espace de résultats probabilistes et conservation des challenges itérables.
- Validation : CI GitHub attendue ; aucune exécution locale revendiquée.
- Périmètre : pas de merge, pas de modification directe de main, pas d'activation LINK ou de transport connecté.

---

# État courant — 2026-12-30 — réconciliation post-PR #53 / préparation PHASE1-003

- `main` vérifiée : `d4cedfca00c3b5f2bcae4e5136ae959a9a5e1068` (merge PR #53, base précédente `a2a6c8e`, HEAD PR `fdeb52d`).
- **PHASE1-001 :** code/tests intégrés dans `main` par PR #53 ; clôture formelle en attente de confirmation CI finale sur le HEAD fusionné.
- **PHASE1-002 :** code/tests intégrés à la même livraison via PR #54 empilée puis PR #53 ; `security_guard.py` et `AuditJournal.record` expurgent les valeurs sensibles avant persistance.
- **Tests :** HUMAIN rapporte `511 passed in 79.69s` après correction de l'assertion historique dans `test_dev037_operations_audit.py` (FACT_REPORTED). Le dernier run GitHub observé avant cette correction finale échouait sur cette assertion ; le HEAD fusionné doit encore obtenir une CI verte pour preuve indépendante.
- **PHASE1-003 :** préparation offline consignée dans `docs/PHASE1/PHASE1_003_OFFLINE_READINESS.md`. Spécification détaillée existante réutilisée ; revue MAIN-AUDIT et décision HUMAIN requises avant les prochaines tranches.
- **Garde-fous :** aucune modification directe de `main`, aucun merge par MAIN-LEAD, aucun socket/transport connecté, aucun certificat ou secret réel, aucun déploiement. LINK reste OFF.

---

# État courant — 2026-12-29 — PHASE1-001 en cours

- `main` vérifiée via API GitHub : merge commit `a2a6c8e` ; le commit de la branche Phase 1 sémantique est `61eb9e4` (PR #52 fusionnée).
- **Tâche active :** PHASE1-001 — contrat sémantique d'orchestration & validation des états.
- **Branche de travail :** `ai/phase1-001-task-lifecycle-implementation`, créée depuis `main`.
- **Livraison en cours :** erreurs de transition normalisées, validation stricte des statuts, idempotence d'une répétition du même état et tests des transitions/dépendances/cycles/reprise.
- **Tests :** ajoutés, non exécutés localement par MAIN-LEAD ; résultat CI en attente.
- **Limites :** aucune action sur `main`, aucun merge, aucun réseau/LINK/socket/secret/déploiement.

---

# État courant — 2026-12-28 — PHASE0-001 : réconciliation post-PR #48

- `origin/main` vérifiée : `e69a0b8b67f0a46b43479fa100ad8dba8b787f24` (merge PR #48).
- PR #44 (`a1694d9`), PR #45 (`6a3da94`), PR #46 (`210dc94`), PR #47 (`26a144c`) et PR #48 (`e69a0b8`) : fusionnées sur `main`.
- WL-001..WL-003 : `MEASURED` sur fixtures synthétiques/offline (DEC-0018, `FACT_REPORTED`, non indépendamment vérifiés par MAIN-AUDIT) ; `WL-004..WL-005` `NOT_MEASURED` ; `METRICS_BASELINE.csv` non modifié.
- Tests rapportés (PR #48) : `40 passed` (ciblé WL/risque) et `501 passed` (suite complète).
- `PHASE0-001` reste `IN_PROGRESS` ; `Phase 1` reste `BLOCKED` ; `MAIN-AUDIT` reste `DRAFT / NOT_SIGNED` ; `Q-02` reste `OPEN`.
- Garde-fous : aucun appel réseau, endpoint modèle, secret, donnée de production, socket, déploiement, merge ou modification directe de `main` par MAIN-LEAD.
- Prochaine action : revue et signature indépendante `MAIN-AUDIT` sur le dossier `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md`.

# État courant — 2026-12-28 — DEV-043 livrée (risque quantitatif §6 complet)

- `main` : `25283703c5431b271598917349fb285b7651adfc` (fusion PR #41 le 2026-12-28 12:30:21 UTC ; HEAD PR `b9ec79a` ; base `bec5e95` ; fusion PR #40 le 2026-12-28 12:21:48 UTC ; HEAD PR `f783bfa` ; base `5fc31e9` ; fusion PR #39 le 2026-12-28 11:47:35 UTC ; HEAD PR `31d252a` ; base `c904584` ; fusion PR #38 `c904584` le 2026-12-28 11:35:41 UTC ; fusion PR #37 `0684bdd` le 2026-12-28 11:30:47 UTC ; fusion PR #36 `729280d` le 2026-12-28 11:19:15 UTC ; fusion PR #35 `f3c4e2d` le 2026-12-21 19:23:48 UTC ; fusion PR #34 `de87ce4` le 2026-12-21 19:13:52 UTC ; fusion PR #33 `9dadc5c` le 2026-12-21 18:50:32 UTC ; fusion PR #32 `997e98f` le 2026-12-21 11:04 UTC).
- PR #39 : fermée, fusionnée ; branche distante `ai/PHASE-DEV-042-post-merge-reconcile-38` supprimée. Travail DSH = **PHASE-DEV-041** (renuméroté après revue) ; `docs/DEV/PHASE-DEV-037.md` intact (Console Operations & Audit, DONE, PR #13, merge `18dc7fa`).
- Tests locaux exécutés le 2026-12-21 : sur `main` fusionnée (`997e98f`) `python -m pytest tests --tb=short -o addopts=""` → **490 passed, 0 failed** en 96,77 s ; ré-exécutés sur la branche de réconciliation DEV-042 → **490 passed** en 95,35 s (Windows, Python 3.12.10, pytest 9.1.1). Suite ciblée DEV-041 : 54 passed.
- DEV-037 à DEV-041 : DONE et intégrées dans `main` (PR #13/#14/#15/#16/#32 ; merges `18dc7fa`, `f3d4f85`, `0060710`, `997e98f`). PHASE0-006/007/008 : PR #20/#21/#22/#23 fusionnées (`145ead4`, `e194c05`, `c185b74`, `6193c41`).
- DEV-042 (réconciliation documentaire post-merge) : **DONE** — PR #33 fusionnée par l'humain le 2026-12-21 18:50:32 UTC (merge `9dadc5c`, HEAD PR `3d9a7f5`, base `997e98f`) ; aucun changement de code applicatif. CI run `50797814050` SUCCESS sur `876c3db` (Verify task handoff files + Run pytest suite) ; CI verte sur `3d9a7f5` (mêmes jobs). Réconciliation post-fusion PR #33 : PR #34 fusionnée par l'humain le 2026-12-21 19:13:52 UTC (merge `de87ce4`, HEAD PR `fe4e454`, base `9dadc5c`), branche distante supprimée ; CI verte sur `fe4e454` (mêmes jobs). Réconciliation post-fusion PR #34 : PR #35 fusionnée par l'humain le 2026-12-21 19:23:48 UTC (merge `f3c4e2d`, HEAD PR `f780bc7`, base `de87ce4`), branche distante supprimée ; CI verte sur `f780bc7` (mêmes jobs). Réconciliation post-fusion PR #35 : PR #36 fusionnée par l'humain le 2026-12-28 11:19:15 UTC (merge `729280d`, HEAD PR `b18ed25`, base `f3c4e2d`), branche distante supprimée ; CI verte sur `b18ed25` (mêmes jobs). Réconciliation post-fusion PR #36 : PR #37 fusionnée par l'humain le 2026-12-28 11:30:47 UTC (merge `0684bdd`, HEAD PR `7d3247e`, base `729280d`), branche distante supprimée ; CI verte sur `7d3247e` (mêmes jobs). Réconciliation post-fusion PR #37 : PR #38 fusionnée par l'humain le 2026-12-28 11:35:41 UTC (merge `c904584`, HEAD PR `b013701`, base `0684bdd`), branche distante supprimée ; CI verte sur `b013701` (mêmes jobs). Réconciliation post-fusion PR #38 : PR #39 fusionnée par l'humain le 2026-12-28 11:47:35 UTC (merge `5fc31e9`, HEAD PR `31d252a`, base `c904584`), branche distante supprimée ; CI verte sur `31d252a` (mêmes jobs). Réconciliation post-fusion PR #39 : PR #40 fusionnée par l'humain le 2026-12-28 12:21:48 UTC (merge `bec5e95`, HEAD PR `f783bfa`, base `5fc31e9`) ; CI verte sur `f783bfa` (mêmes jobs) ; branche distante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` non supprimée (`delete_branch_on_merge=false`). Réconciliation post-fusion PR #40 : PR #41 fusionnée par l'humain le 2026-12-28 12:30:21 UTC (merge `2528370`, HEAD PR `b9ec79a`, base `bec5e95`), branche distante `ai/PHASE-DEV-042-post-merge-reconcile-40` supprimée ; 0 revue ; CI verte sur `b9ec79a` après relance (première tentative : 1 test en échec, 489 passed ; relance : 490 passed). Réconciliation post-fusion PR #41 : PR #42 ouverte (branche `ai/PHASE-DEV-042-post-merge-reconcile-41`, HEAD `523dc6e`, base `2528370`).
- DEV-043 (risque quantitatif §6 complété) : DONE — `parametric_var_cvar`, `monte_carlo_var_cvar` (seed déterministe) et `stress_test` (chocs additifs par scénario) dans `src/aladdino/engines/portfolio.py` ; 6 tests dédiés (`tests/test_dev043_risk.py`) ; ciblé `test_dev043_risk.py` + `test_dev023_engines.py` : 35 passed. Mode développement actif : auto-fusion des PR après CI verte (règles finales de protection remises à la fin, à la demande de l'humain).
- Fichiers modifiés par DEV-042 (8, documentation uniquement) : `PROJECT_STATE.md`, `TASKS.md`, `docs/AI_HANDOFF.md`, `docs/DEV/PHASE-DEV-041.md`, `docs/00_BASELINE/ROADMAP_COVERAGE.md`, `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `docs/00_BASELINE/OPEN_QUESTIONS.md`, `docs/00_BASELINE/DECISIONS.md`. `AGENTS.md` non modifié.
- PHASE0-001 : IN_PROGRESS. Collectes locales toujours FACT_REPORTED ; reproduction indépendante et revue MAIN-AUDIT encore requises. Brouillon MAIN-AUDIT `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_DRAFT.md` : DRAFT / NOT_SIGNED.
- Q-03/Q-05 approuvées (DEC-0012/0013), précisées par DEC-0014 ; aucune vérification indépendante de l'inventaire n'en découle.
- Q-06 fermée par DEC-0022 ; Polymarket/RPC/Bubblemaps OFFLINE ONLY (DEC-0017), aucun appel réseau réel autorisé en Phase 0.
- WL-001 à WL-005 : `NOT_MEASURED` ; mesures autorisées uniquement sur entrées synthétiques figées (DEC-0018, protocole approuvé).
- Threat model : approuvé par HUMAIN comme référence pour Phase 0 (DEC-0019, 8 risques résiduels acceptés) ; revue MAIN-AUDIT non signée.
- Phase 1 bloquée jusqu'à clôture et approbation formelles de Phase 0. Aucun GO LINK, socket, certificat réel ou déploiement (DEC-0020/0021).
- Q-02 (`main` protection) : **OPEN** — constat API GitHub du 2026-12-28 (après 12:00 UTC) : `protected=true` ; nouveau ruleset `Protection main - DEV` (id 30700178, `enforcement=active`, créé le 2026-12-28T11:59:58Z, `include=[~DEFAULT_BRANCH]`, `exclude=[]`, `bypass_actors=[]`) applique à `main` : `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `dismiss_stale_reviews_on_push=true`, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` strict (`AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`) ; `GET /rules/branches/main` retourne ces 4 règles. Ancien ruleset `MAIN` (30158423) toujours actif mais `include=[]`. Protection effective partielle : résolution des conversations non activée, 0 approbation requise ; revue humaine et vérification indépendante attendues. PR #39 fusionnée (merge `5fc31e9`, HEAD `31d252a`, base `c904584`) pour clore la chaîne de réconciliation. PR #40 (branche `ai/PHASE-DEV-042-q02-recheck-2026-12-28`, HEAD `f783bfa`, base `5fc31e9`) : **fusionnée** le 2026-12-28 12:21:48 UTC (merge `bec5e95`) par `aladdinobywhiterock`, 0 revue ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `f783bfa` ; branche distante non supprimée (`delete_branch_on_merge=false`) ; fusion effectuée alors que `mergeable_state=blocked` (cause du blocage non prouvée). PR #41 (branche `ai/PHASE-DEV-042-post-merge-reconcile-40`, HEAD `b9ec79a`, base `bec5e95`) : **fusionnée** le 2026-12-28 12:30:21 UTC (merge `2528370`) par `aladdinobywhiterock`, 0 revue ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `b9ec79a` après relance ; branche distante supprimée (`head_ref_deleted`).
- MAIN-LEAD ne peut pas exécuter les agents installés sur le poste local ; HUMAIN doit transmettre leurs rapports et celui de MAIN-AUDIT pour qualification.

---

> **Archive historique.** Tout le contenu ci-dessous est conservé comme trace ; les statuts, HEAD et actions qu'il décrit sont périmés et ne doivent pas être utilisés comme état courant. L'état canonique est le résumé en tête de fichier.

---

# État courant — 2026-12-18 — décisions humaines / PHASE0-001

- `main` vérifiée : `bdc5d6a46fd59105b7f463a9db9130e71ee7e748` (fusion PR #25).
- Branche documentaire active : `ai/PHASE0-001-record-human-decisions-2026-12-18`, issue de ce HEAD.
- Décisions humaines complémentaires DEC-0014 à DEC-0021 consignées dans `docs/00_BASELINE/DECISIONS.md`.
- Q-03/Q-05 restent décidées par DEC-0012/0013 ; Q-06 reste ouverte pour les conditions contractuelles et toute ingestion réelle.
- OPS-001 : correction de la coquille intégrée dans cette branche ; PR #2 historique fermée comme obsolète, sans merge ; correction utile reprise dans la PR #26.
- PHASE0-001 reste IN_PROGRESS : reproduction indépendante, rapport DeepSeekHarness, revue MAIN-AUDIT, inventaire permissions/zones/réseau, vérification des dépôts et revue du threat model restent attendus.
- PHASE0-006 reste PROPOSED. Phase 1 reste bloquée jusqu'à clôture formelle de Phase 0.
- Aucun test applicatif local exécuté par MAIN-LEAD ; aucun changement de `main`, aucun merge ni déploiement effectué.

---

# Mise à jour opérationnelle — 2026-12-18 — DEV-040

- `main` observée à `f3d4f85ce358f39f0363bbb27ea524b7ba9d83d9` après intégration de DEV-037/038/039.
- DEV-040 est ouverte sur `ai/PHASE-DEV-040-board-review-persistence`, issue de main.
- Première tranche implémentée : persistance SQLite append-only de FactCheck/RiskReview dans BoardStore et tests de round-trip/contraintes.
- API authentifiée, audit, enrichissement des vues et validation restent à faire.
- Aucun test local exécuté par MAIN-LEAD ; aucun merge, changement de main ou déploiement.

---

# État opérationnel — 2026-12-18 (mise à jour DEV-039)

## GitHub / intégration
- main reste à f658e160fe91e9c6082929672c1daf07274c6afe (DEV-036). Aucun changement canonique effectué par MAIN-LEAD.
- PR #14 / DEV-038 est fusionnée dans la branche DEV-037, commit 96293ebdbb4069b5ee717173ecf9d68ae0c71e60 ; branche DEV-038 supprimée selon le retour utilisateur.
- PR #13 reste ouverte vers main, tête 96293eb... ; elle agrège DEV-037 + DEV-038.
- CI PR #13 sur cette tête : run 50284637255 SUCCESS ; contrôle des fichiers et pytest SUCCESS.
- Les validations locales 425 (DEV-037) et 428 (DEV-038) sont rapportées par l'utilisateur/DSH et ne sont pas des exécutions MAIN-LEAD.

## Tâche active — DEV-039
- Branche ai/PHASE-DEV-039-role-unavailable-retry, base 96293eb...
- File SQLite durable et idempotente pour ROLE_UNAVAILABLE, claim atomique avec lease/token de fencing, récupération des leases expirés, backoff exponentiel borné, budget de tentatives, audit et endpoints de consultation/traitement.
- Le traitement est explicite via endpoint protégé ; aucun worker de fond, aucune exécution implicite et aucun fallback de rôle.
- PR #15 ouverte sur la branche DEV-037/038. Validation DSH sur HEAD 6e305e5 : 13 tests ciblés et 439 tests complets réussis ; diff-check propre, working tree propre. Correctif de fencing : une perte de lease est auditée (`ROLE_RETRY_LEASE_LOST`) sans interrompre les autres retries du lot. CI GitHub sur 6e305e5 encore à confirmer.

## Garde-fous inchangés
- main et déploiement ne sont pas modifiés sans GO humain spécifique.
- MAIN-LEAD n'affirme pas avoir exécuté les tests locaux ; séparer les rapports DSH et les résultats CI indépendants.
- HUMAIN gouverne ; ORCHESTRATOR reste limité aux opérations typées autorisées.

---

# ALADDINO 2.0 — État courant du projet

> Synthèse actualisée le 2026-12-18 pendant DEV-038. Le registre canonique est `TASKS.md`; le journal historique est `docs/AI_HANDOFF.md`.

## État Git vérifié
- Dépôt : `aladdinobywhiterock/ALADDINO-2.0`.
- Branche canonique : `main`.
- HEAD main vérifié : `f658e160fe91e9c6082929672c1daf07274c6afe` — merge commit PR #12 (DEV-036). PR #13/DEV-037 est validée mais non fusionnée.
- Comparaison GitHub : `main` est le HEAD fourni et vérifié par recherche de commits ; DEV-037 est préparée sur une branche dédiée issue de ce SHA.
- PR #12 : fusionnée selon le compte rendu de session ; le merge commit a été retrouvé dans l'historique GitHub.
- PR ouverte observée : #2 OPS-001 ; à recontrôler avant toute action.
- Branche DEV-037 : `ai/PHASE-DEV-037-operations-audit-ui` (PR #13 ouverte, CI verte, non fusionnée).\n- Branche DEV-038 : `ai/PHASE-DEV-038-board-role-views`, empilée sur DEV-037.
- Aucun merge, déploiement ou changement de `main` effectué par la présente préparation.

## État produit / technique
- Dernière phase terminée : DEV-036 — routage effectif des tickets 1M/2M.
- Preuve locale rapportée par DSH : `421 passed` ; MAIN-LEAD n'a pas réexécuté la suite.
- DEV-036 : `Ticket.owner` transmis en `preferred_role`, validation serveur, refus des IDs agent fournis par le client, réservation atomique, persistance de `assigned_role`.
- UI actuelle : tableau de bord, Operations, Audit, agents, tâches, exécutions, messages/décisions, modèles, erreurs, validations humaines, Board, GO et nœuds.
- Audit : console dédiée Operations/Audit, filtres, pagination stable et expurgation serveur (DEV-037). Tests locaux rapportés par l'utilisateur : 425 passed ; CI GitHub Actions run #50 : tous les jobs SUCCESS. PR #13 reste ouverte et non fusionnée.
- Auth UI : le mécanisme existant injecte `X-Node-Token` via `fetch`; DEV-037 n'ajoute aucun stockage de token ni action protégée. Ne jamais recopier le token dans l'URL, les logs ou les exports.
- Board : vues Red Team / Fact-Checker / Risk Officer ajoutées sur DEV-038 ; challenges et claims exposés. FactCheck/RiskReview formels ne sont pas encore persistés et sont explicitement signalés comme absents.

## Tâche active
- DEV-038 — Board Red Team / Fact-Checker / Risk Officer.
- Statut : IN_PROGRESS — code et tests ajoutés sur GitHub ; CI en attente.
- Branche : `ai/PHASE-DEV-038-board-role-views`, empilée sur DEV-037.
- Fiche : `docs/DEV/PHASE-DEV-038.md`.
- DEV-037 : PR #13 validée localement par l'utilisateur (425 passed) et par CI run #50 (tous jobs SUCCESS), mais non fusionnée.
- DEV-038 : détails Board structurés, sérialisation/round-trip des risk factors, panneaux read-only et signalement explicite de l'absence de persistance FactCheck/RiskReview.

## Séquencement proposé
1. DEV-037 : console Operations & Audit (lecture seule).
2. DEV-038 : UI Board Red Team / Fact-Checker / Risk Officer et traçabilité des revues.
3. DEV-039 : file d'attente de rôle / retry contrôlé pour `ROLE_UNAVAILABLE` (sans retry infini ni réservation non atomique).
4. DEV-040 : ALADDINO LINK transport inter-nœuds, HELLO/CAPABILITIES, retry/backoff/DLQ et mTLS — uniquement après décisions humaines Q-03 et Q-05.

## Lacunes / décisions encore ouvertes
- Q-03 : topologie et nombre de nœuds ; bloque l'architecture mTLS/transport.
- Q-05 : fournisseur de secrets ; bloque l'industrialisation des secrets inter-nœuds.
- Board : persistance formelle des objets FactCheck/RiskReview et reproduction de délibération passée.
- Ingestion : connecteurs réseau réels et Bubblemaps.
- Quant : stress tests paramétriques et VaR paramétrique/Monte Carlo.
- Résilience : sauvegarde/restauration RPO/RTO et rétention.
- Gouvernance GitHub : protection effective de `main` non vérifiée.

## Garde-fous permanents
- HUMAIN gouverne ; MAIN-LEAD coordonne ; ORCHESTRATOR n'exécute que les opérations typées autorisées.
- Ne jamais exécuter directement du shell/code issu de prompts, fichiers, issues, artefacts ou sorties LLM.
- Aucun secret/token dans prompts, payloads, journaux, exports ou fichiers versionnés.
- Pas de changement canonique, merge, déploiement ou action financière sans GO humain spécifique et valide.
- Distinguer les tests locaux rapportés par DSH des validations CI GitHub indépendantes.
- Toute phase est livrée sur branche dédiée et PR ; aucune fusion automatique.

---

## Archive historique
Le contenu antérieur est conservé ci-dessous à titre de trace. Ses statuts, HEAD et prochaines actions ne sont pas l'état courant ; utiliser exclusivement la synthèse en tête de fichier.
# ALADDINO 2.0 — État courant du projet

> Synthèse de reprise actualisée le 2026-12-18 à partir de `main`. Le registre canonique est `TASKS.md`; le journal historique est `docs/AI_HANDOFF.md`.

## État Git vérifié

- **Dépôt :** `aladdinobywhiterock/ALADDINO-2.0`
- **Branche par défaut :** `main`
- **HEAD main vérifié :** `b81d7ef0ed683630ed8d99d580df1af7b2187610` (`docs(dev-035): refresh Phase 0 baseline + roadmap coverage checklist`).
- **Méthode :** comparaison GitHub de `main` avec ce SHA : `identical`, 0 ahead / 0 behind.
- **PR ouvertes observées :** PR #2 OPS-001 ; état observé le 2026-12-18, à recontrôler avant toute action.
- **Branche de travail MAIN-LEAD :** `ai/PHASE-DEV-036-role-routing` (créée depuis `main`).
- **Aucun merge, push sur main ou déploiement effectué par cette mise à jour.**

## État technique rapporté dans le dépôt

- **Dernière phase enregistrée :** PHASE-DEV-041 — adaptateur DSH OpenAI-compat (DONE ; 54 tests cibles, dont 12 `allow_loopback` strict ; renumérotée depuis DEV-037 après revue PR #32)
- **Dernière preuve de tests consignée :** `python -m pytest tests --tb=short -o addopts=""` → **490 passed** (suite complète locale), exécutée le 2026-12-21.
- **Socle :** API locale, orchestration, Board, ingestion offline, moteurs quantitatifs, GO/allowlist, identité de nœuds, middleware `X-Node-Token`, sandbox et audit, tickets structurés MAIN-LEAD vers 1M/2M.
- **Limite majeure levée en DEV-036 :** `TicketDispatcher.dispatch()` transmet `Ticket.owner` comme `preferred_role`, le serveur valide le rôle et refuse tout `agent_id` client, la réservation est atomique et `assigned_role` est persisté/exposé.
- **Roadmap coverage :** fichier `docs/00_BASELINE/ROADMAP_COVERAGE.md` réconcilié par DEV-042 (DONE, PR #33 fusionnée `9dadc5c`, réconciliation post-fusion PR #34 fusionnée `de87ce4`, PR #35 fusionnée `f3c4e2d`, PR #36 fusionnée `729280d`, PR #37 fusionnée `0684bdd`, PR #38 fusionnée `c904584`, PR #39 fusionnée `5fc31e9`, PR #40 fusionnée `bec5e95` (HEAD PR `f783bfa`), PR #41 fusionnée `2528370` (HEAD PR `b9ec79a`), `main` @ `2528370` ; preuves tests 490 passed sur `997e98f` / branche DEV-042).
- **Tâche de réconciliation :** DEV-042 — **DONE**, PR #33 fusionnée par l'humain (`9dadc5c`), PR #34 fusionnée (`de87ce4`), PR #35 fusionnée (`f3c4e2d`), PR #36 fusionnée (`729280d`), PR #37 fusionnée (`0684bdd`), PR #38 fusionnée (`c904584`), PR #39 fusionnée (`5fc31e9`), PR #40 fusionnée (`bec5e95`, HEAD PR `f783bfa`, base `5fc31e9`), PR #41 fusionnée (`2528370`, HEAD PR `b9ec79a`, base `bec5e95`) ; aucun code applicatif modifié. Constat Q-02 actualisé consigné par la PR #40 fusionnée (HEAD `10ab7fd`/`ad30f3b`/`f783bfa`) ; réconciliation post-fusion PR #40 consignée par la PR #41 fusionnée.
- **Prochaine tâche recommandée :** aucune nouvelle phase ouverte sans arbitrage humain ; PHASE0-001 reste IN_PROGRESS et la clôture de Phase 0 n'est pas autorisée.
- **Fiches DEV :** DEV-037 Console Operations & Audit (DONE, PR #13 `18dc7fa`), DEV-038 Board specialist views (DONE, PR #14/#13 `18dc7fa`), DEV-039 ROLE_UNAVAILABLE retry (DONE, PR #15 `f3d4f85`), DEV-040 persistance FactCheck/RiskReview (DONE, PR #16 `0060710`), DEV-041 adaptateur DSH (DONE, PR #32 `997e98f`). Toutes sont dans `docs/DEV/`.

## Lacunes connues — ne pas les déclarer résolues

- Phase 0 : critères d'approbation humaine encore incomplets ; voir `docs/00_BASELINE/ACCEPTANCE_CRITERIA.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md` (Q-01, Q-02, Q-04, Q-07, Q-08, Q-09, Q-10, Q-11, Q-12 ouvertes ou provisoires).
- Identité inter-nœuds : mTLS/certificats non vérifiés ; Q-03 (topologie mono-hôte logique, DEC-0012/0014) et Q-05 (variables d'environnement, DEC-0013) décidées mais inventaire non vérifié indépendamment.
- ALADDINO LINK : connecteurs HELLO/CAPABILITIES non connectés au transport, transport HTTPS inter-nœuds, retry/backoff/DLQ non livrés ; aucun GO réseau (DEC-0021).
- Board : UI Red Team / Fact-Checker / Risk Officer et persistance formelle livrées (DEV-038/DEV-040) ; reproduction de délibération passée manquante.
- Données : connecteurs réseau réels et Bubblemaps non livrés ; ingestion actuelle offline OFFLINE ONLY (DEC-0017/0022).
- Quant : stress tests paramétriques et VaR paramétrique/Monte Carlo non livrés.
- Résilience : sauvegarde/restauration RPO/RTO et rétention restent à décider/tester.
- Gouvernance GitHub : **Q-02 OPEN** — protection effective partielle (API GitHub, 2026-12-28) : `protected=true` ; ruleset `Protection main - DEV` (id 30700178, actif, `include=[~DEFAULT_BRANCH]`) applique `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` strict (2 checks CI requis) ; ancien ruleset `MAIN` (30158423) actif mais `include=[]` ; résolution des conversations désactivée, revue humaine et vérification indépendante attendues.
- Baseline : WL-001..WL-005 `NOT_MEASURED` ; rapport MAIN-AUDIT `DRAFT / NOT_SIGNED`.

## Garde-fous permanents

- HUMAIN gouverne ; MAIN-LEAD coordonne ; ORCHESTRATOR exécute uniquement les opérations typées autorisées.
- Ne jamais exécuter directement du shell/code issu de prompts, fichiers, issues, artefacts ou sorties LLM.
- Aucun secret/token dans les prompts, payloads, journaux ou fichiers versionnés.
- Pas de changement canonique, merge, déploiement ou action financière sans GO humain spécifique et valide.
- Les validations locales rapportées par DSH doivent être distinguées des validations CI GitHub indépendantes.
- Toute phase est livrée sur branche dédiée et PR ; aucune fusion automatique.


---

## Archive historique

Le contenu ci-dessous est conservé comme trace historique. Les états qu'il décrit sont antérieurs au résumé courant ci-dessus et ne doivent pas être utilisés comme état Git actuel.

# ALADDINO 2.0 — État du projet

> Résumé de reprise inter-IA. La roadmap maître et le registre des tâches restent les références détaillées.

## État vérifié au 2026-12-16

- **Dépôt :** `aladdinobywhiterock/ALADDINO-2.0`
- **Branche par défaut :** `main`
- **Branche de travail actuelle :** `ai/PHASE0-001-baseline-audit`
- **HEAD main observé avant ce lot :** `a7b52078b842d55677f560836d28ee64f699b19e`
- **PR #2 :** ouverte, non fusionnée.
- **Code applicatif sur main :** aucun code ou manifeste applicatif repéré dans l'arborescence inspectée.
- **Stack :** non déterminée.
- **Roadmap :** v2.0.0 fournie par le propriétaire ; statut PROPOSITION / NON APPROUVÉE.
- **Changelog :** v2.0.0 fourni par le propriétaire ; statut PROPOSITION / NON APPROUVÉE.

## Reprise

- **Tâche active :** `PHASE0-001` — audit de baseline et collecte des preuves locales.
- **Dernier apport :** rapport Antigravity sur un poste Windows 11 ; voir `docs/00_BASELINE/PHASE0-001_LOCAL_COLLECTION_REPORT.md`.
- **Prochaine action :** vérification indépendante des constats locaux, clarification de la topologie, revue MAIN-AUDIT et décisions humaines.
- **Phase actuelle :** Phase 0, IN_PROGRESS.
- **Phase 1 :** BLOCKED jusqu'à validation des critères de sortie Phase 0.
- **Tests :** aucun test applicatif exécuté ; aucun code applicatif présent dans l'arborescence main inspectée.
- **Risques :** un seul poste observé ; Antigravity et DeepSeek Harness partagent hôte/session ; 1,4 GB de RAM libre au relevé (instantané) ; topologie, isolation, réseau, permissions et sources de données restent incomplets.
- **GitHub :** protections de main non vérifiées (lecture API refusée à l'intégration). Ne pas prétendre que main est protégée.

## Fichiers de référence

1. `ROADMAP_ALADDINO_2.0.md` — roadmap maître (proposition).
2. `CHANGELOG_ALADDINO_2.0.md` — historique des modifications de conception.
3. `AGENTS.md` — contrat de travail multi-IA.
4. `TASKS.md` — registre canonique.
5. `docs/00_BASELINE/` — livrables Phase 0, dont `LOCAL_COLLECTION_TASK.md` pour DeepSeekHarness / Antigravity.
6. `docs/AI_HANDOFF.md` — journal append-only.

## Limites d'autorisation

Le travail actuellement engagé porte sur audit, documentation et préparation de PR. Aucune installation, migration, modification des PC, ouverture réseau, création de secret, transaction, merge ou mise en production n'est autorisée par défaut. Toute opération réservée exige un GO humain spécifique et conforme à la roadmap.

## Mise à jour de coordination — 2026-12-16

- Le rapport Antigravity reste une **collecte rapportée** : les sorties brutes ne sont pas jointes et la reproduction indépendante n'est pas terminée.
- Le PC Windows décrit est un **poste observé**, pas encore un PC-A officiellement désigné.
- Les rôles PC-A / PC-B / PC-C, l'existence d'autres machines, le réseau inter-nœuds et la séparation staging/canonique restent UNKNOWN.
- PR #3 reste une proposition de documentation ouverte ; PR #2 reste ouverte ; aucune fusion ni modification de `main` n'est autorisée par cette mise à jour.
- **Action suivante unique :** exécuter la fiche `docs/00_BASELINE/AGENT_HANDOFF_NEXT.md` en lecture seule, puis faire relire les preuves par MAIN-AUDIT.


## Mise à jour — rapport de reproduction Antigravity PHASE0-002

- Rapport reçu et archivé : `docs/00_BASELINE/PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`.
- La seconde collecte reproduit les principales caractéristiques du poste et ajoute les routes IPv4, les adaptateurs virtuels et les limites de mesure VRAM/RAM.
- La RAM disponible a varié de 1,4 GiB à 4,7 GiB entre deux instants ; ce n'est pas une mesure de capacité soutenue.
- Qualification : FACT_VERIFIED par Antigravity pour les observations commandées ; pas encore de revue MAIN-AUDIT.
- DeepSeekHarness n'a pas encore livré sa contre-vérification ; MAIN-AUDIT n'a pas encore rendu sa revue.
- Le poste Windows n'est toujours pas désigné PC-A ; PC-B/PC-C, isolation, règles firewall et rôles des dossiers frères restent UNKNOWN.
- **Prochaine action unique :** obtenir la contre-vérification DeepSeekHarness puis la revue MAIN-AUDIT, sans benchmark ni modification locale.
- PHASE0-001 : IN_PROGRESS ; Phase 1 : BLOCKED ; PR #3 : ouverte et non fusionnée.

## Développement contrôlé — PHASE-DEV-001 (2026-12-16)

- **Branche de travail :** `ai/PHASE-DEV-001-foundation` (issue de `ai/PHASE0-001-baseline-audit` ; `main` intact).
- **Stack retenue sur la base de l'existant inspecté :** Python `3.12.10` (`requires-python >= 3.10`), cœur bibliothèque standard + `pytest 9.1.1` (voir `docs/DEV/COMPONENT_INVENTORY.md` et `docs/DEV/ARCHITECTURE.md`).
- **Dernière tâche dev terminée :** `PHASE-DEV-004` — Interface utilisateur ALADDINO 2.0 (API HTTP locale `127.0.0.1` + console web 8 écrans + confirmations humaines).
- **Branche courante :** `ai/PHASE-DEV-004-web-ui` (chaîne séquentielle `PHASE-DEV-001` → `002` → `003` → `004`).
- **Tests :** `python -m pytest -v tests` → `20 passed in 2.92s`.
- **Prochaine tâche unique recommandée :** revue humaine, octroi des droits de push GitHub (le compte `Vronnie1990` a reçu `403` sur `aladdinobywhiterock/ALADDINO-2.0.git`) puis création/revue des PR séquentielles.
- **Gouvernance :** `PHASE0-001` et `AUDIT-001` restent ouverts ; aucune fusion effectuée sur `main`.

## Mise à jour PHASE-DEV-006 — 79049c7

- **Branche courante :** ai/PHASE-DEV-005-task-runtime
- **Dernier commit code/tests :** 79049c7
- **Dernière tâche dev :** PHASE-DEV-006 — fiabilisation de l'exécution et synchronisation documentaire.
- **Tests :** python -m pytest -v tests → 23 passed in 2.62s.
- **Correction documentaire :** les mentions historiques de i/PHASE-DEV-004-web-ui et de 20 passed décrivent un état antérieur. L'état courant est celui de cette mise à jour ; les preuves historiques sont conservées.
- **Gouvernance :** main intacte ; aucune PR fusionnée ; PHASE0-001 reste IN_PROGRESS ; Phase 1 reste BLOCKED.
## Complément PHASE-DEV-006 — 961f211

- **HEAD :** `961f211` sur `ai/PHASE-DEV-005-task-runtime` (poussé).
- **Tests :** `python -m pytest -v tests` → `23 passed in 2.62s`.
- **Note historique :** les sections PHASE-DEV-006 datées de `f7f3c57` référençaient `79049c7` et un compte de tests antérieur ; ce complément les corrige sans supprimer les preuves.
## Mise à jour PHASE-DEV-007 — ca68c01

- **Branche courante :** `ai/PHASE-DEV-005-task-runtime`
- **HEAD poussé :** `ca68c01` (origin : `origin/ai/PHASE-DEV-005-task-runtime`)
- **Dernière tâche dev :** PHASE-DEV-007 — annulation coopérative des handlers & décision documentée sur l'isolation processus.
- **Commits de la phase :** `35631af` (registry), `2c01869` (server.py), `ca68c01` (tests + doc).
- **Tests :** `python -m pytest -v tests` → `27 passed in 2.55s` (résultat rapporté ; aucune nouvelle exécution lors de cette synchro documentaire).
- **Livrables :**
  - `docs/DEV/PHASE-DEV-007.md` — brief.
  - `docs/DEV/EXECUTOR_ISOLATION.md` — décision thread / process / subprocess, limites résiduelles.
  - `tests/test_dev007_cooperative_cancel.py` — 4 tests coopératifs.
- **Limites connues (documentées, non corrigées dans DEV-007) :**
  - Thread non tuable : handler non coopératif survit au timeout ; agent `ERROR` + tâche `BLOCKED`.
  - `urllib` ne consulte pas l'événement en cours de connexion.
  - Isolation processus : **différée**, PoC non livré ; voir `EXECUTOR_ISOLATION.md` pour le déclencheur de révision.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 ouverte, non fusionnée ; PHASE0-001 IN_PROGRESS ; Phase 1 BLOCKED.
- **Prochaine action recommandée :** revue humaine de `ffd4375..ca68c01`, puis décision sur PHASE-DEV-008 (isolation processus) et sur la reprise des agents `ERROR`.
## Complément PHASE-DEV-007 — 450ac64 (clôture documentaire)

- **HEAD poussé :** `450ac64` sur `origin/ai/PHASE-DEV-005-task-runtime` (précédent : `ca68c01`).
- **Clôture documentaire DEV-007 :** `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md` synchronisés — DEV-007 marquée DONE, DEV-008 conditionnel TODO non planifié.
- **Commits code/tests DEV-007 :** `35631af`, `2c01869`, `ca68c01`. **Commit documentaire seul :** `450ac64`.
- **Tests :** `27 passed in 2.55s` — résultat rapporté de `ca68c01` (aucune nouvelle exécution lors de la synchro documentaire).
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 ouverte, non fusionnée ; PHASE0-001 IN_PROGRESS ; Phase 1 BLOCKED.
- **Limites :** inchangées — thread Python non tuable, `urllib` ne consulte pas l'événement en cours de connexion, isolation processus différée (PHASE-DEV-008 TODO conditionnel).
## Mise à jour PR-004 review — 07c1156

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Commit code/tests :** `07c1156` — `fix(pr-004): strict approval semantics, boolean decide validation, SQLite RLock`.
- **Fichiers modifiés :** `src/aladdino/api/server.py`, `src/aladdino/storage/sqlite_store.py`, `tests/test_pr004_review_fixes.py` (+271/−5).
- **Tests rapportés :** `python -m pytest -v tests` → `40 passed in 9.20s` (exécuté avant ce commit doc).
- **Sémantique approbation :** `requires_human_approval = server_required OR client_requested`. `echo_analysis` + client `true` → gate actif. `sensitive_proposal` + client `false` → gate maintenu.
- **Validation décision :** `approved` booléen JSON strict (`isinstance(..., bool)`). Non-booléen → `400`, aucun état modifié. `notice` renvoyé à chaque décision valide : `decided_by` non authentifié.
- **Concurrence SQLite :** `threading.RLock` + `@_synchronized` sur 23 méthodes de `SqliteStore`. `check_same_thread=False` conservé mais n'est plus la seule garantie invoquée.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée ; PHASE0-001 IN_PROGRESS ; Phase 1 BLOCKED.
- **Limites résiduelles :** `decided_by` déclaratif, `RLock` intra-processus uniquement, thread Python non tuable, isolation processus différée (PHASE-DEV-008 TODO conditionnel).
- **Prochaine action recommandée :** revue humaine du diff `a16a748..07c1156`, puis décision sur PHASE-DEV-008 et sur la fusion éventuelle de PR #4.
## Mise à jour PR-004 — atomicité décision — 539a639

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Commit code/tests :** `539a639` — décision d'approbation atomique (`PENDING → decided`), `409` sur décision concurrente ou déjà traitée.
- **Fichiers modifiés :** `src/aladdino/orchestration/coordinator.py`, `src/aladdino/storage/sqlite_store.py`, `tests/test_pr004_review_fixes.py` (+121/−8).
- **Tests rapportés :** `python -m pytest -v tests` → `41 passed in 9.24s` (exécuté avant ce commit doc).
- **Comportement concurrent :** sur 6 requêtes simultanées `/api/approvals/{id}/decide`, exactement 1 gagne (`200`), 5 reçoivent `409`. Décision persistée et audit `HUMAN_APPROVAL_DECIDED` correspondent au seul gagnant.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée ; PHASE0-001 IN_PROGRESS ; Phase 1 BLOCKED.
- **Limites résiduelles :** `decided_by` déclaratif, `RLock` intra-processus, thread Python non tuable, isolation processus différée (PHASE-DEV-008 TODO conditionnel), pas de job pytest en CI GitHub — le résultat reste rapporté, pas validé CI.
- **Prochaine action recommandée :** revue humaine de `4fa94b0..539a639`, puis décision sur PHASE-DEV-008 et sur la fusion éventuelle de PR #4.
## Mise à jour CI pytest — workflow élargi

- **Branche :** `ai/PHASE-DEV-005-task-runtime`.
- **Changement :** `.github/workflows/ai-handoff-check.yml` gagne un second job `tests` (checkout, Python 3.12, pip install pytest, `python -m pytest -v tests`).
- **Effet :** au prochain `synchronize`/`reopened` sur PR #4, les 41 tests (rapportés) seront exécutés par la CI GitHub, ce qui fournira une validation indépendante.
- **Gouvernance :** `main` intacte ; PR #4 non fusionnée.
## Mise à jour PHASE-DEV-008 — PoC isolation processus

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Flag :** `OrchestratorEngine(..., isolation="process")`, défaut `"thread"` inchangé.
- **Fichiers modifiés :** `src/aladdino/orchestration/executor.py`, `tests/test_dev008_process_isolation.py`, `docs/DEV/EXECUTOR_ISOLATION.md`, `TASKS.md`, `PROJECT_STATE.md`, `docs/AI_HANDOFF.md`.
- **Tests rapportés :** `python -m pytest -v tests` → `44 passed` (41 + 3 nouveaux DEV-008).
- **Comportement :** sur timeout en mode `process`, le worker est `terminate()` → la main est rendue en ~1–2 s (vs 30 s de sleep dans le test).
- **Limites :** pas de propagation de l'événement coopératif au sous-processus, pas de pool réutilisable, mêmes droits OS, handlers `server.py` restent des closures (inutilisables en process sans refactor).
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PHASE-DEV-008 — durcissement PoC (revue)

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Corrections revue :** (1) API publique `multiprocessing.Process` + `mp.Queue` (fin du `pool._processes` privé) ; (2) rejet amont des lambdas **et** closures via `__qualname__` + vérification d'importabilité ; (3) test de délai resserré à `< 5s` ; nouveau test `test_process_isolation_rejects_closure`.
- **Résultat rapporté :** `python -m pytest -v tests` → `45 passed`.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PHASE-DEV-008 — corrections IPC (revue)

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Corrections :** (1) IPC drain-before-join (débloque payloads > pipe buffer) ; (2) try/except spawn + garde-fou exécuteur → FAILED/BLOCKED/AVAILABLE sans résidu ; (3) identité du handler vérifiée (`is not handler` → refus) ; (4) doc `EXECUTOR_ISOLATION.md` réécrite sans mentions ProcessPoolExecutor / `pool._processes`.
- **Tests ajoutés :** large payload (2 MB), startup failure, identity mismatch.
- **Résultat rapporté (exécuté avant ce commit doc) :** `python -m pytest -v tests` → 48 passed in 10.08s
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PHASE-DEV-008 — finitions post-CI

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée (67 fichiers).
- **Finitions :** fermeture explicite de la `multiprocessing.Queue` (`cancel_join_thread` + `close` dans un `finally`) sur tous les chemins (succès, timeout, échec spawn) ; docstring tests corrigée (plus de mention `ProcessPoolExecutor`).
- **Résultat réellement obtenu (exécuté avant ce commit doc) :** `python -m pytest -v tests` → 48 passed in 10.08s
- **CI GitHub :** run n°26 — 2 jobs SUCCESS.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PR-004 review globale — P1/P2

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Commits :** `1f08557` (réservation atomique + MessageBus timeout), `9c0d4db` (SSRF guard + API security + contrats adaptateurs).
- **Réservation atomique :** `SqliteStore.try_reserve_task` (UPDATE conditionnel en une transaction SQLite, rollback si agent BUSY). `OrchestratorEngine` refuse `IN_PROGRESS` et utilise ce point unique.
- **MessageBus :** handler dans thread worker, `join(timeout_seconds)` ; parent seul écrit l'état → un handler tardif ne peut pas écraser `TIMED_OUT`.
- **SSRF :** `endpoint_validator.validate_endpoint` + `_NoRedirectHandler`. Loopback uniquement pour Ollama/DeepSeek Harness. Redirections HTTP refusées.
- **API security :** `_check_origin()` (CSRF), `Content-Type: application/json` requis, validation `endpoint` sur `POST /api/models`.
- **Contrats adaptateurs :** `supports_cancellation=False` pour les adaptateurs HTTP ; `structured_schema` transmis aux fournisseurs qui le supportent.
- **Validation réelle (ce commit doc) :** `python -m pytest -v tests` → 73 passed in 15.30s
- **Doc cleanup :** corrigé les variables PowerShell non résolues dans les entrées historiques, les concaténations de résumé et les préfixes tronqués (chemins, noms de branche). Preuves historiques conservées.
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PR-004 review post-CI — `42e6c64`

- **Branche :** `ai/PHASE-DEV-005-task-runtime` — PR #4 ouverte, non fusionnée.
- **Commit code/tests :** `42e6c64` (poussé).
- **Corrections :** (1) politique réseau stricte — loopback conditionnel, RFC1918/link-local/multicast/reserved/metadata toujours refusés ; (2) DNS rebinding — `_do_pinned_request` connecte l'IP validée directement via `http.client` (Host + SNI préservés), adaptateurs épinglent ; (3) MessageBus borné — `Semaphore(max_handler_concurrency=8)`, refus explicite si saturation ; (4) test DNS patché `api.example.invalid` → 93.184.216.34.
- **Validation réelle :** `python -m pytest -v tests` → 87 passed in 19.88s (avant ce commit doc).
- **Gouvernance :** `main` intacte (`a7b5207`) ; PR #4 non fusionnée.
## Mise à jour PR-004 — régression IPv6 loopback corrigée — f7ebbdd

- **Branche :** ``ai/PHASE-DEV-005-task-runtime`` — PR #4 ouverte, non fusionnée.
- **HEAD :** ``f7ebbdd`` (précédent : ``0bc4036``, avant : ``0364425``).
- **Chronologie :** ``0bc4036`` a ajouté 3 tests IPv6 mais sans corriger ``_is_ip_blocked`` → CI #33 rouge (87 passed, 1 failed). ``f7ebbdd`` réordonne ``ip.is_loopback`` avant ``ip.is_reserved`` → les 3 tests passent.
- **Validation locale (avant ce commit doc) :** ``python -m pytest -v tests`` → **91 passed in 19.85s**.
- **Validation CI GitHub :** run **#35** sur ``f7ebbdd`` — 2 jobs SUCCESS (``Run pytest suite`` + ``Verify task handoff files``). Validation indépendante obtenue.
- **Gouvernance :** ``main`` intacte (``a7b5207``) ; PR #4 non fusionnée.
## PHASE-DEV-009 — Mise à jour 2026-12-17

- **Branche courante :** `ai/PHASE-DEV-009-http-cancel` (PR #5, non fusionnée).
- **HEAD :** `f383af4` (précédent : `1c0ab24`, base : `574636f` sur `main`).
- **Changements :** `http_transport.py` (polling socket 200 ms + fallback `resp.read()`), `ollama_adapter.py` + `providers.py` (propagation `cancel_event`), `tests/test_dev009_http_cancellable.py` (3 nouveaux tests), `docs/DEV/PHASE-DEV-009.md`.
- **Validation locale :** `python -m pytest -q tests` → **94 passed**.
- **Gouvernance :** `main` intacte (`574636f`).
- **Prochaine action recommandée :** valider la CI de PR #5, puis PHASE-DEV-010 (refactor closures handlers pour `isolation="process"`).

## PHASE-DEV-010 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-009-http-cancel`.
- **Changements :** nouveau `src/aladdino/orchestration/builtin_handlers.py` (echo + sensitive en top-level) ; `server.py` utilise les imports ; 3 nouveaux tests process isolation.
- **Validation locale :** `python -m pytest -q tests` → **97 passed**.
- **Prochaine action recommandée :** vérifier CI PR #5, puis décision humaine sur PHASE-DEV-011 (`model_invoke` en process isolation).

## PHASE-DEV-011 — Mise à jour 2026-12-17

- **Branche courante :** `ai/PHASE-DEV-011-model-invoke-process`.
- **Base :** `main` @ `d4a23a8` (merge PR #5).
- **Changements :** `registry.py` (`build_registry_from_configs`), `builtin_handlers.py` (`model_invoke_handler` top-level), `tests/test_dev011_process_model_invoke.py` (5 tests), `docs/DEV/PHASE-DEV-011.md`.
- **Validation locale :** `python -m pytest -q tests` → **102 passed**.
- **Gouvernance :** `main` intacte (`d4a23a8`).
- **Prochaine action recommandée :** valider la CI de la PR DEV-011, puis décision humaine.

## PHASE-DEV-012 — Mise à jour 2026-12-17

- **Branche courante :** `ai/PHASE-DEV-012-server-process-wiring`.
- **Base :** `main` @ `4d4a4ff`.
- **Changements :** `server.py` (isolation param + `_prepare_task_payload` + enregistrement conditionnel), `tests/test_dev012_server_process_wiring.py` (6 tests), `docs/DEV/PHASE-DEV-012.md`.
- **Validation locale :** `python -m pytest -q tests` → **108 passed**.

## PHASE-DEV-013 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-013-unpinned-http-cancel`.
- **Changements :** `http_transport.py` (`_do_unpinned_request_polling` + branchement), `tests/test_dev013_unpinned_http_cancel.py` (4 tests), `docs/DEV/PHASE-DEV-013.md`.
- **Validation locale :** `python -m pytest -q tests` → **112 passed**.

## PHASE-DEV-014 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-014-executions-observability`.
- **Changements :** `sqlite_store.py` (`list_executions`), `server.py` (`/api/executions`), 4 tests, doc.
- **Validation locale :** `python -m pytest -q tests` → **116 passed**.

## PHASE-DEV-015 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-015-approval-identity`.
- **Changements :** `server.py` (token env + identité serveur sur `/api/approvals/<id>/decide`), `tests/test_dev015_approval_identity.py` (5 tests), `docs/DEV/PHASE-DEV-015.md`.
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.

## PHASE-DEV-016 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-016-dashboard-v1-style`.
- **Changements :** `ui/static/index.html`, `ui/static/styles.css`, assets (logo/favicon/fonts), handoff.
- **Validation locale :** `python -m pytest -q tests` → **121 passed**.

## PHASE-DEV-017 — Mise à jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-017-static-assets-mime`.
- **Changements :** `src/aladdino/api/server.py` (`ALLOWED_STATIC_EXT` + `MIME_TYPES`), `tests/test_dev017_static_assets.py` (4 tests), handoff.
- **Validation locale :** `python -m pytest -q tests` → **125 passed**.

## PHASE-DEV-018 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-018-board-domain`.
- **Changements :** `src/aladdino/domain/board.py`, `disagreement.py`, `calibration.py`, `tests/test_dev018_board_domain.py` (17 tests), `docs/DEV/PHASE-DEV-018.md`.
- **Validation locale :** `python -m pytest -q tests` -> **142 passed**.

## PHASE-DEV-019 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-019-aggregation-api`.
- **Changements :** `storage/board_store.py`, `orchestration/board_aggregation.py`, `api/server.py`, `tests/test_dev019_board_api.py`, `docs/DEV/PHASE-DEV-019.md`.
- **Validation locale :** `python -m pytest -q tests` -> **151 passed**.
## PHASE-DEV-020 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-020-blind-chair`.
- **Changements :** `orchestration/board_runtime.py`, `orchestration/chair.py`, `storage/board_store.py`, `api/server.py`, `tests/test_dev020_blind_chair.py`, `docs/DEV/PHASE-DEV-020.md`.
- **Validation locale :** `python -m pytest -q tests` -> **167 passed**.
## PHASE-DEV-021 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-021-ingestion`.
- **Changements :** `ingestion/snapshot.py`, `polymarket.py`, `polygon.py`, `quality.py`, `tests/test_dev021_ingestion.py`, `docs/DEV/PHASE-DEV-021.md`.
- **Validation locale :** `python -m pytest -q tests` -> **189 passed**.
## PHASE-DEV-022 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-022-aladdino-link`.
- **Changements :** `protocol/canonical.py`, `message_types.py`, `envelope.py`, `idempotency.py`, `state_machine.py`, `tests/test_dev022_aladdino_link.py`, `docs/DEV/PHASE-DEV-022.md`.
- **Validation locale :** `python -m pytest -q tests` -> **221 passed**.
## PHASE-DEV-023 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-023-quant-engines`.
- **Changements :** `engines/scoring.py`, `portfolio.py`, `backtest.py`, `tests/test_dev023_engines.py`, `docs/DEV/PHASE-DEV-023.md`.
- **Validation locale :** `python -m pytest -q tests` -> **250 passed**.
## PHASE-DEV-024 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-024-go-allowlist`.
- **Changements :** `governance/go_approval.py`, `allowlist.py`, `tests/test_dev024_go_allowlist.py`, `docs/DEV/PHASE-DEV-024.md`.
- **Validation locale :** `python -m pytest -q tests` -> **283 passed**.
## PHASE-DEV-025 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-025-go-api`.
- **Changements :** `api/server.py` (4 endpoints governance), `tests/test_dev025_go_api.py` (14 tests), `docs/DEV/PHASE-DEV-025.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-026 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-026-ui-board-go`.
- **Changements :** `ui/static/index.html`, `ui/static/app.js`, `docs/DEV/PHASE-DEV-026.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-027 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-027-board-seed-forms`.
- **Changements :** `api/server.py` (seed board), `ui/static/index.html` + `app.js` (formulaires opinion + GO), `docs/DEV/PHASE-DEV-027.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-028 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-028-baseline`.
- **Changements :** `docs/00_BASELINE/` (10 fichiers), `docs/DEV/PHASE-DEV-028.md`.
- **Validation locale :** `python -m pytest -q tests` -> **297 passed**.
## PHASE-DEV-029 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-029-identity`.
- **Changements :** `governance/node_registry.py`, `access_matrix.py`, `identity.py`, `tests/test_dev029_identity.py`, `docs/DEV/PHASE-DEV-029.md`.
- **Validation locale :** `python -m pytest -q tests` -> **339 passed**.
## PHASE-DEV-030 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-030-nodes-api`.
- **Changements :** `api/server.py` (endpoints /api/nodes), `tests/test_dev030_nodes_api.py` (18 tests), `docs/DEV/PHASE-DEV-030.md`.
- **Validation locale :** `python -m pytest -q tests` -> **357 passed**.
## PHASE-DEV-031 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-031-auth-middleware`.
- **Changements :** `api/server.py` (middleware X-Node-Token), `tests/test_dev031_auth_middleware.py` (15 tests), `docs/DEV/PHASE-DEV-031.md`.
- **Validation locale :** `python -m pytest -q tests` -> **372 passed**.
## PHASE-DEV-032 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-032-ui-nodes-token`.
- **Changements :** `ui/static/index.html` (onglet Noeuds), `ui/static/app.js` (X-Node-Token global), `docs/DEV/PHASE-DEV-032.md`.
- **Validation locale :** `python -m pytest -q tests` -> **372 passed**.
## PHASE-DEV-033 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-033-real-operations`.
- **Changements :** `orchestration/sandbox.py`, `audit_journal.py`, `operations.py`, `api/server.py`, `tests/test_dev033_operations.py`, `tests/test_dev025_go_api.py`, `docs/DEV/PHASE-DEV-033.md`.
- **Validation locale :** `python -m pytest -q tests` -> **388 passed**.
## PHASE-DEV-034 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-034-adapters-tickets`.
- **Changements :** `adapters/tickets.py`, `node_client.py`, `ticket_dispatcher.py`, `tests/test_dev034_adapters_tickets.py`, `docs/DEV/PHASE-DEV-034.md`.
- **Validation locale :** `python -m pytest -q tests` -> **404 passed**.
## PHASE-DEV-035 — Mise a jour 2026-12-17

- **Branche :** `ai/PHASE-DEV-035-baseline-refresh`.
- **Changements :** `docs/00_BASELINE/` (ROADMAP_COVERAGE nouveau, 6 fichiers mis a jour), `docs/DEV/PHASE-DEV-035.md`.
- **Validation locale :** `python -m pytest -q tests` -> **404 passed**.

## DEV-040 — complément API/UI (2026-12-18)
- API d'écriture FactCheck/RiskReview ajoutée avec RBAC via matrice existante et token de nœud ; validations de liens vers claim/opinion et audit.
- Formulaires UI ajoutés ; affichage des enregistrements formels séparé des déclarations.
- Tests d'intégration ajoutés ; exécution CI du HEAD final en attente.
- Statut reste IN_PROGRESS ; aucune modification de main ni merge.

- Mission DSH locale préparée : `docs/DEV/DSH_HANDOFF_DEV-040.md` ; rapport de validation attendu.


## Mise à jour opérationnelle — DEV-040 corrigé (2026-12-18)

- **Branche :** `ai/PHASE-DEV-040-board-review-persistence` ; PR [#16](https://github.com/aladdinobywhiterock/ALADDINO-2.0/pull/16), ouverte et non fusionnée.
- **HEAD :** `5a0fa3e52c51b4a38f0497db058c07332ccf4eff` — correctif des deux handlers d'écriture FactCheck/RiskReview (identifiant lu dans `parts[3]`) et import `sqlite3`.
- **Validation DSH rapportée sur ce HEAD :** 11 tests ciblés passés ; suite complète **447 passed** ; `git diff --check` sans erreur hors warnings CRLF/LF attendus Windows. La revue rapporte append-only, round-trip SQLite, validations de payload/liens, RBAC, token de nœud et audit.
- **CI :** run `50298160174` associé au commit corrigé, état **in_progress** au dernier contrôle. Aucun succès CI n'est présumé.
- **Canonique :** `main` reste `f3d4f85` ; aucun merge ni déploiement.
- **Prochaine action unique :** attendre la fin de la CI sur le HEAD final, traiter tout échec, puis revue humaine de la PR #16.


## État opérationnel — PHASE0-003 (2026-12-18)

- **Tâche active :** PHASE0-003 — cadrage Q-03/Q-05, branche ai/PHASE0-003-q03-q05-architecture-decisions.
- **Livrable :** docs/DEV/PHASE0-003-Q03-Q05.md ; options de topologie 1/2/3 hôtes et de gestion des secrets documentées.
- **Décisions :** DEC-0012 et DEC-0013 enregistrées comme propositions non approuvées. Q-03 et Q-05 restent ouvertes.
- **Recommandation :** architecture logique indépendante du nombre d'hôtes ; abstraction SecretProvider ; pas de fournisseur ni topologie physique choisis sans inventaire et arbitrage HUMAIN.
- **Garde-fous :** aucun réseau, port, secret, installation ou hôte configuré ; aucun merge/déploiement.
- **Prochaine action unique :** arbitrage HUMAIN de Q-03/Q-05 après examen du dossier, puis revue MAIN-AUDIT.

## Réconciliation de l'état canonique — 2026-12-18T13:11Z

`main` est à `492cb9c8fa92a29e0af931c95240ebbd1d341317` après fusion de PHASE0-003 (PR #17). Les merges DEV-037/038/039/040 sont également intégrés : `18dc7fa`, `f3d4f85`, `0060710` respectivement. DEV-040 a rapporté 447 tests passés.

PHASE0-003 est livrée sur `main` : comparatif Q-03/Q-05 et propositions DEC-0012/DEC-0013. Les deux questions restent ouvertes et requièrent un arbitrage HUMAIN explicite. Les propositions ne sont pas des décisions approuvées.

PHASE0-001 reste `IN_PROGRESS` : inventaire des autres nœuds, permissions/zones, contraintes contractuelles, mesures et revue indépendante du modèle de menace demeurent à établir. Aucune clôture de Phase 0 ni autorisation de transport inter-nœuds n'est déduite des merges DEV ou PHASE0-003.


## Décisions humaines Q-03 / Q-05 — 2026-12-18

- Q-03 approuvée : option A, un hôte avec séparation logique. B/C seront réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée.
- Q-05 approuvée : option A, variables d'environnement, mécanisme existant conservé. Réévaluation en cas de multi-hôtes ou de secrets persistés.
- Référence canonique : `docs/00_BASELINE/DECISIONS.md` (DEC-0012 et DEC-0013) ; Q-03/Q-05 sont closes dans `docs/00_BASELINE/OPEN_QUESTIONS.md`.
- Portée : autorise la spécification technique et les tests locaux simulés. N'autorise ni ouverture de ports, ni réseau réel, ni création/injection de secrets réels, ni déploiement. PHASE0-001 reste IN_PROGRESS ; Phase 1 reste bloquée jusqu'à sortie et approbation de Phase 0.


## PHASE0-006 — ALADDINO LINK (mise à jour 2026-12-18)

- **Statut :** IN_PROGRESS / SPECIFICATION PROPOSED ; PR #20 draft, non fusionnée.
- **Branche :** `ai/PHASE0-006-link-secure-transport-spec`.
- **Base canonique observée :** `main` = `347e95ebab83851cfb3a48e40a614bea8cf21124`.
- **Livraison documentaire :** spécification LINK complétée à la suite de la revue technique : format SAN URI et instance identity, contrôle SAN custom après validation de chaîne TLS, révocation locale fail-closed, révision anti-rollback et revalidation périodique, fingerprint SHA-256 avec fenêtre de rotation, champs/migration additive du registre, mapping message_type→Action/Zone, paramètres testables, nonce persistant, schéma DLQ, stratégie certificats éphémères `cryptography`, séparation HTTP/LINK et tests négatifs.
- **État des preuves :** fichiers et enums existants inspectés via GitHub. Pas d'exécution locale des tests par MAIN-LEAD ; CI non validée sur ce HEAD.
- **Garde-fous :** aucune migration ni modification runtime ; aucun socket/port, certificat réel, secret réel, fallback HTTP/token ou déploiement. Q-03=A et Q-05=A autorisent le cadrage et les tests locaux simulés seulement.
- **Prochaine action :** revue MAIN-AUDIT/HUMAIN des choix de sécurité PROPOSED. Aucun contrat TLS, test socket ou transport connecté ne démarre avant validation explicite.

## PHASE0-007 — Contrats purs HELLO/CAPABILITIES (2026-12-18)

- **Statut :** implémentation initiale livrée sur branche dédiée ai/PHASE0-007-link-handshake-contracts, PR en préparation vers PHASE0-006.
- **Base :** spécification PHASE0-006 amendée, HEAD fecb29ea10e8f0fd59992d90c674066e14fc8fe1.
- **Code :** src/aladdino/protocol/handshake.py.
- **Tests :** tests/test_phase0_007_link_handshake.py.
- **Contrats :** validation stricte de HELLO/CAPABILITIES (rôle, capabilities, supported_message_types) et bornes documentées ; fonctions pures sans I/O.
- **Preuve :** fichiers publiés sur la branche GitHub ; aucun résultat de test local revendiqué.
- **Garde-fous :** pas de TLS/socket, certificat, registre, persistance anti-rejeu, ACL, activation LINK ou changement de main.
- **Suite :** attendre CI/revue de cette tranche ; tout développement transport nécessite une autorisation distincte.


## PHASE0-008 — état courant
- Branche `ai/PHASE0-008-hello-timestamp-canonical` créée depuis `e194c05f6a8f6ca6f66088a18b1de1be4b53f054`.
- Normalisation stricte des timestamps HELLO/CAPABILITIES : `YYYY-MM-DDTHH:MM:SSZ`.
- Tests négatifs ajoutés pour offsets, espace, fractions, absence de fuseau et suffixe non canonique.
- Spec complétée en §12.12. Aucun test local exécuté par MAIN-LEAD ; CI requise.
- Hors périmètre : TLS, sockets, registre, ACL, transport connecté et activation LINK.


## État canonique — après PHASE0-008 (2026-12-18)

- `main` : `c185b74918cbd6f48f33bd1b1470c7c2ced2f2e0` (fusion PR #22).
- PHASE0-008 : DONE ; horodatages HELLO/CAPABILITIES strictement UTC canoniques.
- CI PR #22 : run `50312085848`, conclusion SUCCESS.
- PHASE0-001 demeure la tâche active IN_PROGRESS. La collecte locale indépendante, la cartographie permissions/zones/réseau, la validation des sources/contraintes, les mesures ou limites documentées et la revue MAIN-AUDIT ne sont pas établies par les changements LINK récents.
- PHASE0-006 reste une spécification PROPOSED ; aucun TLS, socket, registre LINK, ACL LINK, transport connecté ou déploiement n'est autorisé.


## PHASE0-001 — réconciliation documentaire des preuves (2026-12-18)

- Base examinée : `main` à `6193c4158c3ce692ed0d9e75f4410820e50dea9c`.
- Note ajoutée : `docs/00_BASELINE/PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md` ; lien ajouté dans `TASKS.md`.
- Travail effectué : comparaison des rapports Antigravity PHASE0-001/002 avec l'inventaire d'environnement, la carte réseau, l'inventaire des données, le modèle de menace et les critères de sortie.
- Conclusion : deux collectes Antigravity ne constituent pas une reproduction indépendante MAIN-AUDIT. PC-A/autres hôtes, permissions effectives, frontières staging/canonique, contrats des sources, mesures workloads et revue/approbation du modèle de menace restent non établis.
- Réconciliation : Q-03=A et Q-05=A sont approuvées ; certains documents de baseline conservent des formulations historiques désormais obsolètes. La note les signale sans réécrire les décisions ni déclarer Phase 0 terminée.
- Périmètre : documentation seulement ; aucun accès local, benchmark, scan, secret, port, transport connecté ou déploiement.
- PHASE0-001 reste IN_PROGRESS ; PHASE0-006 reste PROPOSED ; LINK non activé.


# Mise à jour opérationnelle — 2026-12-18 — collecte locale rapportée

- HEAD canonique GitHub vérifié : `main` = `170ccf7b2babb1593144c726e72db874272426f2` (fusion PR #24).
- PR #24 est fusionnée ; son apport est la réconciliation documentaire des lacunes de preuve PHASE0-001.
- Nouvelle collecte locale rapportée à 2026-12-18T14:41:51Z, consignée dans `docs/00_BASELINE/PHASE0-001_COLLECTION_2026-12-18.md` sur PR #25.
- Qualification : FACT_REPORTED uniquement ; pas de reproduction MAIN-AUDIT ni de FACT_VERIFIED.
- Divergences majeures à instruire : présence de `.git` vs rapports du 16/12 ; TEMP/TMP dirigés vers le dossier temporaire de CAROL ; inventaire de onze dossiers frères et zones racine supplémentaires.
- PR #25 est ouverte et mergeable ; CI `AI handoff checklist` terminée avec succès sur HEAD `cd4c510360abc9115ed42300d249a6a313b53238` (vérification du 2026-12-18). Aucun test applicatif n'a été exécuté ou revendiqué.
- Les références historiques de ce fichier plus haut ne décrivent pas l'état Git courant ; utiliser le HEAD ci-dessus pour l'état vérifié le plus récent.
- PHASE0-001 reste IN_PROGRESS ; PHASE0-006 reste PROPOSED ; LINK non activé.

## Revue threat model - 2026-12-18

- THREAT_MODEL.md revu documentairement (PHASE0-001 Mission C partielle).
- Entree routage 1M/2M obsolete retiree ; surfaces DEV-036 -> DEV-040 ajoutees.
- DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT ; aucun GO.

## Brouillon MAIN-AUDIT PHASE0-001 - 2026-12-18

- DRAFT / NOT_SIGNED (docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_DRAFT.md).
- Divergence .git/hashes : resolue documentairement.
- Divergence py launcher : INSUFFICIENT_DATA.
- PHASE0-001 reste IN_PROGRESS ; DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT.

## Decisions humaines du 2026-12-18

- DEC-0019 APPROVED : threat model approuve (revu PR #29).
- Q-06 FERMEE (DEC-0022) : sources OFFLINE ONLY en Phase 0.
- WL-001..005 : protocole de mesure approuve (docs/00_BASELINE/WORKLOADS_PROTOCOL.md).
- Audits preliminaires (secrets, bind serveur) : REPORTED, annexes du DRAFT MAIN-AUDIT.
- PHASE0-001 reste IN_PROGRESS ; Phase 1 bloquee ; LINK non active.


## État vérifié — fusion PR #45 (2026-12-28)
- `main` = `6a3da948a317d76ccd48d72b2b8a4819338dbb36` (fusion PR #45 par HUMAIN).
- PR #45 : HEAD `616db96139f3d2dba36b25860faf96b5af5f79f8`, base `a1694d93b313ceb17580dd162bcecd22ace23ace` ; CI sur HEAD : `Run pytest suite` SUCCESS et `Verify task handoff files` SUCCESS.
- WL-003 étendu aux moteurs de risque DEV-043 : VaR/CVaR historiques et paramétriques, Monte Carlo déterministe (5 000 simulations, seed 42), stress ±5 %, drawdown et walk-forward backtest.
- Aucun benchmark local exécuté par MAIN-LEAD ; résultats de performance réels WL-001..WL-003 restent NOT_MEASURED.
- PHASE0-001 demeure IN_PROGRESS ; Phase 1 BLOCKED ; Q-02 OPEN ; LINK OFFLINE/non activé. La fusion n'autorise aucun accès réseau, secret, déploiement ni modification locale.


## État courant — transmission mesures PHASE0-001 (2026-12-28)

- **Référence Git :** base de la transmission `main` @ `210dc9483afee41bd4a0ad9c1eb75d0b5a941f8c` ; dossier ajouté sur branche dédiée ; PR #47 ouverte vers main, en attente de CI et revue humaine.
- **WL-001..WL-003 :** MEASURED sur fixtures synthétiques/offline selon le rapport HUMAIN ; valeurs WL-001 (10 records COMPLETE), WL-002 (10 records, total normalisé 55), WL-003 (252 records, retour backtest -0.344, VaR/CVaR 0.006, drawdown 0.0137, Monte Carlo seed 42 / 5 000 simulations reproductibles, stress ±5 %).
- **Tests reproduits :** 5 + 6 + 29 = 40 tests ciblés (corrigé de 44 → 29 pour `test_dev023_engines.py`) en 0,93 s ; suite complète 501 passed en 84,58 s. `METRICS_BASELINE.csv` non actualisé (`--append` non exécuté). `MAIN-AUDIT` reste `DRAFT / NOT_SIGNED`.
- **Code :** moteurs quant DEV-043 et runner/fixtures WL présents sur main ; §6 de ROADMAP_COVERAGE entièrement coché.
- **Qualification :** MAIN-AUDIT doit contrôler les résultats bruts/CSV et décider FACT_VERIFIED ou consigner les écarts. MAIN-LEAD n'a pas exécuté le runner localement.
- **Gouvernance :** PHASE0-001 IN_PROGRESS ; Q-02 OPEN ; Phase 1 BLOCKED ; LINK OFFLINE/non activé. Aucun GO réseau, transport connecté, secret, certificat réel ou déploiement.
- **Prochaine action unique :** revue indépendante MAIN-AUDIT du dossier `docs/00_BASELINE/PHASE0-001_MAIN_AUDIT_TRANSFER_2026-12-28.md`.


## DEV-054 — Baux de staging (2026-12-30)

- Implémentation offline : baux SQLite par livrable, jetons de fencing monotones, reprise après expiration et quotas configurables (octets, fichiers, profondeur, TTL).
- Tests dédiés : 17 ; suite complète rapportée sur la branche initiale : 639 passed, 1 skipped. La CI de la branche réconciliée fait foi avant fusion.
- Aucun transport connecté, secret, déploiement ou activation LINK.


## DEV-055 — Validateur de schéma déterministe (2026-12-30)

- Validateur offline sans dépendance externe : compilation stricte du sous-ensemble de schéma, validation des types/contraintes/combinaisons et collecte d'erreurs avec chemins précis.
- Tests dédiés : 17 ; suite complète rapportée sur la branche initiale : 639 passed, 1 skipped. La CI de la branche réconciliée fait foi avant fusion.
- Aucun réseau, secret, déploiement ou activation LINK.


## PHASE-DEV-058 — Durcissement du validateur (2026-12-31)

- Compilation systématique des schémas à la frontière publique de validation.
- Refus des mots-clés inconnus, enums vides et valeurs numériques non finies.
- Tests de non-régression ajoutés ; validation CI attendue sur la PR.
- Aucun transport, réseau, secret ou déploiement.


## PHASE-DEV-059 — Intégration du kill switch (2026-12-31)

- Kill switch câblé au point d'entrée OrchestratorEngine.execute_task.
- GLOBAL/TASK bloquent avant réservation ; ROLE bloque la cible préférée/affectée et retire les rôles arrêtés du routage automatique.
- Chaque refus est audité ; les états sont conservés dans la base SQLite de l'orchestrateur.
- Validation CI attendue sur la PR ; aucune exécution locale revendiquée.


---

# État courant — 2026-12-31 — DEV-060 API locale du kill switch
- Branche : ai/PHASE-DEV-060-kill-switch-api, issue de main @ bd73b6c17ecc5d2561d6ee2b34d063e248c0703d.
- Livraison : endpoints API de lecture, engagement et libération du STOP GLOBAL/ROLE/TASK ; contrôle MANAGE_KILL_SWITCH réservé à HUMAIN ; confirmation explicite et audit.
- Tests ajoutés : tests/test_dev060_kill_switch_api.py (3 scénarios).
- Validation : CI GitHub attendue ; aucune exécution locale revendiquée.
- Aucun réseau, transport LINK, secret ou déploiement.

## État courant — 2026-12-31 — DEV-061 console UI du kill switch
- Branche : `ai/PHASE-DEV-061-kill-switch-console`, créée depuis main @ `8f3286a0106adb57bcf48bec4236506e87744874` ; fusionnée dans main via PR #75 (`4f5f652`).
- Livraison : écran Console Kill switch pour consulter les arrêts actifs et le journal, activer/libérer GLOBAL/ROLE/TASK, confirmer l’action et saisir un motif.
- Authentification : réutilise le champ X-Node-Token existant ; l’autorisation HUMAIN reste vérifiée exclusivement côté API.
- Sécurité UI : valeurs distantes insérées via `textContent`, validation cible/motif et confirmation avant POST.
- Tests ajoutés : `tests/test_dev061_kill_switch_console.py` (3 tests statiques).
- Validation : suite complète exécutée localement sur main @ `85030e2` : 693 passed, 1 skipped (85,01 s) ; CI GitHub observée SUCCESS sur la PR avant fusion par le propriétaire.
- Aucun merge par l’agent, transport LINK, secret ou déploiement.

## État vérifié — main après fusion DEV-060/DEV-061 (2026-12-31)
- origin/main = `4f5f652` (fusion PR #75) ; main locale = `85030e2`, un commit au-dessus (runner PHASE0-001/baseline, en attente de PR).
- Kill switch : composant `KillSwitch` (DEV-056), intégration orchestrateur (DEV-059), API locale (DEV-060), console UI (DEV-061) — tous fusionnés.
- Suite complète locale : 693 passed, 1 skipped. Cible de tests dev060/dev061 : 7 passed.
- Statuts registre : PHASE-DEV-058/059/061 désormais DONE ; PHASE-DEV-044 et PHASE0-001 restent IN_PROGRESS ; PHASE-DEV-062..066 non définis.
- Prochaine action unique : définir avec le propriétaire le périmètre de la prochaine évolution atomique (DEV-062..066 ou résolution PHASE0-001/MAIN-AUDIT).
