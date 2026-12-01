Data scientist at Microsoft. I like to find out what actually moved the number: experiments and causal inference for AI features, paid media, and forecasts. Most projects check the method against a known answer and end with a decision rule.

> When someone shows you a number about an AI feature, ask two questions before acting on it: what was randomized, and who labeled the outcome?
>
> From [Which number supports which decision](writing/which-number-supports-which-decision.md)

### Selected work

- **[LLM-as-judge metrics in A/B tests](https://github.com/wavde/experiment-toolkit/blob/main/docs/llm_judge_results.md)**: a judge slightly kinder to treatment made a test with no real effect come out significant 99% of the time at 20,000 units per arm; 500 human labels per arm (PPI++) brought that to 3.6%.
- **[Offline LLM evals vs online A/B](https://github.com/wavde/experiment-toolkit/blob/main/docs/offline_online_results.md)**: a change that helped coding but hurt chat shipped in 100% of runs on a coding-heavy eval set, and in 0% once the eval was reweighted to live traffic.
- **[When the algorithm runs the campaign](https://github.com/wavde/paid-media-playbook/blob/main/case-studies/06-ai-mediated-measurement/results.md)**: the platform credited itself with 2.50x the conversions its ads caused, 3.43x as targeting sharpened; a ghost-ads holdout stayed unbiased.
- **[What stops an AI analyst giving wrong numbers?](https://github.com/wavde/product-analytics-deepdive/tree/main/case-studies/04-ai-analyst-reliability)**: written business definitions took the model from 13 to 40 of 40 correct answers.

### Writing

25 short essays on the methods behind the case studies, [grouped by theme](writing/README.md). Good places to start: [measuring AI features](writing/which-number-supports-which-decision.md), [offline evals vs online A/B](writing/offline-evals-vs-online-ab.md), and [a targeting result that didn't replicate](writing/uplift-targeting-replication-hillstrom.md).

**[wavde.github.io](https://wavde.github.io)** · [experiment-toolkit on PyPI](https://pypi.org/project/experiment-toolkit/) (0.3.1) · [LinkedIn](https://www.linkedin.com/in/tejaswavde/) · [Games](https://wavde.github.io/games/)

<sub>Views are my own and don't represent Microsoft. Essays and profile content © 2026 Tejas Wavde. Please link back when quoting or referencing this work.</sub>
