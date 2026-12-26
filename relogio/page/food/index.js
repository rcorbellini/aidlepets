import { createModal, MODAL_CONFIRM } from '@zos/interaction'
import { BasePage } from '@zeppos/zml/base/base-page'
import { pagePlugin } from '@zeppos/zml/2.0/module/messaging/plugin/page'
import { ask, CORAL, List, MOSS, say } from '../ui.js'

BasePage.use(pagePlugin)

Page(BasePage({
  build() {
    this.list = new List('Dar comida')
    this.load()
  },

  async load() {
    const got = await ask(this, 'foods')
    if (!this.gone) this.fill(got)
  },

  fill(got) {
    const { list } = this
    if (!got.ok) return list.note(got.text)
    const [food, , , health] = got.needs
    list.clear()
    list.text(`Comida ${food}% · Saúde ${health}%`, 40, 24, Math.min(food, health) < 30 ? CORAL : MOSS)
    list.gap(6)
    got.rows.forEach((row) => list.button(row.n === null ? row.label : `${row.label} × ${row.n}`, row.rare ? 'main' : 'paper', () => this.offer(row)))
    list.end()
  },

  offer(row) {
    if (this.busy) return
    if (!row.rare) return this.feed(row)
    // a rara também chama o chefão no covil: um toque sem querer sairia caro
    const modal = createModal({
      content: `${row.label} é rara. Dar mesmo assim?`, onClick: ({ type }) => { modal.show(false); if (type === MODAL_CONFIRM) this.feed(row) },
    })
    modal.show(true)
  },

  async feed(row) {
    this.busy = true
    const got = await ask(this, 'act', { a: 'comer', g: row.key })
    this.busy = false
    if (this.gone) return
    say(got.text)
    if (got.ok) this.load()
  },

  onDestroy() { this.gone = true },
}))
