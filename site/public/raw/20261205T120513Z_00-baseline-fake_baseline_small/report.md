# 00-baseline-fake.js – baseline – profile small – 3 repetition(s)

Target: fake-llm direct baseline (no gateway). Gateway overhead from direct fake-llm baseline (no gateway).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.25 | 0.45 | 1.41 | 1.38 | – | – | –% | –% | – | – MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.25 | 0.45 | 1.39 | 1.35 | – | – | –% | –% | – | – MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.25 | 0.45 | 1.39 | 1.35 | – | – | –% | –% | – | – MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.25** | **0.45** | **1.39** | **1.35** | **–** | **–** | **–%** | **–%** | **–** | **– MiB** | 0 | |

- Footprint: cold start **2,757 ms**, idle gateway memory **– MiB**, stack image **– MiB**

