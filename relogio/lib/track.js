// Onde o bichinho pisa na cena de 188 × 300. As contas são as da página (`petDefHunterAt`, `petReuField` e `petPostFoot`
// no app.js): mudou lá, muda aqui.

const MID = [94, 150], RX = 90, RY = 112
const FIELD = { x0: 8, sx: 172 / 70, y0: 96, sy: 168 / 110 } // o campo da luta solta (os chefões e a Reunião)
const ORDER = ['neutro', 'brasa', 'folha', 'rocha', 'raio', 'mare', 'sombra'] // a ordem do nome de um combo (`PET_COMBO_ORDER`)
const clamp = (v, a, b) => Math.max(a, Math.min(b, v))

const onField = ([, x, y]) => [FIELD.x0 + x * FIELD.sx, FIELD.y0 + y * FIELD.sy]
const tenth = (t) => Math.round(t * 10) / 10

// Um caminho do servidor em [segundo, x, y] da cena, um ponto a cada `step` segundos.
function trace(raw, place, step) {
  const out = []
  raw.forEach((p, i) => {
    if (i && i < raw.length - 1 && p[0] - out[out.length - 1][0] < step) return
    const [x, y] = place(p)
    out.push([tenth(p[0]), Math.round(clamp(x, 12, 176)), Math.round(clamp(y, 60, 254))])
  })
  return out
}

// O caminho dele na rodada. Vazio quando ele não está na luta.
export function fightPath(defense) {
  const slot = defense?.team?.findIndex((f) => f.mine) ?? -1
  if (slot < 0 || !defense.team[slot].awake) return []
  const replay = defense.replay || {}, at = defense.team[slot].at
  if (replay.free) return trace(replay.tracks?.[slot] || [], onField, 0.6)
  if (replay.hunter_paths?.[slot]?.length) {
    const angle = slot * 2.4, spread = Math.min(21, 8 * Math.sqrt(slot)), span = defense.path || 100
    return trace(replay.hunter_paths[slot], ([, x, y]) => (
      [MID[0] + x * RX / span + Math.cos(angle) * spread, MID[1] + 1 + y * RY / span + Math.sin(angle) * spread * 0.65]), 0.6)
  }
  return Array.isArray(at) ? trace([[0, ...at]], ([, x, y]) => [MID[0] + Math.round(x * 2.6), MID[1] + 2 + Math.round(y * 1.3) + (slot === 0 ? 12 : 0)], 0.6) : []
}

// Os chefões em campo (um; na Reunião, três): o caminho, os segundos em que cada um golpeia, quando some no escuro e quando
// cai nesta rodada.
export function bossPaths(defense) {
  const { free, bros, hits = [], hides = [], bro_downs: downs = [] } = defense?.replay || {}
  if (!free) return []
  return (bros || []).filter((b) => b.track?.length).map((b) => ({
    key: b.key, path: trace(b.track, onField, 1),
    hits: [...new Set(hits.filter((h) => h[1] === b.k && h[2] !== 'veneno').map((h) => tenth(h[0])))], // o pingo do veneno não é golpe
    dark: hides.filter((h) => h[1] === b.k).map((h) => [tenth(h[0]), tenth(h[2])]),
    down: downs.find((d) => d[1] === b.k)?.[0] ?? null,
    // a onda no chão aparece mesmo quando não pega nele; a do Sapo-rei é a lama, que só vai em quem apanha
    waves: hits.filter((h) => h[1] === b.k && (['pisao', 'tinta'].includes(h[2]) || (h[2] === 'onda' && b.key !== 'saporei'))).map((h) => tenth(h[0])),
  }))
}

// As crias da Gosmatriz: onde cada uma anda, quando nasce e quando estoura.
export const CRIA = 10
export function broodOf(defense) {
  const { free, brood = [] } = defense?.replay || {}
  return free ? brood.map((s) => ({ born: s.born, down: s.down ?? null, path: trace(s.track, onField, 2) })) : []
}

// Os golpes que pegam nele, [segundo, qual chefão, o golpe], e os tiros dele, [segundo, em qual chefão, o tipo, o combo]. O
// tipo é o da reprise: 0 acertou, 1 crítico, 2 poder, 3 errou, 5 combo, 6 atravessou o escuro. De 10 em diante, o número é o de
// uma cria da Gosmatriz (`broodOf`), como na reprise.
export function blowsOf(defense) {
  const { free, bros = [], hits = [], shots = [], tells = [] } = defense?.replay || {}
  const me = defense?.team?.findIndex((f) => f.mine) ?? -1
  if (!free || me < 0) return { blows: [], shots: [], element: 'neutro' }
  const order = bros.filter((b) => b.track?.length).map((b) => b.k), index = (k) => (k >= CRIA ? k : order.indexOf(k))
  const sheet = (pair) => `combo-${pair.split('+').join('-')}`
  const blows = hits.filter((h) => h[3].some(([who]) => who === me)).map(([t, src, kind]) => {
    const tell = kind === 'combo' && tells.find((x) => Math.abs(x[1] - t) < 0.2)
    return [tenth(t), src < 0 ? -1 : index(src), tell ? sheet(tell[6]) : kind, src]
  }).filter(([, b, , src]) => b >= 0 || src < 0).map((b) => b.slice(0, 3))
  const mine = shots.filter((s) => s[1] === me && index(s[2]) >= 0 && [0, 1, 2, 3, 5, 6].includes(s[3])).map(([t, , k, kind]) => {
    const out = [tenth(t), index(k), kind]
    if (kind !== 5) return out
    // o par do combo é quem soltou o poder no mesmo chefão logo antes
    const mate = shots.filter((s) => s[2] === k && s[1] !== me && (s[3] === 2 || s[3] === 5) && s[0] >= t - 1.25 && s[0] <= t).pop()
    const pair = [defense.team[me].element, defense.team[mate?.[1]]?.element || defense.team[me].element].map((e) => Math.max(0, ORDER.indexOf(e))).sort((a, b) => a - b)
    return pair[0] === pair[1] ? out : [...out, sheet(pair.map((i) => ORDER[i]).join('+'))]
  })
  return { blows, shots: mine, element: ORDER.includes(defense.team[me].element) ? defense.team[me].element : 'neutro' }
}

// O chefão no segundo `t`: onde pisa, se está golpeando e se o escuro o esconde. Nulo depois que cai.
export function bossAt(boss, t) {
  if (boss.down !== null && t >= boss.down) return null
  const [x, y] = pathAt(boss.path, t)
  return { x, y, attack: boss.hits.some((h) => t >= h - 0.35 && t < h + 0.35), dark: boss.dark.some(([a, b]) => t >= a && t < b) }
}

// O ponto do caminho no segundo `t`, em linha reta entre os guardados.
export function pathAt(path, t) {
  if (t <= path[0][0]) return [path[0][1], path[0][2]]
  for (let i = 1; i < path.length; i++) {
    const [t1, x1, y1] = path[i], [t0, x0, y0] = path[i - 1]
    if (t <= t1) {
      const k = t1 > t0 ? (t - t0) / (t1 - t0) : 1
      return [x0 + (x1 - x0) * k, y0 + (y1 - y0) * k]
    }
  }
  const last = path[path.length - 1]
  return [last[1], last[2]]
}

// O passeio à toa: a volta do lugar vira um caminho com tempo, com uma parada a cada quatro pontos.
export function strollPath(points, speed = 9, rest = 3) {
  const out = []
  let t = 0
  points.concat([points[0]]).forEach(([x, y], i, all) => {
    if (i) t += Math.hypot(x - all[i - 1][0], y - all[i - 1][1]) / speed
    out.push([t, x, y])
    if (i % 4 === 0) out.push([(t += rest), x, y])
  })
  return out
}
