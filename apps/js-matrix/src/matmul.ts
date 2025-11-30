export function matmul_naive(C: Float32Array, A: Float32Array, B: Float32Array, n: number) {
  // C = A * B (row-major, Float32)
  for (let i = 0; i < n; i++) {
    const ioff = i * n
    for (let k = 0; k < n; k++) {
      const aik = A[ioff + k]
      const koff = k * n
      for (let j = 0; j < n; j++) {
        C[ioff + j] += aik * B[koff + j]
      }
    }
  }
}
