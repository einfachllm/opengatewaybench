# 01-chat-nonstream.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.43 | 4.09 | 11.9 | 11.8 | – | – | 30.0% | 38.7 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.41 | 3.72 | 11.4 | 11.4 | – | – | 29.4% | 39.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.41 | 3.68 | 11.5 | 11.5 | – | – | 29.9% | 39.4 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.41** | **3.72** | **11.5** | **11.5** | **–** | **–** | **29.9%** | **39.4 MiB** | 0 | |

