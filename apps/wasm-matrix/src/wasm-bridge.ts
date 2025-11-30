let wasm: any
let memF32!: Float32Array

export async function initWasm(n: number) {
  const mod = await import('../../../wasm-kernels/kernels/matrix/pkg/matrix.js')
  const exports = await mod.default() // IMPORTANT: instance exports
  wasm = exports
  wasm.init(n)
  memF32 = new Float32Array(wasm.memory.buffer)
}

export function setA(buf: Float32Array) { wasm.set_a(buf as any as number, buf.length) }
export function setB(buf: Float32Array) { wasm.set_b(buf as any as number, buf.length) }
export function clearC() { wasm.clear_c() }
export function multiply() { wasm.multiply() }
export function viewC(): Float32Array {
  const ptr = wasm.c_ptr()
  const len = wasm.c_len()
  return new Float32Array(memF32.buffer, ptr, len)
}
