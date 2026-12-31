"""Small, offline illustrations for the Cygnus case study. All examples are invented."""
from __future__ import annotations

import numpy as np


def portfolio_example():
    """Three assets, dollar-neutral weights, returns in basis points."""
    prior_returns = np.array([100.0, -100.0, -100.0])
    trading_value = np.array([100.0, 200.0, 400.0])
    realized = np.array([0.0, -100.0, 100.0])
    candidates = np.array([[0.5, -0.3, -0.2], [0.5, -0.1, -0.4]])
    # Only the sum, past return and raw signed trading value inform the fit.
    observations = np.vstack([np.ones(3), prior_returns, trading_value])
    inferred = np.linalg.solve(observations, [0.0, 100.0, -90.0])
    return {
        "previous_bp": candidates @ prior_returns,
        "signed_value": candidates @ trading_value,
        "realized_bp": candidates @ realized,
        "inferred": inferred,
        "estimate_bp": float(inferred @ realized),
    }


def paired_update(now, later_prediction, later_observed, covariance, variance):
    """One conditional-mean update with the gain restricted to [0, 1] for this demo."""
    if later_observed is None:
        return now
    if variance <= 0:
        raise ValueError("The variance of the later reading must be positive")
    beta = np.clip(covariance / variance, 0.0, 1.0)
    return float(now + beta * (later_observed - later_prediction))


def daily_residuals(returns, rank=2, half_life=5.0):
    """Compact Lyra example. Use smoothed directions and estimate daily responses.

    The real calculation also weights stocks, blends covariances and softens the
    rank cutoff. Here the input is a complete, equally weighted synthetic panel.
    """
    raw = np.asarray(returns, dtype=float)
    if raw.ndim != 2 or not 0 < rank < min(raw.shape) or half_life <= 0:
        raise ValueError("Check the matrix dimensions, rank and half-life")
    daily = raw - raw.mean(axis=0)
    smooth = np.empty_like(daily)
    decay = 0.5 ** (1.0 / half_life)
    running, total = np.zeros(daily.shape[1]), 0.0
    for i, row in enumerate(daily):
        running = decay * running + row
        total = decay * total + 1.0
        smooth[i] = running / total
    directions = np.linalg.eigh(smooth.T @ smooth)[1][:, -rank:]
    factors = daily @ directions
    response = np.linalg.lstsq(factors, daily, rcond=None)[0]
    return daily - factors @ response, factors


def cygnus_margin(parent, direct, covariance, timing, membership, weekly=True):
    """Apply the arithmetic of the final update to margins in common units.

    The three nested estimates are changes from the same reference.
    The membership effect is a separate change. All inputs here are invented.
    """
    if not weekly:
        return parent + 0.62 * membership
    update = 0.12 * direct + 0.33 * covariance + 0.55 * timing
    return parent + 0.80 * (update + 0.67 * membership)


def synthetic_history(seed=167, dates=240, portfolios=36):
    """Simulate correlated portfolios and two alternative reconstructions.

    In this deliberately simple world, a second measurement helps paired
    rows and a stock estimate helps single rows. We can learn that pattern.
    """
    rng = np.random.default_rng(seed)
    day = np.repeat(np.arange(dates), portfolios)
    pair = rng.random(len(day)) < 0.57
    common = rng.normal(size=dates)[day]
    actual = 0.35 * common + rng.normal(size=len(day))
    base = actual + 0.65 * rng.normal(size=len(day))
    stock = actual + np.where(pair, 1.0, 0.36) * rng.normal(size=len(day))
    second = actual + 0.3 * rng.normal(size=len(day))
    changes = np.column_stack([stock - base, np.where(pair, second - base, 0.0)])
    design = np.column_stack([changes, pair * changes[:, 0]])
    return day, actual, base, design


def fit_correction(x, residual, penalty):
    """Ridge regression for a change to a saved margin. No intercept."""
    return np.linalg.solve(x.T @ x + penalty * np.eye(x.shape[1]), x.T @ residual)


def comparison(truth, before, after):
    old = (before > 0) == (truth > 0)
    new = (after > 0) == (truth > 0)
    return {
        "rows": len(truth), "before": int(old.sum()), "after": int(new.sum()),
        "fixed": int((~old & new).sum()), "broken": int((old & ~new).sum()),
    }


def search_demo(seed=167):
    """Learn a reliability correction and select its penalty on separate dates.

    This is an educational simplification of a larger learning system. No
    leaderboard feedback, market files or official observations are consumed.
    """
    day, y, base, x = synthetic_history(seed)
    fit, tune, audit = day < 140, (day >= 140) & (day < 190), day >= 190
    candidates = []
    for penalty in (0.1, 10.0, 100.0, 1000.0):
        coef = fit_correction(x[fit], y[fit] - base[fit], penalty)
        predicted = base[tune] + x[tune] @ coef
        error = float(np.mean((y[tune] - predicted) ** 2))
        candidates.append((error, penalty, coef))
    _, chosen, weights = min(candidates, key=lambda row: row[0])
    prediction = base[audit] + x[audit] @ weights
    report = comparison(y[audit], base[audit], prediction)
    return {"penalty": chosen, "weights": weights, **report}


if __name__ == "__main__":
    print("Simulated examples only. All numbers below use invented data.")
    for name, value in portfolio_example().items():
        print(name, np.round(value, 4))
    print("Revised estimate in bp", paired_update(10, 26, 6, 65, 100))
    print("Updated weekly margin", round(cygnus_margin(-0.04, 0.02, 0.04, 0.08, 0.01), 5))
    result = search_demo()
    print("Simulated audit", result)
