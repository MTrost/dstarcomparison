
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 6.4ms / 180ms | 5.8ms / 192ms | 174.7ms | 185.5ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 3.3ms / 168ms | 3.3ms / 160ms | 164.7ms | 156.7ms | 52.3 | 52.3 | 0 / 0 |
| Category | 3.8ms / 172ms | 3.9ms / 184ms | 165.5ms | 180.5ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 3.8ms / 176ms | 3.5ms / 164ms | 172.2ms | 157.5ms | 52.3 | 52.3 | 0 / 0 |
| Product | 3.8ms / 176ms | 4.2ms / 156ms | 172.1ms | 152.4ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 172ms | 168ms | -4ms |
| Collection | 148ms | 148ms | +0ms |
| Category | 160ms | 164ms | +4ms |
| Subcategory | 152ms | 152ms | +0ms |
| Product | 144ms | 156ms | +12ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 248ms (242.7ms) | 248ms (242.7ms) | 43ms / 24ms | 0 / 0 |
| Category | 236ms (232.6ms) | 224ms (220.5ms) | 39ms / 35ms | 0 / 0 |
| Product | 232ms (228.4ms) | 224ms (220.8ms) | 25ms / 30ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 56ms / 24ms |
| Mobile (4x CPU) | 40ms / 16ms | 32ms / 16ms |
