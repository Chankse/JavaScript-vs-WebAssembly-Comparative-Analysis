# Matrix Multiplication Performance Results

## Median Execution Time (JavaScript vs WebAssembly)

| Matrix Size | JavaScript (ms) | WebAssembly (ms) | Speedup (JS/WASM) | Improvement |
|-------------|-----------------|------------------|-------------------|-------------|
| 64×64 | 0.50 | 0.50 | 1.00× | +0.0% |
| 128×128 | 3.45 | 2.20 | 1.57× | +56.8% |
| 256×256 | 28.85 | 15.65 | 1.84× | +84.3% |
| 512×512 | 218.05 | 136.10 | 1.60× | +60.2% |

### Summary Statistics
- **Average Speedup**: 1.50×
- **Peak Speedup**: 1.84× (at n=256)
- **Minimum Speedup**: 1.00× (at n=64)