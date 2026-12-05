# 02-chat-stream.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 26.7 | 35.8 | 46.6 | 46.6 | – | – | 39.0% | 39.0% | 5.13 | 43.8 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 26.7 | 36.0 | 46.5 | 46.4 | – | – | 38.5% | 38.5% | 5.20 | 43.9 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 26.7 | 36.1 | 47.1 | 47.0 | – | – | 39.9% | 39.9% | 5.01 | 44.4 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **26.7** | **36.0** | **46.6** | **46.6** | **–** | **–** | **39.0%** | **39.0%** | **5.13** | **43.9 MiB** | 0 | |

- SSE streaming: **TTFT p50 26.6 ms / p99 46.6 ms**, **TPOT p50 0.00 ms / p99 0.01 ms**, clumped responses **0**
- Footprint: cold start **1,097 ms**, idle gateway memory **22.4 MiB**, stack image **60 MiB**

