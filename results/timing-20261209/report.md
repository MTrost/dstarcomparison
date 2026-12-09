# Timed run report: timing-20261209

24 configurations; repetitions with data per configuration: 5 (24×) of 5 planned. Numbers and ratios only.

## At 256 connections

Every number in this section is measured at 256 concurrent connections (oha, 15 s per repetition), median over repetitions (min–max); † / ‡ as in section 1 (noisy / capped). Tier = vCPUs given to the app (1vcpu: vCPU 0; 2vcpu: vCPUs 0,2).

### Requests per second at 256 connections

| app | 1vcpu cache off | 1vcpu cache on | 2vcpu cache off | 2vcpu cache on |
|---|---|---|---|---|
| go | 857 (830–904) †2 | 32,434 (27,099–33,278) | 1,736 (1,717–1,794) †1 | 63,484 (53,501–65,239) |
| tuned | 762 (680–778) †1 | 9,721 (8,993–9,948) †1 | 762 (749–789) | 11,182 (10,589–11,597) †1 |
| tuned-node | 274 (252–280) †1 | 4,354 (4,185–4,588) †2 | 597 (549–607) †1 | 4,549 (4,464–4,643) |
| remix | 216 (199–226) †1 | 4,831 (4,398–4,985) | 456 (312–490) †2 | 6,098 (5,263–8,030) |
| remix-bun | 497 (487–511) | 10,635 (10,102–11,171) †1 | 1,000 (909–1,025) †2 | 10,690 (10,316–10,798) |

### p99 latency (ms) at 256 connections

| app | 1vcpu cache off | 1vcpu cache on | 2vcpu cache off | 2vcpu cache on |
|---|---|---|---|---|
| go | 454.2 (423.4–1,861.0) †2 | 16.4 (15.9–19.3) | 183.3 (162.2–186.3) †1 | 11.7 (11.6–14.0) |
| tuned | 375.5 (366.5–455.1) †1 | 159.1 (95.9–206.6) †1 | 380.6 (362.6–416.2) | 54.5 (49.8–59.4) †1 |
| tuned-node | 7,430.4 (7,390.7–8,212.1) †1 | 87.0 (62.2–237.1) †2 | 5,753.3 (5,633.5–6,290.9) †1 | 66.5 (59.8–76.3) |
| remix | 10,259.8 (10,169.5–10,404.8) †1 | 321.2 (304.9–374.0) | 5,125.8 (4,000.5–9,185.1) †2 | 132.8 (39.7–174.0) |
| remix-bun | 874.7 (848.7–906.5) | 69.2 (64.4–77.2) †1 | 488.5 (457.6–517.5) †2 | 68.9 (62.4–75.0) |

### Errors (%) at 256 connections

| app | 1vcpu cache off | 1vcpu cache on | 2vcpu cache off | 2vcpu cache on |
|---|---|---|---|---|
| go | 0.00 †2 | 0.00 | 0.00 †1 | 0.00 |
| tuned | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 †1 |
| tuned-node | 0.00 †1 | 0.00 †2 | 0.00 †1 | 0.00 |
| remix | 0.00 †1 | 0.00 | 0.00 †2 | 0.00 |
| remix-bun | 0.00 | 0.00 †1 | 0.00 †2 | 0.00 |

### Datastar against Remix on the same runtime, page cache and tier, at 256 connections

Ratio = Datastar / Remix per repetition (paired by repetition number), median (min–max). rps ratio above 1: Datastar served more requests per second; p99 ratio below 1: Datastar's p99 was lower.

| runtime | tier | cache | Datastar / Remix | Datastar rps | Remix rps | rps ratio | Datastar p99 ms | Remix p99 ms | p99 ratio |
|---|---|---|---|---|---|---|---|---|---|
| Bun | 1vcpu | off | tuned / remix-bun | 762 (680–778) †1 | 497 (487–511) | 1.54 (1.33–1.57) †1 | 375.5 (366.5–455.1) †1 | 874.7 (848.7–906.5) | 0.42 (0.41–0.54) †1 |
| Bun | 1vcpu | on | tuned / remix-bun | 9,721 (8,993–9,948) †1 | 10,635 (10,102–11,171) †1 | 0.93 (0.81–0.97) †2 | 159.1 (95.9–206.6) †1 | 69.2 (64.4–77.2) †1 | 2.30 (1.24–3.01) †2 |
| Bun | 2vcpu | off | tuned / remix-bun | 762 (749–789) | 1,000 (909–1,025) †2 | 0.76 (0.73–0.87) †2 | 380.6 (362.6–416.2) | 488.5 (457.6–517.5) †2 | 0.81 (0.70–0.85) †2 |
| Bun | 2vcpu | on | tuned / remix-bun | 11,182 (10,589–11,597) †1 | 10,690 (10,316–10,798) | 1.07 (0.99–1.08) †1 | 54.5 (49.8–59.4) †1 | 68.9 (62.4–75.0) | 0.77 (0.74–0.87) †1 |
| Node | 1vcpu | off | tuned-node / remix | 274 (252–280) †1 | 216 (199–226) †1 | 1.27 (1.21–1.32) †2 | 7,430.4 (7,390.7–8,212.1) †1 | 10,259.8 (10,169.5–10,404.8) †1 | 0.73 (0.71–0.80) †2 |
| Node | 1vcpu | on | tuned-node / remix | 4,354 (4,185–4,588) †2 | 4,831 (4,398–4,985) | 0.92 (0.86–0.99) †2 | 87.0 (62.2–237.1) †2 | 321.2 (304.9–374.0) | 0.28 (0.20–0.63) †2 |
| Node | 2vcpu | off | tuned-node / remix | 597 (549–607) †1 | 456 (312–490) †2 | 1.29 (1.24–1.76) †2 | 5,753.3 (5,633.5–6,290.9) †1 | 5,125.8 (4,000.5–9,185.1) †2 | 1.12 (0.68–1.41) †2 |
| Node | 2vcpu | on | tuned-node / remix | 4,549 (4,464–4,643) | 6,098 (5,263–8,030) | 0.76 (0.58–0.86) | 66.5 (59.8–76.3) | 132.8 (39.7–174.0) | 0.46 (0.44–1.58) |

## 1. Run validity

Rule, per level of one repetition: **capped** (‡) = flags hold loadgen_saturated, oha_failed or store_changed; such levels are left out of every number below and counted where they would have been. **Noisy** (†) = flag steal (app or load-generator vCPUs > 2 % steal time); kept and counted. In later tables †n / ‡n after a cell = how many repetitions (or pairs) behind it were noisy / capped.

### Repetitions

120 runs in runs.jsonl, 0 failed; planned: 5 repetitions per configuration.

| config | kind | cache | as shipped | ok runs | reps used | reps | left out |
|---|---|---|---|---|---|---|---|
| 1vcpu/go-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/go-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/tuned-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/tuned-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/tuned-node-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/tuned-node-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/remix-cache-on | primary | on | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/remix-cache-off | primary | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/remix-bun-cache-on | primary | on | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 1vcpu/remix-bun-cache-off | primary | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/go-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/go-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-node-cache-on | primary | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-node-cache-off | primary | off | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-cache-on | primary | on | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-cache-off | primary | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-bun-cache-on | primary | on | no | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-bun-cache-off | primary | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-w2 | extra | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/tuned-node-w2 | extra | on | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-w2 | extra | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |
| 2vcpu/remix-bun-w2 | extra | off | yes | 5 | 5 | r1, r2, r3, r4, r5 |  |

### Flags per configuration

Share of all levels (every repetition × connection level) carrying each flag; capped and noisy per the rule above. fd-limited: oha reported "Too many open files" (its own file-descriptor limit, client side) at that level.

| config | levels | capped | noisy | loadgen_saturated | steal | store_changed | procs_changed | oha_failed | fd-limited |
|---|---|---|---|---|---|---|---|---|---|
| 1vcpu/go-cache-on | 30 | 0% | 23% | 0% | 23% | 0% | 0% | 0% | 0% |
| 1vcpu/go-cache-off | 30 | 0% | 27% | 0% | 27% | 0% | 0% | 0% | 0% |
| 1vcpu/tuned-cache-on | 30 | 0% | 17% | 0% | 17% | 0% | 0% | 0% | 0% |
| 1vcpu/tuned-cache-off | 30 | 0% | 33% | 0% | 33% | 0% | 0% | 0% | 0% |
| 1vcpu/tuned-node-cache-on | 30 | 0% | 30% | 0% | 30% | 0% | 0% | 0% | 0% |
| 1vcpu/tuned-node-cache-off | 30 | 0% | 17% | 0% | 17% | 0% | 0% | 0% | 0% |
| 1vcpu/remix-cache-on | 30 | 0% | 23% | 0% | 23% | 0% | 0% | 0% | 0% |
| 1vcpu/remix-cache-off | 30 | 0% | 20% | 0% | 20% | 0% | 0% | 0% | 0% |
| 1vcpu/remix-bun-cache-on | 30 | 0% | 20% | 0% | 20% | 0% | 0% | 0% | 0% |
| 1vcpu/remix-bun-cache-off | 30 | 0% | 13% | 0% | 13% | 0% | 0% | 0% | 0% |
| 2vcpu/go-cache-on | 30 | 0% | 37% | 0% | 37% | 0% | 0% | 0% | 0% |
| 2vcpu/go-cache-off | 30 | 0% | 10% | 0% | 10% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-cache-on | 30 | 0% | 7% | 0% | 7% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-cache-off | 30 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-node-cache-on | 30 | 0% | 3% | 0% | 3% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-node-cache-off | 30 | 0% | 17% | 0% | 17% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-cache-on | 30 | 0% | 10% | 0% | 10% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-cache-off | 30 | 0% | 37% | 0% | 37% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-bun-cache-on | 30 | 0% | 7% | 0% | 7% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-bun-cache-off | 30 | 0% | 27% | 0% | 27% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-w2 | 30 | 0% | 17% | 0% | 17% | 0% | 0% | 0% | 0% |
| 2vcpu/tuned-node-w2 | 30 | 0% | 10% | 0% | 10% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-w2 | 30 | 0% | 43% | 0% | 43% | 0% | 0% | 0% | 0% |
| 2vcpu/remix-bun-w2 | 30 | 0% | 20% | 0% | 20% | 0% | 0% | 0% | 0% |

### Magnitudes

Load-generator busy: max over levels of load_busy_pct (vCPUs 4-7). Steal: app_steal_pct over all levels, median and max; load-generator steal max. Errors at the top levels (1024, 2048 connections): error_pct as recorded, median (min–max) over repetitions, then without oha's own "Too many open files" errors, and the largest count of those per level.

| config | max load-gen busy % | app steal % median | app steal % max | load steal % max | errors % @1024 | errors % @1024 w/o fd | fd errors @1024 | errors % @2048 | errors % @2048 w/o fd | fd errors @2048 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1vcpu/go-cache-on | 21.8 | 1.59 | 3.57 | 3.38 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 1vcpu/go-cache-off | 2.6 | 1.42 | 11.73 | 1.33 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 1vcpu/tuned-cache-on | 8.2 | 1.28 | 8.55 | 5.92 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 1vcpu/tuned-cache-off | 1.9 | 1.38 | 8.34 | 0.41 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 1vcpu/tuned-node-cache-on | 4.0 | 1.43 | 4.19 | 1.10 | 0.05 (0.00–0.39) | 0.05 (0.00–0.39) | 0 | 0.40 (0.31–1.98) | 0.40 (0.31–1.98) | 0 |
| 1vcpu/tuned-node-cache-off | 1.2 | 1.15 | 4.81 | 0.21 | 2.92 (0.89–5.91) | 2.92 (0.89–5.91) | 0 | 6.31 (4.33–12.80) | 6.31 (4.33–12.80) | 0 |
| 1vcpu/remix-cache-on | 4.2 | 1.28 | 2.89 | 0.64 | 0.03 (0.00–0.04) | 0.03 (0.00–0.04) | 0 | 1.11 (0.02–1.44) | 1.11 (0.02–1.44) | 0 |
| 1vcpu/remix-cache-off | 1.1 | 1.42 | 3.29 | 0.18 | 0.81 (0.00–2.64) | 0.81 (0.00–2.64) | 0 | 5.48 (0.00–30.59) | 5.48 (0.00–30.59) | 0 |
| 1vcpu/remix-bun-cache-on | 9.5 | 1.44 | 4.19 | 1.62 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 1vcpu/remix-bun-cache-off | 1.7 | 1.28 | 2.76 | 0.18 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/go-cache-on | 40.6 | 1.71 | 4.43 | 2.36 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/go-cache-off | 2.9 | 1.04 | 3.22 | 0.64 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/tuned-cache-on | 8.9 | 0.94 | 2.18 | 1.38 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/tuned-cache-off | 1.8 | 0.70 | 1.48 | 0.23 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/tuned-node-cache-on | 4.1 | 0.66 | 2.25 | 0.86 | 0.00 | 0.00 | 0 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) | 0 |
| 2vcpu/tuned-node-cache-off | 2.0 | 0.95 | 2.82 | 0.38 | 0.00 (0.00–0.64) | 0.00 (0.00–0.64) | 0 | 2.02 (0.00–7.96) | 2.02 (0.00–7.96) | 0 |
| 2vcpu/remix-cache-on | 6.6 | 0.93 | 2.19 | 1.37 | 0.00 (0.00–0.13) | 0.00 (0.00–0.13) | 0 | 0.28 (0.13–1.00) | 0.28 (0.13–1.00) | 0 |
| 2vcpu/remix-cache-off | 2.0 | 1.64 | 7.19 | 1.69 | 0.00 | 0.00 | 0 | 0.00 (0.00–1.76) | 0.00 (0.00–1.76) | 0 |
| 2vcpu/remix-bun-cache-on | 8.7 | 0.70 | 3.08 | 2.27 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/remix-bun-cache-off | 2.2 | 1.44 | 3.65 | 0.88 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/tuned-w2 | 15.6 | 1.42 | 3.56 | 1.57 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/tuned-node-w2 | 8.1 | 0.85 | 3.38 | 1.57 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/remix-w2 | 1.7 | 1.83 | 5.33 | 1.51 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |
| 2vcpu/remix-bun-w2 | 2.2 | 1.25 | 2.56 | 0.54 | 0.00 | 0.00 | 0 | 0.00 | 0.00 | 0 |

### Were the app vCPUs saturated?

app_busy_per_vcpu (1.0 = the vCPU busy the whole level) at the levels the headline numbers use: each repetition's best level, 256 and 1024 connections. Per vCPU, median over repetitions (capped levels left out).

| config | best level | 256 | 1024 |
|---|---|---|---|
| 1vcpu/go-cache-on | 0.98 | 0.98 | 0.98 |
| 1vcpu/go-cache-off | 0.99 | 0.99 | 0.99 |
| 1vcpu/tuned-cache-on | 0.99 | 0.99 | 0.99 |
| 1vcpu/tuned-cache-off | 0.99 | 0.99 | 0.99 |
| 1vcpu/tuned-node-cache-on | 0.99 | 0.99 | 0.99 |
| 1vcpu/tuned-node-cache-off | 0.98 | 0.99 | 0.99 |
| 1vcpu/remix-cache-on | 0.99 | 0.99 | 0.99 |
| 1vcpu/remix-cache-off | 0.98 | 0.99 | 0.99 |
| 1vcpu/remix-bun-cache-on | 0.99 | 0.99 | 0.99 |
| 1vcpu/remix-bun-cache-off | 0.99 | 0.99 | 0.99 |
| 2vcpu/go-cache-on | 0.93 / 0.93 | 0.90 / 0.90 | 0.88 / 0.87 |
| 2vcpu/go-cache-off | 0.98 / 0.98 | 0.99 / 0.99 | 0.99 / 0.99 |
| 2vcpu/tuned-cache-on | 0.09 / 0.96 | 0.27 / 0.83 | 0.10 / 0.96 |
| 2vcpu/tuned-cache-off | 0.97 / 0.06 | 0.97 / 0.05 | 0.97 / 0.05 |
| 2vcpu/tuned-node-cache-on | 0.99 / 0.03 | 0.30 / 0.73 | 0.99 / 0.02 |
| 2vcpu/tuned-node-cache-off | 0.88 / 0.86 | 0.82 / 0.83 | 0.79 / 0.80 |
| 2vcpu/remix-cache-on | 0.62 / 0.58 | 0.59 / 0.47 | 0.65 / 0.53 |
| 2vcpu/remix-cache-off | 0.84 / 0.81 | 0.92 / 0.91 | 0.93 / 0.94 |
| 2vcpu/remix-bun-cache-on | 0.95 / 0.11 | 0.80 / 0.34 | 0.87 / 0.25 |
| 2vcpu/remix-bun-cache-off | 0.88 / 0.86 | 0.92 / 0.92 | 0.95 / 0.94 |
| 2vcpu/tuned-w2 | 0.98 / 0.98 | 0.99 / 0.98 | 0.99 / 0.99 |
| 2vcpu/tuned-node-w2 | 0.99 / 0.98 | 0.99 / 0.99 | 0.99 / 0.99 |
| 2vcpu/remix-w2 | 0.99 / 0.99 | 0.99 / 0.99 | 0.99 / 0.99 |
| 2vcpu/remix-bun-w2 | 0.99 / 0.99 | 0.99 / 0.99 | 0.99 / 0.99 |

### vCPU probe

bench/vcpu-probe.sh: usable capacity of the 2vcpu tier's vCPUs relative to one of them (a CPU-bound loop), idle and with the load-generator vCPUs busy.

| probe | app vCPUs | ratio idle | ratio load busy |
|---|---|---|---|
| r1-after | 0,2 | 2 | 1.85 |
| r1-before | 0,2 | 2 | 1.96 |
| r2-after | 0,2 | 1.99 | 1.98 |
| r2-before | 0,2 | 2 | 1.99 |
| r3-after | 0,2 | 1.81 | 2.03 |
| r3-before | 0,2 | 1.98 | 2.16 |
| r4-after | 0,2 | 2.02 | 2.01 |
| r4-before | 0,2 | 1.95 | 2.01 |
| r5-after | 0,2 | 2 | 1.96 |
| r5-before | 0,2 | 1.95 | 1.95 |

## 2. Per configuration

Median over repetitions (min–max). Peak: each repetition's best level (most rps among its levels that are not capped); the level column counts how often each level was the best. RSS: rss_peak_mb, the largest over all levels of a repetition. Errors: error_pct as recorded, then without oha's own "Too many open files" errors (w/o fd; see Caveats).

| config | reps | peak rps | peak level | rps @256 | rps @1024 | p99 ms @256 | p99 ms @1024 | errors % @1024 | w/o fd @1024 | errors % @2048 | w/o fd @2048 | RSS peak MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1vcpu/go-cache-on | 5 | 36,279 (35,881–36,931) | 16 (×4), 64 | 32,434 (27,099–33,278) | 26,977 (25,115–28,510) †2 | 16.4 (15.9–19.3) | 57.6 (55.5–67.1) †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 | 115 (114–115) |
| 1vcpu/go-cache-off | 5 | 896 (870–937) | 1 (×2), 64 (×2), 16 | 857 (830–904) †2 | 864 (673–884) †1 | 454.2 (423.4–1,861.0) †2 | 1,941.5 (1,465.4–4,914.5) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 136 (132–167) |
| 1vcpu/tuned-cache-on | 5 | 10,809 (10,509–11,158) †1 | 64 (×4), 1024 | 9,721 (8,993–9,948) †1 | 10,121 (9,804–10,891) | 159.1 (95.9–206.6) †1 | 421.0 (189.7–764.9) | 0.00 | 0.00 | 0.00 †3 | 0.00 †3 | 343 (335–348) |
| 1vcpu/tuned-cache-off | 5 | 767 (749–785) †1 | 16 (×3), 64, 256 | 762 (680–778) †1 | 720 (690–766) †1 | 375.5 (366.5–455.1) †1 | 1,487.5 (1,372.8–1,621.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 †4 | 0.00 †4 | 90 (87–93) |
| 1vcpu/tuned-node-cache-on | 5 | 4,600 (4,482–4,799) | 16 (×3), 64 (×2) | 4,354 (4,185–4,588) †2 | 4,313 (4,119–4,679) †2 | 87.0 (62.2–237.1) †2 | 118.7 (104.9–267.8) †2 | 0.05 (0.00–0.39) †2 | 0.05 (0.00–0.39) †2 | 0.40 (0.31–1.98) †3 | 0.40 (0.31–1.98) †3 | 645 (601–717) |
| 1vcpu/tuned-node-cache-off | 5 | 503 (457–506) †2 | 1 (×5) | 274 (252–280) †1 | 262 (257–268) | 7,430.4 (7,390.7–8,212.1) †1 | 6,557.9 (4,301.6–7,076.5) | 2.92 (0.89–5.91) | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) †2 | 6.31 (4.33–12.80) †2 | 1,038 (893–1,134) |
| 1vcpu/remix-cache-on | 5 | 5,735 (5,459–5,889) †1 | 16 (×5) | 4,831 (4,398–4,985) | 4,614 (4,149–4,723) †1 | 321.2 (304.9–374.0) | 376.1 (367.9–450.7) †1 | 0.03 (0.00–0.04) †1 | 0.03 (0.00–0.04) †1 | 1.11 (0.02–1.44) †3 | 1.11 (0.02–1.44) †3 | 593 (562–599) |
| 1vcpu/remix-cache-off | 5 | 438 (430–442) †1 | 1 (×5) | 216 (199–226) †1 | 204 (203–212) †1 | 10,259.8 (10,169.5–10,404.8) †1 | 9,701.4 (9,061.1–10,260.7) †1 | 0.81 (0.00–2.64) †1 | 0.81 (0.00–2.64) †1 | 5.48 (0.00–30.59) †1 | 5.48 (0.00–30.59) †1 | 867 (719–957) |
| 1vcpu/remix-bun-cache-on | 5 | 11,381 (11,136–11,595) †1 | 64 (×3), 16 (×2) | 10,635 (10,102–11,171) †1 | 10,885 (10,452–11,342) †1 | 69.2 (64.4–77.2) †1 | 175.2 (156.4–330.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 | 677 (650–686) |
| 1vcpu/remix-bun-cache-off | 5 | 552 (546–557) | 16 (×4), 64 | 497 (487–511) | 450 (446–471) †1 | 874.7 (848.7–906.5) | 3,416.1 (2,900.8–3,718.9) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 1,532 (1,477–1,582) |
| 2vcpu/go-cache-on | 5 | 68,836 (59,335–69,528) †1 | 64 (×4), 256 | 63,484 (53,501–65,239) | 50,094 (44,256–51,428) †2 | 11.7 (11.6–14.0) | 38.2 (34.7–41.2) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 | 119 (118–119) |
| 2vcpu/go-cache-off | 5 | 1,822 (1,736–1,863) †1 | 16 (×4), 256 | 1,736 (1,717–1,794) †1 | 1,721 (1,712–1,774) | 183.3 (162.2–186.3) †1 | 634.5 (621.0–647.6) | 0.00 | 0.00 | 0.00 | 0.00 | 245 (243–246) |
| 2vcpu/tuned-cache-on | 5 | 11,946 (10,938–12,051) | 1024 (×3), 16, 2048 | 11,182 (10,589–11,597) †1 | 11,946 (10,593–12,051) | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 | 370 (323–395) |
| 2vcpu/tuned-cache-off | 5 | 767 (756–802) | 64 (×4), 1024 | 762 (749–789) | 756 (749–796) | 380.6 (362.6–416.2) | 1,446.5 (1,411.1–1,489.2) | 0.00 | 0.00 | 0.00 | 0.00 | 92 (87–96) |
| 2vcpu/tuned-node-cache-on | 5 | 4,657 (4,566–4,775) | 16 (×3), 1024 (×2) | 4,549 (4,464–4,643) | 4,479 (4,414–4,657) | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 0.00 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) | 571 (546–630) |
| 2vcpu/tuned-node-cache-off | 5 | 781 (702–797) †1 | 16 (×5) | 597 (549–607) †1 | 643 (565–661) †1 | 5,753.3 (5,633.5–6,290.9) †1 | 1,617.0 (875.0–5,410.2) †1 | 0.00 (0.00–0.64) †1 | 0.00 (0.00–0.64) †1 | 2.02 (0.00–7.96) †1 | 2.02 (0.00–7.96) †1 | 1,683 (1,412–1,947) |
| 2vcpu/remix-cache-on | 5 | 6,810 (5,952–8,308) | 16 (×4), 64 | 6,098 (5,263–8,030) | 5,636 (5,397–7,357) †1 | 132.8 (39.7–174.0) | 212.2 (198.8–232.6) †1 | 0.00 (0.00–0.13) †1 | 0.00 (0.00–0.13) †1 | 0.28 (0.13–1.00) | 0.28 (0.13–1.00) | 709 (634–877) |
| 2vcpu/remix-cache-off | 5 | 682 (501–691) †2 | 16 (×5) | 456 (312–490) †2 | 480 (344–503) †2 | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 | 0.00 (0.00–1.76) †2 | 1,208 (1,027–1,396) |
| 2vcpu/remix-bun-cache-on | 5 | 12,126 (10,690–12,586) | 16 (×4), 256 | 10,690 (10,316–10,798) | 10,376 (8,802–10,778) | 68.9 (62.4–75.0) | 256.9 (205.6–341.6) | 0.00 | 0.00 | 0.00 | 0.00 | 728 (713–742) |
| 2vcpu/remix-bun-cache-off | 5 | 1,046 (979–1,077) †1 | 64 (×3), 16, 256 | 1,000 (909–1,025) †2 | 931 (854–999) †2 | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 | 1,584 (1,477–1,623) |
| 2vcpu/tuned-w2 | 5 | 22,108 (21,696–23,009) | 16 (×2), 64, 256, 2048 | 21,696 (20,011–21,805) †1 | 21,503 (19,978–22,122) †1 | 36.5 (35.5–37.0) †1 | 103.2 (83.4–116.5) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 639 (625–669) |
| 2vcpu/tuned-node-w2 | 5 | 9,265 (8,982–9,292) | 64 (×3), 16, 2048 | 8,943 (8,694–9,143) | 8,926 (8,866–9,029) | 41.2 (37.0–47.6) | 88.5 (85.1–93.5) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 | 1,234 (1,025–1,256) |
| 2vcpu/remix-w2 | 5 | 592 (585–802) †2 | 16 (×5) | 462 (460–486) †2 | 418 (385–441) †3 | 3,182.3 (2,630.0–3,221.0) †2 | 10,019.0 (9,681.4–10,111.3) †3 | 0.00 †3 | 0.00 †3 | 0.00 †3 | 0.00 †3 | 1,169 (1,118–1,222) |
| 2vcpu/remix-bun-w2 | 5 | 1,104 (1,077–1,114) | 64 (×4), 16 | 999 (918–1,035) †1 | 945 (914–965) †1 | 476.8 (456.1–583.8) †1 | 1,859.6 (1,663.5–1,959.3) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 | 1,572 (1,532–1,672) |

## 3. Paired effects

Each cell: B/A per repetition, pairing the two configurations' runs of the same repetition number; median (min–max) over the pairs present in both. Throughput ratios > 1 mean B served more requests per second; p99 ratios > 1 mean B's 99th-percentile latency was higher.

### (a) Runtime: same app, same page cache, same tier

| tier | A | B | pairs | peak rps B/A | rps @256 B/A | rps @1024 B/A | p99 @256 B/A | p99 @1024 B/A |
|---|---|---|---|---|---|---|---|---|
| 1vcpu | remix-cache-on | remix-bun-cache-on | 5 | 1.98 (1.94–2.08) †2 | 2.19 (2.09–2.42) †1 | 2.42 (2.24–2.62) †2 | 0.21 (0.21–0.23) †1 | 0.44 (0.37–0.90) †2 |
| 1vcpu | remix-cache-off | remix-bun-cache-off | 5 | 1.26 (1.25–1.28) †1 | 2.37 (2.19–2.45) †1 | 2.21 (2.12–2.25) †1 | 0.09 (0.08–0.09) †1 | 0.37 (0.28–0.38) †1 |
| 1vcpu | tuned-cache-on | tuned-node-cache-on | 5 | 0.43 (0.42–0.43) †1 | 0.46 (0.43–0.48) †3 | 0.42 (0.38–0.48) †2 | 0.55 (0.32–2.47) †3 | 0.37 (0.14–1.41) †2 |
| 1vcpu | tuned-cache-off | tuned-node-cache-off | 5 | 0.65 (0.58–0.67) †3 | 0.36 (0.33–0.41) †2 | 0.36 (0.35–0.37) †1 | 20.15 (16.84–21.87) †2 | 4.51 (2.81–4.79) †1 |
| 2vcpu | remix-cache-on | remix-bun-cache-on | 5 | 1.73 (1.39–2.09) | 1.73 (1.30–2.04) | 1.60 (1.34–1.93) †1 | 0.52 (0.38–1.86) | 1.17 (1.02–1.47) †1 |
| 2vcpu | remix-cache-off | remix-bun-cache-off | 5 | 1.55 (1.51–1.96) †2 | 2.12 (2.02–3.15) †2 | 1.94 (1.79–2.62) †2 | 0.09 (0.05–0.12) †2 | 0.29 (0.14–0.33) †2 |
| 2vcpu | tuned-cache-on | tuned-node-cache-on | 5 | 0.40 (0.39–0.43) | 0.41 (0.40–0.42) †1 | 0.39 (0.37–0.42) | 1.21 (1.05–1.53) †1 | 0.63 (0.59–0.85) |
| 2vcpu | tuned-cache-off | tuned-node-cache-off | 5 | 0.99 (0.89–1.04) †1 | 0.77 (0.70–0.81) †1 | 0.84 (0.75–0.87) †1 | 15.11 (14.78–15.87) †1 | 1.10 (0.62–3.63) †1 |

### (b) Page cache: on (B) vs off (A)

| tier | A | B | pairs | peak rps B/A | rps @256 B/A | rps @1024 B/A | p99 @256 B/A | p99 @1024 B/A |
|---|---|---|---|---|---|---|---|---|
| 1vcpu | go-cache-off | go-cache-on | 5 | 40.83 (38.72–41.24) | 36.29 (31.62–40.09) †2 | 31.22 (29.90–37.95) †2 | 0.04 (0.01–0.04) †2 | 0.03 (0.01–0.04) †2 |
| 1vcpu | tuned-cache-off | tuned-cache-on | 5 | 14.03 (13.77–14.78) †2 | 12.79 (11.80–14.30) †1 | 14.05 (13.62–15.78) †1 | 0.43 (0.21–0.55) †1 | 0.29 (0.12–0.50) †1 |
| 1vcpu | tuned-node-cache-off | tuned-node-cache-on | 5 | 9.15 (8.93–10.50) †2 | 16.03 (15.31–16.62) †2 | 16.68 (15.37–18.00) †2 | 0.01 (0.01–0.03) †2 | 0.02 (0.01–0.04) †2 |
| 1vcpu | remix-cache-off | remix-cache-on | 5 | 13.06 (12.60–13.45) †2 | 22.26 (19.46–24.34) †1 | 22.42 (20.34–22.86) †2 | 0.03 (0.03–0.04) †1 | 0.04 (0.04–0.05) †2 |
| 1vcpu | remix-bun-cache-off | remix-bun-cache-on | 5 | 20.73 (20.10–21.01) †1 | 21.48 (20.33–22.94) †1 | 23.66 (22.49–25.32) †2 | 0.08 (0.07–0.09) †1 | 0.05 (0.04–0.11) †2 |
| 2vcpu | go-cache-off | go-cache-on | 5 | 37.32 (32.57–39.65) †2 | 35.66 (31.16–36.80) †1 | 28.55 (25.85–29.11) †2 | 0.07 (0.06–0.08) †1 | 0.06 †2 |
| 2vcpu | tuned-cache-off | tuned-cache-on | 5 | 14.90 (14.26–15.92) | 14.17 (13.49–15.48) †1 | 15.01 (14.14–15.92) | 0.14 (0.13–0.16) †1 | 0.11 (0.10–0.11) |
| 2vcpu | tuned-node-cache-off | tuned-node-cache-on | 5 | 6.04 (5.90–6.50) †1 | 7.67 (7.62–8.13) †1 | 7.23 (6.77–7.90) †1 | 0.01 †1 | 0.08 (0.02–0.11) †1 |
| 2vcpu | remix-cache-off | remix-cache-on | 5 | 10.35 (8.73–15.30) †2 | 13.25 (11.54–22.95) †2 | 11.84 (11.19–21.12) †3 | 0.03 (0.01–0.03) †2 | 0.03 (0.02–0.04) †3 |
| 2vcpu | remix-bun-cache-off | remix-bun-cache-on | 5 | 11.69 (10.89–11.88) †1 | 10.75 (10.21–11.35) †2 | 11.18 (9.28–12.62) †2 | 0.14 (0.13–0.16) †2 | 0.15 (0.11–0.19) †2 |

### (c) 1 → 2 vCPUs: same app and page cache

Scaling factor = 2vcpu / 1vcpu. rps per busy core: rps / app_busy_cores at each repetition's best level (medians per tier, then the paired ratio).

| tier | A | B | pairs | peak rps B/A | rps @256 B/A | rps @1024 B/A | p99 @256 B/A | p99 @1024 B/A |
|---|---|---|---|---|---|---|---|---|
| 1vcpu → 2vcpu | go-cache-on | go-cache-on | 5 | 1.86 (1.65–1.92) †1 | 1.97 (1.76–2.23) | 1.82 (1.64–2.05) †3 | 0.71 (0.63–0.76) | 0.65 (0.53–0.71) †3 |
| 1vcpu → 2vcpu | go-cache-off | go-cache-off | 5 | 2.02 (1.94–2.09) †1 | 2.02 (1.96–2.09) †2 | 2.01 (1.95–2.56) †1 | 0.40 (0.09–0.43) †2 | 0.32 (0.13–0.43) †1 |
| 1vcpu → 2vcpu | tuned-cache-on | tuned-cache-on | 5 | 1.08 (1.02–1.15) †1 | 1.12 (1.09–1.25) †1 | 1.18 (0.98–1.23) | 0.31 (0.27–0.58) †1 | 0.34 (0.19–0.84) |
| 1vcpu → 2vcpu | tuned-cache-off | tuned-cache-off | 5 | 1.01 (0.96–1.06) †1 | 0.99 (0.99–1.15) †1 | 1.06 (0.98–1.11) †1 | 1.00 (0.91–1.02) †1 | 0.98 (0.92–1.03) †1 |
| 1vcpu → 2vcpu | tuned-node-cache-on | tuned-node-cache-on | 5 | 1.02 (0.97–1.05) | 1.04 (0.99–1.11) †2 | 1.04 (1.00–1.09) †2 | 0.88 (0.28–1.08) †2 | 0.80 (0.42–0.90) †2 |
| 1vcpu → 2vcpu | tuned-node-cache-off | tuned-node-cache-off | 5 | 1.57 (1.40–1.71) †3 | 2.18 (1.96–2.41) †2 | 2.44 (2.20–2.52) †1 | 0.77 (0.69–0.82) †2 | 0.24 (0.13–0.82) †1 |
| 1vcpu → 2vcpu | remix-cache-on | remix-cache-on | 5 | 1.21 (1.04–1.52) †1 | 1.36 (1.09–1.66) | 1.36 (1.16–1.60) †2 | 0.39 (0.12–0.57) | 0.54 (0.45–0.63) †2 |
| 1vcpu → 2vcpu | remix-cache-off | remix-cache-off | 5 | 1.55 (1.14–1.60) †2 | 2.10 (1.44–2.46) †3 | 2.35 (1.69–2.37) †2 | 0.50 (0.39–0.89) †3 | 0.65 (0.63–1.37) †2 |
| 1vcpu → 2vcpu | remix-bun-cache-on | remix-bun-cache-on | 5 | 1.07 (0.92–1.12) †1 | 1.00 (0.94–1.06) †1 | 0.91 (0.83–1.00) †1 | 0.97 (0.94–1.07) †1 | 1.25 (1.03–1.73) †1 |
| 1vcpu → 2vcpu | remix-bun-cache-off | remix-bun-cache-off | 5 | 1.90 (1.76–1.97) †1 | 2.01 (1.84–2.10) †2 | 2.01 (1.86–2.22) †2 | 0.55 (0.52–0.59) †2 | 0.55 (0.49–0.63) †2 |

| config | rps per busy core, 1vcpu | rps per busy core, 2vcpu | 2vcpu / 1vcpu |
|---|---|---|---|
| go-cache-on | 37,171 (36,726–37,839) | 37,128 (31,561–37,542) †1 | 0.98 (0.86–1.01) †1 |
| go-cache-off | 916 (901–946) | 925 (879–946) †1 | 1.01 (0.97–1.03) †1 |
| tuned-cache-on | 10,951 (10,669–11,305) †1 | 11,334 (10,487–11,610) | 1.01 (0.97–1.09) †1 |
| tuned-cache-off | 774 (756–793) †1 | 748 (730–788) | 0.97 (0.92–1.03) †1 |
| tuned-node-cache-on | 4,661 (4,536–4,852) | 4,588 (4,476–4,709) | 0.99 (0.95–1.00) |
| tuned-node-cache-off | 511 (467–515) †2 | 443 (405–456) †1 | 0.89 (0.79–0.95) †3 |
| remix-cache-on | 5,787 (5,525–5,925) †1 | 5,596 (5,140–8,226) | 0.99 (0.89–1.49) †1 |
| remix-cache-off | 446 (437–449) †1 | 411 (305–413) †2 | 0.92 (0.68–0.94) †2 |
| remix-bun-cache-on | 11,531 (11,283–11,760) †1 | 11,418 (9,798–11,998) | 0.99 (0.83–1.04) †1 |
| remix-bun-cache-off | 557 (551–563) | 606 (535–618) †1 | 1.08 (0.96–1.12) †1 |

### (d) Cluster: two workers (B, as shipped) vs one process as shipped (A), 2vcpu

| tier | A | B | pairs | peak rps B/A | rps @256 B/A | rps @1024 B/A | p99 @256 B/A | p99 @1024 B/A |
|---|---|---|---|---|---|---|---|---|
| 2vcpu | tuned-cache-on | tuned-w2 | 5 | 1.92 (1.83–2.02) | 1.88 (1.85–2.05) †2 | 1.84 (1.72–1.95) †1 | 0.66 (0.62–0.71) †2 | 0.68 (0.56–0.73) †1 |
| 2vcpu | tuned-node-cache-on | tuned-node-w2 | 5 | 1.97 (1.92–2.00) | 1.97 (1.91–2.00) | 1.99 (1.92–2.01) | 0.62 (0.53–0.76) | 0.98 (0.68–1.02) |
| 2vcpu | remix-cache-off | remix-w2 | 5 | 0.93 (0.85–1.18) †4 | 1.06 (0.94–1.47) †3 | 0.91 (0.77–1.19) †3 | 0.61 (0.35–0.80) †3 | 1.53 (0.81–1.65) †3 |
| 2vcpu | remix-bun-cache-off | remix-bun-w2 | 5 | 1.03 (1.02–1.14) †1 | 0.99 (0.93–1.14) †2 | 1.03 (0.91–1.11) †2 | 0.96 (0.92–1.19) †2 | 1.01 (0.89–1.07) †2 |

Worker CPU split: each process's share of the store's CPU seconds during the level (procs_cpu), median over repetitions; workers listed larger first. Flag: a worker below 30 % of the store's CPU in any repetition.

| config | conns | reps | worker shares % | primary % | helpers % | flag |
|---|---|---|---|---|---|---|
| 2vcpu/tuned-w2 | 256 | 5 | 50.1 / 49.9 | 0.0 | 0.0 |  |
| 2vcpu/tuned-w2 | 1024 | 5 | 50.0 / 50.0 | 0.0 | 0.0 |  |
| 2vcpu/tuned-node-w2 | 256 | 5 | 50.0 / 49.8 | 0.1 (0.1–0.2) | 0.1 (0.0–0.1) |  |
| 2vcpu/tuned-node-w2 | 1024 | 5 | 49.9 / 49.6 | 0.4 (0.4–0.5) | 0.0 (0.0–0.1) |  |
| 2vcpu/remix-w2 | 256 | 5 | 50.4 / 49.5 | 0.2 | 0.0 |  |
| 2vcpu/remix-w2 | 1024 | 5 | 50.2 / 49.6 | 0.2 (0.2–0.3) | 0.0 |  |
| 2vcpu/remix-bun-w2 | 256 | 5 | 50.1 / 49.9 | 0.0 | 0.0 |  |
| 2vcpu/remix-bun-w2 | 1024 | 5 | 50.0 / 50.0 | 0.0 | 0.0 |  |

### (e) Tail latency and errors side by side

The pairs above, each side's own median (min–max) over repetitions.

| effect | tier | side | config | p99 ms @256 | p99 ms @1024 | errors % @1024 | w/o fd @1024 | errors % @2048 | w/o fd @2048 |
|---|---|---|---|---|---|---|---|---|---|
| runtime | 1vcpu | A | 1vcpu/remix-cache-on | 321.2 (304.9–374.0) | 376.1 (367.9–450.7) †1 | 0.03 (0.00–0.04) †1 | 0.03 (0.00–0.04) †1 | 1.11 (0.02–1.44) †3 | 1.11 (0.02–1.44) †3 |
|  |  | B | 1vcpu/remix-bun-cache-on | 69.2 (64.4–77.2) †1 | 175.2 (156.4–330.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 |
| runtime | 1vcpu | A | 1vcpu/remix-cache-off | 10,259.8 (10,169.5–10,404.8) †1 | 9,701.4 (9,061.1–10,260.7) †1 | 0.81 (0.00–2.64) †1 | 0.81 (0.00–2.64) †1 | 5.48 (0.00–30.59) †1 | 5.48 (0.00–30.59) †1 |
|  |  | B | 1vcpu/remix-bun-cache-off | 874.7 (848.7–906.5) | 3,416.1 (2,900.8–3,718.9) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
| runtime | 1vcpu | A | 1vcpu/tuned-cache-on | 159.1 (95.9–206.6) †1 | 421.0 (189.7–764.9) | 0.00 | 0.00 | 0.00 †3 | 0.00 †3 |
|  |  | B | 1vcpu/tuned-node-cache-on | 87.0 (62.2–237.1) †2 | 118.7 (104.9–267.8) †2 | 0.05 (0.00–0.39) †2 | 0.05 (0.00–0.39) †2 | 0.40 (0.31–1.98) †3 | 0.40 (0.31–1.98) †3 |
| runtime | 1vcpu | A | 1vcpu/tuned-cache-off | 375.5 (366.5–455.1) †1 | 1,487.5 (1,372.8–1,621.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 †4 | 0.00 †4 |
|  |  | B | 1vcpu/tuned-node-cache-off | 7,430.4 (7,390.7–8,212.1) †1 | 6,557.9 (4,301.6–7,076.5) | 2.92 (0.89–5.91) | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) †2 | 6.31 (4.33–12.80) †2 |
| runtime | 2vcpu | A | 2vcpu/remix-cache-on | 132.8 (39.7–174.0) | 212.2 (198.8–232.6) †1 | 0.00 (0.00–0.13) †1 | 0.00 (0.00–0.13) †1 | 0.28 (0.13–1.00) | 0.28 (0.13–1.00) |
|  |  | B | 2vcpu/remix-bun-cache-on | 68.9 (62.4–75.0) | 256.9 (205.6–341.6) | 0.00 | 0.00 | 0.00 | 0.00 |
| runtime | 2vcpu | A | 2vcpu/remix-cache-off | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 | 0.00 (0.00–1.76) †2 |
|  |  | B | 2vcpu/remix-bun-cache-off | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
| runtime | 2vcpu | A | 2vcpu/tuned-cache-on | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/tuned-node-cache-on | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 0.00 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) |
| runtime | 2vcpu | A | 2vcpu/tuned-cache-off | 380.6 (362.6–416.2) | 1,446.5 (1,411.1–1,489.2) | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  | B | 2vcpu/tuned-node-cache-off | 5,753.3 (5,633.5–6,290.9) †1 | 1,617.0 (875.0–5,410.2) †1 | 0.00 (0.00–0.64) †1 | 0.00 (0.00–0.64) †1 | 2.02 (0.00–7.96) †1 | 2.02 (0.00–7.96) †1 |
| cache | 1vcpu | A | 1vcpu/go-cache-off | 454.2 (423.4–1,861.0) †2 | 1,941.5 (1,465.4–4,914.5) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
|  |  | B | 1vcpu/go-cache-on | 16.4 (15.9–19.3) | 57.6 (55.5–67.1) †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 |
| cache | 1vcpu | A | 1vcpu/tuned-cache-off | 375.5 (366.5–455.1) †1 | 1,487.5 (1,372.8–1,621.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 †4 | 0.00 †4 |
|  |  | B | 1vcpu/tuned-cache-on | 159.1 (95.9–206.6) †1 | 421.0 (189.7–764.9) | 0.00 | 0.00 | 0.00 †3 | 0.00 †3 |
| cache | 1vcpu | A | 1vcpu/tuned-node-cache-off | 7,430.4 (7,390.7–8,212.1) †1 | 6,557.9 (4,301.6–7,076.5) | 2.92 (0.89–5.91) | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) †2 | 6.31 (4.33–12.80) †2 |
|  |  | B | 1vcpu/tuned-node-cache-on | 87.0 (62.2–237.1) †2 | 118.7 (104.9–267.8) †2 | 0.05 (0.00–0.39) †2 | 0.05 (0.00–0.39) †2 | 0.40 (0.31–1.98) †3 | 0.40 (0.31–1.98) †3 |
| cache | 1vcpu | A | 1vcpu/remix-cache-off | 10,259.8 (10,169.5–10,404.8) †1 | 9,701.4 (9,061.1–10,260.7) †1 | 0.81 (0.00–2.64) †1 | 0.81 (0.00–2.64) †1 | 5.48 (0.00–30.59) †1 | 5.48 (0.00–30.59) †1 |
|  |  | B | 1vcpu/remix-cache-on | 321.2 (304.9–374.0) | 376.1 (367.9–450.7) †1 | 0.03 (0.00–0.04) †1 | 0.03 (0.00–0.04) †1 | 1.11 (0.02–1.44) †3 | 1.11 (0.02–1.44) †3 |
| cache | 1vcpu | A | 1vcpu/remix-bun-cache-off | 874.7 (848.7–906.5) | 3,416.1 (2,900.8–3,718.9) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
|  |  | B | 1vcpu/remix-bun-cache-on | 69.2 (64.4–77.2) †1 | 175.2 (156.4–330.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 |
| cache | 2vcpu | A | 2vcpu/go-cache-off | 183.3 (162.2–186.3) †1 | 634.5 (621.0–647.6) | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  | B | 2vcpu/go-cache-on | 11.7 (11.6–14.0) | 38.2 (34.7–41.2) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
| cache | 2vcpu | A | 2vcpu/tuned-cache-off | 380.6 (362.6–416.2) | 1,446.5 (1,411.1–1,489.2) | 0.00 | 0.00 | 0.00 | 0.00 |
|  |  | B | 2vcpu/tuned-cache-on | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 |
| cache | 2vcpu | A | 2vcpu/tuned-node-cache-off | 5,753.3 (5,633.5–6,290.9) †1 | 1,617.0 (875.0–5,410.2) †1 | 0.00 (0.00–0.64) †1 | 0.00 (0.00–0.64) †1 | 2.02 (0.00–7.96) †1 | 2.02 (0.00–7.96) †1 |
|  |  | B | 2vcpu/tuned-node-cache-on | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 0.00 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) |
| cache | 2vcpu | A | 2vcpu/remix-cache-off | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 | 0.00 (0.00–1.76) †2 |
|  |  | B | 2vcpu/remix-cache-on | 132.8 (39.7–174.0) | 212.2 (198.8–232.6) †1 | 0.00 (0.00–0.13) †1 | 0.00 (0.00–0.13) †1 | 0.28 (0.13–1.00) | 0.28 (0.13–1.00) |
| cache | 2vcpu | A | 2vcpu/remix-bun-cache-off | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/remix-bun-cache-on | 68.9 (62.4–75.0) | 256.9 (205.6–341.6) | 0.00 | 0.00 | 0.00 | 0.00 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/go-cache-on | 16.4 (15.9–19.3) | 57.6 (55.5–67.1) †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 | 0.00 †2 |
|  |  | B | 2vcpu/go-cache-on | 11.7 (11.6–14.0) | 38.2 (34.7–41.2) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/go-cache-off | 454.2 (423.4–1,861.0) †2 | 1,941.5 (1,465.4–4,914.5) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/go-cache-off | 183.3 (162.2–186.3) †1 | 634.5 (621.0–647.6) | 0.00 | 0.00 | 0.00 | 0.00 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/tuned-cache-on | 159.1 (95.9–206.6) †1 | 421.0 (189.7–764.9) | 0.00 | 0.00 | 0.00 †3 | 0.00 †3 |
|  |  | B | 2vcpu/tuned-cache-on | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/tuned-cache-off | 375.5 (366.5–455.1) †1 | 1,487.5 (1,372.8–1,621.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 †4 | 0.00 †4 |
|  |  | B | 2vcpu/tuned-cache-off | 380.6 (362.6–416.2) | 1,446.5 (1,411.1–1,489.2) | 0.00 | 0.00 | 0.00 | 0.00 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/tuned-node-cache-on | 87.0 (62.2–237.1) †2 | 118.7 (104.9–267.8) †2 | 0.05 (0.00–0.39) †2 | 0.05 (0.00–0.39) †2 | 0.40 (0.31–1.98) †3 | 0.40 (0.31–1.98) †3 |
|  |  | B | 2vcpu/tuned-node-cache-on | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 0.00 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/tuned-node-cache-off | 7,430.4 (7,390.7–8,212.1) †1 | 6,557.9 (4,301.6–7,076.5) | 2.92 (0.89–5.91) | 2.92 (0.89–5.91) | 6.31 (4.33–12.80) †2 | 6.31 (4.33–12.80) †2 |
|  |  | B | 2vcpu/tuned-node-cache-off | 5,753.3 (5,633.5–6,290.9) †1 | 1,617.0 (875.0–5,410.2) †1 | 0.00 (0.00–0.64) †1 | 0.00 (0.00–0.64) †1 | 2.02 (0.00–7.96) †1 | 2.02 (0.00–7.96) †1 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/remix-cache-on | 321.2 (304.9–374.0) | 376.1 (367.9–450.7) †1 | 0.03 (0.00–0.04) †1 | 0.03 (0.00–0.04) †1 | 1.11 (0.02–1.44) †3 | 1.11 (0.02–1.44) †3 |
|  |  | B | 2vcpu/remix-cache-on | 132.8 (39.7–174.0) | 212.2 (198.8–232.6) †1 | 0.00 (0.00–0.13) †1 | 0.00 (0.00–0.13) †1 | 0.28 (0.13–1.00) | 0.28 (0.13–1.00) |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/remix-cache-off | 10,259.8 (10,169.5–10,404.8) †1 | 9,701.4 (9,061.1–10,260.7) †1 | 0.81 (0.00–2.64) †1 | 0.81 (0.00–2.64) †1 | 5.48 (0.00–30.59) †1 | 5.48 (0.00–30.59) †1 |
|  |  | B | 2vcpu/remix-cache-off | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 | 0.00 (0.00–1.76) †2 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/remix-bun-cache-on | 69.2 (64.4–77.2) †1 | 175.2 (156.4–330.8) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 |
|  |  | B | 2vcpu/remix-bun-cache-on | 68.9 (62.4–75.0) | 256.9 (205.6–341.6) | 0.00 | 0.00 | 0.00 | 0.00 |
| vcpus | 1vcpu → 2vcpu | A | 1vcpu/remix-bun-cache-off | 874.7 (848.7–906.5) | 3,416.1 (2,900.8–3,718.9) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/remix-bun-cache-off | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
| cluster | 2vcpu | A | 2vcpu/tuned-cache-on | 54.5 (49.8–59.4) †1 | 149.0 (143.6–159.3) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/tuned-w2 | 36.5 (35.5–37.0) †1 | 103.2 (83.4–116.5) †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 | 0.00 †1 |
| cluster | 2vcpu | A | 2vcpu/tuned-node-cache-on | 66.5 (59.8–76.3) | 95.0 (84.2–124.7) | 0.00 | 0.00 | 1.36 (0.68–1.52) | 1.36 (0.68–1.52) |
|  |  | B | 2vcpu/tuned-node-w2 | 41.2 (37.0–47.6) | 88.5 (85.1–93.5) | 0.00 | 0.00 | 0.00 †1 | 0.00 †1 |
| cluster | 2vcpu | A | 2vcpu/remix-cache-off | 5,125.8 (4,000.5–9,185.1) †2 | 6,328.4 (6,140.2–12,432.7) †2 | 0.00 †2 | 0.00 †2 | 0.00 (0.00–1.76) †2 | 0.00 (0.00–1.76) †2 |
|  |  | B | 2vcpu/remix-w2 | 3,182.3 (2,630.0–3,221.0) †2 | 10,019.0 (9,681.4–10,111.3) †3 | 0.00 †3 | 0.00 †3 | 0.00 †3 | 0.00 †3 |
| cluster | 2vcpu | A | 2vcpu/remix-bun-cache-off | 488.5 (457.6–517.5) †2 | 1,827.5 (1,767.7–2,090.3) †2 | 0.00 †2 | 0.00 †2 | 0.00 †1 | 0.00 †1 |
|  |  | B | 2vcpu/remix-bun-w2 | 476.8 (456.1–583.8) †1 | 1,859.6 (1,663.5–1,959.3) †1 | 0.00 †1 | 0.00 †1 | 0.00 | 0.00 |

### (f) Memory

rss_peak_mb, the largest over the levels of a repetition; median (min–max) over repetitions.

| store | 1vcpu cache off | 1vcpu cache on | 2vcpu cache off | 2vcpu cache on | 2vcpu w2 (as shipped) |
|---|---|---|---|---|---|
| go | 136 (132–167) | 115 (114–115) | 245 (243–246) | 119 (118–119) | — |
| tuned | 90 (87–93) | 343 (335–348) | 92 (87–96) | 370 (323–395) | 639 (625–669) |
| tuned-node | 1,038 (893–1,134) | 645 (601–717) | 1,683 (1,412–1,947) | 571 (546–630) | 1,234 (1,025–1,256) |
| remix | 867 (719–957) | 593 (562–599) | 1,208 (1,027–1,396) | 709 (634–877) | 1,169 (1,118–1,222) |
| remix-bun | 1,532 (1,477–1,582) | 677 (650–686) | 1,584 (1,477–1,623) | 728 (713–742) | 1,572 (1,532–1,672) |

## 6. Caveats

- **As shipped.** as_shipped marks the store's own default page cache: go, tuned and tuned-node with the cache on, remix and remix-bun with it off, and every two-worker extra (PAGE_CACHE unset). As shipped here: `1vcpu/go-cache-on`, `1vcpu/tuned-cache-on`, `1vcpu/tuned-node-cache-on`, `1vcpu/remix-cache-off`, `1vcpu/remix-bun-cache-off`, `2vcpu/go-cache-on`, `2vcpu/tuned-cache-on`, `2vcpu/tuned-node-cache-on`, `2vcpu/remix-cache-off`, `2vcpu/remix-bun-cache-off`, `2vcpu/tuned-w2`, `2vcpu/tuned-node-w2`, `2vcpu/remix-w2`, `2vcpu/remix-bun-w2`. Every other primary configuration changes the store's default.
- **What the caches serve.** The Datastar cache (tuned, tuned-node) serves guests without a cart; Remix's cache serves only requests without a Cookie header; Go's as-shipped cache is a bounded LRU without TTL. oha sends no cookies, so with the cache on every measured request is eligible for a hit in every store; real traffic with sessions would hit less, differently per store.
- **Steal.** 140 of 720 levels (19%) carry the steal flag (> 2 % on the app or load-generator vCPUs). They are kept and marked; section 1 gives the magnitudes.
- **vCPU layout.** The letter ran the store on vCPU 0 and oha on vCPU 1 of its VM. Here: app vCPUs 1vcpu: 0; 2vcpu: 0,2, oha on vCPUs 4-7, harness and browser on 1,3. The guest reports vCPUs 0-1, 2-3, 4-5 and 6-7 as sharing L1/L2. All allocations are vCPUs; nothing here says which physical cores or SMT threads they ran on.
- **Pairing.** Repetitions are paired by number; both runs of a pair belong to the same pass over the configurations but not to the same minute.
