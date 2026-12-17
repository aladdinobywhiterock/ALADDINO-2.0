# NETWORK_MAP — ALADDINO 2.0

## Aujourd'hui

- Serveur HTTP 127.0.0.1:8090 (loopback, CSP stricte, Origin + Host check).
- SQLite local WAL : data/aladdino.db, board.db, go.db.
- Adaptateurs modeles : HTTP sortant optionnel (validation + SSRF guard + pinning IP).
- Aucun port public ouvert.
- Aucune communication inter-noeuds : MONO-POSTE.
- Aucun connecteur Polymarket/Polygon/Bubblemaps actif (DEV-021 = normaliseurs offline).

## Cible (Phase 3+)

- LAN / VPN entre PC-A (MAIN-LEAD), PC-B (1M/2M), PC-C (Board).
- mTLS entre noeuds, certificat lie a node_id + roles.
- Aucun port expose Internet par defaut.
- Quotas, rate limits, timeouts, taille maximale par message.

## Criteres de sortie

- [x] Reseau actuel documente.
- [ ] Topologie cible : a decider HUMAIN.
- [ ] Fournisseurs RPC / APIs / VPN : a decider.
