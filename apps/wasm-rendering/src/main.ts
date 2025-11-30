import { Application, Graphics } from 'pixi.js'
import { initWasm, stepPositions, getPositions, setDimensions, getWasmMemorySize } from './wasm-bridge'

// Mark startup
performance.mark('app_start')

// Read query params
const params = new URLSearchParams(location.search)
const PARTICLES = Number(params.get('particles') || 400)
const DURATION = Number(params.get('duration') || 15)
const INTENSITY = Number(params.get('computeIntensity') || 0)  // 0 = off

// Physics constants
const RADIUS = 2.0
const SPEED = 200.0

// Metrics collection arrays
const frameTimes: number[] = []
const stepTimes: number[] = []

const app = new Application()
await app.init({ background: '#111', resizeTo: window })
document.getElementById('app')!.appendChild(app.canvas)

const N = PARTICLES
const dots: Graphics[] = []
for (let i = 0; i < N; i++) {
  const g = new Graphics().circle(0, 0, RADIUS).fill(0x00E5FF)
  app.stage.addChild(g)
  dots.push(g)
}

await initWasm(N, app.renderer.width, app.renderer.height, SPEED, RADIUS, 1337, INTENSITY)

// Initialize dot positions from WASM
const initialBuf = getPositions()
for (let i = 0; i < N; i++) {
  dots[i].x = initialBuf[i * 2]
  dots[i].y = initialBuf[i * 2 + 1]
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

  // Time the WASM step call
  const t0 = performance.now()
  stepPositions(dt)
  const t1 = performance.now()
  stepTimes.push(t1 - t0)

  const buf = getPositions()
  for (let i = 0; i < N; i++) {
    dots[i].x = buf[i * 2]
    dots[i].y = buf[i * 2 + 1]
  }
})

// Handle window resize
window.addEventListener('resize', () => {
  setDimensions(app.renderer.width, app.renderer.height)
})

// Summary function for metrics
function summary(arr: number[]) {
  if (arr.length === 0) return { count: 0, mean: 0, p95: 0 }
  const sorted = [...arr].sort((a, b) => a - b)
  const mean = arr.reduce((a, b) => a + b, 0) / arr.length
  const p95 = sorted[Math.floor(sorted.length * 0.95)]
  return { count: arr.length, mean, p95 }
}

// Optional memory sampling (Chrome-only, guarded)
async function sampleMemory() {
  const result: any = {
    timestamp: performance.now(),
    wasmLinearMemory: getWasmMemorySize()
  }

  // @ts-ignore - Chrome-specific memory API
  if (performance.measureUserAgentSpecificMemory) {
    // @ts-ignore
    const m = await performance.measureUserAgentSpecificMemory()
    result.jsHeap = m
    console.log('memorySample', result)
    return result
  }

  console.log('memorySample (WASM only)', result)
  return result
}

// Expose for bench-runner later
;(window as any).__dumpResults = () => ({
  startup: performance.getEntriesByType('measure').find(m => m.name === 'startup')?.duration ?? null,
  frameTimes: summary(frameTimes),
  stepTimes: summary(stepTimes)
})

// Expose memory sampling
;(window as any).__sampleMemory = sampleMemory
