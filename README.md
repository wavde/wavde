<a href="https://wavde.github.io"><img src="https://wavde.github.io/assets/headshot-round.png" alt="Tejas Wavde" width="120" align="right" /></a>

# Tejas wavde

Data scientist at Microsoft. I like to find out what actually moved the number: experiments and causal inference for AI features, paid media, and forecasts. Most projects check the method against a known answer and end with a decision rule.

> When someone shows you a number about an AI feature, ask two questions before acting on it: what was randomized, and who labeled the outcome?
>
> From [Which number supports which decision](writing/which-number-supports-which-decision.md)

**[wavde.github.io](https://wavde.github.io)** · [Writing](writing/README.md) · [PyPI](https://pypi.org/project/experiment-toolkit/) · [LinkedIn](https://www.linkedin.com/in/tejaswavde/)

## Selected work

- **[LLM-as-judge metrics in A/B tests](https://github.com/wavde/experiment-toolkit/blob/main/docs/llm_judge_results.md)**: a judge slightly kinder to treatment made a test with no real effect come out significant 99% of the time at 20,000 units per arm; 500 human labels per arm (PPI++) brought that to 3.6%.
- **[Offline LLM evals vs online A/B](https://github.com/wavde/experiment-toolkit/blob/main/docs/offline_online_results.md)**: a change that helped coding but hurt chat shipped in 100% of runs on a coding-heavy eval set, and in 0% once the eval was reweighted to live traffic.
- **[When the algorithm runs the campaign](https://github.com/wavde/paid-media-playbook/blob/main/case-studies/06-ai-mediated-measurement/results.md)**: the platform credited itself with 2.50x the conversions its ads caused, 3.43x as targeting sharpened; a ghost-ads holdout stayed unbiased.
- **[What stops an AI analyst giving wrong numbers?](https://github.com/wavde/product-analytics-deepdive/tree/main/case-studies/04-ai-analyst-reliability)**: written business definitions took the model from 13 to 40 of 40 correct answers.
- **[Did it replicate?](https://github.com/wavde/paid-media-playbook/blob/main/case-studies/08-hillstrom-email-uplift/results.md)**: on a second randomized dataset the top 20% by propensity held 25.9% of incremental visits, not the 72.2% seen on Criteo, so the targeting rule was revised.
- **[Daily demand forecasting](https://wavde.github.io/demand-forecasting.html)**: SARIMA reached MASE 0.741, 18.5% below a seasonal-naive baseline on a rolling-origin backtest; LightGBM didn't beat the classical models.

## Repositories

- [**experiment-toolkit**](https://github.com/wavde/experiment-toolkit): a small, typed, tested Python package on [PyPI](https://pypi.org/project/experiment-toolkit/) (0.3.1) for A/B tests, including tests scored by an LLM judge.
- [**causal-inference-playbook**](https://github.com/wavde/causal-inference-playbook): eight worked case studies, from CUPED and synthetic control to opt-in AI features, each with a memo.
- [**paid-media-playbook**](https://github.com/wavde/paid-media-playbook): eight case studies on paid-media measurement, with decision memos, plus a guide to choosing the method.
- [**demand-forecasting**](https://github.com/wavde/demand-forecasting): daily demand forecasting with an honest backtest, plus a pretrained-forecaster comparison.
- [**product-analytics-deepdive**](https://github.com/wavde/product-analytics-deepdive): SQL-first product analytics case studies and an AI-analyst reliability study.
- [**analytics-sandbox**](https://github.com/wavde/analytics-sandbox): 18 SQL problems with production framing.
- [**games**](https://github.com/wavde/games): 44 browser games in vanilla HTML, CSS and JavaScript. [Play →](https://wavde.github.io/games/)

## Writing

25 short essays on the methods behind the case studies. Start with these, then browse [all of them by theme](writing/README.md).

- [Which number supports which decision: measuring AI features](writing/which-number-supports-which-decision.md)
- [An offline eval win is evidence about the eval set](writing/offline-evals-vs-online-ab.md)
- [It didn't replicate: propensity vs uplift targeting on a second randomized dataset](writing/uplift-targeting-replication-hillstrom.md)

What's next is in the [contribution plan](contribution-plan.md).

---

<sub>Views are my own and don't represent Microsoft. Essays and profile content © 2026 Tejas Wavde. Please link back when quoting or referencing this work.</sub>
