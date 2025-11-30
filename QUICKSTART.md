# Quick Start Guide

## Prerequisites Check

Verify you have all required tools installed:

```bash
node --version    # Should be >= 18
npm --version     # Should be >= 9
rustc --version   # Should show Rust 1.90.0 or later
wasm-pack --version  # Should show 0.13.1 or later
```

If any are missing, see `docs/ENV.md` for installation instructions.

## Building the Project

### 1. Install Node Dependencies

```bash
npm install
```

### 2. Build WASM Kernel

```bash
npm run wasm:build
```

This compiles the Rust particles kernel to WebAssembly. The output will be in:
`wasm-kernels/kernels/particles/pkg/`

## Running the Demos

### JS Baseline Demo (Pure JavaScript)

```bash
npm run dev:js
```

Opens on http://localhost:5173
- 400 particles with physics simulation
- All computation in JavaScript
- PixiJS for rendering

### WASM Demo (Rust + JavaScript)

```bash
npm run dev:wasm
```

Opens on http://localhost:5173
- Same 400 particles
- Physics computed in Rust/WASM
- PixiJS for rendering (same as JS demo)
- Minimal JS/WASM interop via shared memory

## What to Expect

Both demos should display:
- 400 small white dots moving on a dark background
- Particles bounce off the edges
- Smooth 60 FPS animation

The visual output should be **identical** between JS and WASM demos.
The difference is **where** the physics computation happens.

## Building for Production

```bash
npm run build        # Builds both apps
npm run build:js     # JS demo only
npm run build:wasm   # WASM demo only
```

Output goes to `apps/*/dist/`

## Troubleshooting

### WASM build fails

Make sure Rust is in your PATH. On Windows with Git Bash, you may need to:

```bash
export PATH="$HOME/.cargo/bin:$PATH"
```

Or restart your terminal after installing Rust.

### "Module not found" errors

Re-run:
```bash
npm run wasm:build
```

The WASM package must be built before the WASM demo can import it.

### Port already in use

Kill any process on port 5173, or edit `vite.config.ts` to use a different port.
