# DATA_INVENTORY — ALADDINO 2.0

## Donnees locales

| Donnee | Emplacement | Sensibilite | Retention |
|---|---|---|---|
| Taches + etats | `data/aladdino.db` | moyenne | indefinie |
| Messages bus | `data/aladdino.db` | moyenne | indefinie |
| Executions | `data/aladdino.db` | moyenne | indefinie |
| Approbations humaines | `data/aladdino.db` | elevee | indefinie |
| Configs modeles | `data/aladdino.db` | faible | indefinie |
| Opinions Board | `data/board.db` | elevee | indefinie |
| Challenges / syntheses | `data/board.db` | elevee | indefinie |
| GO humains | `data/go.db` | critique | indefinie |
| Noeuds + tokens hashes | `data/nodes.db` | elevee | indefinie |
| Journal d'audit | `data/audit.db` | moyenne | indefinie |
| Sandbox staging/canonical/deploy | `data/sandbox/` | moyenne | indefinie |
| Snapshots ingestion | en memoire (pas persistes) | moyenne | n/a |

Note : `data/` est dans `.gitignore` depuis DEV-028.

## Donnees prevues (Phase 5+)

| Donnee | Source | Sensibilite | Contrainte |
|---|---|---|---|
| Metadonnees marches Polymarket | Gamma API | publique | ToS a verifier |
| Trades Polymarket | Data API | publique (pseudonymes) | ToS a verifier |
| Carnet CLOB | CLOB API | publique | lecture seule |
| Transferts Polygon PoS | RPC | publique | finalite |
| Clusters Bubblemaps | API Bubblemaps | publique | API key + quotas |
| Prix / volumes | marche externe | publique | licences |

## PII

- Wallets : pseudonymes.
- Aucun email, aucun nom reel.
- GO approver : identifiant manuel.
- Tokens de noeuds : hashes en base (jamais relus).

## Criteres de sortie

- [x] Donnees actuelles listees
- [x] Donnees prevues listees
- [ ] ToS / licences : a verifier par connecteur
- [ ] Retention, RPO, RTO : a decider HUMAIN
