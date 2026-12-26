// O Zepp OS de mentira da bancada: os pedaços do `@zos/*` que o app usa, desenhados no navegador. Serve para ver as telas e
// a conversa inteira sem relógio; as medidas de texto e a velocidade só o aparelho mostra.
const $ = (id) => document.getElementById(id)
const css = (c) => `#${c.toString(16).padStart(6, '0')}`
const px = (v) => `${v}px`
const names = (...list) => Object.fromEntries(list.map((k) => [k, k]))

export const widget = names('TEXT', 'IMG', 'ARC', 'FILL_RECT', 'BUTTON')
export const prop = names('MORE', 'TEXT', 'VISIBLE')
export const align = names('CENTER_H', 'CENTER_V')
export const text_style = names('ELLIPSIS', 'WRAP')
export const MODAL_CONFIRM = 1

const SVG = 'http://www.w3.org/2000/svg'
const DRAW = {
  FILL_RECT(el, o) { Object.assign(el.style, { background: css(o.color), borderRadius: px(o.radius || 0), opacity: (o.alpha ?? 255) / 255 }) },
  TEXT(el, o) {
    el.className = `texto ${o.text_style === 'WRAP' ? '' : 'linha'}`
    el.replaceChildren(Object.assign(document.createElement('span'), { textContent: o.text }))
    Object.assign(el.style, { color: css(o.color), fontSize: px(o.text_size) })
  },
  IMG(el, o) {
    if (o.w) Object.assign(el.style, { background: o.src ? `url(/assets/gtr-mini/${o.src}) ${o.pos_x || 0}px ${o.pos_y || 0}px no-repeat` : '', opacity: (o.alpha ?? 255) / 255 })
    else if (o.src) el.src = `/assets/gtr-mini/${o.src}`
  },
  ARC(el, o) {
    const r = o.radius - o.line_width / 2, at = (deg) => [o.radius + r * Math.cos(deg * Math.PI / 180), o.radius + r * Math.sin(deg * Math.PI / 180)].join(' ')
    const path = document.createElementNS(SVG, 'path')
    path.setAttribute('d', `M ${at(o.start_angle)} A ${r} ${r} 0 ${o.end_angle - o.start_angle > 180 ? 1 : 0} 1 ${at(o.end_angle)}`)
    for (const [k, v] of Object.entries({ fill: 'none', stroke: css(o.color), 'stroke-width': o.line_width, 'stroke-linecap': 'round' })) path.setAttribute(k, v)
    el.replaceChildren(path)
    el.style.pointerEvents = 'none'
  },
  BUTTON(el, o) {
    const face = (down) => {
      if (o.normal_src) el.style.backgroundImage = `url(/assets/gtr-mini/${down ? o.press_src : o.normal_src})`
      else el.style.backgroundColor = css(down ? o.press_color : o.normal_color)
    }
    face(false)
    el.onpointerdown = () => face(true)
    el.onpointerup = el.onpointerleave = () => face(false)
    el.onclick = () => o.click_func()
    el.textContent = o.text || ''
    Object.assign(el.style, { color: css(o.color || 0), fontSize: px(o.text_size || 16), borderRadius: px(o.radius || 0) })
  },
}

export function createWidget(kind, first) {
  const el = kind === 'ARC' ? document.createElementNS(SVG, 'svg') : document.createElement(kind === 'BUTTON' ? 'button' : kind === 'IMG' && !first.w ? 'img' : 'div')
  let o = { ...first }
  const draw = () => {
    Object.assign(el.style, { left: px(o.x), top: px(o.y), width: o.w ? px(o.w) : '', height: o.h ? px(o.h) : '' })
    DRAW[kind](el, o)
  }
  draw()
  $('pagina').append(el)
  return {
    el,
    setProperty(key, value) {
      if (!(key in prop)) throw Error(`setProperty com uma chave que não existe: ${key}`)
      if (key === 'VISIBLE') { el.style.visibility = value ? '' : 'hidden'; return }
      o = { ...o, ...(key === 'TEXT' ? { text: value } : value) }
      draw()
    },
  }
}
export const deleteWidget = (w) => w.el.remove()

let quiet
export function showToast({ content }) {
  $('aviso').textContent = content
  window.TOASTS = [...(window.TOASTS || []), content]
  clearTimeout(quiet)
  quiet = setTimeout(() => { $('aviso').textContent = '' }, 2500)
}

export function createModal({ content, onClick }) {
  const box = $('pergunta')
  const key = (text, type) => Object.assign(document.createElement('button'), { textContent: text, onclick: () => onClick({ type }) })
  return { show(on) { box.hidden = !on; box.replaceChildren(content, document.createElement('br'), key('Não', 0), key('Sim', MODAL_CONFIRM)) } }
}
// o disco do relógio, para a caixa-preta da abertura
export const readFileSync = ({ path }) => localStorage.getItem(path) || undefined
export const writeFileSync = ({ path, data }) => localStorage.setItem(path, data)
export const setPageBrightTime = () => 0
export const setWakeUpRelaunch = () => {}

// --- as páginas: cada uma nasce no `push` e no `back`, e morre ao sair, como no aparelho
const stack = [], made = {}
let page
async function open(url) {
  page?.onDestroy?.()
  $('pagina').replaceChildren()
  $('pagina').scrollTop = 0
  if (!made[url]) {
    window.Page = (options) => { made[url] = options }
    await import(`/${url}.js`)
  }
  page = { ...made[url] }
  window.PAGE = page // para a bancada mexer
  page.onInit?.()
  page.build()
}
export const start = (url) => { stack.push(url); return open(url) }
export const push = ({ url }) => start(url)
export const back = () => { if (stack.length > 1) stack.pop(); return open(stack[stack.length - 1]) }
window.voltar = back

let app
window.App = (options) => { app = { _options: options }; options.onCreate?.() }
window.getApp = () => app

// --- o rádio: o que o ZML usa do `@zos/ble`, com o celular no iframe. No meio fica o app Zepp: ele responde ao aperto de
// mãos do relógio e tira (na volta, põe) os 16 bytes do endereço de cada pacote
const HEAD = 16, SHAKE = 1, DATA = 4, PORT = 777
const ears = []
let ready, address
export const phone = new Promise((r) => { ready = r })
const toWatch = (type, body) => {
  const out = new Uint8Array(HEAD + body.byteLength)
  out.set(address)
  out.set(new Uint8Array(body), HEAD)
  const head = new DataView(out.buffer)
  head.setUint16(2, type, true)
  head.setUint16(6, PORT, true)
  window.BYTES = (window.BYTES || 0) + out.length
  setTimeout(() => ears.forEach((fn) => fn(0, out.buffer, out.length)), 5)
}
window.phoneReady = () => ready()
window.fromPhone = (buf) => toWatch(DATA, buf)
const ble = {
  createConnect: (fn) => ears.push(fn), disConnect() {}, addListener() {}, removeListener() {}, connectStatus: () => true,
  send(buf) {
    address = new Uint8Array(buf.slice(0, HEAD))
    const type = new DataView(buf).getUint16(2, true), body = buf.slice(HEAD)
    if (type === SHAKE) toWatch(SHAKE, body)
    if (type === DATA) setTimeout(() => document.querySelector('iframe').contentWindow.fromWatch(body), 5)
    return true
  },
}
const log = { getLogger: () => log, log() {}, info() {}, debug() {}, warn() {}, error: (...a) => console.warn('[zml]', ...a) }
// o recado entre o app e a página, que o ZML usa e a documentação do `@zos/app` não lista
const posts = {}
const bus = {
  onMessage(key, fn) { (posts[key] ??= new Set()).add(fn) },
  offMessage(key, fn) { fn ? posts[key]?.delete(fn) : delete posts[key] },
  postMessage(key, value) { setTimeout(() => posts[key]?.forEach((fn) => fn(key, value))) },
}
window['__$$R$$__'] = () => ({
  ...bus,
  ...ble, log, px: (v) => v, getPackageInfo: () => ({ appId: 1000999 }), getDeviceInfo: () => ({ width: 416, height: 416 }), getText: (k) => k, push,
})
