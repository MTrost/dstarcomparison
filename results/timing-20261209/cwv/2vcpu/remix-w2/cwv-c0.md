
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 7.1ms / 180ms | 7.6ms / 172ms | 174ms | 165.3ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 3.4ms / 164ms | 3.5ms / 168ms | 160.8ms | 162.8ms | 52.3 | 52.3 | 0 / 0 |
| Category | 4.2ms / 172ms | 4.2ms / 176ms | 168.4ms | 171.8ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.7ms / 176ms | 3.7ms / 176ms | 172.3ms | 171.6ms | 52.3 | 52.3 | 0 / 0 |
| Product | 4.5ms / 164ms | 3.9ms / 168ms | 159.5ms | 164.1ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 164ms | 164ms | +0ms |
| Collection | 144ms | 148ms | +4ms |
| Category | 152ms | 152ms | +0ms |
| Subcategory | 148ms | 148ms | +0ms |
| Product | 140ms | 144ms | +4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 252ms (245.6ms) | 248ms (242ms) | 25ms / 30ms | 0 / 0 |
| Category | 244ms (240.4ms) | 244ms (239.6ms) | 44ms / 45ms | 0 / 0 |
| Product | 232ms (228.6ms) | 228ms (224.8ms) | 26ms / 28ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 24ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
