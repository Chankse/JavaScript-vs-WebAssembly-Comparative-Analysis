import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
const pexec = promisify(execFile)

const app = process.argv[2] // 'js-rendering' or 'wasm-rendering'
const browser = process.argv[3] || 'chromium'
const particlesList = [400, 800, 1600, 3200]
const intensities = [0, 5]
const duration = 30

if (!app) {
  console.error('Usage: node tools/bench-runner/sweep.mjs <app> [browser]')
  process.exit(1)
}

;(async () => {
  for (const particles of particlesList) {
    for (const intensity of intensities) {
      const args = [
        'tools/bench-runner/index.mjs',
        app, browser, String(duration), String(particles), String(intensity)
      ]
      console.log(`\n→ Running ${app} ${browser} ${duration}s particles=${particles} intensity=${intensity}`)
      const { stdout, stderr } = await pexec('node', args)
      if (stdout) console.log(stdout.trim())
      if (stderr) console.error(stderr.trim())
    }
  }
})().catch(err => { console.error(err); process.exit(1) })
