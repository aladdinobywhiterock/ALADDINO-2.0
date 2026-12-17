# PHASE-DEV-021 — Ingestion offline (Polymarket / Polygon / snapshots)

## Contenu

- `src/aladdino/ingestion/snapshot.py` : `canonical_json` (RFC 8785-like, cles triees, sans espaces), `sha256_hex`, `SourceRun`, `SnapshotManifest`, `build_manifest`, `verify_records`.
- `src/aladdino/ingestion/polymarket.py` : `normalize_market`, `normalize_trade` (Decimal pour prix/size, notional quantifie), `dedupe_trades`.
- `src/aladdino/ingestion/polygon.py` : `normalize_transfer` (chain_id, block_hash, tx_hash, log_index, montant Decimal, is_native), `reconcile_reorg` (blocs orphelins sur mismatch de block_hash).
- `src/aladdino/ingestion/quality.py` : `QualityStatus` (COMPLETE/PARTIAL/STALE/UNAVAILABLE/INVALID), `QualityReport`, `assess_completeness`.
- `tests/test_dev021_ingestion.py` : 24 tests.

## Regles

- Aucun appel reseau : les normaliseurs ne recoivent que des dicts deja recuperes.
- Montants financiers en `Decimal` (pas de float).
- Deduplication stable par `trade_id`.
- Reorg : un bloc dont le `block_hash` observe != hash stocke est orphelin.
- Snapshot : hash SHA-256 sur la serialisation canonique ; manifeste separe.

## Validation

- ``python -m pytest -q tests`` -> **189 passed**.
