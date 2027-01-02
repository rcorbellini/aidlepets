# Itens: da ideia ao jogo

O caminho para fazer ou refazer qualquer coisa que se guarda, se veste, se come ou se põe no rancho. A regra visual está na
[bíblia](bichinho-arte.md#os-itens-pintados-28122026). Quem é cada coisa está na [lore](bichinho-lore/itens/) e, no rancho, em
[lugares/rancho.md](bichinho-lore/lugares/rancho.md). As pinturas saem da
[fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) (`~/asset-factory`). Os scripts estão em `oficina/itens`.

O desenho nunca mexe na regra. O efeito, o preço, a chance e o nome são do servidor.

## O que existe

| O quê | A regra | A folha |
|---|---|---|
| O equipamento: 18 formas em 11 materiais | `petgear.KINDS` e `petgear.MATERIALS` | `comum`, `incomum`, `raro`, `epico`, `lendario` |
| Os únicos e o emblema de cada elemento | `petunique.UNIQUES` | `unicos` |
| As relíquias | `petgear.RELICS` | `reliquias` |
| As armas e o lugar vazio | `petarms.ARMS` | `armas` |
| As comidas, os remédios e os elixires | `pet.ITEMS` | `comidas` |
| Os berrantes, as trombetas e o baú de cada tamanho | `petshop.HORNS`, `petsessions.HORN_FORMS`, `petshop.CHESTS` | `conta` |
| O que se acha: a cápsula, a moeda, a pedra, o pó | `pet.py` (a expedição) | `achados` |
| O caixote da defesa, a trouxa, a taça e a medalha | `petdefense`, `petarena` | `premios` |
| O baú do Ladrão de Presentes, fechado e aberto | `petnatal` | `ladrao` |
| As coisas do rancho, o baú de lá e a máquina | `petranch.ITEMS` | `rancho` |
| O papel do bilhete da encomenda | `petshop` | `bilhete` |
| O ovo | `pet.py` (a chocadeira) | `ovo` |
| O relicário do Primeiro Ovo, no centro da defesa | `petdefense.LIVES` | uma peça solta, `relicario` |

As folhas ficam em `docs/cenas/itens/`, em dois arquivos cada: `<folha>.png` com os desenhos grandes e `<folha>-p.png` com os pequenos,
na mesma ordem. As peças que a página monta na hora ficam em `pecas.png`: o ovo, a chocadeira em duas partes, a máquina, o balanço em duas
partes e o relicário. O fundo das duas aberturas é `palco-ovo.png` e `palco-capsula.png`. A [receita](cenas/itens/receita.json) diz onde está
cada uma, e [pedidos.json](cenas/itens/pedidos.json), o pedido e a semente da pintura.

| O quê | Onde |
|---|---|
| O montador | `uv run python scripts/pacotes_pintados.py itens` |
| O que a página lê | `cardline/web/petpacks.js` e `cardline/web/scenes/itens/`, os dois gerados |
| O desenho de qualquer item | [petitems.js](../cardline/web/petitems.js) (`petItems`) |
| O rancho, a máquina, o ovo e a chocadeira | [petranch.js](../cardline/web/petranch.js) (`petRanch`) |

## Quem é cada item

**A raridade é a matéria.** Ela muda do que a peça é feita e como foi feita, e não a cor de uma borda:

| Raridade | A matéria | A mão |
|---|---|---|
| Comum | couro, pano e madeira | costurada em casa, com ponto grosso |
| Incomum | bronze e cobre | batida no martelo, com rebite |
| Raro | prata e aço | fundida e polida |
| Épico | cristal e ametista | facetada, com a luz por dentro |
| Lendário | ouro e âmbar | ornada, de quem fez para durar |

**É feito para pata, e não para mão.** A luva é a pata de quatro dedos. O elmo tem lugar para as orelhas. A braçadeira é a peça curva
que se amarra na perna da frente. Se a peça servir numa pessoa, refaça.

**A pedra é o elemento.** Cada peça do equipamento tem uma pedra só, sempre à vista. O dono: "o item também deveria ao menos mudar a cor
pra ficar coerente com o novo elemento". Trocar a pedra na forja muda a cor dela, e o corpo da peça fica. Nos únicos muda também a luz
em volta e o emblema do canto.

**Cada um tem o que é só dele.** Os quatro berrantes dividem o chifre e mudam a cor e o enfeite. Os três elixires dividem a rolha e o anel de
ouro e mudam o vidro. A comida rara é a mesma comida, com a luz do elemento.

**O equipamento não se veste.** O dono pediu o corpo do bichinho à vista com qualquer equipamento. A peça aparece no ícone, no inventário e
no golpe.

## As medidas

Cada coisa tem **dois desenhos**, e um nunca é o outro esticado:

| Família | O grande | O pequeno |
|---|---|---|
| Os itens | 48 | 24 |
| O rancho, o bilhete e o baú do Ladrão | 64 | 32 |

- Na tela, o desenho vai em uma ou em duas vezes: 24, 48 ou 96 pixels; no rancho, 32 ou 64. Medida no meio (18, 28, 36, 40, 72) borra ou come
  linha. Precisa de um tamanho que não existe? Mude o lugar, não o desenho.
- Na cena, dois pixels da pintura fazem uma unidade. O pequeno ocupa 12 unidades, e a coisa do rancho, 32.
- `petItems.img` escolhe sozinho: abaixo de dois terços do grande, vai o pequeno.
- A linha de fora tem um pixel, na cor mais escura da própria peça. O grande tem até 30 cores, e o pequeno, até 18.

## A pedra na folha

A pintura traz a pedra em verde-esmeralda. O recorte a passa para cinco verdes puros, em que o vermelho é igual ao azul. Só a pedra tem esse
verde, e a página o troca pela cor do elemento (`GEMS`, em `petitems.js`). Sem elemento, ela é clara. O mesmo truque veste outras coisas:

- a metade de cima da cápsula, na cor da raridade que saiu;
- as pintas do ovo, na cor de quem vai nascer.

Verde que não é para trocar (a folha, o vidro, o musgo) não pode ficar nesse tom puro. O recorte cuida disso quando a pedra está desligada.

## O que se mexe

A folha é parada. O que vive na cena do rancho está em `LIVE`, no `petranch.js`: cada coisa é a pintura, com um pedaço dela que se move. O fogo
respira, a água corre, a lona cede, o balanço vai e vem. O lugar de cada pedaço está em `pontos`, na receita, em pixels da pintura.

- **O movimento sai da própria pintura.** Um laço de poucos quadros, feito uma vez e guardado. Nada de desenhar a chama por cima da chama.
- **O que balança inteiro é outra peça.** O balanço tem a armação parada e o assento, que vai e vem atrás dela. Os dois saem da mesma pintura.
- **A miudeza anda na meia unidade.** A faísca, a bolha e a pétala têm o pixel da pintura.
- **Sem tempo, tudo para.** Com "reduzir movimento", na máscara e no painel, a coisa é só a pintura.
- **O que dá luz abre a noite.** O forno, o braseiro, a lanterna, a fonte da juventude, o observatório e a casinha entram em `GLOW`.

## O ovo, a chocadeira e a máquina

A pintura do ovo é uma casca cinza-clara com seis pintas verdes. A página lê as cores do ovo que o servidor manda e veste a pintura com elas.
O que se sabe antes de abrir aparece na casca: o lendário certo é de ouro, com a cinta acesa. O de sorteio leva só a cinta fina do piso. A
surpresa fica para a abertura.

A chocadeira e a máquina de cápsulas são da mesma mão, e a abertura das duas tem três tempos: a manivela que gira, o suspense com a luz da
raridade vazando e o clarão. A tela delas tem 128 × 96 pixels da pintura (`PET_STAGE`), sempre em duas ou três vezes.

- **A chocadeira é uma pintura só, cortada em duas.** O armário com o ninho e a redoma de vidro saem da mesma grade, e por isso encaixam. O ovo
  entra entre as duas, atrás de uma faixa de palha.
- **A redoma sobe, a câmera chega perto e a casca racha.** A lamparina fica apagada enquanto não há ovo.
- **Cada abertura tem o seu canto do vale.** O ovo abre no celeiro, de noite, e a cápsula, na barraca de brinquedos. O fundo é escuro e vazio no
  meio, onde a coisa acontece.
- **A raridade só aparece na luz do suspense.** Antes disso, só o lendário certo se conhece pela casca.

## O relicário

O pilar, o berço de ouro e o Primeiro Ovo são uma pintura de 64 pixels de altura, igual em todo lugar. O que muda na luta vai por cima
(`petRelicCv`): a luz desce na janela com as vidas, e a casca racha em dois terços e em um terço. Os retângulos do Ovo e da janela estão em
`pontos.relicario`.

## A mesma peça em outra matéria

O gerador nunca repete uma forma só pelo pedido. Quando duas coisas são a mesma, com outra matéria ou outro estado, a forma entra como imagem:

- **O molde.** Os quatro berrantes são um chifre só. O molde liso, sem cor nem enfeite, foi desenhado em código e entrou como referência, com o pedido
  "mantenha exatamente esta forma, esta curva e esta posição". Cada um ganhou a sua matéria e o seu enfeite por cima.
- **A pintura escolhida.** A castanha de ferro partiu da castanha, e a greva de bronze, da greva de couro. O baú do Ladrão aberto partiu do fechado: mesma
  caixa, mesmo lugar, e só a tampa levantada.

## O que fica em volta dele

As auras e as asas do ateliê não são pintura: são luz em volta do bichinho, desenhada na hora (`petAround`). A volta abre com a largura do corpo de cada um
(`petRig.girth`), e por isso serve no filhote e no veterano. Na loja, `petVeilImg` mostra o próprio bichinho com a aura, num quadrado de 80 pixels.

## Passo a passo

1. **A identidade antes do desenho.** Leia a lore dele, ou escreva: o nome, para que serve e a forma que se reconhece em preto.
2. **Uma pintura por peça**, só ela, de frente e um pouco de cima, com a luz da esquerda. Peça três sementes.
3. **O fundo é liso e de outra cor.** Lilás claro para couro, bronze e ouro. Pêssego claro para prata, cristal e o que for azul, lilás ou branco.
   Fundo da cor da peça fura o recorte.
4. **Escolha em 48 e em 24 pixels**, em cima da carta da raridade, com o desenho antigo do lado. A pintura mais bonita grande costuma perder para a
   mais simples.
5. **Recorte para a grade.** A linha de fora fecha em um pixel, a cor vem da pintura e a pedra vai para o verde puro.
6. **O outro material é a mesma peça** com a cor girada. A pedra, a lente e a correia ficam.
7. Escreva a chave na receita, rode o montador e olhe a vitrine e as telas (abaixo).
8. **Registre a pintura** em `pedidos.json`: o pedido, a semente e de onde ela partiu.
9. Rode `uv run -q pytest -q tests/test_scene_bundle.py`. Ele cobra um desenho para cada item do jogo, a pedra de cada peça e o ponto de cada coisa
   que se mexe.

Item novo no servidor sem desenho quebra o teste. Faça a pintura no mesmo PR.

## A receita

| Campo | O que diz |
|---|---|
| `folhas` | por folha: os dois lados, quantas colunas e a ordem das chaves |
| `materiais` | a cor do meio de cada material no servidor e o nome dele na chave do desenho |
| `pecas` | o retângulo de cada peça solta em `pecas.png` |
| `pontos` | onde fica, em cada pintura, o que se mexe ou o que a página precisa achar |

As chaves dizem a família: `elmo-0-couro`, `unico-capa_kraken`, `reliquia-dragao`, `arma-onda`, `comida-mel`, `achado-moeda`, `rancho-forno`. Os da
conta e os prêmios não têm prefixo: `berrante`, `bau-60`, `taca`.

## Na página

- `petItems.img(chave, { size, cls, gem })` devolve a imagem. Se a folha ainda não chegou, ela se preenche sozinha.
- `petItems.look(peca)` diz a chave e a pedra de uma peça do inventário.
- `petItems.sprite(chave)` é o desenho para a cena, com dois pixels por unidade (`petCvDraw`).
- `petRanch.draw(tela, chave, x, y, t)` põe a coisa do rancho na cena, pelo pé.
- `petRanch.eggs.img(ovo, sabido)` veste o ovo.

## O que aprendemos pintando

- **O nome engana o gerador.** Luva virou mão de gente, monóculo virou lupa, braçadeira virou caneca. Descreva a forma ("a pata redonda, com quatro
  dedos curtos"), e não o nome.
- **Peça a pedra em toda pintura**, com o lugar e o tamanho. Sem isso ela some ou aparecem três.
- **Metal claro precisa de contraste.** O aço só com a cor girada parecia pedra em cima da carta azul. O meio escureceu, e o brilho ficou.
- **O enfeite miúdo não chega a 48 pixels.** Duas ou três formas grandes chegam.
- **Três sementes bastam.** Quando as três erram, o pedido é que está errado.
- **A peça em pé encosta embaixo.** A coisa do rancho pisa duas linhas acima da beira, para o capim do pé não ser cortado.
- **A parte da cor do fundo fura.** O creme da cápsula e o reflexo do vidro sumiam no recorte. Encha o miolo depois de tirar o fundo.
- **O ouro miúdo apaga na redução.** A linha entre as moedas vence a cor delas. Clareie a linha antes de reduzir.
- **Símbolo vira letra.** O redemoinho do elixir saiu como um S escrito. Descreva as duas cores que se abraçam, e não a letra.
- **O emblema tapa o canto.** No único, o elemento vai por cima do desenho, no alto, à direita. A ponta que diz o que a peça é olha para a esquerda. Se saiu virada,
  pinte de novo a partir dela, com a luz de volta à esquerda. Espelhar só serve quando a luz vem de frente.
- **Risco dentro de um círculo vira rosto.** A medalha com o nome riscado lia como uma cara a 24 pixels. Lisa e com a mordida na beira, ela lê. O cogumelo virado, com o
  furo no meio, virou um olho.
- **O pequeno perde coisa.** A folha solta, a corda e a etiqueta que ajudam em 48 viram sujeira em 24. Tire-as só do pequeno.

## Conferir

Com o servidor de teste no ar ([qa.md](qa.md)) e um bichinho nascido:

```bash
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte equipamento   # as formas em cada material, no grande e no pequeno
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte unicos        # também: reliquias, armas, comidas, itens, achados
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte rancho        # as coisas do rancho, a máquina, os ovos e a chocadeira
uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/qa" "#/inicio/bichinho?aba=itens"  # a grade do baú e as cartas, em 390, 320 e 1200 px
uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa"                               # todas as telas: o esticado, o que não chegou e o que vaza
```

O `qa_itens.py` abre as treze telas em que os itens aparecem, nas três larguras. Rode depois de mexer num desenho ou no CSS. Uma medida solta entorta o
pixel sem avisar: o baú do visor da cena ficou em 19 pixels, com um desenho de 24, e só a varredura viu.

O que olhar:

- Dá para dizer o que é a 24 pixels, em cima da cor de cada raridade.
- As cinco raridades da mesma forma lado a lado: a matéria muda, e a peça é a mesma.
- A pedra aparece em toda peça e troca com o elemento.
- Nada borrado: a medida na tela é uma ou duas vezes a do desenho.
- No rancho, o pé encosta no chão, e o que se mexe não arrasta pedaço do resto.
- Com "reduzir movimento", a cápsula e o ovo abrem direto no fim.

## Os ícones dos eventos

Cada evento tem um ladrilho de 48, 38 e 24 pixels, como os dos talentos. Quem é cada um está na [lore](bichinho-lore/magias/icones-eventos.md). As folhas ficam
em `docs/cenas/eventos/`, e a página desenha por `petEventIcon` (`app.js`).

1. **Evento novo:** escreva na lore a coisa que ele é. Uma só, com duas cores fortes, que não se confunda com as outras a 24 pixels.
2. Peça na [fábrica](https://github.com/rcorbellini/asset-factory-aidlepets) uma **Pintura nova** do tipo **Ícone de talento**, e escolha a semente em 24 pixels.
3. Ponha a chave e a cor do fundo em `receita.json`, e o pedido e a semente em `pedidos.json`. A chave é o `kind` do evento em `petagenda.KINDS`.
4. Guarde a pintura como `<chave>.png` numa pasta, com as outras, e rode `uv run --extra arte python scripts/icones_eventos.py --pinturas PASTA --ver prova.png`.
5. Rode `uv run python scripts/pacotes_pintados.py eventos` e os testes de `tests/test_scene_bundle.py`.

**Chefão novo** não pede pintura: a cara sai da que ele já tem. Basta a chave `chefe-<chave>`, com a pintura e o quadrado (`canto`) na receita.

O teste cobra um ladrilho para cada tipo de evento e para cada chefão. Sem ele, a página mostra a coroa (`padrao`), e nunca um buraco.

## A origem da pintura

Está em [docs/cenas/README.md](cenas/README.md#os-itens): o modelo, a licença e o que foi retocado. Nenhum desenho de outro jogo entra no gerador nem no
repositório.

## O relógio

O app do Amazfit tem a arte dele, tirada da página. O rancho dele mostra o baú e a chocadeira: mexeu num dos dois, rode `scripts/relogio_arte.py`.
