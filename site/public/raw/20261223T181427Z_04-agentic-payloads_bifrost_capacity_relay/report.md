# 04-agentic-payloads.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 884.7 | 834.1 | 5.72% | 2.28 | 1,064.0 | 1,447.4 | 1,447.3 | – | – | 144.4% | 144.4% | 6.12 | 4,473.9 MiB | 271,595 | n/a (ramp) |
| r2 | 875.8 | 826.2 | 5.66% | 2.17 | 1,082.7 | 1,442.4 | 1,442.3 | – | – | 141.2% | 141.2% | 6.20 | 4,671.5 MiB | 272,803 | n/a (ramp) |
| **median** | **880.2** | **830.2** | **5.69%** | **2.23** | **1,073.3** | **1,444.9** | **1,444.8** | **–** | **–** | **142.8%** | **142.8%** | **6.16** | **4,572.7 MiB** | 272,199 | |

- Footprint: cold start **7,306 ms**, idle gateway memory **216.2 MiB**, stack image **– MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.0 | 3.09 |
| 1000 rps | 1,000 | 1,000 | 3.11 |
| 2000 rps | 2,000 | 2,000.0 | 10.3 |
| 3500 rps | 3,500 | 1,874.6 | 1,692.0 |
| 5000 rps | 5,000 | 0.00 | – |
| 7500 rps | 7,500 | 0.00 | – |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 req/s**.

