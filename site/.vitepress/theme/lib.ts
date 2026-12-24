// Target names and colours, and the few formatting rules the tables share.

export interface Ramp {
  levels: number[]
  /** One entry per repetition; null means the first level failed. */
  best: Array<number | null>
  p99_ms: Array<number | null>
  /** Per level, one entry per repetition; null when it sent no request there. */
  error_rate: Array<Array<number | null>>
}

export interface Run {
  run: string
  scenario: string
  base_target: string
  tier: 'governance' | 'relay'
  per_repetition: Array<Record<string, number | null>>
  ramp?: Ramp
  /** Messages only: how the gateway handles the Anthropic format. */
  ingress_mode?: 'translated' | 'passthrough' | 'rust'
  /** Governance only: share of answered requests without a usage record. */
  lost_records?: number[]
  /** CPU and RAM while one fixed load was held, one entry per repetition. */
  resources?: {
    level: number
    gateway_cpu_pct: number[]
    gateway_mem_mib: number[]
    postgres_cpu_pct: number[]
  }
}

const TARGET_NAMES: Record<string, string> = {
  einfachllm: 'einfachllm',
  litellm: 'LiteLLM',
  bifrost: 'Bifrost',
  kong: 'Kong',
  'new-api': 'New API',
  portkey: 'Portkey',
  gomodel: 'GoModel',
  agentgateway: 'agentgateway',
}

export function targetName(target: string): string {
  return TARGET_NAMES[target] || target
}

const TARGET_COLORS: Record<string, string> = {
  einfachllm: '#4d9cff',
  litellm: '#3ddc97',
  bifrost: '#ffb454',
  kong: '#c792ea',
  'new-api': '#ff6b6b',
  portkey: '#64d8cb',
  gomodel: '#e5c07b',
  agentgateway: '#8fb6ff',
}

export function targetColor(target: string): string {
  return TARGET_COLORS[target] || '#98a2b8'
}

export const num = (v: number) => Math.round(v).toLocaleString('en-US')

/** "12" when both repetitions round to the same text, otherwise "12–14". */
export function range(values: number[], fmt: (v: number) => string = num): string {
  if (!values.length) return '–'
  const lo = fmt(Math.min(...values))
  const hi = fmt(Math.max(...values))
  return lo === hi ? lo : `${lo}–${hi}`
}

/** Highest level within the SLO: "≥ 25,000" at the last level, "< 500" below the first. */
export function bestLevel(run?: Run): string {
  if (!run?.ramp) return 'N/A'
  const { levels, best } = run.ramp
  const top = levels[levels.length - 1]
  const passed = best.filter((b): b is number => b !== null)
  if (!passed.length) return `< ${num(levels[0])}`
  if (passed.length < best.length) return `< ${num(levels[0])}–${num(Math.max(...passed))}`
  return (passed.every((b) => b >= top) ? '≥ ' : '') + range(passed)
}

/** More than 0.1% of the usage records missing, mean of the repetitions. */
export function losesRecords(run?: Run): boolean {
  const l = run?.lost_records
  return !!l?.length && l.reduce((a, b) => a + b, 0) / l.length > 0.001
}

/** LiteLLM's Rust server ("rust") forwards Anthropic requests unchanged too. */
export function ingressLabel(run?: Run): string {
  if (!run?.ingress_mode) return ''
  return run.ingress_mode === 'translated' ? 'translates' : 'passes through'
}

export function ms(v: number): string {
  if (v >= 10000) return `${num(v / 1000)} s`
  if (v >= 1000) return `${(v / 1000).toFixed(2)} s`
  return v >= 10 ? `${num(v)} ms` : `${v.toFixed(1)} ms`
}

/** p99 above the run without a gateway. Below NOISE_MS it is not a measurable difference. */
export const NOISE_MS = 20
export function added(p99: number, reference: number): string {
  const d = p99 - reference
  return d < NOISE_MS ? `< ${NOISE_MS} ms` : `+${ms(d)}`
}

export function errorRate(values: number[]): string {
  const hi = Math.max(...values) * 100
  if (hi === 0) return '0%'
  if (hi < 0.1) return `${hi.toFixed(2)}%`
  return `${range(values.map((v) => v * 100), (v) => (v === 0 ? '0' : v.toFixed(1)))}%`
}

/** Absolute URL of a published raw file (served as a static file, not a page). */
export function rawUrl(path: string): string {
  const base = import.meta.env.BASE_URL || '/'
  return `${base}raw/${path}`.replace(/\/+/g, '/')
}
