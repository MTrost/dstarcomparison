
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.4ms / 140ms | 0.3ms / 148ms | 139.7ms | 147.8ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.4ms / 124ms | 0.4ms / 120ms | 122.7ms | 119.4ms | 23.1 | 23.1 | 0 / 0 |
| Category | 0.3ms / 128ms | 0.5ms / 144ms | 127.8ms | 143.5ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 0.3ms / 108ms | 0.2ms / 112ms | 107.7ms | 111.6ms | 23.1 | 23.1 | 0 / 0 |
| Product | 0.3ms / 116ms | 0.3ms / 116ms | 115.7ms | 115.7ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 136ms | 144ms | +8ms |
| Collection | 100ms | 104ms | +4ms |
| Category | 120ms | 120ms | +0ms |
| Subcategory | 100ms | 92ms | -8ms |
| Product | 100ms | 108ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 216ms (215.6ms) | 208ms (207.7ms) | 19ms / 18ms | 0 / 0 |
| Category | 212ms (211.7ms) | 196ms (194.1ms) | 30ms / 33ms | 0 / 0 |
| Product | 200ms (199.8ms) | 192ms (191.6ms) | 17ms / 19ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 32ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
