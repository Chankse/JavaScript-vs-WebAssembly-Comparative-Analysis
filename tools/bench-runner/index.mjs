import fs from 'node:fs'
import path from 'node:path'
import { chromium, firefox } from 'playwright'

function getOutDir(app) {
  // Detect app type and return appropriate output directory
  if (app.includes('matrix')) {
    return path.resolve('results/raw/matrix')
  }
  return path.resolve('results/raw/rendering')
}

function ts() { return new Date().toISOString().replace(/[:.]/g, '-') }

async function runOnce({ app, browserName, duration = 15, particles = 400, computeIntensity = 0, port = 5173, n, reps }) {
  const browser = browserName === 'firefox' ? await firefox.launch() : await chromium.launch()
  const ctx = await browser.newContext()
  const page = await ctx.newPage()

  // Local dev server must be running: vite serves per app folder
  let url
  if (app.includes('matrix')) {
    // Matrix apps use n and reps instead of duration and particles
    const matrixN = n || 256
    const matrixReps = reps || 20
    url = `http://localhost:${port}/?n=${matrixN}&reps=${matrixReps}&seed=1337`
  } else {
    url = `http://localhost:${port}/?duration=${duration}&particles=${particles}&computeIntensity=${computeIntensity}`
  }

  await page.goto(url, { waitUntil: 'domcontentloaded' })

  // Memory sampling for rendering apps (Chromium only)
  const memorySamples = []
  let memoryInterval = null

  // Wait for the benchmark to complete
  if (app.includes('matrix')) {
    // For matrix, wait for completion (poll for __dumpResults)
    await page.waitForFunction(() => typeof window.__dumpResults === 'function', { timeout: 120000 })
    await page.waitForTimeout(1000) // Extra buffer for computation to complete
  } else {
    // For rendering, sample memory periodically during the run (Chromium only)
    if (browserName === 'chromium') {
      // Sample memory every 3 seconds
      memoryInterval = setInterval(async () => {
        try {
          const sample = await page.evaluate(async () => {
            // @ts-ignore
            if (typeof window.__sampleMemory === 'function') {
              // @ts-ignore
              return await window.__sampleMemory()
            }
            return null
          })
          if (sample) {
            memorySamples.push(sample)
          }
        } catch (e) {
          console.warn('Memory sampling failed:', e.message)
        }
      }, 3000)
    }

    // Wait for the specified duration
    await page.waitForTimeout(duration * 1000)

    // Stop memory sampling
    if (memoryInterval) {
      clearInterval(memoryInterval)
    }

    // Take one final memory sample
    if (browserName === 'chromium') {
      try {
        const finalSample = await page.evaluate(async () => {
          // @ts-ignore
          if (typeof window.__sampleMemory === 'function') {
            // @ts-ignore
            return await window.__sampleMemory()
          }
          return null
        })
        if (finalSample) {
          memorySamples.push(finalSample)
        }
      } catch (e) {
        console.warn('Final memory sampling failed:', e.message)
      }
    }
  }

  const results = await page.evaluate(() => {
    // @ts-ignore
    if (typeof window.__dumpResults !== 'function') return null
    // @ts-ignore
    return window.__dumpResults()
  })

  // Add memory samples to results if available
  if (memorySamples.length > 0) {
    results.memorySamples = memorySamples
  }

  await browser.close()

  if (!results) throw new Error('__dumpResults() not found')

  // Build meta with appropriate fields based on app type
  const meta = {
    app,
    browser: browserName,
    timestamp: new Date().toISOString()
  }
  if (app.includes('matrix')) {
    meta.n = n
    meta.reps = reps
  } else {
    meta.duration = duration
    meta.particles = particles
    meta.computeIntensity = computeIntensity
  }
  return { meta, results }
}

function toCSV(obj, fields) {
  const header = fields.join(',')
  const values = fields.map(f => JSON.stringify(obj[f] ?? '')).join(',')
  return header + '\n' + values + '\n'
}

async function main() {
  const app = process.argv[2]
  const browserName = process.argv[3] || 'chromium'

  let params
  if (app && app.includes('matrix')) {
    // Matrix apps: n, reps
    const n = Number(process.argv[4] || 256)
    const reps = Number(process.argv[5] || 20)
    const port = Number(process.argv[6] || 5173)
    params = { app, browserName, n, reps, port, duration: 0, particles: 0, computeIntensity: 0 }
  } else {
    // Rendering apps: duration, particles, computeIntensity
    const duration = Number(process.argv[4] || 15)
    const particles = Number(process.argv[5] || 400)
    const computeIntensity = Number(process.argv[6] || 0)
    const port = Number(process.argv[7] || 5173)
    params = { app, browserName, duration, particles, computeIntensity, port }
  }

  if (!app) {
    console.error('Usage: node tools/bench-runner/index.mjs <app-name> [chromium|firefox] [params...] [port]')
    console.error('  Rendering: [durationSec] [particles] [computeIntensity]')
    console.error('  Matrix: [n] [reps]')
    process.exit(1)
  }

  const OUT_DIR = getOutDir(app)
  if (!fs.existsSync(OUT_DIR)) fs.mkdirSync(OUT_DIR, { recursive: true })

  if (app.includes('matrix')) {
    console.log(`Running benchmark: ${app} on ${browserName} with n=${params.n}, reps=${params.reps} on port ${params.port}`)
  } else {
    console.log(`Running benchmark: ${app} on ${browserName} for ${params.duration}s with ${params.particles} particles (intensity=${params.computeIntensity}) on port ${params.port}`)
  }

  const { meta, results } = await runOnce(params)

  // Generate filename based on app type
  let base
  if (app.includes('matrix')) {
    base = `${meta.app}-${meta.browser}-n${params.n}-r${params.reps}-${ts()}`
  } else {
    base = `${meta.app}-${meta.browser}-${params.duration}s-${params.particles}p-i${params.computeIntensity}-${ts()}`
  }
  const jsonPath = path.join(OUT_DIR, `${base}.json`)
  fs.writeFileSync(jsonPath, JSON.stringify({ meta, results }, null, 2))

  // CSV export - handle both rendering and matrix modes
  const csvObj = {
    app: meta.app,
    browser: meta.browser,
    duration: meta.duration,
    particles: meta.particles,
    computeIntensity: meta.computeIntensity,
    n: results.n ?? '',
    reps: results.reps ?? '',
    startup: results.startup ?? '',
    frame_mean: results.frameTimes?.mean ?? '',
    frame_p95: results.frameTimes?.p95 ?? '',
    step_mean: results.stepTimes?.mean ?? '',
    step_p95: results.stepTimes?.p95 ?? '',
    mean_ms: results.mean_ms ?? '',
    p95_ms: results.p95_ms ?? '',
    total_ms: results.total_ms ?? ''
  }
  const csv = toCSV(csvObj, Object.keys(csvObj))
  fs.writeFileSync(path.join(OUT_DIR, `${base}.csv`), csv)

  console.log('Saved:', jsonPath)
  console.log('Results:')
  if (results.frameTimes) {
    console.log(`  Startup: ${results.startup?.toFixed(2)}ms`)
    console.log(`  Frame times: mean=${results.frameTimes?.mean?.toFixed(2)}ms, p95=${results.frameTimes?.p95?.toFixed(2)}ms`)
    console.log(`  Step times: mean=${results.stepTimes?.mean?.toFixed(2)}ms, p95=${results.stepTimes?.p95?.toFixed(2)}ms`)
    if (results.memorySamples && results.memorySamples.length > 0) {
      console.log(`  Memory samples: ${results.memorySamples.length} collected`)
    }
  } else {
    console.log(`  Mode: ${results.mode}`)
    console.log(`  n=${results.n}, reps=${results.reps}`)
    console.log(`  Total: ${results.total_ms?.toFixed(2)}ms`)
    console.log(`  Mean: ${results.mean_ms?.toFixed(2)}ms, P95: ${results.p95_ms?.toFixed(2)}ms`)
  }
}

main().catch(err => {
  console.error(err)
  process.exit(1)
})
