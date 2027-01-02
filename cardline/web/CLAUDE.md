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
  página inteira (perfil inexistente, conta excluída) é o `#notice`.
- **As rotas ficam no hash**, e `currentView()` decide a tela. Só há duas, e qualquer outra rota volta para a primeira:
  - `#/inicio/bichinho` (a view `resumo`): o bichinho (`loadPet` e `renderPet`; a cena é um canvas, `petDraw`, com a
    pintura de cada lugar em `petscenery.js`, a animação de cada cuidado em `PET_FX`, o desenho de cada item em
    `petitems.js` (o baú é o `petChest`), a defesa dos lugares em `petDefenseDraw` (a
    rodada vem de `loadDefense`, e os monstrinhos estão em `petmonsters.js`) e a vida à toa em `petStep` (as atividades em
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
- **Os cenários pintados moram em arquivos próprios** (`docs/cenas-modulares.md`): `petscenery.js` (os 17 lugares), `petsquare.js` (as
  interações da Praça), `petmap.js` (o mapa), `petstalls.js` (as bancas da Feira e a obra), `petrooms.js` (as salas da expedição) e
  `petnatal.js` (a neve). Os monstrinhos das fases, com o andar e o ataque de cada um, ficam no `petmonsters.js`
  (`docs/monstrinhos-producao.md`).
- **Os bichinhos pintados** (`docs/pets-producao.md`): `petrig.js` monta e desenha (é por ele que se pergunta onde estão a boca, os olhos e a
  largura do corpo), `petbones.js` dobra a pele nos ossos, `petmoves.js` tem as ações, `petfaces.js` o rosto, `petrares.js` as formas raras e
  `petcares.js` as coisas dos cuidados. Tudo o que fica em volta dele se mede por `petRig.girth` e `petTopRow`, nunca por um número fixo.
  Onde ele aparece grande (a ficha, a capa), o `petwhole.js` usa a pintura inteira, com a mesma pose. Na cena também, em meia medida: quatro pixels
  por unidade. Tela nova que desenha o bichinho se registra em `PET_SCENE_CANVASES` ou passa por `petSharp`, ou ele sai com dois.
- **Os itens pintados** (`docs/itens-producao.md`): `petitems.js` devolve o desenho de cada item, já com a pedra na cor do elemento, como imagem
  (`petItems.img`, para as listas) ou como tela pequena (`petItems.sprite`, para a cena). `petranch.js` cuida do que se mexe no rancho, da máquina de
  cápsulas, da casca de cada ovo e das duas aberturas. Item na tela só em 24, 32, 48, 64 ou o dobro: nunca numa medida do meio.
- **O cachorrinho das compras** (`petcourier.js`): a entrega do que se compra de longe (`PET_FX.entrega`, com quem entra na cena em `cast`) e ele na
  frente da casinha, no rancho. A compra da loja espera o diálogo fechar para a cena tocar (`petCourier.pack` e `send`); os vizinhos a veem na hora.
- **As magias pintadas** (`docs/magias-producao.md`): `petmagic.js` desenha o poder, o combo, o golpe, a habilidade, a arma em uso, a marca, a sonda e o
  ícone (`petMagic.icon`, só em 48, 38 ou 24). As lutas só dizem onde está cada um. O segundo elemento vai em `own`, em toda chamada.
- O `petpacks.js` e o `petmodels.js` são gerados (`scripts/pacotes_pintados.py`): não edite à mão. Script novo da página entra no
  `index.html` antes do `app.js` e em `ASSETS`, no `server.py`.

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

- **Estilo caderno de campo:** `campo.css`, carregado depois do `app.css` (no lugar do vidro de antes, 22/12/2026),
  refaz os tokens e as superfícies: papel creme (petróleo no escuro), contorno de 2 px na cor `--ink` e sombra dura, sem
  desfoque. O contorno é `box-shadow` em cima da borda de 1 px do `app.css`, para nenhuma caixa mudar de tamanho (a cena
  do bichinho mede o pai). Os botões são gordinhos (`--press`, a faixa `--lo` embaixo) e afundam 2 px ao toque; o
  principal é o único em âmbar (`--fill`). A opção marcada (seletor, chip, filtro, a aba de baixo) vira tinta: fundo
  `--ink` no claro e `--text` no escuro, sem cor. A letra é Rubik no corpo e Jersey 10 (`--pixel`) nos títulos de
  `#app`, nos nomes e nos rótulos curtos; nunca em parágrafo. O `#bgfx` (os vaga-lumes) só aparece no escuro. O `glide()`
  do `app.js` não roda sem `--lens`, então não há `.glider`. A raridade (`.prar`) é refeita no fim do `campo.css`: o
  papel sólido na cor dela, o contorno de tinta inteiro e a faixa embaixo, sem a barrinha do lado nem o brilho borrado
  (as regras do `app.css` têm `!important`, por isso as daqui também têm). Chip é etiqueta de canto de 4 a 5 px, com
  contorno de tinta; nunca pílula de 999 px. Cartão dentro de painel é folha colada (`.petmapcard`, `.petmoment`), e o
  bloqueado é hachurado, nunca tracejado. A página de entrada (`landing.css`) não usa nada daqui:
  regra nova com seletor genérico (`h1`, `button`) vaza para ela; prenda em `#app` e compare a entrada pixel a pixel.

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
