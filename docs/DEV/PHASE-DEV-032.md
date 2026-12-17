# PHASE-DEV-032 — UI Noeuds + X-Node-Token

## Contenu

- `src/aladdino/ui/static/index.html` :
  - Onglet `Noeuds` (`data-screen="nodes"`).
  - Section `#screen-nodes` : formulaire d'enregistrement (node_id, roles), bouton Lister, champ `#node-token` (token courant, persiste en `localStorage` sous `aladdino_node_token`), bouton Effacer, `<pre id="nodes-output">`.
- `src/aladdino/ui/static/app.js` :
  - IIFE auto-suffisante.
  - **Patch global `window.fetch`** : ajoute automatiquement le header `X-Node-Token` sur toutes les requetes si un token est present dans `#node-token` ou `localStorage`. Ainsi les formulaires Board/GO existants (DEV-026/027) beneficient du mode STRICT sans modification.
  - Restauration du token depuis `localStorage` au chargement.
  - Auto-fill du champ `#node-token` apres un enregistrement reussi (token affiche une seule fois par l'API).

## Regles

- Le token n'est jamais logge dans la console.
- `localStorage` = stockage navigateur local, effacable via le bouton `Effacer`.
- Le patch `window.fetch` est idempotent (`__aladdinoTokenPatched`).
- Les autres IIFE (DEV-026, DEV-027) continuent de fonctionner sans modification.

## Limites

- Pas de test automatise UI (smoke test manuel sur `http://127.0.0.1:8090/`).
- `localStorage` = partage entre onglets du meme navigateur ; pas de scoping par noeud.
- Pas d'indicateur visuel "token actif" ni de gestion multi-tokens.
- Pas d'UI pour revoquer un noeud (l'endpoint `/api/nodes/<id>/revoke` existe, pas le bouton).

## Validation

- ``python -m pytest -q tests`` -> **372 passed** (inchange).
- Sections HTML : 11 ouvertes / 11 fermees.
- Onglets : 10 (9 existants + Noeuds).
