# Requests per second at 256 connections

Median of all 5 repetitions of the timed run of 2026-12-09, successful (2xx) responses per second
at 256 connections (oha, 15 s per level after a warmup), one app process pinned to 1 or 2 vCPUs of
an 8-vCPU AMD EPYC 9554P VM; 0 % errors in every one of these runs. Some repetitions saw more than
2 % CPU steal; the [report](../../results/timing-20261209/report.md) keeps those, marked noisy. Remix
has no Go version.

![Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache off; higher is better. Bun, 1 vCPU: Datastar 762, Remix 497; Bun, 2 vCPUs: Datastar 762, Remix 1,000; Node.js, 1 vCPU: Datastar 274, Remix 216; Node.js, 2 vCPUs: Datastar 597, Remix 456; Go, 1 vCPU: Datastar 857; Go, 2 vCPUs: Datastar 1,736.](rps-256-cache-off.svg)

![Bar chart: successful requests per second at 256 connections, one app process, rendered-page cache on; higher is better. Bun, 1 vCPU: Datastar 9,721, Remix 10,635; Bun, 2 vCPUs: Datastar 11,182, Remix 10,690; Node.js, 1 vCPU: Datastar 4,354, Remix 4,831; Node.js, 2 vCPUs: Datastar 4,549, Remix 6,098. Go is drawn separately on its own 0–80,000 scale: Datastar 32,434 on 1 vCPU, 63,484 on 2 vCPUs.](rps-256-cache-on.svg)

With the page cache on, Go is a separate panel on its own scale (0–80,000, a dashed line marks
12,000, where the Bun and Node.js scale ends), so the Bun and Node.js bars are not squashed.

The charts' numbers, requests per second:

**Bun**

| vCPUs | Cache | Datastar | Remix |
| ---: | --- | ---: | ---: |
| 1 | off | 762 | 497 |
| 1 | on | 9,721 | 10,635 |
| 2 | off | 762 | 1,000 |
| 2 | on | 11,182 | 10,690 |

**Node.js**

| vCPUs | Cache | Datastar | Remix |
| ---: | --- | ---: | ---: |
| 1 | off | 274 | 216 |
| 1 | on | 4,354 | 4,831 |
| 2 | off | 597 | 456 |
| 2 | on | 4,549 | 6,098 |

**Go** (Datastar only)

| vCPUs | Cache | Datastar |
| ---: | --- | ---: |
| 1 | off | 857 |
| 1 | on | 32,434 |
| 2 | off | 1,736 |
| 2 | on | 63,484 |

Regenerate, and check the numbers against the run's data (read only):

```sh
python3 bench/charts-256.py docs/charts results/timing-20261209
```
