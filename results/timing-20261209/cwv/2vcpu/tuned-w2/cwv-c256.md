
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 22.1ms / 208ms | 16.2ms / 176ms | 173.9ms | 159.8ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 14.4ms / 148ms | 16.6ms / 156ms | 130.3ms | 139.4ms | 23.1 | 23.1 | 0 / 0 |
| Category | 17.3ms / 172ms | 19ms / 180ms | 154.7ms | 157.7ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 14ms / 152ms | 11.8ms / 144ms | 138ms | 133.6ms | 23.1 | 23.1 | 0 / 0 |
| Product | 15.5ms / 168ms | 16.8ms / 152ms | 144ms | 137.8ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 208ms | 188ms | -20ms |
| Collection | 176ms | 148ms | -28ms |
| Category | 184ms | 188ms | +4ms |
| Subcategory | 176ms | 160ms | -16ms |
| Product | 160ms | 156ms | -4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 252ms (234.5ms) | 264ms (252.4ms) | 23ms / 48ms | 0 / 0 |
| Category | 248ms (228.7ms) | 256ms (229.2ms) | 37ms / 32ms | 0 / 0 |
| Product | 232ms (212.3ms) | 260ms (210.2ms) | 0ms / 36ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
