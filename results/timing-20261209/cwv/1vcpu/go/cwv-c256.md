
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 9.1ms / 152ms | 9ms / 156ms | 142.7ms | 150ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 7.6ms / 132ms | 9.6ms / 124ms | 121.6ms | 115.8ms | 23.1 | 23.1 | 0 / 0 |
| Category | 8.1ms / 136ms | 6ms / 140ms | 127.6ms | 129.4ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 7.8ms / 120ms | 10.8ms / 128ms | 112.2ms | 117.1ms | 23.1 | 23.1 | 0 / 0 |
| Product | 7.7ms / 124ms | 7.5ms / 120ms | 116.8ms | 114.3ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 152ms | 148ms | -4ms |
| Collection | 116ms | 112ms | -4ms |
| Category | 144ms | 136ms | -8ms |
| Subcategory | 116ms | 112ms | -4ms |
| Product | 116ms | 116ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 220ms (209.5ms) | 228ms (215.9ms) | 27ms / 26ms | 0 / 0 |
| Category | 204ms (196.1ms) | 216ms (208.9ms) | 39ms / 33ms | 0 / 0 |
| Product | 204ms (191ms) | 196ms (191.7ms) | 27ms / 25ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
