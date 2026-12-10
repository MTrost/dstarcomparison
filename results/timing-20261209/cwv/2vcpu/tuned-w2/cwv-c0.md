
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1ms / 184ms | 1ms / 180ms | 183ms | 179ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.9ms / 144ms | 0.8ms / 144ms | 143.3ms | 143.3ms | 23.1 | 23.1 | 0 / 0 |
| Category | 0.8ms / 176ms | 0.8ms / 168ms | 175.1ms | 167.1ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 0.7ms / 140ms | 0.8ms / 136ms | 139.1ms | 135.3ms | 23.1 | 23.1 | 0 / 0 |
| Product | 0.8ms / 140ms | 0.7ms / 144ms | 139.3ms | 143.2ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 156ms | 172ms | +16ms |
| Collection | 132ms | 132ms | +0ms |
| Category | 152ms | 148ms | -4ms |
| Subcategory | 128ms | 132ms | +4ms |
| Product | 140ms | 132ms | -8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 244ms (243.2ms) | 244ms (243.2ms) | 0ms / 18ms | 0 / 0 |
| Category | 216ms (215.2ms) | 216ms (215.3ms) | 0ms / 0ms | 0 / 0 |
| Product | 216ms (215.4ms) | 220ms (219.3ms) | 0ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
