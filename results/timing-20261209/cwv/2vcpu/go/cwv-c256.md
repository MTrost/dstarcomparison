
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 6.2ms / 168ms | 4.1ms / 188ms | 162.5ms | 183.9ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 3.2ms / 148ms | 7ms / 160ms | 143.6ms | 153.2ms | 23.1 | 23.1 | 0 / 0 |
| Category | 4.8ms / 156ms | 3.4ms / 156ms | 149.9ms | 152.6ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 5.5ms / 140ms | 7.1ms / 136ms | 134.1ms | 128.3ms | 23.1 | 23.1 | 0 / 0 |
| Product | 4.1ms / 148ms | 6.2ms / 120ms | 142.4ms | 113.3ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 160ms | 148ms | -12ms |
| Collection | 132ms | 136ms | +4ms |
| Category | 156ms | 152ms | -4ms |
| Subcategory | 128ms | 128ms | +0ms |
| Product | 124ms | 128ms | +4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 280ms (272ms) | 248ms (247.6ms) | 0ms / 36ms | 0 / 0 |
| Category | 252ms (248.8ms) | 236ms (227.6ms) | 47ms / 53ms | 0 / 0 |
| Product | 240ms (237.1ms) | 240ms (234.5ms) | 47ms / 48ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 32ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 24ms / 16ms |
