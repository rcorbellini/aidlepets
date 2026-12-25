import { BaseSideService } from '@zeppos/zml/base/base-side'
import { messagingPlugin } from '@zeppos/zml/2.0/module/messaging/plugin/side'
import { Service } from '../lib/service.js'

BaseSideService.use(messagingPlugin)

const service = new Service({ fetch: (o) => fetch(o), token: () => settings.settingsStorage.getItem('token') })

AppSideService(BaseSideService({
  onInit() {
    settings.settingsStorage.addListener('change', () => service.forget()) // outro token pode ser outra conta
  },
  onRequest(req, res) {
    service.answer(req).then((data) => res(null, data))
  },
}))
