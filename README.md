# JavaScript vs WebAssembly: Comparative Performance Analysis

**Master's Thesis (Diploma Thesis)**
**Czech University of Life Sciences Prague**
Faculty of Economics and Management, Department of Information Technology

**Author:** Giorgi Chankseliani
**Supervisor:** Ing. Petr Benda, Ph.D.
**Date:** November 2025

**Title:** *Comparative Analysis of JavaScript and WebAssembly for Front-End Applications*

---

## Abstract

This repository contains the complete implementation and benchmarking infrastructure for a controlled comparison of JavaScript and WebAssembly performance in browser-native environments. The study implements two realistic workloads—a GPU-bound particle rendering simulation and a CPU-bound matrix multiplication kernel—each developed in parallel using JavaScript and Rust-compiled WebAssembly with identical computational logic.

The research employs automated Playwright-based benchmarking to measure execution time, frame-time distributions, scaling behavior, and memory usage across multiple browsers. Results demonstrate that WebAssembly provides **1.6–1.8× speedup** for compute-intensive numerical operations (matrix multiplication), while GPU-bound rendering workloads show **near-identical performance** between JavaScript and WebAssembly due to rendering bottlenecks masking computational advantages.

## Key Findings

### Matrix Multiplication (CPU-Bound)
- **Peak speedup:** 1.84× at n=256 (WASM vs JS)
- **Average speedup:** 1.5× across workload sizes
- **Scaling:** Consistent advantages emerge at n≥128
- **P95 latency:** Mixed results—better for small matrices (n≤128), worse for large matrices (n≥256) due to cache pressure

### Particle Rendering (GPU-Bound)
- **Frame-level performance:** ~60 FPS for both JS and WASM (GPU bottleneck)
- **Step-level speedup:** 1.7–2.8× for physics computation (not reflected in frame rate)
- **P95 latency:** WASM shows 12–18% better tail latency stability
- **Memory:** Deterministic allocation patterns in WASM

### Engineering Trade-offs
- **Setup complexity:** WASM requires Rust toolchain, wasm-pack, build pipeline
- **Debugging:** JavaScript provides superior visibility and iteration speed
- **Interoperability:** Zero-copy memory access critical for minimizing JS↔WASM overhead
- **Use case suitability:** WASM excels in numerical/computational kernels; JavaScript sufficient for I/O and UI-bound tasks

---

## Repository Structure

```
.
├── apps/
│   ├── js-rendering/          # JavaScript particle physics simulation
│   ├── wasm-rendering/        # WebAssembly particle physics simulation
│   ├── js-matrix/             # JavaScript matrix multiplication
│   ├── wasm-matrix/           # WebAssembly matrix multiplication
│   └── shared/                # Shared utilities (seeded RNG, helpers)
│
├── wasm-kernels/
│   └── kernels/
│       ├── particles/         # Rust particle physics kernel
│       └── matrix/            # Rust matrix multiplication kernel
│
├── tools/
│   ├── bench-runner/          # Playwright-based automation
│   │   ├── index.mjs          # Single benchmark runner
│   │   ├── sweep.mjs          # Particle rendering parameter sweeps
│   │   └── matrix-sweep.mjs   # Matrix multiplication parameter sweeps
│   └── charts/                # Python visualization scripts
│       ├── rendering_charts.py
│       └── matrix_charts.py
│
├── results/
│   ├── figures/               # Generated charts and CSV aggregations
│   │   ├── rendering/         # Particle rendering results
│   │   └── matrix/            # Matrix multiplication results
│   ├── raw/                   # Raw benchmark JSON (gitignored)
│   └── aggregated/            # Processed data (gitignored)
│
├── docs/
│   └── ENV.md                 # Detailed environment setup guide
│
├── package.json               # Node.js dependencies and scripts
├── vite.config.ts             # Vite build configuration
└── tsconfig.json              # TypeScript configuration
```

---

## Architecture Overview

### Twin Application Pattern

The methodology enforces **identical computational logic** across JavaScript and WebAssembly implementations to ensure fair comparison:

- **JS Baseline:** Pure JavaScript implementations in `apps/js-rendering/` and `apps/js-matrix/`
- **WASM Comparison:** Rust-compiled WebAssembly kernels in `wasm-kernels/kernels/`, integrated via thin JavaScript bridges in `apps/wasm-rendering/` and `apps/wasm-matrix/`
- **Deterministic Initialization:** Both variants use seeded linear congruential generator (LCG) for reproducible initial states
- **Shared Rendering:** Both particle simulations use PixiJS/WebGL (only computation layer differs)

### WASM Bridge Pattern

WebAssembly applications use zero-copy memory access to minimize boundary crossing overhead:

```typescript
// Example from apps/wasm-rendering/src/wasm-bridge.ts
export async function initWasm(n, width, height, ...) {
  const mod = await import('../../../wasm-kernels/kernels/particles/pkg/particles.js')
  posPtr = mod.positions_ptr()  // Direct pointer to WASM linear memory
  posLen = mod.positions_len()
}

export function getPositions(): Float32Array {
  // Zero-copy view over WASM memory buffer
  return new Float32Array(wasmModule.memory.buffer, posPtr, posLen)
}
```

### Metrics Collection

All applications expose standardized APIs for automated benchmarking:

- `window.__dumpResults()` → Returns `{ startup, frameTimes, stepTimes }`
- `window.__sampleMemory()` → Chrome-specific memory measurement
- Performance marks: `app_start`, `first_frame`, `startup`

Query parameters control workload characteristics:
- Rendering: `?particles=400&duration=15&computeIntensity=0`
- Matrix: `?n=256&reps=20&seed=1337`

---

## Prerequisites

### Required Software

- **Node.js** ≥ 18.x
- **npm** ≥ 9.x
- **Rust** (latest stable via [rustup](https://rustup.rs/))
- **wasm-pack** ≥ 0.13.x (`cargo install wasm-pack`)
- **Python** 3.x (for chart generation)
- **Chromium/Chrome** and **Firefox** (for cross-browser benchmarking)

### Python Dependencies

```bash
pip install matplotlib pandas numpy
```

See [docs/ENV.md](docs/ENV.md) for detailed setup instructions.

---

## Setup and Installation

### 1. Clone and Install Dependencies

```bash
git clone https://github.com/Chankse/JavaScript-vs-WebAssembly-Comparative-Analysis.git
cd JavaScript-vs-WebAssembly-Comparative-Analysis
npm install
```

### 2. Build WebAssembly Kernels

**Critical:** WASM kernels must be built before running WASM demos.

```bash
# Particle physics kernel
npm run wasm:build

# Matrix multiplication kernel
npm run wasm:build:matrix

# Clean all WASM build artifacts
npm run wasm:clean
```

Build outputs are generated in `wasm-kernels/kernels/{particles,matrix}/pkg/` (gitignored).

---

## Running Demonstrations

### Particle Rendering Demos

```bash
# JavaScript baseline (http://localhost:5173)
npm run dev:js

# WebAssembly version (http://localhost:5173)
npm run dev:wasm
```

**Query parameters:**
- `particles` (default: 400) — Number of particles
- `duration` (default: 30) — Benchmark duration in seconds
- `computeIntensity` (default: 0) — Physics complexity multiplier (0 or 5)

Example: `http://localhost:5173?particles=1600&duration=15&computeIntensity=5`

### Matrix Multiplication Demos

```bash
# JavaScript baseline
npm run dev:js-matrix

# WebAssembly version
npm run dev:wasm-matrix
```

**Query parameters:**
- `n` (default: 128) — Matrix dimension (n×n)
- `reps` (default: 10) — Number of multiplication repetitions
- `seed` (default: 1337) — RNG seed for deterministic matrices

---

## Benchmarking

### Single Benchmark Run

**Note:** Dev server must be running in a separate terminal.

```bash
# Terminal 1: Start dev server
npm run dev:js

# Terminal 2: Run benchmark
npm run bench:js:chromium
npm run bench:wasm:chromium
npm run bench:js:firefox
npm run bench:wasm:firefox
```

### Automated Parameter Sweeps

**Rendering workloads:**
Automatically varies particle counts (400, 800, 1600, 3200) and compute intensities (0, 5).

```bash
npm run sweep:js:chromium
npm run sweep:wasm:chromium
npm run sweep:js:firefox
npm run sweep:wasm:firefox
```

**Matrix workloads:**
Automatically varies matrix sizes (64×64, 128×128, 256×256, 512×512).

```bash
npm run sweep:js-matrix:chromium
npm run sweep:wasm-matrix:chromium
```

Outputs raw JSON to `results/raw/{rendering,matrix}/`.

---

## Generating Visualizations

Process benchmark results and generate publication-quality charts:

```bash
# Particle rendering charts
npm run charts:rendering

# Matrix multiplication charts
npm run charts:matrix
```

**Outputs:**
- PNG figures → `results/figures/{rendering,matrix}/`
- Aggregated CSV → `results/figures/{rendering,matrix}/*.csv`
- Summary tables → `results/figures/{rendering,matrix}/*.md`

**Generated Charts:**
- Execution time vs workload size
- Speedup ratios (JS/WASM)
- Frame time distributions (mean, P95)
- Startup time comparisons
- Cross-workload performance comparison
- P95 tail latency analysis
- Memory usage patterns (WASM)

---

## Results Summary

### Matrix Multiplication Performance

| Matrix Size | JavaScript (ms) | WebAssembly (ms) | Speedup | Improvement |
|-------------|-----------------|------------------|---------|-------------|
| 64×64       | 0.50            | 0.50             | 1.00×   | +0.0%       |
| 128×128     | 3.45            | 2.20             | 1.57×   | +56.8%      |
| 256×256     | 28.85           | 15.65            | 1.84×   | +84.3%      |
| 512×512     | 218.05          | 136.10           | 1.60×   | +60.2%      |

**Key Insight:** WebAssembly provides consistent 1.5–1.8× speedup for O(n³) numerical workloads at medium to large scales (n≥128).

### Particle Rendering Performance (Chromium)

| Particles | Intensity | JS FPS | WASM FPS | Frame Time Speedup |
|-----------|-----------|--------|----------|--------------------|
| 400       | 0         | ~59    | ~60      | 1.02×              |
| 400       | 5         | ~54    | ~60      | 1.10×              |
| 1600      | 0         | ~59    | ~60      | 1.01×              |
| 1600      | 5         | ~58    | ~60      | 1.03×              |
| 3200      | 5         | ~57    | ~60      | 1.05×              |

**Key Insight:** GPU rendering dominates total frame time (~16-17ms), masking computational speedups. WASM's 1.7–2.8× physics speedup does not translate to frame-level gains.

### P95 Tail Latency

- **Rendering:** WASM shows 12–18% lower P95 frame times (better stability)
- **Matrix (small):** WASM shows 57–61% lower P95 at n≤128
- **Matrix (large):** WASM shows 28–31% **higher** P95 at n≥256 (cache pressure trade-off)

---

## Development Workflow

### Making Changes

1. **Edit source code** in `apps/` or `wasm-kernels/`
2. **Rebuild WASM** (if Rust changed): `npm run wasm:build`
3. **Test both variants** to ensure visual/functional equivalence
4. **Run sweeps** to collect performance data
5. **Generate charts** for analysis

### Fair Comparison Requirements

- **Identical computation logic** across JS and WASM variants
- **Same initial conditions** using deterministic seeded RNG
- **Same rendering backend** (PixiJS/WebGL)
- **Frame-independent physics** using delta time (`dt`)

---

## Technology Stack

### Frontend
- **TypeScript/JavaScript** (ES2022)
- **Vite** (build tool, dev server)
- **PixiJS 8.x** (WebGL rendering)

### WebAssembly
- **Rust** (stable toolchain)
- **wasm-pack** (build tool)
- **wasm-bindgen** (JS bindings)
- **Target:** `web` (ES module output)

### Benchmarking
- **Playwright** (browser automation)
- **Node.js** (test orchestration)
- **Python** (data processing, matplotlib visualization)

---

## License

This work is submitted as a Master's thesis to the Czech University of Life Sciences Prague. The code is provided for academic and educational purposes.

---

## Citation

If you use this work in academic research, please cite:

```
Chankseliani, G. (2025). Comparative Analysis of JavaScript and WebAssembly
for Front-End Applications. Master's Thesis, Czech University of Life Sciences
Prague, Faculty of Economics and Management.
```

---

## Contact

For questions or collaboration inquiries, please open an issue in this repository.