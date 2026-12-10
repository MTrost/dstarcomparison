
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 9.6ms / 200ms | 7.7ms / 200ms | 190.9ms | 194.8ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 9.5ms / 156ms | 8.4ms / 156ms | 135.6ms | 148.8ms | 23.1 | 23.1 | 0 / 0 |
| Category | 8.4ms / 168ms | 7.3ms / 156ms | 157.3ms | 150.4ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 9.1ms / 148ms | 9.2ms / 156ms | 139.8ms | 148.2ms | 23.1 | 23.1 | 0 / 0 |
| Product | 7.4ms / 148ms | 8.9ms / 140ms | 140.6ms | 131ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 180ms | 192ms | +12ms |
| Collection | 144ms | 152ms | +8ms |
| Category | 168ms | 164ms | -4ms |
| Subcategory | 144ms | 144ms | +0ms |
| Product | 136ms | 136ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 264ms (256.9ms) | 264ms (255.2ms) | 34ms / 9ms | 0 / 0 |
| Category | 232ms (210.1ms) | 228ms (215.5ms) | 0ms / 0ms | 0 / 0 |
| Product | 220ms (203.5ms) | 276ms (265.5ms) | 0ms / 27ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
