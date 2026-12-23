# Contributing results

You can run this benchmark on your own machine and send us the results. They
only help others if they were measured the same way as ours, so please use this
harness exactly as it is.

## Rules

1. **Use this harness, unchanged.** Run a commit of `main`, with no local edits.
   Every run records its commit, and a run with uncommitted changes is not accepted.
2. **Use the pinned images.** Do not change versions or build a gateway yourself.
3. **Use the `capacity` profile:** 4 cores and 5 GB of RAM for the gateway.
4. **Run every gateway on the same machine.** Results from two machines cannot
   be compared, so one gateway alone is not enough.
5. **Run two repetitions, and send all of them.** Bad and failed runs count too.
6. **Say who you are.** If you work for one of the gateways, write it in the
   pull request. We do the same: the makers of einfachllm maintain this project.

## What you need

- Linux with 20 logical cores and at least 32 GB of RAM
- Docker Engine with the compose plugin, `bash`, `curl`, `python3`, `git`
- A quiet machine: nothing else should run for about seven to eight hours

Different core layout? Copy `profiles/capacity.env` to a new file, change only the
`*_CPUSET` lines and commit it in your fork. Keep all core counts and memory
limits. No core may be used twice.

## Run it

```bash
git clone https://github.com/einfachllm/opengatewaybench
cd opengatewaybench

./run.sh check -p capacity -t einfachllm      # checks cores, memory, Docker
git status --porcelain                        # must print nothing

./run.sh campaign 00 03 04 12 13 17 -p capacity -m governance --repeat 2
./run.sh campaign 00 03 04 12 13 17 -p capacity -m relay      --repeat 2
```

Do not edit files, switch branches or start other programs while it runs.

## Send it

```bash
NAME=yourname-2027-01-15
python3 tools/publish.py --raw contributions/$NAME/raw \
  $(find results/capacity -name report.md -printf '%h\n')
```

This collects the reports, the k6 summaries and the machine details. It lists every
run it skips and why. Then open a pull request that adds only
`contributions/$NAME/`, and tell us:

- the machine: CPU, RAM, operating system
- the commit you ran
- anything unusual that happened

The files contain your **host name**, CPU model, kernel version and the gateway
logs. Look through them before you send them.

## What happens then

We check the commit, the image digests, the limits and that no run is missing.
Accepted results stay in `contributions/` under your name. They are not mixed
into the main table, because your machine is a different one.

## Other contributions

- **A new gateway:** see [Adding a target](METHODOLOGY.md#adding-a-target).
- **A better configuration for a gateway:** open a pull request that links to the
  gateway's own documentation. We then repeat its runs.
- **A mistake:** open an issue with the run name and what looks wrong.
