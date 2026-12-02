---
title: Gateways
---

<script setup>
import targetDoc from './public/data/targets.json'

const targets = targetDoc.targets
const unknown = targetDoc._unknown || []
</script>

# Gateways

What each gateway is, and which controls its measured build actually enforces.
This page is a **capability map, not a scoreboard**: a control a build does not
offer is reported as not available, and a control the benchmark has not verified
is left visibly blank rather than guessed.

<FunctionMatrix :targets="targets" />

## How this page is kept honest

- **Same build as the numbers.** The capabilities describe the exact image that
  was measured, not the project's latest release.
- **Not available is not zero.** A missing control never gets folded into a
  performance score as if it cost nothing to provide.
- **Unverified stays unverified.** Where a target's own documentation does not
  state a control, the cell says *not verified* and stays out of the coverage
  count. Filling it with a guess would reward the projects that write better
  docs, not the ones with better software.
- **Corrections welcome.** Every target is configured the way its own
  documentation recommends; if a capability is wrong, it is a documentation fix
  in that target's directory, reviewed by its maintainers.

<blockquote>
  <p>
    Functionality comparison is deliberately narrow in this version. It lists
    the controls the benchmark's scenarios exercise; a full feature matrix is a
    larger, slower-moving thing than a performance number and will grow here as
    scenarios are added.
  </p>
</blockquote>

## What is not verified yet

{{ unknown.length }} cells on this page are unverified — the target's own
documentation did not state them and the benchmark has not tested them. They are
listed here rather than left as silent gaps:

<ul class="ogb-unknown-list">
  <li v-for="u in unknown" :key="u"><code>{{ u }}</code></li>
</ul>

<style scoped>
.ogb-unknown-list {
  columns: 2;
  font-size: 12.5px;
  color: var(--ogb-text-faint);
  margin: 12px 0 0;
}
.ogb-unknown-list li {
  margin: 0 0 5px;
}
</style>
