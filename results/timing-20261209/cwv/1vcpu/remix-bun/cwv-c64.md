
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 174.9ms / 304ms | 131.7ms / 264ms | 133.1ms | 132.3ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 107.4ms / 216ms | 105.8ms / 204ms | 108.7ms | 98.2ms | 52.3 | 52.3 | 0 / 0 |
| Category | 96.4ms / 220ms | 102ms / 220ms | 123.6ms | 127.7ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 144.3ms / 256ms | 99.1ms / 212ms | 110.7ms | 108.7ms | 52.3 | 52.3 | 0 / 0 |
| Product | 123.2ms / 256ms | 110.5ms / 276ms | 151.2ms | 145.9ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 400ms | 380ms | -20ms |
| Collection | 236ms | 248ms | +12ms |
| Category | 272ms | 240ms | -32ms |
| Subcategory | 268ms | 280ms | +12ms |
| Product | 260ms | 268ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 340ms (205.9ms) | 372ms (205.6ms) | 25ms / 22ms | 0 / 0 |
| Category | 304ms (199.2ms) | 292ms (190.2ms) | 38ms / 41ms | 0 / 0 |
| Product | 368ms (192.3ms) | 308ms (206.3ms) | 25ms / 27ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 64ms / 16ms | 56ms / 16ms |
| Mobile (4x CPU) | 40ms / 16ms | 32ms / 16ms |
