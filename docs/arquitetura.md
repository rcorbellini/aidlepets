# Arquitetura

Como as peças do aidlepets se encaixam. O README explica o uso. Aqui fica onde cada coisa mora. O código veio do
cardline (por isso o pacote ainda se chama `cardline`); a parte de cartas saiu na virada (`docs/decisoes.md`, "O aidlepets
sem as cartas").

## O banco (SQLite, `data/cardline.db`)

| Tabela | Guarda |
| `push_subscriptions` | os aparelhos que recebem os avisos com o site fechado (Web Push): o endereço do serviço de push e as chaves de cada um |
| `runs`, `collection`, `cards` | as aberturas, a coleção e as cartas que vieram na cópia do banco do cardline (22/12/2026): o gacha e a reserva leem delas, e nada aqui as escreve |
| `notifications` | os avisos de cada conta, até 100 por conta; os não lidos da mesma negociação viram um só (`count`); `pushed_at` marca o que já foi para os celulares |
| `users`, `sessions`, `shares` | contas (`@nome`, perfil público, `prefs`), sessões (só o hash do cookie) e os compartilhamentos que vieram do cardline |
| `pet_defense`, `pet_assists` | a defesa de cada lugar, por conta (`petdefense.py`): o nível de agora, o recorde, o começo da rodada (`since`) e, num JSON, a última falha, as últimas rodadas e o que rendeu; e a ajuda de um bichinho na defesa de outra conta, por dia, que vira moedas para ele |
| `pet_pulls`, `pet_cards` | o gacha (`pet.derive`): cada pipeline que virou monstrinho (as cartas escolhidas, as de fora, a raridade e o brilho) e as cartas travadas de cada conta |
| `pet_gear` | o baú de equipamentos de cada conta (`petgear.py`): o tipo, o desenho, a raridade, o nível, a pedra, quem usa (`pet_id`) e de onde veio |
| `pet_looks` | o visual do bichinho que a conta comprou ou ganhou (`petlook.py`): a tinta, o chapéu, o rastro |
| `pet_bosses`, `pet_boss_hits` | o chefão de evento de cada trecho de seis horas (a vida que sobra, quando caiu) e o que cada conta bateu nele, com os combos e se já recebeu o prêmio |
| `pet_live` | a luta ao vivo (`petlive.py`): cada rodada da Reunião e dos chefões, a mesma para todos no lugar, com a sala de quando ela abriu, as ações ao vivo (quem entrou, saiu ou trocou o foco), quando fechou e a parte de cada bichinho; fica dois dias |
| `pets`, `pet_events`, `pet_battles` | o bichinho de cada conta (`pet.py`): um ativo e os do salão (os que morreram e os aposentados), com o estado num JSON (`state`: as barras, a saúde, as forças, a afinidade com cada elemento, a comida, as moedas e o que a rede aprendeu), o elemento e o lugar (`place`) em colunas, para achar quem está onde; o diário dele (`ref` garante uma vez só: a pipeline, a visita do dia; o boletim da hora, `kind` `report`, `petreport.py`, guarda os números em `data` e se refaz por cima a cada conta); e as lutas, com as jogadas para a reprise |

O banco ainda guarda as outras tabelas do cardline (as listas, as negociações, os selados, o feed), que vieram na cópia e ficaram paradas.
As migrações ficam em `db.MIGRATIONS` e rodam em `db.connect`. Os backups antes de cada mudança de esquema ficam em
`data/cardline-antes-v<N>.db`.

## O servidor (`server.py`)

- **Middlewares, de fora para dentro:**
  - `CanonicalHost`: quem chega pelo Cloudflare vai para https e para o domínio público, com redirecionamento 308.
  - `CacheRules`: define o `Cache-Control` de cada resposta.
    - API: `no-store`.
    - Arquivos com dono, e a raiz (que redireciona por usuário): `private`.
    - Página: `no-cache`. O `app.js`, o `app.css` e o `campo.css` pedidos com a versão atual no endereço (`?v=`, o
      começo do md5, que o `page_html` põe no HTML) ficam um ano (`immutable`): no plano grátis o Cloudflare às vezes
      atende o Brasil pelos EUA ou pela Europa, e revalidar cada arquivo era uma ida e volta até o PC de casa.
    - Logos (`/brand/`) e ícones: um dia.
  - `AuthGate`: toda a `/api` exige sessão, menos `/api/auth/*` e `/api/profiles/*`.
    - O cabeçalho `X-Cardline-Owner` mostra os dados de outra conta, só com `GET` e nos limites da visita ao perfil.
    - Sem sessão, só as rotas de `PUBLIC_READ` de um perfil público.
    - Com `Authorization: Bearer cl_…`, quem entra é um token de acesso (`with_token`, antes até do `/api/auth`):
      só as rotas do escopo (`auth.TOKEN_SCOPES`, uma lista do que pode), só a conta de quem criou, e o `Viewer` leva o
      `scope`, então `auth.is_admin` responde não. As rotas `/api/tokens` (criar, listar, revogar) só aceitam a sessão.
- **Páginas:**
  - `/` leva quem entrou para `/@nome` (302); sem sessão, é a entrada.
  - `/@nome` é a mesma página com `data-profile`; o servidor põe `data-site="aidlepets"` no `<body>`.
  - `/privacidade` é pública.
  - `/fotos/{conta}/{nome}` serve as fotos de perfil.
- **A agenda:** uma thread que roda a varredura do bichinho (`pet.sweep`), as sessões de chefão (`petsessions.refresh`)
  e os avisos. No ensaio (`--ensaio`), ela não liga.
- **As rotas do bichinho pelo cardline.com.br:** a regra de caminho do túnel manda `PET_ROUTES` para cá; o `AuthGate`
  aceita essas rotas de qualquer host (`pets_any_host`).
- **Configuração:** `Settings` vem de `config.load_settings()`, com o `cardline.toml` e, por cima, o
  `data/config.toml`; `config.for_site("aidlepets")` acerta a porta, o endereço público e a pasta de dados do site.

## O bichinho (`pet.py`, `petbrain.py`, `petart.py`)

- **O tempo:** o estado fica em `pets.state` e anda quando alguém olha (`pet._open` chama `advance`, em passos de 15
  minutos: as barras, a saúde, o que o lugar dá e a morte). Quem olha o bichinho de outra pessoa não grava nada. A
  agenda do servidor passa a cada 10 minutos (`pet.sweep`): enterra quem morreu e avisa o dono, uma vez por episódio,
  da fome, da doença e da velhice (o sino e o push). Ela só grava se o estado não mudou enquanto fazia a conta.
- **A semente** (`pets.seed`, das cartas da pipeline) decide a aparência (`petart._genes`), o temperamento
  (`petbrain.temperament`), o talento em cada força (`aptitude`), quanto ele vive (`lifespan`) e os gostos (`taste`,
  `fondness`, `sensitivity`). Nada disso fica no estado: sai de novo da semente.
- **A aparência que é dele** (além da semente): `state.quirks` (o jeito, sorteado no nascimento: o lado, a orelha
  caída, a mancha, o dente, os olhos de duas cores; para os de antes, sorteado uma vez do id e da semente),
  `state.origin` (o tom da arte das cartas de origem, `origin_hues`, com as imagens de `ART_DIR`, que o servidor
  aponta para `settings.images_dir`), `state.fed` (a média da barra de comida, em `advance`) e `state.deeds.defense` (o
  recorde dele na defesa, em `petdefense._reward`). `marks(state)` tira daí a história que o desenho mostra (as
  cicatrizes pelas `losses`, a barriga ou o magrinho, a medalha), e `rhythm` o ritmo da cena (vai em `habits`).
- **O elemento** (a natureza) é o de nascimento, na coluna `pets.element`, e não muda (`_element`; só o nascido sem
  elemento desperta, na primeira afinidade que chega a `AFF_MIN`). A afinidade (`state.aff`) decide o segundo
  (`element2`, com folga para não ficar trocando), que entra na paleta, no treino e no tempero do poder. `ELEMENTS` diz a força que cada um puxa e segura e o
  que muda nos sentidos da rede (`tune`); `WHEEL` e `edge` dizem quem vence quem.
- **As formas** (`_grow`): a fase vem da experiência; a forma (jovem), a marca da criação (adulto, `_style`) e a
  segunda forma (veterano) ficam no estado e mudam o desenho.
- **Os cuidados** (`act`): os catálogos `ITEMS`, `PETTING`, `SCOLDS` e `PLAYS`. Cada tipo tem o efeito nas barras e as
  ligações que molda (`petbrain.mold`), na medida do gosto do bichinho.
- **O treino:** `train` roda a rede (obedece ou teima) e, se obedece, guarda `state.game` (o `token`, o rastro da
  decisão e a facilidade) e devolve o mini jogo. A página joga (`PET_GAMES`, no `app.js`) e manda a nota de 0 a 1 para
  `train_finish`, que vale uma vez, em até 10 minutos. A nota vem do navegador e é aceita como veio: nada de valor
  depende dela (`docs/decisoes.md`). `solo` pula o jogo, com a nota tirada do foco.
- **Os lugares** (`PLACES`): o lugar fica no estado e na coluna `pets.place`. `view` devolve em `scene` os bichinhos
  das contas que quem olha pode ver (`feed.visible`) e que estão no mesmo lugar, até 6. No rancho não aparece ninguém.
  O treino é num lugar, o campo (`TRAIN_PLACE`): `train` leva ele até lá antes (com `_travel`, que para a defesa de onde
  ele estava), `train_finish` dá mais com os amigos acordados de lá (`company`), e parado lá `advance` repete o último
  treino sozinho (`drill_stat`, contado em `state.stay.drills`). O campo e o rancho não têm defesa (`petdefense.OF`).
- **Os itens do rancho** (`petranch.py`, tabela `pet_decor`): a máquina (`spin`, `roll`, `give`), os lugares (`arrange`,
  `slots`) e o efeito (`effects`). O que está posto vai para `state.home` (`[[chave, nível], ...]`, posto em dia pela
  leitura do dono, pela troca da reserva e pelo nascimento), e `advance` usa só isso: os multiplicadores do descanso, da
  fome, da alegria, da saúde e do envelhecer, e o que acontece de tempos em tempos (`_home_tick`: colher, a afinidade, a
  prática, a experiência e o costume na rede), com um relógio por item em `state.home_t`.
- **As pipelines** entram pela leitura do dono (`pet.absorb`, em `GET /api/pet`): as `runs` que terminaram ou falharam
  desde o nascimento, uma vez cada (`pet_events`, `UNIQUE (pet_id, kind, ref)`), até 20 por leitura. Vale também para
  as pipelines da linha de comando, e o `pipeline.py` não sabe do bichinho.
- **A rede** (`petbrain.py`): 354 neurônios de integrar e disparar com vazamento, em numpy, em populações: os sentidos
  (`SENSES`, Poisson na taxa do que ele sente), o humor (`MOODS`) e os motores (`EXPRESS`, `DECIDE`, `FIGHT`), com
  inibição lateral dentro de cada grupo. A decisão é de quem disparou mais (`Activity.winner`). O temperamento sai da
  semente; o hábito enfraquece o estímulo repetido; o elogio, a bronca e a nota do jogo mexem só nas ligações que
  chegam nos motores (`trace` e `learn`), e o costume de cada cuidado nas que ele molda (`mold`), então o aprendizado
  cabe no JSON. A mesma semente, o mesmo estado e o mesmo `salt` dão os mesmos disparos, e os testes dependem disso.
- **O desenho** (`petart.py`): quadros de 24×24 em texto (cada caractere é o índice de uma das vinte cores, em base
  36), gerados da semente, do corpo (nove famílias, sorteadas no nascimento com o peso do elemento e guardadas em
  `state.body`), dos elementos, da fase, das formas e da criação. A luz é de 16 bits: cada parte grande é um volume, e a
  distância até a borda dá a curva (`_levels`); o contorno é escuro embaixo e da cor do corpo em cima (`_render`). O
  desenho do bichinho mora no servidor para ser testado e sair igual em toda tela. A página pinta cada quadro uma vez
  numa tela pequena (o `petrig.js` monta o bichinho pintado a partir do esqueleto), desenha o cenário de cada lugar (`petDraw`: a pintura e as peças vêm do `petscenery.js`, e o que
  entra por cima, do `petLayout`; `docs/cenas-modulares.md`) e a animação de cada cuidado (`PET_FX`, pelo `fx` que o servidor
  devolve em cada resposta: o tipo, o gosto, o quanto ele gostou).
- **O equipamento** (`petgear.py`, tabela `pet_gear`): o baú é da conta, e um item por bichinho (`pet_id`). O que a pessoa não quer guardar é a regra do desmanche (`petscrap.py`, em `users.prefs`), a mesma no lote e no automático. O item é
  o tipo, o desenho, a raridade, o nível, a pedra e a semente; o nome, o material, os bônus e o poder saem disso
  (`describe`). O desenho do bichinho recebe o tipo, o desenho e as cores (`petart.sprite(gear=...)`). Morrer ou se
  aposentar devolve o item ao baú (`release`); o baú cheio desmonta o pior comum para caber o novo.
- **A defesa** (`petdefense.py`, tabelas `pet_defense` e `pet_assists`): cada conta tem um nível e um recorde por lugar.
  A rodada é uma simulação de 0,2 em 0,2 segundo num caminho de 100 unidades (`simulate`): os monstrinhos do nível
  (`roster`, sempre os mesmos para o lugar e o nível) andam, cada posto bate no mais adiantado que está no alcance
  dele, e quem chega na casa tira vidas. O resultado depende só do lugar, do nível e do time (`signature`), então a
  conta guarda a última falha e não simula de novo o que já falhou (`state.fail`). O andamento (`advance`) é como o
  tempo do bichinho: anda quando o dono olha, na viagem (`leave` e `arrive`) e na varredura da agenda (`pet.sweep`),
  rodada a rodada desde `since`, até 12 horas. O que rende vai para o estado do bichinho (moedas, comida, experiência) e
  para o baú (equipamento); a ajuda dos outros bichinhos vira crédito em `pet_assists`, que o dono do ajudante recebe na
  leitura dele (`collect`). A página busca a rodada de agora (`GET /api/pet/defense`, com o caminho de cada
  monstrinho e cada golpe) e só reprisa (`petDefenseDraw`), no tempo do servidor.
- **Os talentos** (`petpower.TALENTS`, `mods`, `offer`, `preferred`): `state.talents` (os aprendidos) e `state.offers`
  (as escolhas que esperam: o nível e as três opções). `_grow` abre uma oferta a cada cinco níveis; `_settle` resolve
  as do teimoso e do arisco (e as que não têm mais o que ensinar viram força); `act("talento")` ensina a mais antiga.
  `petdefense.fighter` aplica os `mods` (e a assinatura do time leva os talentos), e `_talent_marks` manda as marcas
  para o desenho.
- **Os chefões de evento** (`petdefense.boss_at`, `_boss_hit`, `collect_boss`, `boss_view`; tabelas `pet_bosses` e
  `pet_boss_hits`): o horário e o lugar saem do trecho de seis horas, sem nada guardado; a vida e quando caiu ficam em
  `pet_bosses`, e o que cada conta bateu, em `pet_boss_hits`. Cada rodada da defesa (também as de segurar o muro, com
  o dano do último combo guardado em `state.fail_combo`) bate no chefão do lugar se ele estava lá naquela hora. O
  prêmio é pago na leitura do dono e na varredura.
- **O clima** (`pet.CLIMATE`, `weather`, `LIKES`, `weather_like`): o tempo sai do lugar e do trecho de três horas, sem
  nada guardado. `advance` aplica o gosto do elemento na alegria e no descanso, passo a passo; `petdefense.fighter`, no
  golpe; `habits`, nas atividades à toa (e manda o gosto para a página). `view` põe o tempo em `scene.weather`.
- **As expedições** (`pet.TRIPS`, `trip_length`, `_trip_go`, `_trip_back`): `state.trip` guarda o destino, a saída, a
  volta, o porquê do tempo (a personalidade) e a semente da sorte. `act("expedicao")` manda; a leitura do dono e a
  varredura (`sweep`) trazem de volta quando dá a hora. Longe, a defesa de lá espera (`petdefense.advance`), ele não
  ajuda os outros (`team`) e a personalidade não age (`autonomy`).
- **Os laços** (`pet.BONDS`, `bond_level`, `_rivalry`): `state.bonds` (os combos com cada bichinho, por id) e
  `state.rivals` (quem venceu ele, o placar). A simulação conta os combos do dono com cada um (`mates`) e aplica o laço
  no combo (`bonds` no lutador, que entra na assinatura); `petdefense._combos` grava. `_others` diz, de cada bichinho
  da cena, o laço e a rivalidade com o de quem olha.
- **O visual comprado** (`petlook.py`, tabela `pet_looks`): o catálogo (`LOOKS`), comprar, usar e tirar (`act`, pela
  ação `estilo`), o que o desenho precisa (`sprite_args`: a tinta, o chapéu e as cores dele, o rastro) e a vitrine
  com a prévia (`pet.wardrobe`, `GET /api/pet/looks`). `state.look` guarda o que ele usa.
- **As formas raras** (`pet.RARE_FORMS`, `_awaken`, `album`): `state.rare_form` guarda a que despertou; `_awaken` roda ao
  crescer e na leitura do dono; o álbum lê todos os bichinhos da conta e separa por elemento: as formas achadas, as
  combinações já tentadas (a forma e o jeito de quem cresceu, com quem e se deu forma rara) e a dos que ainda crescem
  (o que já saiu e o que seria hoje: `_ranked` para a forma, `_style` para o jeito). O desenho é `petart._rare`.
- **Os poderes e os combos** (`petpower.py`): o golpe de todo dia de cada elemento (`BASIC`, um efeito pequeno a cada
  acerto; a faísca do Raio entra em `shots` com o tipo 6), o poder de cada elemento e o combo de cada par são dados
  (`POWERS`, `combo`), e quem os aplica é a simulação da defesa: o poder sai a cada `every` golpes, com o estouro e o efeito
  (`fx`: queimar, molhar, prender, atordoar, marcar, rachar, empurrar, puxar, saltar), e o elemento pesa no tempo do
  efeito como pesa no dano. Quem do time está com o poder pela metade e alcança o ponto solta junto, e dois ou mais
  juntos fazem o combo. No chefão de evento, todos alcançam (o golpe e o combo): até 19/11/2026 o combo olhava a
  distância, e o 1º posto, o do dono, a 34 do meio, ficava fora dos combos na própria conta. A rodada gravada leva `powers_log`, `combos_log` e, em cada monstrinho, `fx` (os efeitos e
  quando duram); o fogo entra em `shots` (tipo 4) e o combo também (tipo 5), para a barrinha de vida acompanhar.
  `simulate` devolve a conta dos combos e quem fez o primeiro de cada tipo, e `advance` guarda em `state.combos` do
  bichinho do dono (`_combos`, com o diário). A assinatura do time começa com "poderes;": a falha guardada antes deles
  não vale mais, e a conta simula de novo. A página recebe a tabela (`petpower.table`, em `view` como `powers`) e só
  desenha (`petMagic`, no `petmagic.js`). Cada ficha da luta traz em `areas` até onde vai o que ele faz (`petfighter.areas`), e a página o
  marca no chão (`petReach`).
- **O gacha** (`pet.derive`, tabelas `pet_pulls` e `pet_cards`, coluna `pets.stash`): `choose` escolhe as cartas (as
  mais marcantes que ainda não viraram monstrinho na conta; quantas, pelo tamanho da pipeline), `species` tira a semente
  só dos ids das cartas escolhidas (as mesmas cartas, o mesmo monstrinho em qualquer conta), e as cartas dão o elemento e as forças
  do começo. `_roll` sorteia a raridade e o brilho com `secrets` e as chances de `odds`/`shiny_odds`, que crescem com as
  cartas de fora (`luck`). `pet_pulls` guarda a pipeline usada (uma vez cada) e o que saiu; `pet_cards`, as cartas
  travadas na conta. Com um ativo, o novo nasce na reserva (`stash`): o tempo dele não passa, e `swap` move as horas do
  estado o tanto que ele ficou parado (`_thaw`). As consultas do bichinho vivo usam `pet.LIVE` (nem no salão, nem na
  reserva).
- **A personalidade** (`pet.personality`, `pet.autonomy`): a força de cada traço sai do temperamento (a semente), da
  teimosia (o respeito, a criação e o que a rede aprendeu a favor de teimar) e da marca da criação. `autonomy` decide,
  hora a hora desde `state.will_at`, o que ele faz sozinho (comer, dormir, sair do lugar, voltar para casa, fazer
  carinho, treinar), com a sorte da semente e da hora; roda na leitura do dono e na varredura, antes da defesa, para a
  defesa do lugar antigo andar até a hora em que ele saiu. A teimosia também age no `train` (troca a força) e no `ir`
  (empaca). Na cena, os `habits` de cada bichinho (`pet.habits`) dão os pesos das atividades à toa.
- **O sono por conta própria** (01/01/2027, `pet.drowsy`): ele dorme sozinho com a barra de energia zerada, e o dorminhoco, com um
  gomo (`DOZE_PIPS`, `DOZE_LAZY`). Quem gasta a energia passa por `_tire`, que guarda em `state.spent` a hora em que ela zerou; a
  leitura e a varredura o põem para dormir (`_doze`), o dorminhoco cochila na hora cheia (`autonomy`), e `state.doze` diz que ninguém mandou. Num evento (`fighting`) ele não
  dorme, e quem cochilava acorda quando o evento começa (`rouse`, também na agenda de 30 s). A pose e a frase (`mood`) e o cochilo
  da cena (`habits`) seguem a mesma régua: dormindo na tela é só quem dorme, ou está no ponto de dormir.
- **A luta** (`pet.simulate`): acontece inteira no `POST`, sem o outro dono, e o `log` guarda as jogadas, o lugar e
  quem o elemento favoreceu. A página só reprisa.
- **A luta ao vivo** (`petlive.py`, 05/12/2026): a Reunião, o chefão de evento, o chamado do covil e a Rainha andam em
  rodadas de todos (`pet_live`), não mais uma por conta. A rodada abre com a sala do lugar; quem chega, quem sai e a troca
  de foco entram como ações no passo seguinte (`join`, `leave`, `focus`, chamados por `petdefense.arrive`/`leave` e
  `petreunion.set_focus`), e os dois motores (`petreunion.fight` e `petdefense.simulate` com `shared`) refazem a rodada
  sem mudar o que veio antes. A rodada fecha uma vez só (`_close`), na primeira conta, página ou varredura que passar do
  fim dela; o que é de cada bichinho entra quando a conta dele anda (`credit`, em `petdefense._advance`). A página escuta
  `GET /api/pet/ao-vivo` (SSE, assíncrono, com um comentário a cada 25 s para o Cloudflare) e busca a defesa de novo a
  cada versão (`petlive.bump`, na memória do servidor). A Arena segue o mesmo jeito no `pet.py`: o ciclo abre com a luta
  guardada (`_round`), quem chega ou sai no meio entra como ação 2 s à frente (`arena_join`, `arena_leave`, com
  `petarena.brawl` refazendo a luta), e o placar sai no fim (`close_cycles`, na agenda); a página escuta
  `/api/pet/ao-vivo?lugar=arena`.

## A página

Uma página só (`cardline/web/`), sem build. As rotas ficam no hash, o estado em `S` e o polling em `refresh()`.
Veja `cardline/web/CLAUDE.md`.

## Contas e perfis

- **Entrar** (`auth.py`):
  - no domínio público, pelo botão do Google (cliente web, PKCE);
  - pelo IP da rede de casa, pelo código em google.com/device;
  - a sessão é um cookie de 30 dias, e o banco guarda só o hash dele.
- **Perfil:** o endereço `@nome` sai do primeiro nome, nunca do e-mail. Todo perfil é público, inclusive o de visitante.
  A escolha de aparecer na entrada (`ranked`) é independente.
- **Tokens de acesso** (`auth.TOKEN_SCOPES`): o escopo `bichinho` alcança só as rotas do jogo.
- **Excluir a conta** (`accounts.py`): apaga tudo o que é dela, o bichinho e as linhas que vieram do cardline. A conta do
  administrador não sai por ali.
- **Os jogos de cartas** (`games.py`): o bichinho nasce das cores das cartas de uma abertura, então a página ainda recebe o
  nome de cada jogo (`/api/meta`).
