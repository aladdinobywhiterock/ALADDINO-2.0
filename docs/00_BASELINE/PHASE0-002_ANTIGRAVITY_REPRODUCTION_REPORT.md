# PHASE0-002 — Rapport Antigravity de collecte locale reproduite

- Mission : PHASE0-002, référence docs/00_BASELINE/AGENT_HANDOFF_NEXT.md
- Agent : Antigravity IDE 2.10.0 ; session déclarée Gemini 4 Hydrogen (High)
- Collecte UTC : 2026-12-16T16:33:50Z à 2026-12-16T16:34:52Z
- Poste : Windows 11 observé ; rôle PC-A NON ATTRIBUÉ.
- Mode : lecture seule ; aucun benchmark, scan, changement local, push ou merge.
- Statut : PHASE0-001 IN_PROGRESS ; Phase 1 BLOCKED.

## Limites d'indépendance

Ce rapport couvre uniquement Antigravity. Antigravity était déjà le collecteur initial et partage le même hôte Windows que DeepSeek Harness. Il ne signe ni la contre-vérification DeepSeekHarness ni la revue MAIN-AUDIT. Les deux restent à réaliser séparément.

## Méthodes et observations reproduites

Les commandes PowerShell/Python ci-dessous ont été exécutées aux horodatages indiqués. Les sorties sont expurgées des IP locales non nécessaires.

### Matériel, OS et GPU — 16:33:50Z

Commande :
```powershell
Get-CimInstance Win32_OperatingSystem | Select Caption,Version,BuildNumber,OSArchitecture
Get-CimInstance Win32_Processor | Select Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed
Get-CimInstance Win32_VideoController | Select Name,AdapterRAM,DriverVersion
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
```

Sorties :
- Windows 11 Famille, version 10.0.26300, build 26300, 64 bits.
- Intel Core i7-10750H, 6 cœurs / 12 threads, 2592 MHz.
- NVIDIA GeForce RTX 2070 Max-Q ; WMI AdapterRAM 4293918720 octets ; nvidia-smi confirme 8192 MiB ; pilote 621.47 / 32.0.16.2147.
- Intel UHD Graphics ; WMI AdapterRAM 1073741824 octets ; pilote 27.20.100.8935.

Note : la propriété WMI AdapterRAM plafonne ici autour de 4 GiB ; retenir nvidia-smi pour la VRAM NVIDIA.

### Privilèges et outils — 16:33:56Z

Commande :
```powershell
[Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
git --version; python --version; py --list; node --version; npm --version; pnpm --version; docker --version
$PSVersionTable.PSVersion
```

Sorties :
- IsAdmin=False.
- Git 2.55.0.windows.5 ; Python 3.12.10 ; py --list : aucun Python enregistré auprès du launcher.
- Node v26.12.1 ; npm 10.9.3 ; pnpm 11.28.10.
- Docker 29.9.2 ; avertissement : accès refusé à V:\60_SYSTEM\Docker\config\config.json.
- PowerShell 5.1.26100.10248.

### RAM et disques — 16:34:41Z

Mesure via GlobalMemoryStatusEx et shutil.disk_usage :
- RAM totale : 34,111,791,104 octets = 31.77 GiB.
- RAM disponible : 5,046,349,824 octets = 4.7 GiB à cet instant.
- C: total 1,022,195,920,896 octets ; libre 182,003,458,048 octets.
- V: total 107,372,081,152 octets ; libre 71,139,860,480 octets.

### Processus IA, Ollama, adaptateurs et routes — 16:34:22Z

- Processus : Antigravity IDE 2.10.0 ; DeepSeek Harness 0.2.2.0 / 0.2.2-rc.5 ; ollama et ollama app.
- Ollama 0.40.15.
- Modèles listés : saluki:latest (7.9 GB), llama3-abliterated-tools:latest (4.9 GB), llama3-abliterated:latest (4.9 GB), flint:40b-a2b-q4_1 (25 GB), gemma4:26b-a4b (18 GB), gemma4:26b (18 GB), deepseek-r1:14b (9.0 GB), ghunghab/qwen3.8-9b-distill:q4km (5.8 GB), deepseek-r1:7b (4.7 GB), qwen2.5:7b (4.7 GB), qwen2.5:3b (1.9 GB), qwen3:1.7b (1.4 GB), qwen3.5:9b (6.6 GB), qwen2.5-coder:7b (4.7 GB), llama3.1:8b (4.9 GB).
- Adaptateurs : VirtualBox Host-Only #2 et Host-Only Up à 1 Gbps ; Wi-Fi Intel AX201 Up à 866.7 Mbps ; Realtek Gaming GbE Family Controller #2 Disconnected ; vEthernet (WSL (Hyper-V firewall)) Up à 10 Gbps.
- Route par défaut : Wi-Fi vers 192.168.1.1 ; réseau Wi-Fi 192.168.1.0/24 ; VirtualBox 192.168.56.0/24 et 169.254.0.0/16 ; WSL/Hyper-V 192.168.112.0/20.
- Proxy WinHTTP : accès direct, sans proxy.
- IP locales spécifiques masquées dans ce rapport.

### Workspace et empreintes — 16:34:28Z et 16:34:52Z

- V:\10_PROJECTS\ALADDINO 2.0 ne contient pas de répertoire .git.
- Le workspace contient ROADMAP_ALADDINO_2.0.md (150637 octets) et CHANGELOG_ALADDINO_2.0.md (14503 octets).
- SHA-256 local ROADMAP : 3063ceba6d00b64a0c66c3724268a3530a2289866d6801f9addd436e1ac8f600.
- SHA-256 local CHANGELOG : 1ac24b2dbafeff62164de4ea9d12b2f3ea185744fed752ad5242c1e7f47d14df.
- Dossiers frères : ALADDINO (Git présent), ALADDINO 1.0 (sans Git), ALADDINO 2.0 (sans Git), ORCHESTRATOR (Git présent), SANDBOX (sans Git), test_orch_sandbox (sans Git), test_sandbox_patchgate (sans Git). Leur contenu n'a pas été inspecté.
- HEAD PR3 observé : af5247b6e64d444637dc45939a509bb8c8fca2eb ; main : a7b52078b842d55677f560836d28ee64f699b19e.
- Hash des blobs Git PR3 : ROADMAP d4e69a1c9ac03864ccd1a1bddbe870c938911ac43d06013f6a2f01769cbd54c1 ; CHANGELOG e622a4dc74d45d1e1bd146e3949a8cbc0198de949861acfe5641ea001b812859.

## Qualification des constats

| Constat | Qualification | Limite |
|---|---|---|
| OS, CPU, GPU, RAM, disques, privilèges, versions outils | FACT_VERIFIED par collecte Antigravity reproduite | Pas encore de revue MAIN-AUDIT |
| Applications IA présentes et modèles Ollama listés | FACT_VERIFIED par collecte Antigravity | Configuration interne et exécution des modèles non testées |
| Session Gemini 4 Hydrogen (High) | FACT_REPORTED | Métadonnée de session |
| Réseau et routes IPv4 affichés | FACT_VERIFIED par collecte Antigravity | Ne prouve pas l'accessibilité inter-nœuds ni les règles firewall |
| Workspace sans .git et hashes observés | FACT_VERIFIED par collecte Antigravity | N'établit pas le statut staging/canonique |
| PC-A / PC-B / PC-C et topologie multi-nœuds | UNKNOWN | Décision humaine et inventaire complémentaire requis |
| Isolation forte des agents | INFERENCE / risque à analyser | Partage d'hôte/session ; architecture de sécurité non auditée |
| Exécution réelle, vitesse et qualité des modèles | UNKNOWN | Aucun benchmark autorisé |
| Accès Polymarket, RPC, Bubblemaps, règles firewall et protection main | UNKNOWN / INSUFFICIENT_DATA | Non inspectés ou accès admin insuffisant |

## Divergences avec PHASE0-001

1. RAM disponible : 1.4 GB à 16:18:21Z contre 4.7 GB à 16:34:41Z. Mesures instantanées ; ne pas en déduire une capacité soutenue.
2. C: libre : environ 181.85 GB puis 182.00 GB ; V: environ 71.09 GB puis 71.14 GB.
3. L'inventaire complet inclut Realtek Ethernet 2 (déconnecté) et précise le nom de l'interface WSL/Hyper-V.
4. Les routes IPv4 sont maintenant documentées ; elles n'étaient pas présentes dans le premier relevé.
5. WMI AdapterRAM sous-estime/plafonne la VRAM ; nvidia-smi confirme 8192 MiB.
6. La tête PR3 a évolué au fil des commits de consolidation ; à l'instant de cette collecte elle est observée à af5247b6e64d444637dc45939a509bb8c8fca2eb.
7. Les sorties brutes expurgées sont maintenant consignées ici, contrairement au premier rapport synthétisé.

## Inconnues et limites restantes

- Désignation humaine du poste ; existence et rôles d'autres nœuds.
- Architecture d'isolation entre Antigravity, DeepSeek Harness et Ollama.
- Réseau inter-nœuds, VPN éventuel et règles firewall effectives.
- Rôle des dépôts/dossiers ALADDINO, ALADDINO 1.0, ORCHESTRATOR, SANDBOX et tests.
- Configurations internes DeepSeek Harness et Docker (non inspectées, accès refusé pour le fichier Docker).
- Accès Polymarket, RPC/on-chain, Bubblemaps.
- Protection effective de main et arbitrages PR #2, PR #3, Issue #1.
- Approbation de la roadmap v2.0.0.

## Actions explicitement non exécutées

Aucune installation ou mise à jour ; aucun benchmark, chargement de modèle ou test de charge ; aucun scan réseau/ports ni ping sweep ; aucun changement firewall/configuration ; aucune lecture de secrets ou .env ; aucun contenu des dossiers frères inspecté ; aucune écriture dans le workspace ; aucun commit/push/merge exécuté par Antigravity.

## Propositions soumises à MAIN-LEAD (non appliquées)

1. Mettre à jour ENVIRONMENT_INVENTORY avec les constats reproduits, routes et adaptateurs ; conserver PC-A non confirmé.
2. Ajouter une question sur l'usage prévu de WSL/Hyper-V et VirtualBox comme éventuel mécanisme d'isolation.
3. Mettre à jour DEC-0005 pour refléter les preuves reproduites, en attente de DeepSeekHarness et MAIN-AUDIT.
4. Maintenir PHASE0-001 IN_PROGRESS et Phase 1 BLOCKED.

**Ce rapport n'est ni une revue indépendante MAIN-AUDIT, ni un GO humain, ni une approbation de Phase 0.**
