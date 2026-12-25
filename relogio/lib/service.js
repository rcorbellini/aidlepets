// O lado do celular: guarda o token, fala com o aidlepets.com e responde ao relógio. `get` e `send` vêm de fora
// (`app-side/index.js`), para o teste trocar a rede.
import { requestOf } from './actions.js'
import { eventsList, foodsList, needsOf, placesList, stateOf } from './shape.js'

export const SITE = 'https://aidlepets.com'
const FRESH = 20000 // uma leitura vale por tanto tempo para as listas: abrir a comida logo depois do mapa não baixa tudo de novo

export class Service {
  constructor({ fetch, token, now = Date.now }) {
    Object.assign(this, { fetch, token, now, screen: null, at: 0 })
  }

  forget() { this.screen = null }

  async api(path, body) {
    const token = (this.token() || '').trim()
    if (!token) throw Object.assign(Error('Cole o seu token no app Zepp, nos ajustes do aidlepets.'), { code: 'token' })
    let res
    try {
      res = await this.fetch({
        url: SITE + path, method: body ? 'POST' : 'GET', headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
        ...(body ? { body: JSON.stringify(body) } : {}),
      })
    } catch (e) {
      throw Object.assign(Error('O celular não alcançou o aidlepets. Confira a internet dele.'), { code: 'rede' })
    }
    let data = res.body
    if (typeof data === 'string') try { data = JSON.parse(data) } catch (e) { data = null } // em alguns aparelhos o corpo chega em texto
    if (res.status === 401) throw Object.assign(Error('O token venceu ou foi revogado. Crie outro no Perfil do aidlepets.'), { code: 'token' })
    if (res.status >= 400 || !data) {
      const detail = data?.detail
      throw Object.assign(Error(typeof detail === 'string' ? detail : detail?.message || 'O aidlepets não respondeu. Tente de novo daqui a pouco.'), { code: 'jogo' })
    }
    return data
  }

  keep(screen) { this.screen = screen; this.at = this.now(); return screen }

  async read(fresh = false) {
    if (!fresh && this.screen && this.now() - this.at < FRESH) return this.screen
    return this.keep(await this.api('/api/pet'))
  }

  async pet() {
    const { pet } = await this.read()
    if (!pet) throw Object.assign(Error('A conta está sem bichinho ativo. Escolha um em aidlepets.com.'), { code: 'jogo' })
    return pet
  }

  async state({ have } = {}) {
    const screen = await this.read(true)
    const { pet } = screen
    const guarded = pet && pet.places.find((p) => p.key === pet.scene.place)?.defense
    const { defense } = guarded ? await this.api('/api/pet/defense') : {}
    return stateOf(screen, defense, have)
  }

  async places() { return { rows: placesList(await this.pet()) } }

  async foods() { const pet = await this.pet(); return { rows: foodsList(pet), needs: needsOf(pet) } }

  async events() {
    const [pet, agenda] = await Promise.all([this.pet(), this.api('/api/pet/eventos')])
    return { rows: eventsList(agenda, pet, this.now()) }
  }

  async act({ a, g }) {
    const request = requestOf(a, g)
    if (!request) throw Object.assign(Error('O relógio não conhece essa ação.'), { code: 'jogo' })
    const data = await this.api(...request)
    if (data.pet) this.keep(data)
    else this.forget() // a escala da Ruptura não devolve a tela: a próxima leitura busca
    return { text: data.result?.text || data.message || 'Feito.' }
  }

  // Todo pedido volta com `ok`: o erro vira a frase que a pessoa lê, nunca uma exceção pelo Bluetooth.
  async answer({ method, params }) {
    if (!['state', 'places', 'foods', 'events', 'act'].includes(method)) return { ok: false, code: 'jogo', text: 'O relógio não conhece esse pedido.' }
    try {
      return { ok: true, ...(await this[method](params || {})) }
    } catch (e) {
      return { ok: false, code: e.code || 'jogo', text: e.code ? e.message : 'Não entendi a resposta do jogo. Atualize o app do relógio.' }
    }
  }
}
