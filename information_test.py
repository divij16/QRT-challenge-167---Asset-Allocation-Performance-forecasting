"""A reproducible, simulated experiment on information timing.

Each row is a different toy portfolio. The past consists of 20 observations.
The final stock move is independent of everything available on the prior day.
No competition inputs, security histories or fitted parameters are needed.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class AsOf:
    """The fields our forecaster can see before the last move."""
    returns: np.ndarray
    signed_flow: np.ndarray


@dataclass(frozen=True)
class After:
    """Additional fields reserved for retrospective analysis."""
    asset_history: np.ndarray
    asset_flow: np.ndarray
    realized_move: np.ndarray
    later_reading: np.ndarray


def normalize(raw):
    x = raw - raw.mean(axis=1, keepdims=True)
    return x / np.sum(abs(x), axis=1, keepdims=True)


def simulate(seed=167, rows=1200, stocks=24, sessions=20):
    """Returns and trading amounts are in standardized, arbitrary units.

    The portfolio is fixed during its first report. A later report can revalue
    the same date with different weights. The model never sees either weight.
    """
    if rows < 1 or sessions < 1 or stocks < 2:
        raise ValueError("Use positive rows and sessions, and at least two stocks")
    rng = np.random.default_rng(seed)
    raw = rng.normal(size=(rows, stocks))
    weight = normalize(raw)
    shape = (rows, sessions, stocks)
    history = rng.normal(size=shape)
    amounts = rng.lognormal(-0.35, 0.8, size=shape)  # nonnegative
    move = rng.normal(size=(rows, stocks))
    later = normalize(raw + 0.6*rng.normal(size=raw.shape))
    observed = lambda x: np.einsum("ijk,ik->ij", x, weight) + rng.normal(0, 0.065, (rows, sessions))
    at_close = AsOf(observed(history), observed(amounts))
    truth = np.sum(weight * move, axis=1)
    repeat = np.sum(later * move, axis=1)
    repeat[rng.uniform(size=rows) >= 0.58] = np.nan
    return at_close, After(history, amounts, move, repeat), truth


def forecast(at_close):
    """A previous-sign baseline. No return from the target session is an input."""
    return at_close.returns[:, -1].copy()


def infer_weights(at_close, after, flow=True, penalty=2.0):
    """Fit one ridge regression per example. Center stock inputs for neutrality."""
    if penalty <= 0:
        raise ValueError("A positive ridge penalty is required")
    x, y = after.asset_history, at_close.returns
    if flow:
        x = np.concatenate((x, after.asset_flow), axis=1)
        y = np.concatenate((y, at_close.signed_flow), axis=1)
    x = x - x.mean(axis=2, keepdims=True)
    xt = x.transpose(0, 2, 1)
    gram = xt @ x + penalty * np.eye(x.shape[-1])
    return np.linalg.solve(gram, xt @ y[..., None])[..., 0]


def reconstruct(at_close, after, flow=True, repeat=True):
    w = infer_weights(at_close, after, flow)
    value = np.sum(w * after.realized_move, axis=1)
    if repeat:
        second = after.later_reading
        value = np.where(np.isfinite(second), 0.7 * value + 0.3 * second, value)
    return value


def experiment(seed=167, rows=1200):
    before, after, truth = simulate(seed, rows)
    shuffled = np.random.default_rng(seed+1).permutation(after.realized_move)
    placebo = After(after.asset_history, after.asset_flow, shuffled, after.later_reading)
    trials = {
        "Forecast, previous sign": forecast(before),
        "Historical returns and realized move": reconstruct(before, after, False, False),
        "Add signed flow": reconstruct(before, after, True, False),
        "Add a later report where available": reconstruct(before, after),
        "Placebo, shuffled moves and no later report": reconstruct(before, placebo, True, False)
    }
    return {k: int(np.sum((v > 0) == (truth > 0))) for k, v in trials.items()}


def audit_switches(changed, net):
    """Recover corrections and mistakes from aggregate counts on binary labels."""
    if abs(net) > changed or (changed + net) % 2:
        raise ValueError("These counts cannot arise from flipping binary decisions")
    return (changed + net)//2, (changed - net)//2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=167)
    parser.add_argument("--rows", type=int, default=1200)
    args = parser.parse_args()
    print("Synthetic data only. These scores depend on the simulation assumptions.")
    for name, hits in experiment(args.seed, args.rows).items():
        print(f"{name:47} {hits:>5} / {args.rows}   {hits/args.rows:6.2%}")
