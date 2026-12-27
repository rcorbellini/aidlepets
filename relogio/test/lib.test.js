import assert from 'node:assert/strict'
import { test } from 'node:test'
import { MOUTHS, SHEETS } from '../lib/fx.js'
import { MAP, PET, WALKS } from '../lib/maps.js'
import { Service } from '../lib/service.js'
import { renamed } from '../ferramentas/zml.js'
import { petRects, RECT_MAX, spriteRects } from '../lib/sprite.js'
import { cutOf, FOOT, strikesAt } from '../lib/strikes.js'
import { blowsOf, bossAt, bossPaths, fightPath, pathAt, strollPath } from '../lib/track.js'
import { OPEN, Trail } from '../lib/trail.js'
import { when } from '../lib/when.js'

const paint = (rects, w, h) => {
  const out = Array.from({ length: h }, () => Array(w).fill(null))
  for (const [x, y, rw, rh, c] of rects) for (let j = y; j < y + rh; j++) for (let i = x; i < x + rw; i++) out[j][i] = c
  return out
}

test('os retângulos pintam o mesmo desenho, ponto a ponto', () => {
  const frame = ['..11..', '.1221.', '123321', '.1221.', '.1..1.'], palette = ['#000001', '#000002', '#000003']
  const want = frame.map((row) => [...row].map((c) => (c === '.' ? null : Number(c))))
  const rects = spriteRects(frame, palette)
  assert.deepEqual(paint(rects, 6, 5), want)
  assert.ok(rects.length < 20) // um por ponto seriam 20
})

test('todo desenho pisa no mesmo chão, no meio da caixa', () => {
  for (const size of [24, 32, 48]) {
    const rects = petRects(Array(size).fill('1'.repeat(size)), ['#123456'], PET.zoom)
    const left = Math.min(...rects.map((r) => r[0])), right = Math.max(...rects.map((r) => r[0] + r[2])), foot = Math.max(...rects.map((r) => r[1] + r[3]))
    assert.equal(foot, 24 * PET.zoom)
    assert.equal(left + right, 24 * PET.zoom)
  }
})

test('o desenho pesado demais sai com a metade dos pontos', () => {
  const noise = Array.from({ length: 32 }, (_, y) => Array.from({ length: 32 }, (_, x) => '1234567'[(x * 5 + y * 3 + x * y) % 7]).join(''))
  assert.ok(petRects(noise, Array(7).fill('#010203'), 4).length <= RECT_MAX)
})

test('na luta ele segue a rodada; fora dela não há caminho', () => {
  const walk = [[0, 0, 0], [10, 50, 0], [20, 50, 100]]
  const defense = { path: 100, team: [{}, { mine: true, awake: true }], replay: { time: 20, hunter_paths: [walk, walk] } }
  const path = fightPath(defense)
  assert.equal(path.length, 3)
  assert.ok(path[1][1] - path[0][1] === 45 && path[2][2] > path[1][2])
  assert.deepEqual(pathAt([[0, 10, 10], [10, 20, 30]], 5), [15, 20])
  defense.team[1].awake = false
  assert.deepEqual(fightPath(defense), [])
  assert.deepEqual(fightPath({ team: [{ awake: true }] }), []) // o time sem nenhum meu
})

test('o chefão golpeia na hora, some no escuro e sai de cena quando cai', () => {
  const track = [[0, 0, 0, 100], [10, 70, 110, 50]]
  const replay = { free: true, bros: [{ k: 0, key: 'ent', track }, { k: 1, key: 'sombra', track }],
    hits: [[4, 1, 'mordida', []], [7, 1, 'veneno', []], [5, 0, 'raiz', []]], hides: [[2, 1, 3]], bro_downs: [[8, 1]] }
  const [ent, sombra] = bossPaths({ replay })
  assert.deepEqual(ent.hits, [5])
  assert.deepEqual(sombra.hits, [4]) // o pingo do veneno não é golpe
  assert.deepEqual(bossAt(ent, 5), { x: 94, y: 175, attack: true, dark: false })
  assert.ok(bossAt(sombra, 2.5).dark && !bossAt(sombra, 6).attack && !bossAt(sombra, 3).dark)
  assert.equal(bossAt(sombra, 8), null)
  assert.ok(bossAt(ent, 9))
  assert.deepEqual(bossPaths({ replay: { hunter_paths: [] } }), []) // a defesa de sempre não tem chefão solto
})

const duel = (art, more) => ({ bosses: [{ art, waves: [] }], brood: [], blows: [], shots: [], element: 'mare', ...more })
const only = (layers, name) => Object.values(layers).flat().filter((c) => c.sheet.startsWith(name))

test('o fogo sai da boca do dragão, chega nele na hora do golpe e estoura', () => {
  const state = duel('dragao', { blows: [[10, 0, 'sopro']] }), foe = { x: 320, y: 230, left: true }
  const at = (t) => strikesAt(state, t, [foe], [94, 150])
  const [ball] = only(at(9.73), 'voo-fogo'), [dx, dy] = MOUTHS.dragao
  assert.ok(Math.hypot(ball.x - (foe.x - dx * MAP.zoom), ball.y - (foe.y + dy * MAP.zoom)) < 20) // virado para a esquerda, a boca é do outro lado
  const [last] = only(at(9.98), 'voo-fogo')
  assert.ok(Math.abs(last.x - FOOT[0]) < 20)
  assert.equal(only(at(9.98), 'dragao-sopro').length, 0)
  assert.deepEqual(only(at(10), 'dragao-sopro').map((c) => [c.frame, c.x, c.y]), [[0, ...FOOT]])
  assert.equal(only(at(10), 'voo').length, 0)
  assert.deepEqual(Object.values(at(12)).flat(), [])
})

test('a língua estica até ele, gruda e volta', () => {
  const state = duel('saporei', { blows: [[10, 0, 'lingua']] }), foe = { x: 100, y: 200, left: false }
  const reach = (t) => Math.max(0, ...only(strikesAt(state, t, [foe], [94, 150]), 'elo-lingua').map((c) => c.x))
  assert.ok(reach(9.9) < FOOT[0] - 20 && Math.abs(reach(10.05) - FOOT[0]) < 1 && reach(10.25) < FOOT[0] - 20)
  assert.equal(reach(10.6), 0)
})

test('o tiro dele voa até o chefão e estoura; o que erra passa ao lado, e o poder nasce no pé do chefão', () => {
  const foe = { x: 320, y: 230, left: true }, at = (kind, t) => strikesAt(duel('ent', { shots: [[5, 0, kind]] }), t, [foe], [94, 150])
  const [a] = only(at(0, 5), 'tiro-mare'), [b] = only(at(0, 5.2), 'tiro-mare')
  assert.ok(a.x > FOOT[0] && a.x < b.x && b.x < foe.x + 20)
  assert.equal(only(at(0, 5.3), 'acerto-mare').length, 1)
  assert.equal(only(at(3, 5.3), 'acerto-mare').length, 0)
  assert.ok(only(at(1, 5), 'tiro-mare')[0].frame >= 8) // o crítico é o maior
  assert.deepEqual(at(2, 5.5).mid.map((c) => [c.sheet, c.x, c.y]), [['poder-mare', foe.x, foe.y]])
  assert.deepEqual(Object.values(strikesAt(duel('ent', { shots: [[5, 0, 0]] }), 5.1, [null], [94, 150])).flat(), []) // caiu: não há em quem atirar
})

test('o golpe é cortado na borda, e fora dela não aparece', () => {
  const [w, h, ax, ay, cols] = SHEETS['poder-raio'], area = [0, 78, 416, 256]
  for (const [x, y] of [[0, 100], [415, 250], [208, 60], [208, 300]]) for (const frame of [0, cols]) {
    const cut = cutOf({ sheet: 'poder-raio', frame, x, y }, area)
    if (!cut) continue
    assert.ok(cut.x >= 0 && cut.y >= 78 && cut.x + cut.w <= 416 && cut.y + cut.h <= 256)
    assert.equal(cut.x + cut.pos_x + (frame % cols) * w, x - ax) // o pedaço à vista não sai do lugar
    assert.equal(cut.y + cut.pos_y + Math.floor(frame / cols) * h, y - ay)
  }
  assert.equal(cutOf({ sheet: 'poder-raio', frame: 0, x: 900, y: 100 }, area), null)
})

test('só descem os golpes que pegam nele, os tiros que são dele e o par certo do combo', () => {
  const track = [[0, 0, 0, 1], [10, 70, 110, 1]]
  const replay = { free: true, bros: [{ k: 0, key: 'ent', track }, { k: 2, key: 'mamute', track }], tells: [[4, 6, 0, 0, 5, [0, 2], 'folha+mare', '']],
    hits: [[1, 0, 'onda', [[0, 5]]], [2, 2, 'gelo', [[1, 5]]], [3, 2, 'gelo', [[0, 5], [1, 5]]], [5, 11, 'cria', [[1, 2]]], [6, -1, 'combo', [[1, 9]]]],
    shots: [[1, 1, 2, 0, 9], [2, 0, 2, 0, 9], [3, 0, 2, 2, 9], [3.5, 1, 2, 5, 9], [4, 1, 12, 1, 9], [5, 1, 2, 4, 9]] }
  const got = blowsOf({ team: [{ element: 'raio' }, { element: 'brasa', mine: true }], replay })
  assert.deepEqual(got.blows, [[2, 1, 'gelo'], [3, 1, 'gelo'], [5, 11, 'cria'], [6, -1, 'combo-folha-mare']])
  assert.deepEqual(got.shots, [[1, 1, 0], [3.5, 1, 5, 'combo-brasa-raio'], [4, 12, 1]]) // a sangria não voa
  assert.equal(got.element, 'brasa')
  assert.deepEqual(blowsOf({ team: [], replay: {} }).blows, [])
})

test('o passeio fecha a volta em todos os lugares, sem sair do chão', () => {
  for (const [place, points] of Object.entries(WALKS)) {
    const path = strollPath(points)
    assert.deepEqual(path[0].slice(1), path[path.length - 1].slice(1), place)
    for (const [i, p] of path.entries()) {
      assert.ok(!i || p[0] >= path[i - 1][0], place)
      assert.ok(p[1] >= 12 && p[1] <= 176 && p[2] >= 40 && p[2] <= 290, `${place}: ${p}`)
    }
  }
})

test('as horas saem como a pessoa fala', () => {
  const now = new Date(2026, 11, 24, 21, 0).getTime(), at = (d, h) => new Date(2026, 11, d, h, 0).toISOString()
  assert.equal(when(at(24, 22), now), '22:00')
  assert.equal(when(at(25, 4), now), 'amanhã 04:00')
  assert.equal(when(at(26, 20), now), 'sáb 20:00')
})

const phone = (reply, token = 'cl_abc') => {
  const sent = []
  return { sent, service: new Service({ token: () => token, fetch: async (o) => { sent.push(o); return reply(o) } }) }
}

test('sem token, nada sai do celular', async () => {
  const { sent, service } = phone(() => assert.fail(), '')
  const got = await service.answer({ method: 'state' })
  assert.equal(got.code, 'token')
  assert.equal(sent.length, 0)
})

test('o token vai só para o aidlepets, e o relógio nunca o recebe', async () => {
  const { sent, service } = phone(() => ({ status: 401, body: '{}' }))
  const got = await service.answer({ method: 'state' })
  assert.ok(sent[0].url.startsWith('https://aidlepets.com/api/pet') && sent[0].headers.Authorization === 'Bearer cl_abc')
  assert.equal(got.code, 'token')
  assert.ok(!JSON.stringify(got).includes('cl_abc'))
})

test('a recusa do jogo chega com as palavras dele; sem rede, a frase diz o que conferir', async () => {
  const no = phone(() => ({ status: 400, body: JSON.stringify({ detail: 'Faisca está sem fome.' }) }))
  assert.deepEqual(await no.service.answer({ method: 'act', params: { a: 'comer', g: 'racao' } }), { ok: false, code: 'jogo', text: 'Faisca está sem fome.' })
  const off = phone(() => { throw Error('offline') })
  assert.equal((await off.service.answer({ method: 'places' })).code, 'rede')
})

test('ação fora da lista não sai do celular', async () => {
  const { sent, service } = phone(() => assert.fail())
  for (const params of [{ a: 'fundir', g: '1' }, { a: 'constructor' }, {}]) assert.equal((await service.answer({ method: 'act', params })).ok, false)
  assert.equal((await service.answer({ method: 'api', params: '/api/account' })).ok, false)
  assert.equal(sent.length, 0)
})

test('o campo `set` da ZML troca de nome, que o compilador do relógio não o aceita', () => {
  const zml = 'x={set(e){this.set=e}};K=class{set=/* @__PURE__ */ new Set;add(e){this.set.add(e)}remove(e){e?this.set.delete(e):this.set.clear()}};y.set=1'
  const fixed = 'x={set(e){this.set=e}};K=class{fns=/* @__PURE__ */ new Set;add(e){this.fns.add(e)}remove(e){e?this.fns.delete(e):this.fns.clear()}};y.set=1'
  assert.equal(renamed(zml), fixed)
  assert.equal(renamed(fixed), fixed)
})

test('a etapa que derrubou o relógio é pulada na abertura seguinte, e sair por vontade própria não conta', () => {
  let file
  const disk = { read: () => file, write: (t) => { file = t } }
  const first = new Trail(disk)
  assert.ok(first.enter('placas') && first.enter('mapa')) // e aqui o relógio reinicia
  const second = new Trail(disk)
  assert.equal(second.fell, 'mapa')
  assert.ok(!second.enter('mapa') && second.enter('placas') && !second.later('golpes')) // o golpe espera a abertura acabar
  second.settle()
  assert.ok(second.later('golpes'))
  second.settle()
  second.close()
  const third = new Trail(disk)
  assert.deepEqual([third.fell, third.skip, third.known('placas'), third.known('golpes')], ['', ['mapa'], true, true])
  assert.deepEqual([new Trail(disk).fell, new Trail(disk).skip], [OPEN, ['mapa']]) // caiu depois de aberto: nada a pular
})
