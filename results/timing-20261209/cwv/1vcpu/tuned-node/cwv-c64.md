
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 49.3ms / 200ms | 48.2ms / 208ms | 146.7ms | 158.5ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 32.9ms / 140ms | 38.6ms / 148ms | 107.3ms | 113.9ms | 23.2 | 23.2 | 0 / 0 |
| Category | 34.9ms / 156ms | 38.4ms / 156ms | 121.2ms | 121.3ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 40.4ms / 160ms | 34.7ms / 144ms | 122.7ms | 108.5ms | 23.2 | 23.2 | 0 / 0 |
| Product | 37.5ms / 196ms | 35.5ms / 200ms | 155.7ms | 167ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 220ms | 228ms | +8ms |
| Collection | 152ms | 164ms | +12ms |
| Category | 184ms | 196ms | +12ms |
| Subcategory | 160ms | 156ms | -4ms |
| Product | 152ms | 152ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 232ms (184.6ms) | 232ms (195.9ms) | 11ms / 18ms | 0 / 0 |
| Category | 240ms (197.3ms) | 240ms (196.9ms) | 32ms / 25ms | 0 / 0 |
| Product | 272ms (229ms) | 284ms (243.5ms) | 0ms / 3ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 20ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
