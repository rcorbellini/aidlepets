// A ZML tem uma classe com um campo chamado `set` (`set=new Set`), e o compilador do relógio (o qjsc, um QuickJS de 2020) lê isso
// como o começo de um setter: "SyntaxError: invalid property name". O `zeus preview` para aí. Aqui o campo troca de nome, antes de
// cada `build` e `preview`. Pode rodar quantas vezes for.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const CLASS = /class\{set=(?:\/\*.*?\*\/ ?)?new Set;add\(e\)\{.*?this\.set\.clear\(\)\}\}/g

export const renamed = (code) => code.replace(CLASS, (found) => found.replace('{set=', '{fns=').replaceAll('this.set', 'this.fns'))

export function patch(dir) {
  const files = readdirSync(dir, { recursive: true }).filter((f) => f.endsWith('.js')).map((f) => join(dir, f))
  for (const file of files) {
    const code = readFileSync(file, 'utf8'), fixed = renamed(code)
    // versão nova da ZML, com a classe escrita de outro jeito: melhor parar aqui, com o motivo, do que no erro mudo do qjsc
    if (/[{;]set=/.test(fixed)) throw Error(`${file} ainda tem um campo "set", que o relógio não compila. Ajuste o ferramentas/zml.js.`)
    if (fixed !== code) writeFileSync(file, fixed)
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) patch(fileURLToPath(new URL('../node_modules/@zeppos/zml/dist', import.meta.url)))
