
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.6ms / 204ms | 1ms / 208ms | 203.5ms | 206.1ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 0.4ms / 164ms | 0.8ms / 176ms | 163.5ms | 175.6ms | 23.1 | 23.1 | 0 / 0 |
| Category | 1.1ms / 196ms | 0.6ms / 200ms | 194.9ms | 199.6ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 1.2ms / 148ms | 2.1ms / 168ms | 146.4ms | 165.2ms | 23.1 | 23.1 | 0 / 0 |
| Product | 1.3ms / 156ms | 1ms / 164ms | 154.7ms | 162.8ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 152ms | 192ms | +40ms |
| Collection | 132ms | 140ms | +8ms |
| Category | 180ms | 164ms | -16ms |
| Subcategory | 136ms | 136ms | +0ms |
| Product | 132ms | 140ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 284ms (283.4ms) | 304ms (302.2ms) | 68ms / 0ms | 0 / 0 |
| Category | 248ms (246.6ms) | 220ms (219.2ms) | 59ms / 40ms | 0 / 0 |
| Product | 228ms (225.7ms) | 220ms (217.9ms) | 31ms / 28ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 32ms / 16ms | 32ms / 16ms |
| Mobile (4x CPU) | 32ms / 24ms | 32ms / 16ms |
