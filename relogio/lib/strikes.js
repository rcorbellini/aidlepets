// Os golpes da luta: que quadro de cada folha (`fx.js`) aparece no segundo `t`, e onde. Os tempos são os da página
// (`PET_BOSS_MOVES`, `PET_FERRAO`, `PET_MAMUTE_GELO` e a luta solta, no app.js): mudou lá, muda aqui.
import { MAP, PET } from './maps.js'
import { MOUTHS, SHEETS, STARTS, STEP } from './fx.js'
import { CRIA, pathAt } from './track.js'

export const FOOT = [208, 244] // onde o bichinho pisa na tela: o mapa anda, e ele fica
const BODY = [FOOT[0], FOOT[1] - 12 * PET.zoom] // o meio do corpo dele, onde o golpe pega
const WAVE = 0.25 // a onda sai este tanto antes de pegar
const SHOT = 0.25 // o tiro dele voa por este tanto
const AIM = 19 * MAP.zoom // o meio do corpo do chefão, acima do pé

// o que voa em bola do chefão até ele: a folha, quanto antes sai e a altura do arco
const BALLS = { sopro: ['fogo', 0.28, 11], tinta: ['tinta', 0.3, 10], lama: ['lama', 0.3, 14] }
// o que estica do chefão até ele, em elos: quanto antes sai, quanto fica, quanto leva para voltar, e se corre pelo chão
const REACH = { lingua: [0.22, 0.1, 0.26, false], ferrao: [0.14, 0.12, 0.26, false], raiz: [0.42, 0.25, 0, true], gelo: [0.22, 0.3, 0, true] }
const LINKS = 6

const mix = (a, b, k) => a + (b - a) * k
const turn = (dx, dy) => (Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8 // uma das oito direções da folha
const cel = (sheet, frame, x, y) => ({ sheet, frame, x, y })

// O quadro da folha no segundo `q` do golpe, ou nada fora dele.
function play(sheet, q, x, y) {
  const frame = Math.floor(q / STEP + 1e-6)
  return SHEETS[sheet] && frame >= 0 && frame < SHEETS[sheet][5] ? [cel(sheet, frame, x, y)] : []
}

function ball([art, lead, arc], q, from) {
  const k = (q + lead) / lead
  if (k < 0 || k >= 1) return []
  const [x, y] = from, dir = turn(BODY[0] - x, BODY[1] - y)
  return [cel(`voo-${art}`, dir, mix(x, BODY[0], k), mix(y, BODY[1], k) - Math.sin(k * Math.PI) * arc * MAP.zoom)]
}

function reach(kind, q, from) {
  const [lead, hold, back] = REACH[kind], to = REACH[kind][3] ? FOOT : BODY
  const out = q < 0 ? (q + lead) / lead : q < hold ? 1 : back ? 1 - (q - hold) / back : 0
  if (out <= 0) return []
  return Array.from({ length: LINKS }, (_, i) => {
    const k = out * (LINKS - i) / LINKS // o primeiro é a ponta
    return cel(`elo-${kind}`, i ? 1 : 0, mix(from[0], to[0], k), mix(from[1], to[1], k))
  }).reverse()
}

// Um ponto da cena, na tela, com o bichinho em `here`.
export const onScreen = (x, y, here) => ({ x: FOOT[0] + (x - here[0]) * MAP.zoom, y: FOOT[1] + (y - here[1]) * MAP.zoom })

// `foes`: cada chefão na tela agora ({ x, y } do pé e `left`, virado para a esquerda), ou nulo se caiu; `here`, onde ele está na
// cena. Volta três camadas: `floor`, embaixo de todos; `mid`, em cima do chefão e atrás do bichinho; `front`, na frente dele.
export function strikesAt(state, t, foes, here) {
  const floor = [], mid = [], front = []
  const mouth = (b) => { const [dx, dy] = MOUTHS[state.bosses[b].art]; return [foes[b].x + (foes[b].left ? -dx : dx) * MAP.zoom, foes[b].y + dy * MAP.zoom] }
  const keyOf = (b) => state.bosses[b].art.replace('rainha-', '')

  state.bosses.forEach((boss, b) => {
    if (foes[b]) for (const at of boss.waves) floor.push(...play(`onda-${keyOf(b)}`, t - at + WAVE, foes[b].x, foes[b].y))
  })
  const brood = state.brood.map((s, j) => {
    const q = s.down === null ? -1 : t - s.down
    if (t < s.born || q >= 0.6) return null
    const spot = onScreen(...pathAt(s.path, q >= 0 ? s.down : t), here)
    if (q >= 0) mid.push(...play('cria-estouro', q, spot.x, spot.y))
    else mid.push(cel('cria', (Math.floor(t / STEP + j * 3) % 8 >> 1) + (spot.x > FOOT[0] ? 4 : 0), spot.x, spot.y))
    return spot
  })
  for (const [at, b, kind] of state.blows) {
    const q = t - at
    if (q < -0.5 || q > 1.2) continue
    if (b < 0) { front.push(...play(kind, q, ...FOOT)); continue } // o combo dos irmãos já vem com o nome da folha
    if (b >= CRIA) { front.push(...play('cria-mordida', q, ...FOOT)); continue }
    const key = keyOf(b), fly = kind === 'onda' && key === 'saporei' ? 'lama' : kind // a onda do Sapo-rei é a lama que ele cospe
    if (foes[b] && BALLS[fly]) front.push(...ball(BALLS[fly], q, mouth(b)))
    if (foes[b] && REACH[fly]) {
      const ground = REACH[fly][3]
      ;(ground ? floor : front).push(...reach(fly, q, ground ? [foes[b].x, foes[b].y] : mouth(b)))
    }
    front.push(...play(`${key}-${kind}`, q - (STARTS[kind] || 0), ...FOOT))
  }
  for (const [at, b, kind, pair] of state.shots) {
    const q = t - at, foe = b >= CRIA ? brood[b - CRIA] : foes[b]
    if (q < 0 || q > 1.2 || !foe) continue
    if (kind === 2 || kind === 5) { mid.push(...play(pair || `poder-${state.element}`, q, foe.x, foe.y)); continue }
    const seed = Math.round(at * 10), miss = kind === 3 // cada tiro pega num ponto do corpo; o que erra passa ao lado
    const [wide, high] = b >= CRIA ? [0, 6 * MAP.zoom] : [((seed * 7) % 13 - 6) * MAP.zoom, AIM - ((seed * 5) % 9 - 4) * MAP.zoom]
    const x = foe.x + wide + (miss ? 36 : 0), y = foe.y - high - (miss ? 24 : 0)
    const x0 = FOOT[0] + (x < FOOT[0] ? -20 : 20), y0 = BODY[1] - 4, k = q / SHOT, crit = kind === 1
    if (k < 1) front.push(cel(`tiro-${state.element}`, turn(x - x0, y - y0) + (crit ? 8 : 0), mix(x0, x, k), mix(y0, y, k)))
    else if (kind < 2 && q - SHOT < 2 * STEP) front.push(cel(`acerto-${state.element}`, (crit ? 2 : 0) + Math.floor((q - SHOT) / STEP), x, y))
  }
  return { floor, mid, front }
}

// O pedaço da folha que aparece, cortado no quadro [x0, y0, x1, y1] da tela: fora dela, a página rolaria.
export function cutOf({ sheet, frame, x, y }, [x0, y0, x1, y1]) {
  const [w, h, ax, ay, cols] = SHEETS[sheet], left = Math.round(x) - ax, top = Math.round(y) - ay
  const a = Math.max(left, x0), b = Math.max(top, y0), c = Math.min(left + w, x1), d = Math.min(top + h, y1)
  if (c <= a || d <= b) return null
  return { x: a, y: b, w: c - a, h: d - b, pos_x: left - a - (frame % cols) * w, pos_y: top - b - Math.floor(frame / cols) * h, src: `fx/${sheet}.png` }
}
