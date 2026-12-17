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
- [ ] **Routage role 1M/2M** : le serveur assigne au premier agent disponible, pas selon `owner`.
