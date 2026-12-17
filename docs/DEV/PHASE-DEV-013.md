# PHASE-DEV-013 — Annulation `urllib` non-pinned

## Problème

DEV-009 a rendu le chemin HTTP **pinned** annulable en vol (polling socket 200 ms).
Le fallback `urllib.request` (quand `pinned_ips` n'est pas fourni) restait sans
annulation en vol : `_NO_REDIRECT_OPENER.open(timeout=...)` bloquait jusqu'au timeout mural.

## Solution

Nouveau helper `_do_unpinned_request_polling` : `http.client` + polling socket +
`cancel_event` check, comme le chemin pinned. Branché uniquement quand
`cancel_event is not None` — le chemin `urllib` (sans event) reste inchangé.

## Comportement

| Cas | Chemin | Annulation en vol |
|---|---|---|
| `pinned_ips` fourni | `_do_pinned_request` | oui (DEV-009) |
| `cancel_event` + pas de pinned | `_do_unpinned_request_polling` (nouveau) | **oui** |
| pas de `cancel_event` | `urllib` + `_NoRedirectHandler` | non (inchangé) |

## Tests

`tests/test_dev013_unpinned_http_cancel.py` — 4 tests (mid-flight cancel, pre-set
cancel, nominal avec event, nominal sans event).

## Limites

- Précision ~200 ms (polling `_SOCKET_POLL_SECONDS`).
- HTTPS non-pinned passe par `http.client.HTTPSConnection` standard (SNI = host).
  Pas de pinning IP dans ce chemin (c'est le rôle de `pinned_ips`).
- Le chemin `urllib` sans `cancel_event` reste non annulable — c'est intentionnel
  (les adapters de production fournissent toujours `pinned_ips` + `cancel_event`).
