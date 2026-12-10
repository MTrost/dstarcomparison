
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 4.7ms / 200ms | 3.2ms / 192ms | 194.7ms | 185.6ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 3.2ms / 148ms | 3.6ms / 152ms | 144.9ms | 148.5ms | 23.1 | 23.1 | 0 / 0 |
| Category | 4ms / 160ms | 3.5ms / 180ms | 155.9ms | 168.9ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 4ms / 156ms | 4.1ms / 152ms | 152ms | 148.4ms | 23.1 | 23.1 | 0 / 0 |
| Product | 3.1ms / 156ms | 4.3ms / 148ms | 151.4ms | 140.9ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 196ms | 192ms | -4ms |
| Collection | 148ms | 148ms | +0ms |
| Category | 172ms | 164ms | -8ms |
| Subcategory | 144ms | 144ms | +0ms |
| Product | 144ms | 144ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 280ms (276ms) | 280ms (277.3ms) | 9ms / 14ms | 0 / 0 |
| Category | 248ms (243.5ms) | 256ms (251.7ms) | 34ms / 25ms | 0 / 0 |
| Product | 260ms (250.4ms) | 264ms (257.9ms) | 48ms / 25ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 32ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 24ms / 16ms |
