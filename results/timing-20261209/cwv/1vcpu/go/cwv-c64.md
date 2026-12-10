
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 0.5ms / 160ms | 2.5ms / 144ms | 159.6ms | 140ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 2.4ms / 124ms | 1.9ms / 128ms | 122.4ms | 126.4ms | 23.1 | 23.1 | 0 / 0 |
| Category | 1.9ms / 144ms | 2.1ms / 132ms | 141ms | 129.9ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 1ms / 116ms | 2.5ms / 116ms | 115.8ms | 114.7ms | 23.1 | 23.1 | 0 / 0 |
| Product | 2.4ms / 120ms | 2.4ms / 116ms | 117.7ms | 113.6ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 144ms | 140ms | -4ms |
| Collection | 112ms | 112ms | +0ms |
| Category | 124ms | 128ms | +4ms |
| Subcategory | 100ms | 112ms | +12ms |
| Product | 104ms | 112ms | +8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 224ms (219.9ms) | 208ms (206.4ms) | 23ms / 20ms | 0 / 0 |
| Category | 192ms (188.6ms) | 196ms (192.8ms) | 35ms / 31ms | 0 / 0 |
| Product | 200ms (198.3ms) | 200ms (198.7ms) | 25ms / 21ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 32ms / 16ms | 24ms / 16ms |
