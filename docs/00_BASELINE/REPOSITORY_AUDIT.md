# REPOSITORY_AUDIT — ALADDINO 2.0

> Audit en lecture seule au 2026-12-17.

## Etat observe

| Element | Valeur |
|---|---|
| Branche par defaut | `main` |
| HEAD | `9e34064` |
| Nombre de phases livrees | DEV-001 -> DEV-034 (34) |
| Tests | `python -m pytest -q tests` -> **404 passed** |
| CI | `.github/workflows/ai-handoff-check.yml` |
| Licence | **non verifiee** |
| Protection de branche | **non verifiee** |
| Secrets scannes | **non verifie** |

## Arborescence (extrait)

src/aladdino/
api/ server.py
domain/ models.py, state_machine.py, board.py, disagreement.py, calibration.py
storage/ sqlite_store.py, migrations.py, board_store.py
orchestration/ coordinator.py, executor.py, message_bus.py, builtin_handlers.py,
board_aggregation.py, board_runtime.py, chair.py,
sandbox.py, audit_journal.py, operations.py
adapters/ base.py, registry.py, ollama_adapter.py, providers.py,
http_transport.py, endpoint_validator.py, security_guard.py,
tickets.py, node_client.py, ticket_dispatcher.py
protocol/ canonical.py, envelope.py, idempotency.py,
message_types.py, state_machine.py
ingestion/ snapshot.py, polymarket.py, polygon.py, quality.py
engines/ scoring.py, portfolio.py, backtest.py
governance/ go_approval.py, allowlist.py,
node_registry.py, access_matrix.py, identity.py
ui/static/ index.html, styles.css, app.js, logo.png, favicon.png, fonts/
tests/ ~30 fichiers, 404 tests
docs/ DEV/, AI_HANDOFF.md, 00_BASELINE/


## Couverture roadmap

- OK : §4 Board, §5 Ingestion offline, §6 Moteurs quant, §7 ALADDINO LINK enveloppe/FSM, §8 Statuts/GO, §10 Allowlist
- Partiel : §3 Identite (sans mTLS), §9 Adaptateurs (sans routage role)
- Non fait : §8 Capacites/fallback, connecteurs reseau reels, HELLO/CAPABILITIES, retry/DLQ

## Ce qui n'existe PAS

- §3 mTLS, certificats de noeuds verifies
- §5 connecteurs reseau Polymarket/Polygon/Bubblemaps
- §6 stress tests parametres, VaR parametrique / Monte Carlo
- §7 HELLO/CAPABILITIES, retry/backoff/DLQ, transport HTTPS inter-noeuds
- §9 routage automatique 1M vs 2M selon owner
- §4 UI Red Team / Fact-Checker / Risk Officer
- §4 reproduction d'une deliberation passee a partir de snapshots archives
