# 04-agentic-payloads.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 705.1 | 662.0 | 6.11% | 2.21 | 562.0 | 1,027.0 | 1,026.9 | – | – | 113.7% | 127.8% | 5.52 | 3,800.1 MiB | 293,401 | n/a (ramp) |
| r2 | 709.0 | 664.8 | 6.23% | 2.21 | 596.6 | 980.5 | 980.4 | – | – | 112.2% | 127.5% | 5.56 | 3,586.0 MiB | 293,015 | n/a (ramp) |
| **median** | **707.0** | **663.4** | **6.17%** | **2.21** | **579.3** | **1,003.8** | **1,003.6** | **–** | **–** | **113.0%** | **127.6%** | **5.54** | **3,693.1 MiB** | 293,208 | |

- Footprint: cold start **15,562 ms**, idle gateway memory **206.2 MiB**, stack image **144 MiB**
- Usage accounting token loss vs fake-llm ground truth: **11.61%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 3.33 |
| 1000 rps | 1,000 | 1,000 | 3.28 |
| 2000 rps | 2,000 | 2,000.0 | 21.4 |
| 3500 rps | 3,500 | 518.7 | 1,530.0 |
| 5000 rps | 5,000 | 1.50 | 0 |
| 7500 rps | 7,500 | 0.00 | – |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 req/s**.

