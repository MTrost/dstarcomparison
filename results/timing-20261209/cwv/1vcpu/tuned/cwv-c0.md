
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.9ms / 168ms | 0.9ms / 168ms | 167.2ms | 167.1ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.8ms / 140ms | 0.7ms / 148ms | 139.4ms | 147.2ms | 23.1 | 23.1 | 0 / 0 |
| Category | 1.1ms / 156ms | 0.7ms / 152ms | 154.8ms | 151.3ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 0.8ms / 144ms | 0.7ms / 136ms | 143.1ms | 135.3ms | 23.1 | 23.1 | 0 / 0 |
| Product | 0.7ms / 140ms | 0.7ms / 140ms | 139.3ms | 139.3ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 152ms | 148ms | -4ms |
| Collection | 124ms | 132ms | +8ms |
| Category | 148ms | 148ms | +0ms |
| Subcategory | 140ms | 124ms | -16ms |
| Product | 128ms | 128ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 252ms (251.3ms) | 260ms (259.2ms) | 21ms / 23ms | 0 / 0 |
| Category | 216ms (215ms) | 232ms (231.3ms) | 2ms / 0ms | 0 / 0 |
| Product | 248ms (246.4ms) | 240ms (238.9ms) | 28ms / 16ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 20ms | 32ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 24ms / 16ms |
