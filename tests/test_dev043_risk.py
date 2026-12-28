"""DEV-043 — VaR parametrique, VaR Monte Carlo et stress tests (roadmap §6.5)."""
from decimal import Decimal

import pytest

from aladdino.engines.portfolio import (
    historical_var_cvar,
    monte_carlo_var_cvar,
    parametric_var_cvar,
    stress_test,
)

RETURNS = [Decimal("-0.10"), Decimal("-0.05"), Decimal("0.02"),
           Decimal("0.03"), Decimal("0.01")]


def test_parametric_var_cvar_basic():
    r = parametric_var_cvar(RETURNS, confidence=Decimal("0.95"))
    assert r.n_observations == 5
    assert r.var > 0
    assert r.cvar >= r.var


def test_parametric_empty_and_invalid():
    r = parametric_var_cvar([], confidence=Decimal("0.99"))
    assert r.var == 0 and r.cvar == 0 and r.n_observations == 0
    with pytest.raises(ValueError):
        parametric_var_cvar(RETURNS, confidence=Decimal("1.0"))


def test_monte_carlo_var_cvar_deterministic():
    a = monte_carlo_var_cvar(RETURNS, simulations=200, seed=42)
    b = monte_carlo_var_cvar(RETURNS, simulations=200, seed=42)
    assert a == b
    assert a.n_observations == 200
    assert a.var > 0
    assert a.cvar >= a.var


def test_monte_carlo_empty_invalid_and_zero_variance():
    assert monte_carlo_var_cvar([], simulations=10).n_observations == 0
    with pytest.raises(ValueError):
        monte_carlo_var_cvar(RETURNS, simulations=0)
    flat = monte_carlo_var_cvar([Decimal("0.01")] * 5, simulations=50, seed=1)
    assert flat.var == 0 and flat.cvar == 0


def test_stress_test_scenarios():
    shocks = {"crash": Decimal("-0.20"), "rally": Decimal("0.05")}
    out = stress_test(RETURNS, shocks, confidence=Decimal("0.95"))
    assert set(out) == {"crash", "rally"}
    assert out["crash"].var > historical_var_cvar(RETURNS).var
    assert out["crash"].n_observations == len(RETURNS)
    assert all(result.var >= 0 for result in out.values())


def test_stress_test_empty_returns_or_invalid_confidence():
    empty = stress_test([], {"crash": Decimal("-0.1")})
    assert empty["crash"].var == 0 and empty["crash"].n_observations == 0
    with pytest.raises(ValueError):
        stress_test(RETURNS, {"x": Decimal("-0.1")}, confidence=Decimal("0"))
