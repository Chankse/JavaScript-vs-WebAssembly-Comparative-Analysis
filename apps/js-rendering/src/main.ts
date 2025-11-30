import { Application, Graphics } from 'pixi.js'
import demo from './pixi-demo'

// Mark startup
performance.mark('app_start')

// Read query params
const params = new URLSearchParams(location.search)
const PARTICLES = Number(params.get('particles') || 400)
const DURATION = Number(params.get('duration') || 15)
const INTENSITY = Number(params.get('computeIntensity') || 0)  // 0 = off

const app = new Application()
await app.init({ background: '#111', resizeTo: window })
document.getElementById('app')!.appendChild(app.canvas)

const metrics = demo(app, PARTICLES, INTENSITY)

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
    timestamp: performance.now()
  }

  // @ts-ignore - Chrome-specific memory API
  if (performance.measureUserAgentSpecificMemory) {
    // @ts-ignore
    const m = await performance.measureUserAgentSpecificMemory()
    result.jsHeap = m
    console.log('memorySample', result)
    return result
  }

  console.log('memorySample (no API available)', result)
  return result
}

// Expose for bench-runner later
;(window as any).__dumpResults = () => ({
  startup: performance.getEntriesByType('measure').find(m => m.name === 'startup')?.duration ?? null,
  frameTimes: summary(metrics.frameTimes),
  stepTimes: summary(metrics.stepTimes)
})

// Expose memory sampling
;(window as any).__sampleMemory = sampleMemory
