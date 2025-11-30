# P95 Tail Latency Comparison

## JavaScript vs WebAssembly Across Workloads

### Rendering Workload (Frame P95, ms)

| Particles | Intensity | JavaScript P95 | WebAssembly P95 | Difference | WASM Advantage |
|-----------|-----------|----------------|-----------------|------------|----------------|
| 400 | 0 | 21.65 | 17.95 | +3.70 | +17.1% |
| 400 | 5 | 27.15 | 18.05 | +9.10 | +33.5% |
| 800 | 0 | 20.10 | 18.10 | +2.00 | +10.0% |
| 800 | 5 | 19.95 | 18.05 | +1.90 | +9.5% |
| 1600 | 0 | 19.70 | 18.25 | +1.45 | +7.4% |
| 1600 | 5 | 21.55 | 18.45 | +3.10 | +14.4% |
| 3200 | 0 | 21.10 | 18.05 | +3.05 | +14.5% |
| 3200 | 5 | 21.45 | 18.10 | +3.35 | +15.6% |

### Matrix Multiplication Workload (Execution P95, ms)

| Matrix Size | JavaScript P95 | WebAssembly P95 | Difference | WASM Advantage |
|-------------|----------------|-----------------|------------|----------------|
| 64x64 | 1.75 | 0.75 | +1.00 | +57.1% (+) |
| 128x128 | 15.50 | 6.00 | +9.50 | +61.3% (+) |
| 256x256 | 38.30 | 50.20 | -11.90 | -31.1% (-) |
| 512x512 | 275.80 | 353.80 | -78.00 | -28.3% (-) |

### Summary
**Rendering Workload:**
- WASM shows consistent P95 advantage: **15.2% lower** on average
- Range: 18.0-18.4ms vs 19.7-27.1ms

**Matrix Multiplication Workload:**
- Small matrices (n<=128): WASM has lower P95 (better tail latency)
- Large matrices (n>=256): WASM has HIGHER P95 (worse tail latency)
- At n=256: WASM P95 is 31.1% WORSE
- At n=512: WASM P95 is 28.3% WORSE

**Key Finding:**
- (+) = Positive (WASM has lower/better P95)
- (-) = Negative (WASM has higher/worse P95)
- Rendering: WASM consistently wins (no GC pauses)
- Matrix: WASM wins at small scales, loses at large scales (cache pressure)