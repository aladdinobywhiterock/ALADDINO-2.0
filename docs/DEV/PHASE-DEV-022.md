# PHASE-DEV-022 — ALADDINO LINK (enveloppe, idempotence, machine a etats)

## Contenu

- `src/aladdino/protocol/canonical.py` : `canonical_json` (RFC 8785-like : cles triees, sans espaces, UTF-8), `sha256_hex`, `sha256_prefixed`, `payload_hash`.
- `src/aladdino/protocol/message_types.py` : enum fermee `MessageType` (transport + Board + validation/audit), `FORBIDDEN_MESSAGE_TYPES`, `KNOWN_ROLES`.
- `src/aladdino/protocol/envelope.py` : `Endpoint`, `MessageEnvelope`, `build_envelope`. Validation : protocol/version, `idempotency_key` scope (`:`), `expires_at > created_at`, `payload_sha256` et `payload_size_bytes` recalcules et verifies. `is_expired()`, `canonical_hash()`, `to_dict()`.
- `src/aladdino/protocol/idempotency.py` : `IdempotencyStore` (SQLite WAL), `accept()` (meme cle + meme hash -> existant, hash diff -> `IdempotencyConflict`), `record_ack()` (ACK durable apres insert), `get()`, `221()`.
- `src/aladdino/protocol/state_machine.py` : `TaskState` (18 etats, roadmap §7.3), `TERMINAL_STATES`, `VALID_TRANSITIONS`, `can_transition`, `assert_transition`. Transitions interdites cles : `ERROR->VERIFIED`, `CANCELLED->RUNNING`, `CREATED->RUNNING`.
- `tests/test_dev022_aladdino_link.py` : 32 tests.

## Regles

- Enveloppe signee par hash canonical du payload : toute alteration casse la validation.
- Idempotence durable : un ACK n'est enregistre qu'apres insertion en base (rejeu apres crash = OK).
- Types interdits (`RUN_SHELL`, `EXECUTE_COMMAND`, `MERGE_CANONICAL`, ...) refuses a l'enum.
- Aucun etat terminal ne peut transitionner.
- JSON reste format de reference (CBOR non implemente).

## Limites

- Pas encore de serveur/client HTTPS ni de negociation de capacites (`HELLO`/`CAPABILITIES`).
- Pas de retry/backoff ni dead-letter.
- Pas de mTLS ni d'identite de noeud (Phase 3).

## Validation

- ``python -m pytest -q tests`` -> **221 passed**.
