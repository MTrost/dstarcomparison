
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 9.4ms / 172ms | 7.8ms / 188ms | 162.6ms | 179.1ms | 23.1 | 23.1 | 0 / 0 |
| Collection | 7.7ms / 156ms | 10ms / 152ms | 149.1ms | 138.5ms | 23.1 | 23.1 | 0 / 0 |
| Category | 8.3ms / 172ms | 9.4ms / 164ms | 162.7ms | 154.6ms | 23.1 | 23.1 | 0 / 0 |
| Subcategory | 8.5ms / 160ms | 9.2ms / 152ms | 144.4ms | 142.9ms | 23.1 | 23.1 | 0 / 0 |
| Product | 7.9ms / 136ms | 9.9ms / 148ms | 128.8ms | 138.1ms | 23.1 | 23.1 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 176ms | 176ms | +0ms |
| Collection | 148ms | 140ms | -8ms |
| Category | 168ms | 160ms | -8ms |
| Subcategory | 144ms | 148ms | +4ms |
| Product | 148ms | 144ms | -4ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 276ms (228.5ms) | 280ms (239.9ms) | 4ms / 0ms | 0 / 0 |
| Category | 236ms (223.1ms) | 244ms (211ms) | 16ms / 0ms | 0 / 0 |
| Product | 224ms (208.3ms) | 232ms (205.2ms) | 27ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
