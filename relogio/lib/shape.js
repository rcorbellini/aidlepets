// O que desce para o relógio. A tela do jogo tem uns 160 KB e a conversa pelo Bluetooth é lenta: o celular lê tudo e manda
// só o que o pulso mostra. Funções puras, para os testes rodarem sem relógio.
import { BOSSES, MODELS, PET } from './maps.js'
import { petRects } from './sprite.js'
import { blowsOf, bossPaths, broodOf, fightPath } from './track.js'
import { clock, when } from './when.js'

const LOW = 30 // abaixo disso a barra fica coral e o recado diz o que falta
const FIGHTS = ['evento', 'trombeta', 'covil', 'rainha'] // os eventos em que basta ir até lá
const NEXT_MAX = 8

const hot = (place) => !!(place.live_boss || place.reunion?.now) // tem luta de evento lá agora
const hash = (text) => { let h = 5381; for (let i = 0; i < text.length; i++) h = (h * 33 + text.charCodeAt(i)) | 0; return (h >>> 0).toString(36) }

// O desenho dele: o nome da arte que já está no relógio ou os retângulos. `have` é o que o relógio já tem na tela: repetido
// vai só o `id`.
export function spriteOf(pet, have) {
  const { sprite } = pet
  const model = sprite.rig && `${sprite.rig.model}-${sprite.rig.stage}`
  if (MODELS.includes(model)) return { id: `${model}${pet.asleep ? '-z' : ''}`, model }
  const frame = (pet.asleep && sprite.frames.sleep?.[0]) || sprite.frames.idle[0]
  const id = hash(frame.join() + sprite.palette.join())
  return id === have ? { id } : { id, rects: petRects(frame, sprite.palette, PET.zoom) }
}

export const needsOf = (pet) => { const n = pet.needs; return [n.food, n.joy, n.energy, n.health] }

// O nome e a vida do que ele enfrenta: o chefão do lugar ou os três irmãos da Reunião juntos.
function lifeOf(boss, defense) {
  const life = (label, hp, max) => (max > 0 && hp > 0 ? { label, hp: Math.max(1, Math.round(100 * hp / max)) } : null)
  if (boss) return life(boss.label, boss.hp, boss.hp_max)
  const bros = defense?.reunion?.now ? defense.reunion.bros : []
  const sum = (field) => bros.reduce((n, b) => n + (b.down && field === 'hp' ? 0 : b[field]), 0)
  return life('Reunião', sum('hp'), sum('hp_max'))
}

export function stateOf(screen, defense, have) {
  const pet = screen.pet
  if (!pet) return { empty: true }
  const { scene } = pet, needs = needsOf(pet)
  const out = {
    name: pet.name, level: pet.level.n, place: scene.place, label: scene.short || scene.label, asleep: !!pet.asleep,
    needs, low: Math.min(...needs) < LOW ? needs.indexOf(Math.min(...needs)) : -1, away: !!pet.trip,
    guard: scene.defense?.level || null, boss: null, live: pet.places.some(hot), sprite: spriteOf(pet, have), path: [], bosses: [], brood: [], blows: [], shots: [], element: 'neutro', next: 60,
  }
  const boss = scene.boss && !scene.boss.down ? scene.boss : null
  out.boss = lifeOf(boss, defense)
  if (defense) {
    const pace = defense.replay_pace || 1
    out.path = fightPath(defense)
    out.bosses = bossPaths(defense)
    out.brood = broodOf(defense)
    Object.assign(out, blowsOf(defense))
    out.t = Math.round((defense.now - defense.replay_since) * pace * 10) / 10 // o segundo da rodada em que esta leitura saiu
    out.pace = pace
    out.end = defense.replay?.time || 0
    out.next = Math.min(110, Math.max(15, Math.round((defense.replay_since + defense.round) - defense.now) + 2)) // a rodada nova
  }
  // antes da primeira rodada dele, o chefão ainda não tem caminho: espera no alto do campo
  if (boss && !out.bosses.length) out.bosses = [{ key: boss.key, path: [[0, 94, 128]], hits: [], dark: [], down: null, waves: [] }]
  out.bosses = out.bosses.map(({ key, ...b }) => ({ ...b, art: boss?.queen ? `rainha-${key}` : key })).filter((b) => b.art in BOSSES)
  return out
}

const placesOf = (pet) => new Map(pet.places.map((p) => [p.key, p]))
const shut = (p) => !!p && p.locked && !p.visit

export function placesList(pet) {
  const rows = pet.places.map((p) => ({
    key: p.key, label: p.short || p.label, here: p.here, min: shut(p) ? p.min : null, event: hot(p),
  }))
  const rank = (r) => (r.here ? 0 : r.min ? 3 : r.event ? 1 : 2)
  return rows.sort((a, b) => rank(a) - rank(b)) // a ordenação é estável: dentro de cada grupo, a ordem do jogo
}

export function foodsList(pet) {
  return pet.items.filter((i) => i.free || i.n > 0).map((i) => ({
    key: i.key, label: i.label, n: i.free ? null : i.n, rare: i.rarity !== 'comum', // a rara também chama chefão: pede confirmação
  }))
}

const ir = (pet, place) => {
  const p = placesOf(pet).get(place)
  if (scene(pet) === place) return { note: 'Ele já está lá' }
  return shut(p) ? { note: `Abre no nível ${p.min}` } : { act: { a: 'ir', g: place, label: 'Ir lutar' } }
}
const scene = (pet) => pet.scene.place
const enlist = (on, join, leave) => ({ on, act: on ? { ...leave, label: 'Tirar da escala' } : { ...join, label: 'Escalar' } })

// O que dá para fazer num item da agenda: ir, escalar, tirar a escala ou só saber dele.
function joinOf(item, pet, agenda) {
  if (FIGHTS.includes(item.kind)) return item.live ? ir(pet, item.place) : {}
  if (item.kind === 'reuniao') {
    const line = pet.reunion?.lineup
    return line?.open && line_is(item, pet.reunion) ? enlist(line.on, { a: 'reuniao', g: 'on' }, { a: 'reuniao', g: '' }) : {}
  }
  if (item.kind === 'arena') {
    const night = pet.arena_board?.night, line = night?.lineup
    if (!line?.open || night.starts_at !== item.starts_at) return {}
    const mine = line.candidates.find((c) => c.pet === pet.id), picked = line.candidates.find((c) => c.picked)
    if (line.locked) return { on: true, note: 'Lutando até o fim' }
    if (picked) return { ...enlist(true, null, { a: 'desescalar' }), note: `${picked.name} escalado` }
    if (!mine?.can) return { note: mine?.why_not || '' }
    // quem vai para a Noite fica preso nela até o fim: pergunta antes
    return { act: { a: 'escalar', g: String(pet.id), label: 'Escalar', ask: 'Na Noite da Arena ele fica preso até o fim. Escalar?' } }
  }
  if (item.kind === 'hora') {
    const { hora } = agenda
    if (!hora?.open || hora.starts_at !== item.starts_at) return {}
    const places = placesOf(pet), down = new Set((hora.bosses || []).filter((b) => b.down).map((b) => b.place))
    const route = hora.places.map((p) => p.place).filter((p) => places.has(p) && !down.has(p))
    const on = !!hora.route && !hora.route.off
    return on || route.length ? enlist(on, { a: 'rota_hora', g: route.join() }, { a: 'sem_rota_hora' }) : {}
  }
  if (item.kind === 'natal') {
    const gift = agenda.natal?.gift
    return item.live && gift && !gift.owned ? { act: { a: 'estilo', g: `resgatar:${gift.key}`, label: 'Pegar o presente' } } : {}
  }
  return {}
}
const line_is = (item, reunion) => !reunion.starts_at || Date.parse(reunion.starts_at) === Date.parse(item.starts_at)

function ruptureItem(agenda, now) {
  const r = agenda.rupture?.active || agenda.rupture?.announced
  if (!r) return null
  const line = r.lineup, on = !!line?.order?.length, live = r.status === 'active'
  const order = r.fronts.filter((f) => !f.purified).map((f) => f.place)
  return {
    title: r.label, place: 'Cinco frentes', live, time: live ? `até ${clock(r.ends_at)}` : when(r.starts_at, now), hp: null,
    ...(line?.open ? enlist(on, { a: 'ruptura', g: order.join() }, { a: 'ruptura', g: '' }) : {}),
  }
}

export function eventsList(agenda, pet, now) {
  const names = placesOf(pet)
  const nameOf = (item) => { // o nome curto cabe na linha; o Natal diz "Todos os lugares", e aí vale o dele
    const p = names.get(item.place)
    return p?.short && p.label === item.place_label ? p.short : item.place_label
  }
  const row = (item) => {
    const boss = (item.bosses || []).length === 1 ? item.bosses[0] : null
    return {
      title: boss ? boss.label : item.kind_label, place: nameOf(item), live: item.live,
      time: item.live ? `até ${when(item.ends_at, now)}` : when(item.starts_at, now), hp: item.live && boss ? boss.hp_pct : null,
      ...joinOf(item, pet, agenda),
    }
  }
  const next = agenda.next.filter((i) => i.kind !== 'natal').map(row) // o enfeite de cada dia já está no de agora
  const rupture = ruptureItem(agenda, now)
  return [
    ...(rupture ? [rupture] : []), ...agenda.now.map(row),
    ...next.filter((r) => r.act), ...next.filter((r) => !r.act), // o que já dá para escalar vem antes do resto
  ].slice(0, agenda.now.length + (rupture ? 1 : 0) + NEXT_MAX)
}
