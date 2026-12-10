
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 31.8ms / 172ms | 42ms / 188ms | 143.3ms | 138.3ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 41.1ms / 144ms | 38.1ms / 148ms | 106ms | 109.9ms | 23.1 | 23.1 | 0 / 0 |
| Category | 30.5ms / 148ms | 42.2ms / 184ms | 121.5ms | 129.1ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 32.7ms / 148ms | 32ms / 156ms | 118.1ms | 116ms | 23.1 | 23.1 | 0 / 0 |
| Product | 28.5ms / 160ms | 34.2ms / 180ms | 130.5ms | 145.8ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 248ms | 256ms | +8ms |
| Collection | 168ms | 164ms | -4ms |
| Category | 172ms | 184ms | +12ms |
| Subcategory | 180ms | 180ms | +0ms |
| Product | 172ms | 184ms | +12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 252ms (211ms) | 252ms (220.4ms) | 6ms / 29ms | 0 / 0 |
| Category | 248ms (218.7ms) | 248ms (215.6ms) | 29ms / 42ms | 0 / 0 |
| Product | 224ms (187ms) | 232ms (195.2ms) | 17ms / 24ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
