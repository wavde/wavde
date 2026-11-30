"""Evidence for writing/finding-and-fixing-msprt-bug.md.

Reproduces, in the order the essay uses them:
  1. The repo's Type-I test (tests/test_toolkit.py::test_msprt_always_valid_type1_error:
     seed 42, 400 null trajectories, up to 2,000 users per arm, a peek every 50 users,
     tau = 0.1) run against the shipped formula and against the rebuilt slip
     V = sigma^2 / n (instead of 2 sigma^2 / n).
  2. The larger reference harness: seed 0, 2,000 null experiments, N(0, 1) outcomes,
     up to 5,000 users per arm, a peek every 100 users, tau = 0.05. Rates for the
     fixed-horizon z-test (one look at 5,000), the naive z-test peeking every 100 users,
     the shipped mSPRT, the V = sigma^2 / n slip, and halving tau^2 (a prior-only slip).

The shipped formula is experiment_toolkit.msprt_pvalue. The slips are the same formula
with one term changed, written out in `msprt_variant`.

Run:
    pip install experiment-toolkit
    python writing/evidence/finding-and-fixing-msprt-bug.py
"""

import numpy as np
from experiment_toolkit import msprt_pvalue
from scipy.stats import norm

ALPHA = 0.05


def msprt_variant(delta_hat, sigma, n, tau, slip):
    """msprt_pvalue's formula with one slip: 'v_one_arm' uses V = sigma^2/n, 'half_tau2' uses tau^2/2."""
    v = (1 if slip == "v_one_arm" else 2) * sigma**2 / n
    t2 = tau**2 / 2 if slip == "half_tau2" else tau**2
    log_lambda = 0.5 * np.log(v / (v + t2)) + (delta_hat**2 / (2 * v)) * t2 / (v + t2)
    return min(1.0, float(np.exp(-log_lambda)))


def pvalue(test, delta_hat, n, tau):
    if test == "mSPRT":
        return msprt_pvalue(delta_hat, 1.0, n, tau=tau)
    if test in ("naive", "fixed"):
        return 2 * norm.sf(abs(delta_hat) / np.sqrt(2 / n))
    return msprt_variant(delta_hat, 1.0, n, tau, slip=test)


def type1(test, seed, trials, n_max, step, tau):
    """Share of null trajectories whose p-value is ever below alpha at the peeks."""
    rng = np.random.default_rng(seed)
    peeks = [n_max] if test == "fixed" else range(step, n_max + 1, step)
    rejections = 0
    for _ in range(trials):
        treatment = np.cumsum(rng.normal(0, 1, size=n_max))
        control = np.cumsum(rng.normal(0, 1, size=n_max))
        if any(pvalue(test, (treatment[n - 1] - control[n - 1]) / n, n, tau) < ALPHA for n in peeks):
            rejections += 1
    return rejections, rejections / trials


def main():
    repo_test = dict(seed=42, trials=400, n_max=2_000, step=50, tau=0.1)
    harness = dict(seed=0, trials=2_000, n_max=5_000, step=100, tau=0.05)

    print("The bug: a prior-only slip in the reference harness (below)")
    print(f"  {'Prior-only slip, tau^2/2':<30} {type1('half_tau2', **harness)[1]:.2%}")

    print("Repo test (seed 42, 400 trajectories, peeks every 50 to 2,000, tau = 0.1):")
    for test, label in [("v_one_arm", "Rebuilt slip, V = sigma^2/n"), ("mSPRT", "Shipped mSPRT")]:
        k, rate = type1(test, **repo_test)
        print(f"  {label:<30} {rate:.2%} ({k} of 400)")

    print("Reference harness (seed 0, 2,000 experiments, peeks every 100 to 5,000, tau = 0.05):")
    for test, label in [("fixed", "Fixed-horizon z-test"),
                        ("naive", "Naive z-test, peeking"),
                        ("mSPRT", "Shipped mSPRT, peeking"),
                        ("v_one_arm", "Rebuilt slip, V = sigma^2/n")]:
        print(f"  {label:<30} {type1(test, **harness)[1]:.2%}")


if __name__ == "__main__":
    main()
