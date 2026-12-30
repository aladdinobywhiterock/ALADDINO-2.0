# SECURITY_REPORT — ALADDINO 2.0 (rapport interne, non signé MAIN-AUDIT)

**Date :** 2026-12-30  
**Périmètre :** contrôles offline du dépôt (tests, matrice ACL, redaction, LINK non connecté).  
**Statut :** `FACT_REPORTED` — aucune validation MAIN-AUDIT signée, aucun GO LINK.

## 1. Méthode

1. Inventaire des contrôles existants par lecture du code et des tests.
2. Exécution locale : `python -m pytest tests/ --tb=short -o addopts=""`.
3. Rédaction de `security/TEST_MATRIX.csv` liant chaque menace à un test nommé.
4. Aucun test de charge, aucun scan réseau, aucune activation LINK.

## 2. Résultats observés

- Suite complète : **596 passed, 1 skipped** (81.06 s → dernière mesure consignée dans `PROJECT_STATE.md` ; 80.34 s sur le HEAD `851296a`).
- Le test ignoré est le cas symlink de `tests/test_dev050_artifact_store.py` (symlink non supporté par la plateforme d'exécution).
- Aucun test lié à un transport LINK connecté ou à mTLS : ces périmètres restent interdits (DEC-0020/0021).

## 3. Contrôles couverts (extraits)

| Domaine | Contrôle | Test |
|---|---|---|
| Identité / ACL | token requis, rôle vérifié, nœud révoqué/expiré | `tests/test_dev031_auth_middleware.py`, `tests/test_dev029_identity.py` |
| GO humain | nonce atomique, manifeste exact, expiration, rejeu | `tests/test_dev024_go_allowlist.py` |
| Allowlist ORCHESTRATOR | types interdits, arguments stricts | `tests/test_dev024_go_allowlist.py` |
| Sandbox fichiers | traversal refusé | `tests/test_dev033_operations.py` |
| Artefacts | hash, corruption, symlink, taille | `tests/test_dev050_artifact_store.py` |
| JSON | clés dupliquées, NaN/Infinity | `tests/test_dev047_strict_json.py` |
| LINK (hors transport) | HELLO anti-rejeu, capabilities, downgrade | `tests/test_dev049_hello_anti_replay.py`, `tests/test_dev046_capability_negotiation.py` |
| Retry / DLQ | erreurs terminales, redaction, rejeu autorisé | `tests/test_dev048_link_dlq.py` |
| Observabilité | redaction avant persistance | `tests/test_phase1_002_security_observability.py` |
| Board | aveugle, intégrité d'agrégation | `tests/test_dev020_blind_chair.py`, `tests/test_dev044_board_aggregation.py` |

## 4. Limites connues

- mTLS, certificats de nœuds, transport HTTPS inter-nœuds : non implémentés.
- La signature cryptographique du GO reste un stockage SQLite (risque résiduel accepté, DEC-0019).
- Aucune revue MAIN-AUDIT signée de ce rapport.
- Aucun test de charge ni scan de vulnérabilités (non autorisés à ce stade).

## 5. Conclusion

Les contrôles offline listés sont exécutés par la suite pytest et la CI. Le rapport n'est **pas** une validation de sécurité complète : il constate l'état des contrôles locaux et laisse la validation formelle à MAIN-AUDIT et HUMAIN.
