import { createModal, MODAL_CONFIRM } from '@zos/interaction'
import { back } from '@zos/router'
import { BasePage } from '@zeppos/zml/base/base-page'
import { pagePlugin } from '@zeppos/zml/2.0/module/messaging/plugin/page'
import { ask, FILL, List, MOSS, MUTED, PAPER, say } from '../ui.js'

BasePage.use(pagePlugin)

Page(BasePage({
  build() {
    this.list = new List('Eventos')
    this.load()
  },

  async load() {
    const got = await ask(this, 'events')
    if (!this.gone) this.fill(got)
  },

  fill(got) {
    const { list } = this
    if (!got.ok) return list.note(got.text)
    if (!got.rows.length) return list.note('Nada marcado para os próximos dias.')
    list.clear()
    for (const row of got.rows) {
      list.text(row.title, 36, 28, row.live ? FILL : PAPER)
      list.text(`${row.place} · ${row.time}${row.hp === null ? '' : ` · ${row.hp}%`}`, 32, 21, MUTED)
      if (row.note || row.on) list.text(row.note || 'Escalado', 32, 22, MOSS)
      if (row.act) { list.gap(6); list.button(row.act.label, row.on ? 'off' : 'main', () => this.join(row.act)) }
      list.gap(18)
    }
    list.end()
  },

  join(act) {
    if (this.busy) return
    if (!act.ask) return this.send(act)
    const modal = createModal({ content: act.ask, onClick: ({ type }) => { modal.show(false); if (type === MODAL_CONFIRM) this.send(act) } })
    modal.show(true)
  },

  async send(act) {
    this.busy = true
    const got = await ask(this, 'act', { a: act.a, g: act.g })
    this.busy = false
    if (this.gone) return
    say(got.text)
    if (!got.ok) return
    if (act.a === 'ir') back() // foi lutar: a tela que interessa é a do mapa
    else this.load()
  },

  onDestroy() { this.gone = true },
}))
