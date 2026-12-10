
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1.1ms / 172ms | 1.4ms / 180ms | 170.9ms | 178.8ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 1.1ms / 148ms | 1.1ms / 144ms | 146.9ms | 142.3ms | 23.2 | 23.2 | 0 / 0 |
| Category | 1.1ms / 156ms | 1ms / 160ms | 155ms | 158.7ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 1.2ms / 140ms | 1.1ms / 140ms | 139ms | 139ms | 23.2 | 23.2 | 0 / 0 |
| Product | 1.5ms / 144ms | 1ms / 148ms | 143ms | 147ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 152ms | 164ms | +12ms |
| Collection | 132ms | 136ms | +4ms |
| Category | 148ms | 148ms | +0ms |
| Subcategory | 140ms | 128ms | -12ms |
| Product | 140ms | 128ms | -12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 240ms (238.8ms) | 248ms (246.8ms) | 17ms / 8ms | 0 / 0 |
| Category | 220ms (219ms) | 232ms (230.9ms) | 33ms / 0ms | 0 / 0 |
| Product | 220ms (218.1ms) | 204ms (202.8ms) | 16ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
