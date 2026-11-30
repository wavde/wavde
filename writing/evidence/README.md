# Evidence scripts

Some essays quote numbers from a small simulation or diagnostic that isn't part of a case study. Each script here reproduces those numbers, with fixed seeds, and prints them in the order the essay uses them. Run them from the repo root.

- [`cuped-inside-sequential-testing.py`](cuped-inside-sequential-testing.py) backs [CUPED inside sequential testing](../cuped-inside-sequential-testing.md). `pip install experiment-toolkit`, then `python writing/evidence/cuped-inside-sequential-testing.py`. About 25 seconds.
- [`finding-and-fixing-msprt-bug.py`](finding-and-fixing-msprt-bug.py) backs [Finding (and fixing) a 17% Type-I error bug in an mSPRT implementation](../finding-and-fixing-msprt-bug.md). `pip install experiment-toolkit`, then `python writing/evidence/finding-and-fixing-msprt-bug.py`. About 15 seconds.
- [`twfe-lies-on-staggered-rollouts.py`](twfe-lies-on-staggered-rollouts.py) backs [When TWFE lies](../twfe-lies-on-staggered-rollouts.md). `pip install experiment-toolkit`, then `python writing/evidence/twfe-lies-on-staggered-rollouts.py`. About 15 seconds.
- [`what-lalonde-taught-me.py`](what-lalonde-taught-me.py) backs [LaLonde, revisited](../what-lalonde-taught-me.md). Needs a [causal-inference-playbook](https://github.com/wavde/causal-inference-playbook) checkout next to this repo (or set `CAUSAL_PLAYBOOK` to its path) and its requirements, then `python writing/evidence/what-lalonde-taught-me.py`. Downloads three small public files on the first run. About 20 seconds.
