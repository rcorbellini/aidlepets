# O visual da página (caderno de campo)

A página segue o **caderno de campo** (22/12/2026, o dono escolheu entre três caminhos: "vamos de A"): a interface é o
caderno de quem cuida de bichos, com papel creme, contorno petróleo grosso, sombra dura e botões gordinhos que afundam ao
toque. Ela saiu do vidro líquido da Apple, que era a cara do cardline (o dono: "esse estilo de glass é muito cara do
CardLine, vamos fazer uma proposta nova com cara do aidlepets"). O código está em `cardline/web/campo.css` (carregado
depois do `app.css`) e as convenções do código em `cardline/web/CLAUDE.md`. As seções de baixo ainda falam em "lente" e
"vidro" onde contam a história de uma decisão; o padrão de hoje está em "O caderno de campo".

Antes de mexer no layout: leia os princípios e a seção do componente. Depois: siga o checklist do fim.

**Os exemplos de cartas vêm do cardline.** A página do aidlepets saiu da do cardline, e os princípios guardam exemplos
de lá (a coleção, as pipelines, os selados, as listas, o overlay). Eles valem pelo padrão que mostram: essas telas não
existem aqui.

**Componente novo só com referência.** Antes de desenhar um controle, procure como a Apple faz (o HIG, os vídeos da
WWDC) e anote aqui a fonte e o que ela diz, em "Fontes das pesquisas". Um controle inventado sem referência (a
"bolha" de 14/10/2026) foi reprovado pelo dono no mesmo dia.

## Escolha de idioma

O botão de texto mostra o outro idioma no próprio idioma, **Português** ou **English**, com o atributo `lang`
correspondente. Na entrada fica à direita da marca e continua visível quando a navegação encolhe. Abaixo de 360 px,
a marca usa 112 px para preservar o alvo de toque. No jogo, fica no rodapé e no menu da foto. Em Preferências, o
controle segmentado do tema serve de modelo, com `aria-pressed` na escolha ativa. A linha pode quebrar em telas
estreitas. Avisos, página inexistente e política também oferecem a troca. A [conferência dos idiomas](idiomas.md)
cobre os dois temas nas três larguras do projeto.

## A marca

O aidlepets ganhou a marca dele em 22/12/2026, na mudança do cardline (o dono: "rever toda identidade visual e referência a
cardline"). Ela sai do mundo do jogo, a noite na Clareira do Ent, e não das cartas.

- **O símbolo** é um bichinho com um olho aberto e o outro fechado: ele joga enquanto você descansa. Os olhos também são o
  cursor de um terminal (▮ e ▬), porque quem joga pode ser o seu agente de IA. É desenhado em 16×16 e só se amplia um número
  inteiro de vezes. Testado e descartado: o corpo redondo com um broto na cabeça (parecia uma laranja).
- **O nome** é em pixel, em minúsculas, com o "ai" em âmbar. Há um para fundo escuro e um para fundo claro.
- **As cores:** petróleo (`#0c1f27`, a noite), âmbar (`#ffb23e`, a ação), musgo (`#8fbf4d`), coral (`#ff7a59`) e o claro
  (`#eef4e6`). No jogo, elas entram pelos tokens (`--bg`, `--accent`, `--g1` a `--g4`).
- **As letras:** Jersey 10 (pixel) nos títulos da entrada e Rubik no texto dela, as duas livres (OFL) e servidas daqui
  (`web/fontes/`), sem chamar o Google Fonts. No jogo, a letra continua a do aparelho. A Pixelify Sans saiu no teste: o "C"
  dela se lia como "O".
- Tudo sai de `scripts/make_brand.py`. O que ainda se chama cardline por dentro (o pacote, o cookie `cardline_sessao`, o
  cabeçalho `X-Cardline-Owner`, as chaves do `localStorage`) fica: trocar derrubaria as sessões e os bots.

### A página de entrada

`web/landing.css` e `web/landing.js`, no `#login` do `index.html`; o servidor já a manda à mostra na raiz. A referência é do
dono ([RugBull, do Piplz Studio](https://dribbble.com/shots/24661258-RugBull-Online-Crash-Game)): o bicho em pixel no meio, a
noite, a chamada de um lado e o placar ao vivo do outro. Dela saiu só a composição.

- **O palco é o jogo de verdade:** o cenário (`scripts/make_landing.py`) usa as árvores e a relva do Bosque, e quem aparece é
  o bichinho de alguém, com o desenho de agora. Tocar numa linha da lista o põe no palco; sem toque, ele troca a cada 9 s.
- **Os primeiros do servidor** vêm de `GET /api/pet/vitrine` (`petshowcase.py`), aberta e guardada por um minuto. Mostra o
  bichinho e nunca a conta. A Arena é o placar da última Noite da Arena (o sábado), com quem lutou por cada conta. O endereço do perfil traz a explicação de quem vê o bichinho. Todos os perfis são públicos. Na vitrine só entra quem mantém "Aparecer na entrada" ligado (`users.ranked`).
- **O palco, os menores em volta e a lista** usam a pintura inteira, a da ficha do jogo (`whole` no `<pet-portrait>`; o dono, 29/12/2026: "faz o ajuste na landing
  page pra usar esse de alta qualidade"). Ela aparece pronta: o desenho de pixel só entra se a pintura demorar mais de um segundo. Quando o navegador bloqueia ou altera a leitura
  dos pixels, o compositor recorta a pintura parada e desenha os olhos por cima. Os quadros antigos não voltam ao trocar o destaque.
- **O ícone do agente** ocupa 24 × 24 px ao lado do nome. Os SVGs em `landing.js` usam o M azul do Muse, o Dot de
  boina azul e a estrela coral do Claude para Duet. O robô de outro agente e o terminal de Script usam o âmbar da página.
  O título e o nome acessível identificam o agente nos dois idiomas. Sem declaração no token, o espaço fica vazio.
- **Uma cor de ação:** o âmbar destaca Copiar comando. A página é igual nos dois temas (é mídia) e não usa o vidro.
- **O recado e o `/agente.md`:** o comando público funciona sem credenciais. O perfil monta o recado privado de quem já joga.
- No celular, o Bosque fica preso ao palco: o texto de cima pode quebrar em mais linhas sem tirar o pé do bichinho da relva.

## Princípios

1. **A cor do destaque é da ação principal.** Uma por tela, no máximo duas: Nova pipeline, Salvar, Enviar,
   Adicionar compra. Quando tudo tem cor, nada se destaca.
2. **Estado não é ação.** A opção marcada (Grade/Lista, Cartas/Selados, moeda, o filtro aberto, um chip) vira tinta
   (fundo `--ink` no claro, `--text` no escuro) e fica **sem cor**. A exceção é a navegação: a aba atual do menu de baixo tem o ícone na cor do
   destaque, como a barra de abas do iOS.
3. **Três níveis de botão, pelo estilo e não pelo tamanho:**

   | Nível | Classe | Aparência | Quando |
   |---|---|---|---|
   | Principal | `.btn` | âmbar cheio (`--fill`), texto petróleo, a faixa de baixo mais escura | a ação mais provável da tela |
   | Secundário | `.btn.ghost` | papel, contorno e texto na cor do texto | as outras ações; **todo botão que se repete por linha ou cartão** |
   | Terciário | `.linkbtn` | texto sublinhado leve, na cor do texto | Limpar filtros, Editar, links de grupo (TCGplayer ↗) |
   | Destrutivo | `.btn.danger`, `.linkbtn.danger` | vermelho | Remover, Excluir (nunca como principal) |

   Botões lado a lado têm a mesma altura. Para mostrar a preferida, mude o estilo, não o tamanho.

   **Tamanho e lugar** (14/10/2026: o dono achou os botões sem padrão, ora pequenos no canto, ora ocupando tudo):

   | Onde | Como | Altura |
   |---|---|---|
   | Rodapé de diálogo ou formulário (`.actions`) | os botões dividem a linha em partes iguais, o principal no fim (à direita), até 520 px; sozinho, ocupa a linha | 44 px, a área de toque mínima da Apple |
   | Ação de página (`+ Adicionar cartas`, `Editar a lista`, `Rodar de novo daqui`) | no tamanho do texto, alinhada à esquerda, nunca esticada | 36 px |
   | Ação repetida por linha ou cartão (`Pedir`, `Tornar Premium`) | `.btn.ghost.small` | 30 px |
   | **Adicionar numa aba da Coleção** (`+ Adicionar` das cartas, dos selados e das listas) | `.btn.ghost` no **lado final** (à direita), na barra da aba | 36 px |

   O "adicionar" de uma aba é a ação principal da tela e vai no lado final, como a barra da Apple (16/10/2026, HIG
   Toolbars: "Only specify one primary action, and put it on the trailing side"). O dono achou o botão pequeno (30 px) pequeno demais
   nos selados e preferiu o tamanho que o "+ Nova lista" tinha (16/10/2026), então os dois têm 36 px, na mesma barra (`.toolbar.addbar`) logo
   depois dos cards de explicação, no computador e no celular. O "+ Adicionar carta" da Cartas
   continua pequeno (30 px) porque divide a linha com a contagem e os filtros. A regra "alinhada à esquerda" da tabela é
   para a ação de uma página de detalhe (`Editar a lista`, `Rodar de novo daqui`), que não tem barra.

   - **O ✕ do canto é o Cancelar.** Diálogo não tem botão "Cancelar" ou "Fechar" que só fecha (a Apple põe um só
     botão de sair numa folha). Fica "Voltar" quando ele leva a outra tela (editar a cópia volta ao detalhe), e
     "Cancelar" num formulário dentro do diálogo que não fecha o diálogo (a nova compra).
   - **A ação principal aparece desde o começo**, desabilitada até o formulário estar pronto ("Adicionar à coleção"
     antes de escolher a carta). Botão que surge do nada parece outra tela.
   - **Ação secundária do conteúdo é texto** (`.linkbtn`) junto do que ela muda: "Escolher outra" ao lado da carta,
     "Escolher outra foto" embaixo do recorte, "Excluir a lista" embaixo do rodapé.
   - **Confirmação e aviso são o `ask()`/`notice()` do `app.js`, nunca `confirm()` ou `alert()`.** A caixa do navegador
     sai cinza, com "cardline.com.br diz" e "OK", fora do vidro (o dono reclamou em 14/10/2026). Pela Apple (HIG
     Alerts):
     - o título curto diz a situação ("Excluir a lista “Moxfield”?"), e o texto vem só se ajudar;
     - o botão diz o verbo ("Excluir", "Desconectar", "Tirar"), e "OK" só no aviso que só informa;
     - o Cancelar fica à esquerda e não é o padrão (o foco cai nele), e Esc e o toque fora também cancelam;
     - `danger` (vermelho) só quando a ação apaga algo. Isto é interpretação: a Apple guarda o estilo destrutivo para
       a ação que a pessoa não escolheu de propósito, mas o próprio iPhone pinta de vermelho o "Apagar foto" do app Fotos.
     - Alerta interrompe: use só para o que não dá para desfazer ou para um erro de uma ação que a pessoa pediu. Erro
       de formulário vai no próprio formulário (`#copy-error`, `#lot-error`).
4. **Nada de vidro sobre vidro.** Dentro de um painel ou diálogo, campos, grupos e formulários usam um preenchimento
   raso (`color-mix(in srgb, var(--text) 5–7%, transparent)`), sem desfoque nem lente. O vidro é a camada que flutua
   sobre o conteúdo.
5. **Nada colorido atrás do vidro.** O desfoque espalha a cor pela superfície inteira (foi o que estragou o deslizar
   das cartas, com as camadas amarela e vermelha atrás).
6. **Cada ação fica no grupo a que pertence.** "+ Mais uma" fica no título "Cópias", "+ Nova compra" fica no título
   "Compras" e "TCGplayer ↗" fica no título "Preço de hoje" (`kvHead(título, ação)`). Não use uma fila de botões
   soltos embaixo dos dados.
7. **O conteúdo dita o resto.** Fotos de carta e de produto aparecem inteiras, sem moldura branca. O vidro serve à
   coleção e nunca compete com ela.
8. **A mudança aparece na hora; guardar é em segundo plano** (28/10/2026: com a rede lenta, o dono mudava uma cor, trocava
   de ferramenta, mexia em outra coisa, e tudo voltava). O que a pessoa muda vale primeiro no estado da página; o servidor
   recebe depois, na ordem, e a resposta dele nunca desfaz o que a pessoa fez depois de pedir (pesquisa: os editores
   *local-first* e a interface otimista gravam no local e sincronizam por trás, e só voltam atrás se o servidor recusar,
   com o aviso). Na página da pipeline, `saveRunOptions(id, corpo)` muda `S.run.options` na hora e manda o `PATCH` numa
   fila; até o último terminar, a atualização da página (`withPending`) mostra o que a pessoa escolheu. No Estúdio, a cor
   mexida vale antes de a ferramenta sair da tela (`flushColors`), e o desenho novo do servidor espera o dedo soltar o
   quadro.

## Tokens

Use sempre os tokens, nunca cor solta (`cardline/web/CLAUDE.md`). Os do caderno ficam no `campo.css`, redefinidos no
tema escuro em dois lugares: `@media (prefers-color-scheme: dark)` e `:root[data-theme="dark"]`.

| Token | Para |
|---|---|
| `--ink` | o contorno de tudo e a opção marcada (petróleo no claro, quase preto no escuro) |
| `--panel`, `--panel-2`, `--bg`, `--lo` | o papel, o papel de dentro (campo, aba de trás), o fundo da página e a faixa de baixo que dá o volume |
| `--sheet`, `--press`, `--press-down` | a sombra das superfícies, a dos botões e a do botão apertado |
| `--fill`, `--fill-lo`, `--fill-ink` | o âmbar da ação principal (só nela) |
| `--meter`, `--meter-low` | os quadradinhos cheios das barras e o de quando está baixo |
| `--pixel`, `--body` | a letra pixel (Jersey 10) e a do texto (Rubik) |
| `--s-now`, `--s-spent`, `--s-open`, `--s-sealed`, `--net-*` | as séries dos gráficos e as redes (veja "Cores dos gráficos") |
| `--dot-ring` | o anel dos pontos dos gráficos |
| `--on` | a chave ligada (`.switch`): o verde da chave do iPhone, nunca a cor do destaque |

## O caderno de campo (22/12/2026, pedido do dono)

O vidro saiu porque era do cardline e porque o desfoque e a sombra macia brigavam com a cena em pixel. Antes de
escolher, o dono viu três caminhos aplicados à mesma tela: **A, o caderno de campo** (o escolhido), **B, o terminal da
madrugada** (petróleo, linhas finas e letra pixel em tudo; mais original, mas frio e cansativo no texto longo) e **C, as
placas da clareira** (madeira, pergaminho e corações; o mais batido, pesado no celular). A página de entrada fica como
está (o dono: "a landing page tá boa, não mexe nela").

- **A construção:** contorno de 2 px na cor `--ink` e a sombra dura de 3 a 7 px para baixo, sem desfoque. O botão tem também a
  faixa `--lo` de 3 a 5 px embaixo, a espessura da tecla. Os cantos têm 6 a 10 px. Botão apertado desce 2 px e a sombra encolhe.
- **A cor:** o âmbar só na ação principal. A opção marcada vira tinta. A cor do assunto (a raridade, o elemento) fica
  dentro dos itens.
- **A raridade é a carta cheia** (23/12/2026, o dono, sobre a faixa colorida embaixo do cartão: "essas linhas sublinhadas
  só em uma borda, dá muita cara de sistema feito com IA e não combina com estilo de jogo"; viu três opções na tela de
  comer, A o encaixe de inventário, B a moldura inteira e C a carta cheia, e escolheu a C):
  - **a carta em pé** (`.petfoodtile`, `.petgearslot`, `.petchesttile`, `.petslot`): a janela em cima, com o desenho
    de 48 px sobre a cor cheia da raridade (`--win`) e o xadrez de pixel (`--dither`), e a placa de papel
    embaixo, com o nome inteiro em letra pixel. A própria imagem é a janela (largura toda, `object-fit: contain`). O
    comum tem a mesma carta, com a janela de papel. Na comida, a quantidade fica no canto da janela;
  - **a carta deitada** (`petCardRow`; a lista do baú, o ferreiro, os berrantes e os elixires): a janela é o alto do
    cartão na largura toda, com o desenho de 48 px em 2 vezes, o nome em branco e a etiqueta escura da raridade. O que o item faz usa
    a placa inteira embaixo, e o preço ou o botão fica no pé. A primeira versão tinha o ícone num quadradinho e o texto
    numa coluna no meio, e o dono: "ficou muito estreito, não ficou da hora não, mesmo vale lá pro ferreiro";
  - **a linha curta** (`li.prar`, `.petopt.prar`: os bichinhos, as comidas da quitanda, os talentos): a placa com o contorno
    inteiro, e o ícone num quadrado que é a janela. Só serve quando o texto tem uma ou duas linhas;
  - `--win` é igual nos dois temas, porque ali é mídia, e mais escura que `--rar`: na primeira versão, o azul claro
    engolia a Alga-lunar;
  - o contorno é um degrau de pixel nos cantos (`--step`, `--step2`: quatro sombras que não se tocam). O reflexo macio que
    passava saiu; as faíscas do lendário são pixels quadrados dentro da janela;
  - **faixa ou linha de cor numa borda só não entra em cartão nenhum**, nem do lado nem embaixo. A faixa `--lo` ficou só
    no que se aperta (o botão, o menu de cinco), onde ela é a espessura da tecla.
- **O chip é etiqueta, o cartão de dentro é folha colada** (22/12/2026, o dono: "esses chips com esse tanto de corner
  não tá combinando"; e a ficha "dá pra melhorar mesmo"):
  - o chip tem canto de 4 a 5 px e contorno de tinta. O que se toca (o chip do lugar, `.petlairaff`) tem a sombra dura
    e afunda; o aberto vira tinta. O que só informa (`.kindchip`, o traço) fica sem sombra;
  - o cartão dentro de um painel (o cartão do lugar, o Momento Formador, a frente da Ruptura) é papel com o contorno
    inteiro e a sombra dura. A borda fina e transparente e a barrinha do lado ficam de fora: a frente da Ruptura leva o
    nome numa janela roxa, como a carta;
  - o que falta conquistar (a recompensa bloqueada) é hachurado, nunca tracejado;
  - os títulos de dentro dos painéis (`.kvhead b`) e os rótulos da ficha (`.petsheet dt`) vão em Jersey. Na ficha longa,
    um fio de papel separa as seções;
  - o retrato da ficha é a foto colada, com contorno e sombra dura, e o nome vai numa etiqueta logo embaixo;
  - na linha da trombeta, o botão desce quando o texto não cabe, para o texto não se espremer numa coluna estreita.
- **As etiquetas do mapa são estacas** (22/12/2026: três opções lado a lado, a placa de papel, a estaca e a fita de
  pergaminho, e o dono escolheu a estaca: "Gostei do B"). A placa é escura (`#0c1f27`), com contorno claro e letra pixel
  de 14 px, e uma pontinha embaixo aponta o lugar (no centro, ou no canto nos pinos `.l` e `.r`). É igual nos dois temas,
  porque o mapa é mídia. O escuro deixa o desenho respirar, e a placa clara roubava a leitura do mapa. O lugar aberto
  fica âmbar, o longe fica num petróleo mais claro e o trancado fica apagado. Como a ponta soma 6 px, o pino sobe 6 px
  para tocar o mesmo ponto de antes. As regras ficam no fim do `campo.css`.
- **A letra:** Rubik no texto e Jersey 10 nos títulos, nos nomes, no menu de cinco e nos rótulos curtos (a pixel pede
  uns 40% a mais de tamanho). A Jersey tem todos os acentos.
- **A cena não muda:** nem o tamanho, nem a moldura (no computador, 540 × 862; no celular, a largura do cartão). O
  conteúdo dela é mídia e fica igual nos dois temas, inclusive as pílulas por cima (papel claro com contorno) e o menu de
  cinco quando fica por cima da cena.
- **O computador largo (1600 px ou mais), nos lugares em pé:** a ficha e o menu à esquerda (300 a 360 px), a cena no meio
  e o conteúdo à direita. A ficha e a cena ficam presas no alto: o menu não some quando a lista é longa (a sugestão #27
  pedia "a interface maior"). Entre 960 e 1599 px são duas colunas: em 1440, a terceira deixava o mapa com 436 px. Os
  lugares baixos seguem com 1220 px, para a cena não mudar de escala.
  - **A ficha tem a altura da cena** (o dono, 24/12/2026: "ficar com o tamanho de altura igual ao da sena central"): o menu no
    pé, uma barra por linha e o atalho do Chat com o contador. A altura vem de `--petsceneh` (o `petFit`). Na
    janela mais baixa que a cena, vale a altura da janela: presa no alto, uma ficha maior esconderia o menu.
  - **Uma coluna por botão aberto** (o dono, 24/12/2026: "transformar os botões ali em toggle podendo selecionar a quantidade
    de coluna que caberia"): cada coluna de conteúdo pede 500 px, então cabem duas a partir de 2004 px, três a partir de
    2524 e quatro a partir de 3044 (`petColMax`). O botão abre e fecha a dele, na ordem do menu; sem vaga, a nova entra no
    lugar da mais antiga, e a última aberta não fecha. Onde só cabe uma, o menu escolhe, como sempre. Código que pergunta
    "essa tela está à vista?" usa `petSees(botão, sub-aba)`, e não o `petTab`, que é só o último botão tocado.
  - **A ficha e a cena nunca mudam de lugar** (o dono, 24/12/2026: "a coluna dos menus ali não pode fica mudando de lugar"). A
    árvore dos talentos abre embaixo, na largura toda (`#pet-tree`), e a coluna da Ficha mostra os pontos, o "Ver a árvore",
    o poder e os combos. Com ela aberta, as colunas param no pé da cena e rolam por dentro. Vale a partir de 960 px.
    **Com a árvore aberta, a ficha e a cena rolam com a página:** presas no alto, elas cobriam os talentos (o dono, 24/12/2026:
    "quando da scroll em cima dos talentos fica tudo errado"). O que fica preso (`sticky`) na grade segue até o fim dela, por
    cima das linhas de baixo. Ao pôr algo embaixo da cena, confira a tela rolada, e não só o topo.
  - **Todo filho do `#pet-content` precisa de lugar na grade:** no computador ele é `display: contents`, e quem fica sem lugar
    cai na primeira vaga. Foi assim que o Chat subiu para cima da ficha e empurrou a cena (23/12/2026). Tela nova entra numa
    `.petcol`. Confira em 1600, 1920 e 2560 px, com as sub-abas de Mais e a de Talentos.
  - O diálogo do Chat fica fora da grade. A lista de mensagens rola dentro dele.
- **As fontes:** [Papaya Plaza Game UI, de Anni Runge](https://dribbble.com/shots/27831571-Papaya-Plaza-Game-UI) (a
  referência do dono: a moldura em duas camadas, a sombra dura, o botão com a faixa de baixo, as abas de fichário e o
  item com ícone num quadrado; não veio a caixa alta pixel em todo o texto, que não aguenta o português longo do jogo),
  [Pixel Art 9-Slicer para CSS](https://alanrobinsondev.itch.io/9slice-pixel-art-4css) e os pacotes de interface
  aconchegante em 9-slice (a borda nítida que estica com o texto).

## Componentes

### Campos e formulários
- **Chamado do Covil:** a chave **Completar com bolo** fica logo abaixo das peças do custo, onde a falta aparece (o
  dono, 14/12/2026: "era só um checkbox próximo do custo pra completar com bolo"). Ela surge quando falta rara (ou
  quando já está ligada) e vale para a tela toda (`PET.lairCake`): ligada, o custo ganha a peça do bolo (+ ×N) e os
  graus que ela completa passam a **chamar**. A confirmação só repete o pagamento, sem outra chave. Sem comida
  suficiente, **Ver custo** abre a prévia com o que falta na sacola e o botão de chamar indisponível. Com o bolo, o
  custo tem três peças: a linha quebra (`flex-wrap`) em 320 px.
- `input` e `select` são um poço raso: o preenchimento leve, a borda fina interna e uma sombra de dentro. Não têm
  lente, halo nem desfoque. O foco é um anel de 2 px na cor do destaque.
- **Criar ou adicionar algo é um diálogo, nunca um formulário aberto na página** (o dono prefere o pop-up, 15/10/2026):
  adicionar carta, nova lista, adicionar selado. A nova pipeline é a exceção, porque é uma tela inteira.
- **Formulário em linhas, como o do iPhone** (`<div class="kv formrows">` com `setRow(rótulo, controle)`): o rótulo
  à esquerda, na cor do texto, e o controle à direita. É o padrão para sim/não, escolhas curtas e quantidade:
  - **sim/não é a chave** (`formSwitch(id, rótulo, ligado, desabilitado)`). A Apple manda usar a chave "só numa linha
    de lista", e no iPhone o formulário é uma lista de linhas. A chave é uma só no app inteiro: pino redondo, verde
    `--on` ligada (a cor padrão da Apple; trocar só se precisar);
  - escolha curta é um `select` compacto à direita (Idioma, Conta);
  - quantidade é o `.stepper` (`qtyStepper(id)`: − 1 +), o mesmo do deck no detalhe da carta;
  - campo de texto e menu de nome comprido ocupam o resto da linha (`class="grow"`: Nome, Set, Produto), o texto
    alinhado à direita;
  - o valor pago é `paidRow(id, pago, moeda)`: "Pago, cada", o valor e R$/US$;
  - escolha entre duas ou três opções é o `.seg` à direita (Tipo, Cópias da lista).
  - **O rótulo fica sempre ao lado** (o dono prefere, 15/10/2026). O que a escolha faz vai no rodapé do grupo
    (`.kvnote` logo abaixo), como os grupos do Ajustes do iPhone, e o rodapé muda com a escolha. Quando o controle
    não cabe ao lado (celular de 320 px), ele desce e fica à direita; a linha da chave nunca desce (o rótulo quebra).
  - Os segmentos ficam do tamanho do texto, não da mesma largura como a Apple sugere "em geral": iguais,
    "Compartilhadas | Exclusivas" não cabia ao lado do rótulo num celular de 390 px.
- **Escolha marcada num formulário também é neutra:** a cor do overlay que se edita (`.cpslot`) usa a lente mais cheia
  com um contorno na cor do texto. O tipo da nova pipeline era um cartão com o botão de rádio (`.kind`), virou um `.seg`
  em 27/10/2026 e voltou a ser cartinha, agora animada, em 28/10/2026 (veja "Nova pipeline e o vídeo com os preços").
- **Nova lista** e **Adicionar selado** (diálogos) seguem o mesmo molde do adicionar carta: o que vai entrar em cima
  (o produto com a foto e o preço de hoje), as linhas, o rodapé do grupo e o principal largo. A **nova compra** de um
  selado abre dentro do detalhe, com as mesmas linhas.
- **Adicionar e editar uma cópia** (diálogo): a carta com "Escolher outra" ao lado, as linhas (acabamento, Idioma,
  Quantidade) e o principal largo no fim, que já aparece desabilitado enquanto se procura. Sem frase de explicação.
  A dica da pipeline de cadastro aparece só enquanto se procura a carta.

### Menu do botão (`data-menu`, teste de 16/10/2026)
O "+ Adicionar" das cartas, o dos selados e o das listas abrem um menu com as duas formas de cadastrar, com os mesmos títulos nas duas abas, cada uma com uma linha que explica: **Adicionar
único** ("Manual: escolha o produto, a quantidade e o valor pago.") e **Adicionar múltiplos** ("Via pipeline: envie uma
foto ou um vídeo dos boosters."). Nas Listas, os mesmos títulos: **Adicionar único** ("Manual: crie a lista e adicione as
cartas dentro dela.") e **Adicionar múltiplos** ("Via pipeline: envie uma foto ou um vídeo e já coloque as cartas em uma lista
nova ou existente."). Nas Cartas, os mesmos títulos: **Adicionar único** ("Manual: procure a carta no catálogo e informe o acabamento, o idioma e a quantidade.") e **Adicionar múltiplos** ("Via pipeline: envie uma foto ou um vídeo das cartas e já registre todas na coleção."). Foi um pedido do dono para testar.
- **Como usar:** o botão leva `data-menu="nome"`, `aria-haspopup="menu"` e `aria-expanded`; as opções vêm de
  `MENUS[nome]()` (`{ title, text, href | run }`). Opção que leva a outra tela é link (`href`); a que faz algo na
  tela é botão (`run`). O botão traz um chevron (`.chev`) que gira aberto, para mostrar que há um menu.
- **Aparência:** o mesmo vidro e a mesma abertura em bolha do popover do "i" (`.menupop` divide as regras do
  `.infopop`), alinhado ao fim do botão, com até 300 px, para cima se faltar espaço. Cada opção é um título de 15 px em
  negrito e uma linha cinza de 13 px; a opção sob o dedo ou com o foco ganha só um preenchimento raso, sem lente
  (nada de vidro sobre vidro). Sem ícones: a Apple diz para pôr ícone em todas as opções do grupo ou em nenhuma.
- **Como se comporta:** um popover por vez (abrir um fecha o outro); fecha com o toque fora, a rolagem, a escolha
  de uma opção e o Esc (que devolve o foco ao botão). Pelo teclado, o foco cai na primeira opção, as setas andam
  entre elas e o Tab fecha.
- **O que diz a Apple (HIG, Pull-down buttons e Menus):** o botão de menu serve para "an Add button presenting item
  types to add"; as opções começam por verbo, em título, e a descrição é opcional. A Apple recomenda **no mínimo três
  opções** e, para uma ou duas, botões comuns; também manda não esconder as ações principais de uma tela num menu.
  Este menu tem duas opções e esconde o "adicionar" de quem chega numa aba vazia, e por isso é um teste: se o dono não
  gostar, volta o botão direto "+ Adicionar selado" com o card explicando o outro caminho. "Adicionar único" e
  "Adicionar múltiplos" seguem o pedido do dono (a Apple tiraria os artigos, mas aqui não há nenhum).

### Seletores, abas e o menu de baixo
- **A Coleção tem o título ao lado do seletor** (`Coleção` + `Cartas | Selados | Listas`, 16/10/2026), como "Pipelines" com os
  tipos: um `.toolbar` com o `<h2>` e o `.seg`. Na tela larga ficam na mesma linha; quando não cabe (as contagens
  "Cartas (310)" no celular de 320 px), o seletor desce para a linha de baixo, com os botões de uma linha só (`.toolbar .seg`
  não quebra o texto dos botões e rola de lado se precisar). Isso resolveu as abas que quebravam em duas linhas com dados reais.
- A opção marcada é uma lente só (`.glider`, do `glide()`), que escorre de uma opção para a outra em 850 ms. Um
  grupo novo com `aria-pressed` ou `aria-current` já ganha o efeito.
- O `glide()` guarda a posição pelo nome do grupo (o `aria-label` e o id mais perto), então um seletor redesenhado
  pelo `patch()` também escorre do lugar do antigo. **Dê sempre um `aria-label` ao grupo**, único na tela. Sem ele, o
  efeito só funciona quando o grupo muda o atributo no lugar (foi o que faltava no filtro das pipelines).
- A lente do seletor (`.seg`) é neutra. A do menu de baixo também, com o ícone na cor do destaque.
- `-webkit-tap-highlight-color: transparent` no `html`: o retângulo azul do Android aparecia antes da lente. O
  retorno do toque é o `scale(.96)` do `:active`.

### Card de explicação da tela (`tipCard`, 16/10/2026)
O texto que explica para que serve uma tela (e como encher) fica em cards, nunca solto no meio da página. É o padrão
de todas as telas: o primeiro foi a aba Selados, e as outras (Listas, Estatísticas...) seguem o mesmo.
- **Uma explicação, um card:** `tipCard(id, título, ...linhas)` devolve o card (ou `''` se já foi fechado). Duas
  explicações diferentes na mesma tela (o que a aba guarda, e como cadastrar) são **dois cards, agrupados** em
  `tipGroup(card, card)`, com 8 px entre eles, e não um card com seções: cada um tem o seu "i" e o seu ✕, e fechar
  um não fecha o outro. O dono pediu assim em 16/10/2026, depois de uma versão com divisor e título dos passos dentro
  do mesmo card. Ponha o resultado num container com `patch()`, antes da barra de ações da tela. O `id` é único por
  card (`lacrados`, `lacrados-cadastro`), e o HTML das linhas você escapa.
- **O que tem cada card:** o ícone "i" à esquerda, o título curto em negrito (16 px), uma ou duas linhas de texto e
  o ✕ no canto de cima à direita. É o `TipView` em linha da Apple: tem o botão de fechar no canto, e a Apple prefere
  a dica em linha à que cobre a tela.
- **Todo o texto informativo é igual:** 15 px, cinza (`--muted`), em todos os cards. Só o título é negrito, e só o
  link tem cor.
- **O que diz:** para que serve a tela, ou como as coisas chegam nela, no imperativo, com o caminho primeiro e o
  objetivo no fim ("Use a pipeline… para cadastrar vários de uma vez."), sem negrito. Nada de fonte de preço nem de
  detalhe técnico. Em perfil de outra pessoa, um card só, que diz o que a tela mostra. Nomes de botão e de opção no
  texto não quebram no meio (`&nbsp;`). Um parágrafo de cinco linhas no celular foi reprovado pelo dono.
- **Fechar:** o ✕ guarda `cardline:tip:<id>` no `localStorage` (pelo `store`): fecha de vez neste navegador, mesmo
  depois de fechá-lo e abrir de novo, e só volta se a pessoa limpar os dados do site. Antes ficava no
  `sessionStorage`, e o dono reprovou: o card voltava toda vez que o navegador abria. O card some com um desvanecer
  de 0,2 s, e o grupo some junto quando fecha o último.
- **Aparência:** o vidro puro do painel (`.panel`: mesmo fundo, raio de 28 px, sombra e desfoque), sem véu de cor. O
  aviso de perfil de outra pessoa (`.viewbanner`) é o único card com o véu da cor do destaque, porque diz em que modo
  a pessoa está olhando. Um card de explicação com véu parecia outro fundo ao lado das listas (o dono notou em
  16/10/2026). O ✕ é um glifo plano de 22 px com a área de toque de 44 pt, sem lente (nada de vidro sobre vidro).
- **Ação citada no texto vira link:** se o texto fala de uma opção da tela ("Adicionar único, no botão logo abaixo"), o
  nome dela é um link que faz o mesmo (`data-sealed-add` abre o diálogo de adicionar).

### O botão de informação ("i" + popover)
- **Para que serve:** a explicação curta que hoje ficaria numa nota `.kvnote` embaixo do grupo, e que a pessoa só lê
  uma vez. O "i" (`infoBtn(texto)`) vai depois do rótulo da linha ou do título do grupo; tocar nele abre o popover
  (`.infopop`) logo abaixo dele. No menu da foto: "Perfil público", "Compartilhado com", "Preferências", "Plano" e "Excluir minha conta".
  Nos formulários: "Cartas livres para troca" (nova lista), "Produto" e "Pago, cada" (adicionar selado) e "Compras"
  (detalhe do selado). Na nova pipeline, os títulos de texto fixo do cadastro: "Sets das cartas" e "Como foi
  gravado". Como o `index.html` é estático, o texto fica no atributo `data-infotext` do título e o `app.js` põe o "i"
  ao lado (`.rowtitle`). As opções cujo texto muda com o estado (narração, IA, overlay, parceiros) seguem com o texto à vista. `formSwitch(id, rótulo, ligado, desligado, info)` e `paidRow(…, info)` já recebem o texto; o rótulo
  e o "i" ficam lado a lado (`.kv .k:has(.infobtn)`), e o rótulo curto ("Cartas livres para troca") evita o "i" descer.
- **O que fica à vista:** o que muda com a escolha e precisa ser lido na hora (o rodapé dos formulários). Aviso
  costuma ir em alerta, porque o popover some com um toque fora; a exclusão da conta vai no "i" por decisão do dono
  (16/10/2026), e o diálogo de confirmação repete tudo o que ela apaga.
- **Plano grátis (menu da foto):** o uso de cada limite aparece na própria tela, uma linha por limite ("Aberturas de
  booster hoje, 1 de 2") com a `.bar` embaixo, que fica vermelha quando acaba (`usageRow`). São os quatro limites do
  dia e as listas de cartas. O "i" do Plano só diz que o limite volta à meia-noite. O uso se atualiza ao abrir o menu.
  O Premium e o administrador não têm barras (sem limite).
- **Como se comporta (HIG, Popovers):** abre colado ao botão (para cima quando falta espaço embaixo), sem seta (a seta de losango ficou estranha e o dono
  mandou tirar, 16/10/2026); um popover por vez (abrir outro fecha o
  aberto); fecha com um toque fora e com Esc (que fecha só ele, e o diálogo fica); texto de uma ou duas frases, sem
  botão de fechar; o texto de uma chave que muda (Público/Privado) se atualiza com o popover aberto.
- **Aparência (do dono, 16/10/2026):** translúcido como o aviso de "Perfil de outra pessoa" (`.viewbanner`) e abre e
  fecha como bolha: cresce de 50% passando um pouco de 100% (`cubic-bezier(.34, 1.56, .64, 1)`, 0,34 s) e encolhe em
  0,16 s, saindo do ponto do "i" (`--ax`). Sem fundo: só o desfoque (20 px), a borda acesa e a sombra de vidro.
  **Ele é um popover nativo** (`popover="manual"` + `showPopover()`, na camada superior): dentro do `<dialog>`, que
  já tem `backdrop-filter`, o desfoque do filho não agia e o texto de baixo aparecia nítido. Fecha ao rolar.
  Ícone de 20 px (círculo com o "i", traço de 1,6 px, cinza; na cor do texto no hover e aberto) com a
  área de toque de 44 pt (`::after` com `inset: -12px`). Tem até 300 px e fica sempre dentro da tela.
- **O que não veio da Apple:** a HIG só descreve o botão de ajuda do macOS ("?", que abre a documentação) e as dicas
  (Tips) em popover ou em linha. O "i" é a nossa leitura: um botão de informação que abre um popover. No celular, a
  HIG pede para evitar popover em tela compacta (e usar uma folha); mantivemos o popover porque o texto é de uma
  frase e a folha, sobre um diálogo, seria uma tela sobre outra. Confira no aparelho.

### Ajustes da conta (o menu da foto)
- **Como os Ajustes do iPhone:** o topo centralizado (a foto de 80 px com o selo da câmera, o nome, o e-mail e
  "Trocar a foto") e, embaixo, grupos `.kv` com título (`kvHead`) e uma nota curta depois (`setNote`, `.kvnote`).
- **Cada linha:** `setRow(rótulo, valor)`, com o rótulo à esquerda e o valor ou o controle à direita, sempre: a chave,
  o seletor, o link cinza ou o "Remover". Não ponha a explicação embaixo do rótulo: ela vai na nota do grupo.
- **O que é parecido fica junto:** a chave "Perfil público" e a lista de quem vê ficam lado a lado (Perfil e Compartilhado com);
  o plano, o Admin e "Sair" ficam em Conta. "Excluir minha conta" fica sozinho, por último.
- **Formulário dentro do grupo** (`.kvform`): o campo e um `.btn.ghost small`. Abaixo de 140 px de campo, o botão
  desce.
- **Booleano é chave, escolha é seletor.** As duas ficam à direita da linha, do mesmo jeito. A chave ligada é verde
  (`--on`); o seletor marcado é a lente neutra. Os formulários dos diálogos seguem o mesmo jeito (veja "Campos e formulários").
- **Tokens de acesso** (04/12/2026): o grupo entre as Preferências e a Conta. Cada token é uma linha (o nome e, embaixo,
  o escopo, a validade e o último uso; "Revogar" à direita, que não desce no celular). O `.kvform` cria (o nome, a validade no
  seletor e "Criar"), e o token novo aparece uma vez, acima do formulário, num `code` com "Copiar".
  No diário do bichinho (`petDiaryHtml`), a linha gravada por uma ação do token leva o terminal de 14 px (`PET_API_ICON`)
  antes da hora, na cor dela: discreto, sem selo nem cor de destaque.
- **Sem a cor do destaque no menu:** links de valor são cinza, o selo da câmera é neutro e "Compartilhar" é
  `ghost`. Nenhuma ação ali é a principal da página.

### Painel do administrador
- O painel é a tela dos Chefões (`#/admin/chefoes`): chamar e agendar um chefão, as sessões com a vida de cada um e,
  embaixo, a pausa dos bots de teste (`.btn.ghost small`, que repete o padrão das ações de linha).

### Detalhes
- Chave e valor em lista agrupada, como os Ajustes do iOS: `<dl class="kv">` com `kv(rótulo, valor, destacar)`. O
  rótulo fica à esquerda, apagado, e o valor à direita, com uma linha fina entre os itens.
- Grupos com título (`kvHead`), com a ação do grupo à direita.

### Imagens
- **Ícone do app no celular:** o manifesto tem os ícones "any" (o símbolo no quadrado de petróleo) e os "maskable"
  (`icon-maskable-*.png`): fundo até a borda e o símbolo em 60% do meio, dentro da zona segura (o círculo de 80%). Sem o
  "maskable", o Android encolhe o ícone dentro de um círculo branco. Os dois saem do `scripts/make_brand.py`.

### Gráficos
- Os de linha usam `timeChart()`. A série principal ganha uma área em degradê (`areaUnder()`, com id fixo por
  gráfico e série), linha de 2,5 px, pontos do caminho discretos e o de hoje maior, e a grade pontilhada.
- **A legenda só tem poucos itens** (séries ou redes). O que é de cada barra ou ponto vai no toque (tooltip) e na
  tabela. Uma cor por entidade (por vídeo, por pipeline) explode a legenda: agrupe por categoria (a rede).
- **A exceção: as barras das redes têm uma cor por vídeo** (o dono pediu, 14/10/2026: com a cor da rede, tudo ficava
  vermelho). Não há legenda: quem faz esse papel é a tabela, com o mesmo ponto colorido (`.vdot`) antes do número da
  pipeline, e a tabela vem da mais vista para a menos vista. A cor sai de `videoColor(n)`, na ordem de publicação: o
  matiz anda pelo ângulo de ouro (137,5°), então vídeos vizinhos nunca se parecem, e o tom vem dos tokens
  `--vid-l`/`--vid-c`. Uma fresta de 1 px separa um vídeo do outro na pilha.
- O tooltip é de vidro e sempre fica dentro do gráfico (`Math.max(0, Math.min(W - largura, …))`).
- Rótulos do eixo encolhem para caber (nome, depois o código do set; "10 boosters", depois "10×").

### Cores dos gráficos
As cores do sistema da Apple, escolhidas pelo dono entre três opções (14/10/2026). Cada cor tem um sentido só, o
mesmo em todos os gráficos:

| Token | Sentido | Cor |
|---|---|---|
| `--s-now` | valor de hoje, mercado, cartas (a série principal) | azul |
| `--s-spent` | gasto, pago | laranja |
| `--s-open` | valor na abertura, quando você pegou | menta |
| `--s-sealed` | selados | anil |
| `--net-youtube`, `--net-instagram`, `--net-tiktok` | as redes, na cor da marca de cada uma | vermelho, roxo, ciano |
| `--vid-l`, `--vid-c` | o tom (luminosidade e croma, OKLCH) das cores por vídeo; o matiz vem de `videoColor()` | todas |

- **Uma cor, um sentido.** Antes o verde era "na abertura", "selados" e "TikTok", e o azul era "valor hoje" e
  "YouTube". Série nova ganha um token novo, nunca o de outro sentido.
- **`--up` e `--down` ficam para o resultado** (ganho e perda, no texto). Nenhuma série usa o verde ou o vermelho
  deles.
- **Escuro mais vivo, claro mais escuro.** No escuro, os tons da Apple. No claro, escurecidos até pelo menos 3:1 sobre
  o vidro claro (`rgb(235 238 246)`), o mínimo para uma linha fina. Confira o contraste ao trocar um tom.
- O dourado do destaque não entra nos gráficos: é a cor da ação principal.

### Tabelas ("Ver tabela")
- O resumo é um botão discreto com a seta. A tabela vai num grupo (como o `.kv`), com o cabeçalho sem faixa, os
  títulos quebrando em duas linhas, linhas finas, números à direita e datas curtas (`dayShort`, `dtShort`).
- Tabela larga demais para 390 px recebe `class="stack"`. No celular, cada linha vira um item de lista: `td.brk`
  quebra a linha, cada número leva `data-label` (no singular quando é 1) e zeros e vazios somem (`td.nil`).

### Topo, fundo e movimento
- A marca leva embaixo a pílula do jogo, só texto e seta. Uma lente ali brigava com o logo.
- O fundo tem oito vaga-lumes em pixel que sobem e descem devagar (até 22/12/2026, eram cartas do cardline). A paralaxe com a rolagem saiu porque falhava.
- Todo movimento para com o "reduzir movimento" (`prefers-reduced-motion`).
- Deslizar a carta: os botões Editar e Remover são lentes que surgem com o arraste (`--swl`/`--swr`), sem cor
  atrás do vidro.

## Armadilhas que já quebraram o layout

- **Linha com `.rinfo` e texto longo (Moradores do rancho, 19/11/2026).** `.rinfo > small > span` tem `nowrap`, então
  uma frase longa (o ofício dos moradores) estendia a linha para fora do cartão e o "Tirar" caía em cima do texto.
  Além do `flex: 1; min-width: 0` no `.runrow`, a lista precisa de `white-space: normal` nesses spans. No celular, o
  botão desce para baixo do nome (como no `.petranch`).
- **O `app.css` ganha do `campo.css`.** Uma regra mais específica do `app.css` passa por cima da do caderno (no vidro,
  aconteceu com o fundo vermelho do deslizar e com a borda dourada do funil aberto; no caderno, com a borda âmbar da aba
  atual, `nav.tabs a[aria-current]`). Use a mesma especificidade ou maior e acerte o `border-color`.
- **Borda nova muda a cena.** A cena do bichinho no celular mede a largura do pai (376 px a 390, 306 a 320): uma borda
  ou um recuo a mais no `.petcard` a encolhe. O contorno grosso do caderno é `box-shadow`, nunca `border`.
- **Seletor genérico vaza para a entrada.** O `letter-spacing` de um `h1` solto quebrou o título da entrada em quatro
  linhas. As regras do caderno ficam presas em `#app`, e a entrada se compara pixel a pixel (com o movimento parado).
- **`patch()` compara o HTML.** Um id que muda a cada chamada (contador, `Date.now()`) faz o polling redesenhar
  tudo: o tooltip some e o formulário aberto perde o que foi digitado. Use ids fixos e, num diálogo com formulário
  aberto, não redesenhe (`openSealed(key, keep)`).
- **`p.center` tem margem negativa** (`-32px` em cima, feita para o "Escolher outra foto" embaixo do recorte). Um link no
  rodapé de um formulário ("Excluir a lista") usa `.formdel`, que só tem o espaço da grade; com `p.center`, ele subiu 32 px e
  ficou por cima do botão Salvar (o dono viu em 16/10/2026).
- **Texto que não quebra num valor à direita:** `.setref` é `nowrap`. Dentro de `.kv`, ele precisa de
  `white-space: normal`.
- **Item de flex ou grid com texto longo** precisa de `min-width: 0`, e `input` numa linha flex precisa de
  `width: 0; flex: 1`. Senão o diálogo alarga no celular.
- **O que só aparece com dados reais:** a legenda com 25 vídeos e as tabelas com 8 colunas cortadas. O servidor de
  teste tem pouco dado, então confira listas, Estatísticas e negociações com a cópia local (`scripts/qa_copia.py`,
  receita em `docs/qa.md`).
- **O que a captura sem tela não mostra:** o destaque de toque do celular e o `hover`. Peça ao dono para conferir
  no aparelho e diga isso na resposta.
- **`vh` no celular:** `100vh` é a altura da tela com a barra do navegador escondida. Com a barra à vista, o diálogo
  (`max-height: calc(100vh - 32px)`) passava da área visível e encostava em cima e embaixo. Para altura da tela use
  `dvh`, com o `vh` antes como reserva, e deixe 24 px de folga (mais a área segura).
- **Classe genérica num componente novo:** `.empty` já é o estado vazio da página (com padding), e um
  `.runfan.empty` esticou a linha inteira. O bolso vazio do fichário (`.bpocket.empty`) caiu na mesma: ficou com o dobro
  da largura e empurrou a página para fora do card do feed (o dono viu em 02/11/2026; hoje é `.bpocket.nocard`). Dê nomes
  próprios (`.runfan.blank`) e procure a classe no CSS antes (`grep -n '\.nome\b' cardline/web/*.css`).
- **A cópia não tem as fotos das pipelines:** para ver as miniaturas, ligue a pasta do dono só para ler
  (`mkdir <cópia>/runs && ln -s $PWD/runs/u1 <cópia>/runs/u1`, sem a cópia ter criado `runs/u1` antes) e apague
  junto com a cópia.
- **Controle inventado:** a "bolha" (uma pílula com um círculo e ✓ para o sim/não) e o pino da chave em forma de
  pílula, de 14/10/2026, não vinham de componente oficial e ficaram "ovalados" e estranhos para o dono. Saíram no
  mesmo dia. O pino que cresce e vira vidro no toque, do iOS 26, foi criticado até na imprensa (Macworld) por chamar
  atenção demais: não copie.
- **Controle desenhado com `appearance: none` fica ovalado:** ele herda o `padding: 0 10px` e a borda de todo `input`
  (`app.css`), e com `box-sizing: border-box` um círculo de 18 px vira 22×18. O rádio do Tipo da nova pipeline saiu
  assim e o dono viu no celular. Zere `padding` e `border` em todo controle desenhado (`.kind input`, `.switch`) e
  confira o círculo ampliado na captura, não só a tela inteira.
- **`<details>` fechado esconde a tabela da captura:** abra com
  `document.querySelectorAll('details.charttable').forEach(d => d.open = true)`.
- **O `.kindchip` não quebra a linha (Quem ele é, 21/12/2026).** A etiqueta "Traço escondido · aparece em arena, chefões e
  companhia" alargava a página a 320 px. Etiqueta com frase precisa de `white-space: normal` e `max-width: 100%` (e o canto
  menos redondo, que a pílula de duas linhas fica estranha).
- **`overflow-wrap: anywhere` parte a palavra no meio** ("experimentad / or" nos lados dos eixos, a 1200 px, na coluna
  estreita do bichinho). Nos dois rótulos de uma barra, use `break-word` no da esquerda (quebra nos espaços) e `flex: none`
  no da direita. E a grade de duas colunas com nome, estrelas e "i" (`.petvocation`) vira uma coluna abaixo de 440 px.

## Checklist de cada mudança na página

- [ ] Nenhuma tela ganhou uma segunda ação com a cor do destaque. Botão repetido é `ghost`.
- [ ] Opção marcada sem cor. Campo sem lente.
- [ ] Capturas em 390 e 320 px (celular) e 1200 px (computador), nos temas escuro e claro, sem rolagem lateral
      (`scripts/qa_shots.py` faz isso e avisa).
- [ ] O perfil de outra pessoa (só ver) também foi visto, se a tela aparece lá.
- [ ] Listas, gráficos e tabelas conferidos com volume real (`scripts/qa_copia.py`).
- [ ] Diálogos vistos rolados até o fim; formulários abertos; estados vazios.
- [ ] Se a mudança cria um padrão novo ou corrige uma armadilha, este guia ganha a linha correspondente.

## Fontes das pesquisas

- [DisclosureGroup, Apple](https://developer.apple.com/documentation/SwiftUI/DisclosureGroup): um rótulo fixo abre e recolhe o conteúdo do Chat do Bichinho.


- O bichinho (10/11/2026): os medidores em poucos segmentos, o chamado de atenção, a lealdade como média do mimo e do medo, o monstro de pouca
  lealdade que não obedece na luta, a visita e o presente. A rede de neurônios vem das ideias da documentação
  do [pestinha](https://github.com/mille-okws/pestinha) (`docs/REDE_NEURAL.md` e `docs/ARQUITETURA.md`: sentidos em
  Poisson com hábito, populações de humor, inibição entre os motores, temperamento e recompensa); só a documentação
  foi lida, porque o projeto é GPL-3.0. Interpretação nossa: ele nasce da pipeline; ele morre, com aviso antes (a primeira versão hibernava, e o dono
  pediu a morte); a luta acontece sem o outro dono, que nunca perde nada; o monitor da rede mostra grupos e frases, não neurônios soltos. Na segunda
  rodada, da foto que o dono mandou (um relógio com um mundo de pixels visto de cima), ficaram a vista de cima, o relógio e
  as moedas por cima da cena e os botões redondos.
- Editores com linha do tempo em camadas (lidos em 02/11/2026, em guias, sem abrir os apps), para a proposta do editor de
  vídeo (artifact "Editor de vídeo do cardline", ainda não aprovada): CapCut (dividir no cursor, as pontas que cortam,
  velocidade 2×/4×/8× e em curva, o áudio embaixo do vídeo, a pinça na linha do tempo, a linha que corre por baixo do
  cursor fixo; [Primal Video](https://primalvideo.com/video-creation/editing/capcut-video-editing-tutorial/),
  [Filmora](https://filmora.wondershare.com/advanced-video-editing/capcut-timeline.html)), Edits do Instagram (camadas
  empilhadas, tocar na camada antes de mexer, velocidade até 10×, a biblioteca de efeitos sonoros;
  [NapoleonCat](https://napoleoncat.com/blog/instagram-edits/)), os modelos do CapCut
  ([MiraCamp](https://www.miracamp.com/learn/capcut/make-a-template)) e a edição guardada como lista JSON que a prévia e o
  servidor leem igual ([Descript na FOSDEM 2026](https://fosdem.org/2026/events/attachments/ZFUHDH-bridging_the_gap_between_browser_and_backend_media_processing/slides/266741/presentat_001td9g.pdf)).
  A âncora nas cartas e a etiqueta na emenda do corte são interpretação nossa.
- Editores de vídeo (lidos em 28/10/2026, em guias e páginas de ajuda; não abrimos os apps), para separar o antes e o depois de
  enviar e para o Estúdio: CapCut (a prévia, a linha do tempo e a barra de ferramentas embaixo; tocar no texto da prévia
  escolhe), Edits do Instagram (o desfazer acima da linha do tempo; o vídeo entra primeiro, a edição vem depois), TikTok
  (editar antes da tela de postar), YouTube Studio (preencher enquanto processa) e iMovie (a pinça no título). Os links estão
  em "Antes e depois de enviar". Para guardar sem esperar o servidor: RxDB, *Optimistic UI*, e VP0, *local-first*.
- Apple, HIG Gestures, Sliders e Toolbars (lidos em 28/10/2026, pelo `human-interface-guidelines/<página>.json`), para o
  quadro do Estúdio: "Give people more than one way to interact with your app"; "Indicate when a gesture isn't available";
  custom gestures "Not the only way to perform an important action"; a opacidade de 0 a 100% num controle deslizante
  horizontal, com o valor à vista; na barra de ferramentas, poucos itens e monocromáticos sobre conteúdo colorido.
- Apple, HIG Segmented controls, Lists and tables, Disclosure controls e Sheets (lidos em 27/10/2026, pelo
  `human-interface-guidelines/<página>.json`): o Calendário troca evento/lembrete na folha de criação com um seletor (no
  máximo cinco no iPhone); o estilo agrupado usa título, rodapé e espaço entre grupos, e a seta abre o detalhe; "Place
  controls that people are most likely to use at the top of the disclosure hierarchy so they're always visible, with more
  advanced functionality hidden by default"; a folha serve para "a simple task that they can complete before returning to
  the parent view". Usados na nova pipeline e no card do vídeo. O resumo do valor na linha é como o Ajustes do iPhone faz;
  o aviso "Refazer o vídeo" no card é interpretação nossa.

- Apple, HIG Drag and drop (lido em 27/10/2026, `human-interface-guidelines/drag-and-drop`): mostrar a imagem arrastada
  depois de uns três pontos, translúcida para se distinguir do original; dar outro jeito de fazer o mesmo (menu,
  teclado); deixar desfazer; mostrar um marcador no lugar da soltura enquanto o conteúdo demora a chegar. Usado no
  arraste do texto no Ver do roteiro.

- Apple, HIG Toggles (o botão que alterna muda a aparência, em geral o fundo, sem depender só da cor):
  <https://developer.apple.com/design/human-interface-guidelines/toggles>. HIG Charting data (o gráfico simples, de
  relance, no tamanho da função): <https://developer.apple.com/design/human-interface-guidelines/charting-data>. Usados
  na reação do feed e na linha pequena do cartão "Você" (24/10/2026).
- Apple, TipKit: [Highlighting app features with TipKit](https://developer.apple.com/documentation/tipkit/highlightingappfeatureswithtipkit)
  (a dica em linha, `TipView`, vai dentro da tela e não cobre o que está embaixo, e a pessoa a dispensa no botão de
  fechar no canto de cima à direita; o desenho das dicas está no HIG, "Offering help").
- Apple, HIG: [Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars) (uma só ação
  principal, no lado final; menos fundos e controles com cor, para não brigar com o efeito do sistema; no máximo
  três grupos; prefira símbolos simples ao texto, menos em ações como "editar") e
  [Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons) (área de toque de 44×44 pt; o
  espaço em volta separa o botão do resto; rótulo que começa com verbo; estado de toque sempre). Texto lido do JSON
  da página em 16/10/2026.
- Apple, HIG: [Searching](https://developer.apple.com/design/human-interface-guidelines/searching) (sugestões enquanto
  se digita ajudam a buscar mais rápido e a digitar menos; cuidado com a privacidade do histórico de busca). Lido do
  JSON da página em 16/10/2026.
- Apple, HIG: [Pull-down buttons](https://developer.apple.com/design/human-interface-guidelines/pull-down-buttons)
  (o botão de menu para comandos ligados ao seu propósito, como um "Add" com os tipos do que adicionar; no mínimo três
  itens, e para um ou dois use botões; não esconda as ações principais; título do menu só se acrescentar) e
  [Menus](https://developer.apple.com/design/human-interface-guidelines/menus) (opções com verbo, em título; ícone em
  todas as opções do grupo ou em nenhuma; reticências quando falta informação; mostre o item indisponível). Lidos do
  JSON da página em 16/10/2026.
- Apple, HIG: [Popovers](https://developer.apple.com/design/human-interface-guidelines/popovers) (uma pequena
  quantidade de informação; a seta aponta direto para o controle e não cobre o que o abriu; um por vez e nunca em
  cascata; fecha ao tocar fora; só tão grande quanto o conteúdo; não serve para aviso, use alerta; em tela compacta,
  prefira uma folha) e [Offering help](https://developer.apple.com/design/human-interface-guidelines/offering-help)
  (ajuda ligada ao que a pessoa faz agora, fácil de dispensar, uma ou duas frases; dica em popover ou em linha) e
  [Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons) (o botão de ajuda é do macOS, um
  por janela, sem texto que o apresente).

- Apple, Human Interface Guidelines: [Buttons](https://developer.apple.com/design/human-interface-guidelines/buttons)
  (botão de destaque para a ação mais provável, um ou dois por tela; estilo e não tamanho, porque botões de tamanhos
  diferentes lado a lado "parecem confusos e inconsistentes"; área de toque de 44×44 pt; estado de toque sempre;
  papéis principal e destrutivo, e o destrutivo nunca é o principal; no relógio, o principal ocupa a largura e dois
  botões dividem a linha com a mesma altura).
- Apple, HIG: [Toggles](https://developer.apple.com/design/human-interface-guidelines/toggles) (no iPhone, a chave
  "só numa linha de lista"; fora dela, um botão que muda o fundo; o verde padrão "funciona bem na maioria dos casos";
  o estado não pode depender só da cor; o rádio é um círculo vazio ou cheio). O texto da página sai em JSON em
  `developer.apple.com/tutorials/data/design/human-interface-guidelines/<página>.json`, porque a página é montada por
  JavaScript e a busca não a lê.
- Apple, HIG: [Alerts](https://developer.apple.com/design/human-interface-guidelines/alerts) (título curto e completo,
  texto só se acrescentar; até três botões com verbos de uma ou duas palavras; "OK" só no alerta que só informa;
  sempre "Cancelar" para cancelar, à esquerda numa linha, e nunca como padrão; o mais provável à direita; o estilo
  destrutivo para a ação destrutiva que a pessoa não escolheu de propósito; outras formas de cancelar, como o Esc; não
  use alerta só para informar nem para ação comum que se desfaz).
- Apple, HIG: [Lists and tables](https://developer.apple.com/design/human-interface-guidelines/lists-and-tables) (no
  iPhone, o estilo agrupado usa cabeçalhos, rodapés e espaço para separar os grupos; texto curto nas linhas),
  [Text fields](https://developer.apple.com/design/human-interface-guidelines/text-fields) (o tamanho do campo
  conforme o texto esperado; o placeholder some ao digitar, então vale um rótulo à parte) e
  [Segmented controls](https://developer.apple.com/design/human-interface-guidelines/segmented-controls) (até cinco
  segmentos no iPhone, rótulos com substantivos, em geral da mesma largura).
- Apple, HIG: [Sheets](https://developer.apple.com/design/human-interface-guidelines/sheets) (Cancelar ou Fechar sai
  sem salvar; Done conclui; não mostre Cancelar, Done e Voltar juntos; Voltar é para um passo anterior, não para
  fechar).
- Apple, WWDC25 [Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/) (cápsula
  nos controles de toque; no celular, botão em cápsula com folga da borda; a ação principal separada e com cor;
  hierarquia pelo arranjo e pelo agrupamento, não pela decoração).
- Macworld, [This Liquid Glass toggle…](https://www.macworld.com/article/2891233/this-liquid-glass-toggle-is-a-window-into-apples-broken-design-process.html):
  o pino de vidro que cresce no toque distrai mais do que ajuda.
- Governo de Alberta, design system: [Disabled button with a required field](https://v2.design.alberta.ca/examples/disabled-button-with-a-required-field)
  (o botão desabilitado mostra que a ação existe e espera uma condição; habilite assim que ela for cumprida).
- Apple, WWDC25 [Meet Liquid Glass](https://developer.apple.com/videos/play/wwdc2025/219): cor só no que é principal,
  vidro na camada de navegação, nada de vidro sobre vidro.
- Apple, [inset grouped](https://developer.apple.com/documentation/swiftui/liststyle/insetgrouped): listas
  agrupadas.
- Apple, HIG [Color](https://developer.apple.com/design/human-interface-guidelines/color) (cores do sistema com
  variantes de claro e escuro; a mesma cor sem dois sentidos; atenção à cor do conteúdo sob o vidro) e
  [Charting data](https://developer.apple.com/design/human-interface-guidelines/charting-data) (cores constantes
  para o mesmo dado em gráficos diferentes).
- Apple, Human Interface Guidelines: [Machine learning](https://developer.apple.com/design/human-interface-guidelines/machine-learning)
  (erros vão acontecer: dê jeitos fáceis de corrigir; prefira a correção guiada, com alternativas, à livre, ou as
  duas juntas; poucas opções, a mais provável primeiro, fáceis de distinguir; diga o porquê de cada resultado sem
  explicar o modelo; com confiança baixa, peça para a pessoa confirmar antes de usar o resultado, como as Fotos
  fazem com os rostos; abaixo de um limite, não ofereça o resultado).
- W3C, [Web Application Manifest, purpose](https://www.w3.org/TR/appmanifest/#purpose-member) e web.dev,
  [Adaptive icon support with maskable icons](https://web.dev/articles/maskable-icon): o ícone "maskable" ocupa o
  quadrado inteiro, e o que importa fica no círculo central de 80% do lado, porque o sistema recorta o resto.
- SAP Fiori, [key value cell](https://www.sap.com/design-system/fiori-design-android/v26-4/components/list-view-cells/key-value-cell/usage):
  chave e valor numa coluna no celular.
- UXmatters, [Designing mobile tables](https://uxmatters.com/mt/archives/2020/07/designing-mobile-tables.php): tabela
  vira lista no celular, números à direita.

- **Armadilha do `background` (descoberta em 16/10/2026):** `background: var(--glass), color-mix(...), var(--panel)` é
  inválido, porque só a última camada pode ser uma cor; as outras têm de ser imagens. O navegador descarta a
  declaração inteira e o elemento fica **sem fundo**. Conferi no `.viewbanner` (fundo computado: transparente) e é o
  translúcido que o dono gosta nele. Outras regras do `glass.css` usam o mesmo padrão (`var(--lens), color-mix(...)`,
  linhas 144, 165, 172, 216, 255) e não foram conferidas: antes de mexer, leia o `background` computado no
  navegador. Para um fundo de verdade, use um `linear-gradient(cor, cor)` por camada.

### Título de bloco (`.blockhead`, 16/10/2026)
- **Um padrão só** para o título de um bloco de vidro com itens dentro: o nome em 16 px, a contagem numa pílula
  neutra (`.kindchip`), uma frase curta em cinza de 13 px (opcional), a soma do valor do bloco (`.sum`, à direita)
  e, depois dela, o botão da ação (`margin-left:
  auto`; no celular ele desce para a linha de baixo, à direita). Vale para os grupos da lista (`.panel.listgroup`) e
  para as duas metades da negociação (`.panel.tradeside`): "Você recebe 2 · da coleção de @fulana · + Pedir".
  Ideia do dono: o título dos grupos da lista ficou melhor que o da negociação, e os dois passaram a ser o mesmo.

### Selo de beta e o modo recomendado (23/10/2026, pedido do dono)
- **Beta:** os recursos que ainda erram muito levam o selo **BETA** (`BETA`, `.betatag`) logo depois do nome da chave:
  **Conferir cada carta com IA local**, **Sugerir quais cartas são foil** e **Narrar o vídeo**. É informação, não ação:
  cinza, com contorno, em maiúsculas, 10,5 px. Na nova pipeline, a IA e a foil ficam juntas no grupo
  **Conferência**, com o selo no título, e o Roteiro é a última linha do vídeo, com o selo no rótulo. O selo também vai na chave de foil da pipeline e na de narração da pipeline do parceiro.
- **Recomendado:** em "Como foi gravado", a **Pilha** é o jeito que o scan lê melhor: a cartinha dela tem a borda e o fundo
  leve na cor do destaque, mesmo sem estar marcada, e o selo **Recomendado** (`.rectag`, cheio na cor do destaque) ao lado do
  nome. Marcada, ela fica com a borda da marcada e o ✓, como as outras; o selo continua.

### Seletor em menu (22/10/2026, pedido do dono)
- **Nenhum `<select>` nativo (começou na página da pipeline e nos diálogos dela):** cada um vira um botão
  com a cara do campo dos sets e das listas (`.fieldbtn.menusel`: o poço raso, o escolhido em texto normal e o chevron
  para baixo; até 23/10/2026 era `.btn.ghost`, e o dono reprovou por destoar do campo dos sets) que abre as opções no menu do "+ Adicionar" (`.menupop`), com a escolhida
  marcada (✓, fundo raso, sem cor). Lista longa (os sets) rola por dentro (`.menupop.long`); dentro de um diálogo o menu ganha
  fundo mais cheio, senão o texto de trás atravessa o vidro.
- **No app inteiro desde 24/10/2026** (pedido do dono, com o print do seletor do Android na nova pipeline e na ordem da
  coleção): os filtros da coleção (ordem, set, raridade, acabamento, idioma), os da página da lista, a nova pipeline (set
  das cartas, booster dos selados), os diálogos (estado e idioma do exemplar, moeda, selados, mídia, YouTube, conta do
  administrador) e o valor pago. Não sobra seletor do sistema em lugar nenhum.
- **O menu do seletor abre do começo do botão**, com pelo menos a largura dele (240 a 400 px); os menus de ação (o "+
  Adicionar") seguem alinhados ao fim. **Com mais de 12 opções** (os sets) o menu ganha um campo "Buscar" no topo, que
  filtra pelo texto sem acento e fica parado enquanto a lista rola; as setas andam só pelas opções que sobraram. Opções
  em grupo (`<optgroup>`, as vozes da narração) ganham o título do grupo em cinza. O ✓ da escolhida não desce sozinho de
  linha.
- **A opção de valor vazio é uma escolha** ("Todos os sets", "Detectar automaticamente", "Não informado"); só no select com
  `data-ph` (o "+ Adicionar set" da pipeline) ela é o nome do botão e fica fora do menu.
- **O jogo usa o mesmo menu** (`MENUS.game`, 24/10/2026): a pílula embaixo da marca abre o `.menupop`, com o ícone do jogo
  (`.menuitem.withicon`), o nome, quantas cartas a coleção tem dele e o ✓. Antes era um painel próprio (`.gamemenu`), com
  outro vidro, outra borda e outro marcador; o dono pediu os dois iguais.
- **Como foi feito:** `menuSelect(sel)` põe o botão ao lado do select e o esconde pela classe `.menusrc`; o select continua
  dono do valor (ler e mudar `.value`, trocar as opções, `disabled`, `hidden`, o `input` e o `change` funcionam como antes),
  então os formulários não mudaram. O botão leva as classes do select (`grow`, `cur`) e o id dele com `-menu`, e o CSS que
  mirava o select mira também o `.menusel` (ou o `#id-menu`). Um `MutationObserver` aplica a troca a todo select que entra
  na página, e os do `index.html` são trocados na carga.

### Página de endereço que não existe (404, 20/10/2026)
- **O pedido do dono:** um caminho errado mostrava o JSON `{"detail":"Not Found"}`. Agora quem pede uma página (o navegador,
  `Accept: text/html`, fora de `/api/`) recebe `web/naoencontrada.html` com o 404: o fundo do vidro, um cartão no meio com uma
  carta virada e o "?", "404" pequeno, o título "Esta carta não está no baralho", uma frase do que pode ter acontecido, a
  ação principal "Ir para o cardline" e os links do termo, da política e do contato. A API e os arquivos continuam com o JSON.
- **Armadilha:** o arquivo não se chama `404.html`: o `StaticFiles(html=True)` serve um `404.html` sozinho, cru, sem a versão
  do CSS e com o endereço relativo (num caminho com pastas, o `app.css` relativo quebra). Com outro nome, o 404 chega ao
  tratamento do servidor, que passa a página pelo `page_html`.

### A caixa de sugestões do rancho (19/11/2026, pedido do dono)

- **O pedido:** no rancho, uma caixa de mensagem em que quem joga manda ideias de melhoria, vê as dos outros, diz gostei
  ou não gostei, e vê o que a equipe decidiu ("o usuário pede X; analisamos e decidimos implantar Z; fica registrado").
- **Sem controle novo:** o gostei e o não gostei são o botão de reação do feed (`.react`, com a lente marcada sem cor), o
  nome vem com o `avatar` dos comentários, a ordem (Mais votadas / Mais novas) é o `.petfilter` do mapa, e o status é o
  `.kindchip`. Nenhum botão novo com cor: o envio é `ghost`, e a decisão da equipe (só o administrador) também.
- **O filtro (23/11/2026, pedido do dono):** a caixa abre só com as abertas (na fila, em análise, vamos fazer); as concluídas
  (feita e não vamos fazer) ficam atrás do filtro "Concluídas", o mesmo `.petfilter` da ordem. O filtro é só da página
  (`IDEA.show`), e o contador do topo conta as abertas.
- **Decisão de produto:** a caixa mostra o nome do perfil, não o e-mail, e a resposta da equipe fica registrada. Quem
  mandou só apaga enquanto a fila não tem decisão. O rascunho (o texto e as respostas) fica na memória da página, porque
  o bichinho redesenha a tela a cada volta dele e o texto digitado não pode sumir.
- **Conferido:** 390, 320 e 1200 px, no escuro e no claro, com ideias, o voto marcado e o formulário de decisão aberto
  (o administrador). Não conferido ainda: a caixa vazia na tela e a visão de quem não tem bichinho (a aba Lugares não existe
  para essa conta, e sem login a caixa não aparece).

### O rancho repaginado (20/11/2026, pedido do dono)

- **O pedido:** "Dá uma repaginada no rancho, olha item a item e o cenário." A arte (os 23 itens, a cabana, o poço, o chão
  e a trilha) está em `docs/bichinho-arte.md`, seção 4, "O rancho, a casa", e a lore em `docs/bichinho-lore/lugares/rancho.md`.
- **O que mudou na página:** a imagem do item nas casas e na lista passou de 56 para 64 px (a tela do desenho é de 32, em
  2 vezes: com 56 px era 1,75 vez e dava pixels de tamanhos diferentes, e agora a máquina de cápsulas, de 32, também fica
  inteira). As casas do rancho ficam um pouco mais altas.
- **Armadilha achada (já existia):** os botões "Abrir a cápsula grátis" e "Girar: N moedas" ficam lado a lado
  (`.actions > .btn` com `min-width: max-content`) e passavam de 390 px com 2.000 moedas ou mais: a página rolava para o
  lado. `.petpane > .actions` quebra a linha.
- **Conferido:** 390 e 320 px (sem rolagem lateral), com o bichinho de verdade (cópia local), e a cena nas larguras de
  150, 195 e 330.

### O manual do jogador (Mais → Manual, 04/12/2026, pedido do dono)

- Uma linha por seção (`.petmanuallist`, no padrão das listas do bichinho): o título em negrito e o resumo de uma linha
  embaixo, com a seta do `details.petmore` à esquerda. Aberta, o texto da seção, com subtítulos (`h4`), listas e
  negrito, numa coluna de no máximo 72 caracteres, para a leitura longa não esticar no computador.
- Várias abertas ao mesmo tempo, e o `data-pet-fold` guarda as abertas quando a tela se redesenha (o bichinho
  atualiza sozinho).
- O HTML de cada seção vem pronto do servidor (`petmanual.to_html`, que escapa tudo antes): a página não interpreta
  Markdown. Sem tabelas no texto: no celular, lista lê melhor.

### Chamar amigos no chefão do evento (24/11/2026, a sugestão #18)

**Chamar amigos** no cartão do chefão abre o diálogo do Berrante (`petCallOpen`, `.petcall`). O cabeçalho mostra o
encontro e o ✕. O rodapé mostra quanto custa, quantos berrantes há e **Tocar o berrante**. Os dois ficam à vista
enquanto a lista e a prévia rolam no meio. **Ir para o lugar** acompanha a ação principal quando o bichinho está longe.
A lista de disponíveis vem com a contagem de selecionados e aceita até três. Os indisponíveis ficam em "Indisponíveis",
com a razão em texto. "Como funciona o chamado" guarda as regras e a devolução do Berrante.

### A central dos eventos (Lugares → Eventos, 29/12/2026, pedido do dono)

O dono: a aba é "a gestão completa do evento", com os últimos sete dias, os vigentes e os que vêm.

- **Um bloco, três filtros** (`.petfilter.petevtabs`): **Últimos 7 dias**, **Agora** e **Próximos 7 dias**. Abre em Agora;
  sem nada rodando, nos próximos. Os dias vão como título pequeno e cinza.
- **Cada evento tem o ícone dele** (`petEventIcon`, 02/01/2027, o dono: "hoje a aba do evento e a cena fica feio de mais com aquele ícone branco"): um
  ladrilho pintado, com 38 px na linha, 24 na cena e 48 onde couber grande. A luta de um chefão leva a cara dele, e a marca no canto diz quem
  chamou: a trombeta ou a boca do covil. Vale o mesmo na aba, na cena, no cartão do lugar e nas faixas da Arena. O fundo do ladrilho é dele, e por
  isso lê igual no claro e no escuro. Evento sem pintura cai na coroa. Como se faz: [itens-producao.md](itens-producao.md#os-ícones-dos-eventos).
- **A linha abre ali mesmo** (`.petevitem`, `aria-expanded`), numa folha colada com o contorno inteiro. Uma aberta por vez na
  aba. Nada de pop-up nem de outra tela para ver um evento.
- **Quando o prêmio entra**, o resultado abre uma vez, sem interromper outro diálogo. Se chegaram vários juntos,
  a mesma janela reúne os resultados. Abrir um baú por aqui ou pelo histórico abre só o da luta escolhida.
  Um resultado só leva o nome do evento no título (**Resultado: Dragão de Brasa**), e a Ruptura abre o relatório dela.
- **O pódio em todo evento** (01/01/2027, o dono: "Precisa aparecer a parte de finalização do evento, aquele tipo podium"): as
  lutas com chefão (o do dia, a Trombeta, a Rainha, a Reunião e a Hora) usam o `.petnightpodium` da Noite (`petPastPodiumHtml`),
  pelo dano, com o desenho de cada um e a parte dele. O placar embaixo continua do 4º em diante. A conta privada sobe sem nome
  e sem desenho. A Noite, a Ruptura e os Trios seguem com o pódio da tela própria.
- **No que passou** (`petPastBodyHtml`), o covil comum fica de fora. A Rainha continua. A linha mostra a sua colocação e a parte, **Seu prêmio** (a fileira do baú, com **Abrir o baú** se
  ele ainda está no chão), o **Placar** (você destacado; a conta privada vem sem nome) e, onde já havia uma tela própria
  (Noite, Ruptura, Rainha, Trios), o botão que a abre. Os selos **você lutou** e **baú esperando** ficam na linha fechada.
- **No que roda e no que vem** (`petEventBodyHtml`): a vida dos chefões, a escalação por ocorrência ou a preparação própria do semanal. Com vários lugares (Hora, Ruptura), um **Ir** por lugar (`.petevplaces`). Um só botão principal: a
  preparação ou a escalação.
- **No mapa**, o cartão do lugar mostra as mesmas linhas em **Eventos aqui** (o que roda ou começa em até um dia), sem repetir
  o que o cartão já traz (a Reunião, a Noite, o encontro). Uma linha só já vem aberta. **Não há aviso de evento no alto do
  mapa**: a agenda é a central, e o mapa mostra o do lugar.
- O selo **Experimental** e o **Seu chamado** usam o `.betatag`. **Quem chamou** vai na linha pequena, com o @ só para quem
  pode ver a conta.
- **Conferido:** 390, 320 e 1280 px, escuro e claro, sem rolagem lateral.

No Torneio dos Trios, **Preparar** abre o time. A inscrição e a próxima rodada apresentam a posição inicial de cada membro
ao lado do nome: nove pontos, no fundo, no meio ou na frente, e em cada fileira no centro ou numa das bordas. O ponto é de um só, e escolher um
ocupado troca os dois.

### O evento e os berrantes por cima da cena (29/12/2026, pedido do dono)

- **No alto à direita, duas linhas finas** (`.petev`). Uma para os eventos avulsos e diários e outra para os semanais. Cada uma prioriza a luta em andamento e depois a próxima. O covil que alguém chamou não entra: escondia o chefão do dia. O ícone do
  evento, o mesmo da aba, e quanto falta, curto: **3h**, ou **40min** quando falta menos de uma hora. O contorno âmbar marca o que está rodando.
  Fica na coluna da direita, com os outros botões da cena (os saldos, o baú, as metas, os postos e o foco): `petEvRailPlace`
  mede onde essa coluna acaba e põe a linha logo embaixo (`--petevtop`). O toque abre o pop-up do evento (`#pet-pop`), com o
  **Escalar**, a preparação e **Ver todos os eventos**, que leva à central (o dono, 29/12/2026: "era esperado abrir em
  pop-up no celular"). O que já caiu sai da linha e da aba Agora na hora. As versões anteriores (quadrados e depois uma linha
  por evento) ocupavam espaço demais (o dono, 29/12/2026).
- **O atalho do Chat** fica no canto de baixo, à direita, também com os outros botões (antes ficava à esquerda).
  Os três atalhos ficam separados em coluna, acima da barra de habilidades. Nas telas baixas, a coluna, a barra e a fala do bichinho sobem juntas para deixar livre o menu fixo. A lâmpada (`.petideabtn`) abre o envio da caixa de sugestões do rancho no pop-up da cena (o dono, 30/12/2026),
  com o rascunho dividido com a caixa do Rancho e o atalho para ela.
  Abaixo dela, o compartilhar (`.petrefbtn`) abre a indicação no centro da tela (o dono, 30/12/2026): os presentes esperando com
  o botão de abrir, o link com Copiar e o recado para a IA, e os cinco passos com o que cada lado ganha, com as coisas pintadas
  (`petItems`). O número sobre o ícone é o dos presentes esperando. O mesmo link fica no Perfil, na seção Indicar amigos. No computador, os dois atalhos acompanham o Chat ao lado da cena.
- **No cartão do lugar no mapa**, a linha do que vem diz o dia (**Amanhã, 16:00–19:00**): ali não há o título do dia da aba, e o
  de amanhã no mesmo horário parecia o de agora.
- **Embaixo, o botão dos berrantes** (`.pethornfab`) é um encaixe da fila das habilidades: mesma medida (38 px), mesmo vão e
  mesma linha (`#pet-actbar`). Sem luta, ele fica sozinho no meio. Só aparece para quem guarda algum.
- **O pop-up dos eventos e das sugestões** (`#pet-pop`, `.pethornpop`): no celular, uma folha presa embaixo; no computador (960
  px ou mais), um cartão ao lado do botão (à esquerda dele quando não cabe à direita), sem escurecer a cena.
  Com o teclado aberto (a sugestão do rancho), a folha sobe acima dele e cabe no que sobra da tela: `petPopKeyboard` lê o
  `visualViewport` e põe `--petkb` e `--petvh` no `<dialog>` (o teclado não encolhe a página no Android nem no iPhone).
  As trombetas abrem acima do encaixe, em cartão claro e compacto como os talentos, com rolagem interna.
  Cada berrante tem a ação dele ali mesmo, porque o botão é o atalho para não procurar no menu (o dono, 30/12/2026): o de
  comando, na luta da Reunião, mostra os mesmos botões de mirar da Defesa (`petCommandHtml`); com a Reunião em outro lugar, o
  **Ir**. A resposta do que se fez aparece dentro dele. O `<dialog>` mora dentro do
  `#home-bichinho` para os toques caírem no mesmo ouvinte das ações do bichinho.

A prévia põe **Sem amigos** e **Com amigos** lado a lado. Mostra o tempo até derrubar o chefão ou a fração da vida
restante que o time tira. O texto diz quanto cada amigo ajuda. Se a ajuda for pequena, a confirmação fica junto do
botão. Enquanto a seleção recalcula a prévia, o botão fica desabilitado. Se a luta mudou, o servidor devolve 409 com a
prévia nova e a mensagem aparece no rodapé. **A faixa do amigo chamado** fica no cartão do encontro (`.petcalled`),
com **Tirar de lá** como `.linkbtn`.

### O presente do primeiro Natal (24/12/2026, pedido do dono)

O dono: "coloque um ícone no mapa, com contagem de tempo até o natal, semelhante a preparação dos evento de chefe [...] Precisa
ser um baú e interface toda decorada do natal". O código fica em `petnatal.js` (`petXmasGift`) e no fim do `campo.css`.

- **Onde aparece:** o pino no mapa do vale, na mata vazia entre o Pico e o Vulcão; e a linha na Semana do Natal, em Eventos (na
  fronteira não há pino). Depois de pego, some do mapa e fica só em Eventos.
- **Os estados:** a espera (a contagem grande e as doze para espiar), o baú fechado, a abertura de 2 s (com "reduzir movimento",
  vai direto), a escolha e o resultado. Na virada da hora a tela muda sozinha (`petXmasTick`, pelo `opens_at`).
- **O clima não aparece antes de escolher** (pedido do dono). Uma linha diz que o clima, o entalhe, a qualidade e o conjunto são
  surpresa. No resultado, o cartão do item do baú mostra tudo.
- **Escolher é um grupo de rádios:** o cartão inteiro é o `label`, as setas andam entre as doze, e o detalhe abre no próprio
  cartão por CSS, sem redesenhar a lista. O botão fica preso no pé e pergunta antes, porque a escolha não volta.
- **A decoração:** a moldura é o papel listrado, igual nos dois temas porque é mídia; dentro dela, o papel do caderno.
- **Contagem em tela que se redesenha:** use `petXmasTimer`, que põe o número logo depois do desenho. Com o número dentro do
  HTML, o `patch` refaz o painel a cada volta e tira o foco de quem usa o teclado.

### Os berrantes de reforço e de comando

**Chamar reforços** aparece junto do time na Defesa em um muro. Abre o mesmo diálogo do Berrante, com o nível do muro
e o nível da volta no cabeçalho. A faixa do time mostra a meta e a ação **Dispensar reforços**. Quem foi chamado vê a
mesma faixa com **Tirar de lá**. Na Reunião, a Defesa tem os alvos do **Berrante de comando**. A mira da cena indica o
alvo do grupo enquanto o comando vale. O Ferreiro usa o chifre da família ao lado dos nomes completos.

### O bichinho (10/11/2026, pedido do dono, em três rodadas; a terceira em 11/11/2026)

- **Chat do Bichinho:** o atalho na cena e **Mais → Chat** abrem o mesmo diálogo estreito sem mudar a aba.
  No computador, o botão fica na ficha lateral. No celular, o ícone fica no canto inferior esquerdo.
  O contador de não lidas aparece junto ao botão e zera ao abrir. A conversa só aparece no diálogo.
  A resposta de uma viagem ou cuidado tem seu próprio balão e mantém o atalho à vista.
  O campo e a lista ficam fora do HTML que a cena atualiza, e o rascunho fica ao voltar de outra aba. Bichinho, lugar e
  chefão aparecem como menções sublinhadas, com o tipo na sugestão.
  **Mensagens recentes no topo:** o campo de envio fica logo acima da conversa. Quando entram mensagens novas,
  quem está lendo uma antiga continua na mesma linha. O chat de mesa do Loreforge (spec 074) serviu de referência
  para os avatares fora dos balões, com mensagens próprias à direita, as das outras pessoas à esquerda. Os balões usam preenchimentos rasos e o nome e o sprite do bichinho no envio.
  O histórico anterior ao registro de autoria usa um marcador neutro. Quem está sem ativo pode ler. Os avisos de Sistema aparecem no Diário, com texto e horário.
  **No celular**, a janela aproveita a altura disponível, com o campo acima da lista e o botão de fechar no topo.
  **Vinte por vez:** a página pede 20 mensagens e busca as anteriores perto do fim da lista (ou em "Ver anteriores").
  **Menção de item:** o atalho junto ao campo insere `%` e mostra as peças da conta, com ícone, nível, refino ou
  estrelas. A menção sublinhada abre um diálogo de leitura com o ícone, os dados atuais e os efeitos da peça,
  usando a arte e os componentes do baú. Se ela sair do baú, o diálogo explica que a peça ficou indisponível.
- **Mais → Changelog:** um painel com as mudanças em listas, agrupadas pela data da publicação, da mais recente à
  mais antiga. O seletor de Mais usa recuos menores a 320 px para manter as cinco opções visíveis. Sem bichinho
  ativo, a tela do ovo oferece Chat e Changelog junto do atalho da cena.
- **A Praça em pé** (30/11/2026; o dono mandou uma referência de cena de jogo de celular e aprovou o arranjo em quatro
  rodadas de proposta). Na Praça, a cena é um retrato de 300 de altura. No celular, os botões redondos ficavam soltos por
  cima da parte de baixo da cena (desde 22/12/2026, eles moram na barra flutuante), o lugar, a hora e a defesa ficam em cima, à esquerda, e o painel do
  bichinho fica preso embaixo da cena, largo e baixo (o nome, o nível, a experiência e as quatro barras). No computador,
  nada fica por cima da cena: ela fica na coluna da esquerda, e o resto vai para o cartão do lado, em cima dos cuidados.
  Os outros lugares seguem na faixa larga até virarem em pé, um de cada vez. A regra visual está na bíblia
  (`docs/bichinho-arte.md`, seções 4 e 7).
- **Os lugares pintados** (25/12/2026, no nosso tom). O canvas mantém o espaço da luta e os controles do Bichinho. A pintura usa
  376 × 600 pixels para 188 × 300 unidades, com o centro livre. As copas ficam translúcidas na frente dos personagens. Na Praia, a
  arrebentação ocupa o alto, com dois contatos no raso. A mancha com as cores do lugar cobre a carga. Reduzir movimento congela a água, o vento e a
  maré no primeiro quadro. Veja [a importação](cenas-modulares.md).
- **O largo da Praça** (02/12/2026). As duas entradas interrompem a borda de pedra no eixo da rosa dos ventos.
  Os quatro cantos chanfrados e o caminho da defesa devem caber no mesmo enquadramento em 320 px e no computador.
  O canvas tem 2, 4 ou 6 pixels por unidade, conforme o aparelho, para preservar as juntas das lajes e os detalhes das copas. As levas atravessam o eixo central entre os postos. O chefão de evento ou do Covil pisa na rosa dos ventos, com os defensores nas laterais.
  No intervalo sem troféu, o olhar segue um inseto que já está no jardim, a onda nasce no ponto em que a boca toca
  a bacia e a laranja sai do ramo quando o bichinho a alcança. O gesto e a volta ao posto cabem no tempo da defesa.
- **A Arena como a expedição** (23/11/2026, a sugestão #11 da caixa; refeita no mesmo dia, o dono: "A seleção de personagem
  tá ruim, deveria ser semelhante ao da expedição + um item na lista do personagem ativo, junto com um painel de status
  resumido" e "A visualização da arena [...] deveria ser semelhante à da expedição: clica no local + ver arena e aí aparece
  na área principal"). Antes, o ciclo tocava dentro do cartão do lugar e a escolha era uma fileira de botões "Mandar".
  - **O cartão da Arena** (`petArenaPickHtml`): "Quem luta" é a mesma lista do "Quem vai" da expedição (`.petopt
    .pettripwho`, uma marcada por `aria-pressed`, sem cor), com o ativo como o primeiro item e os moradores depois; cada
    um diz "o ativo" ou "morador do rancho", o nível e o estado ("Na areia agora", "Na expedição", "Dormindo"), e o DPS
    no canto, para comparar sem abrir nada. Embaixo, a **ficha de relance** do escolhido (`petArenaSheetHtml`, num fundo
    leve, sem vidro): três números grandes (vida, DPS e o poder, com "a cada N golpes", os `.petmetertile` do treino) e
    os pares das forças mais altas (com os itens), crítico, alcance, itens e build. Os números vêm do servidor
    (`arena_board.sheets`, a mesma conta da luta: `petarena.sheet`). A ação principal muda com o escolhido: **Levar
    Gota** (o ativo), **Mandar Lutador** (o morador), **Trazer Brasinha de volta** (`ghost`) ou desligada com o motivo
    embaixo (um lutador por conta, na expedição, dormindo). Ao lado, **Ver a arena** (`ghost`).
  - **A Arena na cena** (`petArenaOn`, como `petTripOn`): na Noite, a luta do ativo abre sozinha. O cabeçalho
    mostra as inscrições e o título do ciclo conta só quem entrou na luta. Acima de seis lutadores, as barras ficam abaixo da luta para ela caber no celular. Voltar vale pelo restante da Noite.
    Com ciclo em andamento, tocar na Arena no mapa também abre a luta. Como "Ver a arena", o toque esconde a `.petscene` e mostra o ciclo de agora
    no lugar dela (`#pet-arenaview`, a reprise `openArena(f, { host, at })`); sem ciclo, a areia vazia com a frase do
    porquê (`petArenaStill`). O alto do card diz "A Arena" ("Ao vivo" ou "Sem ciclo agora"), e o painel de baixo traz a
    faixa de quem luta com **Voltar para Gota**, os pontos de hoje, o placar do dia (`.petleague`), o "Como funciona" e o
    menu redondo. Tocar em outro lugar do mapa, ou no Voltar, devolve a cena.
  - **O lutador fora do cartão** (o dono, no mesmo dia): o morador na Arena tem **Ver a arena** na lista dos moradores do
    rancho (no lugar do Tirar, como o **Ver a viagem** de quem viaja), que abre o mapa na Arena e a Arena na cena; e a
    miniatura dele fica em cima do lugar Arena no mapa, como a de quem viaja (`petArenaResident`). O placar do dia mostra
    o nome de quem lutou (o morador, quando foi ele), não o do ativo da conta.
  - **Armadilha:** a reprise mede a largura do pai do canvas; a areia vazia fora do `.petarenalivebox` herdava o
    preenchimento do `.petlcd` e passava da borda. E o `.petmapcard` em grid precisa de `grid-template-columns:
    minmax(0, 1fr)`, senão um valor `nowrap` da ficha alarga a coluna além do cartão. Conferido em 390, 320 e 1200 px,
    nos dois temas, sem rolagem lateral.

As regras da arte (as medidas, as paletas, a luz, a animação, os efeitos e o checklist) ficam em `docs/bichinho-arte.md`;
aqui fica a história de cada tela.

- **O pedido do dono:** um bichinho virtual com outras pessoas, em pixels, com "interações com as
  pipeline colocando um pouco de rede neural". Virou a aba **Bichinho** do Início (`#/inicio/bichinho`): o mascote da
  conta, que nasce de uma pipeline. Os nomes e os bichos são do cardline: nada na página cita ou imita os jogos de onde
  veio a ideia.
- **A segunda rodada** (o dono testou e mandou a foto de um relógio com um mundo de pixels visto de cima): a telinha
  verde virou uma **cena** (`.petscene`, `#pet-scene`), com o chão do lugar, as árvores, a casa, e os bichinhos andando
  soltos. O que veio da referência: a vista de cima, o relógio e as moedas por cima da cena, o balão de fala e os botões
  redondos com ícone. O que não veio: os bichos e o mundo dela.
- **A terceira rodada** ("tudo visualmente tá muito igual... se ficar melhor pode puxar o visual pra 16bit"): o desenho
  passou a ser de 16 bits. O bichinho tem 24×24 pixels e vinte cores: a rampa do corpo (sombra funda, sombra, cor,
  claro e brilho, com as sombras puxando para o azul e o brilho para o amarelo), o enfeite, a barriga, os olhos e o
  contorno escuro embaixo e da cor do corpo em cima. São nove corpos, e os olhos ganham um claro em volta (sem ele, o
  olho escuro sumia no corpo escuro e na máscara). O cenário ganhou volume com a mesma luz (de cima e da esquerda), mais
  detalhe e a vida de cada lugar (borboletas, folhas, neve, brasas).
- **Cada cuidado tem a cena dele** (`PET_FX`): a comida aparece na boca e some a cada mordida, com o farelo (o que se
  toma inteiro, o guaraná e o açaí, tem `sip`: some de uma vez, as faíscas amarelas sobem e o balão é o raio); a bola quica
  e ele corre atrás; o cabo de guerra treme; no esconde-esconde, uma moita da cor do lugar brota na frente dele (`petScenery.bush`), ele
  some, espia por cima e pula para fora com um susto; os três potes trocam de lugar; o
  chão acende na dança; as almofadas voam; a mão faz cafuné; as estrelas do elogio; a pena das cócegas; os braços do
  abraço; o olho do olhar sério, as ondas da voz e a nuvem de chuva do castigo. No fim, o balão diz o que ele achou (o
  coração, a nota, a gota, a veia). O que vem do servidor é o `fx` da resposta: o tipo e o resultado (o gosto, se a
  bronca foi fraca ou forte), para a cena não contradizer a frase.
- **A vida à toa** (11/11/2026, pedido do dono): sem nada para fazer, cada bichinho escolhe uma atividade com os
  pesos que o servidor manda (`habits`: a personalidade, o elemento, o corpo, a criação e como ele está) e com o que
  existe no lugar (`PET_ACT_SPOTS`): explorar a estátua, cheirar as flores, cavar a horta, cochilar embaixo da árvore (só quem está no ponto de dormir, `pet.drowsy`; antes disso, o cansado senta),
  nadar no mar ou no laguinho, se esquentar na lava, subir na pedra, se esconder na moita, correr, treinar socos na pedra,
  sentar no banco; a ave voa, o fantasma flutua, o anfíbio pula. Às vezes chama outro bichinho (`PET_PAIRS`):
  cumprimentar, pega-pega, luta de brincadeira, cochilar junto, dividir um biscoito, dançar, e o sensível foge do
  valente. É só desenho: nada disso muda o estado. Na defesa, quando a rodada começa, cada um larga o que fazia e corre
  para o posto; depois que os monstrinhos acabam, voltam a ficar à toa. Com o "reduzir movimento", ninguém anda.
- **A personalidade na ficha** (`petPersonaHtml`): os até três traços fortes, cada um numa linha com o nome, o que ele
  faz sozinho e "forte" ou "médio" à direita (uma palavra, não uma barra: a barra de força é a do temperamento, logo
  abaixo), e uma frase sobre o quanto a idade já deixa agir. O que ele fez sozinho aparece no diário, como o resto.
  Quando o teimoso empaca, a cena mostra o balão da veia e ele tremendo no lugar.
- **O gacha** é um diálogo em passos (`petDerive`): a pipeline (uma linha por pipeline, com quantas cartas o cardline
  escolhe e quantas ficam de fora), depois a chance de cada raridade numa linha (`role="status"`), o nome e **Derivar**.
  A pessoa não escolhe as cartas (pedido do dono): elas aparecem na revelação ("Nasceu de Mulan e Elsa"). A revelação (`petReveal`) é o canvas do visor: o ovo balança três vezes,
  racha, o clarão vem na cor da raridade (a cor é mídia aqui, como a cena) e ele aparece com as faíscas; o título diz o
  nome, a raridade e as estrelas. Na página, a raridade tem a cor dela (veja "A raridade com cara própria").
- **O painel Bichinhos** (`petBichosHtml`, 23/11/2026, sugestão #10 da caixa: "soltar e aposentar levam ao mesmo
  salão, e a página não diz o que cada um deixa"): a gestão que morava em quatro lugares (Mais → Reserva, o rodapé do
  Diário, Mais → Salão e os Moradores) virou um painel só no Rancho (Lugares → Mapa → Rancho, embaixo dos Itens do
  rancho). Uma linha de contas em cima ("1 ativo · 5 trabalhando · 3 descansando · 69 no salão") e os grupos na ordem da
  vida, cada um com o título em versalete (`kvHead`), para quem é quem se ler de relance:
  - **Ativo:** o nome, o nível e o elemento, **Mudar o nome** (texto, embaixo do nome) e **Despedir** (texto vermelho)
    no fim da linha. A ação mais cara do jogo fica longe do Mudar o nome, e no celular a linha do ativo não quebra
    (`.petwho`); a confirmação diz o que ele deixa (cristais, linhagem, herança, volta rápida).
  - **Trabalhando** ("5 de 5"): os moradores com o ofício, o nível e "deixa N cristais"; **Tirar** (`ghost`) e
    **Despedir**. Quem viaja ou está na Arena mostra onde está e **Ver a viagem** ou **Ver a arena**, sem despedir.
  - **Descansando na reserva:** o nível, o corpo, o elemento e o que deixa, com o cristal (`.petleaves`): "deixa 1
    cristal" ou "não deixa cristais"; **Trazer** e **Pôr para morar** (`ghost`, quando há vaga) e **Despedir**. Com mais
    de cinco, os de baixo dobram em "Mais N na reserva".
  - **Novo monstrinho** ("8 de 12 na reserva": os moradores também ocupam a reserva): **Derivar um monstrinho**, a ação
    principal do painel.
  - **Salão:** os cristais no chip, a conta ("4 viveram · 65 saíram no nível 1"), **Fundir dois bichinhos** à vista e o
    resto dobrado em "Ver o salão e a herança" (a linhagem, a herança, a volta rápida e os 12 últimos que viveram). Quem
    se despediu no nível 1 sem morrer (o ovo do gacha) não vira linha: o servidor só conta (`pet.hall_eggs`), e a lista
    termina em "e mais N que saíram no nível 1, sem viver", para o salão não virar uma lista de ovos.
  - Um **Como funciona** no fim, com a regra da reserva, dos moradores, da despedida, da herança e da fusão.

  Mais ficou com Diário e Álbum. Os `?aba=reserva`, `?aba=salao` (e `?aba=bichinhos`) dos avisos abrem o Rancho no mapa
  do vale e rolam até o painel (`petRanchOpen`). Sem bichinho ativo, o painel aparece no lugar do ovo (sem o grupo
  Ativo); sem reserva nem pipeline, o ovo do rancho vem antes e o painel só mostra o salão. No perfil de outra pessoa
  continua só o salão (`petHallHtml`), sem ações.
- **A comida tem desenho** (`petFoodImg`, pintada): na lista de comer e na loja, à esquerda do nome. É o que
  faz uma comida ser lembrada. A rara tem a luz do elemento dela no desenho e a palavra "rara", "épica" ou
  "lendária" à direita, numa pílula na cor da raridade (`petRarChip`), junto do gosto.
- **O equipamento aparece no corpo** (11/11/2026, pedido do dono: "o item que estiver usando precisa refletir
  visualmente"): cada item muda o contorno do bichinho, não só a cor de dois pixels. O gorro e o elmo cobrem o alto da
  cabeça e passam um pixel de cada lado (e tiram as orelhas e o enfeite, que ficariam por cima); a coroa tem as pontas;
  os óculos têm o aro em volta de cada olho e as hastes, e a viseira é uma faixa de lado a lado; o lenço, o cachecol e
  a capa saem do corpo (a ponta, o rabo que balança, a capa que abre até o chão); o amuleto pende da corrente em V; as
  luvas e as botas são maiores que a mão e o pé, e quem não tem braço ganha bracinhos para segurar as luvas. O épico e
  o lendário soltam pontinhos na cor da pedra, subindo em volta dele na cena. Um teste garante que todo item, em todo
  corpo, tem pelo menos seis pixels nas cores do equipamento.
- **A raridade, o jeito e a história no corpo** (11/11/2026, pedido do dono: "pode fazer tudo de aparência"): uma coisa
  a mais por estrela, sempre na cor da raridade (as mesmas de `PET_RARITY_GLOW` na revelação: verde, azul, roxo,
  dourado), para a pessoa aprender a ler de longe: as pontas das orelhas e da cauda e as pintinhas dos ombros (incomum),
  os espinhos dos ombros (raro), os olhos acesos (épico; piscam mais forte de tempos em tempos, `petGlowPal`) e, no
  lendário, os olhos de ouro e a auréola boiando em cima da cabeça (`PET_RARITY_FX`, só com o movimento ligado). Na
  cena, o raro solta uma faísca azul de vez em quando e o épico e o lendário, pontinhos subindo. O jeito (a orelha
  caída, a mancha escura em volta de um olho, o dente, os olhos de duas cores) e a história (as cicatrizes rosadas, a
  barriga, o magrinho, os pelos brancos do veterano, a medalha com a fita no peito) são do desenho (`petart`), em cores
  próprias da paleta, que passou de 20 para 29 cores (`PET_IDX` vai até 35). A cor da arte da carta de origem entra no
  enfeite, e o enfeite do segundo elemento continua ganhando dela (o segundo elemento é progresso).
- **Os poderes** (11/11/2026, pedido do dono: "poderes com animações de acordo com seus elementos"): cada elemento tem
  o seu desenho (hoje a pintura do `petMagic`, `docs/magias-producao.md`), em pixels, na luz dos monstrinhos (`PET_EL`): o clarão e as línguas de fogo da
  Labareda, a crista da Onda que corre para a toca, os ramos do Cipó brotando do chão, o raio da Corrente (cai do céu ou
  sai do bichinho e salta de um monstrinho para outro), o anel de runas e o olho da Maldição, a rachadura, as pedras e a
  poeira do Tremor, o anel da Estrela. Na defesa, o efeito que fica aparece em cima de cada monstrinho enquanto dura
  (`petMagic.mark`: as chamas, as gotas, o cipó nos pés, as estrelinhas girando, a marca roxa, a rachadura branca).
  À toa ele treina o poder na frente dele (`PET_ACTS.poder`); na luta, o golpe especial vira o poder, animado em cima
  do outro, e a frase diz o nome ("soltou o poder Corrente").
- **O golpe de todo dia e o poder grande** (11/11/2026, o dono achou os poderes "singelos" e pediu o ataque básico
  elemental): o golpe voa do bichinho até o monstrinho com o desenho do elemento (`PET_SHOT_FX`: a bola de fogo com
  fagulhas, a gota com o brilho, a folha girando, o raio que acende de uma vez, a bola de sombra com fumaça, a pedra em
  arco) e acerta com o dele (`PET_HIT_FX`); o crítico é maior. O poder ficou grande e demora mais (1,3 s): a coluna de
  fogo de uns 55 pixels, a onda de uns 34 que corre para a toca e enrola a crista, os cipós grossos que rasgam o chão,
  os raios caindo do céu, o poço de sombra com o olho grande, os espinhos de pedra subindo pela rachadura, a estrela
  de oito pontas. Antes de soltar, ele junta a força (`petCharge`), e a cena treme e clareia na cor do poder
  (`PET_SCREEN`, `petScreen`; no combo, mais forte). Com "reduzir movimento", nada treme nem clareia.
- **Os combos:** os feixes de quem soltou junto até o ponto, os dois poderes maiores e o anel nas duas cores
  (`petComboFx`), e o nome embaixo da cena por quase dois segundos ("Combo: Vapor!", `petBanner`, na mesma pílula da
  linha da defesa, `#pet-hud2`). À toa, dois bichinhos perto podem fazer o combo também (`PET_PAIRS.combo`). Na ficha,
  o painel "Poder" diz o que ele faz e lista o combo com cada elemento, com quantas vezes ele já fez; na defesa, cada um
  do time mostra o nome do poder, e um ponto marca as rodadas que tiveram combo.
- **A experiência** (11/11/2026, o dono: "precisa ter uma barra visual de experiência, ainda não entendi bem como ela
  sobe"): a barra fica embaixo das quatro barras do cuidado (`petXpHtml`), com o nível em negrito e, do lado, quanto
  falta e em que nível vem a próxima fase. Usa a mesma barra fina das forças (`.petstatbar`), sem cor de destaque. O
  que dá experiência fica escrito na ficha, na linha da fase, com os números de verdade (vêm do servidor, `level.xp`).
  Na cena, o "+3 XP" sobe do bichinho em letras de pixel com contorno (`petText`, as letras `d0`…`dN` de
  `PET_GLYPHS`), e o nível novo solta estrelas douradas e põe "Nível N!" na pílula de baixo (`petXpWatch` compara a
  experiência de cada resposta com a anterior).
- **Os ícones das escolhas e a escolha única** (16/11/2026, o dono: "gostei desse estilo archer… mas precisa ter de
  tempos em tempos escolhas únicas, que não volta a opção; cada escolha precisa ter ícone ou alguma identidade
  visual"): cada talento e cada escolha única tem um desenho (desde 29/12/2026, um ladrilho pintado, `petMagic.icon`, em 48, 38
  ou 24 px, nunca no meio) com o fio na cor da raridade (`petSkillBadge`, `.petskill`; o comum cinza, o raro azul, o épico roxo,
  a escolha única dourada com brilho) e o grau no canto da mini Ficha. **A escolha única** fica num cartão dourado
  (`.petunique`) com o título do grupo ("O jeito de lutar") e três botões grandes (`.petuniqueopt`, lado a lado no
  computador e empilhados no celular). A confirmação (`ask`) diz quais opções ficam para trás. Embaixo da barra de nível,
  o link "Escolha única: …" abre a subaba Talentos. **O caminho** (`petRoadHtml`, `.petroad`) lista os próximos seis
  níveis que trazem alguma coisa, com a pílula do nível à esquerda e o que vem em cada marco ao lado.
- **O mapa dos talentos** (23/12/2026; o dono: "Vamos repensar somente a interface da parte de talentos... principalmente pra web
  as pessoas não tão gostando". Viu duas opções, A o mapa e B as trilhas, uma tabela com um talento por linha, e escolheu a A).
  Antes, a tela mostrava um galho por vez em cartões iguais, abria num talento já completo mesmo com pontos livres, escondia as
  travas de 20 e 40 pontos dentro do detalhe e deixava a habilidade e as escolhas únicas longe da árvore. Agora (`.ptal`,
  `petTalentsHtml`):
  - **os quatro galhos lado a lado** (`.ptal-col`), cada um com a cor no alto e a **régua do galho**: a barra dos pontos com cada
    pedra-chave no ponto em que abre. No celular (até 760 px do painel), os altos viram o seletor e aparece um galho por vez;
  - **o talento é uma janela** (`.ptal-win`), como na carta: a cor cheia da raridade quando já tem ponto, de papel quando não tem.
    Embaixo, a barrinha dos nove passos. O selo **+** em âmbar é só onde dá para gastar agora, e a estrela é o completo;
  - **o detalhe fica à direita** (embaixo no celular), com a trilha, o efeito de hoje, os números da Ficha em colunas com nome
    ("hoje" e "depois") e o que fazer agora. A tela abre no talento mais adiantado em que dá para gastar;
  - **a trilha dos nove passos** (`.ptal-trail`): um trilho que enche até onde ele foi, com os graus em paradas quadradas, os
    atributos em losangos (o valor e o atributo escolhido embaixo) e a estrela da escolha única na chegada. O próximo passo é o
    maior e o único em âmbar. A primeira versão era uma fila de caixas, com grau e atributo quase iguais, e o dono: "essa parte
    eu ainda acho que dá pra melhorar";
  - **o rascunho:** os pontos se põem e se desfazem à vontade, e o **Confirmar** grava todos depois de uma pergunta só (antes, cada
    toque gastava na hora). No celular, os botões ficam no detalhe. O servidor recebe um pedido por ponto, e o mapa mostra
    "Gravando 3 de 12…". As travas do rascunho repetem as do servidor (`petTalentModel`), e o `tests/test_pet_talentos_mapa.py`
    compara as duas: mudou uma trava no `pettalents.py`, mude lá também;
  - **a habilidade** fica embaixo do detalhe: tocar mostra o que ela faz, e "Usar" troca. **As escolhas únicas** ficam numa linha no
    pé do mapa, e a oferta aberta vem logo no alto, antes dos galhos;
  - a partir de 1600 px, só o painel dos talentos cresce (até 1720 px): a cena e o topo ficam do tamanho de sempre.
- **Escolhas únicas e refazer:** a oferta mostra as três opções e pede confirmação. No histórico, as que ficaram
  para trás aparecem riscadas (`.petlost s`). O refazer está no `docs/bichinho-talentos.md`.
- **O campo de treino** (12/11/2026, o dono: "o local de treino precisa ser um lugar"): a pintura é a de um dojo com o terreiro na
  frente (`docs/cenas/campo/`), e cada força tem um canto, que é o mini jogo dela de verdade: o tronco de socos (`smash`), as barreiras
  na pista de giz (`hurdle`), a macieira com a cesta (`fruittree`), as quatro placas da memória, que acendem uma de cada vez (`tiles`),
  os alvos (`shieldwall`) e o lago (`pond`). Depois do treino ele aparece no canto da força (`petAtStation`) e faz o exercício dela antes
  do confete (`PET_DRILL_FX`: as lascas, a poeira, a fruta caindo, a lâmpada, a pedrinha que ele apara, as bolhas). O campo não tem
  defesa (só os lugares de `PET_OF` têm). Na aba Treino, a primeira linha diz onde ele treina, com quem e o que ele faz parado
  lá. A pílula do lugar usa o nome curto (`scene.short`: "Campo · Sol"), porque o comprido cortava no celular.
- **O mapa dos lugares** (12/11/2026, o dono: "os lugares precisam ser um mapa"): a aba Lugares abre com o mapa
  (`petmap.js`: a pintura de `docs/cenas/mapas/vale` e, a cada quadro, o que mexe nela: a água, a lava, a fumaça, as aves, o
  tempo de cada lugar num desenho miúdo com contorno, o anel vermelho do chefão de evento e a rota pontilhada da expedição).
  A posição de cada lugar fica em `PET_MAP`, em pixels da pintura (324 × 288), e vira fração da caixa, então o mapa cabe em
  qualquer largura. **Os lugares são botões HTML por cima do desenho**
  (`petPinsHtml`, `.petpin`): a pílula escura com o nome (a escolhida fica branca, `aria-pressed`), o número de
  bichinhos dos outros e a bolinha vermelha do chefão; o seu bichinho fica em pé em cima de onde está, pulando devagar
  (parado com "reduzir movimento"). A área de toque passa da pílula (`::after`). Os da beira do mapa se alinham para
  dentro (`.l`, `.r`). No celular estreito a pílula fica menor e as horas das expedições vão só para o cartão. **O
  cartão** (`petMapCardHtml`) fica embaixo do mapa: a miniatura do lugar, o nome, o tipo, o texto, as linhas do que tem
  lá e a ação principal (**Ir para a praça**, `.btn`; na expedição, **Mandar**; no campo onde ele está, **Abrir o
  treino**, `ghost`). Desligado, o motivo vem escrito embaixo (dormindo, na expedição, sem energia).
- **A fronteira** (16/11/2026, o dono: "áreas travadas do mapa que só libera em determinado nível, com monstros
  diferentes"): o mapa ganhou um seletor em pílulas no topo (`.petmapview`: **O vale** | **A fronteira · 3 de 5**) e um
  segundo terreno (`docs/cenas/mapas/fronteira`, `PET_MAP2`): a geleira no alto à esquerda, a cidadela numa ilha nas nuvens, o pântano
  à esquerda, as dunas à direita, o abismo embaixo e, no meio, o portão de volta ao vale, com as trilhas saindo dele. Sem
  escolha, o mapa abre no de onde ele está (`petMapView`). O lugar fechado fica embaixo de uma névoa que passa devagar e deixa ver o
  vulto dele (`PET_MAP_FOG`), e o pino dele leva o cadeado e "nível 30" (`.petpin.locked`); o aberto e ainda não visitado leva um "!"
  dourado (`.petpinnew`). O cartão do lugar diz o que tem lá (os monstrinhos e o chefão), "Abre no nível 30: Rale está
  no 22 (faltam 8 níveis)" e o botão apagado **Abre no nível 30**. Cada lugar tem a cena dele (`docs/cenas-modulares.md`), os dez
  monstrinhos (`docs/cenas/monstros/fronteira.png`) e os cinco chefões (`docs/cenas/chefes/`).
- **O mapa repintado** (25/12/2026, o dono: "precisa da uma geral no mapa do jogo"). Os nomes ficam embaixo do marco de cada lugar, no
  chão em que quem está lá pisa, e nenhum encosta no outro em 320 px. O cartão do lugar mostra um canto da pintura dele, e o da
  expedição, o canto do destino e o do guardião. O desenho do tempo fica ao lado do nome, nunca em cima.
- **Os itens do rancho** (12/11/2026, o dono: "o seu rancho pode ter itens (gacha) que você coloca lá pra customizar"):
  cada um tem o desenho dele (`petRanch.draw`, a partir do pé, com o que mexe: a chama do braseiro, o peixe do aquário,
  a água da fonte, o balanço, a nota da caixa de música, as faíscas do para-raios e da árvore encantada, as estrelas do
  observatório). Na cena do rancho, os postos ficam em lugares fixos (`PET_DECOR_SLOTS`, longe da casa, do poço, da horta
  e do laguinho; as coisas soltas do cenário não ficam em cima), e à toa ele usa o item da atividade (`use`: dorme na
  cama, brinca com a bola, come no comedouro, se molha na fonte). No mapa, o Rancho tem os atalhos **Bichinhos**,
  **Itens** e **Sugestões**. Cada atalho abre um painel por vez. O atalho aberto (`aria-expanded`) usa o mesmo
  contraste dos filtros selecionados (`aria-pressed`) nos temas claro e escuro. Em **Itens** (`petHomeHtml`), os lugares ficam numa
  grade de cartões (`.petslot`: o desenho, o nome e as estrelas; o vazio tracejado;
  o que ainda não abriu diz com quantos itens abre), tocar num lugar escolhe (`aria-pressed`) e mostra o item com
  **Guardar**, o que tudo junto faz por ele, a máquina (o desenho dela, as chances e os botões: **Abrir a cápsula
  grátis** como ação principal quando há, senão **Girar: 80 moedas**) e os guardados com **Pôr** (ou **Pôr aqui**, com um
  lugar escolhido). **A cápsula** (`petCapsule`) segue a revelação do gacha: a manivela gira, a cápsula cai e quica, abre
  no clarão da cor da raridade (as mesmas de `PET_RARITY_GLOW`) e o item aparece em uma vez e meia, com o que ele faz;
  com lugar livre, **Pôr no rancho**. O seletor **×1 / ×5 / ×10** (`.petspins`, 23/12/2026) escolhe quantas abrir de uma vez:
  o preço do **Girar** acompanha, e a **Grátis** abre até as que tem. Com várias, o clarão é o da melhor e depois vem a grade com tudo
  o que saiu (`petCapsuleGrid`), cada uma com **Novo**, **Subiu**, **+1 cópia** ou as moedas de volta.
- **O chefão de evento** (12/11/2026): ele fica grande no fundo do lugar (o monstrinho chefão em dobro, balançando),
  com a barra de vida em cima. Cada combo manda um raio grosso até ele, com o dano em letras de pixel. O Mapa mostra o
  terreno e uma chamada curta para o encontro. Selecionar o lugar do chefão abre o cartão (`petEventHtml`) com o retrato,
  a hora de saída, a vida, a sua contribuição e as ações disponíveis. O **i** do título explica o evento. Os chips de fase, fraqueza e mecânicas usam os ícones do jogo e mostram o efeito ao toque.
  O placar completo e as regras abrem ao toque. Os atalhos da cena, do nível e do Covil selecionam o lugar no mapa.
  A vida dos chefões usa nove camadas, inclusive na defesa e na Rainha das Doze. A cor por baixo é a próxima barra.
  A contagem inclui a barra em uso. Na Rainha ela atravessa as trocas de cabeça. A fase continua seguindo os terços da vida total.
- **O clima** (12/11/2026): o tempo do lugar é desenhado por cima da cena (`PET_WEATHER_FX`: a chuva em riscos, a
  tempestade escura com relâmpago, os flocos de neve, as faixas de névoa, o calor que ondula, os riscos do vento, as
  sombras das nuvens, os raios de sol) e aparece na pílula do lugar ("Praça · Chuva"). Quem não gosta do tempo treme
  parado de vez em quando e mostra a gota; quem gosta mostra a nota. Com "reduzir movimento", só fica a cor do tempo.
- **As expedições** (12/11/2026): o painel fica na aba Lugares, entre a defesa e os lugares (`petTripsHtml`): as três,
  com o que rendem, as horas que levam para ele (já com a personalidade) e a energia, e **Mandar** (`ghost`). Longe, o
  painel mostra para onde ele foi, quando volta e uma barra do caminho; ele some da cena (`petCast` não o põe), os
  botões do cuidado ficam desligados e a frase de baixo diz quando ele volta.
  No mapa, o prêmio de remédio usa o mesmo ícone da feira. A sala e a trouxinha mostram esse ícone quando ele é achado.
- **Os laços** (12/11/2026): o painel "Laços" da ficha (só do dono) lista os parceiros, com o nível do laço num
  `kindchip`, e os rivais, com o placar. Na cena, o parceiro perto do seu ganha de vez em quando um coração entre os
  dois, e o rival, a veia; à toa, os rivais se provocam (`PET_PAIRS.provocar`: a cara brava, o pé batendo e a veia) e os
  parceiros se cumprimentam e fazem combo mais vezes. O combo de parceiros põe o nome dos dois na pílula de baixo.
- **O estilo comprado** (12/11/2026; desde 03/12/2026, o que fica em volta e o rastro): o ateliê da feira lista os baús
  maiores, "Em volta" (as auras e as asas) e os rastros, cada linha com o desenho e o botão do preço. O baú é a pintura dele
  (`petChestImg`), e o rastro, três marcas dele (`petTrailImg`). A aura aparece no **próprio bichinho**, num quadrado de 80 px
  (`petVeilImg`, `.petveilimg`, 28/12/2026): quem compra vê como ela fica nele. O botão diz o preço, **Usar** ou **Tirar** (`ghost`). A tinta e o chapéu saíram (o dono: "nos novos bichinhos isso
  não ficou legal"), e com eles a prévia do bichinho em cada linha. O rastro é desenhado pela página atrás dele
  (`PET_TRAIL_FX`, só com o movimento ligado; o padrão está na bíblia de arte, seção 8).
- **As formas raras** (12/11/2026): o desenho de cada uma é do `petart` (`_rare`, `_rare_face`), do adulto em diante,
  feito de peças que leem de longe (asas, barbatana, cauda de peixe, coroa, esferas, manto, placas, punhos, o terceiro
  olho). Na ficha, a linha "Forma rara" diz o nome e o que ela é; o nome dela também substitui a forma comum nas linhas
  da lista. O álbum fica na aba Álbum (`petAlbumHtml`), separado por elemento (19/11/2026, pedido do dono): o título
  de cada um com a bolinha da cor dele (`.petaldot`) e o placar no `kindchip`; as achadas com a combinação e quem
  despertou; as que faltam juntas numa linha esmaecida ("??? · ???"), para ser uma coleção a descobrir; o bichinho que
  ainda cresce (o de agora e os da reserva, com a pílula "agora" ou "na reserva"), com o que já saiu e o que ele seria
  hoje, e o aviso quando essa combinação já foi tentada; e, embaixo de "Já tentadas: N de 24" (`.petalbumsub`), as
  combinações dos que cresceram, com quem e se deu forma rara. O elemento do bichinho de agora vem primeiro.
- **O ritmo de cada um** (`habits.rhythm`): de quantos em quantos quadros ele pisca, quanto dura cada respiração, o
  passo e o pulinho ao andar. Os bichinhos dos outros também piscam (eles vêm com a pose `blink`).
- **O equipamento** fica na aba Itens (`petGearHtml`). A grade tem seis lugares do corpo e a Relíquia. Cada botão
  mostra o ícone na moldura da raridade, o nome do lugar e o nível ou as estrelas. O lugar vazio tem o desenho
  apagado e a borda tracejada. A soma do poder e das forças vem abaixo da grade, seguida dos **Equipamentos salvos**,
  com destaque para peças que saíram do baú. Os efeitos únicos mostram o efeito principal e o nome da peça.
  Abra o efeito para ver o contexto, a ressonância e a história. **Recursos** abre a lista completa e mostra
  moedas, pó e cristais mesmo recolhido. No corpo, as peças vestidas aparecem no material da mais forte (`pet._art`, `kinds`).
- **O baú** abre em um diálogo (`.petchest`). A carteira em ícones fica no topo. "Desmontar vários" divide a linha
  com Lista/Blocos. Os oito botões de lugar usam ícones, nome acessível e título ao passar o mouse. Cabem em duas
  fileiras em telas estreitas. **Quem veste** escolhe o destinatário de **Usar** entre o ativo e os moradores.
  **Conjunto** filtra as peças, mostra o número de opções por conjunto e tem um botão para limpar a escolha.
  Os dois reaproveitam o menu vertical do cardline (`.fieldbtn.menusel`). Ao abrir por um lugar, o item vestido aparece
  antes dos outros. **Refinar** na peça equipada faz a ação. Se houver risco, confirma a chance, o custo e a proteção.
  Tocar no nome ou na seta abre as ações (`aria-expanded`), com ícones à esquerda e botões alinhados à direita.
  **Elevar** fica visível nas peças comuns a lendárias mesmo quando falta combustível. A linha explica o que serve.
  **O que falta** (09/12/2026, o dono: "o jogador deveria saber de alguma forma qual recurso que tá faltando"): na
  linha do custo de cada ação, o recurso que não dá fica em vermelho (`.petlack`, `--down`) com o quanto tem ao lado
  ("150 de pó (tem 10)"), para não depender só da cor. O botão rápido de Refinar diz o que falta na dica.
  Na peça equipada, o conjunto mostra em negrito quantas peças de quem veste estão em uso. Nos detalhes, pontos
  separam as faixas de 2, 4 e 6 peças no mesmo fluxo de texto, e os títulos das faixas ativas ganham contraste.
  **Desmanche automático** (`.petchestauto`, a sugestão #88) fica logo abaixo de "Desmontar vários": ligado ou desligado, e **Configurar**.
  No lote, **Marcar pela regra** traz quantas há na vista de agora, segue os filtros e tem o mesmo **Configurar** ao lado.
  **O painel da regra** (`.petchestrule`) ocupa o diálogo do baú: as raridades em três botões (`.petrulechips`, `aria-pressed`), o nível e
  quantas guardar em menus, e **Mais opções** dobrado, com o conjunto e os tipos de peça. A última raridade e o último tipo não se desmarcam. A cada escolha, a prévia
  (`.petruleseen`, `role="status"`) diz quantas peças a regra marca, o que elas pagam e, em **Ver quais**, os nomes. O interruptor do automático vem por último,
  e ligar pede confirmação. Do lote, salvar volta com as peças marcadas. Na ficha do baú do lugar, o que virou pó vem separado por
  motivo: o baú cheio ou o desmanche automático.
  Desmontar pede confirmação. Os blocos exibem nível e refino em valores separados ou as estrelas da relíquia. A regra do refino
  fica no fim. A seta verde ▲ (`.petup` e `.petchestup`) compara o nível no mesmo lugar para quem foi escolhido,
  contando também lugar vazio. A bolinha da cor do corpo indica quem veste a peça (`.petchestworn`, `.petwhodot`)
  e acompanha o nome no seletor e na lista. O bloco também informa quem veste no `title` e no `aria-label`.
- **A defesa dos lugares** acontece na própria cena (fora do rancho): as rotas da pintura, que são camadas invisíveis (`routes`, na
  receita de cada lugar; as coisas dele ficam longe delas), a toca, a trilha ou a água de onde os monstrinhos saem, a
  casa do outro lado (o relicário do Primeiro Ovo, que pisca quando um chega; a luz desce na janela do pilar e a casca racha com as vidas), e os bichinhos do time
  parados nos postos, batendo (a pose de ataque e o golpe voando até o alvo, na cor do elemento). Cada monstrinho tem a
  barrinha fina de vida em cima só depois de apanhar. A linha de baixo da cena (`.pethudlow`, a mesma pílula escura do
  topo) diz o nível e as vidas e, no fim da rodada, se passou. A página só reprisa o que o servidor simulou, no tempo
  dele.
  Na caça, `vivos/limite` na pílula e no cartão lateral muda conforme os monstros entram ou caem. Só a fração fica
  vermelha quando passa do limite. Na cena, o vermelho tem fundo escuro para manter o contraste com o cenário.
  O contador acompanha os avisos de combo e, no fim, mostra a contagem usada no resultado.
  Os monstrinhos são pintados na mesma grade da cena e ocupam a mesma caixa de 28 unidades do caminho.
  Confira o contorno e o rosto também na miniatura de 48 px. A bíblia de arte reúne as referências e as poses de cada um.
- **O painel da defesa** abre a aba Lugares (`petDefenseHtml`): o recorde (e, segurando, por que e como empurrar o muro),
  o time, as últimas rodadas em pílulas (a que não passou com `--down` de fundo leve: é o único vermelho, e diz
  "não passou" no `title`), os monstrinhos com o desenho (os que ainda não apareceram, apagados, com o nível em que
  chegam) e as regras numa nota. O que rendeu enquanto a pessoa estava fora não é mais uma frase: fica no caixote
  do lugar, na cena (os baús do lugar, 24/11/2026, `docs/bichinho-arte.md` seção 7), e o toque nele abre a ficha. Cada
  lugar da lista diz o recorde de lá.
  A rodada especial e a próxima aparecem na ficha pelo nome, com o efeito e a estratégia em texto. Na reprise, a bolha
  dos escudos dura até o segundo acerto e os pontos mostram quantos faltam. No protegido, a bolha de imunidade permanece;
  a barra mostra a recuperação do chefão regenerativo.
- **Na ficha de recompensa**, a linha de cada equipamento que pode ser desmanchado tem uma caixa já marcada, à
  direita. Tocar na linha muda a marcação. **Desmanchar selecionados** habilita com pelo menos um item marcado,
  e a confirmação soma as moedas e o pó desses itens. As peças desmarcadas continuam no baú e na ficha.
- **O brilhante** é "Brilhante" na linha do nome (e nas listas) e as faíscas em volta dele na cena (uma cruzinha que
  acende e apaga, a cada cinco segundos). Fora da cena, nenhum brilho nem cor.
- **A cena é mídia**, como a imagem de uma carta ou o story: as cores da pintura do lugar (`docs/cenas/`)
  e as da pintura do bichinho (`docs/cenas/bichinhos/`) são conteúdo e não usam os tokens. É igual nos dois temas; de
  noite (das 19h às 6h) ela escurece sozinha. Fora da cena, nada ganha a cor do elemento (o elemento é uma palavra).
- **Pixel inteiro:** a cena de cada lugar tem 188 × 300 unidades e ocupa a largura da caixa. A tela dela tem sempre um número par de pixels por
  unidade (2, 4 ou 6, `petSceneDensity`), porque a pintura tem dois: com número ímpar, um pixel sai grosso e o vizinho, fino, e tudo parece
  serrilhado (o dono viu nos bichinhos, 28/12/2026). O navegador só encolhe essa tela, sem `pixelated`. O `image-rendering` é herdado: quem está
  dentro de uma caixa `pixelated` precisa dizer que não é. A sala da expedição, de 108 de altura, amplia 2 ou
  4 vezes, com `image-rendering: pixelated`. O mini jogo (88×60) amplia de 2 a 4 vezes, o que couber no
  diálogo; a arena da luta (72×32), 3 ou 4. A miniatura do bichinho tem 48 px, 36 na faixa do celular e 32 no alfinete do mapa, e é encolhida
  uma vez só, da pintura (`petRig.still`): encolher duas vezes borra.
- **O bichinho grande** (a ficha, a capa) é a pintura inteira, no tamanho exato da caixa (`<pet-portrait>` e `petwhole.js`, 29/12/2026): ampliar a pele da
  cena oito vezes o deixava distorcido, nas palavras do dono.
- **O bichinho na cena** tem quatro pixels por unidade, o dobro do chão, onde a tela mostra (`petSceneDensity` de 4 em diante). Uma tela de medida fixa que
  o desenha (a abertura do ovo, o desfecho da Rainha, a luta antiga) passa por `petSharp`, que dá a ela os pixels do aparelho.
- **Desempenho:** cada quadro do bichinho é montado uma vez a partir do esqueleto e guardado (`petRig`, com um limite de quadros na memória), e a pintura do lugar já vem pronta no atlas
  (`petscenery.js`). Depois é só copiar: a cena roda a 8 quadros por segundo sem pesar no celular.
- **Por cima da cena** (`.pethud`, `.pethudchip`): o lugar, a hora e as moedas, em pílulas escuras com texto branco
  (`rgb(12 14 24 / .62)`), a mesma regra do texto sobre foto: o token de texto some no chão claro. As moedas são um
  botão (abre a loja), com a área de toque aumentada por `::after`.
  O que entra depois no alto da cena (uma faixa de vida, uma barra) não passa por cima da coluna da direita: embaixo das
  moedas fica o chip dos objetivos (`2/3`, até 64 px). As barras da Reunião dos Filhos (02/12/2026) ficam na segunda
  fileira, da beira esquerda até 76 px antes da direita; no celular (até 600 px), só a marca de cor e a barra, sem o
  nome, porque a fileira com o nome descia até a cabeça dos chefões. O desenho dentro da cena que fica no alto (a vida em
  cima da cabeça de um chefão) mede as pílulas e as barras (`petReuCovers`) e desce até passar delas.
  A faixa do chefão de evento fica no meio com 84 px livres de cada lado, pelo mesmo chip. Escolher na própria cena (o
  foco da Reunião): um botão transparente em cima de cada chefão, de 44 px ou mais, do meio do corpo ao pé (longe das
  pílulas do topo, para não roubar o toque delas), com a marca desenhada na cena (a seta) e uma pílula embaixo à direita
  que diz o estado e desfaz ("Escudo ×" volta ao Automático); o nome do combo embaixo à esquerda encolhe para caber.
  Na Reunião solta (03/12/2026), os chefões andam: o botão de cada um vai junto, do alto do corpo ao pé (`petReuTapsMove`,
  sem refazer o HTML, para o toque não se perder). Na Praça em pé, no celular, a pílula do foco sobe para logo abaixo do
  chip dos objetivos (embaixo fica o menu redondo), e a linha da luta desce para baixo das três barras do topo.
  A arrumação dos postos da defesa (02/12/2026, o dono) segue o mesmo jeito: a pílula "Postos" (embaixo à direita; na
  Praça em pé, abaixo das pílulas do topo, porque embaixo fica o menu redondo) abre um anel em cada posto, com o número
  (40 px ou mais: no Forte, no celular, os postos ficam a 42 px um do outro), e a barra de quem vai mover, com o seu
  marcado. Tocar no anel leva quem está marcado; depois da troca, a marca volta para o seu. "Pronto" fecha.
- **No baú da Reunião e no Diário**, "Seu combate" traz os números da conta. "Contribuição do grupo" abre a lista de
  participantes, com uma linha por conta e as métricas em texto que quebra no celular. Esse relatório fica no bloco da Reunião.
- **Ao abrir vários baús**, cada um mostra seus prêmios logo abaixo da origem. O Ladrão de Presentes vem primeiro e
  conserva a borda verde. A grade de todos os baús permite que o nome do item quebre linha no celular.
  Os equipamentos usam a grade do baú. Tocar na peça marca ou desmarca a desmontagem. O “i” ao lado das contagens
  abre a lista do que virou pó na própria ficha, para caber mesmo com muitos nomes. O aviso “Já está no seu bolso”
  aparece uma vez, depois do último baú.
- **O balão** em cima do bichinho mostra o que ele quer ou sente (fome, sono, carinho), em desenho, sem texto: a frase
  fica embaixo da cena (`.petsay`, com a altura de duas linhas para a tela não pular). É a resposta de cada toque, e
  por isso os cuidados não abrem aviso.
- **O menu são cinco botões redondos** (`.petdock`, `.petround`: 48 px, 44 até 359 px), com o ícone em pixels e o nome
  embaixo: **Cuidar, Treinar, Lugares, Ficha e Mais** (16/11/2026, o dono: "os menus de opções que hoje são comer, carinho
  etc. precisam absorver as principais opções e juntar as menos úteis, e devem trabalhar com a tela principal: ao
  selecionar algo lá, algo embaixo molda"; antes eram os cinco cuidados, e o resto ficava numa linha de abas e numa
  rolagem de até 6.600 px no celular). Todos do mesmo peso, sem cor; o escolhido fica mais escuro (`aria-pressed`). O que
  aparece no painel é o do botão escolhido (`petTab`, `PET_MODES`). A partir de 960 px, cena e menu ocupam a coluna
  esquerda com três quintos da largura e o painel abre ao lado. A cena é a tela principal do jogo e fica aberta em todas
  as abas. Trocar a aba pelo menu mantém a posição da página. No celular, o cenário chega perto das bordas e só os textos
  e controles têm recuo interno. Na Arena, a luta ocupa o espaço da cena. Na expedição, esse espaço mostra a sala da viagem.
- **No celular, os cinco botões moram na barra flutuante** (22/12/2026, o dono: "o menu flutuante não poderia levar os
  menus de baixo da cena? E move o admin pra dentro dos ..."; "aquele escrito bichinho não faz menor sentido, tá
  ocupando lugar precioso"). Até 560 px, a barra de baixo (`#dock`) leva Cuidar, Treinar, Lugares, Ficha e Mais
  (`#dockpet`, preenchida por `petDockSync` a cada `renderPet` e a cada troca de rota). Os botões de dentro da página
  somem (`#app.petdockon`), e a cena em pé fica livre embaixo. O toque troca a aba e rola até o painel quando ele está
  fora de vista. No Admin, nenhum dos cinco fica marcado, e o toque volta para o bichinho. Sem bichinho seu (o ovo ou o
  perfil de outra pessoa), a barra volta a ser a de sempre. O título "Bichinho" e a fileira de abas de cima saíram (o
  título só aparece no perfil de outra pessoa, como "Perfil"). O Admin é a última aba do Mais (`.petsubadmin`; no
  celular, só o escudo, para as seis caberem em 320 px) e continua no menu da conta, agora também no computador.
  **Com o bichinho de outra pessoa tocado, a barra é a dele** (23/12/2026, o dono: "poderiam estar naquele menu flutuante,
  ele ser de acordo com o contexto"): Voltar, Carinho, Brincar, Presente, Desafiar e Perfil (`petFocusDockHtml`, a mesma
  função dos botões do card no computador). O toque vale no botão igual do card, e a sacola ou a resposta rola até ficar à
  vista. A regra que esconde os `.petdock` de dentro da página escondia também os dele, e o presente sumiu do celular:
  botão novo num `.petdock` precisa ter o par na barra.
  - **Cuidar** junta os cinco cuidados em pílulas logo abaixo do menu (`.petfilter.petcares`: Comer, Carinho, Brincar,
    Bronca e Dormir, ou Acordar), com a lista do escolhido (`.petmenu`; a comida, de começo): cada opção é uma linha com
    o nome, uma frase e, à direita, o que importa para escolher (quantos tem e se ele gosta; a força que a brincadeira
    exercita). A comida mostra seis e dobra o resto em "Mais N comidas". Embaixo do card, as últimas linhas do diário.
  - **Lugares, Ficha e Mais** têm sub-abas (`PET_SUBS`, a linha `.seg` embaixo do card): Mapa, Defesa e Turma; Resumo,
    Talentos, Itens e Laços; Diário e Álbum (a Reserva e o Salão foram para o painel Bichinhos do Rancho). Cada uma mostra só o seu pedaço.
  - **O toque na cena** também escolhe: no seu bichinho, Cuidar; no chefão de evento, o cartão do encontro no Mapa; no
    caminho dos monstrinhos, a Defesa; em outro bichinho, o card dele (abaixo). O `?aba=` dos avisos abre o pedaço certo
    (`PET_ABA`, com os nomes de antes).
  - As recompensas da defesa aparecem em três espaços no cartão do lugar no Mapa e abaixo do recorde na Defesa.
    Reaproveitam o visual dos espaços de Equipamento. Cada marco mostra o nível e se está bloqueado, disponível
    para resgate ou resgatado. O presente disponível usa o dourado e o brilho dos equipamentos lendários.
    Ao resgatar, o presente dá lugar ao desenho ampliado da peça no brilho dourado. A abertura pode ser pulada e
    quem reduz movimento vê a peça na hora. A ficha mostra o nome, o nível, o conjunto e os atributos, com o efeito
    e os bônus do conjunto ao toque. **Ver no baú** abre a peça que acabou de sair.
  - **O que é longo e quase não muda fica dobrado** (`details.petmore`, o mesmo jeito do "Ver tabela"): os marcos do
    Caminho depois dos três próximos, os monstrinhos da defesa e as comidas depois da sexta.
  Menu que flutua por cima da cena esconderia o bichinho reagindo.
- **O gosto é uma palavra** ("adora", "gosta", "torce o nariz", "detesta"), não um número nem uma cor: é o que a
  pessoa descobre e lembra.
- **Tocar num bichinho da cena** (16/11/2026, o dono: "toda parte que mostra status e opção de ação em baixo precisa
  mudar pra refletir o do outro personagem, pra poder ver itens também, e as ações em baixo devem se adaptar") **troca o
  card para ele** (`.petcard.petfocus`): a cabeça (`petFocusHeadHtml`) diz o nome, a linha dele e "de @dono", a moldura da
  raridade passa a ser a dele, e o painel de baixo (`petFocusHtml`) começa por uma faixa com a miniatura, "Vendo Bolota,
  de @amiga" e **Voltar para o seu** (`ghost`); depois a frase dele, as quatro barras, o nível e os cinco botões
  redondos, que viram o que o seu pode fazer com ele: Carinho, Brincar, Presente (abre a sua sacola logo abaixo, como o
  Comer, `.petmenu`), Desafiar e Perfil (um link com a mesma cara). O botão que não vale fica apagado e o motivo vem numa
  nota embaixo (uma vez cada). Embaixo, o equipamento dele (com a raridade), as forças numa grade de três
  (`.petfocusstats`) e os talentos em pílulas. Os dados vêm de `GET /api/pet/{id}` (`PET.glance`), e a cena continua a
  sua (o lugar, a hora e as moedas). Tocar no chão, no seu ou em Voltar desfaz. O toque vale num raio de 14 pixels do
  desenho, porque o alvo anda.
- **Movimento:** os bichinhos andam, param e olham; dois quadros por pose. Só com a aba à vista. Com o "reduzir
  movimento" a cena fica parada, e a luta mostra só o resultado.
- **As barras são de segmentos** (`.petmeter`, `.petsegs`: dez na comida, na alegria, na energia e na saúde; cinco no
  jeito), sem cor: o cheio é o texto a 72%. Só a barra baixa (abaixo de 25) usa `--down`, com o rótulo junto. As forças
  são barras contínuas (`.petstatbar`) com o número ao lado e, embaixo, o talento e o que o elemento faz com ela
  ("talento alto · o elemento puxa").
- **A cor do destaque** fica para **Chocar o ovo** (a tela sem bichinho), para **Começar** e **Elogiar** no mini jogo
  e para **Fazer carinho** no perfil de outra pessoa; "Desafiar" ao lado é `ghost`.
- **O jeito de lutar** (`.petbuilds`, no topo dos Talentos): para onde os talentos e as escolhas únicas puxam (Tanque, Golpe,
  Arcano), o que mais puxa em negrito, e uma frase com quem vence quem. Cada talento e escolha leva a etiqueta do
  arquétipo (`.petbuild`): uma palavra numa pílula cinza, sem cor (o arquétipo é texto, não tinta).
- **A sobrevivência na cena** (`petSurvivalDraw`, o Bosque e o Abismo): sem caminho pintado; os monstrinhos chegam em linha
  reta de 16 direções. Os bichinhos acordados perseguem os alvos sem postos nem limite de equipe nas levas.
  A cena interpola as posições calculadas pelo servidor. Cada caçador alterna a passada no próprio ritmo e olha para
  quem está atacando. A folhagem fica translúcida quando cobre um bichinho em combate, inclusive os aliados.
  A mordida é um risco branco e o número vermelho
  em quem levou (a cura, verde), cada bichinho tem a barrinha de vida em cima, e quem cai fica deitado e apagado até a
  próxima rodada. A linha de baixo diz "Nível N · X de pé"; o painel da defesa e o cartão do lugar dizem o tipo do mapa.
- **A garra na luta** aparece em lilás logo abaixo da vida do bichinho na cena e nas fichas de vida da Arena. Cada barra
  acompanha o saldo da reprise. No Forte, onde a vida é a do cristal, a garra aparece sozinha acima de cada bichinho.
- **A linha de sub-abas** (um `.seg` com `aria-pressed`) fica embaixo do card do bichinho, que não sai da tela ao trocar.
  Só aparece com Lugares, Ficha e Mais. O estado vai em `patch()`, e a marcação do seletor fora dele.
- **O retrato na ficha** (18/11/2026, o dono: "uma imagem maior dele pra poder ver os detalhes"): no alto da Ficha, o
  bichinho no verde de visor (`--lcd-bg`), aumentado um número inteiro de vezes com `image-rendering: pixelated` (nunca
  borrado), com o nome embaixo; no computador (720 px ou mais), ao lado do hexágono das forças (`.petsheethead`). A
  escala vem do app.js em variáveis (`--z1`, `--z2`, `--z3`), porque o CSS não arredonda para baixo em todo navegador.
- **A escala dos bichinhos** (28/12/2026): o mundo conta cada um numa caixa de 24 unidades, com o pé no meio de baixo, e a pintura passa dela para
  os lados e para cima. A sombra, os balões, o nome e os encontros usam a largura e a altura do corpo (`petRig.girth`, `petTopRow`), nunca a
  caixa: um Tamanduá e uma Moringa não cabem no mesmo número. A Ficha e o nascimento mostram a mesma pintura, andando.
- **A ficha** (`.petsheet`) é uma lista de definições: fase, forma, criação, idade, elemento, vantagens e afinidades.
  Os ganhos de experiência e raridade e a origem dos elementos ficam em **Como evolui**.
- **O treino:** uma linha por força, com o nome do mini jogo, a prática e um botão de duas setas para cima, com o
  nome acessível “Treinar” seguido do atributo. No painel largo, as seis forças ficam em duas colunas. A barra de cada
  força vem em quatro cores pela origem do ponto (nascimento, níveis, investido, talentos), com a legenda embaixo das
  seis (o dono, 10/12/2026; as cores em `docs/bichinho-arte.md`, seção 7). O **i** explica o
  treino, e os números da build e o monitor de neurônios abrem ao toque. A chave "Sozinho" treina sem o
  jogo: é a alternativa para quem não pode ou não quer jogar (tempo de reação, toque fino), e a escolha fica guardada.
  Depois do treino, a faixa `.petjudge` pergunta "O que você diz?" com **Elogiar** e **Bronca**.
- **Os painéis compactos** usam o cabeçalho de grupo do Cardline. O atalho do baú fica no cabeçalho de Equipamento, os
  testes de Ataque e Defesa ficam no cartão do treinador e os Recursos usam `.slist.listrows` com ícone, nome e saldo
  à direita. Toque num recurso para ler a origem e o uso. A Feira agrupa Comprar e Vender com `kvHead()` e mostra
  preços com o ícone da moeda e o valor. A máquina do rancho usa o mesmo padrão e guarda as chances em **Como funciona**.
  Na Turma e na reserva, as ações ficam alinhadas à direita também no celular. Os ícones têm nome acessível, e a
  ação Despedir fica por extenso. No Álbum, o progresso do Monstrodex e o próximo prêmio aparecem antes da grade.
  As espécies, os outros marcos e as combinações de cada elemento abrem ao toque. Cada espécie leva o nome embaixo do retrato
  (`petart.SPECIES`), e só a que já apareceu para a conta diz como se chama. No celular são quatro por linha, para o nome caber.
- **O mini jogo é um diálogo** (`.petgame`): o nome, como se joga numa frase, a tela (`.petlcd`, o verde de visor:
  `--lcd-bg`, `--lcd-ink`), uma linha de estado (`role="status"`) e **Começar**. Nada começa sozinho. Cada jogo dura
  poucos segundos, joga-se com um toque (ou dois lados) e também pelo teclado (espaço, setas, 1 a 4). A tela tem
  `touch-action: none` para o toque rápido não rolar nem ampliar a página. No fim, o resultado em uma frase, com
  **Elogiar** e **Fechar**; fechar no meio conta o que foi feito. A linha dos botões tem altura mínima para o diálogo
  não pular quando "Começar" some.
- **Os lugares** (`.petplaces`) reaproveitam `.runrow`: a miniatura do lugar (a cena dele em pequeno), o nome, o que
  ele dá e quantos bichinhos estão lá; o atual é uma opção marcada (fundo a 7% e "✓", sem cor).
- **A raridade com cara própria** (16/11/2026, o dono: "identidade visual dos itens épicos e dos pets épicos precisa
  ser diferente, pra dar de fato a sensação de ter algo único; o fundo dos itens na listagem pode ter cor de acordo com
  a raridade, assim como dos pets"). A regra de antes ("a raridade é uma palavra, sem cor") caiu: a escada de cores é a
  de sempre dos jogos (verde, azul, roxo, dourado), que as pessoas já sabem ler, e as cores são tokens
  (`--rar-incomum` … `--rar-lendario`, mais escuras no claro). A linha de uma lista ganha `.prar .prar-<raridade>` (o
  `.rar` já era a raridade das cartas: não reaproveitar): o comum fica como era; do incomum em diante, o fundo em degradê
  e a barra na cor à esquerda (no caderno, desde 23/12/2026, a carta com a janela na cor: veja "A raridade é a carta cheia"); o **épico** ganha a borda acesa, o brilho em volta e um reflexo que passa de tempos em
  tempos; o **lendário**, o dourado que pulsa, o reflexo mais rápido e as faíscas piscando. O nome vai na cor (o
  lendário, em degradê dourado), a palavra da raridade vira uma pílula na cor dela (`.rarchip`, `petRarChip`) e o ícone
  (o item, a comida, o item do rancho, a miniatura do bichinho) ganha a moldura. Vale no menu de comer, no baú, na ficha,
  na feira, nos itens do rancho, na reserva, nos outros bichinhos e no salão. O bichinho épico e o lendário ganham a
  moldura acesa em volta da cena e o nome na cor (`.petcard[data-rar]`: o card é vidro e não ganha fundo). Com "reduzir
  movimento", fica a cor, sem o reflexo nem o pulso.
- **A feira** (16/11/2026, o dono: "a loja precisa ficar em uma região do mapa, você vai pra lá e ao clicar na
  construção/vendedor mostra os itens, estilo uma feira"): um lugar do mapa (`PET_MAP.feira`, as tendas listradas
  perto da praça) com a cena dela: o calçamento livre entre as casas e quatro bancas (`petStalls`, em `PET_STALL_AT`), com a
  lona listrada nas cores de cada uma, quem atende atrás do balcão (pisca e respira) e o que ele vende à vista. As quatro
  crescem com o nível: um desenho por nível, de 1 a 10, com o que o nível abre, e a obra quando sobe (as regras estão na
  bíblia de arte, `docs/bichinho-arte.md`, "A Feira que cresce"). **Cada banca é um botão HTML por cima do desenho**
  (`.petstall`, com `--petz` e `--petw` do `petFit`), com o nome numa pílula embaixo do balcão. Tocar abre **o diálogo da
  feira** (`petShop`, `.petshop`): as quatro bancas num `.seg`, a banca no nível dela com quem atende (`petStallHead`; logo
  depois de investir, a obra toca ali) e o que ela vende,
  com o preço no botão. Longe da feira o diálogo abre igual (as moedas no topo da cena levam a ele), mas o preço vira
  texto e o topo diz onde ele está, com **Ir para a feira** (a ação principal; fecha o diálogo e ele vai). O ferreiro
  mostra o conjunto ao lado do nível de cada peça da vitrine. A encomenda e a aposta mostram o nome da peça e o conjunto
  logo abaixo do botão depois da entrega no baú. A vitrine também mostra os bônus, o poder e "vendido" no que já saiu.
- **A cabeça** (`petBrainHtml`, na aba Treino): uma linha por grupo de neurônios, com o nome, os disparos no tempo
  (`.petraster`) e a taxa em Hz. Quem venceu a disputa fica em negrito, sem cor. Por padrão só aparece o que está ativo;
  "Ver a rede inteira" mostra todos os grupos. "O que aprendeu" é uma lista de frases ("Foco → Obedecer", "mais forte"
  em `--up`, "mais fraco" em `--down`): número de sinapse não diz nada a quem cuida.
- **A morte:** a tela de chocar o ovo mostra a lápide ao lado dele, no rancho, e uma frase ("Faísca morreu de fome, com 12
  dias. O próximo ovo herda um décimo das forças dele."). Sem diálogo, sem vermelho: a notícia já é ruim. O aviso de
  fome, de doença e de velhice chega antes pelo sino.
- **A luta** é um diálogo (`.petfight`). A da arena (16/11/2026, em tempo real, `openArena`) é a rodada da defesa na
  areia: a cena da Arena (o chão, os objetos e a moldura do lugar, copiados para não brigar com a cena de trás) na
  largura do diálogo, em 2 ou 3 vezes; quem está no mesmo lado divide a cor do anel embaixo. Cada um anda pelo caminho
  guardado, com a vida em cima da cabeça e o sinal do jeito que a rede acabou de escolher (a veia vermelha avança,
  a estrela cerca, a gota recua; a guarda é a pose). O golpe voa como na defesa, o poder e o combo usam o mesmo desenho,
  os efeitos ficam em cima de quem levou e o dano sobe em números (amarelo o crítico, cinza o que a guarda segurou). Em
  cima, a lista com a vida de cada um; embaixo, uma frase só com o que é grande (o poder, o combo, quem caiu, o fim),
  para o leitor de tela não receber uma linha por golpe. "2×" e "Pular"/"Ver de novo". As lutas de antes (por vezes)
  e as de dois de antes da arena abrem como eram. Cabe em 320 px. Quando só dois aliados ficam de pé num ciclo, a
  separação aparece no anel e na bolinha da lista no mesmo instante, com um aviso na frase da luta.
- **O treino com o treinador** (19/11/2026, o dono: "dois botões validar ataque e validar defesa… um personagem fake que
  é seu treinador… e os dados coletados vão aparecer na parte inferior"): na aba Treino, embaixo das forças, o grupo
  **Com o treinador** (`kvHead`) com a frase do que cada um mede e os dois botões lado a lado (`.petspar`, `ghost`: a
  ação principal da aba é o Treinar de cada força). Tocar abre a rodada no diálogo sem mudar o lugar dele. É o
  `openArena` com opções (`openSpar`: a cena do campo, o título, a frase do começo e do fim, sem a lista da vida em cima,
  que o painel já mostra). **O painel de baixo** (`.petmeter`, `petMeterHtml`) conta junto com a luta, de segundo em
  segundo: três números grandes (no ataque, o DPS, o dano total e os críticos; na defesa, o DPS levado, a vida e as
  esquivas), de onde veio o dano em barras (`.petstatbar`, sem cor nova: o golpe, o arcano e o efeito) e o resto numa
  lista de definições (duas colunas; uma abaixo de 400 px). Os números são `.num` (tabulares), para a linha não dançar
  quando mudam. O tempo diz "9 s de 30", nunca o tempo em que ele caiu (entregaria o fim). Embaixo, a frase do que o
  treinador é e só o que a rodada não mede (o multiplicador do crítico, o poder a cada tantos golpes, o quanto a defesa
  segura): a chance de crítico e o ritmo "no papel" brigavam com os medidos, que contam o andar e o humor da luta.
  **Outra rodada** (`ghost`) mede de novo, com outra amostra. Cabe em 320 px.
  Desde 09/12/2026 (a sugestão #52), o treinador nunca cai, e a lista ganha o dano médio por golpe, por poder e a
  recarga do poder; os números grandes do quadro saem curtos (`petBig`: "584 mil", "17,6 mi") para caberem em três
  colunas no celular. Em inglês, o título curto “Damage” alinha os três números mesmo em 320 px. Só no
  `#pet-meter`, as legendas das barras e dos valores quebram linha para mostrar todo o nome do poder. A vida
  numérica permanece em uma linha.
  Desde 23/12/2026 (o dono), quem tem a habilidade do talento ganha uma barra com o nome dela, entre o arcano e o efeito,
  com quantas vezes saiu ("não saiu", se a rodada acabou sem ela). O dano dela sai do golpe e do arcano: cada dano fica
  numa barra só. O resultado da Noite faz igual, na barra **Habilidade**.
  No ataque, a arma equipada ganha a mesma barra com nome e usos antes de Efeito. O raio e a mordida saem de
  Arcano e o veneno sai de Efeito. A queda do raio não conta como um segundo uso.
  Desde 24/12/2026 (o dono), a habilidade do tanque sai também na defesa. Ela entra na lista, não nas barras (o que ela
  segurou não é dano levado): quantas vezes saiu, **Segurado por ela** e **Dano dela**.
- **O resultado da Noite da Arena** (09/12/2026, o dono: "um painel semelhante a esse do treinador Apito por jogador e um
  ranking de quem causou mais dano, quem tankou mais, quem curou mais"): o botão **Resultado da Noite de dd/mm**
  (`ghost`, com o ícone da taça) no bloco da Noite, embaixo da Arena, abre o diálogo (`openNightReport`). Em cima, os
  três rankings (`.petnightranks`: lado a lado no computador, um embaixo do outro abaixo de 700 px), cada um com o ícone
  (`desafiar`, `imune`, `curandeiro`), o que mede e até 5 linhas; a sua conta vem sempre, em negrito, mesmo fora do top.
  Cada linha é um botão: tocar troca o painel de baixo, que é o do treino (`#pet-meter`, `petNightPanelHtml`): o DPS
  (por segundo de pé), o dano total e o levado; o dano por tipo em barras; e a lista. A linha escolhida fica marcada com
  o fundo, sem a cor do destaque. Quem a conta não vê aparece como "Outra conta". Cabe em 320 px.
- **O resultado da Noite refeito** (09/12/2026, o dono: "nem consegui entender quem ganhou… nem vi meu prêmio… nem pódio
  nem participantes… monte de texto gigante que são explicativo que poderiam estar em um i"; e "a opção de reprise com
  aquele 2× algo parecido com professor Apito"): o diálogo abre com o **pódio** (`.petnightpodium`: o 2º, o 1º e o 3º, o
  1º no meio e mais alto, com o desenho de cada um a 48 px, a coroa do campeão em cima e o degrau em ouro, prata e cobre),
  **Seu prêmio** (`.petnightprize`: o baú da liga, a colocação e o que tinha em pílulas; **Abrir o baú** em `btn` quando
  fechado, o roxo da Noite em volta), a linha do item da Noite, **Participantes** (a lista com o desenho, os pontos, os
  ciclos e o baú), **Destaques** (três botões: mais dano, o tanque, mais cura) e o painel do treino de quem está tocado,
  com **Ver a reprise do melhor ciclo** (`ghost`, abre a reprise de sempre, com o 2× e o Pular). As regras ficam no
  `infoBtn` do título. Em todo o resultado, o nome é o do bichinho que mais lutou pela conta, e a conta vem ao lado em
  `.petnacct`, menor e apagada (o dono, 09/12/2026: "em vez do nome da conta deveria ter o nome do bichinho"). No painel
  de quem está tocado, em cima, o **Prêmio** (`.petnightwon`: as pílulas das moedas, do pó, da pedra, do item e da Trombeta)
  e **De onde vieram os pontos** (as quatro barras do placar, com "1.042 × 3"), o dono em 10/12/2026: "na hora de
  selecionar o primeiro e o terceiro no pódio podia mostrar os prêmios deles" e "foi de kill? foi de último vivo?". A
  reprise de um ciclo da Arena, no diálogo, usa a Arena em pé (a mesma de ao vivo), com a largura da caixa (até 380 px)
  também no computador (`.petarenatall`; o `petFit` não usa os 540 px da tela larga dentro de um `dialog`). Fora da Noite, o cartão da Arena mostra a faixa do resultado (`.petnightresult`) com a colocação e
  **Ver o resultado** (`btn` com o baú esperando, `ghost` depois). Na primeira visita com o baú esperando, o diálogo abre
  sozinho, uma vez por Noite (`petnightseen`). Na faixa e no bloco da Noite, as frases ficaram curtas e o como funciona foi
  para o (i).
- **O Torneio dos Trios** (25/12/2026, o dono: "vai ser de time exemplo 3* [...] um time contra um time"): a faixa no cartão da Arena
  (`.pettriosbanner`, a da Noite com o botão dela) diz em que pé está e só tem a cor do destaque quando falta a pessoa agir (montar o time,
  ver o adversário da rodada) ou quando a luta está na tela (**Ver a luta**). Um diálogo só (`petTriosShow`) serve as três fases: na
  inscrição, as três vagas (`.pettriostrio`, três colunas também em 320 px, a vazia hachurada) e a lista de quem pode ir; nas rodadas, os
  três do outro time e os seus, com o ponto de partida de cada um (escolher um ponto ocupado troca os dois); depois, os confrontos (o
  placar, o que cada um dos seus fez e a reprise, `.pettriosfoot`) e a tabela. Tocar põe ou tira, e uma frase curta diz o que falta. A reprise abre no mesmo diálogo, com **Voltar**, que devolve o rascunho e a rolagem (quem rola é o `#dlgbody`, não o `#dlg`).
  O resultado segue o da Noite: o pódio (`.petnightpodium`, com os três desenhos de cada time em `.pettriosmini`; tocar num degrau mostra o
  time), **Seu prêmio**, o sorteio, a final, os destaques, os confrontos, a tabela com o prêmio de cada conta e, recolhidos, todos os confrontos.
  No fim, a tabela vem na ordem do prêmio: o campeão, o vice da final e os outros pelos pontos. **O sorteio entre todos** (01/01/2027) é uma
  barra (`.petstatbar`, `role=meter`) dos pontos somados contra a meta; no fim, a frase diz quem levou o quê. **O que o pódio leva** fica
  recolhido (`.pettriosgains`) na inscrição e embaixo da tabela, nas rodadas.
  Abre sozinho uma vez, com o baú esperando (`pettriosseen`).
  Ao vivo (01/01/2027, o dono: "ao selecionar a arena nem mostrava a luta ao vivo"): a luta da hora toca na Arena à vista (`petArenaNow`), que abre
  sozinha com a Arena escolhida no mapa. Antes dela, os times aparecem nos pontos com a contagem. As barras de vida vêm embaixo da luta, um
  time em cada coluna, com o nome dele em cima (`.petteamhps`, `.petteamname`). Sem luta do torneio, a Arena toca o ciclo de quem tem um
  lutador nele ou, para quem não tem, um que dá para assistir ("você assiste", no cabeçalho).
  O selo do mapa é o da Noite: o que está acontecendo vem antes do que ainda falta.
- **O selo da Noite no mapa** (09/12/2026, o dono: "ele avisa que horas vai ser e quanto tempo falta? Semelhante a batalha
  dos 3 chefes?"): o mesmo selo da Reunião (`.petpinnoite`, a pílula ao lado do nome do ponto), com a taça e o roxo da
  noite no lugar da coroa e do vermelho, `petnoite.TEASE` (48 h) antes: "5h", "2d"; durante, "agora", num roxo mais claro.
  O nome falado do ponto diz "Noite da Arena em 5h 20min" ou "agora, até 22:00". No bloco da Noite, antes, a linha
  "Começa em…" com a taça; durante, o "até 22h (falta 1h 20min)" no cabeçalho.
- **A escalação da Noite** (09/12/2026, o dono: "pode deixar a imagem do personagem selecionado acima em cor meio
  opaco"; e depois: "ao clicar na arena já na primeira tela precisa tá mais claro que vai ter o evento… e ali mesmo
  precisa trazer a parte de escala, pode usar a própria lista de personagem dali"): no cartão da Arena (o que abre ao
  tocar no ponto do mapa), com a Noite anunciada ou acontecendo, a faixa da Noite no alto (`.petnightbanner`: a taça, o
  roxo do selo, quando começa ou quanto falta e o que a escala faz) e a escala na própria lista **Quem luta**: o escalado
  ganha o `kindchip` "escalado" e vem escolhido, e a ação principal (`btn`) vira **Escalar … para a Noite** (o **Levar**
  ou **Mandar** de sempre fica `ghost` ao lado, antes da Noite); no escalado, **Tirar da escala** (`ghost`); em quem não
  pode, o botão desligado e o porquê. Embaixo da Arena à vista, o bloco da Noite só mostra o escalado num cartão
  (`.petnightpick`: o desenho, o pé em que está e o **Tirar**), sem uma segunda lista. No mapa, até a hora, o escalado fica em cima do ponto da Arena, a 70% e parado, com um contorno branco de
  1 px (`.petpinghost`): sem o contorno, meio transparente, ele sumia no chão do mapa. Lutando, ele aparece inteiro. Cabe em
  320 px.
- **Armadilhas:** `.petranch > li > .runrow` precisa de `flex-basis: 100%` no celular (senão o nome espreme ao lado
  dos botões); o botão do treino desligado durante o pedido tem de religar à mão quando o HTML não muda (o `patch()`
  não troca o que ficou igual).
- **O que a captura não mostra:** os bichinhos andando, os mini jogos na mão (o tempo de cada um foi acertado no
  computador), o toque num bichinho que anda, a reprise da luta, as animações de cada cuidado e a rodada da defesa em
  movimento (as capturas pegam um instante).
- **Os lugares desenhados em código** (11/11 a 25/12/2026) saíram da página: os fundos, a moldura da frente, a plataforma do meio, os
  materiais do caminho e as coisas do cenário deram lugar à pintura de cada lugar. O que o dono pediu e o que se aprendeu com eles está
  na bíblia (seção 4), com as fontes. Do código daquela época ficou o traçado reto que vale enquanto a pintura não chega (`petRoad`).
- **Os monstrinhos das fases** (25/12/2026; o dono: "quero que refaça todos os monstros das fases [...] pode seguir a mesma
  identidade visual que foi criada" e "hoje também me incomodam que eles não atacam mas dao dano"). As 74 espécies foram pintadas
  no tom dos cenários, com cinco poses cada, e quem tira vida ataca à vista: sai do caminho, salta no bichinho, o golpe estoura
  nele e o monstrinho volta. A regra visual está na bíblia (seções 2, 6 e 8), e a produção, em
  [monstrinhos-producao.md](monstrinhos-producao.md). Na página, tudo mora no `petmonsters.js` (`petMobs`):
  - **A lista "Os monstrinhos daqui"** usa a miniatura de 48 px com o monstrinho na cor do lugar. Sem elemento (a Praça e o
    Forte), fica a cor da pintura.
  - **A folha de cada lugar chega na primeira vez que alguém precisa dela.** Até lá, a cena mostra um vulto escuro de olhos acesos
    e a lista fica com o espaço vazio, sem pular.
  - **A barra de vida só aparece em quem já apanhou.** Dentro da bolha do protegido ela sobe três unidades, para não encostar no
    anel.
- **O mapa ilustrado e a fronteira** (16/11/2026; o dono: "o mapa e a fronteira ainda precisam de refino"): cada lugar é uma miniatura
  em 3/4 com sombra no chão, nunca um ícone. A fronteira tem o chão da região de cada um (a neve, o brejo, a areia, a rocha roxa) e o
  portão de volta no meio. Desde 25/12/2026 os dois são pinturas, com a mesma ideia; a névoa dos lugares fechados deixa ver o vulto.
- **O cartão do lugar (Lugares → Mapa, 19/11/2026).** Mesmo pedido do covil: sem a lista de frases. O cartão abre com o
  nome e o tipo, e cada fato é um chip com ícone e uma palavra só (o tempo com ♥ ou ✕ para o gosto dele, o recorde da
  defesa, o chefão de evento com a vida, a estadia em `n/máx`, quantos bichinhos de outros estão lá, os monstrinhos, o que
  cai mais, "Novo" na descoberta; "Nível N" tracejado no lugar fechado). A frase inteira, com a descrição do lugar em
  "Sobre", só aparece ao tocar o chip (`PET.mapChip`, que zera ao trocar de lugar). Reusa `.petlairaff`.
- **O covil (Lugares → Covil, 18/11/2026).** O dono: "tem uma porrada de texto e nada muito visual prático, exemplo
  tentativas e riscada as feitas até o lvl dos chefe do covil mal dá para ver o que passei e não passei". A sub-aba
  passou de "Chefão" para "Covil" (o chefão da defesa e o de evento se confundiam). Abre com o chefão do lugar, o grau
  disponível e o prêmio. O **i** do cabeçalho explica os chamados. As mecânicas da semana ficam depois do prêmio,
  em chips com ícone e descrição ao toque. Ao lado do retrato, a linha "Chamar no grau X custa" e a comida em dois chips (o desenho, o
  "×8" pedido em destaque e o "tem 14" embaixo; o dono não leu "30/8" como custo); o que falta fica tracejado e apagado (30/11/2026: o chamado passou a custar comida, sem
  energia e sem limite por dia). O grau abaixo da beira mostra o fragmento (só dá fragmentos), e o próximo diz
  "comida" quando falta. O prêmio mostra a chance do ovo com o desenho do ovo da expedição, a raridade do ovo numa
  linha, e quantos chamados de hoje ainda dão fragmentos. Os dez graus têm três formas: o vencido na semana cheio com o visto, o próximo na cor do destaque
  (é a ação da tela: "lutar", ou "amanhã" sem tentativa), o fechado tracejado e apagado com o cadeado, e a coroa no
  melhor de sempre. O **i** de **Graus** explica essas marcas. O prêmio do grau aberto é uma fileira de ícones com o número (o item, o pó, a
  chance da pedra e da relíquia, os fragmentos, as moedas) e o repetido até segunda; a relíquia tem as estrelas e a barra
  dos fragmentos até a próxima. Em "Todos os covis", cada chefão tem a régua de I a X acesa até o melhor e as estrelas.
  Os números vêm do servidor (`petlair.prize` e `relic.need`), não da página. A grade e o prêmio param em ~560 px no
  computador. Derrubar o chefão libera o próximo grau de quem chamou na mesma hora. A aba aberta acompanha a queda,
  e o prêmio chega depois da contagem do dano. Na cena do covil, a barra aparece cheia na chegada e os golpes começam
  depois da entrada, mesmo se a rodada já estiver em andamento. O rastro de dano aparece também no golpe final. A
  queda vale no fim da rodada (o dano dela sai de uma vez, e na cena o chefão não cai antes). Quando a rodada tira
  mais que a vida dele (o chamado bem abaixo da beira, sem a compressão do evento), cada golpe tira a sua parte da
  rodada e a barra chega a zero no último, junto com a cena; antes ela zerava no primeiro golpe e ficava no "×0"
  preto, com o chefão ainda lutando.
  - **O salto (08/12/2026; o dono: "estou no 10, quero ter opção de ir pro 11 e também de ir pro 15 e 20 direto, mas
    pro 15 eu pagaria 5× o custo e receberia 5× a recompensa").** Os dois saltos (`here.jumps`) entram na própria grade,
    logo depois do grau aberto, com o número do grau e "⇈×5" / "⇈×10" (o ícone `subir`, o multiplicador em negrito na cor
    do texto): a linha de baixo vira a escolha de quanto chamar. O grau aberto continua chamando com um toque. O salto
    não: o primeiro toque escolhe (`PET.lairJump`), e a cor do destaque passa para ele ("chamar"); o grau aberto fica
    neutro com "×1" e volta a ser o escolhido no toque. Assim a tela tem uma só ação colorida, e o salto, que come a
    comida de todos os graus, nunca sai de um toque só (um segundo toque em menos de 0,5 s é ignorado: o toque duplo sem
    querer). Escolhido o salto, trocam juntos o "Chamar no grau X custa" (a comida somada, com o "tem" e o tracejado do
    que falta) e o quadro do prêmio: "Salto do 333 ao 337 · o prêmio dos 5 graus", a mesma fileira de ícones com as somas
    (o item e a pedra em média, "0,8"; a relíquia e o ovo como a chance de ao menos um; a experiência no **i**) e o risco
    numa linha na cor do texto ("Se não cair em uma hora, a comida dos 5 graus se perde"). Sem comida, o salto escolhido
    fica desabilitado com "comida", como o grau aberto. Os chips da comida tinham 11 px no CSS, mas o `.petoptname small`
    vem depois no arquivo e punha 12,5 px: em 320 px o "tem 103" quebrava em duas linhas. A regra agora tem os dois
    seletores.
- **Os objetivos e a lembrança (19/11/2026).** O dono pediu as duas telas do sistema de objetivos. O progresso do dia
  se vê sem abrir nada: o chip "◎ 2/3" por cima da cena, embaixo das moedas, abre **Objetivos** no mesmo diálogo estreito do Baú e da Feira,
  no celular e no computador, sem mudar a aba nem a rolagem. O painel continua no Cuidar, entre os cuidados e "O que aconteceu". Hoje e A semana são linhas iguais (o quadrado do feito, o nome, a barra, o
  `n/need` e o prêmio em ícone), com o "viram à meia-noite/na segunda" no canto; os três da semana são três marcas ao lado
  da pedra. A vida são dez medalhas (o nome no toque, como os chips do covil) e a soma dos cristais que já valem. A regra
  longa fica no "Como funciona". A lembrança é um cartão em cima da cena, no destaque da escolha única, com as opções de
  talento como botões e a confirmação antes (uma vez só). O prêmio sai sozinho: não tem botão de receber.
- **A expedição na cena** (20/11/2026, o dono: "quando clicar na área do mapa que o morador foi fazer expedição muda a
  tela do jogo e mostra o monstrinho na expedição"): tocar, no mapa do vale, no destino de quem está viajando troca a cena
  pela sala da viagem e o painel de baixo pelo painel dela, como o bichinho de outra pessoa tocado: o alto do card é de
  quem viajou ("Morador do rancho", "Na expedição"), a faixa diz "Viagem de Fagulha" com **Voltar para Chefe** (`ghost`)
  e o menu redondo continua embaixo. Tocar em outro lugar do mapa, ou em outro botão do menu, volta à cena normal. A arte
  e o tempo da reprise estão na bíblia (`docs/bichinho-arte.md`, "As salas da expedição" e "A reprise da expedição").
  - **Abandonar expedição** fica abaixo do aviso do ofício. A confirmação explica a perda na trouxinha e a volta
    sem experiência. **Voltar para o ativo** apenas fecha a cena.
  - **Os gomos** (`.pettriprooms`): um por sala, sem cor de destaque, com a forma dizendo o estado (cheio, com borda e o
    quanto andou, apagado); o "Sala 3 de 16" e a "volta às 14:20" ficam em cima, numa linha (`.pettriphead`).
  - **A trouxinha:** os chips do que ele achou (`.petlairaff`, sem toque), com o desenho em 2 vezes e o número; na
    pílula de cima da cena, o ícone `trouxa` com o total.
  - **O cartão do destino** (`petTripCardHtml`): o que a viagem traz em chips com o desenho e a chance em palavras, sem o
    número cru (a frase inteira fica no toque e no leitor de tela); "Quem vai" é uma lista de opções (`.petopt`, uma
    marcada por `aria-pressed`, com a lente mais cheia e o visto, sem cor), cada uma com o ofício que para e as horas
    para ele; a ação principal é **Mandar Fagulha**. Com alguém viajando, o cartão diz quem e a hora da volta e leva à
    cena (**Ver a expedição**). Na lista dos moradores, quem viaja aparece "Na expedição", com **Ver a viagem** no lugar
    do Tirar.

O retrato da Ficha é a pintura da idade, montada e em movimento. Cada espécie é um arquivo, e a página só baixa as que aparecem. Miniaturas e retratos esperam entrar na área visível. Enquanto a pintura não chega, fica a sombra do lugar dele, sem trocar um desenho por outro na frente da pessoa. [Bichinhos: da ideia ao jogo](pets-producao.md)

### A Grande Ruptura no mapa

Os marcadores mostram a corrupção local em números. O marcador da última frente usa o mesmo ícone da
fenda e uma cor própria. A ficha do local informa a reação, o limiar e os dois vínculos de pulso. Na cena,
o visor mantém o número à vista e abre a mesma ficha. O relatório reaproveita o pódio da Noite da Arena. Em telas
estreitas, o visor entra na linha seguinte e os prêmios quebram em linhas. Não há aviso dela no alto do mapa.

Em Eventos, a próxima Ruptura é uma linha dos próximos sete dias, que abre a data da prévia ou, já anunciada, a escalação e as
frentes. A que acabou fica nos últimos sete dias, com o **Ver o resultado completo**.

O resultado abre em diálogo no padrão da Noite da Arena. Pódio, participantes e destaques selecionam a ficha de luta.
O resultado coletivo e o baú ficam acima, e o percurso das frentes vem depois das contribuições.

### O desfecho da Rainha das Doze (22/12/2026)

O dono: "a parte do resultado da batalha da rainha tá ruim, não tem um ranking, não informa quem foi que mais contribuiu (...)
Esse é o maior evento do jogo e não teve um desfecho final, foi muito anti climax". O diálogo (`openQueenReport`,
`GET /api/pet/reuniao/rainha`) parte do resultado da Noite da Arena e responde, nesta ordem: ela caiu? A relíquia saiu, e para
quem? Quem mais contribuiu? O que eu ganhei? O que cada um levou?

- **A cena em cima** (`petQueenStage`) é o clímax: tocar nela pula para o fim, e com "reduzir movimento" ela abre no fim.
- **A relíquia tem sempre um bloco**, mesmo quando não sai: o cartão do lendário quando sai; as três em silhueta, sem cor de
  raridade, quando não sai. Só quem ofereceu as doze concorre, e o texto diz quem foi.
- **O prêmio de cada um fica na linha dele**, sem precisar tocar. Só o lendário tem cor; moedas, pó e fragmentos são ícone,
  número e palavra curta. O toque abre a ficha de luta embaixo.
- **Abre sozinho uma vez** para quem lutou, 15 s depois da queda e com o prêmio já pago (`petQueenAuto`), nunca por cima de outro
  diálogo. Depois fica uma semana em Eventos, no aviso do sino e na arca dela.

### Todos os lugares em pé, 23/12/2026

Os 17 lugares usam a grade da Praça de 188 × 300. No celular o painel fica embaixo e no computador
fica ao lado. As quatro bancas da Feira ocupam duas fileiras com corredor central. O toque cobre
66 × 69 unidades por banca e acompanha a ampliação da cena. O baú, a chocadeira e os seis itens
do Rancho têm posições próprias no gramado. As telas de viagem e dos minijogos mantêm suas proporções.
Veja [Cenários modulares](cenas-modulares.md) para reproduzir os pacotes.

### A barra de habilidades na cena, 23/12/2026

Três encaixes no pé da cena da luta (`petSkillBar`, `.petskills`), na defesa, nos chefões, na Reunião e no ciclo ao vivo da
Arena. No rancho e com ele dormindo, somem. As cores de cada estado estão em `docs/bichinho-arte.md`.

- **É mostrador, não botão de ataque:** ele decide a hora. O toque abre uma etiqueta com o nome, de onde vem, o custo e o estado
  de agora; tocar de novo, ou fora, fecha.
- **O HTML só muda quando muda a habilidade.** O estado vai em `data-st` e em variáveis do CSS a cada quadro, para o toque e o
  foco não se perderem.
- **No computador, a barra gruda no pé da janela** quando ela é mais baixa que a cena: a cena usa `overflow: clip`, porque o
  `hidden` prenderia o `sticky` dentro dela. No tablet, ela sobe para cima do menu redondo.
- **A garra da reprise vai até um poder.** O Meteoro pede dois: o encaixe enche até a metade e só acende quando ele sai.
- **O terceiro encaixe é o da arma** (24/12/2026): o ícone dela, colorido, com a recarga, a garra que falta em % e os 3 s do
  começo da luta ("Preparando"). Pronta não quer dizer que sai já: a etiqueta diz "sai sozinha na hora certa". Sem arma, o
  encaixe fica hachurado e diz de onde ela vem.
- **A troca rápida** (24/12/2026, o dono: "quando clicar nelas ter uma forma de mudar rápido pra outra skill"): a etiqueta traz
  as opções do encaixe (`petSkillSwapHtml`). A habilidade e a arma trocam num toque, porque são de graça; o Elixir se gasta, então
  tem botão próprio, e a etiqueta fecha depois do gole. A arma mostra uma linha por habilidade, a mais melhorada (`pet.arm_swap`).
- **A troca vale na próxima luta:** o encaixe trocado no meio dela fica apagado (`data-st="espera"`) e diz isso. Sem esse estado,
  ele pareceria pronto numa luta que ainda usa o de antes.
- **Na etiqueta, só a frase do estado muda a cada segundo.** A lista fica num elemento à parte, para o toque e a rolagem não se perderem.
- **A arma no covil** (`.petlairarm`): o ícone em 36 px e a chance embaixo do nome. Ao lado, no celular, uma cobria a outra.

### Indicadores na borda da fase

A área da luta é oval. Em `.petoval`, a leva, o turno e o clima descem pela esquerda. Moedas e pó
dividem a primeira linha da direita, com o baú e os objetivos abaixo. A hora de Brasília fica no
eixo da cena. Use fundo escuro discreto nos dois temas. As setas indicam ganhos e perdas por
condição. Um traço inclui os casos em que só o comportamento muda. O toque abre o detalhe.
A leva abre o relato completo da defesa. No computador ele também fica na ficha lateral.

Na defesa do Vale e da Fronteira, a fila das habilidades depende de `#pet-actbar`, mesmo sem os dados de clima e idade. O Chat ocupa o canto esquerdo no celular. A régua de idade atravessa
a divisão da cena com a ficha, com o retrato sobre a linha, sem uma segunda faixa. O tempo
perdido aparece hachurado em vermelho e já está descontado dos dias que faltam. O balão acompanha
o retrato e respeita as duas bordas, inclusive no nascimento e no fim da vida.

### Conta temporária

Na entrada, **Jogar sem login** fica abaixo do Google, com contorno claro. No jogo, uma faixa
`.viewbanner` própria abaixo da marca mostra o risco de perder o acesso e **Vincular ao Google**.
Ao criar um token, o visitante vê apenas a validade de 30 dias e a orientação para criar outro ao vencer.

O modelo da entrada não contém credencial. Ao criar um token no perfil, **Copiar recado para a IA**
preenche uma cópia privada com o valor e o vencimento. O aviso ao lado explica onde é seguro colar.
O botão de copiar só o token continua disponível para quem configura a credencial separadamente.

### Começar pelo agente

O destaque da entrada é **Jogue aidlepets.com** com **Copiar comando** e o guia público `/agente.md`.
Os três botões de entrada têm a mesma largura (até 300 px), 52 px de altura e 12 px de intervalo.
Antes dos botões, os agentes encontram só o guia da API: nenhum botão da página é para eles.
**Como funciona?** fica abaixo dos botões. No palco, o retrato dispensa a sombra quadrada da ficha do jogo.
Em colunas estreitas, só aparecem os dois acompanhantes que ficam acima da placa do nome.
O modelo para um bichinho existente fica recolhido. O comando não contém credenciais.

Ao começar pela API, o agente recebe um token de jogo de 30 dias e um link privado para a pessoa.
O endereço `/retomar` recebe o segredo no fragmento, fora da requisição HTTP. A tela de aviso o remove
do histórico. Só **Assumir meu bichinho** confirma a entrega e abre a sessão de visitante de 365 dias.
Uma prévia ou uma sessão de outra conta não consome o link. Ele vale 7 dias e funciona uma vez.
O agente não recebe cookie nem pode gerar outro link com o token de jogo.
O aviso de visitante explica que o perfil não dá acesso. **Entregar rancho** abre a confirmação antes de gerar um link. Cada emissão
invalida a anterior. Assumir o rancho encerra as sessões anteriores e preserva os tokens de jogo.

## Monstrodex em Mais → Álbum (29/12/2026)

O catálogo agrupa as 63 espécies por família. A grade usa a largura da coluna disponível, com três, quatro ou
sete posições por linha. A busca aceita o nome da espécie, o apelido, a família e a natureza, sem depender de
acentos. Os filtros continuam selecionados ao voltar. A estrela de pesquisa e o símbolo ✦ de brilhante têm
leituras diferentes. Quem só viu a espécie vê o nome, quem a criou também vê o retrato. As abas Espécies e Formas raras dividem o mesmo painel e mostram o progresso de cada coleção.
A ficha de uma espécie substitui o painel inteiro.

A ficha ocupa o lugar da grade. Um único retrato animado usa a pintura da ficha em tamanho grande. Cada botão
demonstra uma ação e depois devolve o bichinho ao repouso. Com movimento reduzido, mostra uma pose. As miniaturas
ficam paradas. A idade só vai até onde aquele exemplar chegou. Abaixo da história, as linhas de afinidade cruzam
as colunas Normal e Brilhante. Um traço indica que falta registro. Os botões da lista de exemplares identificam
cada um pelo apelido, idade, brilho, origem e data. A coleção do dono também aparece depois das opções de nascimento
quando ele já criou bichinhos e está sem ativo.
