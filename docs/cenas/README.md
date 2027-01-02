# A origem das pinturas

Cada pasta guarda a pintura, as camadas e a receita de um lugar. As pastas `bancas`, `mapas`, `expedicao`, `monstros`,
`chefes`, `bichinhos`, `raros`, `mimos`, `itens`, `magias` e `eventos` guardam os desenhos que não são um lugar inteiro. O que cada arquivo é, como montar e como conferir está em
[Cenários: da pintura ao jogo](../cenas-modulares.md).

As pinturas saíram do FLUX.2 klein 4B (licença Apache 2.0), no PC do dono, em 752 × 1200 e 6 passos, e foram reduzidas para
376 × 600 com até 240 cores (os dez lugares com luz do sol ficaram em 752 × 1200). As referências foram só nossas: a captura do lugar como estava antes (image 1) e a pintura aprovada do
Bosque (image 2). Nenhuma captura de outro jogo entrou no gerador nem neste repositório. O Bosque foi pintado só com texto, em
1120 × 1792. O recorte das peças foi feito com o SAM 2.1 (Apache 2.0) e retocado à mão. O lampião da Pedreira e o do Abismo são o do
Bosque.

## As bancas, os mapas e as salas da expedição

O pedido inteiro, a semente e o tamanho de cada um estão em [pedidos.json](pedidos.json). O modelo, a licença e a regra das
referências são os mesmos dos lugares: a imagem 1 é a nossa planta, com cada coisa no lugar, e a imagem 2 é uma pintura nossa já
aprovada, que dá o traço.

| Desenho | Como entrou |
|---|---|
| As bancas da Feira | uma folha por feirante, com os dez níveis lado a lado. Cada nível usa a melhor das sementes 71, 72 e 73. Algumas folhas partiram da própria planta com 97% ou 98,5% de ruído, para nenhuma peça mudar de lugar. O que uma semente perdeu veio de outra |
| Quem atende e a obra | quatro poses por pessoa e as quatro peças da obra, em folhas próprias |
| O vale e a fronteira | duas sementes do mesmo desenho, juntadas à mão: a 72, com pedaços da 73. O toldo de cada banca no mapa tem a cor da banca de verdade |
| As salas | 960 × 432, reduzidas para 480 × 216. A trilha de terra é a mesma nas salas da mata. A ponte, a figueira, a toca e a grota foram pintadas mais de uma vez, até a peça ficar inteira e no lugar |
| O barco e a ilha no horizonte | peças soltas, recortadas de duas folhas. A carta do guardião saiu da sala dele |
| As moitas do esconde-esconde | quatro moitas na mesma folha, reduzidas para 60 px de largura e passadas para as cores das folhas já pintadas (as do Bosque, a do Vulcão). A verde usa o desenho das folhas da vermelha |

## Os monstrinhos das fases

São 74 espécies, com cinco poses cada, e 15 peças de efeito. O modelo e a licença são os mesmos dos lugares. O pedido, a semente e o
tamanho de cada uma estão em [monstros/pedidos.json](monstros/pedidos.json), e o caminho até o jogo, em
[Monstrinhos: da ideia ao jogo](../monstrinhos-producao.md).

| Passo | Como foi |
|---|---|
| O desenho | uma folha com quatro propostas por espécie, a partir da nossa ficha. A imagem 1 é um pedaço da pintura do lugar dela, que dá o traço e a luz. Uma das quatro foi escolhida |
| As poses | uma por imagem, cada uma a partir do desenho escolhido. O passo da Lesma-de-magma, do Caramujo-do-mar, da Lesma-de-geada e do Vagalume do Bosque saiu do próprio desenho: o corpo esticado ou a asa virada |
| O tamanho | reduzidas para a grade das cenas (dois pixels por unidade), com uma paleta só para as cinco poses. A folha gigante saiu da mesma pintura, 1,3 vez maior |
| Os retoques | o Morcego-de-cinza, o Besouro-de-obsidiana e o Tatu-de-basalto foram clareados, porque sumiam no chão do Vulcão. A sombra pintada embaixo do Iéti foi cortada, porque a página já faz a dela |
| Os golpes | uma folha por efeito, com os quatro momentos. A mordida e a garra foram montadas com um dente e um risco da própria pintura |

Nenhum desenho de outro jogo entrou no gerador.

## Os chefões

São os doze, a Rainha das Doze, 16 baús e as peças dos momentos. O modelo e a licença são os mesmos dos lugares. O pedido, a semente,
o tamanho e a origem de cada pintura estão em [chefes/pedidos.json](chefes/pedidos.json), e o caminho até o jogo, em
[Chefões: da ideia ao jogo](../chefoes-producao.md).

| Passo | Como foi |
|---|---|
| O parado | quatro propostas por chefão, a partir da nossa lore. A imagem 1 é um pedaço da pintura do lugar dele, que dá o traço e a luz. Uma foi escolhida |
| As poses | uma por imagem, a partir do parado. As feridas partem da pose inteira e do parado ferido. O passo do Ent é o próprio desenho, com o tronco inclinado faixa por faixa |
| A fúria | a mesma pintura, com a tabela de cores da receita |
| A Rainha | a serpente, a cauda e a roda nasceram de um guia nosso, em cor chapada, com as doze pontas contadas. As cabeças partem do parado de cada filho, com as manchas da pele pintadas por código no pescoço. Seis das doze cabeças caídas são o próprio guia, reduzido |
| Os baús | quatro propostas por dono, a partir da matéria dele. O aberto parte do fechado. O do meio é o fechado, com a tampa um pouco erguida e a luz na fresta |
| As peças | a casca, a tinta, a areia, a poça, as raízes, a boca e as presas partem do chefão dono delas |
| Os retoques | o fundo e a sombra pintada saíram, e a paleta virou uma só por folha. O vermelho das feridas lia como sangue: na Rainha virou luz coral, e nos outros a matéria de cada um (costura no Kraken, lilás na Sombra e na Gosmatriz, seiva no Ent, rachadura no Devorador, lasca no Golem). A Sombra ferida voltou ao anil com o fio lilás, a pupila do Kraken ferido voltou a ser deitada, e as poses de um mesmo chefão ficaram na mesma cor |

Nenhum desenho de outro jogo entrou no gerador.

## Os bichinhos

São 63 espécies em quatro idades, nove peças de forma rara e nove coisas dos cuidados. O modelo e a licença são os mesmos dos lugares. O
nome, quem é, o pedido, a semente e de onde cada pintura partiu estão em [bichinhos/pedidos.json](bichinhos/pedidos.json), e o caminho até
o jogo, em [Bichinhos: da ideia ao jogo](../pets-producao.md).

| Passo | Como foi |
|---|---|
| O adulto | 640 × 640, em 8 passos, uma imagem por espécie. A imagem 1 é um pedaço da nossa pintura da Praça, que dá o traço, o tamanho do pixel e a luz. Em 50 espécies ela foi a única referência |
| Os 13 que já tinham nome no jogo | 12 partiram também do retrato nosso que o jogo mostrava, para continuarem quem eram: a Bibi, o Brotinho, o Taku, o Mino, o Dante, o Dragão de Rocha, a Samambaia, o Silvão, o Luar, o Jougofix, o Leiteiro e o Rabo-de-Cuia. O Breu saiu da lore, e um segundo passo o fez de pedra lapidada, como ele era. A Bibi e o Jougofix foram pintados duas vezes: na primeira tinham perdido o corpo de dragãozinho e a gema |
| As outras idades | nascem do adulto: o esqueleto muda a proporção, a pintura vai junto, e um acabamento por cima refaz o traço. Dois filhotes têm pintura própria, porque nascem com outro corpo: o do Rabo-de-Cuia, que é um girino, e o da Bibi, que é uma bolinha. As duas partiram do filhote que o jogo já tinha |
| A pintura inteira da ficha e do mapa e o rosto limpo (29/12/2026) | nenhuma pintura nova: as mesmas de 640 × 640, das espécies e das peças raras, sem redução (`-pintura.webp`) |
| O mapa das peças | a mesma pintura em cor chapada, em 6 passos, uma cor por peça que se mexe. Ele serve ao corte e não entra no jogo |
| O corte | os ossos, o peso de cada pixel e a pele escondida foram medidos do mapa e corrigidos à mão. Depois a pintura foi reduzida para a grade das cenas (dois pixels por unidade) |
| O que saiu da pintura | a linha de fora e os olhos, que a página desenha a cada quadro |
| O Tamanduá | partiu de uma pintura anterior dele e da do Caramelo. Ele veio com um braço a mais: o de longe foi apagado à mão, e o de perto virou pata |
| As formas raras e os cuidados | uma imagem por peça: as asas, a nadadeira, o manto, a mão, a pena, a corda. O magma, as esferas e o terceiro olho são feitos na página |

Nenhum desenho de outro jogo entrou no gerador.

## Os itens

O equipamento, os únicos, as relíquias, as armas, as comidas, os itens da conta, o que se acha, os prêmios, as coisas do rancho, o bilhete, o ovo
e o baú do Ladrão de Presentes. A primeira leva usa o mesmo modelo e a mesma licença dos lugares. O pedido e a semente de cada um estão em
[itens/pedidos.json](itens/pedidos.json), e o caminho até o jogo, em [Itens: da ideia ao jogo](../itens-producao.md).

As quatro peças do Golpe pesado, o Sinete do Colosso e a marreta do talento vieram de uma prancha transparente de 1536 × 1024 do OpenAI ImageGen
(30/12/2026). O pedido, o SHA-256 e a posição de cada célula de 512 × 512 estão no mesmo arquivo. A ferramenta não informou a semente.
A redução, o contorno e o fundo do talento seguem a receita da fábrica.

| Passo | Como foi |
|---|---|
| A pintura | uma imagem por peça, de 512 × 512 (576 × 576 no rancho), em 8 passos, com três sementes. A imagem 1 é um pedaço da nossa pintura da Praça, que dá o traço, o tamanho do pixel e a luz |
| A matéria | o equipamento foi pintado nas cinco raridades: couro, bronze, prata, cristal e ouro. O cobre, o aço, a ametista e o âmbar são a mesma pintura com a cor girada: a pedra, a lente e a correia ficam. O couro, o pano e a madeira também saem de uma pintura só |
| A pedra | pintada em verde-esmeralda e passada por código para o verde que a página troca pela cor do elemento |
| A peça irmã | os quatro berrantes saíram de um molde liso, desenhado em código. A castanha de ferro, a greva de bronze e o baú do Ladrão aberto partiram da nossa pintura anterior |
| O tamanho | duas reduções da mesma pintura, 48 e 24 (64 e 32 no rancho e no bilhete), com a linha de fora fechada em um pixel |
| Os retoques | o fundo e a sombra pintada saíram. As relíquias seguem o objeto que cada chefão deixa no chão. Dos dez únicos de 29/12/2026, as Pinças e o Chapéu partiram da nossa pintura anterior deles, viradas para a esquerda; a medalha da Coleira da Fome foi refeita à mão, a luz vermelha saiu da beira da Manta do Mamute, e a Casca de Tartaruga foi espelhada |
| O emblema do elemento | é o do lendário, reduzido (`scripts/bichinho_emblemas.py`) |
| O que se monta na página | a chocadeira (o armário, a redoma e os ovos dentro), a casca de cada ovo, a máquina de cápsulas com a manivela, e o bilhete, com a peça riscada em cima do papel |

Nenhum desenho de outro jogo entrou no gerador.

## As magias

Os poderes, os combos, o golpe de todo dia, as habilidades, as armas em uso, as miudezas que voam e os ícones dos talentos. A pintura usa o mesmo modelo
e a mesma licença dos lugares, salvo a marreta de [Golpe pesado](#os-itens). As origens estão em [magias/pedidos.json](magias/pedidos.json), e o caminho até o jogo, em
[Magias: da ideia ao jogo](../magias-producao.md).

| Passo | Como foi |
|---|---|
| A forma | uma folha por elemento, com os quatro momentos lado a lado, em 6 passos. O traço vem de um pedaço da nossa pintura da Praça |
| A matéria | cada segundo elemento partiu da folha pura, com o pedido de manter a forma. O quadro de cada momento foi escolhido um a um |
| O raio | foi pintado em pé, sozinho. O clarão do pé é outra peça |
| As miudezas | reduzidas a quatro tons por código. A página põe a cor da matéria |
| Os ícones | uma imagem por ícone, recortada e posta no fundo da cor do galho por código, em 48, 38 e 24 |
| Os retoques | o fundo e a sombra pintada saíram, a linha de fora fechou em um pixel, e o combo de dois raios é a soma de dois quadros do raio |

Nenhum desenho de outro jogo entrou no gerador.

## Os ícones dos eventos

O ladrilho de cada evento, a cara de cada chefão e as duas marcas do canto. O modelo e a licença são os mesmos dos lugares. O pedido, a semente e a origem de cada
um estão em [eventos/pedidos.json](eventos/pedidos.json).

| Desenho | Como entrou |
|---|---|
| Os eventos | quatro propostas por evento na fábrica de arte, no tipo Ícone de talento. Uma foi escolhida a 24 pixels, recortada e posta no fundo da cor dela por `scripts/icones_eventos.py` |
| Os chefões e a Rainha | um quadrado da pintura que já está em `chefes/`, sem pintura nova |
| As marcas | a trombeta é a de `itens/conta.png`, e a boca do covil é uma pintura da fábrica, as duas reduzidas a 16 pixels com contorno |

Nenhum desenho de outro jogo entrou no gerador.

## Bosque · semente 52

> Hand-pixeled 16-bit era pixel art game environment, crisp visible square pixels, limited palette, no blur. High three-quarter top-down RPG camera, orthographic, vertical composition, the painting bleeds past all four edges with no border. Very wide establishing shot from high above: the oak is only one quarter of the image width, rocks and bushes are tiny, and the open walkable ground covers about two thirds of the whole image, reaching close to the left and right edges. A thin border of small bushes, ferns and stones only at the margins. A quiet old-growth forest clearing. An ancient oak with exposed roots at the upper left, a small waterfall over mossy rocks into a dark still pool at the upper right, a mossy fallen log at the right edge. Hazy muted sage-green and mustard palette, soft olive ground with faint dappled leaf shadows and large soft patches with ragged clustered edges, purple-blue shadows inside the bushes, pale misty light between distant trunks, two tiny warm glowing paper lanterns, nostalgic mood. Low dark blue bushes along the bottom edge only. Foliage is chunky clusters of leaves in three tones, yellow-green in light to deep teal blue in shadow. Rocks are natural weathered boulders. No characters, no people, no animals, no text, no user interface.

## Praça · semente 42

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, brush language and pixel density as image 2: soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, a few tiny warm lights. The light is a little warmer than in image 2: a calm golden morning, with rich colours and medium brightness, never washed out. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A cheerful town square: a row of colourful plaster houses with orange tiled roofs at the top, a small fruit stall with a red and white awning at the upper right, a winding path of worn sand-beige paving stones that goes from the top gate to the bottom gate, an octagonal plaza of worn sand-beige paving stones, medium brightness, with faint stone joints and soft large patches of shade, and a thin compass rose drawn in the middle, a round stone fountain with bright blue water at the upper left that feeds a small stream on the left side, a pink cherry blossom tree at the upper right, lush green trees, a standing stone with a golden diamond on the right, a wooden bench on the right, two lamp posts, an orange tree with a dark trunk and several ripe round oranges at the lower left, flower beds, a low stone wall with two pillars and a red banner at the bottom. The lawn is soft fresh sage green grass of medium brightness, with a few small tufts and tiny white flowers. No characters, no people, no animals, no extra lanterns on the ground, no text, no user interface.

## Rancho · semente 81

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, brush language and pixel density as image 2: soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, a few tiny warm lights. The light is warmer and brighter than in image 2: a calm golden late afternoon. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A cosy homestead: a cottage with a red tiled roof and chimney at the upper left, a small red-roofed pet house and golden hay bales near the top, a stone well with a red roof at the upper right, an apple tree with red apples and a pink blossom tree on the left, a fenced vegetable garden at the lower left, a small teal pond with water lilies and a willow at the lower right, a low wooden fence with an open gate at the bottom. The big lawn is soft sage green grass, light and clean, with a few small tufts and tiny white flowers, warm lit cottage windows. No characters, no people, no animals, no text, no user interface.

## Feira · semente 14

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, brush language and pixel density as image 2: soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, a few tiny warm lights. The light is a little warmer than in image 2: a calm late afternoon. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A cheerful market square: narrow plaster houses painted ochre, coral and pale blue with orange tiled roofs, hanging flowers, bunting and warm windows along the top, houses on both sides, a stone gate arch at the bottom. The huge empty square is calm worn stone paving in muted greyish beige, medium brightness, very low contrast, soft large ragged patches of shade and only a few faint cobble lines here and there. No market stalls, the square is empty. No characters, no people, no animals, no text, no user interface.

As bancas não estão nesta pintura: cada feirante tem uma por nível, em `bancas/`. Onde a primeira versão tinha as bancas pintadas, o
chão foi pintado de novo, com a semente 71.

> Remove the four market stalls from image 1. Where the green, purple, red and pink market stalls stood there is now only empty flat cobbled plaza ground in the same soft pale lavender and grey tones with the same large ragged shadow patches, continuing naturally. Keep everything else of the image exactly the same: the same buildings, the same trees, the same flowers, the same lanterns, the same string lights, the same stone arch gate at the bottom, the same position, the same size, the same hand-pixeled art style and the same colours. No stalls, no tents, no tables, no crates in the middle of the plaza, no characters, no text.

## Campo de treino · semente 71

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A training yard: a wooden dojo at the top, a wooden striking post, archery targets on the right, a fruit tree with red fruits at the upper right, stacked logs, four coloured floor pads and two wooden hurdles on chalk lanes on the left, a small pond with a tiny waterfall at the lower right, a gate with bunting at the bottom. Worn earth and muted olive grass. No characters, no people, no animals, no text, no user interface.

## Forte · semente 72

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. The courtyard of an old stone fort: castle wall with towers, blue banners and an arched gate at the top, four stone paths meeting at a wide octagonal paved platform in the middle, trees in the four corners, weapon racks and targets on the grass, a low wall with a gate at the bottom. The pavement is calm muted grey stone. No characters, no people, no animals, no text, no user interface.

## Arena · semente 74

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. An outdoor fighting ring: a wide oval of raked pale sand surrounded by a rope on short posts, a wooden grandstand with red and blue awnings and a small gate at the top, a red striped tent at the lower left, a blue striped tent at the lower right, weapon racks, barrels and training dummies on the grass near the bottom. The sand is calm and flat. No characters, no people, no animals, no text, no user interface.

## Vulcão · semente 72

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A volcano mine: dark basalt rock, slow rivers of orange lava on both sides, a mine entrance with rails, a cart and torches at the top left, a lava pool at the top right, a stone bridge with two braziers at the bottom, one dark basalt outcrop at the left and one red bush at the right of the open ground. The ground is calm dark violet-brown basalt. No characters, no people, no animals, no text, no user interface.

## Praia · semente 74

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A quiet cove: teal sea with soft foam along the top, a wide pale sand beach, a coconut palm at the left with its shadow, rocks at the right, an old wooden rowing boat at the lower right, a red starfish and a shell on the sand, dark tropical leaves with red hibiscus in the lower corners. The sand is calm, muted pale ochre, lilac shadows. No characters, no people, no animals, no text, no user interface.

## Pico · semente 73

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A snowy clearing around a frozen lake: the flat empty pale ice fills the middle, a log cabin with warm windows and a chimney at the upper left, snow covered pines on both sides, a snowman with a red scarf at the right, a small pine and a rock standing on the ice, little lamp posts, a small wooden bridge over a stream at the bottom. No mountain in the middle. No characters, no people, no animals, no text, no user interface.

## Gruta · semente 73

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A crystal cave: dark violet rock, hanging stalactites at the top, big teal crystals and purple crystals on the edges, a small waterfall into a teal pool at the left, glowing mushrooms, small hanging lanterns, one teal crystal and one purple crystal standing on the open ground. The ground is calm muted violet-grey stone. No characters, no people, no animals, no text, no user interface.

## Pedreira · semente 72

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. An old stone quarry: a big wooden crane with a hanging block at the upper left, rails with a mine cart at the top right, stacked cut stone blocks, a workbench, a block with a hammer at the left, a pallet with cut blocks at the right, autumn bushes and slim cypresses on the edges. The ground is calm dusty muted ochre. No characters, no people, no animals, no text, no user interface.

## Pântano · semente 91

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, brush language and pixel density as image 2: soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, a few tiny warm lights. The light is a little brighter than in image 2. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A misty swamp in the morning: old willows with hanging leaves at the top, bright teal water with water lilies and pink lotus flowers on both sides, a wooden boardwalk at the top and another at the bottom, a small rowing boat at the right, reeds and red mushrooms on the margins, one curved mossy root and one clump of reeds standing on the open ground. The ground is a calm island of soft sage green moss, light and clean, with a few darker mossy patches. No characters, no people, no animals, no text, no user interface.

## Geleira · semente 71

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. A glacier: a natural arch of blue ice with frozen waterfalls at the top, a flat empty floor of pale blue ice, dark water with floating ice plates at the right, one ice crystal cluster and one snowy rock standing on the ice, snow covered pines and pink frosted bushes in the lower corners. The ice floor is calm and muted. No characters, no people, no animals, no text, no user interface.

## Dunas · semente 74

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. Desert ruins at late afternoon: a carved sun portal with stairs at the top right, a fallen stone head at the left, broken columns, two small obelisks, low arches at the lower left, an oasis with two palm trees and a small green pool at the lower right, a few cacti. The sand is calm muted ochre with long soft dune shapes and lilac shadows. No characters, no people, no animals, no text, no user interface.

## Cidadela do céu · semente 72

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. Floating ruins above the clouds: a wide octagonal terrace of pale stone tiles with a faint compass rose in the middle, broken marble columns with purple wisteria along the edges, a round pavilion at the top, two tiny fountains, a wide staircase going down at the bottom, clouds and small floating islands around. Calm muted lavender-grey stone. No characters, no people, no animals, no text, no user interface.

## Abismo · semente 72

> Repaint the place shown in image 1 in exactly the same hand-pixeled art style, mood, brush language and pixel density as image 2: muted hazy palette, soft low-contrast ground with large ragged patches, thin dark blue outlines, purple-blue shadows, chunky clustered shapes in three tones, only a few tiny warm lights. Keep the same layout and the same objects of image 1, each one in the same position and at the same small size, with the wide open empty ground in the middle. The bottom of an abyss: the giant pale ribs and skull of an ancient creature at the top, dark violet rock walls, purple crystals, pale blue glowing mushrooms, a small ruined arch and a broken stone bridge over a glowing chasm at the bottom. The ground is calm dark muted violet stone. No characters, no people, no animals, no text, no user interface.

## A luz do sol · Rancho e Bosque (29/12/2026)

O dono pediu o dia mais quente e com o dobro dos pixels. O modelo, a licença e a regra das referências são os mesmos. A image 1 é a nossa pintura do lugar em 752 × 1200,
a mesma que virou a `pintura.png` nova, agora sem reduzir (o Bosque foi reduzido de 1120 × 1792). Cada `sol.png` junta duas pinturas da mesma planta, a da manhã
e a de verão, em 8 passos: no Rancho, a semente 3, com 35% da cor da segunda; no Bosque, a semente 1, com 30%. A cor sai da mistura, e a forma, da manhã.

Rancho, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered foliage. The light is now a soft sunny morning in late spring. The lawn is calm natural grass green, muted and slightly warm, not yellow. Shadows on the grass are a deeper green, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow. Outlines are thin dark brown. Stones are warm grey and beige. White walls are cream. Wood is honey brown. The pond is turquoise, the hydrangeas stay blue, the tree on the left stays pink. The place: a cosy homestead with a red tiled cottage at the upper left, a pet house and golden hay bales near the top, a stone well with a red roof at the upper right, a pink blossom tree on the left, a fenced vegetable garden at the lower left, a pond with water lilies and a willow at the lower right, a wooden fence with an open gate at the bottom, and a wide open empty lawn in the middle. No characters, no people, no animals, no text, no user interface.

Rancho, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered foliage. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The lawn is a muted sage green with a touch of olive, low contrast. Every blue or purple shadow becomes a deeper olive green shadow on the grass, a brown shadow on wood and stone, a dark green shadow in the foliage. Outlines are dark brown instead of dark blue. White walls are cream. The pond stays teal, the hydrangeas stay blue, the blossom tree stays pink. The place: a cosy homestead with a red tiled cottage at the upper left, a pet house and golden hay bales near the top, a stone well with a red roof at the upper right, a pink blossom tree on the left, a fenced vegetable garden at the lower left, a pond with water lilies and a willow at the lower right, a wooden fence with an open gate at the bottom, and a wide open empty lawn in the middle. No characters, no people, no animals, no text, no user interface.

Bosque, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered foliage. The light is now a soft sunny morning in late spring. The clearing is calm natural grass green, muted and slightly warm, not yellow. Shadows on the grass are a deeper green, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Outlines are thin dark brown. Stones are warm grey and beige. Wood is honey brown. The pool is turquoise. The place: a forest clearing with a huge old oak with exposed roots at the upper left, a waterfall over mossy rocks into a pool at the upper right, a fallen mossy log at the lower right, two small lanterns on the ground, grey stones, ferns, dense bushes around all edges, and a wide open empty ground in the middle. No characters, no people, no animals, no text, no user interface.

Bosque, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered foliage. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The ground is a muted sage green with a touch of olive, low contrast. Every blue or purple shadow becomes a deeper olive green shadow on the grass, a brown shadow on wood and stone, a dark green shadow in the foliage. Outlines are dark brown instead of dark blue. The pool stays teal. The place: a forest clearing with a huge old oak with exposed roots at the upper left, a waterfall over mossy rocks into a pool at the upper right, a fallen mossy log at the lower right, two small lanterns on the ground, grey stones, ferns, dense bushes around all edges, and a wide open empty ground in the middle. No characters, no people, no animals, no text, no user interface.

## A luz do sol · os outros oito (29/12/2026)

O mesmo caminho: duas pinturas da mesma planta, a da manhã e a do verão, em 8 passos, a partir da nossa pintura em 752 × 1200. A mistura e os retoques estão em `oficina/sol`, na
fábrica de arte. Retoques: a flâmula vermelha da Praça e o azul das bandeiras do Forte voltaram da pintura de sempre, o terceiro boneco da Arena veio da do verão, o lampião da Pedreira
continua o do Bosque, e a Feira grande recebeu o tom da que estava no jogo.

| Lugar | A forma (pintura, semente) | A cor (pintura, semente) | Quanto da cor |
|---|---|---|---|
| Praça | verão, 3 | manhã, 1 | 45% |
| Praia | manhã, 1 | verão, 1 | 35% |
| Dunas | manhã, 3 | verão, 3 | 45% |
| Campo de treino | manhã, 3 | verão, 3 | 45% |
| Arena | manhã, 1 | verão, 1 | 40% |
| Forte | manhã, 2 | verão, 1 | 25% |
| Pedreira | verão, 3 | manhã, 1 | 35% |
| Feira | manhã, 3 | verão, 1 | 45% |

Praça, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The lawn is calm natural grass green, slightly warm. Shadows on the grass are a deeper green, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Outlines are thin dark brown. The paving is warm honey and sand coloured. The water stays clear turquoise, the blossom tree stays pink, the oranges stay orange. The place: a village square with colourful houses with orange tiled roofs along the top, a round fountain and a small stream at the left, a winding paved path crossing an octagonal paved plaza with a faint compass rose in the middle, a pink blossom tree at the right, a carved standing stone, a wooden bench, street lamps, an orange tree at the lower left, and low stone walls at the bottom. No characters, no people, no animals, no text, no user interface.

Praça, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The lawn is a muted sage green with a touch of olive. Every blue or purple shadow becomes a deeper olive green shadow on the grass and a warm brown shadow on stone, walls and wood. Outlines are dark brown. The place: a village square with colourful houses with orange tiled roofs along the top, a round fountain and a small stream at the left, a winding paved path crossing an octagonal paved plaza with a faint compass rose in the middle, a pink blossom tree at the right, a carved standing stone, a wooden bench, street lamps, an orange tree at the lower left, and low stone walls at the bottom. No characters, no people, no animals, no text, no user interface.

Praia, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The sand is warm golden cream. Shadows on the sand are a soft warm tan brown, never blue, never grey, never purple, never pink. Palm leaves and bushes go from fresh tropical green in the light to deep warm green in the shadow, never blue. Rocks are warm beige grey with brown shadows. The boat is honey brown wood. The sea is clear bright turquoise with white foam. Outlines are thin dark brown. The place: a quiet beach seen from above: the sea with white foam along the top, a palm tree at the left with its shadow on the sand, brown rocks at the corners, a small wooden rowing boat at the right, one red starfish and one shell on the sand, thick tropical bushes with red flowers at the bottom corners, and a wide open empty sand in the middle. No characters, no people, no animals, no text, no user interface.

Praia, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The sand is pale warm beige. Every blue, lilac or purple shadow becomes a warm tan shadow on the sand, a brown shadow on rock and wood, a dark green shadow in the leaves. The sea is a calm teal turquoise. Outlines are dark brown. The place: a quiet beach seen from above: the sea with white foam along the top, a palm tree at the left with its shadow on the sand, brown rocks at the corners, a small wooden rowing boat at the right, one red starfish and one shell on the sand, thick tropical bushes with red flowers at the bottom corners, and a wide open empty sand in the middle. No characters, no people, no animals, no text, no user interface.

Dunas, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The sand is warm golden ochre. Shadows on the sand are a deeper warm sienna brown, never blue, never grey, never purple. The carved stone is pale warm sandstone with brown shadows. The palm trees and cacti are fresh green with deep warm green shadows. The oasis pool is clear turquoise. Outlines are thin dark brown. The place: desert ruins: a carved sun portal with stairs at the top right, a fallen stone head at the left, broken columns, two small obelisks, low arches at the lower left, an oasis with two palm trees and a small pool at the lower right, a few cacti, and a wide open empty sand in the middle. No characters, no people, no animals, no text, no user interface.

Dunas, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The sand is a muted warm ochre. Every blue, lilac or purple shadow becomes a warm brown shadow on sand and stone, a dark green shadow in the leaves. The pool stays teal. Outlines are dark brown. The place: desert ruins: a carved sun portal with stairs at the top right, a fallen stone head at the left, broken columns, two small obelisks, low arches at the lower left, an oasis with two palm trees and a small pool at the lower right, a few cacti, and a wide open empty sand in the middle. No characters, no people, no animals, no text, no user interface.

Campo de treino, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The lawn is calm natural grass green with patches of warm bare earth. Shadows are a deeper green on the grass and brown on the earth, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Outlines are thin dark brown. Wood is honey brown, roof tiles are warm red. The pond is clear turquoise. The place: a training field: a wooden training hall with a red tiled roof at the top, wooden crates and four coloured floor tiles at the left, white running lanes with low hurdles at the lower left, round red and white targets at the right, a small pond with a waterfall among rocks at the lower right, a fence with red pennants and an open gate at the bottom, and a wide open empty ground in the middle. No characters, no people, no animals, no text, no user interface.

Campo de treino, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The ground is a muted sage green with a touch of olive and patches of tan earth. Every blue or purple shadow becomes a deeper olive green shadow on the grass and a brown shadow on wood and stone. Outlines are dark brown. The place: a training field: a wooden training hall with a red tiled roof at the top, wooden crates and four coloured floor tiles at the left, white running lanes with low hurdles at the lower left, round red and white targets at the right, a small pond with a waterfall among rocks at the lower right, a fence with red pennants and an open gate at the bottom, and a wide open empty ground in the middle. No characters, no people, no animals, no text, no user interface.

Arena, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The arena floor is warm golden sand. Shadows on the sand are a soft warm tan brown and on the grass a deeper green, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Outlines are thin dark brown. Wood is honey brown. The canvas stripes stay red, blue and cream. The place: a small open air arena: wooden stands with red, blue and cream striped canvas around the top, a central gate with a red and white tent, one big oval sand floor surrounded by a low rope fence, a path at the bottom, two small tents, weapon racks and straw training dummies on the grass, and the wide sand floor open and empty. No characters, no people, no animals, no text, no user interface.

Arena, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The arena floor is pale warm beige sand and the grass is a muted sage green. Every blue or purple shadow becomes a warm brown shadow on sand and wood and an olive green shadow on the grass. Outlines are dark brown. The place: a small open air arena: wooden stands with red, blue and cream striped canvas around the top, a central gate with a red and white tent, one big oval sand floor surrounded by a low rope fence, a path at the bottom, two small tents, weapon racks and straw training dummies on the grass, and the wide sand floor open and empty. No characters, no people, no animals, no text, no user interface.

Forte, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The paving is warm beige grey stone. The grass is calm natural green. Shadows are a deeper green on the grass and a warm brown grey on stone, never blue, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Walls are warm sandy grey stone. Outlines are thin dark brown. Wood is honey brown. The place: the courtyard of a stone fortress seen from above: a castle wall with towers and a gate at the top, an octagonal paved court in the middle with four paved roads in a cross, green lawns with trees, weapon racks, targets and wooden dummies in the corners, small lanterns, and a wall with an open gate at the bottom. No characters, no people, no animals, no text, no user interface.

Forte, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The paving is a muted warm grey and the grass is a muted sage green with a touch of olive. Every blue or purple shadow becomes a brown shadow on stone and wood and an olive green shadow on the grass. Outlines are dark brown. The place: the courtyard of a stone fortress seen from above: a castle wall with towers and a gate at the top, an octagonal paved court in the middle with four paved roads in a cross, green lawns with trees, weapon racks, targets and wooden dummies in the corners, small lanterns, and a wall with an open gate at the bottom. No characters, no people, no animals, no text, no user interface.

Pedreira, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The ground is warm golden tan earth. Shadows on the ground are a deeper warm brown, never blue, never grey, never purple. Cut stone blocks are pale warm beige with brown shadows. The autumn bushes are bright orange and gold, the pines are warm green. Outlines are thin dark brown. Wood is honey brown. The place: a stone quarry in autumn: a big wooden crane with a hanging block at the upper left, a rail track with mine carts at the upper right, piles of cut stone blocks along the sides, orange autumn bushes and pines around the edges, and a wide open empty earth ground in the middle. No characters, no people, no animals, no text, no user interface.

Pedreira, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The ground is a muted tan ochre. Every blue or purple shadow becomes a warm brown shadow on earth, stone and wood, a dark olive shadow in the leaves. Outlines are dark brown. The place: a stone quarry in autumn: a big wooden crane with a hanging block at the upper left, a rail track with mine carts at the upper right, piles of cut stone blocks along the sides, orange autumn bushes and pines around the edges, and a wide open empty earth ground in the middle. No characters, no people, no animals, no text, no user interface.

Feira, a manhã:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. The light is now a soft sunny morning in late spring. The stone paving is warm sandy beige. Shadows on the paving are a deeper warm brown beige, never blue, never grey, never purple. Foliage goes from fresh light green in the light to deep forest green in the shadow, never blue. Walls stay ochre, coral and pale blue. Outlines are thin dark brown. The place: a cheerful market square: narrow plaster houses painted ochre, coral and pale blue with orange tiled roofs, hanging flowers, bunting and warm windows along the top, houses on both sides, a stone gate arch at the bottom, and a wide open empty paved square in the middle. No market stalls, the square is empty. No characters, no people, no animals, no text, no user interface.

Feira, o verão:

> Repaint image 1 as the very same place under a different light. Keep exactly the same layout, every object in the same position, at the same size and with the same shape, and the same hand-pixeled art style with crisp small square pixels and clustered shapes. Change only the colour of the shadows and of the light. The light is mild and slightly warm, natural colours. The stone paving is muted warm beige, low contrast. Every blue or purple shadow becomes a warm brown shadow on stone, walls and wood and a dark green shadow in the foliage. Outlines are dark brown. The place: a cheerful market square: narrow plaster houses painted ochre, coral and pale blue with orange tiled roofs, hanging flowers, bunting and warm windows along the top, houses on both sides, a stone gate arch at the bottom, and a wide open empty paved square in the middle. No market stalls, the square is empty. No characters, no people, no animals, no text, no user interface.
