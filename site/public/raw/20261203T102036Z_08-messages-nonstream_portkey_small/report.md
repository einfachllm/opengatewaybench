# 08-messages-nonstream.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 1.41 | 3.85 | 11.6 | 11.6 | – | – | 29.3% | 39.5 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 1.41 | 3.97 | 11.7 | 11.7 | – | – | 30.3% | 39.7 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.42 | 4.20 | 12.0 | 11.9 | – | – | 30.6% | 39.5 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **1.41** | **3.97** | **11.7** | **11.7** | **–** | **–** | **30.3%** | **39.5 MiB** | 0 | |

