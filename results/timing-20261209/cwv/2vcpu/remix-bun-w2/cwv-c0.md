
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 6.1ms / 176ms | 5.9ms / 172ms | 169.8ms | 166.2ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 3.8ms / 160ms | 3.8ms / 148ms | 156.2ms | 144.7ms | 52.3 | 52.3 | 0 / 0 |
| Category | 4ms / 160ms | 3.7ms / 172ms | 156.2ms | 168.3ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.7ms / 160ms | 3.6ms / 180ms | 156.5ms | 175.7ms | 52.3 | 52.3 | 0 / 0 |
| Product | 4ms / 164ms | 3.9ms / 156ms | 159.8ms | 151.6ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 160ms | 168ms | +8ms |
| Collection | 144ms | 136ms | -8ms |
| Category | 156ms | 152ms | -4ms |
| Subcategory | 144ms | 148ms | +4ms |
| Product | 156ms | 144ms | -12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 248ms (242.2ms) | 244ms (238.1ms) | 28ms / 26ms | 0 / 0 |
| Category | 248ms (242.1ms) | 244ms (240ms) | 42ms / 49ms | 0 / 0 |
| Product | 232ms (227.4ms) | 236ms (232.3ms) | 30ms / 23ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 48ms / 16ms | 56ms / 20ms |
| Mobile (4x CPU) | 40ms / 16ms | 32ms / 16ms |
