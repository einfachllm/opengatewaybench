# 08-messages-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, SQLite config store, virtual-key auth, request logging off. Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.91 | 1.43 | 2.90 | 2.85 | – | – | 14.0% | 265.2 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.90 | 1.43 | 2.83 | 2.78 | – | – | 14.1% | 277.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.91 | 1.42 | 2.79 | 2.75 | – | – | 13.9% | 280.3 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.91** | **1.43** | **2.83** | **2.78** | **–** | **–** | **14.0%** | **277.4 MiB** | 0 | |

