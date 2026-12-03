# 08-messages-nonstream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.91 | 2.85 | 4.67 | 4.58 | – | – | 27.1% | 39.8 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.92 | 2.89 | 4.98 | 4.87 | – | – | 27.8% | 43.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.93 | 2.91 | 4.97 | 4.88 | – | – | 27.4% | 41.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.92** | **2.89** | **4.97** | **4.87** | **–** | **–** | **27.4%** | **41.5 MiB** | 0 | |

