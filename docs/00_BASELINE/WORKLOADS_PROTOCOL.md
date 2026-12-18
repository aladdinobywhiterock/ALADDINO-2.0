# PHASE0-001 — Protocole de mesure des workloads WL-001 à WL-005

**Statut :** APPROVED_BY_HUMAN le 2026-12-18
**Base :** DEC-0018 (mesures autorisées sur entrées synthétiques figées, sans réseau ni données de production)
**Mode :** local uniquement, hors réseau, hors production

## 1. Portée

Ce protocole définit la MÉTHODE de mesure des workloads WL-001 à WL-005 définis dans `docs/00_BASELINE/WORKLOADS.json`. Il ne redéfinit pas les workloads : leur contenu, leurs entrées et leurs objectifs restent ceux du fichier canonique.

## 2. Règles

- Entrées strictement synthétiques et figées (déterministes, reproductibles, versionnées avec hash).
- Aucun accès réseau (aucun appel Ollama distant, aucun endpoint modèle, aucun Polymarket/RPC/Bubblemaps).
- Aucune donnée de production (aucun board.db/go.db/nodes.db réel, aucune donnée utilisateur).
- Aucune modification de configuration locale, aucun secret réel.
- Chaque mesure est horodatée UTC et associée à un identifiant d'exécution.
- Un workload non mesurable est documenté comme tel avec justification, sans invention de valeur.

## 3. Métriques

Métriques transverses (en plus de celles spécifiques à chaque workload dans `WORKLOADS.json`) :

- `workload_id` (WL-001..WL-005)
- `run_id` (UUID par exécution)
- `started_at_utc`, `finished_at_utc`, `duration_ms`
- `input_hash_sha256` (hash des entrées synthétiques figées)
- `payload_size_bytes`
- `tokens_in`, `tokens_out` (si modèle local)
- `latency_ms`
- `error_count`, `error_kind`
- `peak_ram_mb`, `peak_vram_mb` (outils standards, non intrusifs)
- `notes` (conditions particulières)

## 4. Sortie

Les résultats sont écrits dans `docs/00_BASELINE/METRICS_BASELINE.csv` — une ligne par exécution. Le fichier existant est conservé ; les nouvelles exécutions s'ajoutent à la suite.

## 5. Procédure

1. Vérifier que les entrées synthétiques du workload sont présentes et figées (hash constant).
2. Exécuter le workload localement, hors réseau (vérifier l'absence de socket sortant via `Get-NetTCPConnection` avant/après).
3. Relever les métriques listées en section 3.
4. Ajouter la ligne au CSV.
5. Documenter toute non-mesurabilité avec justification explicite.

## 6. État actuel

- WL-001 à WL-005 : **définis, non mesurés** (`NOT_MEASURED`).
- Aucune exécution effectuée à ce jour.
- `METRICS_BASELINE.csv` : aucune ligne ajoutée.

## 7. Limites

- Le protocole ne couvre pas les performances en conditions réseau ou production.
- Les relevés RAM/VRAM sont instantanés et peuvent être affectés par d'autres processus (Antigravity, DeepSeek Harness, Ollama).
- Un rapport MAIN-AUDIT reste requis pour valider la méthode et les résultats ; ce protocole ne vaut pas validation.

## 8. Garde-fous

- Aucune ouverture de port, aucun appel réseau, aucun secret réel.
- Aucun changement de configuration locale sans décision HUMAIN dédiée.
- PHASE0-001 reste `IN_PROGRESS` jusqu'à satisfaction de tous les critères de sortie.

## 9. Fixtures (mise a jour 2026-12-18)

- Fichier : 	ests/fixtures_workloads.json (WL-001, WL-002, WL-003).
- Script : scripts/measure_workloads.py.
- Documentation : docs/00_BASELINE/WORKLOADS_FIXTURES.md.
- WL-004, WL-005 : NOT_MEASURABLE sous §2 (necessitent un endpoint modele).
- Aucune mesure executee ; aucune ligne WL dans METRICS_BASELINE.csv.
