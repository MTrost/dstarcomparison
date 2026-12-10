
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 86.7ms / 244ms | 101.5ms / 256ms | 149.3ms | 145.6ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 57.3ms / 168ms | 62.9ms / 176ms | 110.7ms | 113.1ms | 52.3 | 52.3 | 0 / 0 |
| Category | 67.6ms / 200ms | 49.8ms / 188ms | 131ms | 134.5ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 57.5ms / 180ms | 70ms / 184ms | 126.1ms | 122ms | 52.3 | 52.3 | 0 / 0 |
| Product | 48.5ms / 184ms | 72.8ms / 208ms | 134.5ms | 136.9ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 252ms | 240ms | -12ms |
| Collection | 232ms | 208ms | -24ms |
| Category | 208ms | 220ms | +12ms |
| Subcategory | 224ms | 204ms | -20ms |
| Product | 216ms | 216ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 288ms (216.3ms) | 308ms (220.8ms) | 33ms / 37ms | 0 / 0 |
| Category | 268ms (211.7ms) | 308ms (246.1ms) | 47ms / 44ms | 0 / 0 |
| Product | 276ms (215.2ms) | 260ms (203ms) | 36ms / 33ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 16ms |
| Mobile (4x CPU) | 40ms / 16ms | 40ms / 16ms |
