# Finding (and fixing) a 17% Type-I error bug in an mSPRT implementation

_Drafted April 2026. Part of [experiment-toolkit](https://github.com/wavde/experiment-toolkit)._

## TL;DR

A first cut of an mSPRT (mixture Sequential Probability Ratio Test) always-valid p-value shipped in the package. It looked correct. Smoke tests passed. The formula matched my notes. Under the null, it still rejected far too often: the changelog recorded roughly **17% when the nominal alpha was 5%**, and rebuilding the slip today gives about 15 to 16%. The bug was a missing factor of two in the variance that scales the prior. This post walks through how the bug was caught and what changed to keep that class of error from shipping again.

## Why mSPRT

Classical A/B analysis assumes a single look at the end of the experiment. In practice, stakeholders peek at dashboards. Every unscheduled look is a multiple-testing opportunity that inflates Type-I error. mSPRT (Robbins, 1970; Johari, Pekelis, Walsh, 2017) provides a p-value that is valid at any stopping time, so peeking is safe.

The formula:

```
V = 2σ² / n
shrinkage = τ² / (V + τ²)
log Λ = 0.5 · log(V / (V + τ²)) + (δ̂² / 2V) · shrinkage
p = min(1, 1/Λ)
```

where `δ̂` is the observed effect, `σ` is the per-observation SD, `n` is per-arm sample size, and `τ` is the prior SD on the true effect.

## The bug

The draft itself isn't in the repo. The slip that fits the record, and the one I rebuilt here, is `V = σ²/n`, the variance of one arm's mean, instead of `V = 2σ²/n`, the variance of the difference between two arms. A small algebra slip. `V` sets how the prior is weighed against the data in every term, so the changelog files it as an off-by-2 in the prior scaling. A slip in `τ` alone couldn't do this: any fixed prior gives a valid test, and halving `τ²` makes this one more conservative (0.9% in the harness below). Three hand-picked unit tests did not catch it because the output was still a number in `[0, 1]` that moved in the expected direction as `n` grew.

## How it was caught

The test that caught it is a **Type-I error simulation** and now lives in CI:

1. Simulate many experiments under H0 (no true effect).
2. At each sample size along the trajectory, compute the mSPRT p-value.
3. For an always-valid test, the fraction of trajectories that *ever* dip below alpha should be at most alpha.

Against the original draft, the changelog recorded that fraction near **17% at alpha = 0.05**. With the rebuilt slip, `V = σ²/n`, the test below rejects in 15.75% of trajectories. The corrected implementation rejects in 0.75% (3 of 400), comfortably below alpha. Always-valid tests are conservative by construction; that gap is expected. [`evidence/finding-and-fixing-msprt-bug.py`](evidence/finding-and-fixing-msprt-bug.py) reproduces every rate in this post.

```python
# tests/test_toolkit.py
def test_msprt_always_valid_type1_error():
    """Under the null and peeking at every step, the always-valid p-value must
    control Type-I error at any stopping time. With a fixed (known) sigma the
    only randomness is the data, so the cumulative rejection rate should sit
    comfortably below alpha."""
    rng = np.random.default_rng(42)
    n_trials = 400
    sigma = 1.0  # known/fixed; the prior tau is fixed in advance too
    rejections = 0
    for _ in range(n_trials):
        max_n = 2000
        treatment = rng.normal(0, sigma, size=max_n)
        control = rng.normal(0, sigma, size=max_n)
        rejected = False
        for n in range(50, max_n + 1, 50):
            delta = treatment[:n].mean() - control[:n].mean()
            p = msprt_pvalue(delta, sigma, n, tau=0.1)
            if p < 0.05:
                rejected = True
                break
        if rejected:
            rejections += 1
    # Always-valid guarantee bounds this by alpha=0.05 at every stopping time;
    # allow a little Monte-Carlo slack over 400 trials.
    assert rejections / n_trials < 0.06
```

It now runs on every push.

## Lessons

1. **Known-answer tests catch typos. Property tests catch the bugs you're actually afraid of.** A "does the number look sensible?" test happily passed an implementation with a false-positive rate above 15%. A direct Type-I error simulation did not.
2. **For statistical code, write the test that would fail on the property you care about.** The worry here was losing the always-valid guarantee, so the test measures that property directly.
3. **Document the bug in the changelog.** See [`CHANGELOG.md`](https://github.com/wavde/experiment-toolkit/blob/main/CHANGELOG.md). Advertising a bug isn't fun, but anyone running an older tag needs to know which release actually ships the corrected formula.

## The cost of peeking, as a reference

A larger harness against H0: 2,000 null experiments (`numpy.random.default_rng(0)`), N(0, 1) outcomes, up to 5,000 users per arm, `tau = 0.05` for mSPRT, with one-look and naive-peeking variants:

| Test | Type-I error |
|---|---|
| Fixed-horizon z-test (one look at n=5000) | ~5% |
| Naive z-test, peeking every 100 users | ~32% |
| mSPRT, peeking every 100 users | ~1.4% |

Peeking at the naive test raises the false-positive rate more than sixfold. mSPRT holds the guarantee. In the same harness the draft's `V = σ²/n` slip rejects 15.45% of the time.

## Try it

```bash
pip install git+https://github.com/wavde/experiment-toolkit.git
experiment-toolkit sample-size --mde 0.02 --sd 1.0
```

Or read [the implementation](https://github.com/wavde/experiment-toolkit/blob/main/src/experiment_toolkit/sequential.py) and the [tests](https://github.com/wavde/experiment-toolkit/blob/main/tests/test_toolkit.py).

## References

- Robbins, H. (1970). *Statistical Methods Related to the Law of the Iterated Logarithm.*
- Johari, Pekelis, Walsh (2017). *Peeking at A/B Tests: Why it matters, and what to do about it.* (KDD)
- Howard, Ramdas, McAuliffe, Sekhon (2021). *Time-uniform, Nonparametric, Nonasymptotic Confidence Sequences.* (Annals of Statistics)
