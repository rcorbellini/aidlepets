import { createWidget, deleteWidget, prop, text_style, widget } from '@zos/ui'
import { readFileSync, writeFileSync } from '@zos/fs'
import { setPageBrightTime, setWakeUpRelaunch } from '@zos/display'
import { push } from '@zos/router'
import { BasePage } from '@zeppos/zml/base/base-page'
import { pagePlugin } from '@zeppos/zml/2.0/module/messaging/plugin/page'
import { BOSSES, EDGES, MAP, PET, WALKS } from '../../lib/maps.js'
import { bossAt, pathAt, strollPath } from '../../lib/track.js'
import { cutOf, FOOT, onScreen, strikesAt } from '../../lib/strikes.js'
import { Trail } from '../../lib/trail.js'
import { ask, CORAL, FILL, INK, label, MOSS, PAPER, shared, TEXT } from '../ui.js'

BasePage.use(pagePlugin)

const W = 416
const BEAT = 100 // os golpes trocam de quadro a cada batida; o mapa e os bichos andam uma batida sim, outra não
const SCREEN = [0, 0, W, W], CLEAR = [0, 78, W, 256] // na frente dele, o golpe não passa por cima da placa nem dos botões
const AWAKE = 120000 // a tela fica acesa por tanto tempo sem toque: mais que isso pesa na bateria
// as quatro barras na beira da tela: a comida e a alegria à esquerda, a energia e a saúde à direita
const BARS = [['food', 144, 178], ['joy', 182, 216], ['energy', -2, -36], ['health', 36, 2]] // enchem de baixo para cima
const LACK = ['Com fome', 'Sem alegria', 'Sem energia', 'Saúde baixa'] // na ordem das barras
const NONE = 'ui/nada.png' // a imagem que ainda não tem o que mostrar: um caminho vazio não é um uso previsto do IMG
const PAUSE = 700 // na primeira vez, o tempo de o relógio desenhar uma etapa antes da seguinte
const VITAL = ['placas', 'celular', 'estado'] // sem estas não há tela: fica só o recado
const STAGE = { imagens: 'as imagens', placas: 'as placas', botoes: 'os botões', celular: 'a conversa com o celular', estado: 'os dados', bichinho: 'o bichinho',
  mapa: 'o mapa', tela: 'a tela acesa', chefoes: 'o chefão', golpes: 'os golpes', aberto: 'depois de abrir' }
const pause = (ms) => new Promise((done) => setTimeout(done, ms))
const disk = {
  read: () => readFileSync({ path: 'abertura.json', options: { encoding: 'utf8' } }),
  write: (data) => writeFileSync({ path: 'abertura.json', data, options: { encoding: 'utf8' } }),
}
const ring = (start_angle, end_angle, line_width, color, radius = 202) => (
  { x: 208 - radius, y: 208 - radius, w: 2 * radius, h: 2 * radius, radius, start_angle, end_angle, line_width, color })
const near = (deg, r) => [208 + r * Math.cos(deg * Math.PI / 180), 208 + r * Math.sin(deg * Math.PI / 180)]

Page(BasePage({
  build() {
    const trail = this.trail = new Trail(disk), fell = trail.fell
    this.view = { pet: [], floor: [], bosses: [], mid: [], front: [] }
    const dead = VITAL.find((name) => trail.skip.includes(name))
    if (dead) {
      label(`O relógio reiniciou em: ${STAGE[dead]}. Mande esta frase para quem cuida do app. Abrindo de novo, ele tenta outra vez.`, 48, 108, 320, 200, 26, TEXT, { text_style: text_style.WRAP })
      trail.forgive(dead)
      return
    }
    this.report = trail.skip.length ? `Pulei: ${trail.skip.map((n) => STAGE[n]).join(', ')}` : fell ? `Reiniciou: ${STAGE[fell]}` : ''
    this.beat = 0
    this.open()
  },

  // Uma etapa por vez. A que já deu certo neste relógio não espera
  async stage(name, draw) {
    if (this.gone) return
    const known = this.trail.known(name)
    if (!this.trail.enter(name)) return
    draw()
    if (!known) await pause(PAUSE)
  },

  async open() {
    const v = this.view
    await this.stage('imagens', () => {
      v.back = createWidget(widget.FILL_RECT, { x: 0, y: 0, w: W, h: W, color: 0 })
      v.map = createWidget(widget.IMG, { x: 0, y: 0, w: W, h: W, src: NONE })
      v.floor = this.pool(8)
      // os chefões ficam atrás do bichinho, para ele nunca sumir. São três lugares por causa da Reunião
      v.bosses = [0, 1, 2].map(() => ({ img: createWidget(widget.IMG, { x: 0, y: 0, w: W, h: W, src: NONE }), drawn: '' }))
      v.mid = this.pool(8)
    })
    await this.stage('placas', () => this.signs())
    await this.stage('botoes', () => {
      this.door(74, 298, 'food', 'page/food/index')
      v.events = this.door(266, 298, 'events', 'page/events/index')
      this.door(170, 326, 'places', 'page/places/index')
    })
    if (this.gone) return
    v.alert = this.pill(54, 130, 308, 120, INK, PAPER, 24, 24)
    await this.show(shared().state)
    if (this.gone) return
    this.trail.enter('celular') // só termina quando a resposta chega
    await this.refresh()
    if (this.gone) return
    await this.stage('tela', () => {
      setPageBrightTime({ brightTime: AWAKE })
      setWakeUpRelaunch({ relaunch: true }) // levantou o pulso, volta para o bichinho, e não para o mostrador
    })
    if (this.gone) return
    this.trail.settle()
  },

  signs() {
    const v = this.view
    v.shade = createWidget(widget.FILL_RECT, { x: FOOT[0] - 28, y: FOOT[1] - 9, w: 56, h: 16, radius: 8, color: 0, alpha: 80 })
    v.bars = BARS.map(([icon, from, to]) => {
      const [x, y] = near((from + to) / 2, 180).map(Math.round)
      this.arc(Math.min(from, to), Math.max(from, to), 8, 0x24505b)
      createWidget(widget.FILL_RECT, { x: x - 16, y: y - 16, w: 32, h: 32, radius: 16, color: INK })
      createWidget(widget.IMG, { x: x - 9, y: y - 8, src: `ui/${icon}.png` })
      return { from, to, arc: this.arc(Math.min(from, to), Math.min(from, to) + 1, 8, MOSS) }
    })
    v.sign = this.pill(86, 38, 244, 40, PAPER, INK, 24)
    v.boss = this.pill(80, 42, 256, 34, CORAL, INK, 20) // na luta, no lugar da placa: a cabeça do chefão fica à vista
    v.note = this.pill(74, 256, 268, 36, INK, PAPER, 22)
  },

  // o mapa e os bichos só começam a andar depois de desenhados uma vez
  run() {
    if (!this.timer) this.timer = setInterval(() => { if (this.beat++ % 2 === 0) this.step(); this.strike(); this.calm() }, BEAT)
  },

  // a luta que começou e seguiu por uns segundos deu certo
  calm() {
    const { at } = this.trail
    if (at !== 'chefoes' && at !== 'golpes') { this.since = 0; return }
    if (this.seen !== at) { this.seen = at; this.since = this.beat }
    if (this.beat - this.since > 30) this.trail.settle()
  },

  // lugares de imagem à espera de um golpe
  pool(n) { return Array.from({ length: n }, () => ({ img: createWidget(widget.IMG, { x: 0, y: 0, w: 1, h: 1, src: NONE }), drawn: '' })) },

  arc(...args) { return createWidget(widget.ARC, ring(...args)) },

  // com `radius` próprio, é o quadro do recado comprido, que quebra linha
  pill(x, y, w, h, back, color, size, radius) {
    const box = createWidget(widget.FILL_RECT, { x, y, w, h, radius: radius || h / 2, color: back })
    const text = label('', x + 14, y, w - 28, h, size, color, radius ? { text_style: text_style.WRAP } : {})
    const pill = { text, set(value) { box.setProperty(prop.VISIBLE, !!value); text.setProperty(prop.VISIBLE, !!value); if (value) text.setProperty(prop.TEXT, value) } }
    pill.set('')
    return pill
  },

  door(x, y, name, url) {
    const face = (lit) => ({ x, y, w: 76, h: 70, normal_src: `ui/btn-${name}${lit ? '-live' : ''}.png`, press_src: `ui/btn-${name}-down.png`, click_func: () => push({ url }) })
    const button = createWidget(widget.BUTTON, face(false))
    return { light(on) { button.setProperty(prop.MORE, face(on)) } }
  },

  async refresh() {
    clearTimeout(this.again)
    const keep = shared()
    keep.stale = false
    const got = await ask(this, 'state', { have: keep.sprite?.id })
    if (this.gone) return
    if (got.ok) {
      if (got.sprite && (got.sprite.rects || got.sprite.model)) keep.sprite = got.sprite // sem os retângulos, vale o que já está aqui
      keep.state = { ...got, at: Date.now() }
      await this.show(keep.state)
      if (this.gone) return
    } else if (keep.state && ['celular', 'rede'].includes(got.code)) {
      this.view.note.set('Sem sinal agora') // o mapa que já está na tela ainda serve
    } else {
      this.dress(null)
      this.view.alert.set(got.text)
    }
    this.again = setTimeout(() => this.refresh(), (got.ok ? got.next || 60 : 30) * 1000)
  },

  async show(state) {
    const v = this.view
    v.alert.set(!state ? 'Procurando o seu bichinho…' : state.empty ? 'A conta está sem bichinho ativo. Escolha um em aidlepets.com.' : '')
    v.shade.setProperty(prop.VISIBLE, false)
    if (!state || state.empty) return
    this.stroll = strollPath(WALKS[state.place] || WALKS.rancho)
    await this.stage('estado', () => this.tell(state))
    if (this.gone) return
    await this.stage('bichinho', () => this.dress(state.away ? null : shared().sprite))
    if (this.gone) return
    this.here = null
    await this.stage('mapa', () => { this.paint = !!v.map; this.step() })
    if (!this.gone) this.run()
  },

  tell(state) {
    const v = this.view
    v.back?.setProperty(prop.MORE, { x: 0, y: 0, w: W, h: W, color: EDGES[state.place] || 0 })
    v.sign.set(state.boss ? '' : `${state.label}${state.guard ? ` · nv ${state.guard}` : ''}`)
    v.boss.set(state.boss ? `${state.boss.hp}% ${state.boss.label}` : '')
    v.note.set(this.report || (state.away ? 'Em expedição' : state.asleep ? `${state.name} está dormindo` : state.low >= 0 ? LACK[state.low] : `${state.name} · Nv ${state.level}`))
    state.needs.forEach((value, i) => {
      const { from, to, arc } = v.bars[i], end = from + (to - from) * Math.max(3, value) / 100
      arc.setProperty(prop.MORE, ring(Math.min(from, end), Math.max(from, end), 8, value < 30 ? CORAL : value < 60 ? FILL : MOSS))
    })
    v.events?.light(state.live)
  },

  // O bichinho: a arte pronta, quando a espécie tem uma, ou os retângulos que vieram do celular.
  dress(sprite) {
    const v = this.view
    v.shade.setProperty(prop.VISIBLE, !!sprite)
    if (v.worn === sprite?.id) return
    v.worn = sprite?.id
    v.pet.splice(0).forEach((w) => deleteWidget(w))
    v.front.splice(0).forEach((slot) => deleteWidget(slot.img))
    v.art = null
    if (!sprite) return
    if (sprite.model) {
      const x = FOOT[0] - PET.box / 2, y = FOOT[1] - PET.box + 4 * PET.zoom
      v.art = createWidget(widget.IMG, { x, y, src: `pets/${sprite.id}.png` })
      v.pet.push(v.art)
      v.front = v.map ? this.pool(12) : [] // depois dele, para o golpe ficar na frente
      return
    }
    const x0 = FOOT[0] - 12 * PET.zoom, y0 = FOOT[1] - 24 * PET.zoom
    for (const [x, y, w, h, color] of sprite.rects) v.pet.push(createWidget(widget.FILL_RECT, { x: x0 + x, y: y0 + y, w, h, color }))
    v.front = v.map ? this.pool(12) : []
  },

  // o segundo da rodada em que a luta está agora
  clock: (state) => (state.t || 0) + (Date.now() - state.at) / 1000 * (state.pace || 1),

  // Um passo: na rodada, o lugar em que ele está lutando de verdade; fora dela, o passeio.
  step() {
    const { state, stale } = shared()
    if (stale) this.refresh() // outra tela mexeu no jogo: ele comeu, viajou ou foi escalado
    if (!state?.place || !this.stroll) return
    const t = this.clock(state)
    const fighting = state.path.length && (state.bosses.length || t <= state.end + 0.5) // com o chefão à vista, ele não sai a passeio
    const goal = state.asleep || state.away ? this.stroll[0].slice(1)
      : fighting ? pathAt(state.path, t) : pathAt(this.stroll, (Date.now() / 1000) % this.stroll[this.stroll.length - 1][0])
    const from = this.here || goal
    const [x, y] = this.here = [from[0] + (goal[0] - from[0]) * 0.5, from[1] + (goal[1] - from[1]) * 0.5]
    const pos_x = Math.round(FOOT[0] - x * MAP.zoom), pos_y = Math.round(FOOT[1] - (y - MAP.top) * MAP.zoom)
    const at = `${state.place}:${pos_x}:${pos_y}`
    if (this.paint && at !== this.drawn) {
      this.drawn = at
      this.view.map.setProperty(prop.MORE, { x: 0, y: 0, w: W, h: W, pos_x, pos_y, src: `maps/${state.place}.png` })
    }
    const foes = state.bosses.map((boss) => bossAt(boss, t))
    this.foes = foes.map((f) => f && { ...onScreen(f.x, f.y, this.here), left: f.x > x })
    if (foes.some(Boolean) && this.trail.later('chefoes')) this.view.bosses.forEach((slot, i) => this.foe(slot, state.bosses[i], foes[i], x, y))
    const near = foes.filter(Boolean).sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y))[0]
    this.turn(near && !state.asleep ? near.x - x : goal[0] - from[0]) // na luta, ele olha para o chefão
  },

  // Os golpes deste instante, cada um num lugar da sua camada; o lugar que sobra some.
  strike() {
    const { state } = shared(), v = this.view
    const fight = state?.bosses?.length && this.foes?.length === state.bosses.length
    if (!fight && !this.struck) return
    if (fight && !(this.trail.known('chefoes') && this.trail.later('golpes'))) return // um de cada vez: primeiro o chefão, depois os golpes
    const now = fight ? strikesAt(state, this.clock(state), this.foes, this.here) : { floor: [], mid: [], front: [] }
    this.struck = fight
    for (const layer of ['floor', 'mid', 'front']) {
      const cuts = now[layer].map((c) => cutOf(c, layer === 'front' ? CLEAR : SCREEN)).filter(Boolean)
      v[layer].forEach((slot, i) => {
        const cut = cuts[i], drawn = cut ? `${cut.src}:${cut.x}:${cut.y}:${cut.pos_x}:${cut.pos_y}` : ''
        if (drawn === slot.drawn) return
        if (!cut !== !slot.drawn) slot.img.setProperty(prop.VISIBLE, !!cut)
        slot.drawn = drawn
        if (cut) slot.img.setProperty(prop.MORE, cut)
      })
    }
  },

  // Um chefão, a partir do pé do bichinho na tela: olha para ele, muda de pose no golpe e quase some no escuro.
  foe(slot, boss, now, x, y) {
    let image = null
    if (now) {
      const [fx, fy] = BOSSES[boss.art]
      image = {
        pos_x: Math.round(FOOT[0] + (now.x - x) * MAP.zoom - fx), pos_y: Math.round(FOOT[1] + (now.y - y) * MAP.zoom - fy),
        src: `bosses/${boss.art}${now.attack ? '-a' : ''}${now.x > x ? '-l' : ''}.png`, alpha: now.dark ? 70 : 255,
      }
    }
    const drawn = image ? `${image.src}:${image.pos_x}:${image.pos_y}:${image.alpha}` : ''
    if (drawn === slot.drawn) return
    if (!image !== !slot.drawn) slot.img.setProperty(prop.VISIBLE, !!image)
    slot.drawn = drawn
    if (image) slot.img.setProperty(prop.MORE, { x: 0, y: 0, w: W, h: W, ...image })
  },

  // Só a arte pronta vira de lado: virar os retângulos seria mexer em cada um deles a cada volta.
  turn(dx) {
    const { sprite } = shared(), { art } = this.view
    if (!art || !sprite?.model || sprite.id !== sprite.model || Math.abs(dx) < 1) return
    const left = dx < 0
    if (this.left === left) return
    this.left = left
    art.setProperty(prop.MORE, { src: `pets/${sprite.model}${left ? '-l' : ''}.png` })
  },

  onDestroy() {
    this.gone = true
    this.trail.close()
    clearInterval(this.timer)
    clearTimeout(this.again)
  },
}))
