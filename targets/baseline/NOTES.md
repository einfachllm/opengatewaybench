# Baseline

**What it is:** the deterministic `fake-llm` served directly on the gateway
port, with no gateway process in front. Scenario `00-baseline-fake` uses it to
measure the harness floor: Docker bridge and loopback, the k6 HTTP client, and
the fake upstream itself.

**Not a competitor:** the image is built from this checkout, so
`tools/publish.py` refuses it under METHODOLOGY.md rule 1 and it never enters a
gateway leaderboard.

**How to run:**

```bash
./run.sh run 00 -t baseline -p small --repeat 3
```

The result's p50/p99 is the floor to subtract from a gateway run when reading
*gateway* latency. Do not subtract it from throughput: the baseline also has no
auth, routing, usage accounting, or reverse proxy.
