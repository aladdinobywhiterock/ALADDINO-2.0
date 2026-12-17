# PHASE-DEV-026 — UI Board + GO

## Contenu

- `src/aladdino/ui/static/index.html` :
  - 2 nouveaux onglets dans `#nav-tabs` : `Board` (`data-screen="board"`) et `GO humain` (`data-screen="go"`).
  - 2 sections : `#screen-board` (inputs deliberation_id + analyst_id, boutons Voir / Vue aveugle / Fermer phase / Synthese Chair, `<pre id="board-output">`) et `#screen-go` (bouton Lister, `<pre id="go-output">`).
- `src/aladdino/ui/static/app.js` : IIFE auto-suffisante qui bind les boutons sur les endpoints HTTP existants (`GET /api/deliberations/<id>`, `GET /api/deliberations/<id>/for-analyst/<aid>`, `POST /api/deliberations/<id>/close`, `POST /api/deliberations/<id>/synthesize`, `GET /api/go`). N'utilise que les classes/ids deja en place, aucune regression sur les onglets existants.

## Regles

- Aucun changement de `styles.css` : reutilisation des classes `.screen`, `.pagehead`, `.card`, `.btn`, `.output`, `.row`.
- Le JavaScript existant n'est pas modifie ; on append un IIFE isole.
- Aucune nouvelle route serveur (reutilisation de DEV-020 et DEV-025).

## Limites

- Pas de creation de GO ni d'opinion depuis l'UI (POST uniquement cote API pour le moment).
- Affichage brut JSON dans les `<pre>` ; pas de rendu table.
- Pas de test automatise UI (smoke test manuel sur `http://127.0.0.1:8090/`).

## Validation

- ``python -m pytest -q tests`` -> **297 passed**.
- Sections HTML : 10 ouvertes / 10 fermees. Onglets : 9 (7 existants + 2 nouveaux).
