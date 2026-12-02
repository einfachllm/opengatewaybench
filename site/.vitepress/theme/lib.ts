// One place for the numbers -> display formatting and target identity, so the
// leaderboard, the cards and the tables never disagree about a colour or a
// rounding rule.
import { computed, ref, onMounted } from 'vue'

export interface Run {
  run: string
  scenario: string
  profile: string
  target: string
  target_provenance: {
    image: string
    digest: string
    pinned: boolean
    version: string
    built_from_source: boolean
  }
  repetitions: number
  started_utc: string
  finished_utc: string
  slo_passed: boolean
  k6_exit_code: number | null
  harness: { commit: string; branch: string; dirty: boolean }
  host: {
    hostname: string
    cpu_model: string
    logical_cpus: number | null
    mem_total_mib: number | null
    kernel: string
    docker: string
  }
  limits: {
    replicas: number
    gateway_cpus: number
    gateway_mem_mib: number
    gateway_cpuset: string
  }
  profile_values: Record<string, string>
  params: Record<string, string>
  median: Record<string, number | null>
  spread: Record<string, { min: number; max: number; n: number }>
  per_repetition: Array<Record<string, number | null>>
  overhead_source: string
  methodology_note: string[]
}

export interface MetricDef {
  key: string
  label: string
  unit: string
  better: 'higher' | 'lower'
}

// Colour by target, stable across every view. Two targets with the same hue
// would make the charts lie about which line is which.
//
// The colour is a CSS custom property, not a literal, because a hue that reads
// as a dot on the dark page disappears on the light one: the six accents are
// defined per mode in style.css. The hsl() fallback keeps one hue per unknown
// target deterministic, and picks its saturation/lightness from mode tokens so
// a target that is not in the list is still legible on either background.
const TARGET_COLORS: Record<string, string> = {
  einfachllm: 'var(--ogb-target-einfachllm)',
  litellm: 'var(--ogb-target-litellm)',
  bifrost: 'var(--ogb-target-bifrost)',
  kong: 'var(--ogb-target-kong)',
  'new-api': 'var(--ogb-target-new-api)',
  portkey: 'var(--ogb-target-portkey)',
}

export function targetColor(target: string): string {
  if (TARGET_COLORS[target]) return TARGET_COLORS[target]
  // Deterministic fallback: the same unknown target always gets the same hue.
  let h = 0
  for (const ch of target) h = (h * 31 + ch.charCodeAt(0)) % 360
  return `hsl(${h} var(--ogb-target-sat, 62%) var(--ogb-target-lit, 40%))`
}

export function fmtNum(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '–'
  if (v !== 0 && Math.abs(v) < 0.01) return v.toExponential(1)
  if (Math.abs(v) >= 1000) return v.toLocaleString('en-US', { maximumFractionDigits: 0 })
  return v.toFixed(digits).replace(/\.?0+$/, '') || '0'
}

export function fmtMetric(v: number | null | undefined, unit: string, digits = 2): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '–'
  // A percentage keeps its two decimals even when it is exactly zero: "0%"
  // reads as "not measured", "0.00%" reads as "no errors", and those are very
  // different claims for a benchmark to make.
  if (unit === '%') return `${((v <= 1 ? v * 100 : v)).toFixed(2)}%`
  if (unit === 'ms') return `${fmtNum(v, v < 10 ? 2 : 0)} ms`
  if (unit === 'req/s') return `${fmtNum(v, 1)}`
  if (unit === 'MiB') return `${fmtNum(v, 1)} MiB`
  return fmtNum(v, digits)
}

/** How good a value is for a metric, as a 0..1 score (1 = best in the set). */
export function scoreFor(value: number | null, values: Array<number | null>, better: 'higher' | 'lower'): number {
  const nums = values.filter((v): v is number => typeof v === 'number' && !Number.isNaN(v))
  if (value === null || typeof value !== 'number' || nums.length < 2) return 0.5
  const lo = Math.min(...nums)
  const hi = Math.max(...nums)
  if (hi === lo) return 1
  const t = (value - lo) / (hi - lo)
  return better === 'higher' ? t : 1 - t
}

export function relativeTo(value: number | null, best: number | null): string {
  if (value === null || best === null || best === 0) return ''
  const r = value / best
  if (r === 1) return 'best'
  if (r < 1) return `${fmtNum((1 - r) * 100, 0)}% below`
  return `${fmtNum(r, 1)}×`
}

/** Load one JSON artifact the build published. */
export async function fetchJson<T>(path: string): Promise<T> {
  const base = import.meta.env.BASE_URL || '/'
  const res = await fetch(`${base}data/${path}`.replace(/\/+/g, '/'))
  if (!res.ok) throw new Error(`${res.status} loading ${path}`)
  return (await res.json()) as T
}

export interface Dataset {
  scenario: string
  profile: string
  runs: Run[]
}

export interface Index {
  metrics: MetricDef[]
  cells: Array<{ scenario: string; profile: string; targets: string[]; runs: number; path: string }>
  skipped: Array<{ run: string; reason: string }>
  metrics_note: string
}

/** Load the dataset for one (scenario, profile) cell. */
export function useDataset(path: string) {
  const data = ref<Dataset | null>(null)
  const error = ref<string | null>(null)
  const loading = ref(true)

  onMounted(async () => {
    try {
      data.value = await fetchJson<Dataset>(path)
    } catch (e: any) {
      error.value = e?.message || String(e)
    } finally {
      loading.value = false
    }
  })

  const runs = computed(() => data.value?.runs ?? [])
  return { data, runs, error, loading }
}

export function bestBy(runs: Run[], metric: MetricDef): number | null {
  const vals = runs
    .map((r) => r.median?.[metric.key])
    .filter((v): v is number => typeof v === 'number' && !Number.isNaN(v))
  if (!vals.length) return null
  return metric.better === 'higher' ? Math.max(...vals) : Math.min(...vals)
}
