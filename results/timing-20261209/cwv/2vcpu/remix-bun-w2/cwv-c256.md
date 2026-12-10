
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 289.6ms / 424ms | 327.1ms / 464ms | 137.3ms | 136.9ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 329.8ms / 428ms | 291.4ms / 392ms | 114.1ms | 102.6ms | 52.3 | 52.3 | 0 / 0 |
| Category | 246.1ms / 372ms | 171.3ms / 304ms | 120.1ms | 135.2ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 207.3ms / 332ms | 303.6ms / 416ms | 111ms | 112.4ms | 52.3 | 52.3 | 0 / 0 |
| Product | 224.7ms / 584ms | 255ms / 500ms | 245.4ms | 274.1ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 540ms | 552ms | +12ms |
| Collection | 500ms | 460ms | -40ms |
| Category | 524ms | 464ms | -60ms |
| Subcategory | 404ms | 424ms | +20ms |
| Product | 412ms | 412ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 588ms (203.4ms) | 520ms (201.9ms) | 24ms / 26ms | 0 / 0 |
| Category | 448ms (199.8ms) | 464ms (192.9ms) | 31ms / 30ms | 0 / 0 |
| Product | 444ms (305.5ms) | 580ms (352.7ms) | 29ms / 28ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 16ms |
| Mobile (4x CPU) | 40ms / 16ms | 40ms / 16ms |
