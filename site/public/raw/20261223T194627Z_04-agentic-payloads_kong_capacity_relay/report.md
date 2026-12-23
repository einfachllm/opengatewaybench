# 04-agentic-payloads.js – kong – profile capacity – 2 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:f39e2df1b00f…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 2,304.5 | 2,304.5 | 0.00% | 6.86 | 618.9 | 638.6 | 638.5 | – | – | 152.2% | 152.2% | 15.14 | 736 MiB | 643 | n/a (ramp) |
| r2 | 2,296.0 | 2,296.0 | 0.00% | 7.74 | 608.0 | 631.9 | 631.8 | – | – | 152.8% | 152.8% | 15.02 | 738.6 MiB | 1,181 | n/a (ramp) |
| **median** | **2,300.3** | **2,300.3** | **0.00%** | **7.30** | **613.4** | **635.2** | **635.1** | **–** | **–** | **152.5%** | **152.5%** | **15.08** | **737.3 MiB** | 912 | |

- Footprint: cold start **1,590 ms**, idle gateway memory **308.6 MiB**, stack image **114 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 3.66 |
| 1000 rps | 1,000 | 1,000.0 | 28.9 |
| 2000 rps | 2,000 | 1,999.9 | 595.0 |
| 3500 rps | 3,500 | 3,497.5 | 644.6 |
| 5000 rps | 5,000 | 4,961.0 | 636.8 |

Highest level meeting the SLO per repetition: 1,000, 1,000; median **1,000 req/s**.

