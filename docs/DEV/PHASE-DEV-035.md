# PHASE-DEV-035 — Rafraichissement baseline + checklist roadmap

## Contenu

Mise a jour de `docs/00_BASELINE/` pour refleter l'etat apres DEV-017 -> DEV-034 :

- `ROADMAP_COVERAGE.md` (nouveau) : mapping § par § de la roadmap, checklist detaillee.
- `ACCEPTANCE_CRITERIA.md` : etat Phase 0 actualise (HEAD 9e34064, 404 tests).
- `REPOSITORY_AUDIT.md` : arborescence, modules, couverture mis a jour.
- `DATA_INVENTORY.md` : ajout board.db, go.db, nodes.db, audit.db, sandbox/.
- `THREAT_MODEL.md` : menaces couvertes / non couvertes actualisees.
- `DECISIONS.md` : D-14 a D-21 ajoutees.
- `OPEN_QUESTIONS.md` : statut de chaque question.

## Regles

- Aucun code modifie, aucun test ajoute.
- Toutes les cases cochees refletent un code + test effectivement presents sur `main`.

## Validation

- `python -m pytest -q tests` -> **404 passed** (inchange).
