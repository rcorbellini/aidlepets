// O lado do celular lendo telas de verdade: `tests/test_pet_relogio.py` manda pela entrada as respostas do servidor e os
// pedidos do relógio, e lê o que cada um devolveu e o que saiu para a rede.
import { readFileSync } from 'node:fs'
import { Service, SITE } from '../lib/service.js'

const { screens, asks, now } = JSON.parse(readFileSync(0, 'utf8'))
const sent = []
const service = new Service({
  token: () => 'cl_teste',
  now: () => now * 1000,
  fetch: async ({ url, method, body }) => {
    const path = url.slice(SITE.length)
    sent.push([method, path, body ? JSON.parse(body) : null])
    return { status: 200, body: screens[path] }
  },
})
const answers = []
for (const ask of asks) answers.push(await service.answer(ask))
console.log(JSON.stringify({ answers, sent }))
