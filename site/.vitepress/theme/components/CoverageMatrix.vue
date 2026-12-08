<script setup lang="ts">
// Coverage matrix: every gateway (grouped by Governance / Relay) against every
// published scenario cell, derived directly from dataset.json so it never goes
// stale. Clicking a column header or a measured cell jumps to that test.
import { computed } from 'vue'
import { cells, datasetFor } from '../data'
import {
  type Run,
  type Tier,
  cellLabel,
  scenarioShortName,
  targetColor,
  targetName,
  fmtMetric,
} from '../lib'

const props = defineProps<{ selectedIndex?: number }>()
const emit = defineEmits<{ (e: 'select', index: number, tier?: Tier): void }>()

interface RowDef {
  target: string
  tier: 'governance' | 'relay'
  runsByCell: Array<Run | null>
  done: number
}

const columns = computed(() =>
  cells.map((c, index) => {
    const short = scenarioShortName(c.scenario)
    const dup = cells.filter((x) => x.scenario === c.scenario).length > 1
    const ds = datasetFor(c.scenario, c.profile)
    const runs: Run[] = ds?.runs || []
    return {
      index,
      cell: c,
      code: short.code,
      shortName: short.name,
      profile: dup ? c.profile : '',
      fullLabel: cellLabel(c, cells),
      runs,
    }
  }),
)

const groups = computed(() => {
  const seen = new Map<string, 'governance' | 'relay'>()
  for (const col of columns.value) {
    for (const r of col.runs) {
      const t: 'governance' | 'relay' = r.tier === 'relay' ? 'relay' : 'governance'
      if (!seen.has(r.target)) seen.set(r.target, t)
    }
  }
  const makeRows = (tier: 'governance' | 'relay'): RowDef[] =>
    [...seen.entries()]
      .filter(([, t]) => t === tier)
      .map(([target]) => {
        const runsByCell = columns.value.map((col) => col.runs.find((r) => r.target === target) || null)
        const done = runsByCell.filter(Boolean).length
        return { target, tier, runsByCell, done }
      })
      .sort((a, b) => targetName(a.target).localeCompare(targetName(b.target)))

  return [
    { tier: 'governance' as const, label: 'Governance', rows: makeRows('governance') },
    { tier: 'relay' as const, label: 'Relay', rows: makeRows('relay') },
  ].filter((g) => g.rows.length > 0)
})

function cellTitle(row: RowDef, colIdx: number): string {
  const col = columns.value[colIdx]
  const run = row.runsByCell[colIdx]
  if (!run) return `${targetName(row.target)} — ${col.fullLabel}: not measured`
  const p99 = typeof run.median?.p99_ms === 'number' ? ` · p99 ${fmtMetric(run.median.p99_ms, 'ms')}` : ''
  const reps = run.repetitions ? ` (${run.repetitions} runs)` : ''
  return `${targetName(row.target)} — ${col.fullLabel}: measured${p99}${reps}`
}
</script>

<template>
  <div class="ogb-cov">
    <div class="ogb-table-wrap">
      <table class="ogb-cov-table">
        <thead>
          <tr>
            <th class="ogb-cov-th-gw">Gateway</th>
            <th
              v-for="col in columns"
              :key="col.cell.path"
              class="ogb-cov-th-sc"
              :class="{ 'is-active': col.index === selectedIndex }"
            >
              <button
                type="button"
                class="ogb-cov-colbtn"
                :title="`${col.fullLabel} (${col.runs.length} measured) — click to view`"
                @click="emit('select', col.index)"
              >
                <span v-if="col.code" class="ogb-cov-code ogb-mono">{{ col.code }}</span>
                <span class="ogb-cov-sname">{{ col.shortName }}</span>
                <span v-if="col.profile" class="ogb-cov-prof">{{ col.profile }}</span>
              </button>
            </th>
            <th class="ogb-cov-th-sum">Done</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="g in groups" :key="g.tier">
            <tr class="ogb-cov-group">
              <td :colspan="columns.length + 2">
                <span class="ogb-tag" :class="g.tier === 'governance' ? 'is-gov' : 'is-relay'">{{ g.tier === 'governance' ? 'G' : 'R' }}</span>
                {{ g.label }}
              </td>
            </tr>
            <tr v-for="row in g.rows" :key="row.target">
              <td class="ogb-cov-gw">
                <span class="ogb-dot" :style="{ background: targetColor(row.target) }" />
                <span class="ogb-cov-name">{{ targetName(row.target) }}</span>
              </td>
              <td
                v-for="(run, idx) in row.runsByCell"
                :key="columns[idx].cell.path"
                class="ogb-cov-cell"
                :class="{ 'is-done': !!run, 'is-active': idx === selectedIndex }"
              >
                <button
                  v-if="run"
                  type="button"
                  class="ogb-cov-mark is-done"
                  :title="cellTitle(row, idx)"
                  :aria-label="cellTitle(row, idx)"
                  @click="emit('select', idx, row.tier)"
                >✓</button>
                <span
                  v-else
                  class="ogb-cov-mark is-miss"
                  :title="cellTitle(row, idx)"
                  aria-label="Not measured"
                >–</span>
              </td>
              <td class="ogb-cov-sum ogb-mono">{{ row.done }}/{{ columns.length }}</td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>
    <p class="ogb-hint ogb-cov-foot">
      <span class="ogb-cov-key-done">✓</span> measured · <span class="ogb-cov-key-miss">–</span> not yet measured. Click any scenario column or ✓ cell to open it above.
    </p>
  </div>
</template>

<style scoped>
.ogb-cov {
  margin: 16px 0 8px;
}
.ogb-cov-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 12.5px;
  min-width: 720px;
}
.ogb-cov-table th {
  background: var(--ogb-panel-2);
  color: var(--ogb-text-dim);
  border-bottom: 1px solid var(--ogb-border);
  padding: 0;
  vertical-align: bottom;
}
.ogb-cov-th-gw {
  text-align: left;
  padding: 10px 12px !important;
  font-size: 12px;
  font-weight: 600;
  position: sticky;
  left: 0;
  z-index: 2;
}
.ogb-cov-th-sc {
  text-align: center;
  min-width: 58px;
}
.ogb-cov-th-sc.is-active {
  background: rgba(77, 156, 255, 0.1);
}
.ogb-cov-colbtn {
  all: unset;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  gap: 2px;
  width: 100%;
  padding: 8px 6px;
  cursor: pointer;
  line-height: 1.15;
}
.ogb-cov-colbtn:hover,
.ogb-cov-colbtn:focus-visible {
  color: var(--ogb-text);
  background: rgba(77, 156, 255, 0.08);
}
.ogb-cov-code {
  font-size: 10.5px;
  color: var(--ogb-text-faint);
}
.ogb-cov-th-sc.is-active .ogb-cov-sname,
.ogb-cov-th-sc.is-active .ogb-cov-code {
  color: var(--ogb-accent);
}
.ogb-cov-sname {
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
}
.ogb-cov-prof {
  font-size: 9.5px;
  color: var(--ogb-text-faint);
  white-space: nowrap;
}
.ogb-cov-th-sum {
  text-align: right;
  padding: 10px 12px !important;
  font-size: 11.5px;
  font-weight: 600;
  white-space: nowrap;
}
.ogb-cov-group td {
  background: var(--ogb-bg-soft);
  color: var(--ogb-text-dim);
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  padding: 7px 12px;
  border-bottom: 1px solid var(--ogb-border);
}
.ogb-cov-group .ogb-tag {
  margin-left: 0;
  margin-right: 6px;
}
.ogb-cov-gw {
  position: sticky;
  left: 0;
  z-index: 1;
  background: var(--ogb-bg);
  text-align: left;
  padding: 8px 12px;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border-soft);
}
.ogb-cov-gw .ogb-dot {
  display: inline-block;
  margin-right: 8px;
  vertical-align: middle;
}
.ogb-cov-name {
  font-weight: 600;
  vertical-align: middle;
}
.ogb-cov-cell {
  text-align: center;
  padding: 4px;
  border-bottom: 1px solid var(--ogb-border-soft);
}
.ogb-cov-cell.is-active {
  background: rgba(77, 156, 255, 0.06);
}
.ogb-cov-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 24px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 700;
}
button.ogb-cov-mark {
  all: unset;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 26px;
  height: 24px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}
.ogb-cov-mark.is-done {
  color: var(--ogb-good);
  background: rgba(61, 220, 151, 0.1);
}
button.ogb-cov-mark.is-done:hover {
  background: rgba(61, 220, 151, 0.22);
}
button.ogb-cov-mark:focus-visible {
  outline: 2px solid var(--ogb-accent);
}
.ogb-cov-mark.is-miss {
  color: var(--ogb-text-faint);
  opacity: 0.45;
}
.ogb-cov-sum {
  text-align: right;
  padding: 8px 12px;
  color: var(--ogb-text-dim);
  font-size: 12px;
  white-space: nowrap;
  border-bottom: 1px solid var(--ogb-border-soft);
}
.ogb-cov-table tbody tr:last-child td {
  border-bottom: 0;
}
.ogb-cov-foot {
  margin: 10px 0 0 !important;
}
.ogb-cov-key-done {
  color: var(--ogb-good);
  font-weight: 700;
}
.ogb-cov-key-miss {
  color: var(--ogb-text-faint);
}
</style>
