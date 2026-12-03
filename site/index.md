---
layout: page
title: Open Gateway Bench
---

<script setup>
import { cells, metrics, datasetFor } from './.vitepress/theme/data'
import { scenarioName } from './.vitepress/theme/lib'

const cell = cells[0] || null
const data = cell ? datasetFor(cell.scenario, cell.profile) : null
// The home page shows the headline columns only; the full table is on /results.
const HEADLINE = ['achieved_rps', 'p50_ms', 'p99_ms', 'error_rate', 'stack_cpu_avg_pct', 'stack_mem_max_mib']
const headline = metrics.filter((m) => HEADLINE.includes(m.key))
</script>

<div class="ogb-home">

<section class="ogb-hero">
  <h1>How much latency does an AI gateway add?</h1>
  <p class="ogb-lede">Same workload, same machine, same limits — for every open-source gateway. Raw data attached.</p>
  <div class="ogb-actions">
    <a class="ogb-btn ogb-btn-primary" href="./results">See results</a>
    <a class="ogb-btn" href="./methodology">Methodology</a>
  </div>
</section>

<section v-if="data">
  <h2>Latest results <span class="ogb-sub">{{ cells.length === 1 ? 'One test so far: ' : '' }}{{ scenarioName(cell.scenario) }}</span></h2>
  <StatStrip :runs="data.runs" />
  <Takeaways :runs="data.runs" :metrics="metrics" />
  <Leaderboard :runs="data.runs" :metrics="headline" />
  <p class="ogb-more"><a href="./results">All metrics, chart and run details →</a></p>
</section>
<p v-else class="ogb-hint">No dataset in this build. Run a scenario, then <code>./run.sh publish</code>.</p>

<section>
  <h2>Rules</h2>
  <div class="ogb-rules">
    <div><strong>Pinned images</strong><span>Every target is a published image, pinned by digest.</span></div>
    <div><strong>Same workload</strong><span>Same rate, prompt and limits for all. The rate is never lowered.</span></div>
    <div><strong>Recommended setup</strong><span>Each gateway is configured as its own docs recommend.</span></div>
    <div><strong>Raw data</strong><span>Every number links to its k6 summary, stats and logs.</span></div>
  </div>
</section>

</div>

<style scoped>
.ogb-home {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 24px 64px;
}
.ogb-hero {
  padding: 64px 0 24px;
}
.ogb-hero h1 {
  font-size: clamp(30px, 4.6vw, 48px);
  line-height: 1.1;
  letter-spacing: -0.03em;
  font-weight: 760;
  margin: 0 0 14px;
  max-width: 760px;
}
.ogb-lede {
  font-size: 17px;
  line-height: 1.6;
  color: var(--ogb-text-dim);
  margin: 0 0 24px;
}
.ogb-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}
.ogb-home h2 {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.015em;
  margin: 44px 0 0;
  padding-top: 24px;
  border-top: 1px solid var(--ogb-border-soft);
}
.ogb-sub {
  font-size: 13px;
  font-weight: 500;
  color: var(--ogb-text-faint);
  margin-left: 8px;
}
.ogb-more {
  margin: 14px 0 0;
  font-size: 14px;
  font-weight: 600;
}
.ogb-more a {
  color: var(--ogb-accent);
  text-decoration: none;
}
.ogb-more a:hover {
  text-decoration: underline;
}
.ogb-rules {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr));
  gap: 12px;
  margin-top: 18px;
}
.ogb-rules > div {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ogb-rules strong {
  font-size: 14px;
}
.ogb-rules span {
  font-size: 13px;
  line-height: 1.5;
  color: var(--ogb-text-dim);
}
@media (max-width: 640px) {
  .ogb-home {
    padding: 0 16px 48px;
  }
  .ogb-hero {
    padding-top: 40px;
  }
}
</style>
