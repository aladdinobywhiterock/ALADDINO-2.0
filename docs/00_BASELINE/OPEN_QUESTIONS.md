# OPEN_QUESTIONS — Phase 0

 > Questions à trancher par HUMAIN. État au 2026-12-28 (constat Q-02 actualisé par DEV-042 : ruleset `Protection main - DEV` effectif sur `main`, protection partielle).

| # | Question | Statut | Note |
|---|---|---|---|
| Q-01 | Licence du depot | ouverte | a verifier par HUMAIN |
| Q-02 | Protection de branche `main` | **OPEN** — protection effective partielle | Constat vérifié par API GitHub le 2026-12-28 (après 12:00 UTC) : `GET /branches/main` → `protected=true` ; nouveau ruleset `Protection main - DEV` (id 30700178, `enforcement=active`, créé le 2026-12-28T11:59:58Z, `include=[~DEFAULT_BRANCH]`, `exclude=[]`, `bypass_actors=[]`) applique à `main` : `deletion`, `non_fast_forward`, `pull_request` (0 approbation requise, `dismiss_stale_reviews_on_push=true`, `require_last_push_approval=true`, `required_review_thread_resolution=false`) et `required_status_checks` (`strict_required_status_checks_policy=true`, checks requises : `AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`). `GET /rules/branches/main` retourne ces 4 règles (ruleset 30700178). L'ancien ruleset `MAIN` (id 30158423) reste actif avec `include=[]` (aucune règle effective). Reste à faire : activer `Require conversation resolution` (actuellement `false`), revue humaine de la configuration (0 approbation requise), puis vérification indépendante. Ne pas présenter Q-02 comme résolue par une simple modification documentaire. |
| Q-03 | Topologie et nombre de nœuds (1 / 2 / 3 / autre) ? | DÉCIDÉE — option A | Un hôte avec séparation logique. B/C réévaluées uniquement si une infrastructure multi-hôtes existe et est inventoriée. Voir DEC-0012. |
| Q-04 | Ou vit le Board ? | ouverte | isolation aveugle runtime OK (DEV-020) |
| Q-05 | Fournisseur de secrets et cycle de vie | DÉCIDÉE — option A | Variables d'environnement, mécanisme actuel. Réévaluation en cas de multi-hôtes ou de secrets persistés. Aucun secret réel demandé. Voir DEC-0013. |
| Q-06 | Fournisseurs RPC / API / Bubblemaps | DÉCIDÉE — voir DEC-0022 | Sources OFFLINE ONLY en Phase 0 (DEC-0017). ToS/licences/quotas reportés avant toute ingestion réseau réelle ; décision HUMAIN distincte requise à ce moment. Aucun appel réseau réel autorisé. |
| Q-07 | Calibration : methode + issues | partiellement adressee | `calibration.py` Brier/log loss (DEV-018) ; choix methodologique a trancher |
| Q-08 | Qui peut emettre un GO, par quel canal | ouverte | implementation GO OK (DEV-024/025) ; gouvernance humaine a trancher |
| Q-09 | RPO / RTO / disponibilite | ouverte | pas de backup/restore teste |
| Q-10 | Retention opinions / syntheses / snapshots | ouverte | pas de purge |
| Q-11 | Seuil 0.60 : provisoire ou calibre | provisoire | applique tel quel (DEV-018) |
| Q-12 | Signature cryptographique du GO | ouverte | non implementee |


## Dossier de décision PHASE0-003

Les options, critères de choix, contrats de sécurité et informations attendues de HUMAIN pour Q-03/Q-05 sont détaillés dans docs/DEV/PHASE0-003-Q03-Q05.md. Q-03 et Q-05 sont décidées le 2026-12-18 ; les autres questions restent ouvertes.


## Décisions humaines complémentaires — 2026-12-18

- Q-03 et Q-05 restent closes par DEC-0012 et DEC-0013 ; la décision de périmètre mono-hôte est précisée par DEC-0014 sans prétendre vérifier la topologie.
- L'attribution canonique/legacy/hors périmètre et l'absence de staging attribué sont consignées en DEC-0015. Les constats de chemins et de présence de `.git` restent à vérifier par MAIN-AUDIT.
- La séparation TEMP/TMP est décidée pour l'avenir (DEC-0016), mais aucun changement local n'est autorisé ; la redirection observée reste à reproduire.
- Les sources externes restent OFFLINE ONLY en Phase 0 (DEC-0017) ; Q-06 a été fermée par DEC-0022 (vérification contractuelle reportée à une phase ultérieure, décision HUMAIN distincte requise).
- Les workloads synthétiques figés seulement sont autorisés (DEC-0018).
- Le threat model est approuvé par HUMAIN comme référence pour Phase 0 (DEC-0019, 8 risques résiduels acceptés) ; la revue MAIN-AUDIT n'est pas signée.
- Phase 1 reste bloquée jusqu'à clôture formelle de Phase 0 (DEC-0020). LINK/transport connecté reste sans GO (DEC-0021).

## Q-02 — protection de branche `main` : constat vérifié — 2026-12-21

- **Constat vérifié :** `main` n'est pas protégée (`protected=false`, `protection.enabled=false`), vérifié directement via l'API GitHub.
- **Statut Q-02 :** **OPEN** — protection effective non configurée.
- **Action requise :** configuration humaine des règles de protection GitHub (exigence des checks `Verify task handoff files` et `Run pytest suite`, revue obligatoire, interdiction de push direct), puis vérification indépendante.
- **Critère de sortie Phase 0 :** non satisfait tant que cette vérification n'est pas concluante. Une modification documentaire ne clôt pas Q-02.
- Aucun changement de paramètres GitHub effectué par l'agent ; aucun merge.

## Q-02 — protection de branche `main` : constat vérifié — 2026-12-28

- **Constat vérifié par API GitHub :**
  - `GET /branches/main` : `protected=false` ; `GET /branches/main/protection` : 404.
  - `GET /rulesets` : 1 ruleset `MAIN` (id 30158423), `target=branch`, `enforcement=active`, `source=aladdinobywhiterock/ALADDINO-2.0`, créé le 2026-12-21T21:14:24Z.
  - `GET /rulesets/30158423` : `conditions.ref_name.include=[]`, `exclude=[]` ; règles : `deletion`, `non_fast_forward`, `required_status_checks` (`required_status_checks=[]`, `strict_required_status_checks_policy=false`), `pull_request` (`required_approving_review_count=1`, `dismiss_stale_reviews_on_push=true`, `required_review_thread_resolution=false`, `allowed_merge_methods=[merge, squash, rebase]`).
  - `GET /rules/branches/main` : `[]` — aucune règle ne s'applique effectivement à `main`.
- **Cause :** le ruleset `MAIN` est actif mais ne cible aucune branche (`include` vide) ; les protections ne sont donc pas appliquées à `main`.
- **Statut Q-02 :** **OPEN** — protection effective non configurée.
- **Action requise :** dans GitHub, modifier le ruleset `MAIN` pour cibler `refs/heads/main` (`include`), activer `Require conversation resolution`, ajouter les checks CI requis (`AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`), puis vérification indépendante.
- **Critère de sortie Phase 0 :** non satisfait tant que cette vérification n'est pas concluante. Une modification documentaire ne clôt pas Q-02.
- Aucun changement de paramètres GitHub effectué par l'agent ; aucun merge.

## Q-02 — protection de branche `main` : constat vérifié — 2026-12-28 après-midi (ruleset `Protection main - DEV`)

- **Constat vérifié par API GitHub :**
  - `GET /branches/main` : `protected=true` ; `GET /commits/main` : `5fc31e91ac9db0111c37d0a3117b2ff5ea9e460d` (après fusion PR #40 : `main` = `bec5e95879c06cf4afafc4988516fac1cc35a233` ; après fusion PR #41 : `main` = `25283703c5431b271598917349fb285b7651adfc`, `protected=true`).
  - `GET /rulesets` : 2 rulesets actifs — `MAIN` (id 30158423, `include=[]`, créé le 2026-12-21T21:14:24Z) et `Protection main - DEV` (id 30700178, créé et mis à jour le 2026-12-28T11:59:58Z).
  - `GET /rulesets/30700178` : nom `Protection main - DEV`, `target=branch`, `source_type=Repository`, `source=aladdinobywhiterock/ALADDINO-2.0`, `enforcement=active`, `conditions.ref_name.include=[~DEFAULT_BRANCH]` (branche par défaut = `main`), `exclude=[]`, `bypass_actors=[]`. Règles : `deletion`, `non_fast_forward`, `pull_request` (`required_approving_review_count=0`, `dismiss_stale_reviews_on_push=true`, `required_review_thread_resolution=false`, `require_code_owner_review=false`, `require_last_push_approval=true`, `allowed_merge_methods=[merge, squash, rebase]`), `required_status_checks` (`strict_required_status_checks_policy=true`, checks requises : `AI handoff checklist / Verify task handoff files`, `AI handoff checklist / Run pytest suite`).
  - `GET /rules/branches/main` : 4 règles effectives issues du ruleset `30700178` (`deletion`, `non_fast_forward`, `pull_request`, `required_status_checks`).
  - `GET /rulesets/30158423` (ancien ruleset `MAIN`) : inchangé, `include=[]`, `enforcement=active`, aucune règle effective.
- **Statut Q-02 :** **OPEN** — protection effective partielle : le ciblage de `main`, les deux checks CI requis (strict) et l'interdiction de suppression/force-push sont en place ; `Require conversation resolution` reste désactivé et aucune approbation n'est requise (`required_approving_review_count=0`, `require_last_push_approval=true`).
- **Reste à faire :** activer la résolution des conversations (ou décider explicitement de ne pas l'exiger), statuer sur le nombre d'approbations requis, puis vérification indépendante et clôture par HUMAIN.
- **Critère de sortie Phase 0 :** non satisfait tant que la configuration n'est pas revue et la vérification indépendante concluante. Une modification documentaire ne clôt pas Q-02.
- Aucun changement de paramètres GitHub effectué par l'agent ; aucun merge.
- **Constat complémentaire — 2026-12-28 après-midi (PR #40) :** PR #40 (branche `ai/PHASE-DEV-042-q02-recheck-2026-12-28`) restait **OPEN** avec `mergeable_state=blocked` lors des constats précédents ; elle a été **fusionnée le 2026-12-28 12:21:48 UTC** (merge `bec5e95879c06cf4afafc4988516fac1cc35a233`, HEAD PR `f783bfa`, base `5fc31e9`, 0 revue, fusion effectuée par `aladdinobywhiterock`) alors que le dernier état `mergeable_state` connu était `blocked` (cause non prouvée) ; CI `Verify task handoff files` et `Run pytest suite` `completed/success` sur `f783bfa`. `main` = `bec5e95`, `protected=true`. Branche distante `ai/PHASE-DEV-042-q02-recheck-2026-12-28` non supprimée (`delete_branch_on_merge=false`). Ruleset `Protection main - DEV` inchangé : `required_approving_review_count=0`, `require_last_push_approval=true`, `required_review_thread_resolution=false`, `strict_required_status_checks_policy=true`. Q-02 reste **OPEN** (protection partielle). Aucun changement de paramètres GitHub par l'agent ; aucune fusion par l'agent.
- **Constat complémentaire — 2026-12-28 après-midi (PR #41) :** PR #41 (branche `ai/PHASE-DEV-042-post-merge-reconcile-40`, HEAD `b9ec79a`, base `bec5e95`) **fusionnée le 2026-12-28 12:30:21 UTC** (merge `25283703c5431b271598917349fb285b7651adfc`, 0 revue, fusion par `aladdinobywhiterock`) ; CI `Verify task handoff files` success et `Run pytest suite` success sur `b9ec79a` après relance du run (première tentative : 1 failed sur `tests/test_dev039_role_retry_queue.py::test_role_retry_api_lists_queue_and_requires_orchestrator_token`, 489 passed ; relance : 490 passed) ; branche distante supprimée (`head_ref_deleted`). `main` = `2528370`, `protected=true`. Rulesets inchangés (`Protection main - DEV` 30700178 actif, `required_approving_review_count=0`, `require_last_push_approval=true`, `required_review_thread_resolution=false`, `strict_required_status_checks_policy=true`). Q-02 reste **OPEN** (protection partielle).

## Fermeture Q-06 — 2026-12-18

- Q-06 est fermée par DEC-0022 : sources Polymarket, RPC/on-chain Polygon et Bubblemaps restent OFFLINE ONLY en Phase 0. La vérification ToS/licences/quotas et toute ingestion réseau réelle sont reportées à une phase ultérieure, avec décision HUMAIN distincte. Aucun appel réseau réel autorisé.
