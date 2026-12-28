# O aidlepets no pulso

O app do **Amazfit GTR Mini** (Zepp OS 2.0): o seu bichinho no mapa, no pulso.

- **Mapa:** o pedaço do lugar em que ele está, com ele no meio. Na defesa e na luta de chefão, ele anda por onde está lutando de
  verdade. Em volta, a comida, a alegria, a energia e a saúde; em cima, o lugar e o nível da defesa.
- **Chefão:** o do evento, o do covil, o da Ruptura, a Rainha e os três da Reunião aparecem na luta, onde estão de verdade: andam,
  golpeiam, somem no escuro e caem. A placa de cima vira a vida e o nome dele.
- **Golpes:** o de cada chefão, como na página (as garras, o fogo, a tinta, a lama, a língua, as raízes, o gelo, o ferrão, o raio, a
  onda no chão), e os do seu bichinho, no elemento dele: o tiro, o crítico, o que erra, o poder e o combo. Na Gosmatriz, também as
  crias.
- **Comer:** a ração e o que tem na mochila. A comida rara (em âmbar) pergunta antes, porque ela também chama chefão.
- **Lugares:** toque e ele vai. Os que têm chefão agora vêm primeiro; os fechados mostram o nível.
- **Eventos:** ir ao chefão de agora e escalar (ou tirar da escala) na Reunião dos Filhos, na Noite da Arena, na Hora dos Chefes e
  na Grande Ruptura. No Natal, o presente.

## Instalar

1. No app Zepp do celular, Perfil → Configurações → Sobre, e toque **sete vezes** no ícone do Zepp: o modo de desenvolvedor aparece.
2. Crie uma conta grátis em [console.zepp.com](https://console.zepp.com) e, no computador, dentro desta pasta:

   ```sh
   npm install
   npx @zeppos/zeus-cli@1.10.3 login
   npm run preview      # escolha gtr-mini: sai um QR
   ```

3. No app Zepp, Perfil → o seu relógio → no fim da página, **Modo de desenvolvedor** → ler o QR. São uns 6 MB pelo Bluetooth.
4. Em aidlepets.com, **Perfil → Tokens de acesso**, crie um token com o escopo **Bichinho** e cole nos ajustes do aidlepets dentro
   do app Zepp. Ele fica no celular e só vai para o aidlepets.com; o relógio nunca o recebe.

## Como funciona

```
relógio (page/)  ⇄ Bluetooth ⇄  celular (app-side/)  ⇄  aidlepets.com (/api/pet…)
```

A tela do jogo tem uns 160 KB; o celular lê e manda ao relógio só o que ele mostra: uns 2 KB, e de 4 a 9 KB por rodada na luta de chefão (`lib/shape.js`). O servidor não mudou:
o relógio é mais um programa que joga pelo token. Sem o celular por perto, ele mostra a última leitura.

| Pasta | O que tem |
|---|---|
| `page/` | as quatro telas e as peças que elas dividem (`ui.js`) |
| `app-side/`, `setting/` | o que roda no app Zepp: a conversa com o jogo e a página do token |
| `lib/` | as contas, sem nada do Zepp OS, para rodar nos testes |
| `assets/`, `lib/maps.js`, `lib/fx.js` | a arte, tirada da página do jogo por `scripts/relogio_arte.py` e, os golpes, por `scripts/relogio_golpes.py`. **Não edite à mão** |
| `test/` | os testes de `lib/` e a bancada que mostra as telas no navegador (`test/tela/`) |
| `ferramentas/` | o ajuste da ZML antes de cada `build` e `preview`: sem ele o compilador do relógio para em `invalid property name` |

**Lugar, chefão ou espécie nova, ou desenho mudado:** rode `scripts/relogio_arte.py` (o cabeçalho diz como). **Golpe
novo ou redesenhado:** `scripts/relogio_golpes.py`; os tempos dele ficam em `lib/strikes.js`.
`tests/test_pet_relogio.py` reclama quando falta algum ou quando o cenário da página mudou e o mapa daqui não. **Tela mexida:** `scripts/relogio_tela.py` fotografa todas num servidor de teste.

```sh
npm test                                        # as contas
uv run -q pytest -q tests/test_pet_relogio.py   # o servidor de verdade lido pelo código do celular
npm run build                                   # o pacote, em dist/
```

## Limites

- Não aparecem os monstros das levas, os outros bichinhos nem o que um golpe deixa nele (preso, cego, lento, engolido, caído). As
  habilidades da build (o Meteoro e as outras) também não.
- Com o chefão longe, ele sai do quadro: a tela segue o bichinho.
- A roupa e os itens não aparecem no corpo do bichinho. Ele tem a cor e o jeito da espécie e da idade: o tom só dele, a forma e as marcas ficam na página.
- A arte nova só chega ao relógio quando o app é instalado de novo.
- **O relógio reiniciou ao abrir?** Abra de novo: a caixa-preta (`lib/trail.js`) pula a etapa em que ele caiu e diz qual foi, na placa de baixo.
- O `appId` do `app.json` é de teste. Para publicar na loja da Zepp, troque pelo que o console der.
