---
title: Results
aside: false
outline: false
---

<script setup>
import { ref, computed } from 'vue'
import { cells, metrics, datasetFor } from './.vitepress/theme/data'
import {
  offeredRate,
  offeredLoadLabel,
  loadUnit,
  isSaturated,
  builtFromSource,
  targetName,
  cellLabel,
  availableTiers,
  defaultTier,
  filterByTier,
  metricsForRuns,
} from './.vitepress/theme/lib'

const selected = ref(0)
const cell = computed(() => cells[selected.value] || null)
const data = computed(() => (cell.value ? datasetFor(cell.value.scenario, cell.value.profile) : null))
const preferredTier = ref(defaultTier(data.value?.runs || []))
const effectiveTier = computed(() => {
  const runs = data.value?.runs || []
  const tiers = availableTiers(runs)
  return tiers.includes(preferredTier.value) ? preferredTier.value : defaultTier(runs)
})
const filteredRuns = computed(() => filterByTier(data.value?.runs || [], effectiveTier.value))
const baseMetrics = metrics.filter((m) => m.key !== 'dropped_iterations')
const tableMetrics = computed(() => metricsForRuns(baseMetrics, filteredRuns.value))

function jumpToCell(index, tier) {
  selected.value = index
  if (tier) preferredTier.value = tier
  if (typeof window !== 'undefined') window.scrollTo({ top: 0, behavior: 'smooth' })
}

const names = (runs) => runs.map((r) => `<strong>${targetName(r.target)}</strong>`).join(', ')

const notes = computed(() => {
  const runs = filteredRuns.value
  const rate = offeredRate(runs)
  const out = []
  const sat = runs.filter((r) => isSaturated(r, rate))
  if (sat.length) {
    const pending = loadUnit(runs) === 'VUs' ? 'Streams' : 'Requests'
    out.push({ severity: 'bad', title: 'Saturated', body: `${names(sat)} could not hold ${offeredLoadLabel(runs)} within the SLO. ${pending} queued and timed out.` })
  }
  // A stepped ramp that ends while every target still meets the SLO reports
  // the last configured step as "max sustainable" — that is the plan ceiling,
  // not a measured knee. Say so instead of presenting a false ranking.
  const rampCeil = (r) => {
    const p = r.params || {}
    const n = Number(p.STEPS), s = Number(p.STEP_RATE), a = Number(p.START_RATE)
    return Number.isFinite(n) && Number.isFinite(s) && Number.isFinite(a) ? a + (n - 1) * s : null
  }
  const uncapped = runs.filter((r) => {
    const best = r.extended?.best_step_target, ceil = rampCeil(r)
    return typeof best === 'number' && ceil !== null && best >= ceil
  })
  if (uncapped.length && runs.some((r) => typeof r.extended?.best_step_target === 'number')) {
    const ceil = rampCeil(uncapped[0])
    out.push({
      severity: 'warn',
      title: 'Knee not reached',
      body: `${names(uncapped)} sustained every step up to the plan ceiling of ${ceil} req/s. The knee is higher than the ramp measured — "max sustainable" here is an upper bound, not a break point.`,
    })
  }
  const src = runs.filter(builtFromSource)
  if (src.length) out.push({ severity: 'warn', title: 'Source build', body: `${names(src)} was built from source, not from a published image. Reference only.` })
  const translated = runs.filter((r) => r.ingress_mode === 'translated')
  const passthrough = runs.filter((r) => r.ingress_mode === 'passthrough')
  if (translated.length && passthrough.length)
    out.push({
      severity: 'info',
      title: 'Translation vs passthrough',
      body: `${names(translated)} translate Anthropic Messages to OpenAI chat completions; ${names(passthrough)} relay the Anthropic body unchanged.`,
    })
  if (new Set(runs.map((r) => r.limits?.gateway_mem_mib)).size > 1)
    out.push({ severity: 'info', title: 'Memory limits', body: 'Some gateways needed a higher memory limit to start. See the run details.' })
  // A cell measured on a different resource profile (e.g. a bigger load
  // generator for a ramp) is not like-for-like, so say which one it is.
  const profiles = [...new Set(runs.map((r) => r.measured_on?.profile).filter(Boolean))]
  if (profiles.length > 1) {
    const odd = runs.filter((r) => r.measured_on?.profile && r.measured_on.profile !== (cell.value?.profile || profiles[0]))
    const which = odd.length ? odd.map((r) => targetName(r.target)).join(', ') : 'Some gateways'
    out.push({
      severity: 'warn',
      title: 'Measured on a different profile',
      body: `${which} ran on a different resource profile (${[...new Set(odd.map((r) => r.measured_on.profile))].join(', ')}) than the rest of this cell. Same gateway limits, larger load generator; compare with care.`,
    })
  }
  out.push({ severity: 'info', title: 'Fake upstream', body: 'The model answers instantly, so these numbers show gateway overhead only.' })
  return out
})
</script>

# Results

<p class="ogb-test" v-if="cell">
  <span class="ogb-test-label">{{ cells.length === 1 ? 'One test so far' : 'Test' }}</span>
  <strong>{{ cellLabel(cell, cells) }}</strong>
</p>

Same load, same machine, same limits for every gateway. More test types will be added here.

<div v-if="cells.length > 1" class="ogb-switch" role="tablist">
  <button
    v-for="(c, i) in cells"
    :key="c.path"
    type="button"
    role="tab"
    :aria-selected="i === selected"
    class="ogb-switch-btn"
    :class="{ 'is-active': i === selected }"
    @click="selected = i"
  >{{ cellLabel(c, cells) }}</button>
</div>

<template v-if="data">

<TierSwitch :runs="data.runs" :model-value="effectiveTier" @update:model-value="preferredTier = $event" />

<StatStrip :runs="filteredRuns" />

<Takeaways :runs="filteredRuns" :metrics="tableMetrics" />

## All numbers

<Leaderboard :runs="filteredRuns" :metrics="tableMetrics" />

## Compare

<MetricChart :runs="filteredRuns" :metrics="tableMetrics" />

## Good to know

<CaveatList :caveats="notes" />

<details class="ogb-runs">
  <summary>Run details per gateway</summary>
  <TargetCards :runs="filteredRuns" :metrics="tableMetrics" />
</details>

## Coverage

<CoverageMatrix :selected-index="selected" @select="jumpToCell" />

</template>

<p v-else class="ogb-hint">No dataset in this build. Run a scenario, then <code>./run.sh publish</code>.</p>

<style scoped>
.ogb-switch {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin: 16px 0 0;
}
.ogb-switch-btn {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
  font: 600 12.5px/1 var(--ogb-mono);
  padding: 8px 14px;
  border-radius: 999px;
  cursor: pointer;
}
.ogb-switch-btn:hover,
.ogb-switch-btn.is-active {
  border-color: var(--ogb-accent);
  color: var(--ogb-text);
}
.ogb-switch-btn.is-active {
  background: var(--vp-c-brand-soft);
}
.ogb-test {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin: 8px 0 0 !important;
  font-size: 16px;
}
.ogb-test-label {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ogb-accent);
  border: 1px solid var(--ogb-accent);
  border-radius: 999px;
  padding: 2px 9px;
}
.ogb-runs {
  margin-top: 32px;
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 4px 16px;
}
.ogb-runs > summary {
  cursor: pointer;
  font-weight: 650;
  padding: 12px 0;
}
</style>
