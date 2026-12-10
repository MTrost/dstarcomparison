
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 5.4ms / 188ms | 5.4ms / 172ms | 182.6ms | 161.5ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 2.7ms / 160ms | 3ms / 156ms | 157.3ms | 153.5ms | 52.3 | 52.3 | 0 / 0 |
| Category | 7.7ms / 160ms | 4.4ms / 164ms | 156ms | 153.2ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.6ms / 156ms | 3.5ms / 160ms | 152.8ms | 152.5ms | 52.3 | 52.3 | 0 / 0 |
| Product | 5.5ms / 180ms | 4ms / 160ms | 169.4ms | 152.6ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 164ms | 164ms | +0ms |
| Collection | 144ms | 136ms | -8ms |
| Category | 160ms | 168ms | +8ms |
| Subcategory | 148ms | 144ms | -4ms |
| Product | 156ms | 148ms | -8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 244ms (237.9ms) | 248ms (242.5ms) | 27ms / 36ms | 0 / 0 |
| Category | 224ms (220.2ms) | 228ms (220.9ms) | 35ms / 42ms | 0 / 0 |
| Product | 224ms (220.8ms) | 232ms (228.6ms) | 24ms / 29ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 20ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
