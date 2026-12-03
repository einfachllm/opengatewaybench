# Methodology

The rules a number in this repository must satisfy. They exist because a
benchmark of gateways is easy to tilt: one target on a bigger box, a limit
switched off, a retry hidden in a timeout, one lucky repetition.

## What is measured

`01-chat-nonstream` sends non-streamed chat completions at a constant arrival
rate (default 200 req/s, 30 s warm-up excluded, 120 s measured). `08-messages-nonstream`
sends the same load in the Anthropic Messages format to each gateway's Anthropic
ingress, so the two scenarios are separate measurements: a gateway's Anthropic
path may translate to an OpenAI upstream or pass the request through. The client
is k6, the upstream is `fake-llm` — a deterministic server that speaks both
shapes and whose model names select a timing profile (`fake-fast` answers in
~0 ms, so the number is the gateway, not the provider).

Constant arrival rate, not constant VUs: if the gateway slows down, that shows
up as latency and dropped iterations instead of quietly lowering the load.

## How a run is controlled

- **Resource profiles** (`profiles/*.env`) pin each service to its own cores
  (`cpuset`) and cap it (`cpus`, memory with swap disabled). The gateway never
  shares a core with the load generator. `./run.sh check` refuses a profile
  whose cores do not exist or that overlaps the gateway.
- **Fresh state** per repetition: containers and the database volume are
  recreated, so usage rows from an earlier run cannot slow down the next one.
- **Smoke check** before loading: every configured model answers once, so a
  broken target fails fast instead of producing a report full of errors.
- **Three repetitions**, median reported, every repetition kept. No outlier is
  dropped. A run passes the SLO only if every repetition passes it.
- **Measured-window stats.** Container CPU and memory are taken from the
  120 s measured phase, not from k6 startup, the warm-up, or teardown. The
  report shows the gateway alone and the whole target stack (gateway,
  database, cache, load balancer); the generator and fake upstream are
  excluded from the stack total.

## What a result records

`meta.json` per repetition carries the target version (image name and digest),
the git commit of this repository and whether the tree was dirty, the host
(CPU model, cores, RAM, kernel, Docker), the profile values, the limits as
Docker applied them (`docker inspect`, not the requested values), the scenario
overrides, and the k6 exit code. `figures.json` carries the same numbers as
`report.md`, machine-readable.

A result without its raw directory (k6 summary, stats, gateway log) is not
publishable.

## Targets and fairness

1. **A published artifact.** A target is an image pinned by digest. The
   benchmark never builds a target from source; otherwise the result describes
   whatever commit was lying around. `tools/publish.py` enforces this: a run
   without a digest is refused rather than ranked.
2. **One owner per target.** Each `targets/<name>/` is configured the way its
   own documentation recommends for production, and its maintainers are asked
   to review changes to that directory. Deviations are written down in the
   target's `NOTES.md`, not left to be discovered.
3. **Absence is reported, not scored.** When a target cannot serve the workload
   as configured, or the measured build does not expose something the report
   would otherwise show (an endpoint, a control, a timing header), the result
   records it as *not available*. It is never folded into a performance number
   as a zero, and never silently dropped.
4. **Same workload for everyone.** The same scenario, profile, rate, prompt
   and model run against every target. Where a target cannot hold the offered
   rate, that is the result; the rate is not lowered until it can.
5. **Both directions are published.** The vendor of one target maintains this
   repository; results for that target are published with the same rules,
   including the ones it loses, and the raw data is attached.

## Adding a target

Create `targets/<name>/` with:

- `compose.yaml` defining a service `gateway` on port 8000, pinned by digest,
  using the profile's `GATEWAY_CPUSET`, `GATEWAY_CPUS`, `GATEWAY_MEM` and
  `CONTAINER_NOFILE`, and depending on `fake-llm`;
- `target.sh` exporting `TARGET_HEALTH_PATH` and `TARGET_START_TIMEOUT`, plus
  the functions `target_build` (pull the image), `target_mint_key` (create a
  key and print its secret), `target_version` (one line for `meta.json`), and
  `target_pre_up` if the database needs a step before the gateway starts;
  optional `TARGET_K6_ENV` for provider headers the client must send, and
  `TARGET_MESSAGES_K6_ENV` for an Anthropic ingress on a different path;
- the config that maps the rig's model names (`fake-fast`, `fake-realistic`,
  `fake-slow`, `fake-limited`, `fake-failover`) onto `fake-llm`;
- `NOTES.md`: what the target is, which controls it enforces, what is not
  available in the build used, and any deviation from its default setup.

Then `./run.sh build -t <name>` and `./run.sh run 01 -p small -t <name>`.

## Known limits of v0.1

- Two scenarios, non-streamed only: OpenAI chat completions and Anthropic
  Messages. Streaming, capacity (ramp), concurrency, spike and failover
  scenarios follow.
- Anthropic Messages uses each target's own ingress (some translate to the
  OpenAI upstream, some pass the Anthropic body through); the target's
  `NOTES.md` says which, so the two scenarios are not interchangeable.
- One fixed upstream and prompt size; no real provider latency, tokenizer or
  rate limits.
- One host; no TLS, ingress or multi-node network path.
- Overhead columns are not comparable across targets: only targets that expose
  a timing header have one, and the report names the source per target.
