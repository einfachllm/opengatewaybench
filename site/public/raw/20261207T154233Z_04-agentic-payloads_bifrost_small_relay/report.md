# 04-agentic-payloads.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.7 | 138.4 | 140.7 | 140.4 | – | – | 17.3% | 17.3% | 2.88 | 230.2 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.8 | 138.8 | 141.0 | 140.7 | – | – | 18.5% | 18.5% | 2.71 | 237.8 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.7 | 138.3 | 140.9 | 140.6 | – | – | 17.5% | 17.5% | 2.85 | 228.3 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.7** | **138.4** | **140.9** | **140.6** | **–** | **–** | **17.5%** | **17.5%** | **2.85** | **230.2 MiB** | 0 | |

- Footprint: cold start **14,004 ms**, idle gateway memory **228.2 MiB**, stack image **113 MiB**

