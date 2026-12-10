
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 37.5ms / 180ms | 69.3ms / 200ms | 142.2ms | 133ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 34.8ms / 148ms | 36.1ms / 148ms | 113.2ms | 117.9ms | 23.2 | 23.2 | 0 / 0 |
| Category | 36.2ms / 164ms | 41ms / 168ms | 127.8ms | 133.6ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 35.5ms / 156ms | 41.1ms / 160ms | 120.5ms | 122.3ms | 23.2 | 23.2 | 0 / 0 |
| Product | 39.8ms / 204ms | 40.1ms / 216ms | 171.6ms | 177.6ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 196ms | 192ms | -4ms |
| Collection | 164ms | 148ms | -16ms |
| Category | 176ms | 188ms | +12ms |
| Subcategory | 156ms | 160ms | +4ms |
| Product | 152ms | 156ms | +4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 256ms (219.1ms) | 252ms (211.3ms) | 33ms / 25ms | 0 / 0 |
| Category | 248ms (207ms) | 248ms (208.4ms) | 26ms / 35ms | 0 / 0 |
| Product | 300ms (254.8ms) | 292ms (261.7ms) | 3ms / 19ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
