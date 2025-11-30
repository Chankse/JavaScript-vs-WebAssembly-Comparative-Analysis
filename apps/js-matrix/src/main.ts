import { RNG } from './seeded-rng'
import { matmul_naive } from './matmul'

const params = new URLSearchParams(location.search)
const n = Number(params.get('n') || 256)
const reps = Number(params.get('reps') || 20)
const seed = Number(params.get('seed') || 1337)

function makeMatrix(n: number, rng: RNG) {
  const m = new Float32Array(n * n)
  for (let i = 0; i < m.length; i++) m[i] = rng.nextFloat() * 2 - 1
  return m
}

async function run() {
  const rng = new RNG(seed)
  const A = makeMatrix(n, rng)
  const B = makeMatrix(n, rng)
  const times: number[] = []
  let total = 0
  for (let r = 0; r < reps; r++) {
    const C = new Float32Array(n * n) // zeroed
    const t0 = performance.now()
    matmul_naive(C, A, B, n)
    const t1 = performance.now()
    const dt = t1 - t0
    times.push(dt)
    total += dt
  }

  ;(window as any).__dumpResults = () => {
    const sorted = [...times].sort((a,b)=>a-b)
    const mean = times.reduce((a,b)=>a+b,0) / times.length
    const p95 = sorted[Math.floor(sorted.length * 0.95)]
    return { mode: 'headless-matmul-js', n, reps, seed, iter_times_ms: times, total_ms: total, mean_ms: mean, p95_ms: p95 }
  }
}
run()
