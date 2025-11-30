// Thin JS <-> WASM bridge for batched step() calls with zero-copy memory access
import { generateParticleState } from '../../shared/seeded-rng'

let wasmModule: any
let wasmFunctions: any
let posPtr = 0
let posLen = 0

export async function initWasm(n: number, w: number, h: number, speed = 200.0, radius = 2.0, seed = 1337, intensity = 0) {
  // Import compiled wasm package from wasm-pack output
  const mod = await import('../../../wasm-kernels/kernels/particles/pkg/particles.js')

  // Initialize the WASM module
  const wasm = await mod.default()

  // Store the module and functions for later use
  wasmModule = wasm
  wasmFunctions = mod

  // Initialize particle system (allocates memory)
  mod.init(n, w, h)

  // Generate deterministic initial state (same as JS baseline)
  const { positions, velocities } = generateParticleState(n, w, h, seed, speed, radius)

  // Set initial positions and velocities from JS
  mod.set_initial_positions(positions)
  mod.set_initial_velocities(velocities)

  // Set compute intensity for workload scaling
  mod.set_intensity(intensity)

  // Get pointer and length for zero-copy access
  posPtr = mod.positions_ptr()
  posLen = mod.positions_len()
}

export function stepPositions(dt: number) {
  wasmModule.step(dt)
}

export function setDimensions(w: number, h: number) {
  wasmFunctions.set_dimensions(w, h)
}

export function getPositions(): Float32Array {
  // Zero-copy: Create a view directly over WASM memory
  // Access memory from the wasm instance returned by default()
  // The memory is automatically exported by wasm-bindgen
  return new Float32Array(wasmModule.memory.buffer, posPtr, posLen)
}

export function getWasmMemorySize(): number {
  // Return WASM linear memory size in bytes
  return wasmModule.memory.buffer.byteLength
}
