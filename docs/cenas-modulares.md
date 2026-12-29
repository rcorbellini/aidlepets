# Cenários: da pintura ao jogo

Os 17 lugares seguem o mesmo caminho desde 25/12/2026. Um lugar **não é uma imagem de fundo**: é uma pintura repartida em
peças que têm frente e fundo, que se mexem e que o bichinho usa, mais as camadas que ninguém vê e que dizem onde ele anda, onde
aparece e de onde vêm os monstrinhos. O visual segue o [nosso tom](bichinho-arte.md#o-tom-dos-cenários-25122026).
A conferência no jogo está em [Como testar um lugar vivo](cenarios-producao.md), e o antes e o depois de cada um, na
[revisão dos cenários](revisao-cenarios/README.md).

As bancas da Feira, o mapa, as miniaturas dos cartões e as salas da expedição são pinturas da mesma mão, com um caminho mais curto:
veja [Os pacotes que não são um lugar](#os-pacotes-que-não-são-um-lugar).

## Os arquivos de cada lugar

Ficam em `docs/cenas/<lugar>/`. A cena do jogo mede 188 × 300 unidades. As camadas e a receita são sempre na grade de 376 × 600, dois
pixels por unidade. **A pintura pode ter essa medida ou o dobro, 752 × 1200**, que é a de todo lugar novo ou refeito.

| Arquivo | O que é |
|---|---|
| `pintura.png` | a pintura aprovada, já com a luz e a sombra. Parado, o lugar tem de ser igual a ela, pixel a pixel |
| `sol.png` | opcional: o mesmo lugar no dia de sol, com cada coisa no mesmo ponto. Veja [A luz do dia](#a-luz-do-dia) |
| `camadas.png` | 376 × 600, com um número por pixel: 0 barra a passagem, 1 é o chão, e do 2 em diante é uma peça, um cacho, uma água ou uma chama que a receita descreve. As cores da paleta são só para enxergar |
| `receita.json` | o que cada número é e tudo o que não se vê: os contatos, as rotas, os nascimentos, as luzes e as marcas da fauna |

Nada disso precisa de placa de vídeo nem de outro projeto. Quem edita a receita à mão edita um item por linha.

## As camadas invisíveis

`uv run python scripts/cena_camadas.py PASTA` desenha todas por cima da pintura, para conferir com os olhos. As coordenadas são
sempre da grade de 376 × 600, mesmo quando a pintura tem o dobro. O montador amplia o que precisa.

| Camada | Onde está | Quem usa |
|---|---|---|
| **Onde se anda** | o número 1 de `camadas.png`, menos `gap` pixels de folga em volta do que é firme | o passeio, os contatos, as rotas e o lugar de cada monstrinho em volta de quem ele ataca |
| **Nascimento dos monstrinhos** | `spawns.monsters`: o ponto (`at`) e de onde ele sai (`kind`: `mato`, `agua`, `pedra`, `lava`, `neve`, `areia`, `nuvem`, `sombra` ou `portao`) | a entrada de cada um na defesa, com o efeito do lugar de onde sai |
| **Rota de cada monstrinho** | não se desenha: sai do nascimento, pelo chão livre, até o meio do campo (`routes`, em `scripts/cena_pintada.py`) | o caminho que ele percorre até o Primeiro Ovo |
| **Nascimento dos bichinhos** | `spawns.pets`, oito pontos no chão livre | onde cada um aparece quando chega ao lugar |
| **Onde ele para e usa** | `approach` de cada peça e de cada contato, sempre em chão alcançável a pé. `hide` é atrás da peça, `climb` é a altura da subida | beber, cheirar, explorar, treinar, subir, se esconder |
| **Caixote e baús** | `loot`: o pé do caixote da defesa e o dos baús dos chefões, fora das rotas e dos contatos. `narrow` empilha os baús numa coluna. Cada chefão tem o baú dele, pintado ([Chefões: da ideia ao jogo](chefoes-producao.md)) | a recompensa da defesa |
| **Luzes** | `lights` e `glows` | o halo de dia e a clareira no escuro, de noite |
| **Marcas** | `marks` | os pousos e os caminhos da fauna, a fumaça, as folhas |

São 16 rotas nos lugares de sobrevivência, uma para cada lado de onde o servidor manda monstrinho (`petdefense.SURV_LANES`), e
4 no Forte (`LANES`). O Rancho, a Feira, o Campo e a Arena não têm defesa: só o nascimento dos bichinhos. **O servidor continua
dono da luta.** A rota da página muda por onde o monstrinho é desenhado, nunca quando ele chega nem onde o golpe pega.

## As peças e o que se mexe

- **`pieces`**: o que tem frente e fundo. `role` é o papel que o jogo procura (`tree`, `rock`, `lamp`, `bench`… em
  `PET_ACT_SPOTS`, no `app.js`), `foot` é a altura do pé, que decide quem passa na frente, e `radius` é a parte que barra o
  passo. `leaves` são os cachos que balançam, com `sway` de força. `fruits` e `picks` são as frutas que saem do pé.
- **`edges`**: a folhagem da moldura que ninguém alcança. Balança junto do chão.
- **`moves`**: o que corre num laço de 16 quadros: `fall` (queda d'água), `foam` (espuma), `calm` (água parada), `sea` (maré),
  `lava`, `flame` (chama), `shine` (brilho), `flag` (bandeira) e `cloth` (pano). Com `piece`, vai junto da peça e encobre quem
  passa atrás.
- **`contacts`**: o que se usa sem ser peça, porque está na moldura: a margem do poço, o carrinho da mina, a porta da cabana.

A vida de cada lugar (o pinguim, a lagartixa, a libélula, as pombas) é código em `cardline/web/petscenery.js`, no objeto `LIFE`,
desenhada na mesma grade da pintura e guiada pelas marcas. Lugar simples usa `everyday`, que só precisa das marcas.

## Montar, importar e conferir

```bash
uv run python scripts/cena_pintada.py vulcao /tmp/vulcao              # a pintura vira o pacote
uv run python scripts/import_scene.py /tmp/vulcao --place vulcao      # confere e grava em cardline/web/scenes/vulcao
uv run python scripts/cena_camadas.py /tmp/camadas vulcao             # as camadas invisíveis por cima da pintura
uv run -q pytest -q tests/test_scene_bundle.py
```

O importador recusa o contato que não se alcança, a rota que atravessa parede, o nascimento fora do lugar e a peça sem apoio.
Ele grava o atlas em WebP sem perdas e o manifesto com o hash do conteúdo no nome, atualiza `petbundles.js` e tira a versão
anterior daquele lugar. Versione tudo junto. O teste monta os 17 pacotes de novo, em cada luz, a partir de `docs/cenas` e cobra que cada um
seja igual ao que está na página: mexeu na pintura ou na receita, importe de novo.

No navegador, com o servidor de teste no ar (`docs/qa.md`):

```bash
uv run -q --with playwright python scripts/qa_scene.py PASTA_DO_QA --place vulcao   # ou --place todas
```

Ele põe os bichinhos de teste no lugar e confere, em 390, 320 e 1200 px, que o vento mexe a cena, que o movimento reduzido a
deixa parada, que cada contato se alcança a pé e que beber, colher, subir e espantar a fauna respondem.

A página carrega por demanda. Até o atlas chegar, ou se ele faltar, o lugar é uma mancha com as cores da pintura (o pacote
`manchas`). Ficam até quatro lugares na memória.

## Os pacotes que não são um lugar

```bash
uv run python scripts/pacotes_pintados.py                      # todos: bancas, chao, manchas, mapas, miniaturas, moitas e salas
uv run python scripts/pacotes_pintados.py salas miniaturas     # só alguns
uv run -q pytest -q tests/test_scene_bundle.py                 # cobra que o pacote seja igual à receita
```

O script não usa placa de vídeo. Ele grava os atlas em `cardline/web/scenes/` e o catálogo em `cardline/web/petpacks.js`. Cada atlas
só é pedido quando alguém olha aquele desenho.

| Pacote | A fonte | O que a receita diz | Quem desenha |
|---|---|---|---|
| **As bancas da Feira** | `docs/cenas/bancas/`: uma folha por feirante, com os dez níveis lado a lado. Em cima a banca inteira, embaixo o que fica na frente de quem atende. Mais quem atende (`gente.png`, quatro poses) e a obra (`obra.png`) | por nível: o fogo, as luzes da noite e o que se mexe (`vida`: a vela, a bolha, a fumaça, o brilho) | `petstalls.js` |
| **O mapa** | `docs/cenas/mapas/vale` e `fronteira`: 324 × 288, com as camadas do que se mexe | a água, a lava, o portal e os cristais (`moves`), as luzes (`lights`) e as marcas da fauna e da fumaça (`marks`) | `petmap.js` |
| **As miniaturas** | `docs/cenas/miniaturas.json`: o canto de cada pintura que mostra o lugar | `de` (a pintura), `canto` (x, y, lado) e `com` (uma peça por cima) | o cartão do mapa e o relógio |
| **As manchas** | a `pintura.png` de cada lugar, em 24 × 38 quadros de 16 cores | nada | `petScenery.stain`, enquanto a pintura não chega |
| **O tom do chão** (`chao`) | a `pintura.png` de cada lugar, só onde os pés pisam | nada | `PET_SCENES`: a luz de cada bichinho de noite e a cor atrás da cena |
| **As moitas** | `docs/cenas/moitas.png`: quatro moitas de 64 × 48, lado a lado | nada | `petScenery.bush`, no esconde-esconde |
| **As salas da expedição** | `docs/cenas/expedicao/<sala>/`: 480 × 216, com a pintura, as camadas e a receita. As peças soltas (o barco, a ilha no horizonte, a carta do guardião) ficam em `pecas.png` | a água que corre em fileiras (`water`), o que tem quadros (`moves`), o que passa na frente dele, com a linha do pé (`front`), as luzes da noite (`lights`) e o que ele visita à toa (`things`) | `petrooms.js` |

**As salas são mais largas que a cena.** A pintura tem 240 unidades de largura e a cena do celular mostra umas 180. A variante da sala
(0 a 2) só desloca o enquadramento, e a peça continua inteira. Uma peça da frente tem um papel (`as`): `folha` balança com o vento,
`oco` esconde quem entra e nunca fica translúcida, e `ripas` são as tábuas que cedem onde ele pisa. Com `loose`, a peça sai também da
pintura de baixo, e quem aparece atrás dela é o `atras.png` da sala: só os pixels do chão, copiados de um trecho limpo da mesma
pintura. Espalhar a cor da beirada deixava blocos escuros à vista quando a folha ficava translúcida.

**A tabela dos nomes manda no mapa.** O chão de cada lugar é um ponto em pixels da pintura (`PET_MAP` e `PET_MAP2`, no `petmap.js`):
quem está lá fica de pé nele, o anel do chefão abre em volta e a placa vem logo embaixo. Mudou a pintura do mapa, confira os pontos.
O teste cobra que uma placa não caia em cima da outra.

Mudou a pintura ou as camadas de um lugar? Refaça também a miniatura (`pacotes_pintados.py miniaturas`) e o mapa do relógio
(`scripts/relogio_arte.py`).

### A luz do dia

O lugar que tem `sol.png` muda de luz (o dono, 29/12/2026: "Gostei mais dessa versão, pra fazer durante dia ensolarado"). São dez
lugares, três luzes e duas pinturas:

| Quando | O que aparece |
|---|---|
| de dia, no sol e no calor | `sol.png` |
| de dia, nos outros tempos | a mistura das duas, meio a meio. O montador faz (`lights`, em `scripts/cena_pintada.py`) |
| de noite, das 19h às 6h | `pintura.png`, com o escuro da noite por cima |

- **Só a cor muda.** As três usam as mesmas camadas, e o importador recusa uma luz com peça de outro tamanho. Assim a página troca a pintura com a
  cena aberta, e quem está bebendo ou subindo na árvore continua no lugar.
- **A página baixa só a luz de agora.** Com o dobro dos pixels, cada uma pesa de 0,3 MB (a Feira) a 1,9 MB (a Praia, por causa das ondas).
- **Quem tem:** o Rancho, a Praça, a Feira, o Campo, a Arena, o Forte, o Bosque, a Praia, as Dunas e a Pedreira. É ao ar livre, e o sol faz parte do lugar.
- **Quem não tem, de propósito** (o dono, no mesmo dia: "a ideia não é aplicar a todos"): o Pico e a Geleira são gelo, o Pântano é névoa, a Gruta e o Abismo não veem o céu,
  o Vulcão vive do brilho da lava no escuro, e a Cidadela é o lilás acima das nuvens. Continuam com uma pintura só.
- Para olhar uma luz, `petScenery.light('sol')` no console (`'dia'`, `'noite'`, ou nada para voltar ao tempo do jogo). O mapa do relógio usa a do dia sem sol.

### A virada do Natal

A neve cobre a cena por cima da pintura (`petnatal.js`) e poupa a água que se mexe e os contatos. Antes de trocar um lugar ou os
efeitos da semana, simule a entrada e o fim do evento com a página aberta. O ensaio compara a volta pixel a pixel.

```bash
for width in 320 390 1200; do
  for theme in light dark; do
    uv run --with playwright python scripts/qa_natal_cenas.py PASTA_DO_QA "/tmp/natal/$width-$theme" --width "$width" --theme "$theme" || exit 1
  done
done
```

## Pintar um lugar de novo

A pintura é feita na [fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) e entra pronta. A origem de cada uma, com o modelo, a semente e o pedido, está em
[docs/cenas/README.md](cenas/README.md). O que vale para qualquer pintura nova:

1. **A planta manda.** Comece da captura do lugar de hoje, sem interface. Cada marco, contato e saída continua onde está. O que
   muda é a pintura. Assim as interações sobrevivem.
2. **Duas referências:** a planta e a pintura aprovada do Bosque, que dá o traço. Captura de outro jogo
   nunca entra no gerador.
3. **Deixe em 752 × 1200**, com até 240 cores. Não desenhe numa medida menor para ampliar. A luz de sol parte da pintura pronta (image 1), com a
   mesma planta, e pede só outra luz: sombra verde-oliva, contorno marrom, nada de azul.
4. **Mostre ao dono a base vazia e com os quatro bichinhos adultos** antes de recortar
   (`scripts/qa_identidade.py PASTA --base pintura.png`).
5. **Separe as camadas.** Cada peça que tem frente e fundo, cada cacho, cada água. A divisa dos cachos cai nas frestas escuras da
   folhagem, senão a emenda aparece quando eles balançam. Embaixo do cacho a pintura continua inteira: escurecer ali riscava a
   copa.
6. **Escreva a receita e monte.** Confira as camadas invisíveis com os olhos antes do navegador.

O que já deu errado: a queda que rolava inteira mostrava uma faixa na emenda (agora desce em fios, cada coluna no seu tempo). O
lampião borrado do gerador sumia no chão escuro (usamos o do Bosque, com a poça de luz em degraus). O caixote caía em cima da
árvore do Forte (o `loot` ganhou lugar próprio). O chão claro demais da primeira Praça apagava os bichinhos.

## Lugar por lugar

### Praça

A fonte, o canal, a laranjeira, a cerejeira, o banco, a pedra do losango e a barraca de frutas. O piso do largo guarda a rosa dos
ventos. As interações finas (o focinho na bacia, a laranja que sai do ramo, a borboleta que pousa) moram em
`cardline/web/petsquare.js` e leem as marcas `basin`, `crowns`, `butterflies` e `perches`. É a referência de comportamento.

### Bosque

O carvalho de raízes abertas, a queda no poço escuro, o tronco caído, o arbusto de frutas e os dois lampiões. A libélula alterna
entre a pedra e o poço e levanta quando o pet vem beber. Os vagalumes rondam os lampiões e a névoa passa só na mata do fundo.

### Rancho

A cabana de janelas acesas, a casinha, os montes de feno, o poço, o banco, a horta, a árvore florida e o laguinho com o salgueiro.
O gramado fica livre para o baú, a chocadeira e os itens que a pessoa põe. A chaminé solta fumaça e as borboletas rondam a horta.

### Feira

O calçamento fica livre: as quatro bancas são desenhos soltos, um por nível de cada feirante, que entram na fila de profundidade
(`petStalls`). O nível 1 é um balcão de quatro paus e o 10 tem telhado, ouro e prateleiras cheias. Quando a banca sobe, a obra passa
na cena. Os panos das casas ondulam e os pombos ciscam no calçamento.

### Campo de treino

Os seis aparelhos: o poste de golpes, a lenha, os três alvos, as duas barreiras e as placas coloridas. A árvore de frutas dá
sombra no alto e o laguinho recebe a quedinha d'água. Os panos das bandeirolas ondulam.

### Arena

A corda em 13 trechos com frente e fundo, a arquibancada com os toldos vermelho e azul, as duas tendas e os bonecos de treino. A
espera, o ciclo, a reprise, o treino com o treinador e o desafio usam a mesma pintura (`petScenery.still`).

### Forte

O castelo, os quatro portões e o cruzamento de pedra em volta do Primeiro Ovo. Há arma, alvo, saco de pancada, banco e lampião nos
quatro cantos do gramado. As rotas dos monstrinhos são só quatro, uma por portão.

### Vulcão

A mina, a ponte e as duas quedas de lava. A coluna de basalto, a obsidiana e a moita ficam no campo. A lava desce num laço, as
tochas têm chama e a mariposa voa da moita à flor perto da ponte. O piso é mais claro que o basalto, para o bichinho de Brasa não
sumir.

### Praia

A maré avança e recua no alto da tela e molha a areia (`sea`). O pet toma banho em dois pontos da espuma, cochila sob o coqueiro,
sobe na pedra e explora o barco, a estrela e a concha. As gaivotas trocam a pedra pela areia. A faixa clara do meio mantém a tinta
do Kraken visível.

### Pico

O lago gelado é o chão da luta. A cabana, os lampiões, o boneco, o pinheiro solto, o granito e a ponte ficam em volta. O pet bebe
no degelo e se aquece junto dos lampiões. O passarinho vai do braço do boneco à placa, e a neve solta acompanha a rajada da chaminé.

### Gruta

A água-marinha e a ametista ficam no campo, com o corredor entre elas. A cascata cai no poço à esquerda. O morcego sai da
estalactite quando alguém vem beber, e as gotas abrem anéis na pedra. Os lampiões, os cogumelos e os cristais acendem de noite.

### Pedreira

A carga pende da grua e balança presa pela corda. A picareta bate duas vezes quando o pet chega para explorar. O bloco com as
ferramentas serve para subir, o palete amarrado para vasculhar e o lampião para se aquecer. A lagartixa toma sol no bloco e foge na
escalada.

### Pântano

As duas pontes, os salgueiros, a canoa e a ilha de musgo claro no meio. A raiz e os juncos ficam no campo. O sapo pula da pedra
para a folha, a canoa balança quando alguém chega perto e os peixes sobem para soltar uma bolha. A névoa fica nas margens.

### Geleira

O arco de gelo com as cascatas congeladas, a rocha e os cristais. As quatro placas boiam em ritmos diferentes. O pinguim desliza,
mergulha e volta quando alguém vem beber, e a onda balança a placa de baixo.

### Dunas

O portal do sol, o rosto de pedra, os obeliscos, a coluna e o oásis com a palmeira. O pet bebe na margem seca, cochila sob a
palmeira e sobe na coluna. O escaravelho passeia na beira da sombra e foge duna acima. O vento risca a areia em rajadas baixas.

### Cidadela do céu

O altar, as colunas com glicínias, os dois laguinhos e a escadaria sobre as nuvens. As pombas descem do altar para beber, a
glicínia solta pétalas e as ilhas do fundo derramam água.

### Abismo

As costelas do Devorador no alto e a ponte em ruínas embaixo, com a chama fria subindo entre os arcos. Os cogumelos azuis e os
cristais magenta marcam a borda no escuro. O lampião é a única luz quente.
