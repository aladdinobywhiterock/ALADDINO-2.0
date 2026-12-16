# Inventaire des environnements — ALADDINO 2.0

- **Statut :** PARTIEL — un poste observé, topologie multi-nœuds et éléments de sécurité non confirmés.
- **Date du relevé :** 2026-12-16T16:18:21Z (rapport Antigravity).
- **Rapport détaillé :** [PHASE0-001_LOCAL_COLLECTION_REPORT.md](PHASE0-001_LOCAL_COLLECTION_REPORT.md).
- **Qualification :** valeurs enregistrées comme faits rapportés par Antigravity ; sorties brutes non jointes et revue MAIN-AUDIT encore requise.
- **Règle :** ne pas extrapoler les constats d'un poste aux autres nœuds.

## Poste observé — rôle logique non attribué

| Champ | Valeur rapportée |
|---|---|
| Identifiant logique | Poste Windows observé ; PC-A NON CONFIRMÉ |
| OS | Windows 11 Famille 10.0.26300, build 26300, AMD64 |
| CPU | Intel Core i7-10750H, 6 cœurs / 12 threads |
| RAM | 31,77 GB total ; 1,4 GB libre au moment du relevé (instantané) |
| GPU | NVIDIA RTX 2070 Max-Q, 8 GiB VRAM ; Intel UHD Graphics |
| Disques | C: ~952 GiB total / ~169,36 GiB libres ; V: ~100 GiB / ~66,20 GiB libres |
| Compte | compte Windows standard, non administrateur |
| Git / Python | Git 2.55.0.windows.5 ; Python 3.12.10 |
| Node / npm / pnpm | 26.12.1 / 10.9.3 / 11.28.10 |
| Docker / PowerShell | Docker 29.9.2 ; PowerShell 5.1.26100.10248 |

## Agents et modèles observés sur ce poste

- Antigravity IDE 2.10.0 ; session déclarée Gemini 4 Hydrogen (High).
- DeepSeek Harness 0.2.2.0 / 0.2.2-rc.5 ; processus présent, configuration et endpoints non inspectés.
- Ollama 0.40.15 ; 15 modèles locaux listés. Voir le rapport détaillé pour les tags et tailles.
- Antigravity, DeepSeek Harness et Ollama sont signalés sur le même hôte ; Antigravity et DeepSeek Harness partagent la même session Windows. Leur indépendance technique n'est pas démontrée.

## Réseau et accès

- Wi-Fi Intel AX201 et adaptateurs virtuels Hyper-V / VirtualBox signalés actifs.
- Aucun adaptateur VPN actif visible dans le relevé ; route inter-nœuds inconnue.
- Proxy WinHTTP : accès direct rapporté.
- Ports/pare-feu non scannés ; règles effectives inconnues.
- Accès Polymarket, RPC/on-chain et Bubblemaps non vérifiés.
- GitHub HTTPS/API en lecture seule fonctionnel hors sandbox selon le collecteur.

## Workspace et topologie

- Workspace `V:\10_PROJECTS\ALADDINO 2.0` signalé sans `.git`.
- PC-A n'est qu'une hypothèse de rôle : décision humaine attendue. PC-B, PC-C et autres machines/VM : UNKNOWN.
- Statut staging/canonique du workspace et des dossiers frères : UNKNOWN.
- Dossiers frères signalés sans inspection de contenu : `ALADDINO`, `ALADDINO 1.0`, `ORCHESTRATOR`, `SANDBOX`, `test_orch_sandbox`, `test_sandbox_patchgate`.

## Mesures et limites

- Workloads WL-001 à WL-005 : NOT_MEASURED.
- 1,4 GB de RAM libre est une mesure instantanée, pas une baseline de performance.
- Aucun benchmark ni test de charge exécuté.
- Le détail des commandes, sources et inconnues figure dans `PHASE0-001_LOCAL_COLLECTION_REPORT.md`.

## À compléter / décisions humaines

- Confirmer ou refuser l'attribution PC-A pour ce poste ; ne pas inférer cette décision du rapport.
- Inventorier les autres nœuds éventuels et leurs rôles.
- Définir les frontières d'isolation des agents et de l'orchestrateur.
- Cartographier les permissions, le pare-feu et les routes réseau sans scan non autorisé.
- Identifier les sources de données et accès lecture seule autorisés.
- Déterminer les zones staging/canonique et le statut des dépôts locaux existants.
- Faire reproduire les constats par MAIN-AUDIT et conserver les preuves non sensibles.


## Reproduction Antigravity — PHASE0-002 (2026-12-16T16:33:50Z–16:34:52Z)

Le rapport détaillé et les sorties expurgées sont consignés dans `PHASE0-002_ANTIGRAVITY_REPRODUCTION_REPORT.md`. Les valeurs ci-dessous sont **FACT_VERIFIED par une seconde collecte Antigravity**, pas encore auditées indépendamment par MAIN-AUDIT.

- RAM totale 31,77 GiB ; disponible 4,7 GiB à 16:34:41Z. Le premier relevé indiquait 1,4 GiB à 16:18:21Z : ces valeurs sont des instantanés volatils.
- GPU NVIDIA RTX 2070 Max-Q : 8192 MiB confirmés par `nvidia-smi`. La propriété WMI `AdapterRAM` renvoie 4293918720 octets et n'est pas fiable pour la capacité VRAM dans ce cas.
- C: libre 182003458048 octets ; V: libre 71139860480 octets.
- Docker 29.9.2 ; avertissement d'accès refusé à son fichier de configuration. Ne pas tenter de lire/contourner les permissions.
- Adaptateurs/liaisons : Realtek Ethernet 2 déconnecté ; Wi-Fi AX201 actif ; VirtualBox Host-Only #1/#2 actifs ; vEthernet WSL/Hyper-V actif.
- Routes visibles : route par défaut Wi-Fi via 192.168.1.1 ; réseau Wi-Fi 192.168.1.0/24 ; VirtualBox 192.168.56.0/24 et 169.254.0.0/16 ; WSL/Hyper-V 192.168.112.0/20. Cela ne prouve ni connectivité inter-nœuds ni règles firewall effectives.
- Workspace `V:\\10_PROJECTS\\ALADDINO 2.0` sans .git ; hashes ROADMAP/CHANGELOG locaux reproduits et blobs PR3 identifiés dans le rapport.
- Le rôle PC-A reste NON CONFIRMÉ ; aucun autre nœud n'a été inventorié.
- La qualification reste limitée à la collecte Antigravity. Contre-vérification DeepSeekHarness et revue MAIN-AUDIT encore attendues.
