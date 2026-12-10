
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 338.8ms / 480ms | 342.5ms / 480ms | 130.8ms | 137.5ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 262.4ms / 400ms | 226.7ms / 340ms | 107.1ms | 104.5ms | 52.3 | 52.3 | 0 / 0 |
| Category | 231.7ms / 352ms | 334.6ms / 460ms | 120.3ms | 121.4ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 190.1ms / 304ms | 235.1ms / 348ms | 111.1ms | 112.9ms | 52.3 | 52.3 | 0 / 0 |
| Product | 276.3ms / 536ms | 301.3ms / 508ms | 214.4ms | 174.7ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 564ms | 668ms | +104ms |
| Collection | 500ms | 424ms | -76ms |
| Category | 392ms | 388ms | -4ms |
| Subcategory | 376ms | 448ms | +72ms |
| Product | 492ms | 348ms | -144ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 620ms (196.3ms) | 600ms (196.3ms) | 24ms / 25ms | 0 / 0 |
| Category | 504ms (183ms) | 528ms (183.9ms) | 28ms / 41ms | 0 / 0 |
| Product | 536ms (273.3ms) | 500ms (259.3ms) | 22ms / 16ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 64ms / 16ms |
| Mobile (4x CPU) | 40ms / 16ms | 40ms / 16ms |
