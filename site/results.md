---
title: Results
---

<script setup>
import { ref, computed } from 'vue'
import { cells, metrics, datasetFor } from './.vitepress/theme/data'

const selected = ref(0)
const current = computed(() => cells[selected.value] || null)
const data = computed(() => (current.value ? datasetFor(current.value.scenario, current.value.profile) : null))
const shortMetrics = computed(() => metrics.filter((m) => m.key !== 'dropped_iterations'))

function offeredRate(ds) {
  const r = ds?.runs?.[0]?.params?.RATE
  return r ? Number(r) : 200
}

const caveats = computed(() => {
  const out = []
  const ds = data.value
  if (!ds) return out
  const runs = ds.runs
  const built = runs.filter((r) => r.target_provenance?.built_from_source)
  if (built.length) {
    out.push({
      title: 'Not every target is a published image',
      severity: 'warn',
      body:
        built.map((r) => `<code>${r.target}</code>`).join(', ') +
        ' was measured from a build of its source tree, not from a published image pinned by digest. ' +
        'That result describes a commit, not an artifact anyone can pull: it is kept for reference but ' +
        'is not comparable across targets under the methodology.',
    })
  }
  const offered = offeredRate(ds)
  const sat = runs.filter((r) => typeof r.median?.achieved_rps === 'number' && r.median.achieved_rps < offered * 0.9)
  if (sat.length) {
    out.push({
      title: 'Some targets could not hold the offered rate',
      severity: 'bad',
      body:
        sat
          .map((r) => `<code>${r.target}</code> (${r.median.achieved_rps.toFixed(1)} req/s of ${offered})`)
          .join(', ') +
        ' fell short and queued instead: latency rose and requests were dropped. That is the measurement, ' +
        'not a broken run — a rate lowered until every target kept up would hide exactly the difference ' +
        'this benchmark exists to show.',
    })
  }
  out.push({
    title: 'One machine, one upstream',
    severity: 'info',
    body:
      'Every figure comes from a single host with a deterministic fake upstream that answers in ~0 ms. There is ' +
      'no real provider latency, tokenizer or rate limit, so read these as relay overhead and throughput, not as ' +
      'a forecast of production latency.',
  })
  out.push({
    title: 'Three repetitions, one median',
    severity: 'info',
    body:
      'The median of three runs is reported and the spread between them is shown on each card. That supports a ' +
      'comparison, not a confidence interval; treat a small gap between two targets as noise until a repeated ' +
      'campaign says otherwise.',
  })
  return out
})
</script>

# Results

Every number below is the median of three repetitions of the same scenario on
the same machine. Each run directory is published with its raw k6 summary,
container stats and gateway log, so any figure can be checked.

<div v-if="cells.length > 1" class="ogb-switch">
  <button
    v-for="(c, i) in cells"
    :key="c.path"
    class="ogb-switch-btn"
    :class="{ 'is-active': i === selected }"
    @click="selected = i"
  >
    {{ c.scenario.replace('.js', '') }} · {{ c.profile }}
    <span class="ogb-switch-count">{{ c.targets.length }}</span>
  </button>
</div>

<template v-if="data">
  <StatStrip :runs="data.runs" :skipped="cells.length ? undefined : undefined" />

  <Leaderboard
    :runs="data.runs"
    :metrics="metrics"
    :scenario="data.scenario"
    :profile="data.profile"
  />

  <h2>Every metric, side by side</h2>

  <p class="ogb-hint">
    One card per metric, so the shape of a trade-off is visible: a gateway can win
    on latency and lose on memory. Bars are relative to the best target in the set.
  </p>

  <MetricGrid :runs="data.runs" :metrics="shortMetrics" />

  <h2>What each result was</h2>

  <p class="ogb-hint">
    The provenance behind every figure: the image that was pinned, the commit
    that produced it, the limits Docker actually applied, and the spread across
    the repetitions behind the median.
  </p>

  <TargetCards :runs="data.runs" :metrics="shortMetrics" />

  <h2>Read this before quoting a number</h2>

  <CaveatList :caveats="caveats" />

  <h2>Check it yourself</h2>

  <p>
    The complete raw data for these runs is in the
    <a href="./raw-data">raw data section</a>, and the harness that produced it is
    <a href="https://github.com/einfachllm/opengatewaybench" target="_blank" rel="noopener">in the repository</a>.
    To reproduce a run, the quick start is three commands; the
    <a href="./methodology">methodology</a> lists the rules a number has to
    satisfy before it belongs on this page.
  </p>
</template>

<p v-else class="ogb-hint">
  No publishable run is bundled with this build. Run a scenario, then
  <code>./run.sh publish</code>.
</p>

<style scoped>
.ogb-switch {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 20px 0 8px;
}
.ogb-switch-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
  font-size: 12.5px;
  font-weight: 600;
  padding: 7px 14px;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.15s;
  font-family: inherit;
}
.ogb-switch-btn:hover {
  border-color: var(--ogb-accent);
  color: var(--ogb-text);
}
.ogb-switch-btn.is-active {
  border-color: var(--ogb-accent);
  background: rgba(77, 156, 255, 0.1);
  color: var(--ogb-text);
}
.ogb-switch-count {
  font-family: var(--ogb-mono);
  font-size: 10.5px;
  background: rgba(255, 255, 255, 0.07);
  padding: 1px 6px;
  border-radius: 999px;
}
</style>
