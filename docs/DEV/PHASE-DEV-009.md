# PHASE-DEV-009 — Annulation HTTP en vol

## Problème

PHASE-DEV-007/008 ont rendu `current_cancellation_event()` effectif côté registry et
isolation process.  Mais le transport HTTP (`pinned_ips` mode, `http_transport.py`)
utilisait `timeout_seconds` plein comme socket timeout : un `cancel_event.set()` pendant
un `recv()` bloquant n'interrompait rien avant expiration murale.

Sur Windows, `sock.shutdown(SHUT_RDWR)` depuis un autre thread ne débloque pas un
`recv()` — d'où le besoin d'une autre stratégie.

## Solution

1. **Timeout socket court en mode annulable** : quand `cancel_event` est fourni, le
   socket timeout est fixé à 200 ms (`_SOCKET_POLL_SECONDS`).
2. **Boucle de polling** autour de `conn.getresponse()` et de la lecture du corps :
   à chaque itération, vérifie `cancel_event.is_set()` puis le budget global
   (`deadline = time.monotonic() + timeout_seconds`).
3. **Fallback compatibilité** : `_read_response_body()` essaie `resp.read(65536)`,
   tombe sur `TypeError` pour les mocks qui n'acceptent pas de taille, et bascule
   sur `resp.read()`.
4. **Propagation** : `ollama_adapter.py` et `providers.py` passent désormais
   `cancel_event=cancel_event` aux appels `self._transport("POST", ...)` en mode pinned.

## Hors périmètre

- Branche `urllib.request` non pinned (fallback `_NO_REDIRECT_OPENER.open`) :
  pas de polling possible sans accès au socket.
- Pas de refactor des handlers `server.py` (closures) pour `isolation="process"`.

## Tests

`tests/test_dev009_http_cancellable.py` — 3 tests :
- `test_pinned_transport_cancelled_mid_flight` — serveur HTTP local qui dort 10 s,
  `cancel_event.set()` à 0.5 s → `AdapterCancelledError` en < 3 s.
- `test_pinned_transport_honors_pre_set_cancel` — event déjà set → refus immédiat.
- `test_pinned_transport_no_cancel_still_works` — sans event, comportement nominal
  inchangé.

## Limites résiduelles

- Précision de l'annulation : ~200 ms (dû au polling).
- Le thread serveur côté fournisseur n'est pas tué (connexion coupée, mais son
  handler continue jusqu'à sa propre fin).
- `urllib` fallback (non pinned) : pas d'annulation en vol.
