# PHASE1-003 — Préparation offline LINK

**Statut :** PREPARED FOR REVIEW — implémentation connectée BLOCKED  
**Date :** 2026-12-30  
**Base vérifiée :** `main` @ `d4cedfca00c3b5f2bcae4e5136ae959a9a5e1068`  
**Branche :** `ai/phase1-003-offline-link-spec-2026-12-30`

## 1. Objet

Préparer la tranche PHASE1-003 sans ouvrir de socket, sans lancer de transport, sans créer de certificat réel et sans utiliser de secret réel. Cette fiche consolide les contrats et spécifications déjà présents ; elle ne crée pas un second protocole concurrent.

## 2. Actifs existants à réutiliser

| Domaine | Fichier existant | État observé |
|---|---|---|
| Spécification LINK/mTLS | `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md` | Spécification détaillée, sections 1–12 ; choix de la section 12 encore PROPOSED |
| HELLO/CAPABILITIES | `src/aladdino/protocol/handshake.py` | Contrats purs, validation stricte, tailles, versions, nonce et durée de vie ; aucun I/O |
| Tests handshake | `tests/test_phase0_007_link_handshake.py` | Tests unitaires offline existants |
| Types de messages | `src/aladdino/protocol/message_types.py` | Enum fermé ; types d'exécution arbitraire interdits |
| Enveloppe/canonicalisation | `src/aladdino/protocol/envelope.py`, `canonical.py` | Contrats existants à réutiliser |
| Idempotence | `src/aladdino/protocol/idempotency.py` | Brique existante à auditer avant extension |
| Bus local | `src/aladdino/orchestration/message_bus.py` | Bus applicatif SQLite ; ce n'est pas un transport réseau |
| Retry durable existant | `tests/test_dev039_role_retry_queue.py` et stockage associé | Retry ROLE_UNAVAILABLE ; ne constitue pas encore une DLQ LINK |

## 3. Écarts à traiter — sans activation

1. **Identité mTLS :** factory TLS, vérification SAN URI ↔ node_id/instance_id, EKU, fingerprint et rotation non livrés dans la tranche actuellement vérifiée.
2. **Révocation :** le registre et ses migrations doivent être audités avant d'ajouter les champs de révocation monotone et le contrôle fail-closed proposés.
3. **Anti-rejeu :** les contrats valident la forme et la fenêtre temporelle du nonce ; la persistance atomique anti-rejeu et sa reprise après redémarrage restent à implémenter/tester.
4. **ACL LINK :** les actions dédiées `LINK_CONTROL`, `LINK_CANCEL`, `LINK_ARTIFACT_READ`, `LINK_ARTIFACT_WRITE` et `REPLAY_DLQ_ENTRY` ne doivent pas être considérées comme autorisées avant leur ajout contrôlé à la matrice.
5. **ACK et DLQ :** aucun composant ne doit être qualifié de DLQ LINK sur la seule base de la queue ROLE_UNAVAILABLE. Le stockage DLQ doit être séparé, durable, borné, expurgé et rejouable uniquement via opération typée.
6. **Transport :** aucun listener, socket, bind loopback, handshake TLS réel ou fallback HTTP n'est autorisé par cette préparation.

## 4. Profil de référence à faire approuver

La section 12.7 de la spécification PHASE0-006 propose déjà des bornes numériques (HELLO 8 KiB, CAPABILITIES 16 KiB, enveloppe 1 MiB, handshake 5 s, 8 connexions simultanées, 5 tentatives, backoff 1–30 s, jitter 0–25 %, DLQ 7 jours/10 000 entrées). Ces valeurs restent PROPOSED ; elles ne sont pas promues en configuration active par cette fiche.

Les choix de SAN URI, révocation locale fail-closed, empreinte SHA-256, fenêtre de rotation, mapping ACL et dépendance de certificats de test restent également soumis à revue MAIN-AUDIT et décision HUMAIN, conformément aux sections 9 et 12.12 de PHASE0-006.

## 5. Séquence de livraison

- **Tranche A — revue de spécification :** MAIN-AUDIT vérifie les hypothèses, les actions ACL, les valeurs et les tests négatifs ; HUMAIN approuve explicitement les choix qui modifient la politique de sécurité.
- **Tranche B — contrats purs :** après approbation, compléter les contrats et tests sans I/O, sans TLS et sans socket.
- **Tranche C — persistance simulée :** après validation des contrats, développer les tables anti-rejeu, ACK/idempotence et DLQ sur SQLite temporaire ; tests de reprise et de corruption fail-closed.
- **Tranche D — TLS de test :** seulement après décision distincte sur la dépendance et le périmètre, utiliser des certificats éphémères de test dans `tmp_path`, sans clé réelle.
- **Tranche E — transport connecté :** reste interdit jusqu'à un GO HUMAIN distinct couvrant explicitement ouverture de socket, bind loopback, certificats et activation. Aucun GO de ce type n'est enregistré ici.

## 6. Critères de sortie de la préparation

- [x] Inventaire des contrats, tests et composants existants effectué depuis `main`.
- [x] Écarts entre handshake pur, bus local, retry métier et future DLQ LINK explicités.
- [x] Séquencement sans I/O et garde-fous d'activation documentés.
- [ ] Revue indépendante MAIN-AUDIT reçue.
- [ ] Décision HUMAIN sur les valeurs et choix de sécurité de la section 12.
- [ ] Tranches B/C réalisées et CI verte après approbation.
- [ ] GO HUMAIN distinct avant toute activité connectée.

## 7. Conclusion

PHASE1-003 est préparée sur le plan documentaire, mais reste **BLOCKED** pour l'implémentation qui modifierait les contrats de sécurité et pour toute activité connectée. Les contrats HELLO/CAPABILITIES existants doivent être réutilisés ; aucun doublon de protocole ou de suite de tests n'est créé. Les sources de référence sont `docs/DEV/PHASE0-006-LINK-SECURE-TRANSPORT-SPEC.md`, `src/aladdino/protocol/handshake.py` et `tests/test_phase0_007_link_handshake.py`.
