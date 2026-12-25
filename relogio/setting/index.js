// A página do aidlepets no app Zepp: o único lugar onde se digita. O token fica no celular e nunca vai para o relógio.
const P = { fontSize: '15px', lineHeight: '22px', color: '#14272c', display: 'block', marginBottom: '10px' }

AppSettingsPage({
  build({ settingsStorage }) {
    const token = (settingsStorage.getItem('token') || '').trim()
    const card = (children) => View({ style: { background: '#fffaf0', border: '2px solid #0c1f27', borderRadius: '10px', padding: '16px', margin: '16px' } }, children)
    if (token) {
      return card([
        Text({ bold: true, style: P }, 'Tudo pronto'),
        Text({ style: P }, `O relógio joga com o token que termina em ${token.slice(-4)}.`),
        Button({ label: 'Trocar o token', style: { background: '#ffb23e', color: '#0c1f27' }, onClick: () => settingsStorage.removeItem('token') }),
      ])
    }
    return card([
      Text({ bold: true, style: P }, 'Ligar o seu bichinho'),
      Text({ style: P }, '1. Em aidlepets.com, abra Perfil → Tokens de acesso e crie um com o escopo Bichinho.'),
      Text({ style: P }, '2. Copie o token e cole aqui. Ele fica só neste celular.'),
      TextInput({ label: 'Colar o token', placeholder: 'cl_…', settingsKey: 'token', labelStyle: { color: '#8f5600', fontSize: '16px', padding: '10px 0' } }),
    ])
  },
})
