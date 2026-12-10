
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 37.1ms / 184ms | 35.9ms / 192ms | 141.5ms | 146.3ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 34.9ms / 168ms | 39.7ms / 156ms | 114.3ms | 110.4ms | 23.1 | 23.1 | 0 / 0 |
| Category | 37.4ms / 180ms | 31ms / 176ms | 139.2ms | 138.8ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 36.3ms / 168ms | 52.5ms / 180ms | 131.9ms | 119.4ms | 23.1 | 23.1 | 0 / 0 |
| Product | 29.8ms / 168ms | 36.1ms / 184ms | 135.4ms | 136.6ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 236ms | 248ms | +12ms |
| Collection | 168ms | 160ms | -8ms |
| Category | 204ms | 196ms | -8ms |
| Subcategory | 168ms | 172ms | +4ms |
| Product | 164ms | 176ms | +12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 272ms (232.9ms) | 276ms (241.4ms) | 29ms / 35ms | 0 / 0 |
| Category | 244ms (206.5ms) | 268ms (224.1ms) | 47ms / 7ms | 0 / 0 |
| Product | 236ms (200.2ms) | 240ms (208.8ms) | 28ms / 38ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
