// O `Buffer` que o Zepp OS dá pronto e o navegador não tem: só o que o ZML usa.
class Buffer extends Uint8Array {
  static alloc(n) { return new Buffer(n) }
  static allocUnsafe(n) { return new Buffer(n) }
  static isBuffer(b) { return b instanceof Buffer }
  static byteLength(text) { return new TextEncoder().encode(text).length }
  static from(v, at, n) {
    if (typeof v === 'string') return Buffer.from(new TextEncoder().encode(v).buffer)
    if (v instanceof ArrayBuffer || Object.prototype.toString.call(v) === '[object ArrayBuffer]') return new Buffer(v, at, n)
    const out = new Buffer(v.length)
    out.set(v)
    return out
  }
  static concat(list, total = list.reduce((n, b) => n + b.length, 0)) {
    const out = new Buffer(total)
    let at = 0
    for (const b of list) { out.set(b, at); at += b.length }
    return out
  }
  get view() { return new DataView(this.buffer, this.byteOffset, this.byteLength) }
  copy(to, at = 0, a = 0, b = this.length) { to.set(this.subarray(a, b), at); return b - a }
  fill(v, a = 0, b = this.length) { typeof v === 'object' ? this.set(v.subarray(0, b - a), a) : super.fill(v, a, b); return this }
  toString() { return new TextDecoder().decode(this) }
}
for (const [name, size] of [['Uint8', 1], ['Uint16', 2], ['Uint32', 4], ['Int8', 1], ['Int16', 2], ['Int32', 4]]) {
  for (const [end, little] of size === 1 ? [['', true]] : [['LE', true], ['BE', false]]) {
    const node = name.replace('Uint', 'UInt') + end
    Buffer.prototype[`read${node}`] = function (at = 0) { return this.view[`get${name}`](at, little) }
    Buffer.prototype[`write${node}`] = function (v, at = 0) { this.view[`set${name}`](at, v, little); return at + size }
  }
}
window.Buffer = Buffer
