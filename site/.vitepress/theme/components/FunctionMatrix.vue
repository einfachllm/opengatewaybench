<script setup lang="ts">
// The functionality comparison, built as a schema first: the page can ship
// before every cell is verified, without inventing a single check mark. Each
// cell is available / not_available / unknown, and "unknown" is rendered as a
// visible gap, never as a pass.
import { computed } from 'vue'
import { targetColor } from '../lib'

export interface TargetInfo {
  name: string
  vendor?: string | null
  license?: string | null
  language?: string | null
  version?: string | null
  url?: string | null
  one_liner?: string | null
  capabilities: Record<string, string>
  capability_notes?: string
  deviations?: string
  overhead_header?: string | null
}

const props = defineProps<{ targets: Record<string, TargetInfo> }>()

// Human labels and the order a reader expects, cheapest control first.
const FIELDS = [
  { key: 'inbound_auth', label: 'Inbound auth' },
  { key: 'virtual_keys', label: 'Virtual keys' },
  { key: 'rate_limits', label: 'Rate limits' },
  { key: 'budgets', label: 'Budgets' },
  { key: 'guardrails', label: 'Guardrails' },
  { key: 'streaming', label: 'Streaming' },
  { key: 'replicas', label: 'Replicas' },
  { key: 'observability', label: 'Observability' },
]

const names = computed(() => Object.keys(props.targets).sort())

function cell(target: string, field: string): string {
  return props.targets[target]?.capabilities?.[field] || 'unknown'
}

const counts = computed(() => {
  const out: Record<string, { yes: number; no: number; unknown: number }> = {}
  for (const f of FIELDS) {
    out[f.key] = { yes: 0, no: 0, unknown: 0 }
    for (const t of names.value) {
      const v = cell(t, f.key)
      if (v === 'available') out[f.key].yes++
      else if (v === 'not_available') out[f.key].no++
      else out[f.key].unknown++
    }
  }
  return out
})

const anyUnknown = computed(() => names.value.some((t) => FIELDS.some((f) => cell(t, f.key) === 'unknown')))
</script>

<template>
  <div class="ogb-fn">
    <div class="ogb-fn-legend">
      <span class="ogb-fn-key"><span class="ogb-mark is-yes">●</span> available in this build</span>
      <span class="ogb-fn-key"><span class="ogb-mark is-no">○</span> not available</span>
      <span class="ogb-fn-key"><span class="ogb-mark is-unknown">?</span> not verified</span>
    </div>

    <div class="ogb-table-wrap">
      <table class="ogb-fn-table">
        <thead>
          <tr>
            <th class="ogb-fn-th-control">Control</th>
            <th v-for="t in names" :key="t">
              <span class="ogb-dot" :style="{ background: targetColor(t) }" />
              {{ t }}
            </th>
            <th class="ogb-fn-th-count">Coverage</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="f in FIELDS" :key="f.key">
            <td class="ogb-fn-control">{{ f.label }}</td>
            <td v-for="t in names" :key="t" class="ogb-fn-cell">
              <span
                class="ogb-mark"
                :class="{
                  'is-yes': cell(t, f.key) === 'available',
                  'is-no': cell(t, f.key) === 'not_available',
                  'is-unknown': !['available', 'not_available'].includes(cell(t, f.key)),
                }"
                :title="`${t} · ${f.label}: ${cell(t, f.key).replace('_', ' ')}`"
              >
                {{ cell(t, f.key) === 'available' ? '●' : cell(t, f.key) === 'not_available' ? '○' : '?' }}
              </span>
            </td>
            <td class="ogb-fn-count ogb-mono">
              <span class="ogb-fn-yes">{{ counts[f.key].yes }}</span>/{{ names.length }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <p v-if="anyUnknown" class="ogb-hint ogb-fn-note">
      <strong>?</strong> means the target's own documentation did not state it and
      the benchmark has not verified it. It is not a "no": treating an unverified
      control as absent would flatter the targets that document more.
    </p>

    <div class="ogb-fn-details">
      <details v-for="t in names" :key="t" class="ogb-fn-detail">
        <summary>
          <span class="ogb-dot" :style="{ background: targetColor(t) }" />
          <strong>{{ targets[t].name || t }}</strong>
          <span class="ogb-hint" v-if="targets[t].one_liner"> — {{ targets[t].one_liner }}</span>
        </summary>
        <dl class="ogb-kv">
          <div v-if="targets[t].license">
            <dt>License</dt>
            <dd>{{ targets[t].license }}</dd>
          </div>
          <div v-if="targets[t].language">
            <dt>Language</dt>
            <dd>{{ targets[t].language }}</dd>
          </div>
          <div v-if="targets[t].version">
            <dt>Version</dt>
            <dd class="ogb-mono">{{ targets[t].version }}</dd>
          </div>
          <div v-if="targets[t].overhead_header">
            <dt>Timing header</dt>
            <dd class="ogb-mono">{{ targets[t].overhead_header }}</dd>
          </div>
          <div v-if="targets[t].capability_notes" class="ogb-kv-wide">
            <dt>Capability notes</dt>
            <dd>{{ targets[t].capability_notes }}</dd>
          </div>
          <div v-if="targets[t].deviations" class="ogb-kv-wide">
            <dt>Setup deviations</dt>
            <dd>{{ targets[t].deviations }}</dd>
          </div>
          <div v-if="targets[t].url" class="ogb-kv-wide">
            <dt>Project</dt>
            <dd><a :href="targets[t].url!" target="_blank" rel="noopener">{{ targets[t].url }}</a></dd>
          </div>
        </dl>
      </details>
    </div>
  </div>
</template>

<style scoped>
.ogb-fn-legend {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
  margin: 14px 0;
  font-size: 11.5px;
  color: var(--ogb-text-faint);
}
.ogb-fn-key {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.ogb-mark {
  font-family: var(--ogb-mono);
  font-size: 13px;
  line-height: 1;
}
.ogb-mark.is-yes {
  color: var(--ogb-good);
}
.ogb-mark.is-no {
  color: var(--ogb-text-faint);
}
.ogb-mark.is-unknown {
  color: var(--ogb-warn);
  font-weight: 700;
}

.ogb-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
}
.ogb-fn-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  min-width: 640px;
}
.ogb-fn-table th {
  background: var(--ogb-panel-2);
  font-size: 11px;
  font-weight: 650;
  color: var(--ogb-text-dim);
  padding: 11px 12px;
  text-align: center;
  border-bottom: 1px solid var(--ogb-border);
  white-space: nowrap;
}
.ogb-fn-table th .ogb-dot {
  display: inline-block;
  margin-right: 5px;
  vertical-align: middle;
}
.ogb-fn-th-control {
  text-align: left !important;
}
.ogb-fn-th-count {
  color: var(--ogb-text-faint) !important;
}
.ogb-fn-table td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--ogb-border-soft);
  text-align: center;
}
.ogb-fn-table tr:last-child td {
  border-bottom: 0;
}
.ogb-fn-control {
  text-align: left !important;
  color: var(--ogb-text-dim);
  font-weight: 550;
}
.ogb-fn-cell .ogb-mark {
  font-size: 14px;
}
.ogb-fn-count {
  color: var(--ogb-text-faint);
  font-size: 11.5px;
}
.ogb-fn-yes {
  color: var(--ogb-good);
  font-weight: 700;
}
.ogb-fn-note {
  margin: 12px 0 0;
}
.ogb-fn-details {
  margin-top: 18px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ogb-fn-detail {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 12px 16px;
}
.ogb-fn-detail summary {
  cursor: pointer;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
  list-style: none;
}
.ogb-fn-detail summary::-webkit-details-marker {
  display: none;
}
.ogb-kv {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px 16px;
  margin: 14px 0 2px;
}
.ogb-kv-wide {
  grid-column: 1 / -1;
}
.ogb-kv dt {
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ogb-text-faint);
  font-weight: 600;
  margin-bottom: 2px;
}
.ogb-kv dd {
  margin: 0;
  font-size: 12.5px;
  color: var(--ogb-text-dim);
  line-height: 1.55;
}
</style>
