# 00-baseline-fake.js – baseline – profile capacity – 2 repetition(s)

Target: fake-llm direct baseline (no gateway). Gateway overhead from direct fake-llm baseline (no gateway).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.45 | 0.76 | 0.94 | 0.90 | – | – | –% | –% | – | – MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.33 | 0.53 | 0.67 | 0.62 | – | – | –% | –% | – | – MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.39** | **0.64** | **0.81** | **0.76** | **–** | **–** | **–%** | **–%** | **–** | **– MiB** | 0.00 | |

- Footprint: cold start **2,748 ms**, idle gateway memory **– MiB**, stack image **– MiB**

