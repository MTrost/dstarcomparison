
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 161.2ms / 296ms | 439.9ms / 568ms | 134.8ms | 132.5ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 154.1ms / 252ms | 132ms / 236ms | 105.3ms | 95ms | 23.2 | 23.2 | 0 / 0 |
| Category | 434.5ms / 552ms | 309.2ms / 416ms | 117.5ms | 115.5ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 147.6ms / 252ms | 143.4ms / 244ms | 106.1ms | 102.7ms | 23.2 | 23.2 | 0 / 0 |
| Product | 129.6ms / 620ms | 129.7ms / 632ms | 490.4ms | 484.8ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 380ms | 400ms | +20ms |
| Collection | 272ms | 280ms | +8ms |
| Category | 300ms | 336ms | +36ms |
| Subcategory | 236ms | 216ms | -20ms |
| Product | 284ms | 276ms | -8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 336ms (183.7ms) | 344ms (187.8ms) | 5ms / 14ms | 0 / 0 |
| Category | 328ms (170.9ms) | 304ms (158.3ms) | 8ms / 0ms | 0 / 0 |
| Product | 644ms (500.7ms) | 688ms (528ms) | 0ms / 13ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 20ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
