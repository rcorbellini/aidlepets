// Os golpes que o relógio desenha numa luta de verdade: `tests/test_pet_relogio.py` manda pela entrada o que o celular mandou ao
// relógio, e lê, de cada golpe e de cada tiro sozinho, as folhas que aparecem do começo ao fim dele.
import { readFileSync } from 'node:fs'
import { strikesAt } from '../lib/strikes.js'
import { SHEETS } from '../lib/fx.js'

const state = JSON.parse(readFileSync(0, 'utf8'))
const foes = state.bosses.map(() => ({ x: 290, y: 220, left: true }))
const seen = (one, at) => {
  const names = new Set()
  for (let q = -0.5; q < 1.3; q += 0.1) {
    const layers = strikesAt({ ...state, bosses: state.bosses.map((b) => ({ ...b, waves: [] })), blows: [], shots: [], ...one }, at + q, foes, [94, 150])
    for (const c of [...layers.floor, ...layers.mid, ...layers.front]) if (c.frame < SHEETS[c.sheet][5]) names.add(c.sheet)
  }
  return [...names]
}
console.log(JSON.stringify({
  sheets: SHEETS,
  blows: state.blows.map((b) => [...b, seen({ blows: [b] }, b[0])]),
  shots: state.shots.map((s) => [...s.slice(0, 3), seen({ shots: [s] }, s[0])]),
}))
