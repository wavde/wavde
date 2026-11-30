"""Evidence for writing/twfe-lies-on-staggered-rollouts.md.

Reproduces, in the order the essay uses them:
  1. Static effects: the mean TWFE and CS estimates over seeds 0 to 199, and the
     equal-weighted truth over (cohort, period) cells (2.47).
  2. Effects growing 0.5 per period since treatment: the cell-weighted truth (4.98),
     each cohort's average effect (4.25, 5.25, 6.25) and the mean TWFE and CS estimates.
  3. The snippet's printed result, cs_staggered_att on simulate_staggered_panel(seed=42)
     with 500 bootstrap draws.

Panels come from experiment_toolkit.simulate_staggered_panel with its defaults: cohorts
of 15 units treated at periods 6, 10 and 14 with effects 1, 3 and 5, 20 never-treated
units, 20 periods. CS is experiment_toolkit.cs_staggered_att (its point estimate doesn't
depend on the bootstrap, so the 200-seed loop uses 20 draws to save time). TWFE is the
regression y ~ unit_fe + period_fe + treated_post fitted by OLS; on a balanced panel that
is the two-way within estimator in `twfe`.

Run:
    pip install experiment-toolkit
    python writing/evidence/twfe-lies-on-staggered-rollouts.py
"""

import numpy as np
from experiment_toolkit import cs_staggered_att, simulate_staggered_panel

COHORT_EFFECTS = {6: 1.0, 10: 3.0, 14: 5.0}
N_PERIODS, SEEDS = 20, range(200)


def twfe(panel):
    """treated_post coefficient from y on unit and period fixed effects (balanced panel)."""
    units, periods = np.unique(panel["unit"]), np.unique(panel["period"])
    shape = (len(units), len(periods))
    order = np.lexsort((panel["period"], panel["unit"]))
    y = panel["y"][order].reshape(shape)
    cohort = panel["cohort"][order].reshape(shape)
    d = ((cohort > 0) & (panel["period"][order].reshape(shape) >= cohort)).astype(float)

    def within(a):
        return a - a.mean(axis=1, keepdims=True) - a.mean(axis=0, keepdims=True) + a.mean()

    return float((within(d) * within(y)).sum() / (within(d) ** 2).sum())


def truths(slope):
    """Equal-weighted truth over (cohort, period) cells, and each cohort's average effect."""
    cells = {g: [e + slope * (t - g) for t in range(g, N_PERIODS)] for g, e in COHORT_EFFECTS.items()}
    every_cell = [v for c in cells.values() for v in c]
    return np.mean(every_cell), {g: np.mean(c) for g, c in cells.items()}


def main():
    for slope, label in [(0.0, "Static effects"), (0.5, "Effects growing 0.5 per period")]:
        tw, cs = [], []
        for seed in SEEDS:
            p = simulate_staggered_panel(seed=seed, dynamic_slope=slope)
            tw.append(twfe(p))
            cs.append(cs_staggered_att(unit=p["unit"], period=p["period"], y=p["y"],
                                       cohort=p["cohort"], n_bootstrap=20).overall_att)
        cell_truth, cohort_means = truths(slope)
        print(f"{label} (mean over seeds 0 to 199):")
        print(f"  cell-weighted truth {cell_truth:.2f}; cohort averages "
              + ", ".join(f"{v:.2f}" for v in cohort_means.values()))
        print(f"  TWFE {np.mean(tw):.2f}; CS {np.mean(cs):.2f}")

    panel = simulate_staggered_panel(seed=42)
    res = cs_staggered_att(unit=panel["unit"], period=panel["period"],
                           y=panel["y"], cohort=panel["cohort"], n_bootstrap=500)
    print("Snippet (seed 42, 500 bootstrap draws):")
    print(" ", res)


if __name__ == "__main__":
    main()
