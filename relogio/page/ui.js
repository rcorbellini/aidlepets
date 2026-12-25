// As peças que as telas dividem. O visual é o do jogo, o caderno de campo: papel creme, contorno petróleo e âmbar só no que
// é a ação da vez. O fundo é preto porque a tela é AMOLED.
import { align, createWidget, deleteWidget, text_style, widget } from '@zos/ui'
import { showToast } from '@zos/interaction'

export const INK = 0x0c1f27, PAPER = 0xfffaf0, SHADE = 0xecdcb6, FILL = 0xffb23e, FILL_LOW = 0xd98a12, CORAL = 0xff7a59, MOSS = 0x8fbf4d,
  NIGHT = 0x12303a, MUTED = 0x9db8b6, TEXT = 0xeef4e6
const W = 416, SIDE = 48 // a margem em que uma linha cabe na tela redonda

export const shared = () => getApp()._options.globalData

export function label(text, x, y, w, h, size, color, extra = {}) {
  return createWidget(widget.TEXT, {
    x, y, w, h, text, color, text_size: size, align_h: align.CENTER_H, align_v: align.CENTER_V, text_style: text_style.ELLIPSIS, ...extra,
  })
}

export const say = (text) => showToast({ content: text })

// Um pedido ao celular. Volta sempre um objeto com `ok`; sem resposta, a frase diz o que conferir.
export function ask(page, method, params) {
  if (method === 'act') shared().stale = true
  return page.request({ method, params }, { timeout: 20000 })
    .catch(() => ({ ok: false, code: 'celular', text: 'Sem resposta do celular. Deixe o app Zepp aberto e perto.' }))
}

// Uma tela de lista: o título, as linhas e a rolagem da própria página. `fill` monta as linhas a partir de `y`.
export class List {
  constructor(title) {
    this.items = []
    label(title, SIDE, 34, W - 2 * SIDE, 44, 30, PAPER)
    this.note('Carregando…')
  }

  clear() { this.items.splice(0).forEach((item) => deleteWidget(item)); this.y = 92 }

  add(item, height) { this.items.push(item); this.y += height }

  note(text) {
    this.clear()
    this.add(label(text, SIDE, 130, W - 2 * SIDE, 160, 26, TEXT, { text_style: text_style.WRAP }), 160)
  }

  button(text, tone, click) {
    const [normal_color, press_color, color] = { main: [FILL, FILL_LOW, INK], paper: [PAPER, SHADE, INK], off: [NIGHT, NIGHT, MUTED] }[tone]
    this.add(createWidget(widget.BUTTON, {
      x: SIDE, y: this.y, w: W - 2 * SIDE, h: 68, radius: 18, text, text_size: 26, color, normal_color, press_color, click_func: click,
    }), 80)
  }

  text(text, height, size, color) { this.add(label(text, 32, this.y, W - 64, height, size, color), height) }

  gap(height) { this.y += height }

  // a tela é redonda: sem esta sobra, a última linha ficaria presa na curva de baixo
  end() { this.add(createWidget(widget.FILL_RECT, { x: SIDE, y: this.y, w: 1, h: 70, color: 0 }), 70) }
}
