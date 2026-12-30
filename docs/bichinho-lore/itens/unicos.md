# Os únicos, os lendários com nome

A lore e a identidade de cada item único, para quem for mexer no desenho, no texto ou na regra. O modelo destes arquivos
está em `docs/bichinho-lore/README.md`, e a regra, na bíblia (`docs/bichinho-arte.md`, seção 1, "A identidade vem antes
do desenho"). Chave no código: `petunique.UNIQUES` (o nome, o tipo, o desenho, o elemento, o jeito, as cores, a frase e os
efeitos). A pintura de cada um está em `docs/cenas/itens/unicos.png` (`docs/itens-producao.md`). O desenho é do
`bichinho-arte`; a regra, do `bichinho-design`.

## O ponto inicial (o que eles já eram)

| O quê | Em 02/12/2026 |
|---|---|
| O que é | o lendário (a raridade mais alta, 0,15%) que cai vira um único do tipo dele, com nome, desenho, cores e efeito próprios, na força de lendário (vezes 1,5) |
| Quantos | 20: os 12 de 17/11/2026 e os 8 de 02/12/2026. Cada tipo tem os três jeitos (tanque, golpe e arcano); os óculos e as botas têm quatro |
| A origem | cada um sai de um lugar ou de um chefão do vale e da fronteira; o nome diz de onde veio |
| O efeito | o de sempre, o de cada contexto (a defesa, os chefões, a arena) e a ressonância no bichinho do mesmo elemento |
| As regras (desde 02/12/2026) | os 8 novos mudam o jeito de lutar, e não só o número (o dono: "itens que mudem a forma de jogar"): uma força que conta como outra, o crítico que atravessa, o poder que acerta crítico, o poder refletido, o poder de longe, o revide e a cura pelo poder |

Com os dez que viram a balança e os quatro do Golpe pesado são **34**. O elmo e o amuleto têm cinco opções. O lenço e
as botas têm seis, assim como os óculos e as luvas.

## A identidade

Os únicos são pedaços do mundo que alguém carregou para casa: a coroa do rei que virou fumaça, a casca do escorpião,
o vidro do fundo do Abismo. Cada um guarda o jeito do lugar ou do bicho de onde saiu, e é isso que ele ensina a quem
veste. Por isso o único não é "o melhor item": é um jeito de lutar. Quem veste o Gorro da Geleira bate com a casca; quem
veste o Cachecol de Musgo luta de longe.

## Os de 17/11/2026

| Único | De onde vem | A frase |
|---|---|---|
| Punhos de Magma | o Vulcão | Forjados no fundo do Vulcão; ainda queimam quem toca. |
| Coroa das Cinzas | o Vulcão | A coroa de um rei que virou fumaça. |
| Monóculo do Fundo do Mar | a Praia | Quem olha por ele vê a próxima onda antes dela. |
| Capa do Kraken | o Kraken | Oito pontas, e cada uma segura alguma coisa. |
| Coração da Raiz Antiga | o Ent Ancião | Uma semente do primeiro Ent, que ainda bate. |
| Sandálias do Vento Verde | o Bosque | Quem calça não pisa: flutua um dedo acima da grama. |
| Grevas do Trovão | o Pico | Cada passo é um estalo, e o eco chega depois. |
| Olho da Tempestade | o Pico | No meio da tormenta, o silêncio que vê tudo. |
| Véu da Lua sem Nome | a Gruta | Tecido com a sombra de uma lua que ninguém viu nascer. |
| Medalha do Eclipse | a Gruta | Quando o sol some, ela brilha. |
| Elmo da Montanha | a Pedreira | Talhado de um pico inteiro; pesa como ele. |
| Braçadeiras do Golem | o Golem Colossal | Arrancadas do Golem Colossal; devolvem cada pancada. |

### O desenho dos de 17/11/2026 (02/12/2026)

O dono pediu, no mesmo dia dos oito novos: "Ajusta o visual dos lendários antigos pra ficarem no novo padrão". Até ali
eles eram o desenho genérico do tipo (12×12, nas cores do item). Agora cada um tem o ícone de 24×24 e o traço no corpo,
e o desenho sai do nome, do lugar de onde veio e da frase:

| Único | A ideia visual (o ícone) | O traço no corpo | Na cena |
|---|---|---|---|
| Punhos de Magma | a luva de crosta de basalto fechada no soco, com o magma aceso nas frestas e uma gota pingando (ainda queima) | a crosta escura em cima, o magma aceso embaixo e a gota que pinga a cada passo | |
| Coroa das Cinzas | a coroa queimada, de ouro escurecido, as pontas em brasa e a fumaça do rei subindo | o aro de ouro manchado de carvão e as três pontas em brasa, que tremem como fogo | |
| Monóculo do Fundo do Mar | a lente de madrepérola com a próxima onda enrolando dentro, a corrente de pérolas e a concha da Praia | a lente da onda num olho só, o aro claro e as pérolas caindo | |
| Capa do Kraken | a capa de capuz, com o fecho de pérola e a barra em pontas de tentáculo enroladas, com as ventosas | o fecho no pescoço, a capa dos dois lados e as pontas de tentáculo, que se mexem | |
| Coração da Raiz Antiga | a semente em coração com a casca do Ent, o miolo verde aceso numa fresta e o cordão de raiz | a semente no peito, com o miolo que bate (acende e apaga) | |
| Sandálias do Vento Verde | a sandália com as asas de folha no tornozelo, flutuando acima da grama, com o vento passando por baixo | o pé verde, a asinha de folha e o vento rente ao chão | o rastro `vento_verde`: o fio de vento e a folha que sobe |
| Grevas do Trovão | a greva de bronze de lado, com a crista de raio nas costas da perna e o estalo no pé | o pé de bronze, a caneleira e a faísca que pisca no passo | o rastro `trovao`: o estalo no passo e, depois, o eco |
| Olho da Tempestade | o olho calmo de ouro no meio das nuvens da tormenta, com os raios caindo | a nuvem por cima dos olhos e os olhos de ouro | |
| Véu da Lua sem Nome | o véu fino preso na lua escura (só a borda acesa: a lua que ninguém viu), com as estrelinhas tecidas | o véu no pescoço, com as estrelas, e a ponta longa caindo para trás | |
| Medalha do Eclipse | o disco escuro da lua cobrindo o sol, a coroa de luz em volta, numa fita em V | a medalha redonda: o miolo escuro e a luz em volta | |
| Elmo da Montanha | o elmo talhado de um pico: dois cumes com neve, as camadas da pedra, a fenda em T e o veio de cristal | o elmo de pedra clara com o pico e a neve no alto | |
| Braçadeiras do Golem | o bracelete de blocos do Golem Colossal, com a runa acesa em verde-água, as tachas, o musgo e a beira de baixo quebrada (arrancadas) | o bloco de pedra no antebraço, a runa e o espinho para fora (devolvem a pancada) | |

Os dois óculos de arcano (o Monóculo e o Olho) ficaram mais fortes em 02/12/2026, a pedido do dono: o poder deles sai
mais forte. É a única exceção a "um único nunca muda": só para fortalecer.

## Os de 02/12/2026, um de cada jeito em cada tipo

Os chefões e os lugares que ainda não tinham único. A ideia visual de cada um é o ponto de partida do `bichinho-arte`,
no estilo novo dos personagens (o Taku, o Leiteiro, a Bibi, o Dante).

| Único | Tipo, jeito, elemento | De onde vem | A regra | A frase | A ideia visual |
|---|---|---|---|---|---|
| Óculos do Grifo | óculos, golpe, Raio | o Grifo da tempestade, na Cidadela do céu | o crítico atravessa a defesa e a guarda | Lentes do Grifo da tempestade: acham a fresta em qualquer casca. | lentes redondas de vidro de tempestade, com uma pena do Grifo na haste |
| Viseira do Abismo | óculos, tanque, Sombra | o Devorador do abismo | parte do poder que leva volta para quem soltou | Vidro do fundo do Abismo: parte de todo poder que o acerta volta para quem soltou. | uma faixa de vidro escuro que devolve um brilho roxo quando o poder bate |
| Botas da Carapaça | botas, tanque, Brasa | o Escorpião-rei, nas Dunas | a velocidade conta como defesa | Da casca do Escorpião-rei: quanto mais corre, mais dura fica. | botas de placas da casca, vermelho de brasa |
| Sandálias da Maré Cheia | botas, arcano, Maré | a Praia | a velocidade conta como inteligência no poder | Onde pisam, a água sobe; e o poder sobe com ela. | sandálias que deixam pegadas de água subindo por um instante |
| Luvas do Tremor | luvas, arcano, Rocha | a Pedreira | o poder também acerta crítico | O tremor acha a rachadura: o poder também acerta em cheio. | luvas de pedra rachada, com a rachadura acesa em turquesa |
| Gorro da Geleira | elmo, golpe, Maré | o Mamute de gelo, na Geleira | a defesa conta como força no golpe | Do pelo do Mamute de gelo: quem aguenta o frio bate com ele. | gorro de pelo branco com pingentes de gelo |
| Cachecol de Musgo | lenço, arcano, Folha | o Sapo-rei, no Pântano | alcança mais, o poder bate mais na ponta do alcance e cura quem soltou | Do Pântano do Sapo-rei: o musgo se espalha longe, e o poder que cai nele cura quem soltou. | cachecol verde e úmido, com folhinhas que brotam quando o poder cura |
| Colar de Lascas | amuleto, golpe, Rocha | a Pedreira e o Golem | a pancada que leva volta no golpe seguinte | Lascas da Pedreira: cada pancada que leva, devolve no golpe seguinte. | lascas num cordão, que brilham depois de apanhar |

### O desenho (02/12/2026)

Cada um no estilo dos personagens novos, e o desenho responde à lore: o vidro do Grifo reflete o raio (a fresta que ele
acha), a viseira devolve o roxo, a bota é feita das placas da casca com o ferrão do Escorpião-rei no calcanhar, a sandália
tem a água subindo em volta e a concha da Praia, a luva é a pedra da Pedreira com a rachadura acesa (o tremor achou), o
gorro leva o pelo e a presa do Mamute com o gelo da Geleira, o cachecol é musgo do Pântano que ainda brota, e o colar
guarda a pancada na lasca do meio. No corpo, cada um deixa um traço só dele; as Sandálias deixam a poça e a gota onde ele
pisa. O padrão e as medidas estão na bíblia (seção 2, "Os lendários de 02/12/2026").

## Os de 29/12/2026, que viram a balança num lugar e pagam em outro

Os vinte de antes servem em qualquer luta. Estes dez, não: cada um vence onde quem veste costumava perder, e cobra por isso em outro
lugar. A lore conta os dois lados, porque o preço também vem do bicho de onde a peça saiu: o dente que não deixa a ferida do outro
fechar também não deixa a de quem o carrega.

| Único | Tipo, jeito, elemento | De onde vem | A regra | A frase | A ideia visual |
|---|---|---|---|---|---|
| Pinças do Escorpião-rei | luvas, golpe, Brasa | o Escorpião-rei, nas Dunas | cada golpe abre uma ferida, e as feridas somam; o golpe sai mais fraco | Uma segura, a outra corta, e nenhuma solta. | a pinça dele vestida na pata, escancarada, com a casca cor de âmbar cozida no sol e o aro do punho ainda em brasa |
| Chapéu de Cogumelo | elmo, golpe, Folha | o Pântano | o veneno, o fogo e a ferida crescem enquanto não param; o golpe sai mais fraco | Começa como coceira. No Pântano, ninguém ri dessa parte. | um cogumelo murcho e vermelho da margem, de ponta caída, com as lamelas à mostra, o talo oco por onde a cabeça entra e dois esporos no chão |
| Dente do Devorador | amuleto, golpe, Sombra | o Devorador do abismo | corta a cura de quem leva o golpe, e a de quem veste também | O que ele morde não fecha. Em quem o carrega, também não. | um dente só, enorme e curvo, com a raiz no couro azul da casca e uma rachadura roxa que não fecha |
| Luvas de Gosma | luvas, golpe, Maré | a Gosmatriz, na Praça | atravessa a casca de quem é de um dos dois elementos dele; contra os outros, nada | Gosma passa por dentro do que é igual a ela. | a pata de gelatina que escorre pelos dedos, com uma cria rosa dentro |
| Olhos da Sombra Faminta | óculos, golpe, Sombra | a Sombra Faminta, na Gruta | na Arena, come quando um rival cai ao alcance dele | Quem cai perto deles vira jantar. | três olhos amarelos dela, dois grandes e um pequeno em cima, numa tira de sombra que se desfaz |
| Coleira da Fome | lenço, golpe, Sombra | a Múmia, o cão de guarda da tumba das Dunas | quanto menos vida, mais forte; tem menos vida, e nada o cura | Quanto mais vazia a barriga, mais forte a mordida. | a coleira vermelha do chacal, larga demais para quem emagreceu, com a medalha de prata mordida |
| Manta do Mamute | lenço, tanque, Maré | o Mamute de gelo, na Geleira | a guarda passa a segurar o poder e deixa passar o golpe; bate mais devagar | Segura o frio que vem de longe. O soco, não. | o pelo comprido dele, de gola branca, com o gelo ainda preso no ombro e uma presa de fecho |
| Patas do Grifo | botas, tanque, Raio | o Grifo da tempestade, na Cidadela do céu | o poder de quem é de um dos dois elementos dele pega pela metade; o dos outros, mais | Meio leão, meio águia: conhece os dois por dentro. | a pata de leão embaixo, com as garras, e a penugem de águia em cima, com três penas azuis |
| Casca de Tartaruga | luvas, tanque, Maré | a Tartaruga da Praia, o recife que anda | a Carapaça cura parte do que segurou | Guarda cada pancada, e descansa em cima delas. | o casco preso nas costas da pata por duas tiras de couro, com o coral do recife em cima |
| Óculos de Obsidiana | óculos, arcano, Brasa | o Vulcão | metade dos críticos que leva vira golpe comum; segura menos o poder | No vidro negro, ninguém acha a fresta. | duas lentes lascadas de vidro negro, com a lava ainda acesa na armação |

### A história de cada um

- **Pinças do Escorpião-rei.** Quando a casca fica apertada, ele sai dela pelas costas e deixa tudo para trás, com as pinças abertas. Os
  escaravelhos limpam a areia em volta e não encostam: já viram uma fechar sozinha.
- **Chapéu de Cogumelo.** Os cogumelos vermelhos da margem do Pântano soltam os esporos no fim da tarde. Quem veste um se coça primeiro.
  Quem luta contra se coça depois, e não para.
- **Dente do Devorador.** Os dentes dele se cruzam, e a boca nunca fecha inteira. De vez em quando cai um, e a ferida que ele deixou fica
  igual à boca: aberta.
- **Luvas de Gosma.** A Gosmatriz pega a cor do que comeu por último. A luva feita dela entra em quem é da mesma cor como uma gota entra na
  outra. Em quem é de outra cor, escorre.
- **Olhos da Sombra Faminta.** Cada brilho que ela come vira um olho, e por isso cada um é de um tamanho. Estes escaparam na última queda
  dela e não perderam o costume.
- **Coleira da Fome.** O chacal guarda a tumba do rei há tanto tempo que o enfaixaram junto, e desde então ninguém trouxe a janta. A medalha
  tinha o nome dele. Ele comeu.
- **Manta do Mamute.** O pelo que ele larga no degelo, com mil anos de frio preso nas mechas. O frio de fora não entra. O pisão entra.
- **Patas do Grifo.** O leão do portão e a águia do céu eram dois, e a tempestade os juntou num só. A pata ainda lembra dos dois, e
  estranha todo o resto.
- **Casca de Tartaruga.** A Tartaruga da Praia tem tanta idade que nasceu um recife nas costas dela. Os pequenos dormem na sombra do casco.
  Quem se fecha ali dentro também dorme, e a pancada vira cama.
- **Óculos de Obsidiana.** A lava do Vulcão que esfria de susto vira vidro preto. É liso por inteiro: quem procura a fresta acha a própria
  cara.

### O desenho (29/12/2026)

Cada um é um pedaço do que já está pintado: a pinça do chefão das Dunas, o dente da boca do Devorador, o coral da Tartaruga da Praia. E
o desenho mostra os dois lados da regra. A rachadura do dente é a ferida que não fecha, e está nele também. A medalha da coleira foi
mordida por quem a usava. A manta tem o pelo aberto embaixo, por onde o soco entra.

- **A parte que diz o que a peça é olha para a esquerda:** a ponta da pinça, a ponta caída do chapéu, as penas, o coral. No canto de cima, à
  direita, vai o emblema do elemento, e ele tapava justo isso.
- **Na luta, duas regras aparecem em quem levou.** Cada ferida das Pinças é uma gota na frente do pé dele, até seis. No chefão, elas ficam
  embaixo da barra de vida. A mordida do Dente é a cruz verde da cura, partida por um rasgo roxo (`petMagic.mark`, `cut` e `scar`).
- **O corpo do bichinho continua livre.** O traço de cada um existe só no sprite de reserva, o dos programas (`petart._gear_unico`).

## Os quatro do Golpe pesado

Quem luta desse jeito passa mais tempo esperando o golpe do que batendo. Cada peça mostra o que faz nesse intervalo.

| Peça | De onde veio | O que se reconhece na miniatura |
|---|---|---|
| Elmo da Fortaleza | o muro do Forte | As ameias de pedra ficam em cima da testa, com dois vãos para as orelhas. Cada bloco encaixa no de baixo quando ele baixa a cabeça. |
| Amuleto do Retorno | o Vulcão | Duas línguas de fogo fazem a volta no cordão de bronze. A chama que ia embora já está a caminho de quem a mandou. |
| Lenço da Espreita | a Gruta | O pano roxo cai em bico. Só o olho dourado no fecho continua aberto, esperando a hora de acertar. |
| Botas de Arranque | o Pico | A sola se enrola numa mola no calcanhar. A faísca escapa para trás quando a pata larga o chão. |

As quatro peças aparecem no baú em 24 e 48 pixels. No sprite de reserva ficam as ameias, a volta de fogo, o fecho de olho e a mola.

## As âncoras (o que não muda)

- O nome diz de onde o único veio: um lugar ou um chefão que já existe no jogo.
- A regra é contada pela lore, e não o contrário: o Gorro bate com a defesa porque é do Mamute, que aguenta o frio.
- Um único lançado nunca fica mais fraco: o efeito fica gravado no item de quem já tem.
- Os 34 têm o desenho próprio. Ele muda com a lore, nunca vira o desenho genérico do tipo. Único novo entra já com o dele.
- A pedra se troca na forja, e o corpo do único é sempre o mesmo: mudam a pedra, a luz em volta e o emblema do canto.

## O que mudou

- **29/12/2026** (o dono: "os itens tão aí pra mudar essa balança natural [...] sempre precisa ter uma troca"): entraram os dez que viram a
  balança num lugar e pagam em outro, cada um já com a pintura e a história dele.
- **28/12/2026** (o dono: "Nossa próxima prioridade, refactory visual dos itens"): os vinte viraram pintura, no tom dos cenários e
  dos bichinhos novos, com a ideia visual das tabelas acima. O equipamento não se veste mais: o traço no corpo saiu com os bichinhos
  pintados, e o único aparece no ícone, na ficha e no combate.
