# 01-chat-nonstream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.89 | 2.75 | 4.96 | 4.87 | – | – | 27.6% | 54.4% | 3.67 | 43.0 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.90 | 2.72 | 4.71 | 4.64 | – | – | 28.0% | 54.7% | 3.66 | 40.0 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.88 | 2.72 | 4.69 | 4.59 | – | – | 28.0% | 54.2% | 3.69 | 40.0 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.89** | **2.72** | **4.71** | **4.64** | **–** | **–** | **28.0%** | **54.4%** | **3.67** | **40.0 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 1.62 ms**, **Δp99 3.24 ms**
- Footprint: cold start **1,317 ms**, idle gateway memory **60.8 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

