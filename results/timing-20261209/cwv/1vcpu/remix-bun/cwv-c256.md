
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 823.3ms / 964ms | 586.2ms / 720ms | 128.5ms | 137.8ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 482.9ms / 580ms | 737.8ms / 840ms | 117.7ms | 102.2ms | 52.3 | 52.3 | 0 / 0 |
| Category | 804.7ms / 944ms | 712.4ms / 872ms | 139.3ms | 135.9ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 330.4ms / 452ms | 446.4ms / 556ms | 109.6ms | 110ms | 52.3 | 52.3 | 0 / 0 |
| Product | 441.3ms / 892ms | 787.7ms / 1084ms | 450.7ms | 349.1ms | 53.8 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 1312ms | 1168ms | -144ms |
| Collection | 580ms | 624ms | +44ms |
| Category | 1248ms | 1256ms | +8ms |
| Subcategory | 548ms | 584ms | +36ms |
| Product | 812ms | 680ms | -132ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 1120ms (190.9ms) | 836ms (200.1ms) | 22ms / 26ms | 0 / 0 |
| Category | 748ms (177.7ms) | 656ms (185ms) | 24ms / 24ms | 0 / 0 |
| Product | 920ms (403.5ms) | 1008ms (321.9ms) | 23ms / 14ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 48ms / 16ms | 48ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 24ms |
