
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 1.3ms / 188ms | 1.5ms / 204ms | 186.8ms | 202.8ms | 23.2 | 23.2 | 0 / 0 |
| Collection | 1.1ms / 148ms | 1.3ms / 160ms | 147ms | 158.7ms | 23.2 | 23.2 | 0 / 0 |
| Category | 1.3ms / 192ms | 1.1ms / 184ms | 190.5ms | 182.9ms | 23.2 | 23.2 | 0 / 0 |
| Subcategory | 1.1ms / 140ms | 1.1ms / 144ms | 139ms | 143.1ms | 23.2 | 23.2 | 0 / 0 |
| Product | 1ms / 140ms | 1ms / 144ms | 139ms | 142.8ms | 23.2 | 23.2 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 180ms | 176ms | -4ms |
| Collection | 148ms | 152ms | +4ms |
| Category | 160ms | 180ms | +20ms |
| Subcategory | 136ms | 132ms | -4ms |
| Product | 132ms | 124ms | -8ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 236ms (234.8ms) | 252ms (251.1ms) | 1ms / 18ms | 0 / 0 |
| Category | 224ms (223ms) | 216ms (215ms) | 38ms / 29ms | 0 / 0 |
| Product | 212ms (211ms) | 216ms (214.9ms) | 0ms / 0ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 24ms / 16ms | 24ms / 16ms |
| Mobile (4x CPU) | 24ms / 16ms | 24ms / 16ms |
