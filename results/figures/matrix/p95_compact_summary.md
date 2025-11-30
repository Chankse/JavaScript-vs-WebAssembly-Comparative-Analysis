# P95 Tail Latency Summary

| Workload Category | WASM P95 Advantage | Interpretation |
|-------------------|-------------------|----------------|
| Rendering (Intensity=0) | +12.2% | WASM consistently better |
| Rendering (Intensity=5) | +18.3% | WASM consistently better |
| Matrix 64x64 | +57.1% | WASM better |
| Matrix 128x128 | +61.3% | WASM better |
| Matrix 256x256 | -31.1% | WASM worse (cache pressure) |
| Matrix 512x512 | -28.3% | WASM worse (cache pressure) |

**Key Insight:** WASM wins on tail latency for rendering and small matrices, but suffers at large matrix sizes due to cache pressure.