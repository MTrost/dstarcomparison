
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1128.9ms / 1264ms | 1386.6ms / 1512ms | 135.1ms | 133ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 564.7ms / 672ms | 641.2ms / 748ms | 104ms | 111ms | 52.3 | 52.3 | 0 / 0 |
| Category | 614.6ms / 732ms | 715.9ms / 828ms | 115ms | 128.4ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 654.2ms / 768ms | 477.7ms / 584ms | 112ms | 114.7ms | 52.3 | 52.3 | 0 / 0 |
| Product | 659.8ms / 1364ms | 683.2ms / 1344ms | 704.2ms | 665.4ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 1132ms | 968ms | -164ms |
| Collection | 636ms | 584ms | -52ms |
| Category | 656ms | 748ms | +92ms |
| Subcategory | 556ms | 532ms | -24ms |
| Product | 648ms | 700ms | +52ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 1068ms (197.6ms) | 1208ms (195.5ms) | 23ms / 23ms | 0 / 0 |
| Category | 780ms (196ms) | 804ms (195.4ms) | 35ms / 36ms | 0 / 0 |
| Product | 1540ms (824.3ms) | 1508ms (835.5ms) | 23ms / 26ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 16ms | 48ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 32ms / 16ms |
