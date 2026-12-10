
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 19.5ms / 184ms | 20.7ms / 180ms | 164.6ms | 153.3ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 20.1ms / 136ms | 18.2ms / 140ms | 116.8ms | 124.2ms | 23.2 | 23.2 | 0 / 0 |
| Category | 17.2ms / 160ms | 16.6ms / 156ms | 142.8ms | 139.9ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 20.9ms / 148ms | 19.6ms / 148ms | 124.6ms | 127.9ms | 23.2 | 23.2 | 0 / 0 |
| Product | 22.3ms / 152ms | 17.1ms / 152ms | 131.6ms | 133.3ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 224ms | 196ms | -28ms |
| Collection | 144ms | 148ms | +4ms |
| Category | 164ms | 172ms | +8ms |
| Subcategory | 148ms | 148ms | +0ms |
| Product | 144ms | 136ms | -8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 248ms (224.6ms) | 240ms (221.9ms) | 32ms / 7ms | 0 / 0 |
| Category | 244ms (228.2ms) | 268ms (243ms) | 41ms / 48ms | 0 / 0 |
| Product | 240ms (220.5ms) | 232ms (208.6ms) | 14ms / 4ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
