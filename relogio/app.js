import { BaseApp } from '@zeppos/zml/base/base-app'
import { appPlugin } from '@zeppos/zml/2.0/module/messaging/plugin/app'

// O GTR Mini para no API_LEVEL 2.0, e as entradas prontas do ZML pedem o 3.0: aqui entra só a conversa com o celular.
BaseApp.use(appPlugin)

App(BaseApp({
  // o que passa de uma página para a outra: a última leitura do bichinho, para a tela abrir desenhada antes da rede
  globalData: { state: null, sprite: null },
}))
