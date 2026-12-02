---
title: Raw data
---

<script setup>
import { cells, skipped } from './.vitepress/theme/data'
import { rawUrl } from './.vitepress/theme/lib'

// The raw tree is copied verbatim into public/, so it is served as static
// files rather than as site pages: link it with an explicit URL.
const base = import.meta.env.BASE_URL || '/'
</script>

# Raw data

Every number on this site comes from these files.

## Datasets

<div class="ogb-table-wrap">
<table>
  <thead>
    <tr><th>Scenario</th><th>Profile</th><th>Gateways</th><th>JSON</th></tr>
  </thead>
  <tbody>
    <tr v-for="c in cells" :key="c.path">
      <td class="ogb-mono">{{ c.scenario.replace('.js', '') }}</td>
      <td class="ogb-mono">{{ c.profile }}</td>
      <td>{{ c.targets.length }}</td>
      <td><a :href="`${base}data/${c.path}`" target="_blank" rel="noopener">download</a></td>
    </tr>
  </tbody>
</table>
</div>

<p class="ogb-hint">
  All run directories: <a :href="rawUrl('README.md')" target="_blank" rel="noopener">raw/README.md</a>.
  <template v-if="skipped.length"> {{ skipped.length }} run(s) were excluded as not publishable.</template>
</p>

## Run directory

```
<run>/
  report.md       median + per-repetition table
  figures.json    the same numbers, machine-readable
  r1/ r2/ r3/
    summary.json  full k6 summary
    meta.json     image digest, commit, host, applied limits
    stats.csv     container CPU / memory samples
    gateway.log   gateway log (last 400 lines)
    k6.log        load generator output
```

## Reproduce

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench
./run.sh check -p small -t einfachllm
./run.sh build -t einfachllm
./run.sh run 01 -p small -t einfachllm --repeat 3
```

Then `./run.sh publish` regenerates this site's data from your runs.
