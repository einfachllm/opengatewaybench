# 10-responses-nonstream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.88 | 2.69 | 4.59 | 4.52 | – | – | 27.2% | 53.9% | 3.71 | 40.6 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.87 | 2.72 | 4.85 | 4.73 | – | – | 27.3% | 53.2% | 3.76 | 43.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.87 | 2.67 | 4.57 | 4.50 | – | – | 27.3% | 53.6% | 3.73 | 41 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.87** | **2.69** | **4.59** | **4.52** | **–** | **–** | **27.3%** | **53.6%** | **3.73** | **41 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 1.61 ms**, **Δp99 3.12 ms**
- Footprint: cold start **1,338 ms**, idle gateway memory **60.5 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

