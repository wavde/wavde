# LaLonde, revisited: what a replication tells you about PSM, IPW, and AIPW

*Tags: causal inference, PSM, IPW, AIPW, NSW, replication*

The LaLonde (1986) / Dehejia-Wahba (1999) dataset is the standard lab rat of observational causal inference. It has a randomised benchmark: the National Supported Work (NSW) training program, where the true effect on 1978 earnings is roughly **+$1,794** (NSW-treated vs NSW-control). The game is to throw away the experimental control group, replace it with non-experimental controls from CPS or PSID, and ask whether modern observational methods recover the experimental number.

Running four estimators against the NSW-treated + CPS-control composite (185 treated, 15,992 CPS controls; `python lalonde/run_lalonde.py` in the case-study folder reproduces every number in this table):

| Estimator | Estimate | vs experimental ($1,794) |
|---|---|---|
| Naive mean difference | −$8,498 | Off by about $10,300, wrong sign |
| PSM (1:1 nearest neighbour, caliper 0.2 SD of the logit) | $1,714 | About $80 short |
| IPW (ATT odds weights, unnormalized) | $1,092 | About $700 short |
| AIPW (doubly robust) | $1,263 | About $530 short |

The first row is the reason the dataset exists. NSW participants were unemployed minorities with low prior earnings. CPS controls were the broader labour force. Ignoring selection and taking a raw mean difference concludes that a job-training program *destroyed* about $8,500 in annual earnings. A decision-maker reading only that number shuts the program down.

## Three things worth sitting with

### Selection bias is not a 10% correction

Reading "selection bias is a problem in observational studies" is cheap. Watching an estimator print `-8498` next to a ground truth of `+1794` is less cheap. This isn't a margin-of-error story; it is a sign flip with an order-of-magnitude gap. Any dashboard-driven "users who did Y saw +5% retention" claim, made without an experimental comparison, should be read in that light.

### One benchmark doesn't crown an estimator

I expected AIPW to land closest. It didn't. Matching did, about $80 below the benchmark. AIPW was about $530 short and IPW about $700 short. AIPW's outcome regression moved the IPW answer about $170 toward the truth, but not most of the way.

The ranking is mostly noise. I resampled the treated and the control units, each within its own group, 200 times (`numpy.random.default_rng(0)`) and re-ran `ipw_att`, `aipw_att` and `psm_att` from the case study's `psm.py` on each draw. The bootstrap SD was about $630 for IPW, about $630 for AIPW and about $1,020 for matching. All three estimates sit within about one SD of the benchmark, so this run can't say which estimator is best. [`evidence/what-lalonde-taught-me.py`](evidence/what-lalonde-taught-me.py) reproduces these SDs, the weights below and the overlap shares. It also didn't show AIPW as more stable than IPW: their spreads were the same.

The problem here isn't extreme weights. With ATT weights, a control gets weight e/(1 − e), and no CPS control has a propensity above 0.5, so no weight exceeds 0.92. The problem is concentration: 1% of the controls (160 of 15,992) carry 54% of the total control weight. The estimate rests on a small group of CPS workers who look like participants.

AIPW is still the estimator I'd default to. It is consistent if either the propensity model or the outcome model is correctly specified, and it is not meaningfully more complicated than IPW. But that is an argument from theory. This replication doesn't add evidence for it.

### Overlap is the whole game

Every estimator here only works where treated and control units overlap in propensity-score space. On LaLonde/CPS, the NSW-treated distribution is nearly disjoint from the CPS controls: 90% of CPS rows have an estimated propensity (`estimate_propensity` in `psm.py`) below 0.01 (median 0.0002), against a median of 0.26 for the treated. Without trimming to common support, the estimator is extrapolating a propensity model into regions the data does not cover.

A defensible rule is to drop control units below the 1st percentile and above the 99th percentile of the treated propensity distribution, then look at the share of controls dropped. On this data it drops 70% of the CPS controls (4,827 of 15,992 remain). For an effect on the treated that is acceptable: the dropped controls look like no participant. The warning sign is trimming that drops treated units, because then the population being estimated is no longer the one the memo claims.

## Operating rules

Three habits that survive this exercise:

1. **Benchmark when possible.** Any randomised variant, even a prior A/B test on the same population, is more useful than any sensitivity analysis. If the observational estimator cannot recover a known experimental answer on a relevant subpopulation, nothing else in the writeup matters.
2. **Plot propensity overlap before reporting an estimate.** If the treated and control histograms do not meaningfully overlap, no matching or weighting trick recovers a valid average treatment effect.
3. **Report more than one estimator, with its uncertainty.** Here three reasonable estimators spread over about $600, and each had a bootstrap SD of $630 or more. I'd lead with AIPW for its double robustness, and show matching and IPW next to it. If they disagree by more than their standard errors, the specification is the finding.

---

*Code: [causal-inference-playbook / case-studies / 04-propensity-score / lalonde](https://github.com/wavde/causal-inference-playbook/tree/main/case-studies/04-propensity-score/lalonde)*

*References:*
- *LaLonde, R. (1986). Evaluating the Econometric Evaluations of Training Programs with Experimental Data. AER.*
- *Dehejia, R. & Wahba, S. (1999). Causal Effects in Non-Experimental Studies: Reevaluating the Evaluation of Training Programs. JASA.*
