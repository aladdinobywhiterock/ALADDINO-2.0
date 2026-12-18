# PHASE0-001 — Qualification de la collecte du 2026-12-18

**Date de collecte rapportée :** 2026-12-18T14:41:51Z  
**Qualification globale :** FACT_REPORTED — collecte unique, non reproduite et non revue indépendamment par MAIN-AUDIT.  
**Portée :** consolidation documentaire des éléments transmis par l'opérateur. Ce document ne transforme aucun constat local en FACT_VERIFIED.

## 1. Comparaison des collectes

| Élément | PHASE0-001 (16:18Z) | PHASE0-002 (16:34Z) | Collecte 2026-12-18 | Qualification |
|---|---|---|---|---|
| OS / build | Windows 11 10.0.26300 | idem | idem | Concordant, rapporté |
| CPU | i7-10750H, 6c/12t | idem | idem | Concordant, rapporté |
| RAM totale | 31,77 Go | idem | 31,77 Go | Concordant, rapporté |
| RAM libre | 1,4 Go | 4,7 Go | 3,50 Go | Instantanés non comparables |
| GPU NVIDIA VRAM | 8192 MiB via nvidia-smi | 8192 MiB | non mesuré ; WMI seul : 4293918720 | Mesure nvidia-smi à refaire si nécessaire |
| C: libre | ~169,36 / 181,85 Go | 182,00 Go | 172,79 Go | Variation attendue |
| V: libre | ~66,20 Go | 71,14 Go | 66,18 Go | Variation ; capacité à surveiller |
| Git | 2.55.0.windows.5 | idem | idem | Concordant |
| Python | 3.12.10, pas de py | idem | 3.12.10 ; python3 pointe vers alias WindowsApps | Version concordante ; alias signalé |
| Node / npm / pnpm | 26.12.1 / 10.9.3 / 11.28.10 | idem | non re-mesurés | Non reproduit cette fois |
| Docker | 29.9.2, accès config refusé | idem | présent par chemin ; version non mesurée | Partiellement reproduit |
| PowerShell | 5.1.26100.10248 | idem | non mesuré | Non reproduit cette fois |
| openssl | non mentionné | non mentionné | absent | Nouveau constat rapporté |
| Wi-Fi | AX201 up | 866.7 Mbps | 433.3 Mbps | Débit variable, non divergent |
| VirtualBox Host-Only | ×2 présents | idem | idem | Concordant |
| WSL/Hyper-V vEthernet | présent | nom complet précisé | présent | Concordant |
| Route par défaut | non documentée | 192.168.1.1 via Wi-Fi | 192.168.1.1 | Reproduit, rapporté |
| Répertoire .git | annoncé absent | annoncé absent | annoncé présent ; main = 170ccf7b | Divergence majeure à examiner |
| Dossiers frères | 6 listés | 7 listés | 11 listés | Inventaires antérieurs incomplets |
| TEMP / TMP | non documenté | non documenté | redirigés vers un dossier temporaire sous V:\10_PROJECTS\CAROL\.tmp | Nouveau constat structurant |
| Processus IA | déclarés | déclarés | non revérifiés | Non reproduit cette fois |
| Modèles Ollama | 15 listés | idem | non re-listés | Non reproduit cette fois |
| Privilèges | IsAdmin=False rapporté | reproduit | non re-mesuré | Non reproduit cette fois |
| Hash ROADMAP/CHANGELOG | fournis | reproduits | non recalculés | Non reproduit cette fois |
| État GitHub | main a7b5207 ; PR #2/#3 ouvertes | idem | main 170ccf7 ; PR #2/#3 non observées dans cette collecte | Références historiques obsolètes |

Les valeurs d'utilisation instantanée (RAM, espace disque, débit Wi-Fi) ne doivent pas être interprétées comme contradictions sans mesures simultanées et méthode identique.

## 2. Nouveaux éléments rapportés

1. **TEMP/TMP hors du workspace ALADDINO :** les variables pointent vers `V:\10_PROJECTS\CAROL\.tmp`. Les fichiers temporaires pytest de cette session auraient donc été écrits dans ce dossier frère. La frontière staging/canonique et l'intention de cette configuration restent UNKNOWN. Aucun changement de variable ou nettoyage n'est autorisé par cette collecte.
2. **openssl absent :** à prendre en compte dans l'inventaire des outils ; aucune installation ni procédure TLS manuelle n'est autorisée par ce constat.
3. **python3 alias WindowsApps :** risque potentiel pour les scripts qui invoqueraient `python3` plutôt que l'interpréteur `python` observé.
4. **Identité de compte/profil :** le nom de compte actif et le chemin de profil rapportés ne concordent pas. Les valeurs nominatives sont volontairement omises de ce document public. Cartographie des permissions à compléter.
5. **Onze dossiers frères rapportés :** `ALADDINO`, `ALADDINO 1.0`, `ALADDINO 2.0`, `APP_IA`, `CAROL`, `CARTER`, `ORCHESTRATOR`, `SANDBOX`, `test_orch_sandbox`, `test_sandbox_patchgate`, `UPGRADE`. Aucun rôle legacy/staging/canonique n'est attribué.
6. **Racine du workspace :** `.github`, `.pytest_cache`, `config`, `data`, `docs`, `examples`, `graphify-out`, `scripts`, `src`, `tests`. Les zones `data/` et `graphify-out/` doivent être intégrées à la cartographie permissions/données.

## 3. Divergences majeures à instruire par MAIN-AUDIT

### 3.1 Présence de .git

Les deux rapports Antigravity antérieurs décrivent le workspace ALADDINO 2.0 comme dépourvu de `.git`. La collecte du 18/12 rapporte au contraire un répertoire `.git`, un `main` à `170ccf7b2babb1593144c726e72db874272426f2` et un état propre.

Hypothèses non tranchées :
- le dépôt Git aurait été créé/cloné après le 16/12 ;
- Antigravity observait une autre copie de travail ou un dossier de staging ;
- l'observation initiale était erronée.

MAIN-AUDIT doit déterminer si les observations portent sur le même chemin physique et la même copie de travail. En attendant, les affirmations antérieures sur l'absence de `.git` ne décrivent pas l'état courant rapporté.

### 3.2 État GitHub historique

Les références à `main=a7b5207` et aux PR #2/#3 sont historiques. L'état du dépôt doit être établi par consultation GitHub au moment de toute décision ; ne pas réutiliser ces valeurs comme état courant.

## 4. Éléments non re-mesurés le 18/12

La collecte ne remplace pas une reproduction complète. Restent notamment non re-mesurés :
- privilèges effectifs ;
- versions Node/npm/pnpm/Docker/PowerShell ;
- inventaire des modèles Ollama et processus IA actifs ;
- hashes ROADMAP/CHANGELOG ;
- routes IPv4 détaillées ;
- VRAM via `nvidia-smi`.

## 5. Questions HUMAIN / MAIN-AUDIT toujours ouvertes

1. Confirmer ou non la désignation PC-A et déclarer les autres machines physiques/VM du périmètre.
2. Établir la chronologie et le chemin exact de l'observation contradictoire de `.git`.
3. Décider si TEMP/TMP vers le dossier temporaire de CAROL est intentionnel ; déterminer les conséquences sur l'isolation. Aucune correction automatique.
4. Qualifier l'usage des interfaces VirtualBox Host-Only et WSL/Hyper-V.
5. Attribuer les rôles legacy/staging/canonique aux onze dossiers frères.
6. Clarifier l'identité de compte et les permissions effectives, sans publier d'identifiants personnels.
7. Évaluer l'isolation des agents IA (même hôte/session, compte OS distinct, VM ou machine distincte).
8. Identifier les fournisseurs, réseaux/chain_id, ToS, quotas et droits des sources Polymarket, RPC/on-chain et Bubblemaps.
9. Autoriser séparément les mesures WL-001 à WL-005 sur entrées synthétiques, ou documenter leur non-mesurabilité.
10. Faire revoir le modèle de menace par MAIN-AUDIT puis approuver les risques résiduels par HUMAIN.

## 6. Statut et limites

- PHASE0-001 reste **IN_PROGRESS**.
- PHASE0-006 reste **PROPOSED**.
- LINK reste non activé.
- Tous les éléments de cette collecte restent **FACT_REPORTED** jusqu'à revue indépendante.
- Aucun benchmark, scan, installation, accès secret, changement de configuration, ouverture réseau, transaction, écriture canonique ou déploiement n'est autorisé par ce rapport.
- Aucun test applicatif n'est exécuté ou revendiqué par cette intégration documentaire.

**Source :** synthèse fournie par l'opérateur, collecte annoncée au 2026-12-18T14:41:51Z. Les sorties brutes et méthodes détaillées ne sont pas annexées ici ; elles restent à fournir pour la revue MAIN-AUDIT.
