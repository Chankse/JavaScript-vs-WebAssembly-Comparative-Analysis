/**
 * Simple Linear Congruential Generator (LCG) for deterministic random numbers.
 * Uses the same algorithm across JS and WASM implementations for reproducibility.
 *
 * Parameters from Numerical Recipes (widely used, good statistical properties):
 * - a = 1664525
 * - c = 1013904223
 * - m = 2^32
 */
export class SeededRNG {
  private state: number

  constructor(seed: number) {
    this.state = seed >>> 0 // Ensure unsigned 32-bit integer
  }

  /**
   * Returns a random float in [0, 1)
   */
  next(): number {
    // LCG: state = (a * state + c) mod m
    this.state = (1664525 * this.state + 1013904223) >>> 0
    return this.state / 0x100000000 // Divide by 2^32
  }

  /**
   * Returns a random float in [min, max)
   */
  range(min: number, max: number): number {
    return min + this.next() * (max - min)
  }
}

/**
 * Generate deterministic initial particle state.
 * Used by both JS baseline and WASM implementations.
 *
 * @param n Number of particles
 * @param width Canvas width
 * @param height Canvas height
 * @param seed Random seed for deterministic generation
 * @param speed Particle speed (pixels per second)
 * @param radius Particle radius (for bounds-aware positioning)
 */
export function generateParticleState(
  n: number,
  width: number,
  height: number,
  seed = 1337,
  speed = 200.0,
  radius = 2.0
) {
  const rng = new SeededRNG(seed)
  const positions = new Float32Array(n * 2)
  const velocities = new Float32Array(n * 2)

  for (let i = 0; i < n; i++) {
    const ix = i * 2
    const iy = ix + 1

    // Positions: random within bounds (accounting for radius)
    positions[ix] = rng.range(radius, width - radius)
    positions[iy] = rng.range(radius, height - radius)

    // Velocities: uniformly distributed angle with constant speed
    // This ensures unbiased directions (avoids diagonal bias)
    const angle = rng.next() * Math.PI * 2
    velocities[ix] = Math.cos(angle) * speed
    velocities[iy] = Math.sin(angle) * speed
  }

  return { positions, velocities }
}
