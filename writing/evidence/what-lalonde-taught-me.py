"""Evidence for writing/what-lalonde-taught-me.md.

Reproduces, in the order the essay uses them:
  1. The table: naive, PSM, IPW and AIPW estimates of the ATT on NSW-treated + CPS controls,
     and the experimental benchmark, from the case study's own loaders and estimators.
  2. Bootstrap SDs of IPW, AIPW and PSM: 200 resamples of the treated and the control
     units, each within its own group, numpy.random.default_rng(0).
  3. The ATT weights e / (1 - e) on CPS controls: the largest control propensity and
     weight, and the share of total control weight held by the top 1% of controls.
  4. Overlap: the share of CPS controls with an estimated propensity below 0.01, the
     control and treated median propensities, and how many controls the 1st to 99th
     percentile trimming rule keeps.

Everything comes from causal-inference-playbook's case-studies/04-propensity-score:
lalonde/run_lalonde.py (data loaders; it downloads three small Dehejia-Wahba files on the
first run and caches them in that checkout's gitignored lalonde/data/) and src/psm.py.

Run (needs numpy, pandas and scikit-learn, as the playbook does):
    git clone https://github.com/wavde/causal-inference-playbook ../causal-inference-playbook
    python writing/evidence/what-lalonde-taught-me.py
Set CAUSAL_PLAYBOOK to use a checkout somewhere else.
"""

import importlib.util
import os
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
PLAYBOOK = Path(os.environ.get("CAUSAL_PLAYBOOK", REPO_ROOT.parent / "causal-inference-playbook"))
CASE = PLAYBOOK / "case-studies" / "04-propensity-score"


def load_run_lalonde():
    """Import the real lalonde/run_lalonde.py (it puts the case's src/ on sys.path)."""
    spec = importlib.util.spec_from_file_location("run_lalonde", CASE / "lalonde" / "run_lalonde.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    rl = load_run_lalonde()
    from psm import aipw_att, estimate_propensity, ipw_att, psm_att

    treated, nsw_control, cps = rl.load_panels()
    X, T, Y = rl.build_observational_panel(treated, cps)
    print(f"Panel: {T.sum()} treated, {(1 - T).sum():,} CPS controls")
    naive = Y[T == 1].mean() - Y[T == 0].mean()
    print(f"Naive mean difference: {'-' if naive < 0 else ''}${abs(naive):,.0f}")
    print(f"PSM (1:1, caliper):    ${psm_att(X, T, Y).att:,.0f}")
    print(f"IPW (ATT odds):        ${ipw_att(X, T, Y):,.0f}")
    print(f"AIPW:                  ${aipw_att(X, T, Y):,.0f}")
    print(f"Experimental benchmark ${rl.experimental_benchmark(treated, nsw_control):,.0f}")

    rng = np.random.default_rng(0)
    t_idx, c_idx = np.where(T == 1)[0], np.where(T == 0)[0]
    draws = []
    for _ in range(200):
        i = np.concatenate([rng.choice(t_idx, len(t_idx)), rng.choice(c_idx, len(c_idx))])
        draws.append((ipw_att(X[i], T[i], Y[i]), aipw_att(X[i], T[i], Y[i]),
                      psm_att(X[i], T[i], Y[i], n_bootstrap=2).att))
    sd_ipw, sd_aipw, sd_psm = np.std(draws, axis=0, ddof=1)
    print(f"Bootstrap SD: IPW ${sd_ipw:,.0f}, AIPW ${sd_aipw:,.0f}, PSM ${sd_psm:,.0f}")

    e = estimate_propensity(X, T)
    e_c, e_t = e[T == 0], e[T == 1]
    w = np.sort(e_c / (1 - e_c))[::-1]
    top = round(len(e_c) / 100)
    print(f"Largest control propensity {e_c.max():.2f}, largest control weight {w[0]:.2f}")
    print(f"Top 1% of controls ({top} of {len(e_c):,}) hold {w[:top].sum() / w.sum():.0%} of control weight")

    print(f"Controls with propensity below 0.01: {(e_c < 0.01).mean():.0%}")
    print(f"Median propensity: controls {np.median(e_c):.4f}, treated {np.median(e_t):.2f}")
    lo, hi = np.percentile(e_t, [1, 99])
    kept = int(((e_c >= lo) & (e_c <= hi)).sum())
    print(f"Trimming to the treated 1st-99th percentile keeps {kept:,} of {len(e_c):,} controls "
          f"(drops {1 - kept / len(e_c):.0%})")


if __name__ == "__main__":
    main()
