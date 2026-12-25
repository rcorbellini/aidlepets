import { back } from '@zos/router'
import { BasePage } from '@zeppos/zml/base/base-page'
import { pagePlugin } from '@zeppos/zml/2.0/module/messaging/plugin/page'
import { ask, List, say } from '../ui.js'

BasePage.use(pagePlugin)

Page(BasePage({
  build() {
    this.list = new List('Ir para onde?')
    ask(this, 'places').then((got) => { if (!this.gone) this.fill(got) })
  },

  fill(got) {
    const { list } = this
    if (!got.ok) return list.note(got.text)
    list.clear()
    for (const row of got.rows) {
      if (row.here) list.button(`${row.label} · aqui`, 'off', () => say('Ele já está aqui'))
      else if (row.min) list.button(`${row.label} · nível ${row.min}`, 'off', () => say(`Abre no nível ${row.min}`))
      else list.button(row.event ? `${row.label} · chefão` : row.label, row.event ? 'main' : 'paper', () => this.go(row))
    }
    list.end()
  },

  async go(row) {
    if (this.busy) return // dois toques seguidos não mandam duas viagens
    this.busy = true
    say(`Indo: ${row.label}…`)
    const got = await ask(this, 'act', { a: 'ir', g: row.key })
    this.busy = false
    if (this.gone) return
    say(got.text)
    if (got.ok) back()
  },

  onDestroy() { this.gone = true },
}))
