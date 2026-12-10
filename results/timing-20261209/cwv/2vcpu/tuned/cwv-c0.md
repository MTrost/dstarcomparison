
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.9ms / 184ms | 0.9ms / 180ms | 183ms | 179.1ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.7ms / 144ms | 0.8ms / 144ms | 143.4ms | 143.1ms | 23.1 | 23.1 | 0 / 0 |
| Category | 0.7ms / 164ms | 0.7ms / 164ms | 163.4ms | 163.3ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 0.7ms / 152ms | 0.7ms / 148ms | 151.3ms | 147.2ms | 23.1 | 23.1 | 0 / 0 |
| Product | 0.7ms / 140ms | 0.6ms / 140ms | 139.4ms | 139.4ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 160ms | 160ms | +0ms |
| Collection | 140ms | 136ms | -4ms |
| Category | 148ms | 156ms | +8ms |
| Subcategory | 136ms | 136ms | +0ms |
| Product | 124ms | 132ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 248ms (247.4ms) | 240ms (239.1ms) | 19ms / 0ms | 0 / 0 |
| Category | 240ms (239.1ms) | 208ms (207.2ms) | 15ms / 3ms | 0 / 0 |
| Product | 232ms (229.4ms) | 224ms (223.1ms) | 0ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
