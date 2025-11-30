import { RNG } from './seeded-rng'
import { initWasm, setA, setB, clearC, multiply, viewC } from './wasm-bridge'

const params = new URLSearchParams(location.search)
const n    = Number(params.get('n') || 256)
const reps = Number(params.get('reps') || 20)
const seed = Number(params.get('seed') || 1337)

function makeMatrix(n: number, rng: RNG) {
  const m = new Float32Array(n * n)
  for (let i = 0; i < m.length; i++) m[i] = rng.nextFloat() * 2 - 1
  return m
}

async function run() {
  const rng = new RNG(seed)
  await initWasm(n)

  const A = makeMatrix(n, rng)
  const B = makeMatrix(n, rng)
  setA(A); setB(B)

  const times: number[] = []
  let total = 0

  for (let r = 0; r < reps; r++) {
    clearC()
    const t0 = performance.now()
    multiply()
    const t1 = performance.now()
    times.push(t1 - t0)
    total += (t1 - t0)
  }

  // optional: read C once to ensure it's "used" (avoid dead-code assumptions)
  const C = viewC(); const checksum = C[0] // touch a value

  ;(window as any).__dumpResults = () => {
    const sorted = [...times].sort((a,b)=>a-b)
    const mean = times.reduce((a,b)=>a+b,0)/times.length
    const p95 = sorted[Math.floor(sorted.length*0.95)]
    return { mode: 'headless-matmul-wasm', n, reps, seed, checksum, iter_times_ms: times, total_ms: total, mean_ms: mean, p95_ms: p95 }
  }
}
run()
