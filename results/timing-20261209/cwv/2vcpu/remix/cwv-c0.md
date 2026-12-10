
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 5.1ms / 168ms | 4.9ms / 160ms | 163ms | 154.9ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 2.9ms / 152ms | 2.6ms / 156ms | 149.4ms | 153.5ms | 52.3 | 52.3 | 0 / 0 |
| Category | 3.7ms / 160ms | 3.7ms / 156ms | 156.5ms | 152.6ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.2ms / 156ms | 3.2ms / 168ms | 152.9ms | 164.7ms | 52.3 | 52.3 | 0 / 0 |
| Product | 3.3ms / 152ms | 3.7ms / 160ms | 148.7ms | 156.3ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 156ms | 160ms | +4ms |
| Collection | 144ms | 132ms | -12ms |
| Category | 152ms | 148ms | -4ms |
| Subcategory | 140ms | 148ms | +8ms |
| Product | 140ms | 148ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 248ms (240.3ms) | 244ms (239.1ms) | 32ms / 28ms | 0 / 0 |
| Category | 232ms (228.6ms) | 228ms (224.4ms) | 47ms / 36ms | 0 / 0 |
| Product | 228ms (224.3ms) | 236ms (232.6ms) | 30ms / 24ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 24ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
