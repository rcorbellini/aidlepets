// A caixa-preta da abertura. Um erro do sistema reinicia o relógio inteiro e não deixa recado: por isso cada etapa é gravada
// antes de começar. Se a última gravada não terminou, foi nela que ele caiu: a próxima abertura pula essa etapa e diz qual foi.
const TRY = 1 // mudou o que uma etapa faz? Suba: o que foi pulado ganha outra chance
export const OPEN = 'aberto' // passou por tudo, e a página continua no ar

export class Trail {
  // `disk`: { read() → texto, write(texto) }
  constructor(disk) {
    this.disk = disk
    let old = {}
    try { old = JSON.parse(disk.read()) || {} } catch (e) { /* a primeira vez não tem arquivo */ }
    if (old.try !== TRY) old = {}
    this.fell = old.at || '' // onde a abertura anterior parou
    this.skip = old.skip || []
    this.ok = this.fell ? [] : old.ok || [] // depois de uma queda, todas voltam a ir uma de cada vez
    if (this.fell && this.fell !== OPEN) this.skip = [...this.skip, this.fell]
    this.at = OPEN
    this.save()
  }

  save() {
    try { this.disk.write(JSON.stringify({ try: TRY, at: this.at, skip: this.skip, ok: this.ok })) } catch (e) { /* sem disco, só não há recado */ }
  }

  known(name) { return this.ok.includes(name) }

  // vai começar `name`: falso quando ela já derrubou o relógio
  enter(name) {
    if (this.skip.includes(name)) return false
    if (this.known(name) || this.at === name) return true
    this.settle(name)
    return true
  }

  // a etapa que só aparece no meio do jogo (a luta) espera a abertura acabar, para a culpa não cair na etapa errada
  later(name) { return this.known(name) || this.at === name || (this.at === OPEN && this.enter(name)) }

  settle(next = OPEN) {
    if (this.at === next) return
    if (this.at && this.at !== OPEN) this.ok.push(this.at)
    this.at = next
    this.save()
  }

  forgive(name) { this.skip = this.skip.filter((n) => n !== name); this.save() }

  // saiu por vontade própria: não caiu
  close() { this.at = ''; this.save() }
}
