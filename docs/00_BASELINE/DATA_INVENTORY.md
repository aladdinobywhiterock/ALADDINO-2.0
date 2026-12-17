# DATA_INVENTORY — ALADDINO 2.0

## Donnees locales

| Donnee | Emplacement | Sensibilite | Retention |
|---|---|---|---|
| Taches + etats | data/aladdino.db (SQLite) | moyenne | indefinie |
| Messages bus | data/aladdino.db | moyenne | indefinie |
| Executions | data/aladdino.db | moyenne | indefinie |
| Approbations humaines | data/aladdino.db | elevee | indefinie |
| Configs modeles | data/aladdino.db (sans secrets) | faible | indefinie |
| Opinions Board | board.db | elevee | indefinie |
| Challenges / syntheses | board.db | elevee | indefinie |
| GO humains | go.db | critique | indefinie |
| Snapshots ingestion | (en memoire, pas persistes) | moyenne | n/a |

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

## Criteres de sortie

- [x] Donnees actuelles listees.
- [x] Donnees prevues listees.
- [ ] ToS / licences : a verifier par connecteur.
- [ ] Retention, RPO, RTO : a decider HUMAIN.
