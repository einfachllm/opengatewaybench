# 04-agentic-payloads.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 15.7 | 0.00 | 100.00% | 75,134.2 | 75,135.6 | 75,136.4 | 136.3 | – | – | 3.95% | 3.95% | 3.98 | 224.9 MiB | 2,905 | miss |
| r2 | 15.7 | 0.00 | 100.00% | 75,134.2 | 75,135.3 | 75,136.2 | 138.4 | – | – | 3.91% | 3.91% | 4.01 | 224.4 MiB | 2,908 | miss |
| r3 | 15.7 | 0.00 | 100.00% | 75,134.2 | 75,135.4 | 75,136.6 | 136.5 | – | – | 4.19% | 4.19% | 3.75 | 222.4 MiB | 2,907 | miss |
| **median** | **15.7** | **0.00** | **100.00%** | **75,134.2** | **75,135.4** | **75,136.4** | **136.5** | **–** | **–** | **3.95%** | **3.95%** | **3.98** | **224.4 MiB** | 2,907 | |

- Footprint: cold start **2,472 ms**, idle gateway memory **111.6 MiB**, stack image **114 MiB**

