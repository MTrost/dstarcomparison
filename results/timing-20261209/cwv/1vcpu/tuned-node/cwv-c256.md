
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 443.7ms / 572ms | 485.4ms / 620ms | 128.3ms | 129.4ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 144.1ms / 248ms | 179.3ms / 268ms | 103.9ms | 108.5ms | 23.2 | 23.2 | 0 / 0 |
| Category | 215ms / 352ms | 464ms / 584ms | 137ms | 119.7ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 135.8ms / 284ms | 169.9ms / 296ms | 111.7ms | 117.8ms | 23.2 | 23.2 | 0 / 0 |
| Product | 178ms / 776ms | 201.4ms / 752ms | 597.1ms | 576.5ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 328ms | 388ms | +60ms |
| Collection | 264ms | 276ms | +12ms |
| Category | 320ms | 332ms | +12ms |
| Subcategory | 252ms | 256ms | +4ms |
| Product | 312ms | 296ms | -16ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 380ms (198.6ms) | 460ms (212ms) | 35ms / 19ms | 0 / 0 |
| Category | 336ms (168.1ms) | 360ms (193.2ms) | 0ms / 26ms | 0 / 0 |
| Product | 708ms (531.8ms) | 732ms (568.5ms) | 6ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
