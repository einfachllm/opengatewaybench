// The dataset is imported, not fetched: Vite inlines it at build time, so
// every page is statically rendered. A reader without JavaScript still sees
// the numbers, and a missing dataset fails the build instead of shipping an
// empty page that looks like "no results yet".
import raw from '../../public/data/dataset.json'

export const dataset = raw as any

import type { MetricDef } from './lib'

// Reader-facing labels. The dataset's own labels are kept as the fallback for
// any metric added later.
const METRIC_TEXT: Record<string, { label: string; hint: string }> = {
  achieved_rps: { label: 'Throughput', hint: 'requests served' },
  p50_ms: { label: 'Latency p50', hint: 'typical request' },
  p95_ms: { label: 'Latency p95', hint: 'slow requests' },
  p99_ms: { label: 'Latency p99', hint: 'slowest 1%' },
  error_rate: { label: 'Errors', hint: 'failed requests' },
  gw_cpu_avg_pct: { label: 'Gateway CPU', hint: 'average use' },
  gw_mem_max_mib: { label: 'Gateway memory', hint: 'peak use' },
  stack_cpu_avg_pct: { label: 'Stack CPU', hint: 'gateway + database + cache + LB' },
  stack_mem_max_mib: { label: 'Stack memory', hint: 'peak, all sampled services' },
  rps_per_stack_cpu_pct: { label: 'CPU efficiency', hint: 'req/s per 1% stack CPU' },
  dropped_iterations: { label: 'Dropped', hint: 'never sent' },
}

export const metrics: MetricDef[] = (dataset.metrics || []).map((m: MetricDef) => ({
  ...m,
  ...(METRIC_TEXT[m.key] || {}),
}))

export const cells: Array<{
  scenario: string
  profile: string
  targets: string[]
  runs: number
  path: string
}> = dataset.cells || []

export const skipped: Array<{ run: string; reason: string }> = dataset.skipped || []

export function cellKey(scenario: string, profile: string) {
  return `${scenario}|${profile}`
}

export function datasetFor(scenario: string, profile: string) {
  return dataset.datasets?.[cellKey(scenario, profile)] || null
}

export const firstCell = cells[0] || null
