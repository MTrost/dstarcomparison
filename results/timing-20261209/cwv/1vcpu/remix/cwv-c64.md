
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 549.1ms / 684ms | 458.2ms / 572ms | 130.3ms | 124.2ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 169.4ms / 264ms | 239.1ms / 336ms | 105.4ms | 102.4ms | 52.3 | 52.3 | 0 / 0 |
| Category | 140.8ms / 264ms | 203ms / 308ms | 123.2ms | 120.4ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 181.5ms / 288ms | 239.5ms / 340ms | 106.5ms | 109.3ms | 52.3 | 52.3 | 0 / 0 |
| Product | 273.3ms / 616ms | 212.3ms / 556ms | 334.2ms | 273.7ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 464ms | 548ms | +84ms |
| Collection | 320ms | 312ms | -8ms |
| Category | 376ms | 372ms | -4ms |
| Subcategory | 328ms | 368ms | +40ms |
| Product | 296ms | 380ms | +84ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 632ms (187.9ms) | 668ms (189.4ms) | 22ms / 19ms | 0 / 0 |
| Category | 408ms (183.1ms) | 464ms (189.9ms) | 24ms / 28ms | 0 / 0 |
| Product | 560ms (360.8ms) | 640ms (414.2ms) | 25ms / 22ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 48ms / 16ms |
| Mobile (4x CPU) | 56ms / 16ms | 48ms / 16ms |
