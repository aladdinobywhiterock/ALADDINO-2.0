# PHASE-DEV-027 — Seed demo Board + formulaires UI

## Contenu

- `src/aladdino/api/server.py` :
  - `POST /api/demo/board/seed` : cree une deliberation `demo-board` (ou celle fournie) avec 3 opinions convergentes (LONG, P(YES)=0.70/0.72/0.68). Phase `COLLECTING` (aveugle).
- `src/aladdino/ui/static/index.html` :
  - Section Board : formulaire de creation d'opinion (analyst_id, stance, P(YES)), bouton "Charger demo Board".
  - Section GO : formulaire de creation (nonce, approver, parent_commit, files, repo/branch/action/scope).
- `src/aladdino/ui/static/app.js` : IIFE qui bind ces formulaires sur `POST /api/opinions`, `POST /api/demo/board/seed`, `POST /api/go`.

## Regles

- Un stance `INSUFFICIENT_DATA` n'envoie PAS de forecast (conforme au domaine).
- Le seed cree une deliberation en phase `COLLECTING` : les vues aveugles par analyste fonctionnent.
- Le GO cree depuis l'UI a une expiration d'1 heure.
- Aucune modification des onglets existants ni du comportement JS existant.

## Limites

- Pas de suppression/edition d'opinion ni de GO depuis l'UI.
- Affichage JSON brut dans `<pre>`.
- Seed demo idempotent mais reecrit les opinions a chaque appel (meme `opinion_id`).

## Validation

- ``python -m pytest -q tests`` -> **297 passed**.
- Sections HTML : 10 ouvertes / 10 fermees.
