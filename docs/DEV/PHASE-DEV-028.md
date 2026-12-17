# PHASE-DEV-028 — Phase 0 baseline

## Contenu

Dossier `docs/00_BASELINE/` : audit depot, threat model, inventaires, decisions, questions ouvertes.

- `ENVIRONMENT_INVENTORY.md` — poste, OS, Python, VCS, limites.
- `REPOSITORY_AUDIT.md` — etat du depot (HEAD 1aa258a, 297 tests).
- `WORKLOADS.json` — 5 workloads representatifs.
- `METRICS_BASELINE.csv` — 297 tests, ~5200 LOC src, ~25 endpoints.
- `THREAT_MODEL.md` — actifs, frontieres, adversaires, couvert/non couvert.
- `DATA_INVENTORY.md` — donnees locales + prevues.
- `NETWORK_MAP.md` — mono-poste loopback.
- `DECISIONS.md` — 13 decisions (D-01 a D-13).
- `OPEN_QUESTIONS.md` — 12 questions (Q-01 a Q-12).
- `ACCEPTANCE_CRITERIA.md` — criteres de sortie Phase 0.

## Regles

- Aucun changement de code, canonique, infrastructure ou modele.
- Valeurs datees 2026-12-17.
- Questions ouvertes non transformees en fait.

## Validation

- `python -m pytest -q tests` -> **297 passed**.
