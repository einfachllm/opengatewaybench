# 00-baseline-fake.js – baseline – profile small – 3 repetition(s)

Target: fake-llm direct baseline (no gateway). Gateway overhead from direct fake-llm baseline (no gateway).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.27 | 0.50 | 1.96 | 1.93 | – | – | –% | –% | – | – MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.26 | 0.40 | 1.47 | 1.44 | – | – | –% | –% | – | – MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.25 | 0.42 | 1.23 | 1.19 | – | – | –% | –% | – | – MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.26** | **0.42** | **1.47** | **1.44** | **–** | **–** | **–%** | **–%** | **–** | **– MiB** | 0 | |

- Footprint: cold start **2,769 ms**, idle gateway memory **– MiB**, stack image **– MiB**

