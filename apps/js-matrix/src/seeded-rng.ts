export class RNG {
  private state: number
  constructor(seed = 1337) { this.state = seed >>> 0 }
  next() { // xorshift32
    let x = this.state
    x ^= x << 13; x ^= x >>> 17; x ^= x << 5
    this.state = x >>> 0
    return this.state
  }
  nextFloat() { return (this.next() >>> 0) / 0xffffffff }
}
