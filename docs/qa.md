# Conferir antes de entregar

Os testes automáticos (`uv run -q pytest -q`, convenções em `tests/CLAUDE.md`) cobrem o servidor e o bichinho. O que
aparece na página se confere olhando, com as receitas abaixo. Nenhuma delas mexe no aidlepets de verdade.

Nos exemplos, `$SCRATCH` é uma pasta temporária, fora do projeto. Numa sessão do Claude Code, use o scratchpad
dela.

## Antes de cada commit

- [ ] Os testes do que mudou passaram aqui; a suíte inteira roda no PR.
- [ ] Mudou o `app.js`? A sintaxe confere
      (`node -e "new Function(require('fs').readFileSync('cardline/web/app.js','utf8'))"`) e a tela foi vista
      no navegador, no celular (390 px) e no computador, sem rolagem lateral.
- [ ] Refatorou o desenho dos sprites? Faça a comparação pixel a pixel.
- [ ] Mudou o esquema do banco? Tem teste de migração (e o backup vai antes de reiniciar o servidor de verdade).
- [ ] Mudou o que é guardado ou mostrado a outras pessoas? A política de privacidade acompanha.
- [ ] O README descreve a novidade (seção da tela e, se for o caso, a tabela da API).
- [ ] Mudou o bichinho (rota, corpo, ação do `/api/pet/act`, número do boletim, regra que um programa precisa saber)? O
      contrato das automações acompanha: texto revisado em `cardline/petopenapi.py` e
      `scripts/openapi_bichinho.py` rodado (`docs/operacao.md`, passo 2).
- [ ] Mudou uma regra do bichinho? O manual do jogador acompanha: `scripts/manual_bichinho.py --conferir`, a seção
      revisada em `cardline/petmanual.py` e o `docs/manual-bichinho.md` gerado de novo.
- [ ] O campo "Para o changelog" do PR diz o que quem joga vai notar (ou `nada`).
- [ ] Nada de `data/` no `git status`.

## Servidor de teste

`scripts/qa_server.py` cria um aidlepets numa pasta à parte:

- duas contas: o administrador `@dono` e a conta comum `@amiga`, que tem uma abertura pronta (como as que vieram na
  cópia do banco do cardline), de onde um bichinho pode nascer;
- os sets do banco de verdade, aberto só para leitura, e as cartas dos sets pedidos em `--cartas`.

```bash
uv run python scripts/qa_server.py "$SCRATCH/qa" --cartas 10,pkm-sv03.5 > "$SCRATCH/qa.log" 2>&1 &
sleep 6; curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/
# para parar (o $! é o PID do uv, não o do python):
kill $(ss -ltnp | grep 8765 | grep -o 'pid=[0-9]*' | cut -d= -f2)
```

- Mudou o código do servidor? Pare o servidor de teste e suba de novo. A página (`app.js`, `app.css`, `index.html`)
  é lida do disco a cada pedido.
- Para começar do zero, apague a pasta.

## Playwright

```python
import asyncio, json, sys
from playwright.async_api import async_playwright

Q = sys.argv[1]  # a pasta do servidor de teste
T = json.load(open(f"{Q}/tokens.json"))
URL = "http://127.0.0.1:8765"


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome", headless=True)  # o Chrome do sistema
        for name, vp in (("celular", {"width": 390, "height": 860}), ("pc", {"width": 1100, "height": 900})):
            c = await b.new_context(viewport=vp)
            await c.add_cookies([{"name": "cardline_sessao", "value": T["boss"], "url": URL}])
            p = await c.new_page()
            p.on("dialog", lambda d: asyncio.ensure_future(d.accept()))  # confirm() e alert()
            await p.goto(URL + "/#/inicio/bichinho"); await p.wait_for_timeout(1500)
            print(name, "rola de lado:", await p.evaluate("document.documentElement.scrollWidth > innerWidth"))
            await p.screenshot(path=f"{Q}/bichinho-{name}.png")
            await c.close()
        await b.close()

asyncio.run(main())
```

Rode com `uv run -q --with playwright python script.py "$SCRATCH/qa"` e olhe as imagens (a ferramenta de leitura
de arquivos mostra PNG).

Para o caso comum (uma tela em 390, 320 e 1200 px, nos temas escuro e claro, com o aviso de rolagem lateral), use
o pronto:

```bash
uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/qa" "#/inicio/bichinho" --nome bichinho
uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/qa" "#/inicio/bichinho" \
    --clicar ".infobtn" --nome info   # depois de um clique
```

`--tabelas` abre os "Ver tabela", `--inteira` captura a página toda e `--conta friend` usa a conta comum (para o
perfil de outra pessoa, a rota é `/@dono#/inicio/bichinho`).

Para ver os monstrinhos atacando sem esperar uma leva, use `scripts/qa_briga.py`. Ele monta a briga na página de verdade e salva os
quadros lado a lado (`.png`) ou andando (`.gif`):

```bash
uv run -q --with playwright python scripts/qa_briga.py "$SCRATCH/qa" bosque bosque.gosma,bosque.morcego:brasa:gigante --saida briga.gif
```

Para ver um chefão batendo sem esperar a hora dele, use `scripts/qa_chefao.py`. O golpe ou o momento é o que você escolher, na página de
verdade, com os números inventados e só na memória da página:

```bash
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" vulcao --momento --segundos 4 --saida folego.gif
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" cidadela --tipo rainha --cabecas kraken,ent,grifo --fase 3
```

Para ver um bichinho, use `scripts/qa_bichinho.py`: a folha por espécie, idade e ação, com a ficha que você quiser, ou ele andando
(`.gif`). O defeito de junta não aparece parado:

```bash
uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" folha.png --especies ave --resumo --acoes walk,attack,eat
uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" taku.gif --especies bolota-raio --acoes idle,walk,attack
```

A cena engole o erro de um quadro e só o escreve no console, então uma animação quebrada parece uma animação parada. Mexeu num
cuidado, num treino, numa atividade ou num encontro? Rode a varredura. Ela toca todos na página de verdade e diz qual deu erro:

```bash
uv run -q --with playwright python scripts/qa_vida.py "$SCRATCH/qa"
uv run -q --with playwright python scripts/qa_vida.py "$SCRATCH/qa" danca.gif --so par:danca --especies golem-mare,inseto-raio
```

O item pintado só fica nítido no tamanho do desenho ou no dobro. Mexeu num item ou no CSS de uma tela que mostra itens? Rode a varredura. Ela
abre o baú, a Feira, a chocadeira, o Covil e as outras nas três larguras, e aponta o esticado, o que não chegou, o que vaza da tela e o erro:

```bash
uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa"
uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa" --so bau,feira --larguras 320 --calmo
```

A magia se confere no tempo, num lugar de verdade, com cada segundo elemento. A folha põe um poder por linha e os instantes nas colunas:

```bash
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --poder todos --saida poderes.png
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" abismo --combo todos --noite --saida combos.gif
```

Também: `--golpe`, `--habilidade`, `--arma`, `--marca`, `--tamanho` (1 na defesa, 0,85 no chefão, 0,65 na Arena) e `--calmo`. Os ícones dos talentos estão em
`scripts/bichinho_vitrine.py --parte talentos`.

## Conferir com dados reais (cópia local)

O servidor de teste tem pouco dado, e certos problemas só aparecem com muito: a praça cheia, o chat longo, nomes
longos. `scripts/qa_copia.py` sobe na porta 8766 uma cópia do banco de verdade (copiado pela API de
backup, com o original só para leitura), desarmada: as publicações programadas são apagadas, a fila vira "falhou" e
não há tokens das redes nem chave do push.

```bash
uv run python scripts/qa_copia.py "$SCRATCH/copia" > "$SCRATCH/copia.log" 2>&1 &
uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/copia" "#/inicio/bichinho" --inteira
kill $(ss -ltnp | grep 8766 | grep -o 'pid=[0-9]*' | cut -d= -f2); rm -rf "$SCRATCH/copia"
```

A cópia tem dados pessoais de todas as contas: só para olhar, nunca em testes nem textos, e a pasta é apagada no
fim. Ela não tem as fotos de perfil, então os avatares ficam vazios.

- Para mudar um `<input type="color">`: `p.evaluate` com `el.value = '#ffffff'` e
  `el.dispatchEvent(new Event('input', {bubbles: true}))`.
- Para achar o elemento que alarga a tela: percorra os elementos e compare o `getBoundingClientRect().right` de
  cada um com a largura do diálogo ou da janela. O culpado costuma ser um `input` numa linha flex, ou um item de
  grid sem `min-width: 0`.

## Comparação pixel a pixel (refatorar o desenho sem mudar o resultado)

Desenhe os mesmos sprites com o código novo e com o antigo (`git stash`) e compare:

```bash
uv run python desenha.py novo.npz            # salva quadros: np.savez_compressed(saida, *quadros)
git stash -q && uv run python desenha.py antigo.npz; git stash pop -q
uv run python -c "
import numpy as np
a, b = np.load('novo.npz'), np.load('antigo.npz')
print([np.array_equal(a[k], b[k]) for k in a.files])"
```

No `desenha.py`, desenhe pelo `petart` os corpos, as formas e as poses que a mudança toca, com uma semente fixa.

## Conferir o site de verdade

Depois de publicar, confira as rotas novas no servidor de verdade com uma sessão temporária. A receita está em
`docs/operacao.md`. Apague a sessão no fim, sempre num `finally`.
