
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1.6ms / 180ms | 1.6ms / 188ms | 178.4ms | 186.4ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 1.4ms / 156ms | 1.3ms / 144ms | 154.4ms | 142.7ms | 23.2 | 23.2 | 0 / 0 |
| Category | 1.4ms / 160ms | 1.3ms / 156ms | 158.4ms | 154.8ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 1.3ms / 140ms | 1.3ms / 140ms | 138.6ms | 138.3ms | 23.2 | 23.2 | 0 / 0 |
| Product | 1.3ms / 140ms | 1.2ms / 136ms | 138.7ms | 134.8ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 180ms | 168ms | -12ms |
| Collection | 132ms | 136ms | +4ms |
| Category | 144ms | 152ms | +8ms |
| Subcategory | 124ms | 120ms | -4ms |
| Product | 128ms | 128ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 244ms (242.7ms) | 240ms (238.9ms) | 0ms / 16ms | 0 / 0 |
| Category | 212ms (210.9ms) | 216ms (214.8ms) | 0ms / 28ms | 0 / 0 |
| Product | 212ms (210.8ms) | 208ms (207ms) | 0ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 24ms |
| Mobile (4x CPU) | 16ms / 16ms | 24ms / 16ms |
