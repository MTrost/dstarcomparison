# Benchmark report: timing-20261209

24 server configurations (20 with the page cache set on or off, 4 two-worker runs as shipped); repetitions with data per configuration: 5 (24×) of 5 planned. Numbers and ratios only; the repository's README interprets them.

Sections: 1. Datastar against Remix at 256 connections · 2. Run validity · 3. Per configuration · 4. Paired effects · 5. Browser · 6. Full ramp · 7. Caveats · Data key. Requests per second are successful responses per second; latencies in ms; errors in % of requests.

## 1. Datastar against Remix at 256 connections

Same runtime, same page cache, same vCPUs, one app process, 256 concurrent connections (oha, 15 s per repetition). Median over repetitions (min–max). Ratio = Datastar ÷ Remix, paired by repetition number: above 1, Datastar served more requests per second; for p99, below 1 means Datastar's p99 was lower. †n = repetitions (or pairs) with more than 2 % CPU steal, kept; ‡n = capped, left out (section 2).

### Requests per second (req/s)

| Runtime | vCPUs | Cache | Datastar req/s | Remix req/s | Datastar ÷ Remix |
|---|---|---|---|---|---|
| Bun | 1 | off | 762 (680–778) †1 | 497 (487–511) | 1.54 (1.33–1.57) †1 |
| Bun | 1 | on | 9,721 (8,993–9,948) †1 | 10,635 (10,102–11,171) †1 | 0.93 (0.81–0.97) †2 |
| Bun | 2 | off | 762 (749–789) | 1,000 (909–1,025) †2 | 0.76 (0.73–0.87) †2 |
| Bun | 2 | on | 11,182 (10,589–11,597) †1 | 10,690 (10,316–10,798) | 1.07 (0.99–1.08) †1 |
| Node.js | 1 | off | 274 (252–280) †1 | 216 (199–226) †1 | 1.27 (1.21–1.32) †2 |
| Node.js | 1 | on | 4,354 (4,185–4,588) †2 | 4,831 (4,398–4,985) | 0.92 (0.86–0.99) †2 |
| Node.js | 2 | off | 597 (549–607) †1 | 456 (312–490) †2 | 1.29 (1.24–1.76) †2 |
| Node.js | 2 | on | 4,549 (4,464–4,643) | 6,098 (5,263–8,030) | 0.76 (0.58–0.86) |

### p99 latency (ms)

| Runtime | vCPUs | Cache | Datastar ms | Remix ms | Datastar ÷ Remix |
|---|---|---|---|---|---|
| Bun | 1 | off | 375.5 (366.5–455.1) †1 | 874.7 (848.7–906.5) | 0.42 (0.41–0.54) †1 |
| Bun | 1 | on | 159.1 (95.9–206.6) †1 | 69.2 (64.4–77.2) †1 | 2.30 (1.24–3.01) †2 |
| Bun | 2 | off | 380.6 (362.6–416.2) | 488.5 (457.6–517.5) †2 | 0.81 (0.70–0.85) †2 |
| Bun | 2 | on | 54.5 (49.8–59.4) †1 | 68.9 (62.4–75.0) | 0.77 (0.74–0.87) †1 |
| Node.js | 1 | off | 7,430.4 (7,390.7–8,212.1) †1 | 10,259.8 (10,169.5–10,404.8) †1 | 0.73 (0.71–0.80) †2 |
| Node.js | 1 | on | 87.0 (62.2–237.1) †2 | 321.2 (304.9–374.0) | 0.28 (0.20–0.63) †2 |
| Node.js | 2 | off | 5,753.3 (5,633.5–6,290.9) †1 | 5,125.8 (4,000.5–9,185.1) †2 | 1.12 (0.68–1.41) †2 |
| Node.js | 2 | on | 66.5 (59.8–76.3) | 132.8 (39.7–174.0) | 0.46 (0.44–1.58) |

Takeaways, from the median ratios above:

- Requests per second: Datastar served more in 4 of 8 matched configurations (Bun, 1 vCPU, cache off; Bun, 2 vCPUs, cache on; Node.js, 1 vCPU, cache off; Node.js, 2 vCPUs, cache off), Remix in 4 (Bun, 1 vCPU, cache on; Bun, 2 vCPUs, cache off; Node.js, 1 vCPU, cache on; Node.js, 2 vCPUs, cache on).
- p99 latency: Datastar's was lower in 6 of 8 (Bun, 1 vCPU, cache off; Bun, 2 vCPUs, cache off; Bun, 2 vCPUs, cache on; Node.js, 1 vCPU, cache off; Node.js, 1 vCPU, cache on; Node.js, 2 vCPUs, cache on).
- Errors: 0.00 % in every repetition of these configurations.

### Every app at 256 connections

One app process, every page-cache and vCPU setting, Datastar on Go included. Median over repetitions (min–max).

| App | vCPUs | Cache | Req/s | p99 ms |
|---|---|---|---|---|
| Datastar on Bun | 1 | off | 762 (680–778) †1 | 375.5 (366.5–455.1) †1 |
| Datastar on Bun | 1 | on | 9,721 (8,993–9,948) †1 | 159.1 (95.9–206.6) †1 |
| Datastar on Bun | 2 | off | 762 (749–789) | 380.6 (362.6–416.2) |
| Datastar on Bun | 2 | on | 11,182 (10,589–11,597) †1 | 54.5 (49.8–59.4) †1 |
| Remix on Bun | 1 | off | 497 (487–511) | 874.7 (848.7–906.5) |
| Remix on Bun | 1 | on | 10,635 (10,102–11,171) †1 | 69.2 (64.4–77.2) †1 |
| Remix on Bun | 2 | off | 1,000 (909–1,025) †2 | 488.5 (457.6–517.5) †2 |
| Remix on Bun | 2 | on | 10,690 (10,316–10,798) | 68.9 (62.4–75.0) |
| Datastar on Node.js | 1 | off | 274 (252–280) †1 | 7,430.4 (7,390.7–8,212.1) †1 |
| Datastar on Node.js | 1 | on | 4,354 (4,185–4,588) †2 | 87.0 (62.2–237.1) †2 |
| Datastar on Node.js | 2 | off | 597 (549–607) †1 | 5,753.3 (5,633.5–6,290.9) †1 |
| Datastar on Node.js | 2 | on | 4,549 (4,464–4,643) | 66.5 (59.8–76.3) |
| Remix on Node.js | 1 | off | 216 (199–226) †1 | 10,259.8 (10,169.5–10,404.8) †1 |
| Remix on Node.js | 1 | on | 4,831 (4,398–4,985) | 321.2 (304.9–374.0) |
| Remix on Node.js | 2 | off | 456 (312–490) †2 | 5,125.8 (4,000.5–9,185.1) †2 |
| Remix on Node.js | 2 | on | 6,098 (5,263–8,030) | 132.8 (39.7–174.0) |
| Datastar on Go | 1 | off | 857 (830–904) †2 | 454.2 (423.4–1,861.0) †2 |
| Datastar on Go | 1 | on | 32,434 (27,099–33,278) | 16.4 (15.9–19.3) |
| Datastar on Go | 2 | off | 1,736 (1,717–1,794) †1 | 183.3 (162.2–186.3) †1 |
| Datastar on Go | 2 | on | 63,484 (53,501–65,239) | 11.7 (11.6–14.0) |

Errors: 0.00 % in every repetition of every app above at 256 connections.

## 2. Run validity

A level is one repetition of one configuration at one number of connections. **Capped** (‡): the load generator was saturated, oha failed or the store changed during the level; capped levels are left out of every number and counted where they would have been. **Noisy** (†): more than 2 % CPU steal on the app or load-generator vCPUs; kept and counted. In the tables, †n / ‡n after a cell = how many repetitions (or pairs) behind it were noisy / capped.

### Repetitions

120 runs recorded, 0 failed; 5 repetitions planned per configuration.

| App | vCPUs | Workers | Cache | As shipped | OK runs | Used |
|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | no | 5 | 5 |
| Datastar on Bun | 1 | 1 | on | yes | 5 | 5 |
| Remix on Bun | 1 | 1 | off | yes | 5 | 5 |
| Remix on Bun | 1 | 1 | on | no | 5 | 5 |
| Datastar on Node.js | 1 | 1 | off | no | 5 | 5 |
| Datastar on Node.js | 1 | 1 | on | yes | 5 | 5 |
| Remix on Node.js | 1 | 1 | off | yes | 5 | 5 |
| Remix on Node.js | 1 | 1 | on | no | 5 | 5 |
| Datastar on Go | 1 | 1 | off | no | 5 | 5 |
| Datastar on Go | 1 | 1 | on | yes | 5 | 5 |
| Datastar on Bun | 2 | 1 | off | no | 5 | 5 |
| Datastar on Bun | 2 | 1 | on | yes | 5 | 5 |
| Remix on Bun | 2 | 1 | off | yes | 5 | 5 |
| Remix on Bun | 2 | 1 | on | no | 5 | 5 |
| Datastar on Node.js | 2 | 1 | off | no | 5 | 5 |
| Datastar on Node.js | 2 | 1 | on | yes | 5 | 5 |
| Remix on Node.js | 2 | 1 | off | yes | 5 | 5 |
| Remix on Node.js | 2 | 1 | on | no | 5 | 5 |
| Datastar on Go | 2 | 1 | off | no | 5 | 5 |
| Datastar on Go | 2 | 1 | on | yes | 5 | 5 |
| Datastar on Bun | 2 | 2 | on | yes | 5 | 5 |
| Remix on Bun | 2 | 2 | off | yes | 5 | 5 |
| Datastar on Node.js | 2 | 2 | on | yes | 5 | 5 |
| Remix on Node.js | 2 | 2 | off | yes | 5 | 5 |

### Flags

Share of levels (every repetition × number of connections) with each mark. Noisy = CPU steal > 2 %. No level had: load generator saturated, store changed during the level, process count changed, oha failed. oha never hit its own open-file limit ("Too many open files").

| App | vCPUs | Workers | Cache | Levels | Noisy | Capped |
|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 30 | 33% | 0% |
| Datastar on Bun | 1 | 1 | on | 30 | 17% | 0% |
| Remix on Bun | 1 | 1 | off | 30 | 13% | 0% |
| Remix on Bun | 1 | 1 | on | 30 | 20% | 0% |
| Datastar on Node.js | 1 | 1 | off | 30 | 17% | 0% |
| Datastar on Node.js | 1 | 1 | on | 30 | 30% | 0% |
| Remix on Node.js | 1 | 1 | off | 30 | 20% | 0% |
| Remix on Node.js | 1 | 1 | on | 30 | 23% | 0% |
| Datastar on Go | 1 | 1 | off | 30 | 27% | 0% |
| Datastar on Go | 1 | 1 | on | 30 | 23% | 0% |
| Datastar on Bun | 2 | 1 | off | 30 | 0% | 0% |
| Datastar on Bun | 2 | 1 | on | 30 | 7% | 0% |
| Remix on Bun | 2 | 1 | off | 30 | 27% | 0% |
| Remix on Bun | 2 | 1 | on | 30 | 7% | 0% |
| Datastar on Node.js | 2 | 1 | off | 30 | 17% | 0% |
| Datastar on Node.js | 2 | 1 | on | 30 | 3% | 0% |
| Remix on Node.js | 2 | 1 | off | 30 | 37% | 0% |
| Remix on Node.js | 2 | 1 | on | 30 | 10% | 0% |
| Datastar on Go | 2 | 1 | off | 30 | 10% | 0% |
| Datastar on Go | 2 | 1 | on | 30 | 37% | 0% |
| Datastar on Bun | 2 | 2 | on | 30 | 17% | 0% |
| Remix on Bun | 2 | 2 | off | 30 | 20% | 0% |
| Datastar on Node.js | 2 | 2 | on | 30 | 10% | 0% |
| Remix on Node.js | 2 | 2 | off | 30 | 43% | 0% |

### Load generator and CPU steal

Load generator busy: the most, over all levels, of the load-generator vCPUs (4-7) in use. Steal: share of time the hypervisor took from the vCPUs, over all levels.

| App | vCPUs | Workers | Cache | Load gen. busy, max % | App steal, median % | App steal, max % | Load gen. steal, max % |
|---|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 1.9 | 1.38 | 8.34 | 0.41 |
| Datastar on Bun | 1 | 1 | on | 8.2 | 1.28 | 8.55 | 5.92 |
| Remix on Bun | 1 | 1 | off | 1.7 | 1.28 | 2.76 | 0.18 |
| Remix on Bun | 1 | 1 | on | 9.5 | 1.44 | 4.19 | 1.62 |
| Datastar on Node.js | 1 | 1 | off | 1.2 | 1.15 | 4.81 | 0.21 |
| Datastar on Node.js | 1 | 1 | on | 4.0 | 1.43 | 4.19 | 1.10 |
| Remix on Node.js | 1 | 1 | off | 1.1 | 1.42 | 3.29 | 0.18 |
| Remix on Node.js | 1 | 1 | on | 4.2 | 1.28 | 2.89 | 0.64 |
| Datastar on Go | 1 | 1 | off | 2.6 | 1.42 | 11.73 | 1.33 |
| Datastar on Go | 1 | 1 | on | 21.8 | 1.59 | 3.57 | 3.38 |
| Datastar on Bun | 2 | 1 | off | 1.8 | 0.70 | 1.48 | 0.23 |
| Datastar on Bun | 2 | 1 | on | 8.9 | 0.94 | 2.18 | 1.38 |
| Remix on Bun | 2 | 1 | off | 2.2 | 1.44 | 3.65 | 0.88 |
| Remix on Bun | 2 | 1 | on | 8.7 | 0.70 | 3.08 | 2.27 |
| Datastar on Node.js | 2 | 1 | off | 2.0 | 0.95 | 2.82 | 0.38 |
| Datastar on Node.js | 2 | 1 | on | 4.1 | 0.66 | 2.25 | 0.86 |
| Remix on Node.js | 2 | 1 | off | 2.0 | 1.64 | 7.19 | 1.69 |
| Remix on Node.js | 2 | 1 | on | 6.6 | 0.93 | 2.19 | 1.37 |
| Datastar on Go | 2 | 1 | off | 2.9 | 1.04 | 3.22 | 0.64 |
| Datastar on Go | 2 | 1 | on | 40.6 | 1.71 | 4.43 | 2.36 |
| Datastar on Bun | 2 | 2 | on | 15.6 | 1.42 | 3.56 | 1.57 |
| Remix on Bun | 2 | 2 | off | 2.2 | 1.25 | 2.56 | 0.54 |
| Datastar on Node.js | 2 | 2 | on | 8.1 | 0.85 | 3.38 | 1.57 |
| Remix on Node.js | 2 | 2 | off | 1.7 | 1.83 | 5.33 | 1.51 |

### Errors at the highest loads

Errors (%) at 1,024 and 2,048 connections, median (min–max) over repetitions.

| App | vCPUs | Workers | Cache | Errors % @1,024 | Errors % @2,048 |
|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 0.00 | 0.00 |
| Datastar on Bun | 1 | 1 | on | 0.00 | 0.00 |
| Remix on Bun | 1 | 1 | off | 0.00 | 0.00 |
| Remix on Bun | 1 | 1 | on | 0.00 | 0.00 |
| Datastar on Node.js | 1 | 1 | off | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) |
| Datastar on Node.js | 1 | 1 | on | 0.05 (0.00–0.39) | 0.40 (0.31–1.98) |
| Remix on Node.js | 1 | 1 | off | 0.81 (0.00–2.64) | 5.48 (0.00–30.59) |
| Remix on Node.js | 1 | 1 | on | 0.03 (0.00–0.04) | 1.11 (0.02–1.44) |
| Datastar on Go | 1 | 1 | off | 0.00 | 0.00 |
| Datastar on Go | 1 | 1 | on | 0.00 | 0.00 |
| Datastar on Bun | 2 | 1 | off | 0.00 | 0.00 |
| Datastar on Bun | 2 | 1 | on | 0.00 | 0.00 |
| Remix on Bun | 2 | 1 | off | 0.00 | 0.00 |
| Remix on Bun | 2 | 1 | on | 0.00 | 0.00 |
| Datastar on Node.js | 2 | 1 | off | 0.00 (0.00–0.64) | 2.02 (0.00–7.96) |
| Datastar on Node.js | 2 | 1 | on | 0.00 | 1.36 (0.68–1.52) |
| Remix on Node.js | 2 | 1 | off | 0.00 | 0.00 (0.00–1.76) |
| Remix on Node.js | 2 | 1 | on | 0.00 (0.00–0.13) | 0.28 (0.13–1.00) |
| Datastar on Go | 2 | 1 | off | 0.00 | 0.00 |
| Datastar on Go | 2 | 1 | on | 0.00 | 0.00 |
| Datastar on Bun | 2 | 2 | on | 0.00 | 0.00 |
| Remix on Bun | 2 | 2 | off | 0.00 | 0.00 |
| Datastar on Node.js | 2 | 2 | on | 0.00 | 0.00 |
| Remix on Node.js | 2 | 2 | off | 0.00 | 0.00 |

### Were the app vCPUs busy?

Busy share of each app vCPU (1.00 = busy the whole level; two vCPUs: first / second), median over repetitions, at each repetition's best level and at 256 and 1,024 connections (capped levels left out).

| App | vCPUs | Workers | Cache | Best level | @256 | @1,024 |
|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 0.99 | 0.99 | 0.99 |
| Datastar on Bun | 1 | 1 | on | 0.99 | 0.99 | 0.99 |
| Remix on Bun | 1 | 1 | off | 0.99 | 0.99 | 0.99 |
| Remix on Bun | 1 | 1 | on | 0.99 | 0.99 | 0.99 |
| Datastar on Node.js | 1 | 1 | off | 0.98 | 0.99 | 0.99 |
| Datastar on Node.js | 1 | 1 | on | 0.99 | 0.99 | 0.99 |
| Remix on Node.js | 1 | 1 | off | 0.98 | 0.99 | 0.99 |
| Remix on Node.js | 1 | 1 | on | 0.99 | 0.99 | 0.99 |
| Datastar on Go | 1 | 1 | off | 0.99 | 0.99 | 0.99 |
| Datastar on Go | 1 | 1 | on | 0.98 | 0.98 | 0.98 |
| Datastar on Bun | 2 | 1 | off | 0.97 / 0.06 | 0.97 / 0.05 | 0.97 / 0.05 |
| Datastar on Bun | 2 | 1 | on | 0.09 / 0.96 | 0.27 / 0.83 | 0.10 / 0.96 |
| Remix on Bun | 2 | 1 | off | 0.88 / 0.86 | 0.92 / 0.92 | 0.95 / 0.94 |
| Remix on Bun | 2 | 1 | on | 0.95 / 0.11 | 0.80 / 0.34 | 0.87 / 0.25 |
| Datastar on Node.js | 2 | 1 | off | 0.88 / 0.86 | 0.82 / 0.83 | 0.79 / 0.80 |
| Datastar on Node.js | 2 | 1 | on | 0.99 / 0.03 | 0.30 / 0.73 | 0.99 / 0.02 |
| Remix on Node.js | 2 | 1 | off | 0.84 / 0.81 | 0.92 / 0.91 | 0.93 / 0.94 |
| Remix on Node.js | 2 | 1 | on | 0.62 / 0.58 | 0.59 / 0.47 | 0.65 / 0.53 |
| Datastar on Go | 2 | 1 | off | 0.98 / 0.98 | 0.99 / 0.99 | 0.99 / 0.99 |
| Datastar on Go | 2 | 1 | on | 0.93 / 0.93 | 0.90 / 0.90 | 0.88 / 0.87 |
| Datastar on Bun | 2 | 2 | on | 0.98 / 0.98 | 0.99 / 0.98 | 0.99 / 0.99 |
| Remix on Bun | 2 | 2 | off | 0.99 / 0.99 | 0.99 / 0.99 | 0.99 / 0.99 |
| Datastar on Node.js | 2 | 2 | on | 0.99 / 0.98 | 0.99 / 0.99 | 0.99 / 0.99 |
| Remix on Node.js | 2 | 2 | off | 0.99 / 0.99 | 0.99 / 0.99 | 0.99 / 0.99 |

### vCPU probe

bench/vcpu-probe.sh: capacity of the two app vCPUs (0,2) relative to one of them (a CPU-bound loop; 2.00 = twice one vCPU), with the load-generator vCPUs idle and busy, before and after each repetition.

| Repetition | When | Load gen. idle | Load gen. busy |
|---|---|---|---|
| 1 | before | 2 | 1.96 |
| 1 | after | 2 | 1.85 |
| 2 | before | 2 | 1.99 |
| 2 | after | 1.99 | 1.98 |
| 3 | before | 1.98 | 2.16 |
| 3 | after | 1.81 | 2.03 |
| 4 | before | 1.95 | 2.01 |
| 4 | after | 2.02 | 2.01 |
| 5 | before | 1.95 | 1.95 |
| 5 | after | 2 | 1.96 |

## 3. Per configuration

Median over repetitions (min–max). Peak: each repetition's best level (most requests per second among its levels that are not capped); "peak at" counts how often each number of connections was the best. Memory is in section 4 (e).

### Throughput (req/s)

| App | vCPUs | Workers | Cache | Peak | Peak at (connections) | @256 | @1,024 |
|---|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 767 (749–785) †1 | 16 (×3), 64, 256 | 762 (680–778) †1 | 720 (690–766) †1 |
| Datastar on Bun | 1 | 1 | on | 10,809 (10,509–11,158) †1 | 64 (×4), 1,024 | 9,721 (8,993–9,948) †1 | 10,121 (9,804–10,891) |
| Remix on Bun | 1 | 1 | off | 552 (546–557) | 16 (×4), 64 | 497 (487–511) | 450 (446–471) †1 |
| Remix on Bun | 1 | 1 | on | 11,381 (11,136–11,595) †1 | 64 (×3), 16 (×2) | 10,635 (10,102–11,171) †1 | 10,885 (10,452–11,342) †1 |
| Datastar on Node.js | 1 | 1 | off | 503 (457–506) †2 | 1 (×5) | 274 (252–280) †1 | 262 (257–268) |
| Datastar on Node.js | 1 | 1 | on | 4,600 (4,482–4,799) | 16 (×3), 64 (×2) | 4,354 (4,185–4,588) †2 | 4,313 (4,119–4,679) †2 |
| Remix on Node.js | 1 | 1 | off | 438 (430–442) †1 | 1 (×5) | 216 (199–226) †1 | 204 (203–212) †1 |
| Remix on Node.js | 1 | 1 | on | 5,735 (5,459–5,889) †1 | 16 (×5) | 4,831 (4,398–4,985) | 4,614 (4,149–4,723) †1 |
| Datastar on Go | 1 | 1 | off | 896 (870–937) | 1 (×2), 64 (×2), 16 | 857 (830–904) †2 | 864 (673–884) †1 |
| Datastar on Go | 1 | 1 | on | 36,279 (35,881–36,931) | 16 (×4), 64 | 32,434 (27,099–33,278) | 26,977 (25,115–28,510) †2 |
| Datastar on Bun | 2 | 1 | off | 767 (756–802) | 64 (×4), 1,024 | 762 (749–789) | 756 (749–796) |
| Datastar on Bun | 2 | 1 | on | 11,946 (10,938–12,051) | 1,024 (×3), 16, 2,048 | 11,182 (10,589–11,597) †1 | 11,946 (10,593–12,051) |
| Remix on Bun | 2 | 1 | off | 1,046 (979–1,077) †1 | 64 (×3), 16, 256 | 1,000 (909–1,025) †2 | 931 (854–999) †2 |
| Remix on Bun | 2 | 1 | on | 12,126 (10,690–12,586) | 16 (×4), 256 | 10,690 (10,316–10,798) | 10,376 (8,802–10,778) |
| Datastar on Node.js | 2 | 1 | off | 781 (702–797) †1 | 16 (×5) | 597 (549–607) †1 | 643 (565–661) †1 |
| Datastar on Node.js | 2 | 1 | on | 4,657 (4,566–4,775) | 16 (×3), 1,024 (×2) | 4,549 (4,464–4,643) | 4,479 (4,414–4,657) |
| Remix on Node.js | 2 | 1 | off | 682 (501–691) †2 | 16 (×5) | 456 (312–490) †2 | 480 (344–503) †2 |
| Remix on Node.js | 2 | 1 | on | 6,810 (5,952–8,308) | 16 (×4), 64 | 6,098 (5,263–8,030) | 5,636 (5,397–7,357) †1 |
| Datastar on Go | 2 | 1 | off | 1,822 (1,736–1,863) †1 | 16 (×4), 256 | 1,736 (1,717–1,794) †1 | 1,721 (1,712–1,774) |
| Datastar on Go | 2 | 1 | on | 68,836 (59,335–69,528) †1 | 64 (×4), 256 | 63,484 (53,501–65,239) | 50,094 (44,256–51,428) †2 |
| Datastar on Bun | 2 | 2 | on | 22,108 (21,696–23,009) | 16 (×2), 64, 256, 2,048 | 21,696 (20,011–21,805) †1 | 21,503 (19,978–22,122) †1 |
| Remix on Bun | 2 | 2 | off | 1,104 (1,077–1,114) | 64 (×4), 16 | 999 (918–1,035) †1 | 945 (914–965) †1 |
| Datastar on Node.js | 2 | 2 | on | 9,265 (8,982–9,292) | 64 (×3), 16, 2,048 | 8,943 (8,694–9,143) | 8,926 (8,866–9,029) |
| Remix on Node.js | 2 | 2 | off | 592 (585–802) †2 | 16 (×5) | 462 (460–486) †2 | 418 (385–441) †3 |

### Latency and errors

p99 latency in ms; errors in %.

| App | vCPUs | Workers | Cache | p99 ms @256 | p99 ms @1,024 | Errors % @1,024 | Errors % @2,048 |
|---|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 375.5 (366.5–455.1) †1 | 1,487.5 (1,372.8–1,621.8) †1 | 0.00 †1 | 0.00 †4 |
| Datastar on Bun | 1 | 1 | on | 159.1 (95.9–206.6) †1 | 421.0 (189.7–764.9) | 0.00 | 0.00 †3 |
| Remix on Bun | 1 | 1 | off | 874.7 (848.7–906.5) | 3,416.1 (2,900.8–3,718.9) †1 | 0.00 †1 | 0.00 †1 |
| Remix on Bun | 1 | 1 | on | 69.2 (64.4–77.2) †1 | 175.2 (156.4–330.8) †1 | 0.00 †1 | 0.00 |
| Datastar on Node.js | 1 | 1 | off | 7,430.4 (7,390.7–8,212.1) †1 | 6,557.9 (4,301.6–7,076.5) | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) †2 |
| Datastar on Node.js | 1 | 1 | on | 87.0 (62.2–237.1) †2 | 118.7 (104.9–267.8) †2 | 0.05 (0.00–0.39) †2 | 0.40 (0.31–1.98) †3 |
| Remix on Node.js | 1 | 1 | off | 10,259.8 (10,169.5–10,404.8) †1 | 9,701.4 (9,061.1–10,260.7) †1 | 0.81 (0.00–2.64) †1 | 5.48 (0.00–30.59) †1 |
| Remix on Node.js | 1 | 1 | on | 321.2 (304.9–374.0) | 376.1 (367.9–450.7) †1 | 0.03 (0.00–0.04) †1 | 1.11 (0.02–1.44) †3 |
| Datastar on Go | 1 | 1 | off | 454.2 (423.4–1,861.0) †2 | 1,941.5 (1,465.4–4,914.5) †1 | 0.00 †1 | 0.00 †1 |
| Datastar on Go | 1 | 1 | on | 16.4 (15.9–19.3) | 57.6 (55.5–67.1) †2 | 0.00 †2 | 0.00 †2 |
| Datastar on Bun | 2 | 1 | off | 380.6 (362.6–416.2) | 1,446.5 (1,411.1–1,489.2) | 0.00 | 0.00 |
| Datastar on Bun | 2 | 1 | on | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 †1 |
| Remix on Bun | 2 | 1 | off | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †1 |
| Remix on Bun | 2 | 1 | on | 68.9 (62.4–75.0) | 256.9 (205.6–341.6) | 0.00 | 0.00 |
| Datastar on Node.js | 2 | 1 | off | 5,753.3 (5,633.5–6,290.9) †1 | 1,617.0 (875.0–5,410.2) †1 | 0.00 (0.00–0.64) †1 | 2.02 (0.00–7.96) †1 |
| Datastar on Node.js | 2 | 1 | on | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 1.36 (0.68–1.52) |
| Remix on Node.js | 2 | 1 | off | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 |
| Remix on Node.js | 2 | 1 | on | 132.8 (39.7–174.0) | 212.2 (198.8–232.6) †1 | 0.00 (0.00–0.13) †1 | 0.28 (0.13–1.00) |
| Datastar on Go | 2 | 1 | off | 183.3 (162.2–186.3) †1 | 634.5 (621.0–647.6) | 0.00 | 0.00 |
| Datastar on Go | 2 | 1 | on | 11.7 (11.6–14.0) | 38.2 (34.7–41.2) †2 | 0.00 †2 | 0.00 †1 |
| Datastar on Bun | 2 | 2 | on | 36.5 (35.5–37.0) †1 | 103.2 (83.4–116.5) †1 | 0.00 †1 | 0.00 †1 |
| Remix on Bun | 2 | 2 | off | 476.8 (456.1–583.8) †1 | 1,859.6 (1,663.5–1,959.3) †1 | 0.00 †1 | 0.00 |
| Datastar on Node.js | 2 | 2 | on | 41.2 (37.0–47.6) | 88.5 (85.1–93.5) | 0.00 | 0.00 †1 |
| Remix on Node.js | 2 | 2 | off | 3,182.3 (2,630.0–3,221.0) †2 | 10,019.0 (9,681.4–10,111.3) †3 | 0.00 †3 | 0.00 †3 |

## 4. Paired effects

Each cell: one configuration ÷ another, per repetition pair (same repetition number), median (min–max) over the pairs. Requests per second above 1: the first named served more; p99 above 1: its p99 latency was higher.

### (a) Runtime: Bun ÷ Node.js, same framework, page cache and vCPUs

5 repetition pairs behind each cell.

Requests per second, ratio:

| Framework | vCPUs | Cache | Peak | @256 | @1,024 |
|---|---|---|---|---|---|
| Datastar | 1 | off | 1.53 (1.49–1.72) †3 | 2.80 (2.43–3.02) †2 | 2.74 (2.68–2.86) †1 |
| Datastar | 1 | on | 2.33 (2.30–2.41) †1 | 2.17 (2.10–2.33) †3 | 2.36 (2.10–2.61) †2 |
| Remix | 1 | off | 1.26 (1.25–1.28) †1 | 2.37 (2.19–2.45) †1 | 2.21 (2.12–2.25) †1 |
| Remix | 1 | on | 1.98 (1.94–2.08) †2 | 2.19 (2.09–2.42) †1 | 2.42 (2.24–2.62) †2 |
| Datastar | 2 | off | 1.02 (0.96–1.13) †1 | 1.29 (1.24–1.43) †1 | 1.19 (1.15–1.33) †1 |
| Datastar | 2 | on | 2.50 (2.33–2.59) | 2.42 (2.36–2.50) †1 | 2.58 (2.40–2.67) |
| Remix | 2 | off | 1.55 (1.51–1.96) †2 | 2.12 (2.02–3.15) †2 | 1.94 (1.79–2.62) †2 |
| Remix | 2 | on | 1.73 (1.39–2.09) | 1.73 (1.30–2.04) | 1.60 (1.34–1.93) †1 |

p99 latency, ratio:

| Framework | vCPUs | Cache | @256 | @1,024 |
|---|---|---|---|---|
| Datastar | 1 | off | 0.05 (0.05–0.06) †2 | 0.22 (0.21–0.36) †1 |
| Datastar | 1 | on | 1.83 (0.40–3.11) †3 | 2.67 (0.71–7.28) †2 |
| Remix | 1 | off | 0.09 (0.08–0.09) †1 | 0.37 (0.28–0.38) †1 |
| Remix | 1 | on | 0.21 (0.21–0.23) †1 | 0.44 (0.37–0.90) †2 |
| Datastar | 2 | off | 0.07 (0.06–0.07) †1 | 0.91 (0.28–1.62) †1 |
| Datastar | 2 | on | 0.83 (0.65–0.95) †1 | 1.58 (1.18–1.71) |
| Remix | 2 | off | 0.09 (0.05–0.12) †2 | 0.29 (0.14–0.33) †2 |
| Remix | 2 | on | 0.52 (0.38–1.86) | 1.17 (1.02–1.47) †1 |

### (b) Page cache: on ÷ off, same app and vCPUs

5 repetition pairs behind each cell.

Requests per second, ratio:

| App | vCPUs | Peak | @256 | @1,024 |
|---|---|---|---|---|
| Datastar on Bun | 1 | 14.03 (13.77–14.78) †2 | 12.79 (11.80–14.30) †1 | 14.05 (13.62–15.78) †1 |
| Remix on Bun | 1 | 20.73 (20.10–21.01) †1 | 21.48 (20.33–22.94) †1 | 23.66 (22.49–25.32) †2 |
| Datastar on Node.js | 1 | 9.15 (8.93–10.50) †2 | 16.03 (15.31–16.62) †2 | 16.68 (15.37–18.00) †2 |
| Remix on Node.js | 1 | 13.06 (12.60–13.45) †2 | 22.26 (19.46–24.34) †1 | 22.42 (20.34–22.86) †2 |
| Datastar on Go | 1 | 40.83 (38.72–41.24) | 36.29 (31.62–40.09) †2 | 31.22 (29.90–37.95) †2 |
| Datastar on Bun | 2 | 14.90 (14.26–15.92) | 14.17 (13.49–15.48) †1 | 15.01 (14.14–15.92) |
| Remix on Bun | 2 | 11.69 (10.89–11.88) †1 | 10.75 (10.21–11.35) †2 | 11.18 (9.28–12.62) †2 |
| Datastar on Node.js | 2 | 6.04 (5.90–6.50) †1 | 7.67 (7.62–8.13) †1 | 7.23 (6.77–7.90) †1 |
| Remix on Node.js | 2 | 10.35 (8.73–15.30) †2 | 13.25 (11.54–22.95) †2 | 11.84 (11.19–21.12) †3 |
| Datastar on Go | 2 | 37.32 (32.57–39.65) †2 | 35.66 (31.16–36.80) †1 | 28.55 (25.85–29.11) †2 |

p99 latency, ratio:

| App | vCPUs | @256 | @1,024 |
|---|---|---|---|
| Datastar on Bun | 1 | 0.43 (0.21–0.55) †1 | 0.29 (0.12–0.50) †1 |
| Remix on Bun | 1 | 0.08 (0.07–0.09) †1 | 0.05 (0.04–0.11) †2 |
| Datastar on Node.js | 1 | 0.01 (0.01–0.03) †2 | 0.02 (0.01–0.04) †2 |
| Remix on Node.js | 1 | 0.03 (0.03–0.04) †1 | 0.04 (0.04–0.05) †2 |
| Datastar on Go | 1 | 0.04 (0.01–0.04) †2 | 0.03 (0.01–0.04) †2 |
| Datastar on Bun | 2 | 0.14 (0.13–0.16) †1 | 0.11 (0.10–0.11) |
| Remix on Bun | 2 | 0.14 (0.13–0.16) †2 | 0.15 (0.11–0.19) †2 |
| Datastar on Node.js | 2 | 0.01 †1 | 0.08 (0.02–0.11) †1 |
| Remix on Node.js | 2 | 0.03 (0.01–0.03) †2 | 0.03 (0.02–0.04) †3 |
| Datastar on Go | 2 | 0.07 (0.06–0.08) †1 | 0.06 †2 |

### (c) vCPUs: 2 ÷ 1, same app and page cache

5 repetition pairs behind each cell.

Requests per second, ratio:

| App | Cache | Peak | @256 | @1,024 |
|---|---|---|---|---|
| Datastar on Bun | off | 1.01 (0.96–1.06) †1 | 0.99 (0.99–1.15) †1 | 1.06 (0.98–1.11) †1 |
| Datastar on Bun | on | 1.08 (1.02–1.15) †1 | 1.12 (1.09–1.25) †1 | 1.18 (0.98–1.23) |
| Remix on Bun | off | 1.90 (1.76–1.97) †1 | 2.01 (1.84–2.10) †2 | 2.01 (1.86–2.22) †2 |
| Remix on Bun | on | 1.07 (0.92–1.12) †1 | 1.00 (0.94–1.06) †1 | 0.91 (0.83–1.00) †1 |
| Datastar on Node.js | off | 1.57 (1.40–1.71) †3 | 2.18 (1.96–2.41) †2 | 2.44 (2.20–2.52) †1 |
| Datastar on Node.js | on | 1.02 (0.97–1.05) | 1.04 (0.99–1.11) †2 | 1.04 (1.00–1.09) †2 |
| Remix on Node.js | off | 1.55 (1.14–1.60) †2 | 2.10 (1.44–2.46) †3 | 2.35 (1.69–2.37) †2 |
| Remix on Node.js | on | 1.21 (1.04–1.52) †1 | 1.36 (1.09–1.66) | 1.36 (1.16–1.60) †2 |
| Datastar on Go | off | 2.02 (1.94–2.09) †1 | 2.02 (1.96–2.09) †2 | 2.01 (1.95–2.56) †1 |
| Datastar on Go | on | 1.86 (1.65–1.92) †1 | 1.97 (1.76–2.23) | 1.82 (1.64–2.05) †3 |

p99 latency, ratio:

| App | Cache | @256 | @1,024 |
|---|---|---|---|
| Datastar on Bun | off | 1.00 (0.91–1.02) †1 | 0.98 (0.92–1.03) †1 |
| Datastar on Bun | on | 0.31 (0.27–0.58) †1 | 0.34 (0.19–0.84) |
| Remix on Bun | off | 0.55 (0.52–0.59) †2 | 0.55 (0.49–0.63) †2 |
| Remix on Bun | on | 0.97 (0.94–1.07) †1 | 1.25 (1.03–1.73) †1 |
| Datastar on Node.js | off | 0.77 (0.69–0.82) †2 | 0.24 (0.13–0.82) †1 |
| Datastar on Node.js | on | 0.88 (0.28–1.08) †2 | 0.80 (0.42–0.90) †2 |
| Remix on Node.js | off | 0.50 (0.39–0.89) †3 | 0.65 (0.63–1.37) †2 |
| Remix on Node.js | on | 0.39 (0.12–0.57) | 0.54 (0.45–0.63) †2 |
| Datastar on Go | off | 0.40 (0.09–0.43) †2 | 0.32 (0.13–0.43) †1 |
| Datastar on Go | on | 0.71 (0.63–0.76) | 0.65 (0.53–0.71) †3 |

Requests per second per busy core: requests per second ÷ busy app cores at each repetition's best level, median per vCPU count, then the paired ratio.

| App | Cache | 1 vCPU | 2 vCPUs | 2 ÷ 1 |
|---|---|---|---|---|
| Datastar on Bun | off | 774 (756–793) †1 | 748 (730–788) | 0.97 (0.92–1.03) †1 |
| Datastar on Bun | on | 10,951 (10,669–11,305) †1 | 11,334 (10,487–11,610) | 1.01 (0.97–1.09) †1 |
| Remix on Bun | off | 557 (551–563) | 606 (535–618) †1 | 1.08 (0.96–1.12) †1 |
| Remix on Bun | on | 11,531 (11,283–11,760) †1 | 11,418 (9,798–11,998) | 0.99 (0.83–1.04) †1 |
| Datastar on Node.js | off | 511 (467–515) †2 | 443 (405–456) †1 | 0.89 (0.79–0.95) †3 |
| Datastar on Node.js | on | 4,661 (4,536–4,852) | 4,588 (4,476–4,709) | 0.99 (0.95–1.00) |
| Remix on Node.js | off | 446 (437–449) †1 | 411 (305–413) †2 | 0.92 (0.68–0.94) †2 |
| Remix on Node.js | on | 5,787 (5,525–5,925) †1 | 5,596 (5,140–8,226) | 0.99 (0.89–1.49) †1 |
| Datastar on Go | off | 916 (901–946) | 925 (879–946) †1 | 1.01 (0.97–1.03) †1 |
| Datastar on Go | on | 37,171 (36,726–37,839) | 37,128 (31,561–37,542) †1 | 0.98 (0.86–1.01) †1 |

### (d) Workers: two ÷ one process, 2 vCPUs, as shipped

Each app with its own default page cache (Datastar on, Remix off).

5 repetition pairs behind each cell.

Requests per second, ratio:

| App | Cache | Peak | @256 | @1,024 |
|---|---|---|---|---|
| Datastar on Bun | on | 1.92 (1.83–2.02) | 1.88 (1.85–2.05) †2 | 1.84 (1.72–1.95) †1 |
| Remix on Bun | off | 1.03 (1.02–1.14) †1 | 0.99 (0.93–1.14) †2 | 1.03 (0.91–1.11) †2 |
| Datastar on Node.js | on | 1.97 (1.92–2.00) | 1.97 (1.91–2.00) | 1.99 (1.92–2.01) |
| Remix on Node.js | off | 0.93 (0.85–1.18) †4 | 1.06 (0.94–1.47) †3 | 0.91 (0.77–1.19) †3 |

p99 latency, ratio:

| App | Cache | @256 | @1,024 |
|---|---|---|---|
| Datastar on Bun | on | 0.66 (0.62–0.71) †2 | 0.68 (0.56–0.73) †1 |
| Remix on Bun | off | 0.96 (0.92–1.19) †2 | 1.01 (0.89–1.07) †2 |
| Datastar on Node.js | on | 0.62 (0.53–0.76) | 0.98 (0.68–1.02) |
| Remix on Node.js | off | 0.61 (0.35–0.80) †3 | 1.53 (0.81–1.65) †3 |

Worker CPU split: each process's share of the store's CPU time during the level, median over repetitions; workers larger first. No worker fell below 30 % in any repetition.

| App | Connections | Workers % | Primary % | Helpers % |
|---|---|---|---|---|
| Datastar on Bun | 256 | 50.1 / 49.9 | 0.0 | 0.0 |
| Datastar on Bun | 1,024 | 50.0 / 50.0 | 0.0 | 0.0 |
| Remix on Bun | 256 | 50.1 / 49.9 | 0.0 | 0.0 |
| Remix on Bun | 1,024 | 50.0 / 50.0 | 0.0 | 0.0 |
| Datastar on Node.js | 256 | 50.0 / 49.8 | 0.1 (0.1–0.2) | 0.1 (0.0–0.1) |
| Datastar on Node.js | 1,024 | 49.9 / 49.6 | 0.4 (0.4–0.5) | 0.0 (0.0–0.1) |
| Remix on Node.js | 256 | 50.4 / 49.5 | 0.2 | 0.0 |
| Remix on Node.js | 1,024 | 50.2 / 49.6 | 0.2 (0.2–0.3) | 0.0 |

### (e) Memory

Peak resident memory in MB: the largest over the levels of a repetition; median (min–max) over repetitions.

| App | vCPUs | Workers | Cache | Memory MB |
|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | off | 90 (87–93) |
| Datastar on Bun | 1 | 1 | on | 343 (335–348) |
| Datastar on Bun | 2 | 1 | off | 92 (87–96) |
| Datastar on Bun | 2 | 1 | on | 370 (323–395) |
| Datastar on Bun | 2 | 2 | on | 639 (625–669) |
| Remix on Bun | 1 | 1 | off | 1,532 (1,477–1,582) |
| Remix on Bun | 1 | 1 | on | 677 (650–686) |
| Remix on Bun | 2 | 1 | off | 1,584 (1,477–1,623) |
| Remix on Bun | 2 | 1 | on | 728 (713–742) |
| Remix on Bun | 2 | 2 | off | 1,572 (1,532–1,672) |
| Datastar on Node.js | 1 | 1 | off | 1,038 (893–1,134) |
| Datastar on Node.js | 1 | 1 | on | 645 (601–717) |
| Datastar on Node.js | 2 | 1 | off | 1,683 (1,412–1,947) |
| Datastar on Node.js | 2 | 1 | on | 571 (546–630) |
| Datastar on Node.js | 2 | 2 | on | 1,234 (1,025–1,256) |
| Remix on Node.js | 1 | 1 | off | 867 (719–957) |
| Remix on Node.js | 1 | 1 | on | 593 (562–599) |
| Remix on Node.js | 2 | 1 | off | 1,208 (1,027–1,396) |
| Remix on Node.js | 2 | 1 | on | 709 (634–877) |
| Remix on Node.js | 2 | 2 | off | 1,169 (1,118–1,222) |
| Datastar on Go | 1 | 1 | off | 136 (132–167) |
| Datastar on Go | 1 | 1 | on | 115 (114–115) |
| Datastar on Go | 2 | 1 | off | 245 (243–246) |
| Datastar on Go | 2 | 1 | on | 119 (118–119) |

## 5. Browser (bench.ts, stores as shipped)

The Remix team's bench.ts (Chrome) measured each store as shipped (Datastar with its page cache on, Remix without one) while oha held the given number of connections on the same store; idle = no load. bench.ts's two site columns both measure this one store; each value pools them. Desktop TTFB and LCP (cold cache): median over 5 routes × 2 columns; mobile LCP and TBT: median over 3 routes × 2 columns; INP: worst = max, median = median of the two columns' values, desktop / mobile; CLS: max over every route, column and device. All times in ms.

### Desktop LCP at a glance (ms)

Median over the five routes; a level that did not complete shows how it ended.

| App | vCPUs | Workers | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|---|---|
| Datastar on Bun | 1 | 1 | 146 | 158 | 158 | 296 |
| Remix on Bun | 1 | 1 | 156 | 238 | 856 | stopped by watchdog |
| Datastar on Node.js | 1 | 1 | 148 | 158 | 462 | stopped by hand |
| Remix on Node.js | 1 | 1 | 160 | 338 | stopped by watchdog | not run |
| Datastar on Go | 1 | 1 | 122 | 126 | 130 | 144 |
| Datastar on Bun | 2 | 1 | 150 | 156 | 178 | 262 |
| Remix on Bun | 2 | 1 | 174 | 186 | 430 | stopped by watchdog |
| Datastar on Node.js | 2 | 1 | 154 | 166 | 356 | stopped by watchdog |
| Remix on Node.js | 2 | 1 | 158 | 264 | 798 | failed |
| Datastar on Go | 2 | 1 | 122 | 172 | 152 | 166 |
| Datastar on Bun | 2 | 2 | 144 | 156 | 162 | 194 |
| Remix on Bun | 2 | 2 | 162 | 186 | 420 | stopped by watchdog |
| Datastar on Node.js | 2 | 2 | 150 | 152 | 198 | 608 |
| Remix on Node.js | 2 | 2 | 172 | 260 | 862 | failed |

### Datastar on Bun · 1 vCPU

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 0.8 | 8.8 | 33.5 | 149.0 |
| Desktop LCP | 146 | 158 | 158 | 296 |
| Mobile LCP | 244 | 240 | 248 | 414 |
| Mobile TBT | 18 | 2 | 26 | 34 |
| INP worst, desktop / mobile | 32 / 32 | 24 / 24 | 24 / 24 | 24 / 24 |
| INP median, desktop / mobile | 18 / 16 | 16 / 16 | 16 / 16 | 16 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Remix on Bun · 1 vCPU

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | stopped by watchdog |
| Desktop TTFB | 3.7 | 109.0 | 649.3 | — |
| Desktop LCP | 156 | 238 | 856 | — |
| Mobile LCP | 236 | 324 | 878 | — |
| Mobile TBT | 26 | 26 | 24 | — |
| INP worst, desktop / mobile | 56 / 32 | 64 / 40 | 48 / 32 | — / — |
| INP median, desktop / mobile | 20 / 16 | 16 / 16 | 16 / 20 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Datastar on Node.js · 1 vCPU

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | stopped by hand |
| Desktop TTFB | 1.1 | 38.0 | 190.4 | — |
| Desktop LCP | 148 | 158 | 462 | — |
| Mobile LCP | 226 | 240 | 420 | — |
| Mobile TBT | 12 | 14 | 12 | — |
| INP worst, desktop / mobile | 24 / 24 | 24 / 24 | 24 / 24 | — / — |
| INP median, desktop / mobile | 16 / 16 | 18 / 16 | 16 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Remix on Node.js · 1 vCPU

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | stopped by watchdog | not run |
| Desktop TTFB | 4.2 | 225.7 | — | — |
| Desktop LCP | 160 | 338 | — | — |
| Mobile LCP | 230 | 596 | — | — |
| Mobile TBT | 32 | 23 | — | — |
| INP worst, desktop / mobile | 56 / 32 | 56 / 56 | — / — | — / — |
| INP median, desktop / mobile | 18 / 16 | 16 / 16 | — / — | — / — |
| CLS max | 0 | 0 | — | — |

### Datastar on Go · 1 vCPU

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 0.3 | 2.2 | 7.9 | 35.0 |
| Desktop LCP | 122 | 126 | 130 | 144 |
| Mobile LCP | 204 | 200 | 210 | 212 |
| Mobile TBT | 19 | 24 | 27 | 34 |
| INP worst, desktop / mobile | 32 / 24 | 24 / 32 | 24 / 24 | 24 / 48 |
| INP median, desktop / mobile | 16 / 16 | 16 / 16 | 16 / 16 | 16 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Datastar on Bun · 2 vCPUs

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 0.7 | 8.7 | 36.2 | 138.8 |
| Desktop LCP | 150 | 156 | 178 | 262 |
| Mobile LCP | 236 | 248 | 256 | 312 |
| Mobile TBT | 2 | 4 | 32 | 6 |
| INP worst, desktop / mobile | 24 / 24 | 24 / 24 | 24 / 24 | 32 / 32 |
| INP median, desktop / mobile | 16 / 16 | 16 / 16 | 16 / 16 | 18 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Remix on Bun · 2 vCPUs

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | stopped by watchdog |
| Desktop TTFB | 3.8 | 65.2 | 269.4 | — |
| Desktop LCP | 174 | 186 | 430 | — |
| Mobile LCP | 234 | 282 | 532 | — |
| Mobile TBT | 32 | 36 | 24 | — |
| INP worst, desktop / mobile | 56 / 40 | 56 / 40 | 64 / 40 | — / — |
| INP median, desktop / mobile | 20 / 16 | 16 / 16 | 16 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Datastar on Node.js · 2 vCPUs

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | stopped by watchdog |
| Desktop TTFB | 1.1 | 38.6 | 150.8 | — |
| Desktop LCP | 154 | 166 | 356 | — |
| Mobile LCP | 220 | 254 | 340 | — |
| Mobile TBT | 10 | 26 | 6 | — |
| INP worst, desktop / mobile | 24 / 24 | 24 / 24 | 24 / 24 | — / — |
| INP median, desktop / mobile | 16 / 16 | 16 / 16 | 18 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Remix on Node.js · 2 vCPUs

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | failed |
| Desktop TTFB | 3.5 | 119.0 | 657.0 | — |
| Desktop LCP | 158 | 264 | 798 | — |
| Mobile LCP | 234 | 326 | 1,138 | — |
| Mobile TBT | 31 | 26 | 24 | — |
| INP worst, desktop / mobile | 56 / 32 | 64 / 40 | 56 / 32 | — / — |
| INP median, desktop / mobile | 20 / 16 | 20 / 16 | 16 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Datastar on Go · 2 vCPUs

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 0.3 | 1.0 | 5.2 | 22.8 |
| Desktop LCP | 122 | 172 | 152 | 166 |
| Mobile LCP | 208 | 238 | 244 | 280 |
| Mobile TBT | 30 | 36 | 47 | 48 |
| INP worst, desktop / mobile | 32 / 32 | 32 / 32 | 32 / 32 | 24 / 40 |
| INP median, desktop / mobile | 16 / 16 | 16 / 20 | 16 / 16 | 16 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Datastar on Bun · 2 vCPUs · 2 workers

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 0.8 | 3.8 | 16.4 | 67.6 |
| Desktop LCP | 144 | 156 | 162 | 194 |
| Mobile LCP | 218 | 262 | 254 | 278 |
| Mobile TBT | 0 | 25 | 34 | 28 |
| INP worst, desktop / mobile | 24 / 24 | 32 / 32 | 24 / 24 | 24 / 32 |
| INP median, desktop / mobile | 16 / 16 | 16 / 16 | 16 / 16 | 16 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Remix on Bun · 2 vCPUs · 2 workers

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | stopped by watchdog |
| Desktop TTFB | 3.8 | 54.2 | 272.3 | — |
| Desktop LCP | 162 | 186 | 420 | — |
| Mobile LCP | 244 | 278 | 492 | — |
| Mobile TBT | 29 | 40 | 28 | — |
| INP worst, desktop / mobile | 56 / 40 | 56 / 48 | 56 / 40 | — / — |
| INP median, desktop / mobile | 18 / 16 | 20 / 16 | 16 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Datastar on Node.js · 2 vCPUs · 2 workers

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | ok |
| Desktop TTFB | 1.3 | 19.6 | 78.8 | 358.6 |
| Desktop LCP | 150 | 152 | 198 | 608 |
| Mobile LCP | 214 | 242 | 252 | 554 |
| Mobile TBT | 0 | 23 | 1 | 14 |
| INP worst, desktop / mobile | 24 / 24 | 24 / 24 | 24 / 24 | 24 / 32 |
| INP median, desktop / mobile | 20 / 16 | 16 / 16 | 16 / 16 | 20 / 16 |
| CLS max | 0 | 0 | 0 | 0 |

### Remix on Node.js · 2 vCPUs · 2 workers

| Connections | idle | 64 | 256 | 1,024 |
|---|---|---|---|---|
| Result | ok | ok | ok | failed |
| Desktop TTFB | 4.0 | 125.4 | 712.0 | — |
| Desktop LCP | 172 | 260 | 862 | — |
| Mobile LCP | 244 | 328 | 1,422 | — |
| Mobile TBT | 29 | 30 | 23 | — |
| INP worst, desktop / mobile | 56 / 32 | 64 / 40 | 56 / 32 | — / — |
| INP median, desktop / mobile | 20 / 16 | 16 / 16 | 16 / 16 | — / — |
| CLS max | 0 | 0 | 0 | — |

### Levels that did not complete

The first such level of each store; after it, as in the letter, its higher levels were not run.

- Remix on Bun · 1 vCPU, 1,024 connections: stopped by watchdog (bench.ts had not finished after 12 minutes; ended at 12.6 minutes)
- Datastar on Node.js · 1 vCPU, 1,024 connections: stopped by hand (bench.ts had run 38.5 minutes and was ended by hand)
- Remix on Node.js · 1 vCPU, 256 connections: stopped by watchdog (bench.ts had not finished after 12 minutes; ended at 12.4 minutes)
- Remix on Bun · 2 vCPUs, 1,024 connections: stopped by watchdog (bench.ts had not finished after 12 minutes; ended at 12.6 minutes)
- Datastar on Node.js · 2 vCPUs, 1,024 connections: stopped by watchdog (bench.ts had not finished after 12 minutes; ended at 12.6 minutes)
- Remix on Node.js · 2 vCPUs, 1,024 connections: failed (bench.ts reported: page.goto: Timeout 30000ms exceeded.)
- Remix on Bun · 2 vCPUs · 2 workers, 1,024 connections: stopped by watchdog (bench.ts had not finished after 12 minutes; ended at 12.6 minutes)
- Remix on Node.js · 2 vCPUs · 2 workers, 1,024 connections: failed (bench.ts reported: page.goto: Timeout 30000ms exceeded.)
- Every level completed: Datastar on Bun · 1 vCPU; Datastar on Go · 1 vCPU; Datastar on Bun · 2 vCPUs; Datastar on Go · 2 vCPUs; Datastar on Bun · 2 vCPUs · 2 workers; Datastar on Node.js · 2 vCPUs · 2 workers.

## 6. Full ramp (one repetition)

The letter's levels, once per configuration: requests per second, p99 latency and errors at each number of connections. † after the connections: noisy; ‡: capped (left as recorded here). One repetition shows the shape of each curve, not differences between apps.

### Datastar on Bun · 1 vCPU · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 703 | 4.2 | 0.00 |
| 4 | 734 | 13.1 | 0.00 |
| 8 | 730 | 24.1 | 0.00 |
| 16† | 675 | 53.9 | 0.00 |
| 32 | 676 | 71.3 | 0.00 |
| 64 | 684 | 122.5 | 0.00 |
| 128 | 691 | 220.1 | 0.00 |
| 256 | 676 | 436.8 | 0.00 |
| 384 | 690 | 651.2 | 0.00 |
| 512 | 733 | 732.0 | 0.00 |
| 640 | 720 | 928.4 | 0.00 |
| 768 | 730 | 1,096.1 | 0.00 |
| 896 | 737 | 1,258.2 | 0.00 |
| 1,024 | 708 | 1,559.5 | 0.00 |
| 1,280 | 740 | 1,798.4 | 0.00 |
| 1,536 | 738 | 2,190.1 | 0.00 |
| 1,792 | 761 | 2,610.0 | 0.00 |
| 2,048 | 746 | 2,893.0 | 0.00 |

### Datastar on Bun · 1 vCPU · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1† | 7,186 | 0.3 | 0.00 |
| 4† | 9,545 | 2.2 | 0.00 |
| 8 | 10,307 | 4.2 | 0.00 |
| 16† | 8,277 | 11.5 | 0.00 |
| 32 | 9,001 | 22.3 | 0.00 |
| 64 | 9,333 | 40.3 | 0.00 |
| 128 | 10,340 | 50.1 | 0.00 |
| 256† | 9,497 | 91.5 | 0.00 |
| 384 | 9,967 | 120.2 | 0.00 |
| 512 | 9,609 | 185.2 | 0.00 |
| 640 | 9,836 | 186.9 | 0.00 |
| 768 | 10,102 | 206.7 | 0.00 |
| 896 | 10,152 | 226.5 | 0.00 |
| 1,024† | 9,430 | 477.5 | 0.00 |
| 1,280† | 7,741 | 329.8 | 0.00 |
| 1,536 | 9,159 | 657.3 | 0.00 |
| 1,792 | 10,243 | 499.1 | 0.00 |
| 2,048 | 10,195 | 327.6 | 0.00 |

### Remix on Bun · 1 vCPU · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 549 | 5.5 | 0.00 |
| 4 | 489 | 26.9 | 0.00 |
| 8† | 435 | 45.0 | 0.00 |
| 16† | 441 | 81.8 | 0.00 |
| 32† | 459 | 152.2 | 0.00 |
| 64† | 467 | 265.9 | 0.00 |
| 128 | 449 | 524.1 | 0.00 |
| 256† | 430 | 1,015.1 | 0.00 |
| 384 | 477 | 1,395.6 | 0.00 |
| 512 | 467 | 1,896.3 | 0.00 |
| 640 | 458 | 1,889.4 | 0.00 |
| 768 | 452 | 2,541.7 | 0.00 |
| 896 | 462 | 3,069.0 | 0.00 |
| 1,024 | 450 | 3,828.9 | 0.00 |
| 1,280 | 471 | 4,661.0 | 0.00 |
| 1,536 | 455 | 5,484.4 | 0.00 |
| 1,792† | 409 | 8,269.0 | 0.00 |
| 2,048 | 433 | 8,169.4 | 0.00 |

### Remix on Bun · 1 vCPU · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 9,004 | 0.3 | 0.00 |
| 4 | 11,584 | 1.3 | 0.00 |
| 8 | 11,136 | 3.8 | 0.00 |
| 16 | 11,045 | 8.6 | 0.00 |
| 32 | 10,956 | 17.8 | 0.00 |
| 64 | 10,909 | 40.8 | 0.00 |
| 128 | 10,149 | 65.1 | 0.00 |
| 256 | 10,717 | 85.6 | 0.00 |
| 384 | 9,502 | 166.9 | 0.00 |
| 512 | 10,122 | 147.3 | 0.00 |
| 640 | 9,504 | 178.8 | 0.00 |
| 768 | 9,917 | 196.5 | 0.00 |
| 896 | 9,841 | 187.3 | 0.00 |
| 1,024† | 10,146 | 273.7 | 0.00 |
| 1,280† | 10,255 | 283.2 | 0.00 |
| 1,536 | 10,497 | 334.3 | 0.00 |
| 1,792 | 10,518 | 392.1 | 0.00 |
| 2,048† | 9,108 | 1,210.0 | 0.00 |

### Datastar on Node.js · 1 vCPU · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 508 | 6.1 | 0.00 |
| 4 | 511 | 29.6 | 0.00 |
| 8 | 513 | 46.1 | 0.00 |
| 16 | 404 | 82.5 | 0.00 |
| 32 | 357 | 161.8 | 0.00 |
| 64 | 321 | 366.2 | 0.00 |
| 128 | 294 | 3,834.0 | 0.00 |
| 256 | 281 | 7,696.6 | 0.00 |
| 384 | 262 | 5,001.0 | 0.00 |
| 512 | 278 | 6,718.2 | 0.00 |
| 640 | 269 | 6,499.3 | 0.00 |
| 768 | 273 | 3,821.8 | 0.00 |
| 896 | 258 | 2,597.8 | 0.00 |
| 1,024 | 248 | 2,198.2 | 0.00 |
| 1,280 | 235 | 2,245.0 | 13.46 |
| 1,536 | 230 | 2,208.0 | 0.00 |
| 1,792 | 267 | 8,130.5 | 18.89 |
| 2,048 | 176 | 4,342.0 | 5.12 |

### Datastar on Node.js · 1 vCPU · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 4,153 | 0.4 | 0.00 |
| 4 | 4,463 | 2.4 | 0.00 |
| 8 | 4,566 | 5.0 | 0.00 |
| 16 | 4,408 | 7.8 | 0.00 |
| 32 | 4,604 | 13.2 | 0.00 |
| 64 | 4,650 | 18.4 | 0.00 |
| 128 | 4,484 | 37.9 | 0.00 |
| 256 | 4,224 | 392.7 | 0.00 |
| 384 | 4,388 | 149.9 | 0.00 |
| 512 | 4,364 | 89.2 | 0.00 |
| 640 | 4,406 | 102.6 | 0.00 |
| 768 | 4,150 | 283.0 | 0.00 |
| 896 | 4,457 | 102.1 | 0.00 |
| 1,024 | 4,309 | 280.6 | 0.00 |
| 1,280 | 4,325 | 350.1 | 0.00 |
| 1,536 | 4,417 | 133.4 | 0.32 |
| 1,792 | 4,423 | 170.9 | 0.64 |
| 2,048 | 4,226 | 594.1 | 0.46 |

### Remix on Node.js · 1 vCPU · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 442 | 7.0 | 0.00 |
| 4 | 461 | 20.7 | 0.00 |
| 8 | 456 | 49.5 | 0.00 |
| 16 | 344 | 123.8 | 0.00 |
| 32 | 282 | 245.0 | 0.00 |
| 64 | 228 | 557.9 | 0.00 |
| 128 | 206 | 3,398.7 | 0.00 |
| 256 | 199 | 10,176.6 | 0.00 |
| 384 | 192 | 10,341.3 | 0.00 |
| 512 | 177 | 8,441.0 | 0.00 |
| 640 | 183 | 9,516.4 | 0.00 |
| 768 | 160 | 5,676.1 | 0.00 |
| 896 | 164 | 7,882.1 | 0.00 |
| 1,024 | 164 | 4,692.3 | 0.00 |
| 1,280 | 152 | 5,116.7 | 0.00 |
| 1,536 | 182 | 10,825.9 | 0.00 |
| 1,792 | 148 | 6,629.0 | 13.90 |
| 2,048 | 135 | 8,461.9 | 0.00 |

### Remix on Node.js · 1 vCPU · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 5,295 | 0.5 | 0.00 |
| 4 | 5,614 | 13.2 | 0.00 |
| 8 | 5,331 | 19.6 | 0.00 |
| 16 | 4,945 | 44.0 | 0.00 |
| 32 | 4,915 | 86.4 | 0.00 |
| 64 | 4,716 | 166.0 | 0.00 |
| 128 | 4,296 | 306.3 | 0.00 |
| 256 | 4,034 | 468.1 | 0.00 |
| 384 | 3,978 | 522.6 | 0.00 |
| 512 | 3,915 | 545.5 | 0.00 |
| 640 | 3,604 | 569.2 | 0.00 |
| 768 | 3,672 | 600.3 | 0.00 |
| 896 | 3,646 | 644.4 | 0.00 |
| 1,024 | 3,407 | 691.7 | 0.04 |
| 1,280 | 3,348 | 710.4 | 0.28 |
| 1,536 | 3,279 | 745.5 | 0.02 |
| 1,792 | 3,082 | 810.0 | 2.18 |
| 2,048 | 3,028 | 793.2 | 1.63 |

### Datastar on Go · 1 vCPU · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 878 | 2.2 | 0.00 |
| 4 | 929 | 6.8 | 0.00 |
| 8 | 929 | 12.3 | 0.00 |
| 16 | 937 | 21.9 | 0.00 |
| 32 | 928 | 42.3 | 0.00 |
| 64 | 921 | 83.0 | 0.00 |
| 128 | 893 | 176.7 | 0.00 |
| 256 | 894 | 423.2 | 0.00 |
| 384 | 891 | 596.8 | 0.00 |
| 512 | 884 | 4,435.5 | 0.00 |
| 640 | 870 | 1,036.8 | 0.00 |
| 768 | 871 | 1,237.2 | 0.00 |
| 896 | 880 | 4,787.8 | 0.00 |
| 1,024 | 881 | 1,496.1 | 0.00 |
| 1,280 | 871 | 1,859.6 | 0.00 |
| 1,536† | 868 | 3,549.0 | 0.00 |
| 1,792 | 872 | 3,067.8 | 0.00 |
| 2,048 | 859 | 3,971.4 | 0.00 |

### Datastar on Go · 1 vCPU · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 18,964 | 0.1 | 0.00 |
| 4 | 38,486 | 0.2 | 0.00 |
| 8 | 38,656 | 0.5 | 0.00 |
| 16 | 38,138 | 1.0 | 0.00 |
| 32 | 37,920 | 2.1 | 0.00 |
| 64 | 34,552 | 4.6 | 0.00 |
| 128 | 33,790 | 9.1 | 0.00 |
| 256 | 35,007 | 15.0 | 0.00 |
| 384 | 33,733 | 23.7 | 0.00 |
| 512 | 30,280 | 30.7 | 0.00 |
| 640 | 28,758 | 37.3 | 0.00 |
| 768 | 27,840 | 44.5 | 0.00 |
| 896 | 27,817 | 51.6 | 0.00 |
| 1,024 | 27,148 | 61.2 | 0.00 |
| 1,280 | 28,129 | 66.3 | 0.00 |
| 1,536 | 28,338 | 77.2 | 0.00 |
| 1,792 | 27,408 | 100.2 | 0.00 |
| 2,048 | 27,794 | 107.2 | 0.00 |

### Datastar on Bun · 2 vCPUs · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 693 | 3.7 | 0.00 |
| 4 | 696 | 12.9 | 0.00 |
| 8 | 706 | 24.3 | 0.00 |
| 16 | 700 | 48.0 | 0.00 |
| 32 | 695 | 88.5 | 0.00 |
| 64† | 654 | 170.3 | 0.00 |
| 128 | 735 | 208.0 | 0.00 |
| 256 | 766 | 369.7 | 0.00 |
| 384 | 773 | 545.8 | 0.00 |
| 512 | 798 | 686.9 | 0.00 |
| 640 | 775 | 868.7 | 0.00 |
| 768 | 785 | 1,019.0 | 0.00 |
| 896 | 784 | 1,184.9 | 0.00 |
| 1,024 | 790 | 1,342.5 | 0.00 |
| 1,280 | 787 | 1,685.4 | 0.00 |
| 1,536 | 778 | 2,006.5 | 0.00 |
| 1,792 | 766 | 2,376.3 | 0.00 |
| 2,048 | 787 | 2,666.1 | 0.00 |

### Datastar on Bun · 2 vCPUs · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 8,355 | 0.3 | 0.00 |
| 4 | 10,915 | 1.5 | 0.00 |
| 8† | 8,754 | 4.2 | 0.00 |
| 16 | 10,237 | 9.2 | 0.00 |
| 32 | 10,971 | 14.4 | 0.00 |
| 64 | 10,939 | 25.0 | 0.00 |
| 128 | 10,889 | 38.1 | 0.00 |
| 256 | 11,120 | 56.0 | 0.00 |
| 384 | 10,557 | 83.2 | 0.00 |
| 512 | 10,603 | 96.6 | 0.00 |
| 640 | 10,474 | 122.2 | 0.00 |
| 768 | 10,407 | 139.3 | 0.00 |
| 896 | 11,222 | 121.9 | 0.00 |
| 1,024 | 11,272 | 183.9 | 0.00 |
| 1,280† | 8,880 | 264.1 | 0.00 |
| 1,536† | 8,328 | 305.6 | 0.00 |
| 1,792 | 9,492 | 290.4 | 0.00 |
| 2,048 | 9,946 | 348.4 | 0.00 |

### Remix on Bun · 2 vCPUs · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 596 | 4.2 | 0.00 |
| 4 | 841 | 10.9 | 0.00 |
| 8 | 934 | 19.6 | 0.00 |
| 16 | 1,027 | 33.8 | 0.00 |
| 32 | 1,051 | 63.0 | 0.00 |
| 64 | 1,064 | 116.6 | 0.00 |
| 128 | 1,008 | 243.7 | 0.00 |
| 256 | 959 | 466.8 | 0.00 |
| 384 | 970 | 692.3 | 0.00 |
| 512 | 951 | 973.7 | 0.00 |
| 640 | 932 | 1,321.7 | 0.00 |
| 768 | 928 | 1,510.0 | 0.00 |
| 896 | 915 | 1,704.7 | 0.00 |
| 1,024 | 941 | 1,942.7 | 0.00 |
| 1,280 | 865 | 2,360.8 | 0.00 |
| 1,536 | 926 | 2,307.3 | 0.00 |
| 1,792 | 872 | 3,303.9 | 0.00 |
| 2,048 | 873 | 3,267.2 | 0.00 |

### Remix on Bun · 2 vCPUs · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 9,251 | 0.2 | 0.00 |
| 4 | 11,779 | 1.4 | 0.00 |
| 8 | 11,525 | 2.5 | 0.00 |
| 16 | 11,250 | 7.5 | 0.00 |
| 32 | 11,241 | 17.3 | 0.00 |
| 64 | 10,455 | 26.4 | 0.00 |
| 128 | 9,553 | 49.0 | 0.00 |
| 256 | 9,091 | 99.7 | 0.00 |
| 384 | 9,180 | 129.5 | 0.00 |
| 512 | 7,759 | 274.7 | 0.00 |
| 640 | 7,280 | 293.4 | 0.00 |
| 768 | 5,946 | 501.7 | 0.00 |
| 896 | 8,481 | 476.0 | 0.00 |
| 1,024 | 9,482 | 361.7 | 0.00 |
| 1,280 | 9,790 | 559.6 | 0.00 |
| 1,536 | 9,299 | 726.4 | 0.00 |
| 1,792 | 9,349 | 939.0 | 0.00 |
| 2,048 | 9,096 | 1,061.3 | 0.00 |

### Datastar on Node.js · 2 vCPUs · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 528 | 5.1 | 0.00 |
| 4 | 807 | 15.4 | 0.00 |
| 8 | 881 | 28.2 | 0.00 |
| 16 | 775 | 50.2 | 0.00 |
| 32 | 641 | 92.1 | 0.00 |
| 64 | 600 | 188.0 | 0.00 |
| 128 | 600 | 442.2 | 0.00 |
| 256 | 610 | 5,946.1 | 0.00 |
| 384 | 612 | 5,367.2 | 0.00 |
| 512 | 646 | 3,804.9 | 0.00 |
| 640 | 647 | 1,289.2 | 0.00 |
| 768 | 679 | 847.2 | 0.00 |
| 896 | 630 | 1,889.6 | 0.00 |
| 1,024 | 626 | 1,499.1 | 0.00 |
| 1,280 | 625 | 990.1 | 0.00 |
| 1,536 | 592 | 1,886.6 | 0.00 |
| 1,792 | 513 | 2,154.1 | 6.03 |
| 2,048 | 621 | 1,440.2 | 3.62 |

### Datastar on Node.js · 2 vCPUs · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 4,117 | 0.4 | 0.00 |
| 4 | 4,580 | 2.3 | 0.00 |
| 8 | 4,587 | 4.0 | 0.00 |
| 16 | 4,642 | 6.7 | 0.00 |
| 32 | 4,780 | 12.7 | 0.00 |
| 64 | 4,245 | 26.1 | 0.00 |
| 128 | 4,512 | 50.3 | 0.00 |
| 256 | 4,497 | 67.2 | 0.00 |
| 384 | 4,206 | 104.2 | 0.00 |
| 512 | 4,560 | 96.9 | 0.00 |
| 640 | 4,389 | 185.2 | 0.00 |
| 768 | 4,507 | 123.6 | 0.00 |
| 896 | 4,535 | 153.1 | 0.00 |
| 1,024 | 4,489 | 195.3 | 0.00 |
| 1,280 | 4,471 | 199.1 | 0.00 |
| 1,536 | 4,458 | 157.7 | 0.26 |
| 1,792 | 4,378 | 204.9 | 0.03 |
| 2,048 | 4,481 | 231.5 | 0.42 |

### Remix on Node.js · 2 vCPUs · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 471 | 6.5 | 0.00 |
| 4 | 678 | 15.0 | 0.00 |
| 8 | 728 | 31.7 | 0.00 |
| 16 | 686 | 62.7 | 0.00 |
| 32 | 546 | 128.8 | 0.00 |
| 64 | 490 | 254.5 | 0.00 |
| 128 | 405 | 603.9 | 0.00 |
| 256 | 435 | 6,077.5 | 0.00 |
| 384 | 461 | 7,582.7 | 0.00 |
| 512 | 442 | 8,487.4 | 0.00 |
| 640 | 442 | 7,711.0 | 0.00 |
| 768 | 428 | 8,222.6 | 0.00 |
| 896 | 456 | 3,776.6 | 0.00 |
| 1,024 | 410 | 5,731.6 | 0.00 |
| 1,280 | 438 | 3,961.5 | 0.00 |
| 1,536 | 474 | 2,789.7 | 0.00 |
| 1,792 | 454 | 2,204.9 | 1.27 |
| 2,048 | 478 | 2,492.9 | 0.00 |

### Remix on Node.js · 2 vCPUs · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 5,725 | 0.6 | 0.00 |
| 4 | 5,887 | 2.7 | 0.00 |
| 8 | 5,761 | 6.8 | 0.00 |
| 16 | 5,552 | 13.6 | 0.00 |
| 32 | 5,467 | 26.9 | 0.00 |
| 64 | 5,167 | 49.3 | 0.00 |
| 128 | 5,043 | 99.9 | 0.00 |
| 256 | 4,951 | 148.5 | 0.00 |
| 384 | 4,782 | 212.2 | 0.00 |
| 512 | 4,693 | 298.6 | 0.00 |
| 640 | 4,692 | 275.9 | 0.00 |
| 768 | 4,317 | 462.6 | 0.00 |
| 896 | 4,418 | 428.7 | 0.00 |
| 1,024 | 4,489 | 388.0 | 0.00 |
| 1,280 | 4,356 | 532.4 | 0.00 |
| 1,536 | 4,230 | 462.6 | 0.29 |
| 1,792 | 4,279 | 499.7 | 0.35 |
| 2,048 | 4,015 | 554.1 | 0.46 |

### Datastar on Go · 2 vCPUs · cache off

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 910 | 1.9 | 0.00 |
| 4 | 1,850 | 4.5 | 0.00 |
| 8 | 1,848 | 11.7 | 0.00 |
| 16 | 1,848 | 23.9 | 0.00 |
| 32 | 1,830 | 34.8 | 0.00 |
| 64 | 1,801 | 53.4 | 0.00 |
| 128 | 1,795 | 86.7 | 0.00 |
| 256 | 1,769 | 174.6 | 0.00 |
| 384 | 1,777 | 235.5 | 0.00 |
| 512 | 1,764 | 344.1 | 0.00 |
| 640 | 1,717 | 416.6 | 0.00 |
| 768 | 1,687 | 560.1 | 0.00 |
| 896 | 1,754 | 542.0 | 0.00 |
| 1,024 | 1,747 | 636.4 | 0.00 |
| 1,280 | 1,728 | 808.4 | 0.00 |
| 1,536 | 1,735 | 931.1 | 0.00 |
| 1,792† | 1,573 | 1,257.7 | 0.00 |
| 2,048 | 1,710 | 1,262.1 | 0.00 |

### Datastar on Go · 2 vCPUs · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1† | 19,239 | 0.1 | 0.00 |
| 4 | 41,485 | 0.3 | 0.00 |
| 8† | 56,212 | 0.5 | 0.00 |
| 16† | 59,537 | 1.2 | 0.00 |
| 32† | 64,588 | 2.1 | 0.00 |
| 64 | 68,236 | 3.8 | 0.00 |
| 128 | 68,514 | 6.4 | 0.00 |
| 256 | 63,302 | 11.9 | 0.00 |
| 384† | 58,715 | 16.6 | 0.00 |
| 512 | 53,336 | 21.2 | 0.00 |
| 640 | 54,367 | 25.2 | 0.00 |
| 768 | 51,400 | 31.0 | 0.00 |
| 896 | 50,321 | 35.9 | 0.00 |
| 1,024 | 53,215 | 34.7 | 0.00 |
| 1,280 | 51,367 | 41.4 | 0.00 |
| 1,536 | 51,544 | 45.1 | 0.00 |
| 1,792 | 50,282 | 53.1 | 0.00 |
| 2,048 | 50,143 | 61.6 | 0.00 |

### Datastar on Bun · 2 vCPUs · 2 workers · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 8,733 | 0.2 | 0.00 |
| 4 | 19,667 | 0.7 | 0.00 |
| 8 | 22,234 | 1.9 | 0.00 |
| 16 | 21,187 | 5.0 | 0.00 |
| 32 | 19,017 | 10.0 | 0.00 |
| 64 | 20,820 | 17.7 | 0.00 |
| 128 | 20,941 | 26.7 | 0.00 |
| 256 | 21,005 | 43.5 | 0.00 |
| 384 | 20,480 | 61.4 | 0.00 |
| 512 | 21,374 | 63.9 | 0.00 |
| 640 | 21,044 | 75.4 | 0.00 |
| 768 | 20,833 | 97.0 | 0.00 |
| 896 | 21,117 | 94.7 | 0.00 |
| 1,024 | 21,033 | 110.3 | 0.00 |
| 1,280 | 21,400 | 110.4 | 0.00 |
| 1,536 | 20,265 | 188.3 | 0.00 |
| 1,792 | 21,504 | 153.0 | 0.00 |
| 2,048 | 20,939 | 180.3 | 0.00 |

### Datastar on Node.js · 2 vCPUs · 2 workers · cache on

| Connections | Req/s | p99 ms | Errors % |
|---|---|---|---|
| 1 | 4,041 | 0.4 | 0.00 |
| 4 | 9,239 | 0.7 | 0.00 |
| 8 | 9,225 | 1.9 | 0.00 |
| 16 | 9,288 | 4.8 | 0.00 |
| 32 | 9,283 | 7.1 | 0.00 |
| 64 | 9,376 | 14.0 | 0.00 |
| 128 | 9,010 | 19.3 | 0.00 |
| 256 | 9,079 | 35.6 | 0.00 |
| 384 | 8,882 | 53.9 | 0.00 |
| 512 | 8,967 | 67.9 | 0.00 |
| 640 | 8,799 | 84.2 | 0.00 |
| 768 | 8,691 | 273.8 | 0.00 |
| 896 | 8,933 | 87.1 | 0.00 |
| 1,024 | 8,875 | 117.5 | 0.00 |
| 1,280 | 9,045 | 90.2 | 0.00 |
| 1,536 | 8,808 | 147.2 | 0.00 |
| 1,792 | 8,756 | 96.2 | 0.00 |
| 2,048 | 8,781 | 93.4 | 0.00 |

## 7. Caveats

- **As shipped.** Each store's own default page cache: Datastar (on Bun, Node.js and Go) with the cache on, Remix (on Bun and Node.js) with it off; the two-worker runs and the browser phase use these defaults. Every other configuration in sections 1-4 sets the cache explicitly, on or off.
- **What the caches serve.** The Datastar cache (Bun, Node.js) serves guests without a cart; Remix's cache serves only requests without a Cookie header; Go's as-shipped cache is a bounded LRU without TTL. oha sends no cookies, so with the cache on every measured request is eligible for a hit in every store; real traffic with sessions would hit less, differently per store.
- **Steal.** 140 of 720 levels (19%) had more than 2 % CPU steal on the app or load-generator vCPUs. They are kept and marked; section 2 gives the magnitudes.
- **vCPU layout.** The letter ran the store on vCPU 0 and oha on vCPU 1 of its VM. Here: the app on vCPU 0 (1 vCPU) or vCPUs 0,2 (2 vCPUs), oha on vCPUs 4-7, harness and browser on 1 and 3. The guest reports vCPUs 0-1, 2-3, 4-5 and 6-7 as sharing L1/L2. All allocations are vCPUs; nothing here says which physical cores or SMT threads they ran on.
- **Pairing.** Repetitions are paired by number; both runs of a pair belong to the same pass over the configurations but not to the same minute.
- **Open-file limit (observed here).** Every store and oha container ran with an open-file limit of 65,536 (recorded per process in identity.json). A first attempt ran with Docker's default soft limit of 1,024: oha then failed with "Too many open files" above about 983 connections. Those runs were discarded and are not in this report; nor are the pilot runs or a full ramp cut off by the end of the run.
- **Observed here vs. the letter's machine.** Everything above was measured on our VM. Whether the letter's runs hit the same 1,024 open-file default, or the same steal, cannot be told from its published files; any statement about that is inference, not measurement.
- **Browser levels that did not complete.** Section 5 tells apart: "stopped by watchdog", a level that had not finished after 12 minutes and was ended; "stopped by hand", a level ended by hand before the watchdog existed (cwv/stopped-by-watchdog.tsv gives the minutes); "failed", bench.ts's own error, such as its 30 s page timeout; and "not run", the higher levels of a store after a level that did not complete, as in the letter.

## Data key

The names the result files use. Configuration directories: `<1vcpu|2vcpu>/<store>-cache-<on|off>` (one process, page cache set), `2vcpu/<store>-w2` (two workers, as shipped); each holds `r<repetition>/server-c<connections>.json` with oha's `oha-c<connections>.json` and `identity.json`. The browser phase uses `cwv/<1vcpu|2vcpu>/<store>[-w2]/`.

| App | Store name in the data |
|---|---|
| Datastar on Bun | `tuned` |
| Remix on Bun | `remix-bun` |
| Datastar on Node.js | `tuned-node` |
| Remix on Node.js | `remix` |
| Datastar on Go | `go` |
