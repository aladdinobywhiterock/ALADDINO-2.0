# PHASE-DEV-015 — Identité des approbations (token serveur)

## Problème

`decided_by` sur `/api/approvals/<id>/decide` est une déclaration client : un appelant
peut écrire n'importe quelle identité. Le endpoint renvoyait un `notice` mais aucune
enforcement. Risque : audit trail falsifiable.

## Solution

Introduire un token serveur optionnel via variable d'environnement :

- `ALADDINO_HUMAN_TOKEN` : si défini (non vide), tout `decide` doit fournir
  un header `X-Human-Token` égal. Sinon → `403`.
- `ALADDINO_HUMAN_NAME` : nom canonique inscrit dans `decided_by` (défaut `HUMAIN_VERIFIED`).
  Le champ `decided_by` du body est alors ignoré.
- Si `ALADDINO_HUMAN_TOKEN` est absent ou vide : comportement legacy inchangé
  (`decided_by` du body accepté, notice signalant l'absence d'authentification).

Réponse `/decide` : nouveau champ `identity_verified: bool`.

## Tests

`tests/test_dev015_approval_identity.py` — 5 tests :
1. env actif + pas de header → 403
2. env actif + mauvais token → 403
3. env actif + bon token → `decided_by` = `ALADDINO_HUMAN_NAME`, body ignoré, `identity_verified=True`
4. env absent → mode legacy (`decided_by` du body), `identity_verified=False`
5. env vide → traité comme absent (legacy)

## Limites

- Pas de rotation de token ni d'expiration.
- Le token est en clair côté serveur (variable d'environnement) — ok pour serveur local
  `127.0.0.1`, pas pour exposition réseau (hors périmètre actuel).
- Un token compromis peut approuver : mitigation future = liste d'approbateurs + signature.
