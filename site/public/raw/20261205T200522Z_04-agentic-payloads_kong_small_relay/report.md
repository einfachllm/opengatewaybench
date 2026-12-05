# 04-agentic-payloads.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 134.5 | 135.9 | 137.1 | 136.8 | – | – | 9.91% | 9.91% | 5.04 | 191.2 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 134.6 | 136.0 | 137.3 | 137.1 | – | – | 8.89% | 8.89% | 5.62 | 187.8 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 134.5 | 135.8 | 137.0 | 136.9 | – | – | 9.03% | 9.03% | 5.54 | 179.6 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **134.5** | **135.9** | **137.1** | **136.9** | **–** | **–** | **9.03%** | **9.03%** | **5.54** | **187.8 MiB** | 0 | |

- Footprint: cold start **2,506 ms**, idle gateway memory **111.9 MiB**, stack image **114 MiB**

