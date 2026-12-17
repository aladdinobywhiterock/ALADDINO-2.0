# PHASE-DEV-018 — Domaine Board ALADDINO 2.0

## Contenu

- `src/aladdino/domain/board.py` : `Stance`, `Conviction`, `BoardStatus`, `EvidenceStatus`,
  `ChallengeSeverity`, `TestStatus`, `EvidenceCheckStatus`, `HumanDecisionStatus`,
  `MergeDeployStatus`, `ForecastIssue`, `Forecast`, `KeyClaim`, `CounterEvidence`,
  `InvalidationCondition`, `RiskFactor`, `DataSnapshotRef`, `ModelProvenance`,
  `ConflictOfInterest`, `Opinion`, `Challenge`, `FactCheck`, `RiskReview`,
  `PolicyViolation`, `DisagreementBreakdown`, `CalibrationRecord`, `Synthesis`.
- `src/aladdino/domain/disagreement.py` : `compute_disagreement_index`,
  `blocks_firm_conclusion`, constante `DISAGREEMENT_BLOCK_THRESHOLD = 0.60`.
- `src/aladdino/domain/calibration.py` : `brier_multiclass`, `log_loss_multiclass`,
  `aggregate_calibration`, `reliability_bins`.
- `tests/test_dev018_board_domain.py` : 17 tests.

## Regles respectees

- Statuts separes par domaine (roadmap §8.1).
- `Forecast` obligatoire pour toute stance != `INSUFFICIENT_DATA` ; interdit sur `INSUFFICIENT_DATA`.
- `INSUFFICIENT_DATA` n'est jamais assimile a `NEUTRAL` dans l'indice de desaccord.
- Seuil de desaccord `>= 0.60` bloque une conclusion ferme, sans effet sur les tests logiciels.

## Limites (lot A seulement)

- Pas encore d'agregation deterministe ni de stockage SQLite (lot B).
- Pas encore de Board aveugle ni d'API/UI (lot C).
- Formule de desaccord et seuil 0.60 restent des hypotheses a calibrer.