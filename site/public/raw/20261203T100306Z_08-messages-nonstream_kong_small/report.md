# 08-messages-nonstream.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.72 | 1.10 | 2.09 | 2.03 | – | – | 10.1% | 177.7 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.73 | 1.15 | 2.18 | 2.16 | – | – | 9.09% | 178.2 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.70 | 1.13 | 2.09 | 2.04 | – | – | 9.96% | 178.6 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.72** | **1.13** | **2.09** | **2.04** | **–** | **–** | **9.96%** | **178.2 MiB** | 0 | |

