
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 177.2ms / 340ms | 182.7ms / 336ms | 162.8ms | 155.4ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 125.7ms / 228ms | 74.5ms / 204ms | 115.8ms | 109.5ms | 52.3 | 52.3 | 0 / 0 |
| Category | 147.1ms / 284ms | 125.1ms / 264ms | 125.3ms | 125.5ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 96.2ms / 204ms | 99.2ms / 208ms | 109ms | 114.7ms | 52.3 | 52.3 | 0 / 0 |
| Product | 138.4ms / 316ms | 97.7ms / 256ms | 165.6ms | 139.1ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 384ms | 368ms | -16ms |
| Collection | 204ms | 244ms | +40ms |
| Category | 244ms | 280ms | +36ms |
| Subcategory | 272ms | 276ms | +4ms |
| Product | 336ms | 240ms | -96ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 392ms (203.3ms) | 404ms (217.9ms) | 28ms / 43ms | 0 / 0 |
| Category | 268ms (193.5ms) | 340ms (191.2ms) | 39ms / 31ms | 0 / 0 |
| Product | 292ms (216.7ms) | 316ms (194.3ms) | 30ms / 27ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 48ms / 16ms | 64ms / 16ms |
| Mobile (4x CPU) | 40ms / 16ms | 40ms / 16ms |
