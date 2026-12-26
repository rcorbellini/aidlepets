// O bichinho em retângulos. O Zepp OS 2.0 não tem canvas nem mostra imagem que chega pela rede, então o relógio monta o
// desenho com retângulos cheios: quanto menos, mais leve. Quem faz a conta é o celular.

const BOX = 24 // a caixa do bichinho na cena, em pixels do desenho
// o alfabeto das cores nos quadros do servidor, o mesmo da página (`PET_IDX`, no app.js): '1' é a primeira
const INKS = '123456789abcdefghijklmnopqrstuvwxyz0ABCDEFGHIJKLMNOPQRSTUVWXYZ!"#$%&\'()*+,-/:;<=>?@[\\]^_`{|}~'
export const RECT_MAX = 260 // o teto de retângulos: o quadro que passa disso vem com a metade dos pixels

// Um quadro do servidor (linhas de letras: '.' é vazio, o resto é a cor, em `INKS`) vira [x, y, w, h, cor],
// na ordem de pintar. Cada cor cobre também o que as seguintes vão pintar por cima: assim os pedaços emendam.
export function spriteRects(frame, palette) {
  const h = frame.length, w = frame[0].length
  const cells = frame.map((row) => [...row].map((c) => (c === '.' ? -1 : INKS.indexOf(c))))
  const count = new Map()
  for (const row of cells) for (const c of row) if (c >= 0) count.set(c, (count.get(c) || 0) + 1)
  const order = [...count.keys()].sort((a, b) => count.get(b) - count.get(a))
  const rank = new Map(order.map((c, i) => [c, i]))
  const out = []
  for (const color of order) {
    const at = rank.get(color)
    const todo = cells.map((row) => row.map((c) => c === color))
    const free = (x, y) => cells[y][x] >= 0 && rank.get(cells[y][x]) >= at
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        if (!todo[y][x]) continue
        let x1 = x
        for (let k = x + 1; k < w && free(k, y); k++) if (todo[y][k]) x1 = k
        let y1 = y
        const wide = (row) => { for (let k = x; k <= x1; k++) if (!free(k, row)) return false; return true }
        for (let k = y + 1; k < h && wide(k); k++) if (todo[k].slice(x, x1 + 1).some(Boolean)) y1 = k
        for (let j = y; j <= y1; j++) for (let k = x; k <= x1; k++) todo[j][k] = false
        out.push([x, y, x1 - x + 1, y1 - y + 1, parseInt(palette[color].slice(1), 16)])
      }
    }
  }
  return out
}

const half = (frame) => frame.filter((_, y) => y % 2).map((row) => [...row].filter((_, x) => x % 2).join(''))

// Os retângulos do bichinho nos pixels do relógio, com o canto da caixa em 0,0. O lendário (32 × 32) passa da caixa para
// cima e para os lados, com o pé no mesmo chão; o de 48 × 48 é desenhado na metade, como na página.
export function petRects(frame, palette, zoom) {
  let art = frame.length === 48 ? half(frame) : frame
  let rects = spriteRects(art, palette)
  let scale = 1
  if (rects.length > RECT_MAX) {
    art = half(art)
    rects = spriteRects(art, palette)
    scale = 2
  }
  const dx = -(art[0].length * scale - BOX) / 2, dy = -(art.length * scale - BOX)
  return rects.map(([x, y, w, h, c]) => [(x * scale + dx) * zoom, (y * scale + dy) * zoom, w * scale * zoom, h * scale * zoom, c])
}
