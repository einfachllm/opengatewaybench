# 04-agentic-payloads.js – portkey – profile capacity – 2 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 725.7 | 711.4 | 1.97% | 1,008.1 | 1,457.0 | 6,726.9 | 6,726.8 | – | – | 116.4% | 116.4% | 6.23 | 827.4 MiB | 74,950 | n/a (ramp) |
| r2 | 711.1 | 696.6 | 2.04% | 1,031.9 | 1,639.6 | 5,457.4 | 5,457.2 | – | – | 112.6% | 112.6% | 6.31 | 886 MiB | 76,163 | n/a (ramp) |
| **median** | **718.4** | **704.0** | **2.00%** | **1,020.0** | **1,548.3** | **6,092.1** | **6,092.0** | **–** | **–** | **114.5%** | **114.5%** | **6.27** | **856.7 MiB** | 75,556.5 | |

- Footprint: cold start **936 ms**, idle gateway memory **23.9 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 6.27 |
| 1000 rps | 1,000 | 827.4 | 1,804.8 |
| 2000 rps | 2,000 | 823.8 | 5,370.7 |
| 3500 rps | 3,500 | 769.4 | 6,999.2 |

Highest level meeting the SLO per repetition: 500, 500; median **500 req/s**.

