// O que o relógio pode pedir, e a rota de cada pedido. Lista fechada: o que não está aqui não sai do celular.
const ACT = ['ir', 'comer', 'escalar', 'desescalar', 'rota_hora', 'sem_rota_hora', 'estilo']

export function requestOf(a, g) {
  if (ACT.includes(a)) return ['/api/pet/act', { action: a, arg: g || null }]
  if (a === 'reuniao') return ['/api/pet/reuniao/escalar', { on: g === 'on' }]
  if (a === 'ruptura') return ['/api/pet/ruptura/escalar', { order: g ? g.split(',') : [] }]
  return null
}
