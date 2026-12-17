# PHASE-DEV-023 — Moteurs quantitatifs (Phase 6 roadmap)

## Contenu

- `src/aladdino/engines/scoring.py` :
  - `score_trader` (§6.2) : edge/ROI/PnL/stabilite/qualite d'echantillon, seuil `MIN_OBSERVATIONS=10`, note explicite "hypothese, pas preuve".
  - `score_cluster` (§6.3) : densite/proximite temporelle/similarite positions/flux communs/PnL agrege/repetition. Retourne `INSUFFICIENT_DATA` si < 3 wallets.
  - `score_timing` (§6.4) : observe vs base_rate, proximite. Expose toujours `base_rate` dans les composants.
  - `score_risk` : concentration/liquidite/volatilite/correlation/drawdown (plus haut = plus risque).
- `src/aladdino/engines/portfolio.py` :
  - `historical_var_cvar` (VaR/CVaR historique, confiance configurable, retourne n_observations).
  - `max_drawdown`, `concentration` (top 5/10/20), `correlation_matrix`.
- `src/aladdino/engines/backtest.py` :
  - `walk_forward` : aucune donnee future (verifie par test), frais + slippage, Sharpe approx, winrate.
  - `buy_and_hold_baseline` : baseline naive pour comparaison.
- `tests/test_dev023_engines.py` : 29 tests.

## Regles

- Montants en `Decimal` (pas de float).
- Tout score expose `n_observations` et `status` (`OK`/`INSUFFICIENT_DATA`/`INVALID`).
- Aucune valeur n'est une preuve de fraude, d'initie ou une decision d'investissement.
- VaR/CVaR : methode historique uniquement (parametrique et Monte Carlo non implementes).
- Backtest walk-forward prouve par test qu'aucune donnee posterieure n'entre dans le signal.

## Limites

- Formules = hypotheses a calibrer. Pas de benchmark sur donnees reelles.
- VaR historique limitee aux distributions observees.
- Sharpe approx (moyenne/ecart-type par trade), pas de differenciation des periodes.
- Pas encore de stress tests parametres ni de scenarios multi-facteurs.

## Validation

- ``python -m pytest -q tests`` -> **250 passed**.
