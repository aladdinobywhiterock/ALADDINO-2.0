# PHASE0-001 — Rapport MAIN-AUDIT (BROUILLON)

**Statut :** DRAFT / NOT_SIGNED — non endossé par MAIN-AUDIT
**Base :** `main` @ `c6fb671` (PR #29)
**Date :** 2026-12-18
**Nature :** revue documentaire produite par l'assistant ; destinée à être relue, corrigée et endossée (ou rejetée) par MAIN-AUDIT. Aucune exécution de commande par MAIN-AUDIT.
**PHASE0-001 :** IN_PROGRESS
**Aucun VERIFIED** — aucun constat n'a été reproduit par un tiers indépendant.

---

## 1. Méthode et sources

- `PHASE0-001_LOCAL_COLLECTION_REPORT.md` (Antigravity, 2026-12-16T16:18:21Z)
- `PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md` (16:33:50Z → 16:34:52Z)
- Collecte locale 2026-12-18T14:41:51Z (HUMAIN, lecture seule)
- Complément Mission A 2026-12-18T15:34:33Z (outils, nvidia-smi, processus IA, Ollama, hashes, data/, graphify-out/, routes)
- Complément 2026-12-18T15:37:02Z (py --list, py -0p, contenu data/ et graphify-out/)
- Complément 2026-12-18T15:40:33Z (.git CreationTime, reflog, 5 commits, winget list Python)
- `DECISIONS.md` DEC-0012 → DEC-0021, `OPEN_QUESTIONS.md`, `THREAT_MODEL.md` (revu PR #29), `PHASE0-001_EVIDENCE_GAP_RECONCILIATION.md`, `PHASE0-001_COLLECTION_2026-12-18.md`

Aucune commande exécutée par MAIN-AUDIT. Aucun accès réseau. Aucun secret consulté.

---

## 2. Qualification par constat

**Règle** : `VERIFIED` = reproduit par un tiers indépendant (aucun à ce jour). `REPORTED` = au moins une source qualifiée, cohérence interne vérifiée. `INFERENCE` = conclusion raisonnée. `UNKNOWN` = non établi. `INSUFFICIENT_DATA` = écart mesuré, explication manquante.

### 2.1 Matériel / OS / outils

| Constat | Verdict |
|---|---|
| OS Win 11 Famille 10.0.26300 64-bit | REPORTED |
| HP OMEN Laptop 15-ek0xxx | REPORTED |
| CPU i7-10750H 6c/12t 2592 MHz | REPORTED |
| RAM totale 31,77 Go | REPORTED |
| RAM libre (1,4 / 4,7 / 3,50 Go) | INSUFFICIENT_DATA |
| GPU NVIDIA RTX 2070 Max-Q 8192 MiB pilote 621.47 | REPORTED |
| GPU Intel UHD 1 GiB (WMI) | REPORTED |
| C: 952 Go / 173 Go libres ; D: 1863 / 351 ; V: 100 / 66 | REPORTED |
| Python 3.12.10 | REPORTED |
| python3 = stub WindowsApps | REPORTED |
| py launcher (vide 16/12 vs 3 entrées 18/12) | INSUFFICIENT_DATA |
| Git 2.55.0.windows.5 | REPORTED |
| Node 26.12.1 / npm 10.9.3 / pnpm 11.28.10 | REPORTED |
| Docker 29.9.2 build a82e528 | REPORTED |
| PowerShell 5.1 (16/12) + 7.7 (18/12) | REPORTED (coexistence, pas contradiction) |
| openssl ABSENT | REPORTED |
| IsAdmin=False | REPORTED |
| Processus IA (11 Antigravity + 7 DSH + ollama + ollama app) | REPORTED |
| Ollama 15 modèles (IDs et dates identiques 16/12 et 18/12) | REPORTED |
| Miniconda3 (3.10.12, 3.10.16) + Miniforge3 (3.13.13) | REPORTED — interpréteurs séparés, non enregistrés au launcher py |

### 2.2 Réseau

| Constat | Verdict |
|---|---|
| Wi-Fi AX201 up (LinkSpeed variable) | REPORTED |
| VirtualBox Host-Only x2 up | REPORTED |
| vEthernet WSL/Hyper-V up | REPORTED |
| Ethernet Realtek Disconnected | REPORTED |
| Route par défaut 192.168.1.1 (ifIndex 13) | REPORTED |
| Routes VB 192.168.56.0/24, WSL 192.168.112.0/20, link-local 169.254/16 | REPORTED |
| Règles firewall | UNKNOWN |
| VPN / route inter-nœuds | UNKNOWN |
| Topologie multi-nœuds PC-A/B/C | UNKNOWN |

### 2.3 Workspace / .git / zones

| Constat | Verdict |
|---|---|
| .git créé 2026-12-16 16:55:02 | REPORTED |
| main = c6fb6715 le 18/12 15:34Z | REPORTED |
| Working tree propre | REPORTED |
| 11 dossiers frères sous V:\10_PROJECTS | REPORTED |
| data/ (aladdino.db + -shm + -wal, 17/12 14:02) | REPORTED (contenu non inspecté) |
| graphify-out/ (7 entrées, 16/12 21:49, DSH) | REPORTED (contenu non inspecté) |
| TEMP/TMP = V:\10_PROJECTS\CAROL\.tmp | REPORTED |
| Hashes ROADMAP/CHANGELOG changés entre 16/12 et 18/12 | REPORTED (voir §3.1) |
| Attribution canonique/legacy/hors (DEC-0015) | Décision HUMAIN |
| Staging dédié | UNKNOWN (aucun attribué) |

### 2.4 Décisions / gouvernance

| Constat | Verdict |
|---|---|
| DEC-0012..0021 | Décisions HUMAIN cohérentes |
| DEC-0019 (threat model) | DEFERRED_PENDING_MAIN_AUDIT |
| Q-06 (ToS/licences/quotas) | UNKNOWN (ouverte) |
| WL-001..005 | INSUFFICIENT_DATA (aucune mesure effectuée) |
| Protection de main (branch protection) | UNKNOWN |
| Isolation forte entre agents | INFERENCE (risque) |

---

## 3. Divergences

### 3.1 `.git` / hashes ROADMAP+CHANGELOG — RÉSOLUE (documentaire)

Preuve : `.git` `CreationTime` = **16.12.2026 16:55:02** (lecture seule, 15:40:33Z).

| Heure (16/12) | Événement |
|---|---|
| 16:18:21Z | Antigravity : workspace sans `.git` |
| 16:33:50–16:34:52Z | Antigravity : toujours sans `.git` |
| **16:55:02** | **`.git` créé** (clone ou git init + checkout) |
| 21:49:31Z | graphify-out/ généré (DSH) |
| 17/12 14:02:50 | aladdino.db créé |
| 18/12 15:34:33Z | .git présent, main = c6fb6715, hashes ROADMAP/CHANGELOG changés |

Verdict : divergence expliquée par un changement d'état documenté. Reste `REPORTED`, pas `VERIFIED` — MAIN-AUDIT doit encore signer.

### 3.2 `py` launcher — INSUFFICIENT_DATA (écart réduit)

winget confirme : Python 3.12.10, 3.11.9, 3.9.0 (32-bit) + Python Launcher 3.12.10. Cohérent avec `py --list` et `py -0p` du 15:37Z.

Écart restant : winget ne donne pas la date d'installation ni celle d'enregistrement du launcher. Hypothèses ouvertes : (a) enregistrement du launcher entre 16/12 et 18/12 ; (b) `py --list` vide du 16/12 était une mesure erronée.

Verdict : INSUFFICIENT_DATA conservé.

---

## 4. Les 10 points du brief

| # | Point | Verdict |
|---|---|---|
| 1 | Identité/périmètre hôte unique (DEC-0014) | REPORTED (décision HUMAIN) — pas une vérification réseau |
| 2 | Emplacement canonique / frontières (DEC-0015) | REPORTED (décision) — staging non attribué |
| 3 | Divergence `.git` | RÉSOLUE (§3.1) |
| 4 | TEMP/TMP → CAROL | REPORTED — DEC-0016 décide à terme, aucun changement local autorisé |
| 5 | Inventaire ressources et outils | REPORTED — RAM libre INSUFFICIENT_DATA |
| 6 | Workloads WL-001..005 | INSUFFICIENT_DATA — aucune mesure ni protocole |
| 7 | Sources externes (ToS, licences, quotas) | UNKNOWN — Q-06 ouverte |
| 8 | Menaces non couvertes `THREAT_MODEL.md` | Voir §5 |
| 9 | Cohérence DEC-0014 → DEC-0021 | OK — aucune conversion de proposition en décision |
| 10 | Critères restant à satisfaire | Voir §6 |

---

## 5. Couverture `THREAT_MODEL.md` (après PR #29)

Les 8 menaces « NON couvertes » restent non couvertes après DEV-036→040 :

- [ ] mTLS / certificats de nœuds
- [ ] Signature cryptographique du GO
- [ ] Opérateur local hostile (**angle mort structurant**)
- [ ] Rotation/expiration des tokens
- [ ] HELLO/CAPABILITIES + retry + DLQ
- [ ] Audit append-only
- [ ] Replay de tâche au-delà de l'idempotence
- [x] Routage par rôle — **retiré par PR #29** (obsolète depuis DEV-036)

4 surfaces DEV-036→040 ajoutées par PR #29 : routage 1M/2M effectif, role_retry_queue (leases, max 5 tentatives), FactCheck/RiskReview persistés (RBAC + audit), Console Operations/Audit (read-only, redaction).

DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT.

---

## 6. Critères restant à satisfaire avant clôture PHASE0-001

- [ ] Reproduction indépendante MAIN-AUDIT (signature)
- [ ] Revue + approbation HUMAIN du threat model (DEC-0019)
- [ ] Décision Q-06 (ToS/licences/quotas)
- [ ] Qualification des divergences (REPORTED pour .git ; INSUFFICIENT_DATA pour py)
- [ ] Protocole WL-001..005 ou documentation explicite de non-mesurabilité
- [ ] Audit « aucun secret réel dans le dépôt »
- [ ] Cartographie permissions / frontières staging-canonique
- [ ] Preuve qu'aucune écoute non-loopback n'est possible

---

## 7. Risques résiduels

1. **Opérateur local hostile** (non couvert, structurant) — accès direct aux bases SQLite, go.db/board.db/nodes.db. DEC-0014 (hôte unique) rend le risque intrinsèque.
2. **Isolation entre agents** — Antigravity, DSH, Ollama partagent le même hôte et la même session OS.
3. **TEMP/TMP vers CAROL\.tmp** — spillover effectif ; correction décidée à terme (DEC-0016) non planifiée.
4. **V: capacité limitée** — 100 Go, ~66 Go libres ; rétention RPO/RTO ouverte (Q-09).
5. **Aucun benchmark autorisé** — performances réelles inconnues ; modèles > VRAM (flint 25 Go, gemma4 18 Go) nécessiteront offload.
6. **Threat model différé** — DEC-0019 DEFERRED ; modèle actuel ne couvre pas mTLS, signature GO, etc.
7. **Staging non attribué** — staging logique via branches acceptable à court terme.

---

## 8. Conclusion MAIN-AUDIT (verdict global)

- **Aucun VERIFIED.**
- L'une des deux divergences (.git / hashes) est **résolue** documentairement ; l'autre (py) reste INSUFFICIENT_DATA.
- **PHASE0-001 reste IN_PROGRESS.** Critères restant ouverts : voir §6.
- **Aucun GO** : Phase 1 bloquée (DEC-0020), LINK sans autorisation (DEC-0021), aucun déploiement, socket, secret réel.
- **DEC-0019 reste DEFERRED_PENDING_MAIN_AUDIT.**

---

## 9. Endossement MAIN-AUDIT

À compléter par le rôle MAIN-AUDIT :

- [ ] Endossé tel quel
- [ ] Endossé avec corrections (voir ci-dessous)
- [ ] Rejeté (motif : ___________)

Corrections / commentaires :

Signature (rôle MAIN-AUDIT) : ___________  Date (UTC) : ___________

---

## Annexe A — Audit préliminaire « aucun secret réel dans le dépôt » (2026-12-18)

**Statut :** PRÉLIMINAIRE — REPORTED (à valider par MAIN-AUDIT)
**Méthode :** recherche en lecture seule sur `git ls-files` de motifs de secrets (`api[_-]?key`, `secret[_-]?key`, `password=`, `BEGIN PRIVATE KEY`, `Bearer` token, `ghp_`, `sk-`).

**Résultat :** 10 hits, tous légitimes :
- 4× noms de champs (`secret_env_var`, `api_key`, `token`, `secret`, `password`) dans config exemple, docs, code de redaction ;
- 2× documentation interdisant les secrets en dur ;
- 1× code de redaction (`security_guard.py`) ;
- 3× fixtures de test avec valeurs factices (`sk-1234567890`, `sk-hardcoded123456`, `sk-secretvalue123456`, `Bearer abc123`).

**Fichiers sensibles traqués :** 0 (aucun `.env`, `.pem`, `.key`, `.p12`, `.pfx`, `id_rsa`, `id_ed25519`).

**Verdict préliminaire :** aucun secret réel détectable dans le dépôt. Reste REPORTED jusqu'à signature MAIN-AUDIT.

## Annexe B — Preuve préliminaire absence d'écoute non-loopback (2026-12-18)

**Statut :** PRÉLIMINAIRE — REPORTED (à valider par MAIN-AUDIT)
**Méthode :** lecture de `src/aladdino/api/server.py`.

**Résultats :**
- `create_http_server` (lignes 1640-1646) refuse tout host hors `("127.0.0.1", "localhost", "::1")` avec `ValueError`.
- `_check_host` (lignes 313-316) refuse tout `Host` header non loopback (défense en profondeur).
- `_check_origin` (lignes 336-339) refuse tout `Origin` non loopback.
- Point d'entrée `main()` (ligne 1657) : `create_http_server(app, host="127.0.0.1", port=args.port)`.

**Verdict préliminaire :** le serveur UI ne peut écouter que sur loopback. Preuve structurelle disponible ; reste REPORTED jusqu'à validation par exécution d'un test (à faire sous MAIN-AUDIT).
