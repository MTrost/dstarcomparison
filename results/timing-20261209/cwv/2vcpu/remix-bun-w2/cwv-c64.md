
## Desktop Cold Cache (1440x900, median of 5 interleaved runs)

| Route | Datastar TTFB / LCP | Remix 3 TTFB / LCP | Datastar LCP−TTFB | Remix 3 LCP−TTFB | Datastar JS KB | Remix 3 JS KB | CLS (A/B) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Home | 101.4ms / 252ms | 61.2ms / 208ms | 138.9ms | 136.6ms | 52.3 | 52.3 | 0 / 0 |
| Collection | 49.7ms / 172ms | 49.2ms / 168ms | 116.5ms | 111.2ms | 52.3 | 52.3 | 0 / 0 |
| Category | 58.6ms / 192ms | 37.9ms / 180ms | 133.4ms | 126.3ms | 52.3 | 52.3 | 0 / 0 |
| Subcategory | 28.1ms / 164ms | 45.3ms / 172ms | 122.1ms | 125.9ms | 52.3 | 52.3 | 0 / 0 |
| Product | 96.1ms / 224ms | 60.5ms / 192ms | 136.7ms | 126.5ms | 53.7 | 53.7 | 0 / 0 |

## Desktop Warm Cache (repeat visit, median of 5 runs)

| Route | Datastar LCP | Remix 3 LCP | Delta |
| :--- | ---: | ---: | ---: |
| Home | 224ms | 228ms | +4ms |
| Collection | 228ms | 200ms | -28ms |
| Category | 220ms | 216ms | -4ms |
| Subcategory | 212ms | 192ms | -20ms |
| Product | 192ms | 192ms | +0ms |

## Mobile Throttled (390x844, 4x CPU, Fast 4G 10Mbps/40ms RTT, median of 5 runs)

| Route | Datastar LCP (LCP−TTFB) | Remix 3 LCP (LCP−TTFB) | TBT (A/B) | CLS (A/B) |
| :--- | ---: | ---: | :---: | :---: |
| Home | 268ms (219.8ms) | 308ms (191.5ms) | 35ms / 29ms | 0 / 0 |
| Category | 276ms (224.4ms) | 272ms (220.5ms) | 47ms / 45ms | 0 / 0 |
| Product | 280ms (243ms) | 288ms (238.4ms) | 38ms / 41ms | 0 / 0 |

## Interactive INP (Search + Theme Toggle + Add to Cart)

| Device | Datastar max / median | Remix 3 max / median |
| :--- | ---: | ---: |
| Desktop | 56ms / 24ms | 56ms / 16ms |
| Mobile (4x CPU) | 48ms / 16ms | 40ms / 16ms |
