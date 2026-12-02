---
title: Methodology
---

# Methodology

The rules a number on this site has to satisfy. They exist because a benchmark
of gateways is easy to tilt: one target on a bigger box, a limit switched off, a
retry hidden in a timeout, one lucky repetition.

## What is measured

The bundled dataset is scenario `01-chat-nonstream`: non-streamed chat
completions at a constant arrival rate of **200 req/s**, 30 s warm-up excluded,
120 s measured, three repetitions, median reported.

The client is [k6](https://k6.io). The upstream is `fake-llm`, a deterministic,
OpenAI-compatible server whose model name selects a timing profile. The
`fake-fast` profile answers in ~0 ms, so the measured latency is the gateway,
not a provider.

**Constant arrival rate, not constant VUs.** If a gateway slows down, that shows
up as latency and dropped iterations instead of quietly lowering the load. A
target that cannot hold 200 req/s is reported at the rate it did hold — the rate
is never lowered until every target keeps up.

## How a run is controlled

- **Resource profiles** pin every service to its own cores (`cpuset`) and cap it
  (`cpus`, memory, swap disabled). The gateway never shares a core with the load
  generator, and `./run.sh check` refuses a profile whose cores do not exist or
  that overlap the gateway.
- **Fresh state** per repetition: containers and the database volume are
  recreated, so usage rows from an earlier run cannot slow down the next one.
- **A smoke check** before loading: every configured model answers once, so a
  broken target fails fast instead of producing a report full of errors.
- **Three repetitions**, median reported, every repetition kept. No outlier is
  dropped.

## What a result records

Each repetition's `meta.json` carries:

| field | what it proves |
|---|---|
| target version | image name and digest of what ran |
| git commit + dirty flag | the harness revision that produced the number |
| host | CPU model, logical CPUs, RAM, kernel, Docker version |
| profile values | the requested cores, quota and memory |
| applied limits | what Docker actually applied, read from `docker inspect` |
| scenario overrides | every knob that differed from the scenario defaults |
| k6 exit code | whether the thresholds passed |

`figures.json` carries the same numbers as the page, machine-readable.

A result without its raw directory — k6 summary, container stats, gateway log —
is not publishable. The site's dataset generator refuses to include a run whose
repetitions are missing a summary, a `meta.json`, or a recorded commit; such a
run is listed with the reason it was excluded instead of being averaged in.

## Targets and fairness

1. **A published artifact.** A target is an image pinned by digest. The
   benchmark never builds a target from source; otherwise the result describes
   whatever commit was lying around. A run that predates this rule, or a target
   that has no published image, is marked *built from source* wherever it
   appears.
2. **One owner per target.** Each target directory is configured the way its own
   documentation recommends for production, and its maintainers are asked to
   review changes to it. Deviations are written down in the target's `NOTES.md`,
   not left to be discovered.
3. **Absence is reported, not scored.** A target that cannot serve the workload
   as configured is named and reported as such. Anything the measured build does
   not expose — an endpoint, a timing header, a metric — is recorded as *not
   available*, never as a zero and never as a silent pass in a performance
   number.
4. **Same workload for everyone.** The same scenario, profile, rate, prompt and
   model run against every target. Where a target cannot hold the offered rate,
   that is the result.
5. **Both directions are published.** The vendor of one target maintains this
   repository; results for that target are published with the same rules,
   including the ones it loses, and the raw data is attached.

## What is deliberately not claimed

- **One machine.** Every figure comes from one host. It is a comparison under
  identical conditions, not a promise about your hardware.
- **A fake upstream.** There is no real provider latency, tokenizer behaviour or
  provider-side rate limit, so the numbers are relay overhead and throughput —
  not production latency against a real model.
- **No TLS, ingress or multi-node path.** The stack binds to loopback on a single
  host.
- **Overhead columns are not comparable across targets.** Only targets that
  expose a timing header have one, and the report names the source per target.
  LiteLLM's `x-litellm-overhead-duration-ms` and einfachllm's
  `Server-Timing: gateway` do not measure identical spans.
- **One repetition count.** Three repetitions support a median, not a confidence
  interval. The spread across repetitions is published so it can be judged.

## Adding a target

Create a directory under `targets/` with:

- a `compose.yaml` defining a service `gateway` on port 8000, pinned by digest,
  using the profile's CPU and memory variables;
- a `target.sh` exporting the health path and start timeout, plus the functions
  to build, mint a key and report a version line;
- the config that maps the rig's model names onto `fake-llm`;
- a `NOTES.md`: what the target is, which controls it enforces, what is not
  available in the build used, and any deviation from its default setup.

Then two commands build it and run the scenario. The methodology's rules apply
unchanged: a new target does not get an easier workload.
