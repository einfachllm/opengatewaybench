<script setup lang="ts">
// Every gateway's medians side by side, sortable by any column. The best value
// in each column is highlighted; a saturated gateway and a source build are
// flagged in the row, because neither compares at face value.
import { computed, ref } from 'vue'
import {
  type Run,
  type MetricDef,
  fmtMetric,
  targetColor,
  targetName,
  bestBy,
  offeredRate,
  offeredLoadLabel,
  isSaturated,
  builtFromSource,
} from '../lib'

const props = defineProps<{ runs: Run[]; metrics: MetricDef[] }>()

const sortKey = ref('p99_ms')

const active = computed<MetricDef | undefined>(
  () => props.metrics.find((m) => m.key === sortKey.value) || props.metrics[0],
)

const rate = computed(() => offeredRate(props.runs))

// Tier filter: compare relays with relays and governance gateways with each
// other. Rank and "best" are worked out within the tier shown.
type Tier = 'all' | 'governance' | 'relay'
const tier = ref<Tier>('all')
const tierCount = (t: Tier) => (t === 'all' ? props.runs.length : props.runs.filter((r) => r.tier === t).length)
const tiers = computed(() =>
  (['all', 'governance', 'relay'] as Tier[]).filter((t) => t === 'all' || tierCount(t) > 0),
)
const tierLabel: Record<Tier, string> = { all: 'All', governance: 'Governance', relay: 'Relay' }
const shown = computed(() => (tier.value === 'all' ? props.runs : props.runs.filter((r) => r.tier === tier.value)))

const value = (run: Run, m: MetricDef): number | null => {
  const v = run.median?.[m.key]
  return typeof v === 'number' && !Number.isNaN(v) ? v : null
}

// A column where every gateway ties (e.g. 0 errors) has no winner to show.
const best = computed(() => {
  const out: Record<string, number | null> = {}
  for (const m of props.metrics) {
    const vals = shown.value.map((r) => value(r, m)).filter((v): v is number => v !== null)
    out[m.key] = new Set(vals).size > 1 ? bestBy(shown.value, m) : null
  }
  return out
})

const sorted = computed(() => {
  const m = active.value
  if (!m) return shown.value
  return [...shown.value].sort((a, b) => {
    const av = value(a, m)
    const bv = value(b, m)
    if (av === null) return 1
    if (bv === null) return -1
    return m.better === 'higher' ? bv - av : av - bv
  })
})

// Phone view: one metric at a time, as a ranked bar list.
const maxActive = computed(() => {
  const m = active.value
  if (!m) return 0
  // Saturated runs are off the scale; leaving them out keeps the other bars readable.
  const ok = shown.value.filter((r) => !isSaturated(r, rate.value))
  return Math.max(0, ...(ok.length ? ok : shown.value).map((r) => value(r, m) ?? 0))
})
const barPct = (run: Run) => {
  const m = active.value
  const v = m ? value(run, m) : null
  if (v === null || !maxActive.value) return 0
  return Math.min(100, Math.max(2, (v / maxActive.value) * 100))
}
const isBest = (run: Run, m: MetricDef) =>
  !builtFromSource(run) && value(run, m) !== null && value(run, m) === best.value[m.key]
</script>

<template>
  <div class="ogb-lb">
    <div v-if="tiers.length > 2" class="ogb-tiers" role="radiogroup" aria-label="Tier">
      <button
        v-for="t in tiers"
        :key="t"
        type="button"
        role="radio"
        class="ogb-tier"
        :class="{ 'is-on': tier === t }"
        :aria-checked="tier === t"
        @click="tier = t"
      >{{ tierLabel[t] }} <span class="ogb-tier-n">{{ tierCount(t) }}</span></button>
    </div>
    <div class="ogb-table-wrap">
      <table class="ogb-table">
        <thead>
          <tr>
            <th class="ogb-th-target">Gateway</th>
            <th
              v-for="m in metrics"
              :key="m.key"
              :aria-sort="m.key === active?.key ? (m.better === 'higher' ? 'descending' : 'ascending') : 'none'"
              :class="{ 'is-active': m.key === active?.key }"
            >
              <button type="button" class="ogb-sort" @click="sortKey = m.key" :title="`Sort by ${m.label} (${m.better} is better)`">
                <span class="ogb-th-label">{{ m.label }}<span v-if="m.key === active?.key" aria-hidden="true"> ↓</span></span>
                <span class="ogb-th-hint">{{ m.hint || m.unit }}</span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="run in sorted" :key="run.run" :class="{ 'is-sat': isSaturated(run, rate) }">
            <td class="ogb-td-target">
              <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
              <span class="ogb-target-name">{{ targetName(run.target) }}</span>
              <span
                v-if="run.tier === 'governance'"
                class="ogb-pill"
                title="Stateful governance tier: virtual-key auth + per-request usage/spend persistence"
              >governance</span>
              <span
                v-else-if="run.tier === 'relay'"
                class="ogb-pill is-muted"
                title="Stateless relay tier: no per-request database writes"
              >relay</span>
              <span
                v-if="run.ingress_mode === 'translated'"
                class="ogb-pill"
                title="Translates Anthropic Messages to the OpenAI chat completions upstream"
              >translated</span>
              <span
                v-else-if="run.ingress_mode === 'passthrough'"
                class="ogb-pill is-muted"
                title="Relays the Anthropic Messages body unchanged to the upstream"
              >passthrough</span>
              <span v-if="isSaturated(run, rate)" class="ogb-pill is-bad" title="Could not hold the offered rate">saturated</span>
              <span v-if="builtFromSource(run)" class="ogb-pill is-warn" title="Measured from a source build, not a pinned image">source</span>
            </td>
            <td
              v-for="m in metrics"
              :key="m.key"
              class="ogb-mono"
              :class="{ 'is-active': m.key === active?.key, 'is-best': !builtFromSource(run) && value(run, m) !== null && value(run, m) === best[m.key] }"
            >
              {{ fmtMetric(value(run, m), m.unit) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="ogb-mobile">
      <div class="ogb-chips" role="tablist" aria-label="Metric">
        <button
          v-for="m in metrics"
          :key="m.key"
          type="button"
          role="tab"
          class="ogb-chip"
          :class="{ 'is-on': m.key === active?.key }"
          :aria-selected="m.key === active?.key"
          @click="sortKey = m.key"
        >{{ m.label }}</button>
      </div>
      <p v-if="active" class="ogb-m-caption">
        {{ active.hint || active.unit }} · {{ active.better }} is better
      </p>
      <ol class="ogb-m-list">
        <li v-for="(run, i) in sorted" :key="run.run" class="ogb-m-row" :class="{ 'is-sat': isSaturated(run, rate) }">
          <span class="ogb-m-rank">{{ i + 1 }}</span>
          <div class="ogb-m-main">
            <div class="ogb-m-head">
              <span class="ogb-m-name">
                <span class="ogb-dot" :style="{ background: targetColor(run.target) }" />
                {{ targetName(run.target) }}
                <span v-if="run.tier" class="ogb-tag" :class="run.tier === 'governance' ? 'is-gov' : 'is-relay'"
                  :title="run.tier">{{ run.tier === 'governance' ? 'G' : 'R' }}</span>
                <span v-if="isSaturated(run, rate)" class="ogb-tag is-bad" title="saturated">⚠</span>
                <span v-if="builtFromSource(run)" class="ogb-tag is-warn" title="source build">src</span>
              </span>
              <span class="ogb-mono ogb-m-val" :class="{ 'is-best': active && isBest(run, active) }">
                {{ active ? fmtMetric(value(run, active), active.unit) : '' }}
              </span>
            </div>
            <div class="ogb-m-track">
              <div
                class="ogb-m-bar"
                :class="{ 'is-off': isSaturated(run, rate) }"
                :style="{ width: barPct(run) + '%', background: isSaturated(run, rate) ? undefined : targetColor(run.target) }"
              />
            </div>
          </div>
        </li>
      </ol>
      <p class="ogb-hint ogb-m-legend">
        <span class="ogb-tag is-gov">G</span> governance · <span class="ogb-tag is-relay">R</span> relay ·
        <span class="ogb-tag is-bad">⚠</span> saturated (couldn't hold the offered rate)
      </p>
    </div>
    <p class="ogb-hint ogb-lb-foot">
      <span class="ogb-best-key">Green</span> = best in column. Median of {{ runs[0]?.repetitions ?? 3 }} runs at
      {{ offeredLoadLabel(runs) }}. <span class="ogb-desk-only">Click a column header to sort.</span><span class="ogb-phone-only">Tap a metric to rank by it.</span>
    </p>
  </div>
</template>

<style scoped>
.ogb-lb {
  margin: 20px 0 8px;
}
.ogb-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13px;
  min-width: 700px;
}
.ogb-table th {
  background: var(--ogb-panel-2);
  color: var(--ogb-text-dim);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0;
  text-transform: none;
  text-align: right;
  padding: 0;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border);
}
.ogb-th-target {
  text-align: left !important;
  padding: 10px 12px !important;
}
.ogb-sort {
  all: unset;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  width: 100%;
  padding: 9px 12px;
  cursor: pointer;
}
.ogb-th-hint {
  font-size: 10.5px;
  font-weight: 400;
  color: var(--ogb-text-faint);
  margin-top: 1px;
}
.ogb-sort:hover,
.ogb-sort:focus-visible {
  color: var(--ogb-text);
  background: #202634;
}
.ogb-sort:focus-visible {
  outline: 2px solid var(--ogb-accent);
  outline-offset: -2px;
}
.ogb-table th.is-active .ogb-th-label {
  color: var(--ogb-accent);
}
.ogb-table td {
  padding: 11px 12px;
  text-align: right;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border-soft);
  color: var(--ogb-text);
}
.ogb-table tr:last-child td {
  border-bottom: 0;
}
.ogb-table tbody tr:hover td {
  background-color: rgba(77, 156, 255, 0.05);
}
.ogb-table tbody tr.is-sat td {
  background-color: rgba(255, 107, 107, 0.06);
}
.ogb-table td.is-active {
  background-color: rgba(77, 156, 255, 0.05);
}
.ogb-table td.is-best {
  color: var(--ogb-good);
  font-weight: 700;
}
/* The gateway column stays visible while the numbers scroll on a phone. */
.ogb-th-target,
.ogb-td-target {
  position: sticky;
  left: 0;
  z-index: 1;
}
.ogb-td-target {
  text-align: left !important;
  background: var(--ogb-bg);
}
.ogb-table tbody tr.is-sat .ogb-td-target {
  background: #1a1316;
}
.ogb-td-target .ogb-dot {
  display: inline-block;
  margin-right: 8px;
  vertical-align: middle;
}
.ogb-target-name {
  font-weight: 600;
  vertical-align: middle;
}
.ogb-td-target .ogb-pill {
  margin-left: 6px;
  padding: 1px 7px;
  font-size: 10.5px;
  vertical-align: middle;
}
.ogb-lb-foot {
  margin: 10px 0 0 !important;
}
.ogb-best-key {
  color: var(--ogb-good);
  font-weight: 700;
}

/* ---- Tier filter ---- */
.ogb-tiers {
  display: inline-flex;
  margin-bottom: 10px;
  padding: 3px;
  border: 1px solid var(--ogb-border);
  border-radius: 10px;
  background: var(--ogb-panel-2);
}
.ogb-tier {
  all: unset;
  padding: 5px 14px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 600;
  color: var(--ogb-text-dim);
  cursor: pointer;
}
.ogb-tier:focus-visible {
  outline: 2px solid var(--ogb-accent);
}
.ogb-tier.is-on {
  background: var(--ogb-bg);
  color: var(--ogb-text);
  box-shadow: 0 0 0 1px var(--ogb-border);
}
.ogb-tier-n {
  margin-left: 4px;
  font-size: 11px;
  color: var(--ogb-text-faint);
}

/* ---- Phone view ---- */
.ogb-mobile,
.ogb-phone-only {
  display: none;
}
@media (max-width: 640px) {
  .ogb-table-wrap,
  .ogb-desk-only {
    display: none;
  }
  .ogb-mobile {
    display: block;
  }
  .ogb-phone-only {
    display: inline;
  }
}
.ogb-chips {
  display: flex;
  gap: 6px;
  overflow-x: auto;
  padding: 2px 0 8px;
  scrollbar-width: none;
}
.ogb-chips::-webkit-scrollbar {
  display: none;
}
.ogb-chip {
  all: unset;
  flex: none;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}
.ogb-chip.is-on {
  background: var(--ogb-accent);
  border-color: var(--ogb-accent);
  color: #0b0f17;
}
.ogb-m-caption {
  margin: 2px 0 10px !important;
  font-size: 12px;
  color: var(--ogb-text-faint);
}
.ogb-m-list {
  list-style: none;
  margin: 0 !important;
  padding: 0 !important;
  border: 1px solid var(--ogb-border);
  border-radius: 10px;
  overflow: hidden;
}
.ogb-m-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 !important;
  padding: 10px 12px;
  border-bottom: 1px solid var(--ogb-border-soft);
}
.ogb-m-row:last-child {
  border-bottom: 0;
}
.ogb-m-row.is-sat {
  background: rgba(255, 107, 107, 0.07);
}
.ogb-m-rank {
  width: 16px;
  font-size: 12px;
  color: var(--ogb-text-faint);
  text-align: right;
}
.ogb-m-main {
  flex: 1;
  min-width: 0;
}
.ogb-m-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
}
.ogb-m-name {
  font-weight: 600;
  font-size: 14px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ogb-m-name .ogb-dot {
  display: inline-block;
  margin-right: 6px;
}
.ogb-m-val {
  font-size: 14px;
  white-space: nowrap;
}
.ogb-m-val.is-best {
  color: var(--ogb-good);
  font-weight: 700;
}
.ogb-m-track {
  margin-top: 6px;
  height: 6px;
  border-radius: 3px;
  background: var(--ogb-border-soft);
}
.ogb-m-bar {
  height: 100%;
  border-radius: 3px;
  opacity: 0.85;
}
.ogb-m-bar.is-off {
  background: repeating-linear-gradient(135deg, #ff6b6b 0 6px, rgba(255, 107, 107, 0.35) 6px 12px);
}
.ogb-tag {
  display: inline-block;
  margin-left: 4px;
  padding: 0 5px;
  border-radius: 4px;
  font-size: 10.5px;
  font-weight: 700;
  line-height: 16px;
  vertical-align: 1px;
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text-dim);
}
.ogb-tag.is-gov {
  border-color: #3b4a66;
}
.ogb-tag.is-relay {
  border-style: dashed;
}
.ogb-tag.is-bad {
  color: var(--ogb-bad, #ff6b6b);
  border-color: rgba(255, 107, 107, 0.5);
}
.ogb-tag.is-warn {
  color: #e8b04a;
  border-color: rgba(232, 176, 74, 0.5);
}
.ogb-m-legend {
  margin: 8px 0 0 !important;
  font-size: 11.5px;
}
</style>
