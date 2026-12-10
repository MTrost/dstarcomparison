
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 67.4ms / 212ms | 89.9ms / 220ms | 139.9ms | 130.1ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 77.2ms / 184ms | 85.2ms / 196ms | 105ms | 108.8ms | 23.2 | 23.2 | 0 / 0 |
| Category | 81ms / 196ms | 84.9ms / 200ms | 121.3ms | 122.5ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 80.5ms / 188ms | 72.1ms / 180ms | 111.5ms | 108.4ms | 23.2 | 23.2 | 0 / 0 |
| Product | 70.1ms / 324ms | 71.6ms / 304ms | 256.3ms | 229.5ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 240ms | 284ms | +44ms |
| Collection | 176ms | 192ms | +16ms |
| Category | 268ms | 264ms | -4ms |
| Subcategory | 188ms | 180ms | -8ms |
| Product | 184ms | 168ms | -16ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 240ms (165.2ms) | 252ms (180.8ms) | 4ms / 0ms | 0 / 0 |
| Category | 244ms (178.1ms) | 252ms (170.2ms) | 2ms / 0ms | 0 / 0 |
| Product | 356ms (278.4ms) | 352ms (275.8ms) | 4ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
