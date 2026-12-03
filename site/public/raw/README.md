# Raw run artifacts

The raw data behind the numbers on the site, copied unmodified from each
run directory except for one thing: container and gateway logs are
truncated to their last 400 lines, because a single run can write tens of
megabytes of log lines. Every truncation is recorded in that run's
`TRUNCATED.txt`. The summaries, `meta.json` files and stats are complete.

Each run directory is exactly the layout the harness produces:

```
<run>/report.md            the run's report (median + per repetition)
<run>/figures.json         the same numbers, machine-readable
<run>/rN/summary.json      k6's full summary + the scenario plan
<run>/rN/meta.json         image + digest, commit, host, limits, params
<run>/rN/stats.csv         per-container CPU/memory samples
<run>/rN/k6.log            the generator's output
<run>/rN/gateway.log       the target's own log (tail)
```

## Published runs

- `20261203T083021Z_01-chat-nonstream_einfachllm_small` — einfachllm, small profile, 3 repetitions, 2026-12-03
- `20261203T083953Z_01-chat-nonstream_litellm_small` — litellm, small profile, 3 repetitions, 2026-12-03
- `20261203T085308Z_01-chat-nonstream_bifrost_small` — bifrost, small profile, 3 repetitions, 2026-12-03
- `20261203T090327Z_01-chat-nonstream_kong_small` — kong, small profile, 3 repetitions, 2026-12-03
- `20261203T091222Z_01-chat-nonstream_new-api_small` — new-api, small profile, 3 repetitions, 2026-12-03
- `20261203T092058Z_01-chat-nonstream_portkey_small` — portkey, small profile, 3 repetitions, 2026-12-03
- `20261203T092942Z_08-messages-nonstream_einfachllm_small` — einfachllm, small profile, 3 repetitions, 2026-12-03
- `20261203T093924Z_08-messages-nonstream_litellm_small` — litellm, small profile, 3 repetitions, 2026-12-03
- `20261203T095246Z_08-messages-nonstream_bifrost_small` — bifrost, small profile, 3 repetitions, 2026-12-03
- `20261203T100306Z_08-messages-nonstream_kong_small` — kong, small profile, 3 repetitions, 2026-12-03
- `20261203T101200Z_08-messages-nonstream_new-api_small` — new-api, small profile, 3 repetitions, 2026-12-03
- `20261203T102036Z_08-messages-nonstream_portkey_small` — portkey, small profile, 3 repetitions, 2026-12-03
