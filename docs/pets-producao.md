# Bichinhos: da ideia ao jogo

O caminho para fazer ou refazer um bichinho: a pintura, o esqueleto e os movimentos. A regra visual está na
[bíblia](bichinho-arte.md#os-bichinhos-vivos-28122026). Quem é cada um está na [lore](bichinho-lore/bichinhos/). As pinturas saem da
[fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) (`~/asset-factory`). Os scripts estão em `oficina/pet`.

O desenho nunca mexe na regra. A vida, o dano, o segundo do golpe e o lugar de cada um vêm da simulação.

## O que existe

São 63 espécies: nove corpos em sete elementos. O corpo e o elemento de nascença dão a chave (`bolota-raio`), em
`petart.species_key`. O Rabo-de-Cuia é o `anfibio-mare`. O nome que a pessoa deu ao bichinho nunca escolhe o desenho.

| O quê | Onde |
|---|---|
| A pintura de cada idade | `docs/cenas/bichinhos/<espécie>/<idade>.png` |
| A pintura inteira, para a ficha e a cena: a pele sem os olhos em cima e os olhos embaixo | `docs/cenas/bichinhos/<espécie>/<idade>-pintura.webp` |
| De que osso é cada pixel dela (o osso + 1) | `docs/cenas/bichinhos/<espécie>/<idade>-partes.png` |
| Os ossos, os olhos e a boca | `docs/cenas/bichinhos/<espécie>/boneco.json` |
| O nome, quem é, o pedido e a semente | [docs/cenas/bichinhos/pedidos.json](cenas/bichinhos/pedidos.json) |
| As peças das formas raras | `docs/cenas/raros/` |
| O que se usa nos cuidados (a mão, a pena, a corda) | `docs/cenas/mimos/` |
| O emblema do lendário | `docs/cenas/emblemas.png`, de `scripts/bichinho_emblemas.py` |
| O que é só dele (a ficha) | `petart.rig`, que a página recebe em `sprite.rig` |
| O montador | `uv run python scripts/pacotes_pintados.py bichinhos raros mimos emblemas` |
| O que a página lê | `cardline/web/petmodels.js`, `petpacks.js` e `cardline/web/scenes/`, os três gerados |

A página faz o resto, em seis arquivos:

| Arquivo | O que mora nele |
|---|---|
| [petbones.js](../cardline/web/petbones.js) | a conta: dobra a pele em volta dos ossos e refaz a linha de fora |
| [petmoves.js](../cardline/web/petmoves.js) | as 35 ações, e o jeito de cada família |
| [petfaces.js](../cardline/web/petfaces.js) | os olhos, a boca, a cicatriz, a medalha, a bochecha |
| [petrares.js](../cardline/web/petrares.js) | as formas raras |
| [petwhole.js](../cardline/web/petwhole.js) | a pintura inteira, na ficha e na cena |
| [petrig.js](../cardline/web/petrig.js) | junta tudo, desenha e diz onde estão a boca, os olhos e as mãos (`petRig`) |
| [petcares.js](../cardline/web/petcares.js) | as coisas dos cuidados |

O cachorrinho das compras usa o mesmo caminho (`docs/cenas/bichinhos/quadrupede-feira`), mas não é espécie: tem uma idade só, não entra na conta
das 63 nem no Monstrodex, e o pedido dele fica em `ajudantes`, no `pedidos.json`. Quem o põe na cena é o [petcourier.js](../cardline/web/petcourier.js).

O `petart.py` ainda faz os quadros de 24, 32 e 48 pixels. Eles servem aos programas que jogam pelo token e ao navegador que
embaralha a leitura do canvas. O relógio tem a arte dele, tirada da página.

## Uma pintura, todos os movimentos

Cada idade é uma pintura só, parada, em três quartos, olhando para a direita. A página tem os ossos dela e gira cada um na junta. Por
isso uma ação nova vale para os 63 de uma vez, e uma espécie nova já nasce sabendo as 35.

O arquivo da idade traz quatro quadros do mesmo tamanho, um embaixo do outro:

| Quadro | O que é |
|---|---|
| 1 | a pele, sem a linha de fora e sem os olhos |
| 2 | de que osso é cada pixel. Vermelho: o osso + 1, vezes 8. Verde: o vizinho + 1, vezes 8. Azul: quanto é do osso. O primeiro pixel é a marca (8, 16, 24) |
| 3 | a pele escondida: o que aparece quando o braço sai da frente da barriga |
| 4 | de que osso é cada pixel escondido |

São dois pixels por unidade da cena, a mesma grade dos lugares. Esta pele é a das listas, da tela pequena e de quem ainda está sendo montado; no
mapa, ele tem o dobro ([No mapa](#no-mapa-o-dobro-dos-pixels)). A linha de fora fica de fora da pintura de propósito: girada, ela
quebraria. A página a refaz em cada quadro.

No `boneco.json`, cada idade diz:

| Campo | O que é |
|---|---|
| `w`, `h`, `pe` | o tamanho de um quadro e onde fica o pé |
| `caixa` | o corpo dentro do quadro: esquerda, alto, direita, baixo |
| `tinta` | a cor da linha de fora, tirada do tom mais escuro dele |
| `ossos` | `[nome, pai, junta x, junta y, ponta x, ponta y, altura]`, de pai para filho. A altura diz quem passa na frente |
| `olhos` | `[x, y, largura, altura]` de cada um. De perfil, só um |
| `boca`, `bico` | o meio da boca e a ponta do focinho, de onde sai o golpe |
| `riso` | a boca fechada: o canto, as linhas (`d` é o traço) e a cor. Só na boca curta. A comprida (o sapo) e o bico ficam na pintura |
| `corpo` | só quando a idade se mexe com outro corpo: o filhote do Rabo-de-Cuia é `girino`, e a Bibi é `quadrupede` do jovem em diante |
| `olhar`, `aro` | quem tem o olhar firme (o Taku, o Dante) e quem precisa de um aro claro no olho (o Tamanduá) |

Os nomes dos ossos são fixos, e é por eles que a ação acha a peça:

| Osso | O que é |
|---|---|
| `body`, `head`, `neck1` a `neck3` | o tronco, a cabeça e o pescoço (só a serpente) |
| `earn`, `earf`, `crest` | a orelha de perto, a de longe, e o que cresce no alto: a crista, a folha, a antena |
| `armn`, `armf` | o braço ou a asa, de perto e de longe |
| `leg1` a `leg6` | as patas, uma por osso |
| `tail1` a `tail3` | a cauda |
| `knot`, `scarfa`, `scarfb` | o nó do laço e as pontas dele |
| `gem` | a gema no alto do casco (só o Jougofix): treme um instante depois do corpo e acende na cor da afinidade |
| `fin` | a barbatana grande que faz de asa (só a Bibi): abre na preparação, bate no golpe, abana no passo e dobra no sono |

## A ficha: a pintura inteira

O dono (29/12/2026): "os personagens quando clica no perfil deles que amplia fica distorcido" e, depois de ver uma pele com o dobro dos pixels, "Pra
mim foi quase imperceptível, se o desenho original já sai em qualidade alta pq não usa ele na ficha?". Onde ele aparece grande, ele é a pintura de
640 px, com oito pixels por pixel da cena.

- **O esqueleto é o mesmo.** O `petRig` diz a pose, e o `petwhole.js` recorta a pintura por osso e a dobra numa malha, na placa de vídeo. Movimento
  novo no `petmoves.js` já vale para os dois.
- **O que é só dele continua:** o laço da raridade, a afinidade nas pontas, a íris, o brilhante, a cicatriz, o dente, a medalha e a forma rara. O que na
  cena é um carimbo de pixels aqui é um traço. Marca nova se desenha nos dois lugares.
- **Os olhos são os da pintura**, com a íris dele por cima. Fechado, bravo ou com dor, a pálpebra é um traço.
- **Ela só chega quando é pedida:** perto de 30 KB por bichinho, na ficha, na página de entrada (`whole` no `<pet-portrait>`) e na cena. Nas listas do
  jogo, com dezenas deles, fica a pele de dois pixels.
- **Sem placa de vídeo, ou num navegador que altera os pixels**, fica a pele de dois pixels.
- A peça da forma rara tem a dela em `docs/cenas/raros/<peça>-pintura.webp`.

## No mapa, o dobro dos pixels

O dono (29/12/2026): "E pq quando ele vai por mapa perde tanto q qualidade?". De três tamanhos lado a lado, ele escolheu o do meio: "Vamos de opcao
2". Na cena, ele tem **quatro pixels por unidade**, o dobro do chão e dos monstrinhos. Isso também o separa deles, que é um pedido antigo.

- **A mesma pintura, em meia medida.** O `petwhole.js` a lê com quatro pixels por unidade (`HALF`) e usa a mesma malha da ficha (`FULL`, oito).
- **Só onde a tela mostra.** Precisa de quatro pixels de tela por unidade: todo celular e o computador de tela boa. Na tela com dois, fica a pele de
  dois pixels. Tela nova que desenha o bichinho se registra em `PET_SCENE_CANVASES`, ou passa por `petSharp`.
- **Ele é montado aos poucos, numa fila:** um por vez, em fatias de 7 ms, e no aparelho lento metade do tempo continua da cena. Até ficar pronto,
  aparece a pele de dois pixels. Uma Praça com vinte leva uns três segundos.
- **A linha entre duas peças vai com a da frente.** No corpo, ela ficava como um risco do braço que já saiu dali.
- **A pele escondida é refeita da forma do membro inteiro**, na cor de quem está em volta. A da pele de dois pixels, ampliada, era um borrão.
- **A linha de fora se fecha por último**, em cada quadro, depois de dobrar. Sem ela, a beira que dobra sai cortada.
- **O roteiro de captura espera** `petRig.painted(sprite)`, ou fotografa a pele de dois pixels.

## As ações

Cada uma é uma linha em `ACTS`, no `petmoves.js`. Ela não fala de osso: fala do que o corpo faz (o avanço, o pulo, o achatar, a cabeça,
a cauda, as patas), e o esqueleto de cada família traduz.

| Para | As ações |
|---|---|
| Andar | `idle`, `walk`, `run`, `swim`, `fly`, `roll` |
| Lutar | `attack`, `critical`, `power`, `guard`, `hurt`, `dodge`, `victory`, `defeat` |
| Viver | `eat`, `drink`, `pick`, `sleep`, `sit`, `dig`, `watch` |
| Sentir | `happy`, `angry`, `sad` |
| À toa | `look`, `sniff`, `shake`, `scratch`, `yawn`, `stretch` |
| Com alguém | `talk`, `pet`, `hug`, `dance`, `tug` |

- **A família que faz do jeito dela** tem a versão em `OWN`: a serpente dá o bote com o pescoço, o golem desce o punho, o sapo anda aos
  pulos, o fantasma nunca pisa no chão, o inseto cai de costas.
- **`hit` é o quadro da batida.** Ele cai no segundo do dano, na defesa, na Arena e nos chefões (`petRig.cue`). Mudou a duração de um
  golpe? O preparo começa antes, e o contato continua na hora certa.
- **O golpe chega no alvo.** O corpo avança até o adversário que está perto (`aim`). Quem está longe solta o tiro pela boca ou, no golem,
  pela mão.
- **Parado, ele não fica parado.** De tempos em tempos olha em volta, fareja, coça, sacode, boceja ou se espreguiça, cada um no
  momento dele.

## A ficha: o que é só dele

`petart.rig` manda só o que ele tem. **Tudo o que está na ficha aparece em todo corpo**, e o teste cobra.

| Na ficha | No corpo |
|---|---|
| `rarity` | a cor do laço: creme, verde, azul, roxo ou ouro. O lendário ganha o emblema do elemento, atrás da cabeça |
| `element2` (a afinidade) | as pontas da cauda e das orelhas tingidas. Quem não tem as duas mostra nas mãos ou nas patas |
| `tone`, `iris` | o desvio de cor da semente e a cor dos olhos. O épico e o lendário têm os olhos na cor da raridade |
| `shiny` | o tom girado. Quem é cinza ou branco fica dourado |
| `forms` | a proporção: a forma de força engrossa o braço, a de vida alarga o corpo. Quem não tem a peça mostra em outra |
| `rare` | a peça da forma rara, no adulto e no veterano |
| `quirks` | a orelha caída (ou a pálpebra), a mancha num olho, os olhos de duas cores, o dente |
| `marks` | a cicatriz, a barriga ou a magreza, e a medalha da defesa no laço |
| `style` | o mimado tem a bochecha corada. O selvagem mostra a presa |
| `stage` | o filhote tem a cabeça enorme e a bochecha corada. O veterano tem a sobrancelha prateada e o broche de ouro no laço |

O equipamento não é vestido no corpo de ninguém: fica no inventário, no combate e no ícone. O campeão da Arena leva o fio de ouro em
volta. O rastro e a aura do ateliê continuam em volta dele.

## Passo a passo

1. **A identidade antes do desenho.** Leia a lore da família e escreva o que falta: quem é, de onde vem, a peça que só ele tem.
2. **Pinte o adulto** até ele se reconhecer em preto, em um segundo. O pedido está em `pedidos.json`: os da mesma família mudam só a
   descrição e o lugar do laço. A imagem 1 é um pedaço da nossa Praça, que dá o traço e o tamanho do pixel.
3. **Peça o mapa das peças:** a mesma pintura em cor chapada, uma cor por peça que se mexe. O pedido também está lá (`mapa`).
4. **Corte e ponha os ossos.** A ferramenta mede cada peça, acha as juntas, preenche a pele escondida e reduz para a grade. Olhe as
   peças com a régua e corrija à mão o que ela errou, quase sempre uma pata fina ou a antena.
5. **As outras idades nascem do adulto.** O esqueleto dele muda a proporção, e a pintura vai junto. Um acabamento por cima refaz o
   traço. Confira se nenhuma pata se perdeu: o filhote de cinco patas e o de três já aconteceram.
6. **Monte:** `uv run python scripts/pacotes_pintados.py bichinhos`.
7. **Olhe se mexendo**, e não parado (abaixo). O defeito de junta só aparece no movimento.
8. **Registre a pintura** em `pedidos.json`: o nome, quem é, o pedido, a semente e de onde ela partiu.
9. Rode `uv run -q pytest -q tests/test_pet_rig_art.py tests/test_scene_bundle.py tests/test_pet_relogio.py`.
10. Rode `uv run python scripts/arte_checklist.py` e a arte do relógio (`scripts/relogio_arte.py`).

### A ferramenta que corta

Ela fica na [fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets/tree/main/oficina/pet), em `oficina/pet`. Precisa da placa de vídeo só para pintar. Quem não a tem pode
fazer os quatro quadros e o `boneco.json` em qualquer editor: a página só lê o formato acima.

| Arquivo | Para |
|---|---|
| `especies.py`, `pede_adultos.py`, `pede_mapas.py` | montar os pedidos da pintura e do mapa |
| `escolhas.json`, `mapas.json` | qual pintura e qual mapa valem para cada espécie |
| `partes.py`, `ver_partes.py` | do mapa às peças, e a folha com a régua para conferir |
| `ajustes.json` | as correções à mão: `ajuste` (a peça certa de um pedaço), `pernas` (uma por pata, da junta ao pé), `olhos`, `area` |
| `cresce.py`, `pede_acabamento.py` | as outras idades, a partir do adulto |
| `ossos.py`, `monta.py`, `exporta.py` | os ossos, os pesos, a pele escondida e os arquivos que vêm para cá |
| `nitido.py` | a cor sem mancha: apaga o olho pintado, separa o traço da pele, e acha a boca |
| `cheia.py` | a pintura inteira e as partes dela, no quadro da cena |
| `pecas.py` | as formas raras e as coisas dos cuidados |

## No campo

- **A tela tem um número par de pixels por unidade** (`petSceneDensity`: 2, 4 ou 6). O chão tem dois, e com três ele saía serrilhado.
- **Tudo em volta dele se mede por ele.** A meia largura é `petRig.girth`, e o alto é `petTopRow`. Um número fixo servia para o bichinho de 24 pixels e hoje
  cai dentro do corpo de um e longe de outro.
- **O que é do olho pousa no olho** (`petEyesAt`): a faixa de quem ficou cego, a tinta, o vento.
- **Dois juntos ficam à distância dos corpos** (`petMeet`, e `half` no `petintent.js` da Praça). Um golem e um inseto não se abraçam na
  mesma distância que dois insetos.
- **A tela à parte dos efeitos tem os dois pixels por unidade** (`petApart`). Com um, o corpo aparece borrado no meio da brincadeira.
- **A cena engole o erro de um quadro** (`petFrame`) e escreve só no console. Uma animação quebrada parece uma animação parada. Por isso a
  varredura `qa_vida.py`.
- **Com "reduzir movimento"**, a pose muda e o corpo não balança.

## O que aprendemos

- **O serrilhado vinha da tela, não da pintura.** Três pixels de tela para dois da pintura deixam um grosso e um fino. Depois vieram o
  corpo maior, a linha de fora sempre fechada e o canto do degrau meio transparente (`soft`).
- **A média dos grãos deixa a linha fina inteira.** Pegar um grão só fazia a antena girada sair pontilhada.
- **A peça cortada pela metade voa.** O pé que só aparece pela ponta, atrás do corpo, precisa do pedaço que falta até o corpo, escondido. E o
  que passa da junta é do pai.
- **A pele escondida é de quem encosta nela.** Presa ao osso errado, ela vai embora com a mão.
- **A referência manda mais que o pedido.** Pedir um girino mostrando o adulto trouxe oito sapos com patas. Mostrando o girino antigo, vieram oito girinos.
- **O que o dono aprovou se confere na lista, e não na memória.** A água da cuia é azul em qualquer afinidade, e a tinta da afinidade a tinha coberto.
- **Ponha o desenho de antes ao lado do de agora, nas quatro idades, ampliado.** Olhando só o novo, os 13 que já tinham nome pareciam certos. Lado a lado, a Bibi tinha
  virado uma bola em pé, a gema do Jougofix parecia asa e o Breu tinha perdido a pedra. Suba a `main` num worktree, com uma cópia do mesmo banco de teste: a mesma luta sai
  igual nos dois.
- **Para trocar a matéria sem perder a pose, repinte por cima.** O Breu ficou de pedra a partir da própria pintura dele, e o mapa das peças serviu de novo.
- **O pano é do laço, e de mais nada.** O gerador gosta de repetir o tecido: a barbatana da Bibi e o pé da gema do Jougofix saíram cor de laço. Ou muda de cor, ou parece que
  a raridade mora ali.
- **Orelha do tamanho do corpo é asa.** A barbatana da Bibi abaixava na raiva, como toda orelha, e cobria o corpo: ela parecia deitada na hora do golpe. Com osso próprio, ela abre.
- **A peça das costas segue as costas.** A casca e as placas se medem na silhueta de cada um (`seat`, no `petrares.js`): na linha da nuca à cauda, para fora, e, se a asa as tapa,
  mais embaixo. Pedra é larga, grossa e escura: fina e clara, ela parecia asa de inseto.
- **O pedido de quatro patas às vezes traz um braço.** O Tamanduá veio com braço e com pata. Conte as patas antes de cortar.
- **Quem não tem pescoço se inclina inteiro.** O fantasma se partia ao meio para comer.
- **Quem caiu deita no chão.** A cauda se estende para o lado dos pés, a antena e o braço pousam, e a sombra fica embaixo do corpo. Girar o
  desenho em pé noventa graus deixa a cauda atravessando o chão.
- **A pata some embaixo de quem deita por cima dela.** Esticada até o pé, ela virava do avesso.
- **O filhote não é o adulto menor.** A cabeça cresce, o corpo e as pernas encolhem, o olho aumenta. E há quem mude de corpo: o filhote do Rabo-de-Cuia é um girino,
  sem patas, porque foi essa a forma que o dono aprovou, e a Bibi nasce uma bola de dois pés. A lore diz quem é assim. Leia antes de crescer o adulto.
- **O pé de um lado só vira parte do corpo.** O filhote redondo de um pé andava mancando. Sem nenhum, ele pula, e fica bem.

- **A redução que mistura cores esfumaça o rosto** (o dono viu no Taku, 29/12/2026). A boca de três pixels saía marrom, no meio do caminho entre o traço e a pele, e o
  olho pintado, apagado com a cor do cílio, deixava uma mancha que só aparecia de olho fechado. O traço e a pele se separam **antes** de reduzir, e a cor de volta vem de
  pele lisa, longe de qualquer beira.
- **Troque só o que está errado.** A redução nova no corpo inteiro apagou as rachaduras do Mino, os veios do Breu e as escamas da serpente. Na cena, ela vale só em volta
  dos olhos e na boca curta.
- **Quem pinta o quadro escolhe um grão de verdade.** Ficar com a média dos grãos inventava uma cor a cada quadro. Agora a média escolhe, e fica o grão mais perto dela.
- **Antes de melhorar a redução, pergunte se precisa reduzir.** O dobro dos pixels da pele antiga deu trabalho, e o dono quase não viu diferença na ficha.
  O desenho bom já existia. No mapa, o dobro só valeu quando passou a sair dele.
- **A marca pousa na pele, e não na cabeça.** O capuz do Jougofix e a franja do Taku são do osso da cabeça. A cicatriz, o dente e a sobrancelha procuram a cor da pele embaixo do
  olho, e o broche procura o pano do laço.

## Conferir

Com o servidor de teste no ar ([qa.md](qa.md)):

```bash
uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" folha.png --especies ave --resumo --acoes walk,attack,hurt,eat,defeat
uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" taku.gif --especies bolota-raio --acoes idle,walk,attack
uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" ouro.png --especies golem --ficha '{"rarity": "lendario", "forms": ["forca"]}'
uv run -q --with playwright python scripts/qa_vida.py "$SCRATCH/qa"                          # tudo o que ele faz, atrás de erro
uv run -q --with playwright python scripts/qa_vida.py "$SCRATCH/qa" encontro.gif --so par:cumprimentar --especies golem-mare,inseto-raio
uv run -q --with playwright python scripts/qa_briga.py "$SCRATCH/qa" bosque bosque.gosma,bosque.morcego --saida briga.gif --quadros 24
uv run -q --with playwright python scripts/bichinho_medicao_web.py "$SCRATCH/qa"             # se a cena continua leve
```

O que olhar:

- A silhueta se reconhece em preto, a 24 pixels, e não se confunde com a de um monstrinho do lugar.
- Ele se acha no chão de todo lugar, de dia e de noite.
- Nenhum pedaço se solta, some ou pisca andando, comendo e caindo. O teste monta os 63, nas quatro idades, em todas as ações.
- As patas se alternam, e o pé que pisa não escorrega.
- O golpe encosta no alvo, dos dois lados, no quadro em que a vida cai.
- O laço, a afinidade e a idade se leem na miniatura de 36 pixels e no alfinete do mapa.
- A brincadeira encosta nele: a mão na testa, a corda na boca, a bola na cabeçada, no menor e no maior corpo.

## A origem da pintura

Está em [docs/cenas/README.md](cenas/README.md#os-bichinhos): o modelo, a licença, as referências e o que foi retocado. Nenhum desenho
de outro jogo entra no gerador nem no repositório.

## O relógio

O app do Amazfit tem a arte dele, tirada da página: as 63 espécies, em cada idade, em pé, de lado e dormindo. Mexeu numa espécie? Rode
`scripts/relogio_arte.py`. `tests/test_pet_relogio.py` cobra. Quem já tem o app só vê a arte nova quando o instala de novo.
