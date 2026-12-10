
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 174.6ms / 308ms | 206.5ms / 336ms | 137.4ms | 131.1ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 111.7ms / 220ms | 122ms / 228ms | 108.3ms | 103ms | 52.3 | 52.3 | 0 / 0 |
| Category | 141.6ms / 264ms | 115.8ms / 244ms | 116.8ms | 122.9ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 93.3ms / 200ms | 139.4ms / 264ms | 109.3ms | 110.6ms | 52.3 | 52.3 | 0 / 0 |
| Product | 108.1ms / 280ms | 115.9ms / 284ms | 171.9ms | 164.5ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 384ms | 340ms | -44ms |
| Collection | 208ms | 252ms | +44ms |
| Category | 240ms | 248ms | +8ms |
| Subcategory | 232ms | 256ms | +24ms |
| Product | 212ms | 232ms | +20ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 376ms (197.4ms) | 376ms (198.2ms) | 24ms / 32ms | 0 / 0 |
| Category | 332ms (192.4ms) | 312ms (186.7ms) | 28ms / 35ms | 0 / 0 |
| Product | 320ms (192.1ms) | 320ms (209.9ms) | 21ms / 21ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 64ms / 16ms | 64ms / 24ms |
| Mobile (4x CPU) | 40ms / 16ms | 40ms / 16ms |
