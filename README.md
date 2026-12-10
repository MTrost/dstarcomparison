# Datastar and Remix 3 under load: StarMaster, matched

The same e-commerce demo (StarMaster) built with Datastar and with Remix 3, measured under load with
the **page cache, runtime and vCPU count matched**: five repetitions per configuration, in shuffled
order, on one VM. This repository extends
[delaneyj/open-letter-web-devs](https://github.com/delaneyj/open-letter-web-devs) at commit
[`4abe7a4`](https://github.com/delaneyj/open-letter-web-devs/tree/4abe7a46f26142862f0ea26f7651cdd18bd28687)
(the letter, its three stores and its scripts; original README in [`UPSTREAM-README.md`](UPSTREAM-README.md)).
The Remix store is not copied: Nix fetches
[remix-run/remix@`642b1b0`](https://github.com/remix-run/remix/tree/642b1b0abb0c2c22c21ede4a5bb6bdc846be8cb8/demos/starmaster),
the commit the letter measures.

Every number here comes from the full [report](results/timing-20261209/report.md), generated from the
published data.

## Datastar against Remix at 256 connections

Same runtime, same page cache, same vCPUs, one app process, 256 concurrent connections (oha, 15 s per
repetition, five catalog pages). Median of 5 repetitions. **÷** = Datastar ÷ Remix, the median of the
per-repetition ratios; their ranges are in section 1 of the report.

<img src="docs/charts/rps-256-cache-off.svg" width="420" alt="Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache off. Bun, 1 vCPU: Datastar 762, Remix 497; Bun, 2 vCPUs: Datastar 762, Remix 1,000; Node.js, 1 vCPU: Datastar 274, Remix 216; Node.js, 2 vCPUs: Datastar 597, Remix 456; Go, 1 vCPU: Datastar 857; Go, 2 vCPUs: Datastar 1,736."> <img src="docs/charts/rps-256-cache-on.svg" width="420" alt="Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache on. Bun, 1 vCPU: Datastar 9,721, Remix 10,635; Bun, 2 vCPUs: Datastar 11,182, Remix 10,690; Node.js, 1 vCPU: Datastar 4,354, Remix 4,831; Node.js, 2 vCPUs: Datastar 4,549, Remix 6,098; Go on its own scale: Datastar 32,434 on 1 vCPU, 63,484 on 2 vCPUs.">

### Page cache off: every request rendered

**Bun**, requests per second (higher is better):

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 762 | 497 | 1.54 |
| 2 | 762 | 1,000 | 0.76 |

**Bun**, p99 latency in ms (lower is better):

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 375.5 | 874.7 | 0.42 |
| 2 | 380.6 | 488.5 | 0.81 |

**Node.js**, requests per second:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 274 | 216 | 1.27 |
| 2 | 597 | 456 | 1.29 |

**Node.js**, p99 latency in ms:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 7,430.4 | 10,259.8 | 0.73 |
| 2 | 5,753.3 | 5,125.8 | 1.12 |

### Page cache on

**Bun**, requests per second:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 9,721 | 10,635 | 0.93 |
| 2 | 11,182 | 10,690 | 1.07 |

**Bun**, p99 latency in ms:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 159.1 | 69.2 | 2.30 |
| 2 | 54.5 | 68.9 | 0.77 |

**Node.js**, requests per second:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 4,354 | 4,831 | 0.92 |
| 2 | 4,549 | 6,098 | 0.76 |

**Node.js**, p99 latency in ms:

| vCPUs | Datastar | Remix | ÷ |
|---|---|---|---|
| 1 | 87.0 | 321.2 | 0.28 |
| 2 | 66.5 | 132.8 | 0.46 |

### What it says, and no more

- **Cache off, 1 vCPU:** Datastar served 1.54× Remix's requests per second on Bun and 1.27× on
  Node.js, with a lower p99 on both.
- **Cache on, 1 vCPU:** Remix served slightly more (0.93 on Bun, 0.92 on Node.js). Datastar's p99 was
  higher on Bun (2.30×) and lower on Node.js (0.28×).
- **2 vCPUs, one process:** the apps do not use a second vCPU alike. With the cache off, Datastar on
  Bun kept one vCPU busy (0.97 / 0.05) and stayed at 762 req/s, while Remix on Bun used both
  (0.92 / 0.92) and reached 1,000. Read these rows as "one process given two vCPUs"; the two-worker
  runs below are the multi-process case.
- **Errors:** 0.00 % in every repetition at 256 connections.
- **Noise:** some repetitions had more than 2 % CPU steal; they are kept and marked (†) in the
  report, and the ratio ranges there include them.

## What was compared

- **Datastar on Bun** (Bun 1.4.4): `datastar-js/`, aerojeyenth's StarMaster, sending the Remix demo's
  HTML and CSS.
- **Remix on Bun** (Bun 1.4.4): the Remix 3 StarMaster demo at `642b1b0`.
- **Datastar on Node.js** (Node.js 24.22.3): `datastar-js/`, the same source tree.
- **Remix on Node.js** (Node.js 24.22.3): the Remix 3 StarMaster demo at `642b1b0`.
- **Datastar on Go**: `data-faster-go/`. Remix has no Go version.

Settings:

- **Page cache:** one switch for every app: on serves rendered catalog pages from a cache, off renders
  every request. As shipped, Datastar caches and Remix does not; Remix gets an opt-in cache here
  (`nix/remix-page-cache.patch`). Each cache serves only anonymous catalog requests; oha sends no
  cookies, so with the cache on every measured request can hit.
- **vCPUs:** the app container is pinned to vCPU 0 (1 vCPU) or vCPUs 0 and 2 (2 vCPUs).
- **Workers:** one process, except the two-worker runs (2 vCPUs, each app as shipped).

## More at 256 connections

**Datastar on Go**, one process, median of 5 repetitions:

| vCPUs | Cache | Req/s | p99 ms |
|---|---|---|---|
| 1 | off | 857 | 454.2 |
| 1 | on | 32,434 | 16.4 |
| 2 | off | 1,736 | 183.3 |
| 2 | on | 63,484 | 11.7 |

**Two workers on 2 vCPUs**, each app as shipped, median of 5 repetitions. Datastar has its cache on
and Remix does not, so these rows are not a matched comparison:

| App | Cache | Req/s |
|---|---|---|
| Datastar on Bun | on | 21,696 |
| Remix on Bun | off | 999 |
| Datastar on Node.js | on | 8,943 |
| Remix on Node.js | off | 462 |

Peaks, latency at 1,024 connections, memory and the paired effects (runtime, cache, vCPUs, workers)
are in the [report](results/timing-20261209/report.md).

## In a browser under load (as shipped)

The Remix team's `bench.ts` (unchanged, Chrome, 5 runs per level) measured each store while oha held
0 (idle), 64, 256 or 1,024 connections on the same store. These runs use each store **as shipped**:
Datastar with its page cache on, Remix without one, so a Datastar/Remix difference here includes the
cache. Desktop LCP in ms (cold cache, median over five pages; lower is better):

**Bun**, one process:

| vCPUs | Load | Datastar | Remix |
|---|---|---|---|
| 1 | idle | 146 | 156 |
| 1 | 64 | 158 | 238 |
| 1 | 256 | 158 | 856 |
| 1 | 1,024 | 296 | stopped ⁽¹⁾ |
| 2 | idle | 150 | 174 |
| 2 | 64 | 156 | 186 |
| 2 | 256 | 178 | 430 |
| 2 | 1,024 | 262 | stopped ⁽¹⁾ |

**Node.js**, one process:

| vCPUs | Load | Datastar | Remix |
|---|---|---|---|
| 1 | idle | 148 | 160 |
| 1 | 64 | 158 | 338 |
| 1 | 256 | 462 | stopped ⁽¹⁾ |
| 1 | 1,024 | stopped ⁽²⁾ | not run ⁽⁴⁾ |
| 2 | idle | 154 | 158 |
| 2 | 64 | 166 | 264 |
| 2 | 256 | 356 | 798 |
| 2 | 1,024 | stopped ⁽¹⁾ | failed ⁽³⁾ |

**Two workers**, 2 vCPUs:

| Runtime | Load | Datastar | Remix |
|---|---|---|---|
| Bun | idle | 144 | 162 |
| Bun | 64 | 156 | 186 |
| Bun | 256 | 162 | 420 |
| Bun | 1,024 | 194 | stopped ⁽¹⁾ |
| Node.js | idle | 150 | 172 |
| Node.js | 64 | 152 | 260 |
| Node.js | 256 | 198 | 862 |
| Node.js | 1,024 | 608 | failed ⁽³⁾ |

**Datastar on Go**, one process (idle, 64, 256, 1,024 connections): 122, 126, 130, 144 on 1 vCPU;
122, 172, 152, 166 on 2 vCPUs.

Levels that did not complete: ⁽¹⁾ stopped by the watchdog, `bench.ts` had not finished after 12
minutes; ⁽²⁾ the first such level, ended by hand after 38.5 minutes, before the watchdog existed;
⁽³⁾ failed with `bench.ts`'s own 30 s page timeout; ⁽⁴⁾ not run, as in the letter, after the level
before it did not complete. TTFB, mobile LCP, TBT, INP and CLS per level are in section 5 of the
[report](results/timing-20261209/report.md).

## Full ramp (one repetition)

The letter's 18 levels, 1 to 2,048 connections, once per configuration: every app at 1 and 2 vCPUs
with the cache on and off, plus Datastar on Bun and on Node.js with two workers (section 6 of the
[report](results/timing-20261209/report.md)). The Bun and Go apps and the two-worker runs recorded no
errors at any level; Datastar and Remix on Node.js, one process, recorded client timeouts and
connection errors from 1,024 connections up (at most 18.9 %: Datastar on Node.js, 1 vCPU, cache off,
1,792 connections). With one repetition, these curves show shape, not differences between apps.

## Status

- **Server comparison** (24 configurations × 5 repetitions): complete; 120 of 120 runs ok, none left
  out.
- **Browser, as shipped** (14 configurations × 4 loads): complete; 47 levels measured, 8 ended early,
  1 not run.
- **Full ramp** (one repetition): 22 of 24 configurations. Remix on Node.js with two workers was cut
  by the run's time limit; Remix on Bun with two workers was not started.

## Validity

- **Identity check per run:** a fresh container and database per repetition; the run fails unless
  the expected runtime and process count are found, pinned to the intended vCPUs, with the intended
  page cache, image and open-file limit (all 120 passed).
- **Content gate before timing:** each measured page must answer 200 with its catalog content
  (`bench/preflight.sh`). Before the runs, `bench/pairs.sh` checked that the paired apps serve the
  same pages on the full catalog (`bench/equiv.mjs`) and that each page cache really serves (or
  bypasses) the catalog pages (`bench/cache-check.mjs`); all passed.
- **Capped and noisy levels:** a level with a saturated load generator, an oha failure or a store
  change would be left out; there were none. 140 of 720 levels (19 %) had more than 2 % CPU steal
  (at most 11.7 %); they are kept and marked.
- **Shuffled order:** each repetition runs all 24 configurations in its own seeded random order;
  ratios pair repetition n of one configuration with repetition n of the other.
- **One machine:** an 8-vCPU KVM VM (AMD EPYC 9554P, 16 GB, Ubuntu 24.04, Docker 29.1.3); the app on
  vCPU 0 or 0 and 2, oha 1.17.0 on vCPUs 4–7, harness and browser on 1 and 3. `bench/vcpu-probe.sh`
  measured the two app vCPUs at 1.8–2.2× one vCPU before and after every repetition. vCPUs are
  virtual: nothing here says which physical cores or SMT threads they were.
- **Not shown:** a first attempt stopped after 60 runs because oha's default open-file limit (1,024)
  caused client-side errors at 1,024 connections and more; the harness was fixed and the comparison
  rerun from scratch. Pilot runs and the cut-off full ramp are not published either.
- **Same harness throughout:** all three phases ran the same code, recorded as `harness_rev` in
  `results/timing-20261209/matrix/meta.json`.

## Reproduce

Everything builds with [Nix](https://nixos.org) (flakes enabled). On a Linux machine with Docker
and at least 8 vCPUs:

```sh
nix build .#image && docker load < result          # one image, all stores (STORE selects one)
# seed the template volume once per store, then the full-catalog gates (bench/README.md, "Order of a full run")
MODE=local bench/pairs.sh
# the comparison as run here: 5 repetitions, seed 20261209, app on vCPU 0 or 0,2, oha on 4-7, harness on 1,3
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 REPS=5 SEED=20261209 APP_CPUS_1=0 APP_CPUS_2=0,2 \
  OUT=results/timing-<date>/matrix bench/matrix.sh
# browser, per store and vCPUs (as shipped): e.g. Datastar on Go, 1 vCPU; WORKERS=2 for two workers
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 STORE=go WORKERS=1 APP_CPUS=0 CWV_CPUS=1,3 CWV_DIR=$PWD \
  OUT=results/timing-<date> bench/cwv.sh
# full ramp, per store, page cache and vCPUs: the letter's 18 levels, one repetition
taskset -c 1,3 env MODE=local LOAD_CPUS=4-7 STORE=go PAGE_CACHE=1 APP_CPUS=0 REP=1 \
  LOADS="1 4 8 16 32 64 128 256 384 512 640 768 896 1024 1280 1536 1792 2048" \
  OUT=results/timing-<date>/fullramp bench/ramp.sh
python3 bench/report.py results/timing-<date>
```

`bench/README.md` documents every script, flag and field. To regenerate the report from the
published data: `python3 bench/report.py results/timing-20261209 --out /tmp/report.md`.

## The published data

`results/timing-20261209/` keeps the harness's layout: `matrix/` (the 5-repetition comparison) and
`fullramp/` with `<1vcpu|2vcpu>/<store>-cache-<on|off>/r<rep>/{server,oha}-c<connections>.json` (or
`<store>-w2` for two workers) and `identity.json`; the comparison also has `runs.jsonl`, `order.json`,
`meta.json` and `vcpu-probe/`; `cwv/` holds `bench.ts`'s report per level, `levels.jsonl`, the oha
results under load and `identity.json`. The store names in these paths:

| App | Name in the data |
|---|---|
| Datastar on Bun | `tuned` |
| Remix on Bun | `remix-bun` |
| Datastar on Node.js | `tuned-node` |
| Remix on Node.js | `remix` |
| Datastar on Go | `go` |

The data is an allowlisted projection made by `bench/export.py`: the fields `report.py` and a reader
need (throughput, latency percentiles, errors, CPU and steal per vCPU, memory, process roles, flags,
image digests, machine model, run order, the browser tables and each failed level's first error
line). Store logs, raw CPU probes, process IDs and command lines, container IDs, host names, kernel
strings and browser stack traces are left out. `report.py` gives the same report on the projection
as on the raw run. The harness revision is recorded in `matrix/meta.json` (`harness_rev`); it is the
code in this repository apart from `bench/report.py` (formats results), `bench/export.py` and
`bench/charts-256.py` (draws `docs/charts/` from the data and checks its numbers:
`python3 bench/charts-256.py docs/charts results/timing-20261209`).

Earlier result folders (`results/*-20261207`) are the letter's own, from upstream, unchanged.

## License

MIT (`LICENSE`). See `NOTICE` for the work of others in this repository.
