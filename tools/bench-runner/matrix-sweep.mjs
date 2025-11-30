import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
const pexec = promisify(execFile)

const app = process.argv[2] // 'js-matrix' or 'wasm-matrix'
const browser = process.argv[3] || 'chromium'
const port = process.argv[4] // Optional port parameter
const nList = [64, 128, 256, 512]
const reps = 20

if (!app) {
  console.error('Usage: node tools/bench-runner/matrix-sweep.mjs <app> [browser] [port]')
  process.exit(1)
}

;(async () => {
  for (const n of nList) {
    const args = [
      'tools/bench-runner/index.mjs',
      app, browser, String(n), String(reps)
    ]
    if (port) {
      args.push(String(port))
    }
    console.log(`\n→ Running ${app} ${browser} n=${n} reps=${reps}${port ? ` port=${port}` : ''}`)
    const { stdout, stderr } = await pexec('node', args)
    if (stdout) console.log(stdout.trim())
    if (stderr) console.error(stderr.trim())
  }
})().catch(err => { console.error(err); process.exit(1) })
