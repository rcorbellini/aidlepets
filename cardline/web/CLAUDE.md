# A página (index.html, app.js, app.css)

Uma página só, sem build e sem framework: o servidor entrega os arquivos como estão. Mudou o `app.js`, confira a
sintaxe (`node -e "new Function(require('fs').readFileSync('cardline/web/app.js','utf8'))"`) e abra no navegador.
Os testes não rodam o JavaScript da página.

## Estrutura do app.js

- O estado fica todo em `S`:
  - `S.meta` vem de `/api/meta` (o site e os jogos de cartas de onde os bichinhos nascem);
  - `S.me` vem de `/api/auth/me`;
  - `S.pet` é o bichinho, de `GET /api/pet`.
- `S.viewAs` é o perfil de outra pessoa (só ver). Nesse caso `RO()` é verdadeiro, a página esconde as ações
  (`[data-write]`) e o `api()` manda o cabeçalho `X-Cardline-Owner`.
- `PROFILE` é o `@nome` do endereço: vem do `data-profile` que o servidor põe no `<body>` ou, na falta dele, do
  caminho.
- **O endereço:** quem entrou vive no próprio endereço, `/@nome#/rota`. A raiz redireciona para ele, no servidor e
  na página. O próprio perfil é a página completa; o de outra pessoa é só leitura.
- **A marca do topo** é o símbolo (`brand/simbolo.svg`) e o nome do tema que está na tela (`renderBrand()`).
- **A entrada** (`#login`) é a landing: `landing.css` e `landing.js` (`docs/design.md`, "A página de entrada"). O aviso de
  página inteira (perfil privado, conta excluída) é o `#notice`.
- **As rotas ficam no hash**, e `currentView()` decide a tela. Só há duas, e qualquer outra rota volta para a primeira:
  - `#/inicio/bichinho` (a view `resumo`): o bichinho (`loadPet` e `renderPet`; a cena é um canvas, `petDraw`, com o
    cenário de cada lugar em `PET_SCENES`, a animação de cada cuidado em `PET_FX`, o desenho de cada comida em
    `PET_FOODS`, o do equipamento em `PET_GEAR_ART` (o baú é o `petChest`), a defesa dos lugares em `petDefenseDraw` (a
    rodada vem de `loadDefense`, e os monstrinhos são `PET_MON`) e a vida à toa em `petStep` (as atividades em
    `PET_ACTS`, os encontros em `PET_PAIRS`, pelos `habits` de cada bichinho); os mini jogos do treino são `PET_GAMES`,
    no diálogo `petGame`; `?luta=ID` abre a reprise de uma luta). No perfil de outra pessoa, é o bichinho dela. Os
    cuidados do bichinho (`pet/…`) são sempre de quem entrou (`OWN`); o `GET /api/pet` leva o dono, para mostrar o
    bichinho do perfil;
  - `#/admin/chefoes` (a view `chefoes`, só o administrador): chamar e agendar os chefões, as sessões e a pausa dos bots
    de teste.
- **O endereço acompanha a navegação:** `syncUrl()` escreve o estado do bichinho (a aba, o rancho) com
  `history.replaceState`, e `applyUrl()`, no começo de `route()`, lê os parâmetros.
- **Polling:** `refresh()` busca os avisos e o bichinho a cada 8 s, e `renderAll()` redesenha.
- O arquivo é dividido em seções `// ---- assunto ----`: a formatação, os menus, o tema, a conta, o bichinho e, no fim,
  os chefões do painel, as rotas e a carga.

## Ajudantes que você deve usar

- `$('#id')` é o `querySelector`.
- `esc(texto)` escapa HTML. **Sempre** escape o que vem do banco ou de quem usa antes de pôr num template.
- `patch(el, html)` só reescreve o elemento quando o HTML mudou. Isso não reinicia vídeo, foco nem `<details>`
  aberto, e é o que deixa o polling invisível.
- `api(caminho, opts)` faz o `fetch`. As rotas de `OWN` (a conta, os avisos, os tokens e o bichinho) nunca levam o
  `X-Cardline-Owner`: são sempre de quem entrou, mesmo vendo o perfil de outra pessoa. Ele lança `Error` com a mensagem do servidor (`e.message`, e `e.detail`
  quando ela vem como objeto); com 401, mostra a entrada.
- `json(corpo, 'PATCH')` monta as opções do `fetch` para mandar JSON.
- `nint(n)` formata uma contagem, `nbig(n)` um número grande em poucas letras e `nf` um número com duas casas.
- `store.get/set` guarda no `localStorage` só conveniências da página (o tema, as explicações fechadas). O que precisa
  valer em outro aparelho vai para o servidor.
- **Diálogos:**
  - o conteúdo vai em `$('#dlgbody').innerHTML`;
  - a classe se escolhe com `$('#dlg').className = 'dlg narrow'`;
  - abre com `showModal()`, mas só se `!$('#dlg').open`;
  - qualquer `[data-close]` fecha.

## CSS e layout

As regras do visual (hierarquia dos botões, campos, listas, detalhes, gráficos, tabelas, imagens) e as armadilhas que
já quebraram o layout estão em `docs/design.md`. Leia antes de mexer, e atualize quando criar um padrão novo.

- **Estilo vidro (teste):** `glass.css`, carregado depois do `app.css`, refaz os tokens e as superfícies em vidro
  translúcido sobre um fundo vivo nas cores da marca: o `#bgfx` do `index.html` tem oito
  vaga-lumes em pixel que sobem e descem devagar (CSS puro, parado com o "reduzir movimento"; a paralaxe
  com a rolagem e o mouse saiu porque falhava). Os botões são lentes de vidro claro (`--lens`, `--lens-rim`,
  `--lens-glow` e o reflexo no `::before`); o de destaque ganha só um véu e o texto na cor do destaque (`--tint`).
  Nada colorido fica atrás de uma superfície de vidro, porque o desfoque espalha a cor: ao deslizar a carta, os botões
  Editar e Remover são lentes que surgem com o arraste (`--swl`/`--swr`, postos pelo `setSwipe`).
  Nos seletores (`.seg`), nas abas e no menu de baixo, a opção marcada fica numa lente só (`.glider`, do `glide()`), que
  escorre de uma opção para a outra seguindo o `aria-pressed`/`aria-current`: grupo novo com esses atributos já ganha o
  efeito, sem código.
  **Hierarquia (como o Liquid Glass da Apple):** a cor do destaque vai só na ação principal da tela (`.btn`; uma, no
  máximo duas por tela). A secundária é `.btn.ghost` (lente clara) e a terciária é `.linkbtn` (texto). Botão que se
  repete em cada linha ou cartão é sempre `ghost`. Opção marcada (seletor, chip, filtro aberto) é uma lente mais cheia,
  sem cor. Os campos (`input`, `select`) não são lentes: são um poço raso no vidro, sem desfoque próprio.
  Para voltar ao estilo de antes, tire o `<link>` do `index.html`. Superfície nova usa os tokens e já entra no vidro.

- As cores são tokens em `:root` (`--bg`, `--panel`, `--text`, `--muted`, `--accent`, `--up`, `--down`...),
  redefinidos para o tema escuro em dois lugares: `@media (prefers-color-scheme: dark)` e
  `:root[data-theme="dark"]`. Use os tokens, nunca cor solta (a exceção é o desenho do bichinho e do cenário, que é
  conteúdo).
- `[hidden]` tem `display: none !important`, então ganha das regras com `display: flex`/`grid`.
- **Celular primeiro:** confira em 390 px de largura, sem rolagem lateral
  (`document.documentElement.scrollWidth > innerWidth` tem de dar `false`).
  - Item de flex ou de grid com texto longo precisa de `min-width: 0`.
  - Um `input` dentro de linha flex precisa de `width: 0; flex: 1`, senão o tamanho mínimo dele alarga o diálogo.
- **Detalhes:** chave e valor com `kv(rótulo, valor)` dentro de `<dl class="kv">`, e o título do
  grupo com `kvHead(título, ação)` (a ação do grupo fica à direita do título).
- Botão de ação destrutiva usa `.btn.danger`; link com cara de texto usa `.linkbtn`; chave liga/desliga é
  `<input type="checkbox" role="switch" class="switch">` dentro de `.switchrow`.

## Textos

- Tudo em PT-BR, curto e dizendo o que acontece ("O carinho de hoje já foi: volta amanhã.").
- Nunca mostre e-mail de outra pessoa nem em perfil de outra pessoa. Use `userName(u)` e o `@nome`.
- `privacidade.html` é pública. Não a transforme em parte do app.
