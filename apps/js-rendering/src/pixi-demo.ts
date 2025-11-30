import { Application, Graphics } from 'pixi.js'
import { generateParticleState } from '../../shared/seeded-rng'

// Metrics collection arrays
const frameTimes: number[] = []
const stepTimes: number[] = []

// Physics constants
const RADIUS = 2.0
const SPEED = 200.0

export default function demo(app: Application, particles: number, intensity: number = 0) {
  const N = particles
  const seed = 1337
  const INTENSITY = intensity

  // Generate deterministic initial state (same as WASM version)
  const { positions, velocities } = generateParticleState(
    N,
    app.renderer.width,
    app.renderer.height,
    seed,
    SPEED,
    RADIUS
  )

  const dots: { g: Graphics; vx: number; vy: number }[] = []
  for (let i = 0; i < N; i++) {
    const ix = i * 2
    const iy = ix + 1

    // Create circle at (0,0) in local space, then position the Graphics container
    const g = new Graphics().circle(0, 0, RADIUS).fill(0x00E5FF)
    g.x = positions[ix]
    g.y = positions[iy]
    app.stage.addChild(g)
    dots.push({ g, vx: velocities[ix], vy: velocities[iy] })
  }

  let lastFrame = performance.now()
  let firstFrame = true
  let firstTick = true

  app.ticker.add(() => {
    const now = performance.now()

    // Capture frame time
    frameTimes.push(now - lastFrame)
    lastFrame = now

    // Mark first frame for startup measurement
    if (firstFrame) {
      performance.mark('first_frame')
      performance.measure('startup', 'app_start', 'first_frame')
      firstFrame = false
    }

    // Skip physics on first tick to prevent jump
    if (firstTick) {
      firstTick = false
      return
    }

    // Use ticker.deltaMS for consistent timing
    const dt = app.ticker.deltaMS / 1000

    // Time the JS compute step
    const t0 = performance.now()
    for (const d of dots) {
      // Update positions
      d.g.x += d.vx * dt
      d.g.y += d.vy * dt

      // Extra compute knob (same as WASM)
      let acc = 0
      for (let k = 0; k < INTENSITY; k++) {
        // Cheap stable math to scale CPU work
        acc += (d.g.x * 1.000001 + d.g.y * 1.000003) % 7.0
      }

      // Bounce off walls with proper clamping
      if (d.g.x < RADIUS) {
        d.g.x = RADIUS
        d.vx *= -1
      } else if (d.g.x > app.renderer.width - RADIUS) {
        d.g.x = app.renderer.width - RADIUS
        d.vx *= -1
      }

      if (d.g.y < RADIUS) {
        d.g.y = RADIUS
        d.vy *= -1
      } else if (d.g.y > app.renderer.height - RADIUS) {
        d.g.y = app.renderer.height - RADIUS
        d.vy *= -1
      }
    }
    const t1 = performance.now()
    stepTimes.push(t1 - t0)
  })

  return { frameTimes, stepTimes }
}
