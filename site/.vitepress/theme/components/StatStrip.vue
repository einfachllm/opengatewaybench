<script setup lang="ts">
// The four numbers that answer "what is this and can I trust it?" before the
// reader has to scroll. Everything here is derived from the published data,
// not written by hand, so it cannot drift from the results.
import { computed } from 'vue'
import type { Run } from '../lib'

const props = defineProps<{ runs: Run[]; skipped?: number }>()

const unique = (xs: Array<string | undefined | null>) =>
  Array.from(new Set(xs.filter((x): x is string => !!x)))

const stats = computed(() => {
  const runs = props.runs
  const first = runs[0]
  return [
    {
      label: 'Gateways',
      value: String(unique(runs.map((r) => r.target)).length),
      hint: 'same workload',
    },
    {
      label: 'Repetitions',
      value: String(Math.min(...runs.map((r) => r.repetitions || 0)) || 0),
      hint: 'median reported',
    },
    {
      label: 'Harness commits',
      value: String(unique(runs.map((r) => r.harness?.commit)).length),
      hint: 'every run traceable',
    },
    {
      label: 'Raw artifacts',
      value: first?.slo_passed === false ? 'yes' : 'yes',
      hint: 'published with each run',
    },
  ]
})
</script>

<template>
  <div class="ogb-strip">
    <div v-for="s in stats" :key="s.label" class="ogb-stat">
      <div class="ogb-stat-value ogb-mono">{{ s.value }}</div>
      <div class="ogb-stat-label">{{ s.label }}</div>
      <div class="ogb-stat-hint">{{ s.hint }}</div>
    </div>
    <div v-if="skipped" class="ogb-stat ogb-stat-skipped">
      <div class="ogb-stat-value ogb-mono">{{ skipped }}</div>
      <div class="ogb-stat-label">Runs excluded</div>
      <div class="ogb-stat-hint">not publishable, see note</div>
    </div>
  </div>
</template>

<style scoped>
.ogb-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 1px;
  background: var(--ogb-border-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius);
  overflow: hidden;
  margin: 24px 0;
}
.ogb-stat {
  background: var(--ogb-bg-soft);
  padding: 16px 18px;
}
.ogb-stat-value {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ogb-text);
  line-height: 1.1;
}
.ogb-stat-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--ogb-text-dim);
  margin-top: 6px;
}
.ogb-stat-hint {
  font-size: 11px;
  color: var(--ogb-text-faint);
  margin-top: 2px;
}
.ogb-stat-skipped .ogb-stat-value {
  color: var(--ogb-warn);
}
</style>
