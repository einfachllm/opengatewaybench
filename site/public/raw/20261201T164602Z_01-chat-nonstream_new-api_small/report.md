# 01-chat-nonstream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.89 | 2.67 | 4.36 | 4.29 | – | – | 27.6% | 39.8 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.88 | 2.76 | 4.95 | 4.83 | – | – | 28.1% | 43.9 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.90 | 2.66 | 4.37 | 4.27 | – | – | 27.7% | 39.6 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.89** | **2.67** | **4.37** | **4.29** | **–** | **–** | **27.7%** | **39.8 MiB** | 0 | |

