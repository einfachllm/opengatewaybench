---
title: Raw data
---

<script setup>
import index from './public/data/index.json'

const cells = index.cells || []
// The raw tree is copied verbatim into public/, so it is served as static
// files rather than as site pages: link it with an explicit URL.
const baseUrl = import.meta.env.BASE_URL || '/'
const skipped = index.skipped || []
</script>

# Raw data

A result without its raw directory is not publishable. Every figure on this
site has a run directory next to it containing the k6 summary, the per-container
stats and the gateway's log — so a number can be checked instead of trusted.

## What is in a run directory

```
<run>/
  report.md              the run's own report (median + per-repetition table)
  figures.json           the same numbers, machine-readable
  r1/ r2/ r3/            one directory per repetition
    summary.json         k6's full summary + the scenario's resolved plan
    meta.json            target image + digest, harness commit, host,
                         profile values, limits as Docker applied them,
                         scenario overrides, k6 exit code
    stats.csv            per-container CPU and memory samples
    gateway.log          the target's own log for the run window (tail)
    k6.log               the generator's output
```

Container and gateway logs are truncated to their last 400 lines, because a
single run can write tens of megabytes of them; each run records exactly what
was trimmed in its `TRUNCATED.txt`. Summaries, `meta.json` and stats are
complete.

## Bundled datasets

<table>
  <thead>
    <tr>
      <th>Scenario</th>
      <th>Profile</th>
      <th>Gateways</th>
      <th>Runs</th>
      <th>JSON</th>
    </tr>
  </thead>
  <tbody>
    <tr v-for="c in cells" :key="c.path">
      <td class="ogb-mono">{{ c.scenario.replace('.js', '') }}</td>
      <td class="ogb-mono">{{ c.profile }}</td>
      <td>{{ c.targets.join(', ') }}</td>
      <td class="ogb-mono">{{ c.runs }}</td>
      <td><a :href="`./data/${c.path}`">data</a></td>
    </tr>
  </tbody>
</table>

## Excluded runs

<p v-if="!skipped.length" class="ogb-hint">
  Every considered run met the publishability rules.
</p>
<table v-else>
  <thead>
    <tr><th>Run</th><th>Reason excluded</th></tr>
  </thead>
  <tbody>
    <tr v-for="s in skipped" :key="s.run">
      <td class="ogb-mono">{{ s.run }}</td>
      <td>{{ s.reason }}</td>
    </tr>
  </tbody>
</table>

## Browse the run directories

The complete published run trees are served from this site:

- <a :href="`${baseUrl}raw/README.md`">`raw/`</a> — one directory per run,
  exactly as the harness wrote it, with the `summary.json`, `meta.json` and
  stats behind every figure.

The dataset the page renders is generated from those directories by
`tools/publish.py`; it contains no number that is not in them.

## Reproduce a number

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check -p small -t einfachllm   # host, cores, limits
./run.sh build -t einfachllm            # pull the pinned image, build the fake
./run.sh run 01 -p small -t einfachllm --repeat 3
```

The run lands in `results/small/<target>/<UTC time>_01-chat-nonstream_.../` with
everything listed above. `./run.sh report <dir>` re-renders a report from the raw
files, `./run.sh compare A B` diffs two runs, and `./run.sh publish` regenerates
this site's dataset from the runs on disk.
