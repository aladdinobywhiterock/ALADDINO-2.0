# Rapport de collecte locale — PHASE0-001 (Antigravity)

- **Statut :** collecte déclarée réalisée en lecture seule ; PHASE0-001 reste `IN_PROGRESS`.
- **Collecteur :** Antigravity, poste local courant.
- **Horodatage annoncé :** 2026-12-16T16:18:21Z.
- **Nature de preuve :** rapport du collecteur contenant les sources de commandes/API déclarées. Les sorties brutes ne sont pas jointes ici ; les valeurs ci-dessous sont donc enregistrées comme `FACT_REPORTED` et restent à reproduire par MAIN-AUDIT avant toute décision d'architecture.
- **Mission :** `docs/00_BASELINE/LOCAL_COLLECTION_TASK.md`.
- **Sécurité :** le rapport déclare qu'aucune modification locale, installation, ouverture de port, création de secret ou écriture GitHub n'a été effectuée. Aucun secret n'est reproduit dans ce document.

## 1. Synthèse

Le poste observé est un Windows 11 Famille 64 bits, équipé d'un Intel Core i7-10750H (6 cœurs / 12 threads), de 31,77 GB de RAM et d'une NVIDIA RTX 2070 Max-Q avec 8 GiB de VRAM. Antigravity IDE 2.10.0, DeepSeek Harness 0.2.2.0 / 0.2.2-rc.5 et Ollama 0.40.15 sont signalés actifs sur le même hôte et la même session Windows.

Au relevé, 1,4 GB de RAM étaient disponibles. C'est une mesure instantanée, pas une mesure de capacité soutenue. Elle impose de ne pas planifier de charge multi-modèle avant un protocole contrôlé et autorisé. Plusieurs modèles listés dépassent la VRAM disponible ; leur exécution peut nécessiter un offload CPU/RAM, mais aucune performance n'a été mesurée.

Le workspace `V:\10_PROJECTS\ALADDINO 2.0` est signalé sans répertoire `.git`. Les documents ROADMAP et CHANGELOG y ont un texte déclaré identique à celui de la PR #3, mais leurs empreintes octet diffèrent à cause des fins de ligne/encodage. La branche de la PR reste la copie de travail Git.

## 2. Poste observé

| Champ | Valeur rapportée | Source annoncée |
|---|---|---|
| OS | Windows 11 Famille, 10.0.26300, build 26300, AMD64 | `Get-CimInstance Win32_OperatingSystem`, Python `platform` |
| CPU | Intel Core i7-10750H, 6 cœurs / 12 threads, 2592 MHz | `Get-CimInstance Win32_Processor` |
| RAM | 31,77 GB total ; 1,4 GB disponible à l'instant du relevé | `GlobalMemoryStatusEx` |
| GPU | NVIDIA GeForce RTX 2070 Max-Q, 8192 MiB VRAM, pilote 621.47 ; Intel UHD Graphics | `nvidia-smi`, `Win32_VideoController` |
| Disque C: | ~952 GiB total ; ~169,36 GiB libres | `shutil.disk_usage('C:/')` |
| Disque V: | ~100 GiB total ; ~66,20 GiB libres | `shutil.disk_usage('V:/')` |
| Compte | compte Windows standard, non administrateur ; identité masquée | contrôle de rôle Windows |
| Git | 2.55.0.windows.5 | `git --version` |
| Python | 3.12.10 ; aucun lanceur `py` enregistré | `python --version`, `py --list` |
| Node/npm/pnpm | 26.12.1 / 10.9.3 / 11.28.10 | commandes `--version` |
| Docker | 29.9.2, build a82e528 | `docker --version` |
| PowerShell | Windows PowerShell 5.1.26100.10248 | `$PSVersionTable` |

L'identifiant logique `PC-A` est une proposition du collecteur, pas une décision humaine. La présence de PC-B ou PC-C n'est pas établie.

## 3. Agents, modèles et runtimes

| Composant | Version / modèles signalés | Mode / limite |
|---|---|---|
| Antigravity IDE | 2.10.0 ; session déclarée « Gemini 4 Hydrogen (High) » | IDE interactif, outils intégrés ; shell PowerShell 5.1 sandboxé par défaut ; élévation soumise à approbation |
| DeepSeek Harness | 0.2.2.0 / 0.2.2-rc.5 | Processus desktop présent ; modèles, endpoints et degré d'automatisation non vérifiés |
| Ollama | 0.40.15 | Runtime local ; 15 modèles listés |

Modèles Ollama rapportés :
- `saluki:latest` (7,9 GB)
- `llama3-abliterated-tools:latest` (4,9 GB)
- `llama3-abliterated:latest` (4,9 GB)
- `flint:40b-a2b-q4_1` (25 GB)
- `gemma4:26b-a4b` (18 GB)
- `gemma4:26b` (18 GB)
- `deepseek-r1:14b` (9,0 GB)
- `ghunghab/qwen3.8-9b-distill:q4km` (5,8 GB)
- `deepseek-r1:7b` (4,7 GB)
- `qwen2.5:7b` (4,7 GB)
- `qwen2.5:3b` (1,9 GB)
- `qwen3:1.7b` (1,4 GB)
- `qwen3.5:9b` (6,6 GB)
- `qwen2.5-coder:7b` (4,7 GB)
- `llama3.1:8b` (4,9 GB)

La présence des processus et la liste des modèles sont des faits rapportés ; elles ne prouvent ni leur disponibilité simultanée, ni leur débit, ni leur qualité, ni leur adéquation à un rôle de production. Antigravity et DeepSeek Harness partagent le même hôte et la même session OS : leur indépendance technique n'est pas démontrée.

## 4. Réseau et frontières de confiance

- Accès WinHTTP direct, sans proxy déclaré.
- Adaptateurs actifs signalés : Intel Wi-Fi 6 AX201, Hyper-V Virtual Ethernet, VirtualBox Host-Only et VirtualBox Host-Only #2.
- Aucun adaptateur VPN actif visible dans la liste relevée ; la route inter-nœuds reste inconnue.
- Aucun scan de ports n'a été réalisé.
- Le sandbox Antigravity est signalé comme bloquant le réseau (DNS `github.com` refusé), les appels CIM/WMI et certaines écritures hors workspace/scratch.
- Le pare-feu, les règles entrantes/sortantes et les ports effectivement autorisés restent inconnus.

La présence d'adaptateurs virtuels ne prouve pas l'existence de nœuds de calcul séparés ni une route de communication approuvée.

## 5. Sources de données et accès

| Source | État rapporté |
|---|---|
| Polymarket | disponibilité, comptes et interfaces non vérifiés |
| RPC / on-chain | fournisseur, réseau, chain_id et endpoints non vérifiés |
| Bubblemaps | compte/API et quotas non vérifiés |
| GitHub | lecture HTTPS et API REST fonctionnelles hors sandbox |

Aucun accès de trading, aucune clé API et aucun endpoint privé n'ont été inspectés. Aucun accès de production n'est autorisé par ce rapport.

## 6. Workspace et dépôts

- Workspace courant : `V:\10_PROJECTS\ALADDINO 2.0`, signalé sans `.git`.
- Dossiers frères signalés (contenu non inspecté) : `V:\10_PROJECTS\ALADDINO` (Git présent), `ALADDINO 1.0` (pas de Git), `ORCHESTRATOR` (Git présent), `SANDBOX` (pas de Git), `test_orch_sandbox`, `test_sandbox_patchgate`.
- La désignation staging/canonique de ces chemins n'est pas connue.
- Le collecteur rapporte que le texte de la ROADMAP et du CHANGELOG local correspond ligne à ligne à la PR #3, mais avec des empreintes binaires différentes dues aux fins de ligne/encodage. Les hashes locaux fournis sont ceux du fichier source ; les hashes de blobs PR sont indiqués en section 9.

Ne pas cloner, déplacer, fusionner ou modifier ces répertoires avant décision humaine sur leur rôle.

## 7. GitHub et CI

État rapporté par Antigravity à l'instant de collecte :
- `main` : `a7b52078b842d55677f560836d28ee64f699b19e`.
- PR #2 : ouverte, non fusionnée ; tête `021f2c46a6688d7068f8533adfe2fba0e03d157d`.
- PR #3 : ouverte, non fusionnée ; tête `53ee172f5f71d3e98da308da8ab7f98aec06a9f6`.
- Issue #1 : ouverte.
- Workflow `AI handoff checklist` : succès rapporté sur les deux PR.
- Protections de `main` : non vérifiées, endpoint d'administration inaccessible au collecteur.

Les PR #2 et #3 modifient des fichiers de pilotage communs. Le collecteur signale un conflit potentiel si les deux branches évoluent/fusionnent dans un ordre défavorable. Au moment du contrôle MAIN-LEAD, GitHub indiquait les deux PR comme `mergeable: true` ; cela n'est pas une autorisation de merge et l'état peut évoluer.

## 8. Mesures et limites

- Workloads WL-001 à WL-005 : `NOT_MEASURED`.
- Aucun benchmark ni test de charge n'a été exécuté.
- La mesure de RAM libre est un instantané unique et ne constitue pas une baseline de performance.
- Protocole proposé, non exécuté : après validation de la topologie et des droits, exécuter les cinq workloads sur entrées synthétiques figées et relever latence, taille de payload, consommation de tokens et taux d'erreur dans `METRICS_BASELINE.csv`.

## 9. Empreintes et références rapportées

| Document | SHA-256 du fichier local | SHA-256 du blob PR #3 rapporté |
|---|---|---|
| ROADMAP | `3063ceba6d00b64a0c66c3724268a3530a2289866d6801f9addd436e1ac8f600` | `d4e69a1c9ac03864ccd1a1bddbe870c938911ac43d06013f6a2f01769cbd54c1` |
| CHANGELOG | `1ac24b2dbafeff62164de4ea9d12b2f3ea185744fed752ad5242c1e7f47d14df` | `e622a4dc74d45d1e1bd146e3949a8cbc0198de949861acfe5641ea001b812859` |

Le rapport indique zéro différence textuelle après normalisation, avec différence d'octets liée aux fins de ligne/encodage. Cette comparaison est rapportée par Antigravity ; elle n'a pas été reproduite dans ce commit.

## 10. Décisions humaines et inconnues restantes

1. Confirmer si ce poste est PC-A, et indiquer si d'autres machines physiques/VM font partie du périmètre.
2. Décider si les rôles Antigravity, DeepSeek Harness, Ollama, ORCHESTRATOR, 1M et 2M doivent être isolés par comptes OS, VM ou machines distinctes. Ne pas présumer que des processus sur une même session sont indépendants.
3. Définir le statut des dossiers `ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`, `SANDBOX` et des répertoires de test : legacy, staging ou canonique.
4. Définir les sources de données et les permissions lecture seule autorisées (Polymarket, RPC/on-chain, Bubblemaps).
5. Définir la topologie réseau approuvée ; aucune route VPN/LAN inter-nœuds n'est établie.
6. Revoir la roadmap v2.0.0 et décider de son approbation ou de ses amendements.
7. Déterminer le séquencement et l'issue de PR #2 et #3. Aucune fusion n'est demandée ni exécutée par ce rapport.

## Conclusion

Ce rapport réduit l'inconnue sur un poste, mais ne valide pas une architecture multi-nœuds. Les sources de données, l'isolation, la topologie et les performances restent ouvertes. PHASE0-001 demeure `IN_PROGRESS`; Phase 1 reste bloquée jusqu'à complétion des critères de sortie et décision humaine.
