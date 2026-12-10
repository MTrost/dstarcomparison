
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.4ms / 144ms | 0.3ms / 140ms | 143.7ms | 139.6ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.4ms / 124ms | 0.3ms / 116ms | 123.6ms | 115.7ms | 23.1 | 23.1 | 0 / 0 |
| Category | 0.3ms / 140ms | 0.3ms / 140ms | 139.6ms | 139.5ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 0.3ms / 108ms | 0.4ms / 112ms | 107.8ms | 111.7ms | 23.1 | 23.1 | 0 / 0 |
| Product | 0.4ms / 112ms | 0.3ms / 120ms | 111.7ms | 119.7ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 140ms | 136ms | -4ms |
| Collection | 104ms | 104ms | +0ms |
| Category | 124ms | 124ms | +0ms |
| Subcategory | 104ms | 108ms | +4ms |
| Product | 108ms | 96ms | -12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 228ms (227.6ms) | 216ms (215.6ms) | 32ms / 28ms | 0 / 0 |
| Category | 208ms (207.6ms) | 196ms (195.6ms) | 39ms / 32ms | 0 / 0 |
| Product | 188ms (187.7ms) | 208ms (207.7ms) | 23ms / 21ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 32ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
