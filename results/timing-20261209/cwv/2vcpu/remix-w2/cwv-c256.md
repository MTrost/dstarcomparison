
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1049.5ms / 1184ms | 1265.1ms / 1408ms | 133.1ms | 126.1ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 594ms / 700ms | 673.8ms / 780ms | 109ms | 106.7ms | 52.3 | 52.3 | 0 / 0 |
| Category | 626.6ms / 756ms | 643.4ms / 764ms | 118.6ms | 117.9ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 848ms / 944ms | 659.7ms / 764ms | 112.7ms | 107.3ms | 52.3 | 52.3 | 0 / 0 |
| Product | 852.7ms / 1636ms | 750.2ms / 1456ms | 761.4ms | 737.8ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 1152ms | 1184ms | +32ms |
| Collection | 720ms | 632ms | -88ms |
| Category | 708ms | 824ms | +116ms |
| Subcategory | 700ms | 736ms | +36ms |
| Product | 860ms | 744ms | -116ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 1404ms (193.7ms) | 1440ms (194.3ms) | 18ms / 25ms | 0 / 0 |
| Category | 992ms (195ms) | 1004ms (189.2ms) | 35ms / 29ms | 0 / 0 |
| Product | 1632ms (754.5ms) | 1512ms (724.5ms) | 21ms / 19ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
