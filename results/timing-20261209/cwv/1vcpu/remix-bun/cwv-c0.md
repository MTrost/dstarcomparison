
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 7.2ms / 180ms | 7.1ms / 180ms | 173.2ms | 172.5ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 3.5ms / 140ms | 3.3ms / 156ms | 136.8ms | 152.5ms | 52.3 | 52.3 | 0 / 0 |
| Category | 4.2ms / 164ms | 4.3ms / 176ms | 160.4ms | 171.2ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.7ms / 156ms | 3.7ms / 148ms | 152.5ms | 144.3ms | 52.3 | 52.3 | 0 / 0 |
| Product | 3.7ms / 152ms | 3.7ms / 152ms | 148.3ms | 148.5ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 168ms | 168ms | +0ms |
| Collection | 144ms | 144ms | +0ms |
| Category | 160ms | 156ms | -4ms |
| Subcategory | 144ms | 144ms | +0ms |
| Product | 136ms | 140ms | +4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 236ms (230.8ms) | 244ms (236.9ms) | 25ms / 28ms | 0 / 0 |
| Category | 236ms (229.9ms) | 236ms (230.1ms) | 37ms / 36ms | 0 / 0 |
| Product | 232ms (228.2ms) | 228ms (224.7ms) | 23ms / 22ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 24ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
