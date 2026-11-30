"""Evidence for writing/finding-and-fixing-msprt-bug.md.

Reproduces, in the order the essay uses them:
  1. The Type-I test as it stood when the bug was caught (tests/test_toolkit.py at
     experiment-toolkit commit fde65dc^: seed 42, 200 null trajectories, up to 2,000 users
     per arm, a peek every 50 users, sigma estimated at each peek, tau = 0.1), run against
     the pre-fix formula and the shipped one. This is where the 17% comes from.
  2. A prior-only slip (tau^2 halved) in the reference harness below, to show that a
     mistake in the prior alone can't inflate Type-I error.
  3. Today's test (tests/test_toolkit.py::test_msprt_always_valid_type1_error since v0.3.0:
     same seed and peeks, 400 trajectories, sigma fixed at 1), pre-fix and shipped.
  4. The reference harness: seed 0, 2,000 null experiments, N(0, 1) outcomes, up to 5,000
     users per arm, a peek every 100 users, tau = 0.05. Fixed-horizon z-test (one look at
     5,000), naive z-test peeking every 100 users, shipped mSPRT, pre-fix mSPRT.

The shipped formula is experiment_toolkit.msprt_pvalue. The pre-fix formula is copied
verbatim from the repo's history in `msprt_pvalue_prefix`.

Run:
    pip install experiment-toolkit
    python writing/evidence/finding-and-fixing-msprt-bug.py
"""

import numpy as np
from experiment_toolkit import msprt_pvalue
from scipy.stats import norm

ALPHA = 0.05


def msprt_pvalue_prefix(delta_hat, sigma, n_per_arm, tau):
    """msprt_pvalue as it was before the fix, verbatim from
    `git show fde65dc^:src/experiment_toolkit/sequential.py` in experiment-toolkit
    (fix: https://github.com/wavde/experiment-toolkit/commit/fde65dc6eb59b53bb1a867f3f801c2ee344db2cb).
    The log term and the shrinkage are right; the exponent is twice what it should be."""
    sigma2 = sigma**2
    prior_scale = n_per_arm * tau**2 / 2
    shrinkage = prior_scale / (sigma2 + prior_scale)

    log_lambda = (
        0.5 * np.log(sigma2 / (sigma2 + prior_scale))
        + (n_per_arm * delta_hat**2) / (2 * sigma2) * shrinkage
    )
    # p = min(1, 1 / Lambda) => -log(p) = min(0, log(Lambda))
    p = float(min(1.0, np.exp(-log_lambda)))
    return p


def msprt_half_tau2(delta_hat, sigma, n_per_arm, tau):
    """The shipped formula with tau^2 replaced by tau^2 / 2: a slip in the prior only."""
    return msprt_pvalue(delta_hat, sigma, n_per_arm, tau / np.sqrt(2))


def z_test(delta_hat, sigma, n_per_arm, tau):
    return 2 * norm.sf(abs(delta_hat) / (sigma * np.sqrt(2 / n_per_arm)))


def type1(pvalue, seed, trials, n_max, step, tau, estimate_sigma=False, one_look=False):
    """Rejections and share of null trajectories whose p-value is ever below alpha."""
    rng = np.random.default_rng(seed)
    peeks = [n_max] if one_look else range(step, n_max + 1, step)
    rejections = 0
    for _ in range(trials):
        treatment = rng.normal(0, 1, size=n_max)
        control = rng.normal(0, 1, size=n_max)
        for n in peeks:
            delta = treatment[:n].mean() - control[:n].mean()
            sigma = np.std(np.concatenate([treatment[:n], control[:n]]), ddof=1) if estimate_sigma else 1.0
            if pvalue(delta, sigma, n, tau) < ALPHA:
                rejections += 1
                break
    return rejections, rejections / trials


def show(label, result, trials=None):
    k, rate = result
    print(f"  {label:<32} {rate:.2%}" + (f" ({k} of {trials})" if trials else ""))


def main():
    original_test = dict(seed=42, trials=200, n_max=2_000, step=50, tau=0.1, estimate_sigma=True)
    todays_test = dict(seed=42, trials=400, n_max=2_000, step=50, tau=0.1)
    harness = dict(seed=0, trials=2_000, n_max=5_000, step=100, tau=0.05)

    print("Original test (fde65dc^: seed 42, 200 trajectories, sigma estimated, tau = 0.1):")
    show("Pre-fix mSPRT", type1(msprt_pvalue_prefix, **original_test), 200)
    show("Shipped mSPRT", type1(msprt_pvalue, **original_test), 200)

    print("Prior-only slip in the reference harness:")
    show("tau^2 halved", type1(msprt_half_tau2, **harness))

    print("Today's test (seed 42, 400 trajectories, sigma = 1, tau = 0.1):")
    show("Pre-fix mSPRT", type1(msprt_pvalue_prefix, **todays_test), 400)
    show("Shipped mSPRT", type1(msprt_pvalue, **todays_test), 400)

    print("Reference harness (seed 0, 2,000 experiments, peeks every 100 to 5,000, tau = 0.05):")
    show("Fixed-horizon z-test", type1(z_test, **harness, one_look=True))
    show("Naive z-test, peeking", type1(z_test, **harness))
    show("Shipped mSPRT, peeking", type1(msprt_pvalue, **harness))
    show("Pre-fix mSPRT, peeking", type1(msprt_pvalue_prefix, **harness))


if __name__ == "__main__":
    main()
