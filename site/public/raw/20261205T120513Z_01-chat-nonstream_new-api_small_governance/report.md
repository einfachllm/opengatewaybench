# 01-chat-nonstream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.91 | 2.77 | 4.84 | 4.71 | – | – | 27.9% | 54.3% | 3.68 | 40.3 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.84 | 2.73 | 4.76 | 4.66 | – | – | 28.0% | 54.0% | 3.70 | 42.5 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.89 | 2.83 | 4.91 | 4.84 | – | – | 28.5% | 54.7% | 3.66 | 41.6 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.89** | **2.77** | **4.84** | **4.71** | **–** | **–** | **28.0%** | **54.3%** | **3.68** | **41.6 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 1.64 ms**, **Δp99 3.45 ms**
- Footprint: cold start **1,324 ms**, idle gateway memory **60.8 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

