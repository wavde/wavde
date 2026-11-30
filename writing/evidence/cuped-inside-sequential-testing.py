"""Evidence for writing/cuped-inside-sequential-testing.md ("Rough magnitude").

Reproduces the stopping table and the numbers in the paragraph under it:
fixed-horizon n per arm with and without CUPED, the median stopping n of plain
mSPRT and of mSPRT on the CUPED-adjusted outcome, the quartiles of plain mSPRT's
stopping n, and the two ratios quoted (38% and 37%).

Setup: outcome Y = rho * X + sqrt(1 - rho^2) * noise with rho = 0.8, a true lift
of 0.05 SD, tau = 0.05 fixed in advance, theta estimated once on the first 500
users per arm and then frozen, a peek every 100 users per arm from 500 to 40,000,
alpha = 0.05, 2,000 replications, numpy.random.default_rng(0).

Run:
    pip install experiment-toolkit
    python writing/evidence/cuped-inside-sequential-testing.py
"""

import numpy as np
from experiment_toolkit import compute_theta, msprt_cuped_pvalue, sample_size_for_mde

SEED, REPS = 0, 2_000
RHO, LIFT, TAU, ALPHA = 0.8, 0.05, 0.05, 0.05
WARM_UP, STEP, N_MAX = 500, 100, 40_000


def stopping_n(y_t, y_c, x_t, x_c, theta):
    """First peek at which the always-valid p-value drops below alpha (inf if never)."""
    for n in range(WARM_UP, N_MAX + 1, STEP):
        p = msprt_cuped_pvalue(y_t=y_t, y_c=y_c, x_t=x_t, x_c=x_c,
                               n_per_arm=n, tau=TAU, theta=theta)
        if p < ALPHA:
            return n
    return np.inf


def main():
    rng = np.random.default_rng(SEED)
    plain, cuped = [], []
    for _ in range(REPS):
        x_t, x_c = rng.normal(size=N_MAX), rng.normal(size=N_MAX)
        y_t = RHO * x_t + np.sqrt(1 - RHO**2) * rng.normal(size=N_MAX) + LIFT
        y_c = RHO * x_c + np.sqrt(1 - RHO**2) * rng.normal(size=N_MAX)
        theta = compute_theta(y=np.concatenate([y_t[:WARM_UP], y_c[:WARM_UP]]),
                              x=np.concatenate([x_t[:WARM_UP], x_c[:WARM_UP]]))
        plain.append(stopping_n(y_t, y_c, x_t, x_c, theta=0.0))  # theta = 0 is plain mSPRT
        cuped.append(stopping_n(y_t, y_c, x_t, x_c, theta=theta))
    plain, cuped = np.array(plain), np.array(cuped)

    fixed = sample_size_for_mde(mde=LIFT, std_dev=1.0)
    fixed_cuped = sample_size_for_mde(mde=LIFT, std_dev=1.0, rho=RHO)
    print(f"Every replication stopped by {N_MAX:,}: {np.isfinite(plain).all() and np.isfinite(cuped).all()}")
    print(f"Fixed-horizon z-test:           {fixed:,}")
    print(f"Fixed-horizon z-test + CUPED:   {fixed_cuped:,}")
    print(f"mSPRT (plain), median stop:     {np.median(plain):,.0f}")
    print(f"mSPRT + CUPED, median stop:     {np.median(cuped):,.0f}")
    q25, q75 = np.percentile(plain, [25, 75])
    print(f"Plain mSPRT stop, 25th / 75th percentile: {q25:,.0f} / {q75:,.0f}")
    print(f"mSPRT + CUPED median / plain median:       {np.median(cuped) / np.median(plain):.0%}")
    print(f"mSPRT + CUPED median / fixed-horizon n:    {np.median(cuped) / fixed:.0%}")


if __name__ == "__main__":
    main()
