# A arte do bichinho (a bíblia de arte)

## O tom dos cenários, 25/12/2026

O dono pediu um caminho novo sem levar o estilo atual em conta ("já fiz uns 5 refactory e nenhum eu gosto"). Entre as amostras, ficou com a
segunda: "sim o bosque pode ir até fim como piloto, ficou ótimo". O [Bosque na névoa](cenas-modulares.md#bosque) é esse piloto. Levar a
direção a todos os lugares foi pedido dele em 25/12/2026: "1 e 2 sim pra todos já pode ir fazendo um a um [...] Mas precisa
respeitar os objetos e interações, pra continuar existindo, não pode ser uma imagem de background apenas". No mesmo dia ele pediu
"fazer em todos mapa", as bancas da Feira por nível de volta e "uma geral no mapa do jogo". Os outros 16 lugares, o mapa do vale e
da fronteira, as 40 bancas, as miniaturas e as 29 salas da expedição estão pintados e esperam o aval dele no PR
([antes e agora](revisao-cenarios/README.md)).

- **A pintura sai da [fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets)** (`~/asset-factory`). Desde 29/12/2026 ela é o gerador que fez estas pinturas; a fábrica antiga, que
  o dono achava inútil, saiu. Dela vem só a pintura: o corte e a montagem são [este caminho](cenas-modulares.md), que termina sem placa de vídeo.
- **O lugar é feito de peças.** A pintura se reparte no que tem frente e fundo, no que se mexe e no que se usa, com as rotas e os
  nascimentos em [camadas invisíveis](cenas-modulares.md#as-camadas-invisíveis).
- **A câmera fica longe.** O dono: "parece que ficou muito próximo diminuindo o tamanho do cenário". A qualidade não depende
  do enquadramento. O chão livre ocupa perto de dois terços da tela, o marco do lugar cabe em um quarto da largura no tronco,
  e um arbusto tem no máximo o tamanho de um bichinho e meio.
- **A luz segue o tempo.** O dono (29/12/2026): "esse tom azulado durante o dia não sei se gosto muito dele", e da versão quente: "Gostei mais dessa
  versão, pra fazer durante dia ensolarado". No sol e no calor, sombra verde-oliva, contorno marrom e verde de folha. Nublado, chuva e os outros tempos do dia
  ficam no meio do caminho. O azul é da noite. Vale para os dez lugares de céu aberto; no gelo, na névoa, na lava,
  na Gruta, no Abismo e na Cidadela a cor é a identidade do lugar, e não muda ([a lista](cenas-modulares.md#a-luz-do-dia)).
- **A sombra tem cor.** De noite ela é azul-arroxeada, e no sol, verde-oliva. Preto e cinza puros não entram.
- **O chão é calmo.** Dois ou três tons próximos, em manchas grandes de borda recortada. O detalhe fica na moldura.
- **A moldura é escura, e o miolo é claro.** O olho cai onde os bichinhos lutam.
- **Poucas luzes quentes.** Dois lampiões bastam. De noite eles abrem o escuro em volta deles.
- **A noite é azul.** A cena escurece por multiplicação (`petDark` com `tint`). O véu escuro por cima deixava tudo cinza.
- **A neve do Natal cobre por igual** e conserva a sombra pintada em lilás (`soft` em `petSnowOver`). As manchas sorteadas
  do outro caminho apagavam a pintura.
- **A luz e a sombra já estão na pintura.** O plano leva `shaded`, e o montador não soma outra sombra embaixo das peças.
- **Uma mão só em todo lugar.** O lugar, o mapa, a miniatura, a sala da expedição e a banca aparecem lado a lado na mesma tela. Um
  desenho antigo no meio dos novos parece erro. Pintou uma coisa, olhe o que está em volta dela.
- **O pixel é um só.** A arte tem dois pixels por unidade da cena, e a tela mostra um número inteiro de vezes. A exceção é o bichinho, que tem quatro no
  mapa (o dono, 29/12/2026: "Vamos de opcao 2"), e o chão dos dez lugares com luz do sol, que também têm quatro. O monstrinho, o chefão, os baús e as coisas do rancho continuam com dois. No computador a
  expedição aparece em 4 vezes, porque em 3 cada pixel da pintura ficaria com largura quebrada.
- **Os monstrinhos das fases, os chefões e os bichinhos seguem o mesmo tom** (de 25 a 28/12/2026), na mesma grade de pixel: seção 2, "Os
  monstrinhos das fases" e "Os chefões são pinturas", e a seção logo abaixo.

**A referência somos nós.** O dono (29/12/2026): "já temos identidade visual própria não precisamos fazer referência externa". Pintura nova parte
de uma nossa, já aprovada. Os guias explicam o desenho pelo que ele é e faz, e nunca pelo nome de outro jogo. Guia de técnica (luz, paleta,
animação) continua valendo como fonte.

## Os bichinhos vivos, 28/12/2026

O dono: "Agora vamos trabalhar nos bichinhos do jogo, eles precisam ser visualmente diferente dos monstros, eles precisam ter
movimento, ataque, interações da uma conferida neles e você tem a liberdade de criar quantos assets e esqueletos for necessário". E, vendo a primeira leva
na cena: "notei que eles tão um pouco serrilhado na cena, se for por causa de downscale pode deixar eles um pouco maior isso também
ajuda a destacar eles dos monstrinho, pode deixar o laço, gostei".

As 63 espécies estão pintadas, nas quatro idades, no tom dos lugares e na mesma grade. Cada pintura tem um esqueleto, e a página a põe
em movimento. O caminho, da ideia ao jogo, está em [Bichinhos: da ideia ao jogo](pets-producao.md). As capturas de antes e agora estão na
[revisão](revisao-bichinhos/README.md).

**O que diz de longe quem é de casa:**

| | O bichinho | O monstrinho |
|---|---|---|
| O tamanho | o adulto tem uns 25 × 27 unidades | uns 22 × 20 |
| A cabeça | grande, perto da metade do corpo | na proporção do bicho |
| O olho | grande e redondo, com a íris clara embaixo e o brilho em cima. O mesmo nos 63 | pequeno e apertado, cada um o seu |
| A linha de fora | quente, no tom escuro do próprio corpo | azul-marinho |
| A cor | limpa, com a barriga ou o focinho creme | mais fechada, com a peça que ameaça à vista |
| O laço | sempre | nunca |

- **O laço é a marca de quem é de casa.** O dono (28/12/2026): "pode deixar o laço, gostei depois podemos vender outras cores deles na
  lojinha ou outros adereços, mas por hora deixa só ele mesmo". Ninguém mais no jogo usa um. A cor dele é a raridade: creme, verde,
  azul, roxo ou ouro. **Antes de vender outra cor, é preciso decidir para onde vai a raridade.** Isso é mecânica de loja, e passa
  pelo `bichinho-design`.
- **A raridade se lê em três degraus:** o laço, do comum ao lendário; os olhos na cor da raridade, do épico em diante; o emblema do elemento e os
  pontinhos de ouro que sobem, só no lendário. O corpo é o mesmo em todas. Nos 13 redesenhados antes já era assim. Nos outros 50 a raridade mudava o
  contorno: os tufos do raro, os chifres do épico, a peça própria do lendário (o anel, o manto, as asas de luz) e os 20% a mais de tamanho.
  **Proposta adiada pelo dono (28/12/2026):** uma peça de ouro por corpo, só do lendário, pintada como as formas raras.
- **Quem eles são vem da fauna e do folclore do Brasil:** a Capivara, o Guará, o Boitatá, o Tamanduá, a Carranca. Os 13 que já tinham nome
  no jogo continuam quem eram (o Taku, a Bibi, o Dante, o Leiteiro, o Brotinho, o Mino, o Breu, o Dragão de Rocha, a Samambaia, o Silvão, o
  Luar, o Jougofix e o Rabo-de-Cuia). A lore está em `docs/bichinho-lore/bichinhos/`, um arquivo por família.
- **Uma pintura, todos os movimentos.** São 35 ações para os 63, com o jeito de cada família. Desenhar quadro por quadro daria mais de
  70 mil, e cada ação nova começaria do zero.
- **O golpe está no corpo.** Ele recua, avança até o alvo e volta. O contato cai no segundo do dano.
- **Cada um é um indivíduo.** A cor, os olhos, a afinidade, as formas, a cicatriz e o jeito vêm da ficha. **O que a ficha diz aparece em
  todo corpo**: quem não tem a peça mostra em outra.
- **A idade se lê na proporção.** O filhote é quase só cabeça. O veterano é mais cheio, com a sobrancelha prateada e o broche de ouro no
  laço. Dois mudam de corpo ao crescer: o Rabo-de-Cuia nasce girino, como o dono aprovou em 29/11/2026, e a Bibi nasce uma
  bolinha de dois pés e vira um dragãozinho d'água.
- **O corpo fica inteiro em todo quadro.** Nada se solta, e quem cai deita no chão. O teste monta os 63 em todas as ações.
- **O pixel é o da pintura:** dois por unidade. A tela tem sempre um número par de pixels por unidade, a linha de fora é fechada, e o
  canto de cada degrau é meio transparente. Foi isso, com o corpo maior, que tirou o serrilhado.
- **O equipamento não se veste no corpo de ninguém.** Já era assim nos dez que o dono viu redesenhados ("Deixa o corpo do Taku à vista com qualquer
  equipamento", 01/12/2026). Ele fica no inventário, no combate e no ícone.
- **O sprite do `petart.py` virou reserva.** Ele serve aos programas que jogam pelo token e ao navegador que embaralha a leitura do canvas. As regras dele
  foram para [o fim desta bíblia](#o-sprite-de-reserva).

### O rosto limpo e a pintura inteira na ficha (29/12/2026)

O dono: "Tô achando taku meio esfumaçado a feição do rosto dele, e os personagens quando clica no perfil deles que amplia fica distorcido, conseguimos
fazer algum ajuste sem ter que redesenhar todos?". E, depois da primeira tentativa: "Pra mim foi quase imperceptível, se o desenho original já sai em
qualidade alta pq não usa ele na ficha?". Nenhum dos 252 desenhos foi pintado de novo. As originais eram limpas, e a perda estava na redução.

- **No rosto não há cor no meio do caminho.** O pixel é do traço ou é da pele. Mancha em volta do olho e boca marrom são defeito.
- **Onde ele aparece grande, é a pintura inteira**, sem pixel à mostra, com os mesmos ossos. Vale para a ficha e para a página de entrada. Na cena,
  quatro pixels por unidade, o dobro dos lugares: o dono escolheu entre três tamanhos (`mapa-tres.webp` e `mapa.webp`).
- **A boca fechada é um traço carimbado, como o olho.** Ela não se parte quando ele deita, e some quando a boca abre.
- **A marca pousa na pele do rosto:** a cicatriz, o dente e a sobrancelha prateada. O broche fica no pano.
- O caminho está em [pets-producao.md](pets-producao.md#a-ficha-a-pintura-inteira), e o antes e o agora, em [revisao-bichinhos](revisao-bichinhos/README.md).

## Os itens pintados, 28/12/2026

O dono: "Nossa próxima prioridade, refactory visual dos itens". Tudo o que se guarda, se veste, se come, se acha ou se põe no rancho virou
pintura, no tom dos lugares e na mesma grade. O caminho, da ideia ao jogo, está em [Itens: da ideia ao jogo](itens-producao.md). As capturas de
antes e agora estão na [revisão](revisao-itens/README.md).

- **A raridade é a matéria.** O comum é de couro, pano e madeira, costurado em casa. O incomum é de bronze e cobre, batido no martelo. O raro é de prata
  e aço, polido. O épico é de cristal e ametista, com a luz por dentro. O lendário é de ouro e âmbar, ornado. Antes a peça era a mesma, só com outra
  cor, e o equipamento era todo dourado e chapado (o problema 13 da conferência).
- **É feito para pata, e não para mão.** A luva tem quatro dedos redondos, o elmo tem lugar para as orelhas. O que servir numa pessoa está errado.
- **A pedra é o elemento**, e toda peça tem uma, sempre à vista. O dono: "o item também deveria ao menos mudar a cor pra ficar coerente com o novo
  elemento". A forja muda a pedra, e o corpo da peça fica.
- **Dois desenhos por item, e nenhum esticado.** O grande (48, e 64 no rancho) vai nas listas. O pequeno (24 e 32) é outra redução da mesma pintura, e vai
  nos botões e na cena. Na tela, só em uma ou em duas vezes.
- **O pixel do item é o da cena.** Na mão do bichinho, no chão da expedição e no voo do baú, dois pixels da pintura fazem uma unidade.
- **O rancho continua vivo.** O fogo, a água, a lona, o balanço e a bailarina se mexem a partir da própria pintura. De noite, quem dá luz abre o escuro em volta.
- **O ovo conta o que se sabe dele.** A casca tem as cores de quem vai nascer. A do lendário certo é de ouro, com a cinta acesa.
- **O relicário do Primeiro Ovo é da mesma mão.** O pilar, o berço e o Ovo são uma pintura, e a vida é a luz que desce na janela e a casca que racha.
- **A peça irmã sai do mesmo molde.** Os quatro berrantes são um chifre só, e os três elixires dividem a rolha e o anel. Muda a matéria e o enfeite, e a
  forma é a mesma.
- **O lendário se diz na carta.** As três faíscas que iam em cima de cada desenho foram para o fundo da carta de ouro. O item fica limpo.
- **O emblema do elemento é dono do canto de cima, à direita** (29/12/2026). Nos únicos, a parte que diz o que a peça é olha para a esquerda: a ponta da pinça, a
  ponta caída do chapéu, as penas da pata. Pintadas para a direita, as três sumiam atrás dele.
- **Golpe pesado** (30/12/2026). Cada peça se reconhece pelo que faz na espera. O elmo tem as ameias do Forte, as chamas do amuleto dão a volta,
  o olho do lenço vigia e a mola das botas empurra a pata. O Sinete do Colosso leva na face o losango turquesa do núcleo do Golem.
- **Quem compra vê nele.** No ateliê, a aura aparece no próprio bichinho, e não num vulto. A volta abre com a largura do corpo.
- **A arma enche o botão.** No botão da habilidade, ela vai inteira, no centro, e passa um pouco da moldura por igual.
- **O que ficou como estava:** o Ladrão de Presentes e a decoração do Natal, por serem de temporada (o baú dele, que fica no lugar até alguém abrir, já é
  pintura), e os ícones de um tom só do menu (`PET_ICONS`), que são letra, e não coisa.

## As magias pintadas, 29/12/2026

O dono (28/12/2026): "agora vamos focar os efeitos de magia... deixo ao seu critério o refactory, tanto das skill como dos ícones e efeito". Os poderes, os
combos, o golpe de todo dia, as habilidades, as armas em uso e os ícones viraram pintura. O caminho está em [Magias: da ideia ao jogo](magias-producao.md), e o
antes e agora, na [revisão](revisao-magias/README.md). As notas das seções 7 e 8 com data anterior contam o porquê de cada regra. Onde falam do desenho em código,
vale o que está aqui.

- **O primeiro elemento dita a forma, e o segundo, a matéria.** O dono: "exemplo fogo + pedra diferente de fogo + agua". São 37 poderes. A forma se lê em
  preto e não muda com o par. A cor de quem manda ocupa dois terços do desenho.
- **O par aparece em tudo:** no poder, no rastro do golpe, na carga, no que fica no chão e no canto do ícone. O tempero do arcano é efeito de verdade, e
  continua na beira.
- **A sonda mostra a regra.** O dono: "uma sonda no chão pra mostrar até onde vai o alcance sem poluir muito". O tamanho vem do servidor. Só a do bichinho de
  quem está vendo aparece. Longe dos inimigos ela descansa, e acende quando um chega perto.
- **A pintura é o corpo, e a vida é o que anda em volta.** A luz e a sombra ficam atrás. A miudeza voa na frente, na cor da matéria.
- **O branco é do impacto,** um quadro só. Depois, a cor.
- **O golpe comum fica pequeno.** Só o combo é maior que o poder. O tamanho e a transparência do combo no chefão são os que o dono aprovou.
- **O bichinho continua à vista.** A aura e a casca deixam ver o rosto, e o ícone que sobe em cima dele tem o tamanho simples.
- **O que se acumula se conta** (29/12/2026). A ferida das Pinças soma, e cada uma é uma gota na frente do pé de quem levou, até seis. A mesma marca repetida por
  cima não dizia nada. No chefão, quem luta colado cobre o pé dele, e a fila fica embaixo da barra de vida. O corta-cura é a cruz verde da cura partida por um rasgo
  roxo: a cruz já quer dizer cura no jogo inteiro, e partida ela diz o contrário.
- **O Selo de pedra** (30/12/2026). A cada uso do Sinete, o losango faz um arco até o alvo. Fica um losango por marca, até três, um sobre o outro
  ao lado do corpo. A coluna deixa o pé livre para as feridas e o rosto à vista. Com movimento reduzido, ficam os losangos parados e a luz do contato.
- **A raiva é vapor.** A Fúria solta dois jatos dos lados da cabeça. O X vermelho na testa saiu: é sinal de desenho japonês, e não do vale.
- **Cada ícone é uma coisa.** São 96 ladrilhos, com o fundo na cor do galho, em 48, 38 e 24. Nenhum é igual a outro.
- **O evento também é uma coisa** (02/01/2027, o dono: "cria os ícones dos eventos no novo formato também"). Eram seis sinais de uma cor para dez eventos, e
  todo chefão era a mesma coroa. Agora cada um tem o seu ladrilho, e cada chefão mostra a cara ([a lore](bichinho-lore/magias/icones-eventos.md)).
- **O que ficou como estava:** os sinais de uma cor ao lado de texto (`PET_ICONS` e `PET_SKILL_ICONS`), o tremor e o clarão da cena (`PET_SCREEN`) e os golpes
  dos chefões.

## Antes de mexer num cenário

O [tom dos cenários](#o-tom-dos-cenários-25122026) substitui o Estudo 2 das Dunas, de 24/12/2026. A planta, as peças e a vida de cada lugar estão em
[Lugar por lugar](cenas-modulares.md#lugar-por-lugar), e a lista do que falta provar, no [checklist](checklist-arte.md).

Para os monstrinhos da defesa, veja [o padrão deles](monstrinhos-producao.md). Para provar um lugar no jogo, [como testar um lugar vivo](cenarios-producao.md). A Praça orienta o comportamento das peças e dos alvos.

Para os bichinhos, veja [da ideia ao jogo](pets-producao.md). Para os chefões, [o caminho deles](chefoes-producao.md).


O padrão visual da aba Bichinho: o que todo desenho novo segue e o que a conferência cobra. É o documento que o agente
`bichinho-arte` (`.claude/agents/bichinho-arte.md`) lê antes de desenhar e atualiza depois. A história de cada tela,
com o pedido do dono e o porquê, continua em `docs/design.md` ("O bichinho"). Aqui fica a regra.

Quando a regra muda, mude aqui no mesmo commit, com a data e o motivo. Proposta que o dono ainda não aprovou fica
marcada como **proposta**.

## 1. Direção de arte

- **O estilo:** pixel art de 16 bits, com luz e volume. Os corpos são lidos de longe, e os detalhes ficam para perto.
  A primeira versão era de 8 bits e foi trocada (11/11/2026, o dono: "tudo visualmente tá muito igual… pode puxar o
  visual pra 16bit").
- **A câmera:** vista de cima e um pouco de frente (três quartos). O fundo de cada lugar é uma faixa no alto da pintura, que dá
  profundidade. Nada tem ponto de fuga: a perspectiva é ortográfica.
- **Os bichos em três quartos, virados para o lado em que andam** (19/11/2026, a partir de uma referência do dono: "talvez essa ideia
  de ser sempre de frente costa é algo que precise ser trabalhado"). De frente e espelhado, todo corpo é simétrico e tende ao monte, e
  quem anda para os lados desliza como um adesivo. Em três quartos, o focinho, o pescoço, a cauda e as asas saem para os lados, e cada
  corpo ganha uma anatomia que se lê de longe. Isométrico não: é a câmera do cenário. A pintura olha para a direita, e a página espelha.
- **O lendário se reconhece sem ler nada:** o laço de ouro e o emblema do elemento atrás da cabeça. O emblema é decisão do dono
  (22/12/2026): no aidlepets a carta do cardline perdeu o sentido, e ele pediu algo do elemento. É a chama, a gota com a onda, a folha com
  a nervura, o raio, o cristal, a lua com a estrela. É só desenho: não tem efeito no jogo.
  - Ele flutua no vão que o corpo menos cobre, nunca na frente do rosto (`haloOf`, no `petrig.js`), e sobe e desce devagar.
  - Sai de `scripts/bichinho_emblemas.py`, em três tamanhos: o do filhote, o do jovem e o do adulto. São planos de cinco tons, com a luz de cima e da
    esquerda, dentro de um contorno escuro do mesmo tom.
  - Testado e descartado: o emblema na cor da joia sorteada (a chama azul parecia água), o símbolo do aidlepets em ouro (lia como
    outra coroa) e o vaga-lume (pequeno, igual em todos).
- **A luz:** vem de cima e da esquerda, sempre. A sombra fica embaixo e à
  direita. Peça com a luz do outro lado é defeito.
- **A cor puxa o tom (hue shifting):** na sombra, a cor gira para o azul ou o roxo, e na luz para o amarelo ou o quente
  (`PET_MOB_RAMPS`). Rampa que só escurece e clareia (do preto ao branco) é defeito.
- **O contorno:** escuro embaixo e, do lado da luz, um tom entre ele e o corpo (o contorno seletivo). No bichinho, ele é sempre
  fechado: a linha que some e volta vira uma beira pontilhada. Onde o pé toca o chão, ele vem com a sombra de contato (o disco escuro e
  transparente).
- **O pixel é inteiro:** a pintura tem dois pixels por unidade da cena, e a tela dela tem um número par deles por unidade (2, 4 ou 6,
  `petSceneDensity`). Com número ímpar, um pixel sai grosso e o vizinho, fino, e tudo parece serrilhado (28/12/2026). Nunca use rotação
  livre nem escala quebrada num desenho pronto, porque daí saem pixels de tamanhos diferentes na mesma tela (os *mixels*). O bichinho gira
  porque é remontado na grade a cada quadro (`petbones.js`), e não porque a imagem dele é girada.
- **A cena é mídia:** as cores dela não usam os tokens da página, e ela é igual nos dois temas. De noite (das 19h às 6h)
  ela escurece sozinha, o que brilha ganha o halo (`petGlow`) e cada bichinho leva a luz dele (seção 4, "O herói se
  lê em todo lugar").
- **O original:** os bichos, os lugares e os nomes são do cardline. Nada imita personagem, monstro ou marca de outro
  jogo, nem com outro nome. O pestinha (GPL-3.0) só foi lido na documentação, e nenhum desenho ou código veio dele.
- **Nada do bichinho vai para a pipeline** (o vídeo, o overlay): ele vive no Início.
- **A identidade vem antes do desenho, em tudo** (19/11/2026). O dono, ao aprovar a Gosmatriz: "não tire a identidade
  do boss, antes ele era o rei gosma, agora ele é um gosma sem referência a rei. Antes de pensar na arte do boss pense
  na identidade dele, se for preciso monte uma lore e deixe anotada em .md pro chefe que estiver trabalhando. A
  identidade visual precisa nascer de um ponto inicial e então ser trabalhada"; e logo depois: "Isso vale pra mais
  coisa, bichinho, áreas do mapa, chefes, eu tendo a generalizar pra tudo". Vale para o bichinho (os corpos, os
  elementos, as formas raras, as fases), os lugares e as áreas do mapa, os chefões, os monstrinhos e as espécies, os
  personagens (quem atende na feira, os moradores do rancho) e as coisas do mundo que têm nome. A ordem:
  1. **O ponto inicial:** o que a coisa já é, antes de qualquer ideia nova: o nome, o lugar, o que ela faz na regra, o
     desenho de hoje e o que o dono e quem joga já conhecem dela. O nome costuma dizer a identidade (o Rei Gosma é um
     rei; o Ent Ancião, um velho; a Praça, onde os bichinhos se encontram), e o redesenho a mantém.
  2. **A identidade e a lore**, num arquivo dela em `docs/bichinho-lore/`, na pasta do tipo (o modelo e o índice estão
     no `README.md` de lá; o exemplo completo é `chefoes/gosmatriz.md`): quem ela é, a história curta, a regra contada
     pela lore, de onde sai cada parte do desenho e as âncoras, o que não pode mudar sem o dono. A lore se escreve
     quando a coisa for trabalhada, não toda de uma vez.
  3. **Só então a arte:** cada peça do desenho responde a algo da identidade. Quando o jeito de hoje está errado (a
     coroa copiada, um desenho que não se lê), troca-se o jeito e fica a identidade: no Rei Gosma, outra marca de rei,
     nunca outro bicho.
  Trocar a identidade (o nome, o papel, o bicho, o clima de um lugar) é decisão do dono, com a proposta antes do
  desenho. A regra nasceu da Gosmatriz (seção 2), que trocou a identidade em vez de só trocar a coroa.

### As medidas

| O quê | Tela | Onde fica o pé | Mora em |
|---|---|---|---|
| Bichinho filhote | na cena, de 14 a 27 unidades de largura e de 14 a 23 de altura | o `pe` do `boneco.json`, no meio de baixo da caixa de 24 | `docs/cenas/bichinhos/<espécie>/filhote.png`, `petRig` |
| Bichinho jovem | de 16 a 28 de largura e de 19 a 29 de altura | o mesmo | `jovem.png` |
| Bichinho adulto | de 19 a 32 de largura e de 21 a 33 de altura. O do meio tem 25 × 27 | o mesmo | `adulto.png` |
| Bichinho veterano | de 21 a 35 de largura e de 22 a 36 de altura | o mesmo | `veterano.png` |
| Emblema do lendário | 18, 21 e 25 px da pintura: o filhote, o jovem e o adulto | atrás da cabeça | `docs/cenas/emblemas.png` |
| Monstrinho | célula de 128×88 px da pintura. Na cena, de 16 a 30 unidades de largura e de 14 a 25 de altura; as crias, de 11 a 16 de largura | (64, 74) da célula | `docs/cenas/monstros/<lugar>.png`, `petMobs` |
| Monstrinho gigante | célula de 168×116 px: o mesmo desenho, reduzido 1,3 vez maior a partir da pintura grande | (84, 98) da célula | `docs/cenas/monstros/<lugar>-gigante.png` |
| Peça do golpe (as 13, a fumaça e a chama) | célula de 72×64 px, em quatro quadros | o meio, em (36, 32) | `docs/cenas/monstros/golpes.png`, `petMobs.piece` |
| Chefão | de 64 a 83 unidades de largura e de 55 a 76 de altura, na luta. A célula muda de um para outro. No caminho da defesa, no pino e nas listas, o retrato pintado | o `pe` da receita | `docs/cenas/chefes/<chave>.png`, `petChiefs.body`, `petChiefs.img` |
| A Rainha das Doze | uns 118 × 102 unidades, com a roda e os pescoços | o meio da enroscada | `docs/cenas/chefes/rainha/`, `petChiefs.queen`, `petQueenCv`. A barra, o meio e quem ela empurra usam o corpo sem os pescoços (`PET_QUEEN_BODY`) |
| Baú de chefão | até 36 unidades de largura | o pé da receita | `docs/cenas/chefes/baus.png`, `petChiefs.chest` |
| Peça do cenário | dois pixels da pintura por unidade | o `foot` da receita | `docs/cenas/<lugar>/`, `petScenery` |
| Moita do esconde-esconde | 64×48 px da pintura (32×24 unidades) | (32, 46) | `docs/cenas/moitas.png`, `petScenery.bush` |
| Banca da Feira | célula de 132×128 px da pintura por nível: a banca cresce de uns 60 para uns 100 px de largura | (66, 114) | `petStalls` (`petstalls.js`), `docs/cenas/bancas/` |
| Equipamento, único, relíquia, arma, comida, item da conta e achado | 48×48 nas listas e 24×24 nos botões e na cena (12 unidades). Na tela, em uma ou duas vezes: 24, 48 ou 96 px | o meio, com a linha de fora de um pixel. O grande tem até 30 cores, e o pequeno, até 18 | `docs/cenas/itens/<folha>.png` e `-p.png`, `petItems.img`, `petItems.sprite` |
| Emblema do elemento no único | 15×15 no grande e 9×9 no pequeno | o canto de cima, à direita | `marca-<elemento>`, na folha dos únicos |
| Baú do ateliê (os cinco) | 48×48: cresce com os lugares | o meio | `bau-60` a `bau-140`, `petChestImg` |
| Caixote da defesa, trouxa, taça e medalha | 48×48 na cena (24 unidades) e 24×24 no pino do mapa | duas linhas acima da beira | `petLootPut`, `petLootPinImg` |
| Item do rancho | 64×64 (32 unidades na cena). Quanto mais raro, maior e mais alto | duas linhas acima da beira, no meio | `docs/cenas/itens/rancho.png`, `petRanch.draw`, `petDecorImg` |
| O bilhete da encomenda do ferreiro | 64×64 | o risco da peça, de 48, em (6, 5), e o lacre no canto de baixo | `petItems.note`, `petOrderImg` |
| Ovo | 48×48 na lista. Na abertura e na chocadeira, peças soltas | o pé no ninho | `petRanch.eggs`, `docs/cenas/itens/pecas.png` |
| As aberturas (a cápsula e o ovo) | 128×96 px da pintura, em duas vezes | o meio em 64 e o pé em 76 | `PET_STAGE`, `petCapsule`, `petHatchShow` |
| Ícone do rastro (desde 03/12/2026) | 48×48: o pixel da cena em 4 vezes, a meia-grade em 2; três marcas do próprio rastro, de idades diferentes | o pé em (·, 10,5) da cena | `petTrailImg` (pinta com `PET_TRAIL_FX`) |
| Rastro na cena (desde 03/12/2026) | a meia-grade: cada pixel do desenho mede meio pixel da cena, o pixel dos personagens de 48 numa caixa de 24 | o meio em x, o pé em y | `PET_TRAIL_ART`, `petTrailDraw` |
| Ícone do menu | 9×8 | | `PET_ICONS` (vira SVG, `petIcon`) |
| Ícone de talento, escolha, habilidade e poder | 48, 38 e 24 | nunca numa medida do meio | `petMagic.icon` |
| Sinal ao lado de texto | 9×9 | uma cor | `PET_SKILL_ICONS` |
| Cena de um lugar (os 17) | 300 de altura, 188 de largura. A pintura tem 376×600 | o chão anda de 22 (a Praça) ou 44 (os outros) até 254, dentro da camada de onde se anda; o meio da luta fica em 150 | `PET_TALL`, `petFit(cv, H)`, `petMidY`, `petScenery` |
| Areia da Arena em pé | a luta usa 152 × 66 unidades, a 18 de cada lado da tela | o meio em (94, 147). A sonda é cortada na corda, a 98 × 62 do meio | `petArenaRingAt` |
| Mapa | 324×288 px da pintura (162×144 unidades) | o ponto de cada lugar | `PET_MAP`, `PET_MAP2`, `PET_MAP_H` (`petmap.js`) |
| Sala da expedição | 480×216 px da pintura (240×108 unidades). A cena mostra de 127 a 240 de largura | a trilha entre as linhas 66 e 79; o pé dele na 73 | `PET_TRIP_H`, `PET_TRIP_FOOT`, `petTripRoom`, `petRooms` |
| Mini jogo | 88×60 | | `PET_GW`, `PET_GH` |

### As paletas

- **O bichinho** tem as cores da pintura dele. Por cima, a página só mexe em três coisas: gira o tom do corpo um pouco, pela semente
  (`shift`); pinta o laço na rampa da raridade (`SCARF`); e tinge as pontas na rampa da afinidade (`DYE`), as três no `petrig.js`. A luz da pintura
  continua: a rampa nova entra pelo claro e escuro de cada pixel.

- **O tom de cada elemento** fica em `DYE` (`petrig.js`) para o bichinho, em `PET_MOB_RAMPS` para os monstrinhos (sete luzes, da sombra ao
  brilho) e em `PET_EL` para os efeitos (o contorno, a sombra, a cor e o claro). O brilhante gira o tom do corpo. Quem é quase todo cinza ou
  branco não tem tom para girar, e fica dourado.
- **A raridade** tem uma cor só, a mesma em toda parte: comum cinza-claro, incomum verde, raro azul, épico roxo e
  lendário dourado (`PET_RARITY_GLOW`, e `petart.GLOWS` no corpo). É a única cor que sai da cena para a página (a
  janela da carta, a pílula `petRarChip`, o medalhão do talento). Na página, o item é uma **carta** (23/12/2026, a opção C
  do dono): o desenho em múltiplo inteiro sobre a cor cheia (`--win`, mais escura que o brilho, para o item claro não sumir)
  e o nome na placa. Ícone novo se confere em cima das quatro janelas (`docs/design.md`, "A raridade é a carta cheia").
- **O elemento é uma palavra fora da cena:** nenhum botão, texto ou fundo da página ganha a cor do elemento.
- **Como montar uma rampa nova** (Slynyrd, Pixelblog 1): de 5 a 9 tons, o tom girando até uns 20° por passo (mais
  quente para o claro), a saturação mais alta no meio e mais baixa nas pontas, nunca 0% nem 100%, e o contraste entre
  vizinhos parecido. Superfície dura pede mais giro, e a macia, menos.

## 2. Criaturas (o bichinho e os monstrinhos)

- **A silhueta vem primeiro.** Pintado de preto, cada corpo tem de ser reconhecido em um segundo. Base de duas ou três
  formas simples, e o detalhe por dentro. Confira com `scripts/qa_bichinho.py`, a 24 pixels de altura.
- **Os nove corpos do bichinho** (`petart.BODIES`): o corpo vem do sorteio no nascimento (o elemento pesa, `BODY_WEIGHTS`) e não muda. O
  corpo dá a silhueta e o jeito de se mexer. O elemento dá o bicho:
  | Corpo | A silhueta | Como se mexe |
  |---|---|---|
  | bolota | a bola com a cara nela mesma, sem pescoço | pula, achata e rola. No crítico, vai rolando |
  | bípede | em pé, a cabeça grande sobre o corpo estreito | anda balançando os braços e bate de garra |
  | quadrúpede | a mesa: o corpo no alto das quatro patas, com vãos entre elas | trota, e salta no golpe |
  | ave | o ovo de pé, com o bico para a frente e a cauda para trás | anda aos passinhos, e corre voando |
  | serpente | a rodilha no chão e o pescoço erguido | a rodilha desliza, e o golpe é o bote do pescoço |
  | fantasma | a bola no ar, com o rabicho | flutua sempre, até dormindo, e se inclina inteiro |
  | inseto | os gomos, as antenas e as patas finas | as patas se alternam depressa, e ele cai de costas |
  | golem | o bloco de braços grossos, sem pescoço | pesa no chão, e desce o punho |
  | anfíbio | agachado, com os olhos no alto | vai aos pulos, e o papo respira |
- **Uma peça que só ela tem.** É por essa peça que se reconhece a espécie de longe: a
  poça na cabeça da Capivara, a casa nas costas do João-de-barro, o pavio aceso do Pavio, os anéis do rabo do Quati.
- **Os lendários de 02/12/2026 têm a estética dos personagens novos** (o dono, 02/12/2026: "algo visualmente diferente,
  já combinando com a nova estética do jogo — olha os personagens novos, como estão: Taku, Leiteiro, Bibi, Dante"). Os
  oito únicos que mudam o jeito de lutar (`petunique.NEW`) não seguem os três desenhos do tipo:
  | Onde | Como |
  |---|---|
  | O ícone | pintado, como todo item (28/12/2026): a peça que só ele tem, com a luz na cor da pedra abraçando o contorno e o emblema do elemento no canto de cima, à direita. Com a carta dourada, são os três sinais de longe |
  | O desenho de cada um | sai da lore (`docs/bichinho-lore/itens/unicos.md`): as lentes de vidro de tempestade com a pena do Grifo; a faixa de vidro escuro com o reflexo roxo; a bota de placas da casca com as frestas em brasa e a espora de ferrão; a sandália de madrepérola com a corda azul em V, a concha e a água que sobe; o punho de pedra com a rachadura turquesa; o gorro de copa azul com o pelo do Mamute, a presa de marfim e os pingentes de gelo; o cachecol de musgo dobrado, listrado, com as franjas e as folhinhas; o cordão com as três lascas, a do meio acesa |
  | No sprite de reserva, de 24×24 (`petart._gear_unico`) | o traço dele no lugar do lendário genérico do tipo: a pena subindo da haste, a viseira escura com o olho roxo por trás, as placas e o ferrão no pé, a poça colada no pé, o punho de pedra com a racha, o gorro branco com a faixa azul e os pingentes, o cachecol listrado com a ponta e o broto, a lasca em pé no cordão em V. O desenho passa como o número `petart.unique_shape(chave)` (de `UNIQUE_SHAPE` em diante) pelo `pet._look`; os doze de 17/11/2026 entraram no mesmo caminho (abaixo) |
  | Na cena, em toda espécie | o corpo fica livre, como todo equipamento (desde 01/12/2026, "Deixa o corpo do Taku à vista com qualquer equipamento"): o lendário aparece pelo ícone e pelo momento dele na cena |
  | O momento na cena | as Sandálias da Maré Cheia deixam o rastro `mare_cheia` (`PET_TRAIL_FX`, por `pet.ITEM_TRAILS`): a poça onde ele pisou e a gota que sobe dela e some. Vale para toda espécie, e o rastro comprado no ateliê vem antes. Os outros momentos (a viseira devolvendo o poder, o cachecol brotando na cura, o colar acendendo depois de apanhar) pedem a reprise marcar o golpe de cada regra e estão em "Os problemas conhecidos" |
  **Os doze de 17/11/2026 entraram no mesmo padrão em 02/12/2026** (o dono: "Ajusta o visual dos lendários antigos pra
  ficarem no novo padrão"). Cada um saiu da lore (`unicos.md`, "O desenho dos de 17/11/2026"), com a mesma régua: o
  ícone, o traço em `_gear_unico` e o número em `UNIQUE_LOOKS` (os oito novos primeiro, os doze
  depois, para o número de nenhum mudar quando a lista cresce). As regras que saíram desse trabalho:
  - **Dois do mesmo tipo nunca se parecem**, no ícone (a silhueta) e no corpo (o teste confere os quatro de cada tipo em
    cada corpo). As luvas: o soco de lado com o magma, o punho de frente com a racha, o bracelete de blocos e a luva
    de pedra rachada; as botas: a bota de placas de lado, a sandália de frente com a água, a sandália de lado com a asa
    e a greva de lado com a crista.
  - **O que lê como outra coisa muda de forma, não de cor.** Testado e descartado: o monóculo com a corrente reta para
    baixo (vira lupa: a corrente frouxa em U por baixo resolve), a capa em sino (vira água-viva; a calça, com o forro em
    V: o capuz com a abertura escura resolve), a braçadeira com espinhos do lado (vira caneca) e na diagonal (vira cano):
    em pé, com a boca rasa, as juntas desencontradas e a beira quebrada, ela lê como peça de armadura.
  - **No corpo, a peça da cabeça pinta por cima do enfeite do elemento** só na linha das pontas (a coroa, o pico):
    senão as orelhas e as folhas escondem o desenho.
  - **O rastro de bota é o momento barato na cena** (não depende da reprise): as Sandálias do Vento Verde (`vento_verde`)
    e as Grevas do Trovão (`trovao`, o estalo e o eco seis quadros depois) entraram com a Maré Cheia em `pet.ITEM_TRAILS`,
    só no lendário, e o rastro comprado vem antes. As outras peças não têm momento próprio: o lugar delas é o golpe, e
    isso fica com as pendências da reprise.
  **Os dez de 29/12/2026** (`petunique.TRADES`, os que viram a balança num lugar e pagam em outro) já nasceram pintados. Cada um é um pedaço
  do que o mundo já tinha: a pinça do Escorpião-rei, o dente do Devorador, o coral da Tartaruga da Praia. A lore e o desenho de cada um estão em
  `unicos.md`. No sprite de reserva, o número deles vem depois dos vinte.
  Para conferir: `bichinho_vitrine.py --parte unicos` (os 30 lado a lado) e, no corpo, `tests/test_petunique_arte.py`.
  - **A pedra trocada na forja muda só a pedra** (05/12/2026; o dono: "o item também deveria ao menos mudar a cor pra
    ficar coerente com o novo elemento"). Quem o único é não muda: o corpo, o material e o brilho do material ficam (os
    Punhos de Magma continuam com o magma nas frestas, a bota da carapaça com as frestas em brasa). Testado e descartado:
    trocar o `X`/`Y` da paleta inteira, que pintava o magma de azul e a grama das Sandálias do Vento de vermelho. O que
    segue a pedra (`g.element`, e não `g.unique.element`): a joia da peça (o verde puro da folha, trocado por `GEMS`), a aura e o
    emblema do canto (`marca-<elemento>`), os três no `petitems.js`. O desenho fica em cache por peça e por pedra. No corpo de 24×24, a
    pedra já vinha do `petgear.colors` (a quarta cor, `GEM`): os três pixels de joia do traço seguem a pedra nova.
- **A forma rara** é uma peça que só ela tem e que se lê de longe. São 12, duas por elemento, no adulto e no veterano: as asas de chama e o
  magma, a nadadeira e a cauda de peixe, a casca e as asas de pétala, as asas de raio e as esferas, o manto e o terceiro olho, as placas
  e os punhos. Nove são pinturas presas aos ossos (`docs/cenas/raros/`). O magma, as esferas e o terceiro olho são da página
  (`petrares.js`). A peça nasce no lugar certo de cada corpo (as costas, a nuca, a ponta da cauda, as mãos) e nunca cobre o rosto.
- **Os monstrinhos das fases** (25/12/2026) foram refeitos de uma vez, no tom dos cenários. O dono: "quero que refaça todos os
  monstros das fases em outro pra, tem liberdade total pra refazer e ajustar, teve algumas tentativas de melhorar uns mas não
  gostei de nenhuma, pode seguir a mesma identidade visual que foi criada". E depois: "não precisa ser um bloco por monstro,
  pode fazer assets separado, hoje também me incomodam que eles não atacam mas dao dano". São 74 espécies: nove da Praça, nove
  de cada lugar do vale e onze da fronteira. Quem é cada uma está em `docs/bichinho-lore/monstrinhos/`, e o caminho da pintura
  ao jogo, em [monstrinhos-producao.md](monstrinhos-producao.md). As regras:
  - **Cada um é um bicho.** O Caranguejo não é o Besouro com pinças, e a Espuma não é a Assombração com bolhas. A regra pode ser a
    mesma da Praça; a silhueta, o jeito de andar e o golpe são de cada um.
  - **Uma identidade por espécie, com uma peça que só ela tem:** os pregadores da Assombração, a pinça única do Caranguejo, o
    lenço da Poeirinha, o capacete de coco do Sapo. É por essa peça que se reconhece o bicho em 24 unidades.
  - **O monstrinho lê como inimigo ao lado do bichinho:** o contorno escuro de tinta azul-roxa, a cara fechada e a pose de quem
    vai. A cor do corpo tem uma luz diferente da do chão do lugar. Três do Vulcão (o Morcego-de-cinza, o
    Besouro-de-obsidiana e o Tatu-de-basalto) sumiam no chão e foram clareados. Na Gruta e no Abismo, quem é escuro se lê pelo
    contorno, pelo cristal e pelos olhos acesos.
  - **Três quartos, virado para onde anda.** A pintura olha para a direita, e a página espelha.
  - **Cinco poses por espécie:** parado, no passo, preparando, atacando e apanhando. A de preparar e a de atacar mudam a silhueta
    inteira: o corpo encolhe e recua, depois estica. Se as duas se confundem em preto, a pose não serve.
  - **O elemento é cor, não desenho.** A região principal de cada espécie (`cor`, na receita) troca de rampa na mesma luz, e o
    resto do corpo puxa um pouco para ela (`tinge`). Na cor da casa, fica a pintura como saiu. Os olhos, os dentes e a peça de
    identidade não mudam.
  - **O jeito da leva é uma peça por cima** (`petMobs.push`). O blindado ganha uma chapa de aço no alto do corpo, na luz da
    própria pintura; o furioso, as chamas; o veloz, os riscos do vento e a poeira; o esquivo, as sombras de si mesmo; o
    protegido, a bolha. O gigante tem folha própria, para o pixel continuar do mesmo tamanho.
  - **O que solta pelo caminho** (`solta`) é uma partícula de vez em quando: a brasa, a gota, a folha, o floco, a faísca. Uma só
    por vez, e nunca na frente do rosto.
  - **O andar é de cada corpo** (`anda`): pulo, patas, pés, rasteja, flutua, voa. O pulo tem altura e pousada, quem voa balança a
    seis unidades do chão, e quem rasteja não sobe.
  - **As crias da Gosmatriz e quem luta na expedição são estes mesmos desenhos** (`petMobs.pace`). Um monstrinho novo entra na
    receita e aparece em todo lugar: na leva, na lista do lugar, na Reunião e na expedição.
- **O que ficou para trás** (para ninguém refazer): até 25/12/2026, o monstrinho de um lugar era o corpo do tipo, desenhado em
  código, com peças por cima. A Gosma (03/12), o Morcego (04/12, da prancha do dono, depois de uma primeira proposta recusada com
  "Ficou feio, trabalhe em cima dessa referência") e o Besouro (13/12) ganharam versões próprias, e nenhuma convenceu. O que se
  aprendeu com elas continua valendo:
  - **A referência do dono manda na forma**, e a bíblia manda no traço.
  - **Nada cobre a boca.** O tufo de pelo no peito do Morcego virou uma grade de dentes.
  - **O pelo se lê pela beira serrilhada.** Pontinhos espalhados no corpo viram ruído.
  - **Uma densidade só na cena.** O monstrinho com menos pixels que o bichinho ao lado parece de outro jogo.
- **Os chefões são pinturas** (26/12/2026, esperam o aval do dono no PR). O dono: "eles foram trabalhando algumas vezes mas não tão
  nesse novo modelo", "os chefões podem ter seus próprios baús hoje todos tem um baú especial mas ele é genérico" e
  "principalmente a rainha ela não tem nem perto do nível de qualidade que precisamos ela é a peça central do jogo". Cada um dos
  doze é uma folha pintada, no tom e na grade dos lugares (dois pixels por unidade). O caminho, do pedido ao jogo, está em
  [Chefões: da ideia ao jogo](chefoes-producao.md). Quem desenha na página é o `petChiefs` (`petchiefs.js`). As regras:
  - **O desenho mudou, o bicho não.** A identidade, as âncoras e a relíquia são as da lore (`docs/bichinho-lore/chefoes/`). Mudar
    uma âncora é decisão do dono, com a proposta antes do desenho.
  - **Grande de verdade.** O corpo tem de 64 a 83 unidades de largura e de 55 a 76 de altura. O bichinho adulto tem umas 20. Do
    tamanho de antes (39 a 69 de largura), o chefão lia como mais um monstrinho.
  - **O golpe está no corpo.** Preparando, ele recua com a arma à vista. Atacando, ele estica. Cansado, ele está no chão, de olho
    quase fechado: é a hora de bater. As três têm silhuetas diferentes em preto.
  - **A fase se reconhece sem ler nada.** Furioso, é a mesma pintura com o olho e a luz de dentro em outra cor, e ele solta mais
    pedaços. Ferido, é outra folha: a peça que faz dele quem é está quebrada.
  - **Ferido não sangra.** O estrago é na matéria dele: a pena que falta, a casca rachada, a lama, a luz que escapa. O vermelho
    perto da ferida vira sangue na leitura, mesmo quando a ideia era brasa ou ferrugem. O vermelho fica no olho e na boca.
  - **O que muda no ferido muda nas cinco poses.** A bolsa estourada da Gosmatriz só existia na pose parada, e andando ela enchia e
    esvaziava. A cor também: a pose que foge da cor da parada pisca a cada passo.
  - **O que se mexe por cima é código, no pixel da pintura** (`petChiefs.live`): a luz que pulsa, o raio entre duas pontas, a pena, a
    bolha. Ande em meia unidade, com `petChiefs.dot` e `petChiefs.ball`. O bloco de uma unidade fica com o dobro do tamanho.
  - **Só a Gosmatriz veste o elemento do lugar.** A cor dos outros é âncora. O elemento deles aparece na luz e no golpe.
  - **O acerto clareia, e não apaga.** O clarão vai a 45% por cima da pintura. Branco puro, num corpo deste tamanho, ofuscava a cena.
  - **Quem está atrás do corpo aparece em vulto** (`petGhost`), com a beira clara. O do seu bichinho é dourado.
  - **O baú é da matéria do dono** (seção 6, "Os baús"). Reconhece-se fechado, no pino do mapa.

  Os doze de relance:

  | Chefão | O que se lê primeiro | Furioso | Ferido | O que anda nele | Como cai e o que fica |
  |---|---|---|---|---|---|
  | **A Gosmatriz** (Praça) | a gota pesada e perolada, com as crias em duas bolsas nas costas e a pálpebra caída | os olhos vermelhos e a bolsa de baixo aberta e vazia | as duas bolsas abertas e a geleia escorrendo | ferida, a geleia que pinga | cede e vira a poça, com a pérola em cima |
  | **A Ave-trovão Gigante** (Pico) | a rapina azul de asas abertas, com o raio nas pontas das penas e na crista | o raio e o olho quase brancos | as penas que faltam nas duas asas | o raio que estala da crista à ponta da asa; ferida, a pena que cai | se desfaz em penas e deixa um monte delas, com uma azul e dourada em pé |
  | **O Dragão de Brasa** (Vulcão) | o quadrúpede de carvão vermelho, com os chifres pretos e o coração aceso no peito | a casca mais quente e o coração branco | as asas furadas, com a beira enrolada | a luz do coração, a fumaça da narina, as brasas | se desfaz em cinza e deixa as pedras, com os dois chifres e a chama |
  | **O Kraken** (Praia) | o polvo roxo na poça do próprio mar, com o olho dourado de pupila deitada e as cracas | o corpo vermelho-escuro | desbotado, cheio de costuras, com a pálpebra a meio | as bolhas da poça; ferido, a tinta do sifão | solta a nuvem de tinta, afunda dentro dela, e fica a ponta de um braço |
  | **O Golem Colossal** (Pedreira) | os blocos de pedra com o ombro enorme, as braçadeiras de ferro e a runa verde-água | a runa e os olhos laranja | a pedra rachada e o núcleo à vista no lugar da runa | a luz do núcleo; furioso, a poeira dos ombros | cede num monte de blocos, com uma braçadeira e o núcleo redondo |
  | **A Sombra Faminta** (Gruta) | a onda de escuro com um fio lilás no alto, os olhos de tamanhos diferentes e a mão no chão | os olhos vermelhos | os rasgos com luz lilás | os fiapos; ferida, a luz que foge pelos rasgos | se desfaz, e fica o véu roxo de beira lilás |
  | **O Ent Ancião** (Bosque) | o velho curvado, com a copa de corcunda e a bengala de galho | os olhos de âmbar aceso | a copa de outono, a bengala lascada e a seiva na casca | a folha que cai, verde ou amarela | cede, e fica o toco com musgo e o broto |
  | **O Mamute de gelo** (Geleira) | a corcova, as presas longas e as placas de gelo nas costas | o olho vermelho | as placas caídas, os cacos no pelo e a presa quebrada | o vapor da tromba e os flocos | cede no monte de neve, com os cacos e a presa em pé |
  | **O Escorpião-rei** (Dunas) | o rabo maior que o corpo, com a bolsa verde de veneno, e a coroa de ouro | os olhos vermelhos | as rachaduras verdes e o veneno pingando | a luz da bolsa; furioso, a gota do ferrão | afunda na areia, e ficam o ferrão em pé e a coroa meio enterrada |
  | **O Grifo da tempestade** (Cidadela) | o leão dourado de cabeça creme e asas índigo | o olho vermelho | a asa rasgada, o tufo caído e os cortes no pelo | na carga e na fúria, a faísca azul-clara de uma asa à outra; ferido, a pena | se desfaz, e fica a pluma índigo numa nuvenzinha |
  | **O Devorador do abismo** (Abismo) | a boca enorme, as placas azul-ardósia e a lanterna de âmbar na haste | o olho vermelho e a lanterna laranja | as rachaduras na casca e na mandíbula | a luz da lanterna: apaga quando ele some, e ninguém o acerta; cansado, só fraqueja, porque é a hora de bater | afunda, e fica a mandíbula de osso com a brasa pendurada |
  | **O Sapo-rei** (Pântano) | o sapo verde de papada rosa, com a coroa de folhas | os olhos e a papada vermelhos | as folhas secas e a lama no corpo todo | a lama que pinga da boca | afunda, e ficam a língua e a coroa de folhas na lama |

  O que a página desenha em volta deles, e continua valendo:

  | Chefão | Os efeitos |
  |---|---|
  | A Gosmatriz | a divisão: o grito, a bolsa que estoura e as crias voando em arco até onde nascem. Na luta solta, as bolsas têm três estados: cheias, enchendo (a grande primeiro) e abertas, escuras e vazias, que é a hora de bater (`sac`, seção 8). O nome leva o artigo dela (`petdefense.boss_the`), como o da Sombra e o da Ave-trovão |
  | A Ave-trovão | a arrancada deixa os rastros dela e o raio no caminho (`petAveDash`), e o raio do evento sai da crista (`petAveStrike`) |
  | O Dragão | o jato da boca (`petDragaoBreath`), a bola de fogo em arco (`petDragaoFireball`) e, na luta solta, o fogo triplo (seção 8). No evento ele olha para a esquerda (`PET_EVENT_DIR`), porque a tocha do Vulcão ficava na frente da cabeça |
  | O Kraken | a tinta em arco, do sifão (`petKrakenInk`): a primeira bola parte 0,3 s antes de pegar, e as outras, de 0,07 em 0,07 s. Quem a tinta grossa pega fica preso pelo braço dele enquanto ela dura: a poça no chão (`PET_INK_POOL`), o braço que dá a volta no tornozelo (`petKrakenArm`, `petKrakenBack`, `PET_GRAB`) e a cor do humor dele (`petKrakenMood`), na ordem da cena por `petKrakenGrab`. O empurrão da onda (`petWaveKick`, `petKrakenCoil`) saiu da regra em 08/12/2026 e só desenha se o `push` voltar |
  | O Golem | o chão que racha em ziguezague do punho até cada um, com a poeira e as pedrinhas (`petGolemStomp`) |
  | A Sombra | o sumir na própria poça (`petSombraSunk`), a mão que sobe do chão e leva quem caiu (`petSombraCome`, `petSombraComeAt`), a respiração que puxa os brilhos (`petSombraBreath`), o escuro na cena (`petSombraDark`) e a faixa nos olhos de quem ficou cego (`petSombraBlind`) |
  | O Ent | a bengala crava e a seiva de âmbar corre até cada monstrinho, que sara (`petEntRaiz`). Verde, ela sumia na grama. "Ent" é a palavra de Tolkien para as árvores que andam. O nome é âncora, e o desenho foge do ent dos filmes |
  | O Mamute | as pontas de gelo que estouram do chão, uma atrás da outra (`petMamuteShards`, `petMamuteGelo`). É outro pisão que o do Golem |
  | O Escorpião-rei | o veneno em arco, que espirra em mancha, e não em cruz, porque a cruz é a cura (`petEscorpiaoSpit`), e as bolhas de quem foi picado (`petEscorpiaoVenom`) |
  | O Grifo | a arrancada de vento (`petGrifoDash`) e as fitas de vento do evento, que viram redemoinho em volta do bichinho (`petGrifoGust`). O raio amarelo é da Ave-trovão; as faíscas dele são claras |
  | O Devorador | o sumir de lanterna apagada (`petDevoradorHide`), os dentes que sobem do chão em volta de quem caiu (`petDevoradorCome`) e a boca que fecha sobre a cena inteira (`petDevoradorJaws`, `petDevoradorDark`, `petDevoradorBreath`). A Sombra leva com a mão; ele fecha a boca. O dono, sobre esse poder: "era legal e bem único dele, não gosto da ideia de remover". A haste com a luz veio do pescador-abissal de verdade ([Smithsonian](https://ocean.si.edu/ocean-life/fish/meet-tiny-bacteria-give-anglerfishes-their-spooky-glow)); o âmbar é decisão de gosto |

- **O que ficou para trás nos chefões** (para ninguém refazer). Até 25/12/2026, cada um era um desenho em código de 56 × 40, feito
  entre 19 e 23/11/2026. A história de cada um está na lore dele. O que se aprendeu continua valendo:
  - **Nada que lembre o chefão de outro jogo.** O Rei Gosma copiava o rei das gosmas, o Dragão tinha a chama na ponta do rabo, a
    Sombra era a bola roxa de sorriso largo, e o Ent, a árvore de graveto com bolas na ponta. Todos saíram.
  - **Redesenhar não é trocar o bicho.** A Gosmatriz foi aprovada ("gostei bastante do trabalho vamos dar ele com ok"), com a
    ressalva de que o rei virou mãe. Foi daí que saiu a regra da identidade (seção 1).
  - **A cor do chefão não é a do chão.** O Escorpião dourado sumia na areia, o Mamute branco, na neve, e o Dragão laranja, na lava.
  - **Poucos dentes grandes.** Muitos dentes de um ou dois pixels viram um pente.

- **A Rainha das Doze, a mãe dos chefões** (a ideia é de 23/11/2026: "uma arte única, pra cada uma das formas dele", "tipo uma
  quimera com partes de vários chefões"; a pintura, de 26/12/2026). É a peça central do jogo e o desenho mais trabalhado dele. A lore
  está em `docs/bichinho-lore/chefoes/rainha-das-doze.md`, com a tabela "De onde sai cada parte do desenho". As regras dela:

  | O quê | Como |
  |---|---|
  | A silhueta | a serpente enrolada, com ela mesma em pé no meio, a roda de doze pontas atrás e três pescoços saindo da enroscada. O da frente é grande e vai para onde ela ataca. Tem uns 118 de largura e 102 de altura, em unidades |
  | Sem braços | o dono (26/12/2026): "Tô achando estranho esses braços musculosos na rainha, não fica melhor sem eles? Ela já tem monte de cabeça". Quem ataca é a cabeça da frente. A garra da relíquia fica na ponta da cauda, que desce no chão com quem pisa ou ferroa |
  | O pescoço vira a cabeça | a pele do filho desce da cabeça e se desfaz em manchas até a escama vinho dela. O dono: "tem detalhes no pescoço da cor da cabeça que faz ela não ficar tão deslocada no contexto, algo que vai adaptando a forma inicial a forma da cabeça". Nada de gola nem de aro de ouro, que faziam a cabeça parecer encaixada |
  | A cor | o vinho-escuro com a luz coral. Não é a cor de elemento nenhum nem a de nenhum filho. O peito é de nácar |
  | O que é dela | a escama de nácar no peito, a garra na cauda e o terceiro olho na coroa pequena: as três relíquias. A roda tem doze pontas, uma joia por filho |
  | As cabeças | doze, uma por filho: as três são os filhos daquela Reunião, na ordem em que caíram, e a cabeça diz qual é a resposta. Cada uma tem quatro pescoços pintados: calmo, no bote, de trás e caído |
  | As fases | a fase é a cabeça da frente. Atrás, a de quem já lutou pende de olho fechado, e a de quem espera fica em pé: a silhueta conta quantas faltam. O terceiro olho também conta: fechado na calma, aberto em ouro na fúria e a meio na ferida. A joia do filho da fase fica acesa na roda, e a que um pescoço cobre não brilha por cima dele |
  | O movimento | cada pescoço balança no seu tempo, em faixas, como uma naja. Preparando, a cabeça da frente recua; no bote, avança; cansada, afunda na enroscada |
  | A imunidade | a bolha do elemento em volta da cabeça da frente (`petQueenShield`, `petQueenShieldAt`), e o golpe desse elemento que bate nela (`petSealTink`) |
    | A saída | ela não morre: desce por uma cova de terra revirada (`petChiefs.sink`) e deixa o ninho, a pele que ela largou, com o ovo de nácar no meio |
  | O baú | escama vinho com as doze joias na beira |
  | Na luta solta | as regras estão na seção 8, "A Rainha das Doze na luta solta" |

- **A linguagem das formas por elemento** (**proposta**, a conferir com o dono antes de refazer o que existe): brasa com
  pontas e chamas (triângulos), maré redonda e em onda, folha orgânica e em folha, raio em ziguezague, sombra em fiapos
  e vazada, rocha em blocos e facetas. Já é assim nos enfeites (`_ornament`) e nos poderes (`petMagic`).

## 3. Personagens e expressões

- **O que o bichinho faz** são as 35 ações do `petmoves.js`, na tabela de [Bichinhos: da ideia ao jogo](pets-producao.md#as-ações). Uma ação
  nova é uma linha, e vale para os 63.
- **A emoção fica nos olhos, na boca e no corpo,** não no texto. Os olhos têm nove jeitos (`petfaces.js`): aberto, firme, bravo, triste, de
  sono, dormindo, feliz, de dor e zonzo. O olho corre um pixel no rosto para olhar alguém.
- **O olho é da página, e não da pintura.** Pintado, ele não pisca, não muda de cor e sai diferente em cada um. Os 63 têm a mesma
  construção, e é por ela que se reconhece, de longe, quem é de casa.

- **O balão** (`PET_GLYPHS`) diz o que ele quer ou sente em desenho (o coração, a nota, a gota, a veia, a comida), e a
  frase fica embaixo da cena.
- **Os personagens do mundo** (os barraqueiros da feira, a curandeira) seguem a mesma luz, o mesmo contorno e o mesmo
  tamanho de pixel dos bichinhos. A roupa e o cabelo se separam da pele pela cor.
- **Os Tampinhas, os robôs do Torneio dos Trios** (25/12/2026, `petrobo`; a lore em `docs/bichinho-lore/personagens/tampinhas.md`):
  quatro robôs de lata na grade nativa de 48×48, feitos em código, no formato dos personagens novos: o servidor manda o sprite, e a
  página não tem desenho só deles. O chassi é um só, e a build se lê pela silhueta da ferramenta: a tampa de panela, a luva na mola,
  a Estrela na antena e a sombrinha. O uniforme não muda de lado: quem diz o lado é o anel no chão.
- **O treinador do campo, o Professor Apito** (19/11/2026, `petCoach`, `PET_COACH`, `PET_FIGURES`; a lore em
  `docs/bichinho-lore/personagens/professor-apito.md`): de pé, uns 13×26 a partir do pé, no
  tamanho do bichinho adulto; o boné vermelho com a aba, o agasalho azul com a faixa branca na cintura, o apito amarelo
  no cordão e os tênis brancos (o boné e o agasalho são as duas cores dos lados da arena, onde ele lutou). No ataque, segura na frente o saco acolchoado de lona, com as costuras e o alvo
  vermelho, que pisca claro quando leva o golpe (o primeiro décimo de segundo); na defesa, joga as bolas de treino
  (`PET_SHOT_FX.bola`, em arco, com a costura girando; `PET_HIT_FX.bola`, a poeirinha). Apanhando, recua um pixel e
  aperta os olhos; jogando, vai um pixel para a frente; andando, uma perna sobe de cada vez. Quando ele vira, só vira o
  que tem lado (a aba, os olhos, o cabelo de trás, o braço da frente e o que segura): a luz continua de cima e da
  esquerda. Figura nova na reprise entra em `PET_FIGURES` (o desenho, o alto e a sombra).

## 4. Os lugares (o ambiente)

- **A ordem de pintar a cena** (`petDraw`): o chão (a pintura do lugar, `petScenery`, com a água e o que corre nela) → as coisas e os bichinhos, do fundo para a frente, pelo pé (y), cada bichinho com a luz dele no chão
  antes do desenho → o tempo (`PET_WEATHER_FX`) → o escuro (a noite, o lugar e o tempo que escurece, `PET_WEATHER_DARK`), com o furo
  da luz de cada bichinho (`petDark`) → a luz do que brilha (`petGlow`).
- **A luz de cada bichinho de noite sai do chão pintado** (25/12/2026). Somada num chão claro, ela vira uma mancha branca em anéis; num
  escuro, ela é o que o separa do fundo. A força vem do tom do chão medido na pintura, só onde os pés pisam (o pacote `chao` de
  `scripts/pacotes_pintados.py`, `petLampFloor`). Com a cor do desenho antigo, o Bosque e o Pântano ganhavam mais que o dobro do que pediam.
- **O esconde-esconde tem moita pintada** (25/12/2026): a verde, a com neve (o Pico, a Geleira e o Natal), a de fogo (o Vulcão, a Gruta e
  o Abismo) e a seca (as Dunas e a Pedreira). Ela brota do chão, ele some e a copa treme, ele espia por cima e pula para a frente dela. A
  moita cobre o bichinho inteiro: a que mostra um pedaço dele não esconde ninguém.
- **Cada lugar tem o seu:** a pintura, as peças com frente e fundo, os contatos, as rotas, as luzes (`docs/cenas/<lugar>/`) e a vida
  dele (`LIFE`, no `petscenery.js`: o pinguim, a lagartixa, a libélula, as pombas).
- **O jogo vem antes do enfeite:** o miolo e as rotas da defesa ficam livres, e o
  fundo fica atrás das pílulas do topo, que são escuras para continuar legíveis. O fundo dá profundidade sem roubar a
  leitura da frente: menos contraste e menos saturação atrás.
- **O que mexe tem os quadros prontos no atlas**, e o parado é copiado uma vez. O que é desenhado por código segue a mesma regra:
  pintado numa tela pequena (`petBlit`, `petMobs.look`) e depois só copiado. A cena roda a 8 quadros por segundo.
- **O sistema mora no mundo** (o dono, 18/11/2026: derivar numa incubadora do rancho, com a reação de quem está lá, e
  a barraca do ferreiro que cresce com o nível, porque hoje "só a Hud tem mais itens mas não reflete visualmente").
  Cada sistema novo do bichinho ganha um lugar e um objeto no mapa, e não só um painel:
  - **O objeto é o botão:** tocar nele abre o painel, como já fazem o baú do rancho e as barracas da feira. O painel
    continua como atalho e é o que o leitor de tela lê.
  - **A ação acontece na cena:** uma animação curta (de 2 a 4 segundos) com antecipação, impacto e dissipação. Com
    "reduzir movimento", aparece direto o resultado.
  - **Quem está lá reage:** o bichinho, os moradores e os vizinhos olham, chegam perto ou comemoram, numa pose de um ou
    dois quadros.
  - **O progresso muda o desenho:** cada nível ou marco acrescenta algo que se vê. Com 10 níveis, um degrau visível a
    cada dois ou três basta. As bancas da Feira têm os dez níveis pintados (`docs/cenas/bancas/`).
  - **Ele substitui um enfeite, não soma:** o objeto entra no lugar de uma coisa do cenário, e o caminho e a
    plataforma ficam livres.
- **O rancho, a casa** (20/11/2026; o dono: "Dá uma repaginada no rancho, olha item a item e o cenário"). A lore, o
  ponto inicial e as âncoras estão em `docs/bichinho-lore/lugares/rancho.md`: a clareira no fim de tarde, que é de alguém
  e tem de parecer usada e cuidada, com o meio livre para quem anda. Antes, os 23 itens eram figuras chapadas (a maioria
  sem o contorno de baixo, sem material e sem a sombra no chão), com tamanhos sem lógica (a bola de 9 px, o forno que
  parecia uma abóbora, o para-raios de 1 px), e a cabana, a casinha, o poço e a caixa de correio não tinham luz nem
  contorno seletivo; o chão era só grama, com pontinhos pretos (as pedrinhas escuras do chão) e sem lugar para onde ir.
  Desde 25/12/2026 o lugar é pintado (a cabana, o poço, a horta e o laguinho são peças da pintura; a casinha saiu dela em 01/01/2027 e virou item). As regras abaixo valem
  para os itens que a pessoa põe, que continuam desenhados em código:
  - **Os materiais são rampas de cinco tons** (`PET_RC`: madeira, tábua clara, palha, pano, barro, pedra, ferro, folha,
    telha, água, ouro, roxo, terra, fogo, verde-água, nuvem e azinhavre), do contorno ao claro, com a sombra puxando
    para o roxo e a luz para o quente. Todo item e toda coisa fixa do rancho usam elas, e a cor de um item vem do
    material dele (a cama é palha, a rede é lona, o forno é barro, o balanço é madeira), nunca de uma cor solta.
  - **As quatro ferramentas** (`petRcBox`, `petRcShade`, `petRcLine`, `petRcGlow`): a caixa em três quartos (o contorno
    escuro embaixo e à direita, o do lado da luz num tom mais claro, a quina acesa, o tampo claro), a sombra de contato (o
    disco escuro e translúcido, que cai um pouco para a direita), a linha em degraus limpos e a luz que o item solta no
    chão (a elipse translúcida em duas camadas, de borda seca). Para o volume redondo, a de sempre (`petBlob`).
  - **O tamanho vai com a raridade** (a tabela das medidas): o comum é a coisa de roça (a cama, o cocho, a bola, o forninho,
    de 12 a 16 px), e o lendário é o monumento (a fonte da juventude e o observatório, até 27). A tela do painel passou de
    28 para 32, e mostrada em 64 px (2 vezes, inteiro; a de 56 px era 1,75 vez e dava pixels de tamanhos diferentes).
  - **Cada item tem uma silhueta que se lê em preto e um traço de ação** (o fogo que dança em três línguas, a água
    que cai da fonte em arco, o balanço que vai e vem, o peixe que nada, a nota que sobe da caixa de música, a gota de
    ouro que pulsa na fonte da juventude, o raio que cai no para-raios). Quem mexe tem de 2 a 4 quadros e para com
    "reduzir movimento" (o `t` nulo é o quadro parado).
  - **A horta do chão não repete o item Horta:** a do chão é o canteiro de abóboras, repolhos e alfaces (as formas
    redondas, laranja e verde-clara), e o item é a caixa elevada, com o tomate no tutor e o girassol (as formas altas).
  - **A conferência:** a vitrine do rancho (`--parte rancho`) e a cena com os seis lugares cheios (parada e em quadros),
    a caixa de cada item (nenhum passa de ±15 de largura e 31 de altura, medida em 12 quadros) e a aba no celular. Os
    itens se medem pelo que o painel mostra: o bichinho olha a lista no celular, e é lá que o item tem de se ler.
  - **A v3, a esculpida** (20/11/2026; o dono: "ainda continua com aspecto muito geométrico"): nada de retângulo nem
    elipse chapada. O escultor (`petRcSculptor`) junta volumes (a bola de borda ondulada, o tubo, a caixa de quina gasta, as
    folhas em cachos) num mapa de peça e de luz, e a luz de cada pixel vem da inclinação dele (de cima, da esquerda e de
    frente). O material dá a textura (o veio, o fio da palha, o tijolo, a pedra), o contorno é seletivo e as rampas têm 6
    tons. O parado é esculpido uma vez (`petRcSprite`, em cache) e o que mexe vai por cima.
  - **A pintura** (28/12/2026): os 22 itens, o baú e a chocadeira saíram do escultor e viraram pintura, na grade do lugar e com a sombra
    roxa dele. O tamanho pela raridade, a silhueta e o traço de ação acima continuam valendo. O que se mexe está em `LIVE`, no `petranch.js`,
    e sai da própria pintura.
- **A Feira que cresce** (18/11/2026, o dono: "fazer uma versão mais elaborada da loja da feira pra cada lvl, pra ela
  ir evoluindo visualmente conforme sobe lvl"). Na pintura nova do lugar isso se perdeu, e ele cobrou (25/12/2026): "na feira cada
  lvl dos feirante tinha um visual diferente, menos lvl mais simples, mais lvl mais composto, e tinha animação de construção quando
  estava mudando de lvl, precisa retomar". São 40 desenhos, dez por feirante (`petstalls.js`, a fonte em `docs/cenas/bancas/`). A lore
  da Mestra Agulha, do ateliê, está em `docs/bichinho-lore/personagens/mestra-agulha.md`. As regras:
  - **Um degrau que se vê a cada nível, e o que o nível abre aparece na banca.** O corpo sobe igual para os quatro: o balcão de quatro
    paus e um toldo (1), o fundo de tábuas (2), o toldo maior (3), as prateleiras (4), a placa nova (5), os postes grossos com as
    lanternas (6), os postes pintados e a segunda prateleira (7), o tapete e os vasos (8), o telhado de telhas com a luz por dentro (9) e
    o ouro na cumeeira, nas pontas e na placa (10).
    | Banca | O que aparece |
    |---|---|
    | quitanda | as maçãs (2), as laranjas do outro lado (3), os repolhos em cima do caixote (4), a vitrine de vidro (5), os tomates (6), o bolo com a vela (8), a abóbora (9) e o corno da fartura (10) |
    | boticário | o vaso de ervas (2), o remédio da cruz (3), o frasco do tônico com a bolha que sobe (5), a tigela de açaí (6), o alambique de cobre que solta vapor (7) e a rede de folhas secando (10) |
    | ateliê | o cesto de lã (2), o baú (3), os novelos de cor (4), a cartola na redoma (5), o manequim (6), o espelho com o brilho que passa (7), o manequim de chapéu (8), o pó de estrela do rastro (9) e os baús de ouro (10) |
    | ferreiro | o escudo (2), a fornalha com a chaminé que solta fumaça (3), os dois fogos no balcão (4), os elmos e a espada na parede (5), o fole (6), a pedra de proteção na almofada (7), o baú da aposta e o cristal no telhado (8) e os elmos de ouro (10) |
  - **A banca é uma peça do lugar.** Ela entra na fila de profundidade pelo pé, quem atende fica atrás do balcão (pisca e respira) e
    quem passa na frente cobre. O chão embaixo da maior banca já é barrado, para nada mudar quando ela sobe.
  - **A obra** (`petStalls.build`, 30 quadros a 8 por segundo): o andaime sobe (0–5), as marteladas levantam a banca nova de baixo para
    cima (6–17), o brilho corre por ela enquanto o andaime desce e quem atende acena (18–22), e a festa fecha com os confetes na cor da
    banca (23–29). Passa no alto do diálogo logo depois de investir e na cena quando o diálogo fecha. Quem está na Feira vira para a
    banca e comemora junto (`petStallLook`). Com "reduzir movimento", a banca nova aparece direto.
  - **De noite** as lanternas, a fornalha e o vão das bancas de nível 9 e 10 acendem (as luzes por nível estão na receita). **No
    Natal** a neve assenta só no alto: debaixo do toldo é seco.
  - **O nome fica embaixo do balcão**, numa pílula, e o toque cobre a banca inteira em 320 px.
  - **O que não deu certo:** pintar a praça inteira uma vez por nível mudava as casas de lugar. Montar cada banca com peças soltas
    ficava com cara de colagem, então a montagem virou a planta e a pintura passou por cima dos dez níveis de uma vez, numa folha só. A
    primeira leva tirou coisas do lugar, e as melhores células de cada semente foram juntadas nível por nível. O corno da fartura liso, com
    a boca escondida atrás do poste, lia como um ganso de ouro: a ponta passou a enrolar e a boca ganhou as frutas.
- **O mapa** (12/11/2026, o dono: "os lugares precisam ser um mapa"; repintado em 25/12/2026, "precisa da uma geral no mapa do
  jogo"). O vale e a fronteira são duas pinturas de 324 × 288 na mão dos lugares (`petmap.js`, a fonte em `docs/cenas/mapas/`):
  - **Cada lugar tem um marco que se reconhece sem ler o nome**, e o marco é o da cena dele: o carvalho do Bosque, a cabana do Pico, os
    toldos da Feira nas cores das quatro bancas, as costelas do Abismo. O rio, as estradas e a costa ligam um lugar ao outro.
  - **O chão de cada lugar é um ponto** (`PET_MAP`, `PET_MAP2`): quem está lá fica de pé nele, e a placa com o nome vem logo embaixo.
    Os pontos ficam a mais de uma placa de distância um do outro, também em 320 px.
  - **O que se mexe:** a água, a lava, o portal, a fumaça, as aves, o peixe que salta, as estrelas e o raio na cidadela. O tempo de cada
    lugar é um desenho miúdo com contorno, que se lê em cima de qualquer chão. A névoa cobre só o lugar que ainda não abriu e deixa ver o
    vulto dele.
  - **O que não deu certo:** a pintura do mapa pedida só com texto trocava os lugares de posição. A planta saiu do mapa de antes, com
    cada marco recortado do lugar pintado, e a pintura passou por cima. Na borda de baixo, a placa sobe para não sair do quadro.
- **Cada um tem o seu lugar na areia** (29/12/2026; o dono: "na batalha real fica todo mundo embolado"). A luta da Arena em pé passou de 128 × 56 para
  152 × 66 unidades da cena (`petArenaRingAt`). A regra é a mesma, só posta mais aberta na tela. Em nove ciclos de verdade, com três a cinco lutando, o
  corpo escondido por outro caiu de 8,5% para 5,2%, e o tempo com um terço dele tapado, de 8,3% para 4,2%.
  - A largura e o fundo cresceram juntos. Só com a largura, o alcance no chão mudaria de forma.
  - A luta chega até 18 unidades da beira, como na cena baixa. Nos 188 inteiros, quem luta no canto teria metade do corpo fora da tela.
- **O herói se lê em todo lugar** (18/11/2026; a conferência achou que o bichinho sumia no escuro e atrás das coisas).
  O seu é o ponto da cena que o olho acha primeiro, em todo lugar, de dia e de noite, sem mudar a cara do lugar:
  - **A luz dele no escuro:** cada bichinho leva uma luz quente (`petLamp`): o chão em volta dele clareia, atrás dele,
    em três degraus de elipse (`PET_LAMP`), e o escuro da cena tem um furo nos mesmos degraus em volta dele
    (`PET_LAMP_HOLE`, `petDark`), para o escuro não cobrir o desenho dele. A luz é cheia de noite; de dia, ela cresce
    com o escuro do lugar (`PET_LAMP_DAY`: a Gruta e o Abismo têm luz, o Rancho não) e com o tempo que escurece (a
    tempestade). No chão claro (a neve, a areia) ele já se destaca, e a luz somada vira mancha: ela cai até um terço
    (`petLampFloor`, pela claridade do chão). O dos outros leva a luz menor.
  - **O que passa na frente fica translúcido:** a coisa do cenário (ou a moldura da frente) que cobre mais de 12% do
    seu fica com 45% de opacidade, inteira, enquanto cobre (`petCovers`, `PET_SEE_THROUGH`, `PET_SEE_ALPHA`). Inteira e
    de uma vez, nunca um recorte nem um degradê em volta dele. Só o seu ganha isso.
  - **O que não se fez, e por quê:** a luz de recorte (o contorno claro no escuro) foi testada e saiu: ela clareia o
    contorno justo onde a luz dele clareou o chão, e os dois se confundem. Escurecer ou tirar a saturação do chão
    mudaria a cara dos lugares, e a medida mostrou que de dia, nos lugares claros, ele já se lê bem.
  - **O padrão** (medido por `scripts/bichinho_leitura.py`, seção 9, sem a borda do pé, que assenta na sombra de
    contato): em todo lugar e com todo elemento, a borda que se funde com o fundo fica em até 10% de dia e 12% de noite
    (a média dos 16 pontos do chão, com o tempo de cada lugar), e nenhum ponto deixa mais de um quarto dele coberto. O
    que sobra no pior caso (o de Rocha no Abismo, de noite) é a ponta da orelha de 1 pixel, sem corpo atrás. Lugar novo,
    chão novo, tempo novo ou mudança no escuro passa por essa medida. A luz fica a 15 px do alto do quadro dele
    (`PET_LAMP_Y`): pôr no meio do corpo pela altura de cada um saiu pior com o golem e o filhote.

- **As salas da expedição** (20/11/2026; o dono: "quando clicar na área do mapa que o morador foi fazer expedição muda a
  tela do jogo e mostra o monstrinho na expedição; [...] trabalhar bem nos detalhes, não podemos cair a qualidade"; a lore
  da Trilha da mata, das Ruínas antigas e da Ilha distante em `docs/bichinho-lore/lugares/`). A viagem é uma fila de
  salas, uma a cada meia hora (a regra, `pet.trip_plan`), e cada sala é uma tela parada, como no Pitfall: ele entra pela
  esquerda, atravessa a peça da sala e sai pela direita, e a tela corta seco para a próxima. Do Pitfall vem só a
  estrutura (as salas que viram de tela, uma peça por sala); a câmera continua a das cenas, em três quartos, e nada do
  emblema dele entra (jacaré, poço de piche, escorpião, barra de ouro). Desde 25/12/2026 as 29 salas são pinturas na mão dos
  lugares (`docs/cenas/expedicao/`, desenhadas por `petRooms`), com as mesmas travessias. As regras:
  | O quê | Como |
  |---|---|
  | A composição | o fundo do destino nas 45 linhas de cima, a trilha de lado a lado entre as linhas 66 e 79, a peça da sala no meio e, nos cantos de baixo, a folhagem que emoldura. O resto do chão é calmo |
  | O enquadramento | a pintura tem 240 unidades de largura e a cena mostra de 127 a 240. A variante (0 a 2) desloca a janela, e a peça fica inteira nas três |
  | O que atravessa e o que fica atrás | os obstáculos atravessam a trilha (o tronco, o riacho, a grota, a ponte, a coluna caída, a poça da maré, os caranguejos) e o resto fica atrás dela, de frente para a câmera (a placa, o portal, a cripta, o guardião, a fogueira). Um portal atravessado numa trilha de lado a lado, em três quartos, se vê de perfil e vira um risco: por isso ele fica atrás, e ele para na frente dele |
  | A profundidade | o que passa na frente dele vem recortado da pintura, com a linha do pé (`front`). O que o cobre mais de 12% fica translúcido, como nas cenas (`petMaskCovers`), menos o que esconde de propósito (o tronco oco, `oco`) |
  | Uma mata, uma ruína, uma ilha | as salas de um destino passam uma atrás da outra, em corte seco: a luz, o chão e a trilha têm de ser os mesmos. Na Trilha, a faixa de terra é uma só, repetida nas oito salas. Nas Ruínas, a calçada de lajes lilás e o fim de tarde. Na Ilha, a areia clara e a hora que anda, da manhã na praia ao pôr do sol da fogueira |
  | A pedra das ruínas | creme e lilás gastos, a mesma do fundo, e a carta entalhada como a marca delas: em cima do portal, na porta da cripta e no escudo do guardião. O lendário que passa pelo portal faz a carta da verga brilhar (a lore) |
  | O barco | o barquinho de vela listrada da Praia. Atrás dele, o mastro, a vela e o fundo do casco; na frente, o costado, que cobre os pés. Ele balança com o mar (1 px; nas ondas grandes, 3) e, na noite, leva a lanterna acesa. A ilha no horizonte cresce a cada sala do mar |
  | A noite | as salas escurecem de noite como as cenas, com a luz dele no chão e o furo no escuro (`petLamp`, `petDark`). Os cogumelos, as tochas, o fogo e o cristal acendem (`lights`). A noite no mar é sempre noite |
  | O que se mexe | a água em fileiras de dois pixels, cada uma com o seu desvio (mais perto de quem olha, mais largo), a folhagem da frente com o pé parado, o fogo, o riacho e o cristal em quadros. O resto é a pintura parada. O cipó, as abelhas, os caranguejos e as gaivotas são código, por cima |
  | Coisas para fazer | quem espera na sala visita o que está pintado perto da trilha (`things`: beber no riacho, cheirar o cogumelo, encostar no tronco). A coisa tem de ficar ao alcance do pé dele |
  As salas de cada destino (os tipos são do servidor, `pet.TRIP_ROOMS`; o desenho é `PET_TRIP_ROOMS`):
  | Destino | As salas, e o que ele faz em cada uma |
  |---|---|
  | Trilha da mata | a placa da entrada, com a cerca e a porteira aberta (ele lê); o tronco do temporal, na diagonal, com a raiz arrancada (pula); o riacho com as pedras de pisar (pula de pedra em pedra); a grota, com a árvore torta e o cipó (atravessa balançando, a única sala com cipó); a amoreira (passa embaixo); a toca na raiz grande, que faz o arco por cima do caminho; a clareira, com o círculo de sol e os raios; o tronco oco, com a colmeia (entra de um lado e sai do outro) |
  | Ruínas antigas | a escada da encosta (o platô em cima, com o muro de arrimo e a escada de lado; ele sobe degrau por degrau, e a sala de cima fica 12 px mais alta); a ponte de corda sobre a fenda; a calçada das colunas (as da frente na frente dele); a coluna caída em tambores (sobe e desce); o portal com a carta; a cripta no monte, com a porta e a carta em cima; o pátio da figueira, com o muro e as raízes; o guardião de pedra, de capuz, com a carta-escudo |
  | Ilha distante | o píer da Praia (anda no píer e entra no barco); o mar aberto (as gaivotas; nas variantes, os peixes ou o tronco boiando); as ondas grandes; o rochedo das gaivotas; a noite no mar (dorme no barco); a chegada (pula do barco na areia); o coqueiral (o coqueiro da frente deita por cima do caminho); as pedras dos caranguejos; a gruta da maré, com a poça; a fogueira; a praia de conchas, com a vieira grande; o cristal na pedra; o ninho com o ovo |
  - **O acontecimento usa a sala dele e as poses que existem:** o guloso come (a amora, o figo, o coco na boca, mordido a cada passo), o curioso entra na toca, na cripta ou na gruta (some e volta com o "!"), o dorminhoco dorme (no tronco oco, encostado na coluna, do lado da fogueira), o carinhoso faz amizade com o bichinho selvagem do lugar (o Vagalume e a Mariposa do Bosque, a Tartaruga da Praia, os mesmos desenhos da defesa), o valente encara o guardião (os olhos acendem e nada acontece) ou enfrenta o monstrinho do lugar (o Ouriço do Bosque, o Caranguejo da Praia, com o golpe e o acerto do elemento dele, `PET_SHOT_FX`, `PET_HIT_FX`), o disciplinado treina golpes e o sensível sua e dá meia-volta na grota, no guardião ou nos caranguejos, e fica longe deles (`fear`).
  - **A luta com o guardião** (23/11/2026, a sugestão #7 da caixa; a lore nas seções "O guardião" de
    `docs/bichinho-lore/lugares/ruinas-antigas.md` e `ilha-distante.md`). As salas da luta (`guard: true`) repetem a sala
    do guardião, e o que muda de uma para a outra é o quanto ele cedeu: na sala `j` de `m`, de `j/(m+1)` para
    `(j+1)/(m+1)` (`petTripGuardOf`), e na última, se passou, de uma vez. A conta com `m+1` deixa sempre um pedaço para o
    fim: quem passa vê a carta deitar (ou o caranguejo sumir) num golpe só, e quem não passa para a um passo disso.
    | O quê | Como |
    |---|---|
    | O golpe | três por sala (`petTripFight`), cada um em 9 quadros: a preparação (ele recua 1 px e olha), o golpe (a pose `attack`, 1 px para a frente) com o tranco de 1 px no guardião e o acerto do elemento dele (`PET_HIT_FX`) com as lascas, e a volta. Ninguém se machuca: o guardião não revida |
    | As Ruínas | o guardião não se mexe. A carta-escudo é uma peça solta da pintura (`carta`) e baixa até 10 px, com o nicho escuro aparecendo por cima. Passou: a carta deita na frente do pedestal (`carta-deitada`), com a poeira dos dois lados, e ele comemora (a estrela) e segue. O valente encara antes de bater (os olhos acendem, a veia) |
    | A Ilha | o Caranguejo das pedras (`petTripBigCrab`, 34×21): o casco do caranguejo da Praia em grande, com as cracas (é o das pedras), os olhos no talo virados para quem chega e a pinça grande erguida do lado do rosto (`PET_TRIP_CLAW`, 10×10, fechada e aberta: a cunha entre os dedos é o que faz ler pinça, e não um dedo apontando). Ele fica no meio do caminho e recua 20 px nas salas da luta; aberta antes do empurrão, fechada no golpe. Passou: anda de lado até a toca, no pé da pedra grande, e some nela; os caranguejos pequenos ficam na beira do caminho |
    | Quem não passa | na sala da luta que não é a última, ele fica na frente, suando, e não sai pela direita (a próxima sala é o guardião de novo); na sala de agora, continua batendo em ciclo (18 quadros). Na última sem passar, para na frente, parado, com a pose triste de vez em quando |
    | Quem passa rápido | a mesma sala com a carta caindo (ou o caranguejo indo para a toca) logo na primeira sala da luta, e a estrela: é o que a pessoa compara para escolher quem mandar |
    | O achado na sala da luta | fica antes do guardião (ele pega na ida), como o do sensível |
    | Reduzir movimento | sem reprise; na sala de agora, ele de pé na frente do guardião, com a carta (ou o caranguejo) onde a luta parou |
    O que não deu certo (os rascunhos de 23/11/2026): a pinça como um oval com dois dedos retos para a frente virou um
    dedo apontando (ficou a pinça erguida com a cunha); os olhos colados, com o contorno de cada um encostando no outro,
    viraram um óculos escuro (ficou um vão de 2 px entre eles); o caranguejo sumindo com a transparência em cada parte
    mostrava as pernas por dentro do casco (ele é pintado inteiro à parte e copiado translúcido); a carta deitada como uma
    laje lisa virou um degrau do pedestal (ficou a carta encurtada, com a janela e a caixa do texto).
  - **O que ele acha fica no caminho** (`petTripFindKey`: a cápsula fechada, o chapéu de explorador, as pegadas, o cristal de memória, o ovo selvagem e, nas Ruínas, o pó de forja: o montinho de limalha com as faíscas em cima, como o ícone `po`; no desenho pequeno, como as comidas): no chão, com o brilho, até ele pegar; ele olha, comemora, a coisa sobe por cima da cabeça e voa até a trouxinha. O cristal e o ovo são a peça da sala deles: o cristal na pedra, o ovo no ninho. O ovo selvagem é creme com as pintas, sem a cor das cartas (ele nasce livre); o servidor não manda o desenho do `petart.egg` dele.
  - **O que não deu certo na pintura** (25/12/2026): a trilha pedida em cada sala saía com linhas de régua e capim repetido (a faixa do
    riacho virou a de todas). A ponte pintada numa fenda reta lia como um poço (a fenda ficou estreita atrás e larga na frente, com uma
    parede acesa e a outra na sombra). A figueira nasceu com as raízes soltas do muro (o tronco e o muro foram pintados juntos). Duas
    gaivotas pousadas de frente viraram olhos na pedra (ficaram de perfil, cada uma para um lado). O mastro recortado com a borda da
    vela ficava tracejado (uma linha só, repetida). A máscara da água pela cor pegava as palmeiras e os postes do píer (cada sala tem o
    polígono dela).

- **O que o dono pediu nas versões de antes e vale em todo lugar** (a Praça de 30/11 a 03/12/2026 e os lugares em pé de 04 a
  07/12/2026; os desenhos delas estão no histórico do git):
  - "Precisa ter elementos de fundo e elementos da frente pro bichinho passar ao fundo, mais pra frente ele deve interagir com esses
    elementos, então eles precisam de fato ser algo separado do fundo." São as peças com pé e os contatos de hoje.
  - "A árvore pode ser em blocos e cada um movimenta de forma adequada, precisa fazer um a um" e "quero as árvore mexendo, cada uma com
    seu padrão de movimento, quero matinhos mexendo quando personagem passa por ele. Quero menos estático o mapa." Cada cacho tem o
    balanço dele, o tronco e a pedra ficam firmes, e a flor dobra quando alguém passa (`petPracaPush`).
  - "Na parte inferior esquerda tem uma pedra balançando com vento": a peça que mexe é só a planta ou o pano. O muro, a pedra e a grama
    que vieram no recorte ficam parados.
  - "Muito ruído na imagem": nada de pixel solto no chão. A folha, a flor e a pedrinha são poucas, juntas e com forma.
  - "Tinha borda verde na lateral": a moldura não vira uma faixa. As copas cortadas pela beira ficam nos cantos, e a beira do meio é livre.
  - "Precisa posicionar um ponto de luz em um canto (quando dia) e fazer a sombra de acordo": o sol vem de cima e da esquerda, e a
    sombra de cada coisa tem a forma dela.
  - "Essas partes claras do chão pareciam menos borrões e mais gramas com falhas": a mancha do chão tem a beira recortada, nunca
    borrada.
- **O que se aprendeu com elas:**
  - Uma copa em fatias parece uma onda. Ela mexe em cachos inteiros, em pixel inteiro, com a divisa nas frestas escuras.
  - Embaixo do cacho que anda, o vão tem de mostrar a copa, nunca o chão.
  - A peça que cobre o seu fica translúcida inteira e de uma vez: um cacho não aparece através do outro.
  - A cena em pé precisa de densidade própria: o tempo (a chuva, a neve, a névoa) e a vida se multiplicam pela altura.
  - A luz do chão é a do lugar: a do sol é creme na pedra e amarela na grama, a da gruta é a dos cristais e a do vulcão é a da lava.
  - Nada fixo no alto à direita, onde fica o caixote da defesa.
- **A mancha espera a pintura** (25/12/2026). A pintura demora um instante para chegar. Até lá, ou se ela faltar, o lugar é uma mancha
  com as cores dela (`petScenery.stain`, o pacote `manchas` de `scripts/pacotes_pintados.py`), sem peça nenhuma. Antes aparecia o
  desenho antigo, que piscava a cada lugar novo.
- **Sem bichinho, a cena é um corte da pintura do rancho** (25/12/2026): a casa, o poço e o ovo no terreiro (`PET_NEST`), na altura baixa,
  para o nome e o "Chocar o ovo" continuarem à vista. Quem perdeu um bichinho vê a lápide ao lado do ovo, com a patinha gravada.

- **O relicário do Primeiro Ovo (03/12/2026)**, no fim do caminho de toda defesa, no lugar do pilar cinza de cristal com
  os tracinhos vermelhos. O dono: "O totem com a vida restante da defesa tá feio, vamos colocar ele no contexto, pensei em
  algo que a rainha das doze está tentando obter enviando leva de monstros e chefe... algo valioso e a identidade visual
  mais próximo das novas cenas (praça)". Entre três rascunhos (o pilar, o cálice e o nicho de pedra), ele escolheu o pilar:
  "o pilar de pedra ficou melhor, gostei das opções de ir rachando... pode usar ele em tudo, aos poucos vamos fazer
  redesign nas outras cenas". A lore está em `docs/bichinho-lore/itens/primeiro-ovo.md`.
  - **O desenho** (`petRelic`, `petRelicCv`, `PET_RELIC`): uma pintura desde 28/12/2026, a peça `relicario` de
    `docs/cenas/itens`, igual em todo lugar. O pilar de pedra azulada com musgo, os dois degraus, o berço de ouro e o Ovo de
    nácar com a luz coral da Rainha. A pedra de areia, a de antes, foi testada e sumia no piso da Praça e no chão do Vulcão.
  - **A vida:** a janela de ouro do pilar é cheia de luz coral, e a luz desce com as vidas (oito linhas; uma vida que resta sempre
    acende uma). A casca racha em 2/3 e em 1/3, e na segunda a luz vaza pela rachadura. O halo encolhe e esmaece com a vida. A
    mordida (o monstrinho que chega, a do Forte) pisca o Ovo e a janela claros e dobra o halo.
  - **O desempenho:** o desenho parado sai de uma tela pequena por estado (a janela, a rachadura, a mordida) e é copiado;
    só o halo (que respira) e as três faíscas (que piscam uma de cada vez) andam. Com "reduzir movimento", o halo fica parado e as
    faíscas, acesas.
  - Na beira da cena (o Vulcão), o pilar entra inteiro: o meio fica a 8 da borda.
  - **No meio da sobrevivência (11/12/2026).** Com a defesa ao vivo (09/12), todo lugar menos o Forte virou
    sobrevivência, e a cena dela não pintava o relicário: o Ovo tinha sumido. O dono: "perdemos a casca do ovo, ela
    deveria ficar no centro onde os monstrinhos estão tentando chegar". Ele voltou no `road.center` (o mesmo ponto do
    Forte: o meio da plataforma nas cenas de pixel e a rosa dos ventos no pátio da Praça), e o time luta em volta dele.
    A regra não mudou (passa quem chega ao fim com alguém de pé), então o Ovo conta o time: as "vidas" são os de pé
    sobre os acordados, a casca racha com as quedas e pisca a cada uma. A linha da cena diz o critério: "N de M de pé ·
    segure X s", e no fim "Passou do nível N, com X de pé no fim!" ou "Não segurou o nível N: o time todo caiu".
  - **O tamanho:** o dono achou pequeno ("Olhando na sena achei um pouco pequeno, faz umas versões 20 e 40% maior") e
    escolheu o 140% (03/12/2026). São 32 unidades de altura, e a pintura tem exatamente os 64 pixels delas: nada estica.

### Corrupção da Grande Ruptura

Os lugares mantêm os marcos do cenário. A corrupção cresce com veios no chão, cor na atmosfera e partículas.
A fenda, o número e o estado de purificação têm a mesma leitura no mapa, na ficha e no visor. O último mapa
recebe tratamento mais intenso e conserva a silhueta do chefão local na versão corrompida.

## 5. Pixel art (a técnica)

- **Grupos, não pixels soltos:** cor em cachos (*clusters*). Pixel sozinho só onde é de propósito (o brilho do olho,
  a faísca).
- **Linhas limpas:** as curvas em degraus que crescem ou diminuem (1-1-2-3, e não 2-1-3-1). Nada de serrilhado nem de
  pixels dobrados no canto da linha (*doubles*).
- **Volume pela luz, não pela borda:** nada de sombra que vai da borda escura para o meio claro sem olhar de onde vem a
  luz (o *pillow shading*). O volume certo tem, na ordem: o contorno, a sombra com o miolo mais fundo, o meio-tom na virada, a
  luz, a luz rebatida embaixo e o brilho.
- **Sem faixas paralelas** (*banding*): duas fileiras de tons que seguem a mesma borda chamam o olho para a borda. Corte
  em cachos, mude a largura ou deixe a virada da sombra no lugar natural dela.
- **O chefão se pinta, e não se programa** (26/12/2026). Até ali ele era esculpido por código, com bolas, tubos e polígonos. O volume
  saía certo, mas o rosto e a matéria (a casca, o pelo, a pedra lavrada) não chegavam no nível dos lugares pintados. O código
  continua mandando no que se mexe e no guia: a forma e a contagem (doze pontas, três pescoços) saem de um esboço nosso, em cor
  chapada, que a pintura termina ([Chefões: da ideia ao jogo](chefoes-producao.md)).
- **O efeito por código anda no pixel da pintura:** meia unidade da cena (`petChiefs.dot`, `petChiefs.ball`). O bloco de uma unidade
  inteira, em cima da pintura, fica com o dobro do tamanho e destoa.
- **Pontilhado (*dithering*) com parcimônia:** só como textura (a pedra, a areia), nunca para
  fingir um degradê inteiro.
- **Antisserrilhado à mão e pouco:** um tom intermediário no degrau da curva, só onde a linha é longa. No contorno de
  fora, nada (a cena tem fundos de toda cor).
- **Contraste guardado para o que importa:** o bichinho e o inimigo têm mais contraste que o chão. O brilho é pouco: no
  brilhante, dois ou três pixels; no metal, uma rampa mais longa.

## 6. Animação

- **O relógio:** a cena anda a 8 quadros por segundo (`PET.tick`). Cada ação do bichinho tem de 4 a 14 quadros, com a duração dela (`n` e `ms`, no
  `petmoves.js`), e o jeito de cada um muda o ritmo (`habits.rhythm`).
- **O tempo vale mais que a quantidade de quadros:** segure o quadro-chave e passe rápido pelos de passagem. Cortar os
  quadros pela metade e dobrar o tempo de cada um costuma ficar melhor que o contrário.
- **Os princípios que valem em 24×24:** a antecipação (ele junta a força antes do poder, `petCharge`), o comprimir e
  esticar (a gosma, o pulo), o arco no golpe que voa (`PET_SHOT_FX`), o exagero no crítico e o tremor curto no impacto.
- **O ciclo de cada ação do bichinho** (28/12/2026): andar tem oito quadros, com a sola metade do tempo no chão. O golpe tem dez: recua em dois,
  salta em um, bate no quinto e volta em cinco. O quadro da batida (`hit`) cai no segundo do dano. O machucado tem o clarão branco num quadro
  e o recuo.
- **O corpo inteiro participa.** A cabeça chega um pouco depois do tronco, a orelha e a cauda depois dela, e as pontas do laço por último. Sem esse
  atraso, o corpo parece um boneco de papelão.
- **O pé que pisa não escorrega.** A pata no chão anda para trás na mesma medida em que o corpo vai para a frente (`stride`).
- **Quem cai, deita.** O corpo encosta no chão, a cauda se estende para o lado dos pés, a antena e o braço pousam, e a sombra fica embaixo do
  corpo. O quadrúpede e o sapo desabam de barriga. O inseto fica de costas. A bola rola de lado.
- **Parado, ele não fica parado.** De tempos em tempos ele olha em volta, fareja, coça, sacode, boceja ou se espreguiça, cada um no momento
  dele. Dois bichinhos nunca fazem isso juntos.
- **Dois juntos se encostam.** A distância de cada encontro sai da largura dos dois corpos (`petMeet`). Um número fixo deixava dois golems um
  dentro do outro e dois insetos longe demais.
- **O cuidado encosta nele.** A mão faz carinho em cima dos olhos, a pena faz cócega na barriga, a corda sai da boca, a bola volta na cabeçada, e os
  braços do abraço passam por trás e fecham na frente. São pinturas (`petCares`), e o lugar vem do esqueleto (`petRig.point`).
- **Cada cuidado tem a cena dele** (`PET_FX`, com a duração em `PET_FX_LEN`, em quadros), e no fim o balão diz o que ele
  achou. A cena não contradiz a frase: o resultado vem do servidor (`fx`).
- **Quem está no mesmo lugar vê a mesma cena** (11/12/2026, o dono: "a ideia é todos verem o mais próximo possível do que o
  outro está vendo"): o efeito do cuidado, do treino, do item e do talento de um bichinho toca também no bichinho dele na
  tela dos outros, do quadro em que está na tela do dono (`scene.others[].shown`, com `ago`; `petShownCast`; o aviso vem
  pelo evento `cena` do `ao-vivo`). Por isso um `PET_FX` novo desenha só com o que recebe (o efeito, o quadro e o
  bichinho), nunca com o estado do seu bichinho; e o que vai em `fx` é o que o desenho usa (`pet.SHOWN_KEYS`), nada da
  sacola nem da rede. O balão com a frase continua só do dono.
- **Com "reduzir movimento"** (`calmMotion()`): nada anda, nada treme nem clareia, e a luta mostra só o resultado. Toda
  animação nova respeita isso.
- **A 8 quadros por segundo, cada tempo pede dois ou três quadros** (19/11/2026, a divisão da Gosmatriz): o que dura
  menos de um quarto de segundo some entre um quadro e o outro (a cria nasce 0,2 s depois da divisão, e um voo desse
  tamanho não se via). A reprise já sabe o que vem, então a antecipação pode começar antes (o grito, na janela de ataque
  que a defesa já tem), e o resultado pode aparecer um pouco depois, quando a animação pousa: a cria só se desenha quando
  pousa (`petGosmaBirths`), meio segundo depois de nascer na regra. O que acontece mais rápido que um quadro (a
  arrancada da Ave-trovão, um salto em 0,1 s) vira rastro: o desenho dele, em branco e transparente, nos pontos do meio
  do caminho, sumindo em meio segundo.
- **O que anda em cima do chefão fica fora da tela guardada:** cada pose é montada uma vez (`petChiefs.body`), e o que pulsa ou cai (a
  luz do coração, o raio, a pena) se pinta por cima, a cada quadro (`petChiefs.live`), a partir dos pontos marcados na receita, para
  nascer de onde ele está. Ponto fora do corpo é defeito: a fumaça sai ao lado da narina.
- **O golpe tem três tempos no corpo:** ele prepara (`atk` 1), bate (`atk` 2) e, na janela de castigo, cansa (`atk` 5). Cada um é uma
  pintura de silhueta diferente, na defesa, no evento, no covil, na Reunião e na Rainha. O `atk` 3 é o golpe de longe de cada um, e o
  4, o mergulho da Ave-trovão.
- **O chefão de evento olha para onde a cena deixa** (`PET_EVENT_DIR`, 19/11/2026): ele fica no meio, no fundo, e as
  coisas do lugar se pintam na frente dele. Quando uma delas cai no rosto (a tocha do Vulcão na cabeça do dragão), ele
  vira para o outro lado, e o ataque de longe sai da boca dele já virada.

- **Quem tira vida ataca à vista** (25/12/2026; o dono: "hoje também me incomodam que eles não atacam mas dao dano"). O dano dos
  monstrinhos sempre veio na reprise (`bites`, com o segundo, quem mordeu, quem levou e quanto; `core_log` no cristal do Forte),
  mas só aparecia como um número no bichinho. Agora cada mordida tem corpo:
  - **O atacante vai até o alvo.** Cada briga reserva um lugar ao lado do bichinho (`plan` e `seat`, no `petmonsters.js`): o lado
    mais vazio primeiro, com três fileiras: a do alvo, a da frente (onze unidades) e a de trás (quinze). Quem anda vai para a da
    frente, e quem voa, para a de trás, por cima dos outros. Quem anda só fica onde há chão livre na cena (`free`, no
    `petscenery.js`): não briga em cima da pedra nem da água. Com seis em volta do mesmo bichinho, ainda se vê cada um. Ele sai do
    caminho 1,2 s antes da mordida e volta depois. A regra não muda: na conta, ele continua no mesmo ponto do caminho.
  - **São três tempos, presos ao segundo do dano.** A antecipação dura de 0,3 a 0,4 s: ele encolhe e recua. O salto dura uns
    0,1 s. No contato, a peça do golpe estoura no alvo, o bichinho dá um passo para trás e o atacante segura a pose por uns 0,2 s
    antes de voltar. O preparo longo é o que se lê; o golpe em si é curto.
  - **Nove jeitos de atacar** (`MOVES`): bote, cabeçada, carga, mergulho, agarra, garra, rola, cuspe e magia. Cada um é uma lista
    de quadros-chave com o segundo, a pose, quanto avançou, a altura e as voltas. Golpe novo é linha nova na tabela.
  - **Quem ataca de longe solta o tiro 0,25 s antes**, para a peça chegar na hora do dano.
  - **O golpe do bichinho acompanha o monstrinho.** Os tiros e os poderes miram no lugar em que ele está na briga (`petMobs.aim`),
    e não no caminho vazio.
  - **O machucado do bichinho descansa 1 s** (`petHitOnce`). Debaixo de cinco mordidas por segundo, a pose de dor sem descanso
    esconde o bichinho lutando.
  - **Com "reduzir movimento"**, ninguém salta: o atacante fica ao lado do alvo e só troca de pose, e a peça aparece parada.

- **A reprise da expedição** (20/11/2026): ao abrir a viagem, passam de novo as salas novas desde a última olhada
  (guardadas por viagem no aparelho, `pettripseen`), no máximo as quatro últimas, e a de agora fecha a fila. Cada sala
  passada dura de 5 a 8 segundos: ele corre (4 px por quadro, os passos trocando a cada quadro, como a corrida da vida
  à toa) até a peça, atravessa no tempo dela (o pulo do tronco em 9 quadros, a balançada do cipó em 13, cada degrau em 3),
  pega o que achou (18 quadros: olha, comemora, a coisa sobe e voa para a trouxinha) e sai pela direita; o corte para a
  próxima é seco, sem transição. Na sala de agora, depois da reprise, ele fica à toa com
  a vida à toa de sempre (`petStep`), numa área da sala que deixa a peça de fora (depois do riacho, longe da grota que
  assustou o sensível); no barco, ele balança com o mar, olha o horizonte e, na noite, dorme. A pílula de baixo diz a
  sala ("O riacho · sala 2 de 4" na reprise, "· agora" na de agora). A página relê o bichinho quando a sala de agora
  acaba (`room_end`), e a sala nova passa como as outras. Com "reduzir movimento", não há reprise: a sala de agora
  parada, ele de pé do lado da peça (ou no barco) e o painel inteiro.

## 7. A interface do bichinho

- **Garra na luta:** faixa lilás (`#bb9af0`) de 1 px, da largura da vida e um pixel abaixo dela. O fundo escuro fica
  visível quando está vazia. No quadro do poder, baixa para a garra que sobrou e o pedaço gasto deixa um rastro breve.

- **A página segue o caderno de campo** (22/12/2026, o dono escolheu o caminho A; `docs/design.md`, "O caderno de
  campo", e a skill `layout`). Por cima da cena, as pílulas são etiquetas de papel claro (`#fffaf0`) com contorno
  petróleo de 2 px e a sombra dura de 2 px, iguais nos dois temas (a cena é mídia): leem sobre qualquer chão sem o
  desfoque de antes. O menu de cinco é de botões de papel quadrados (8 px de canto) com o rótulo em Jersey 10; por cima
  da cena (a Praça em pé, no celular), o rótulo leva o contorno de 2 px em petróleo e o aberto vira petróleo com o ícone
  âmbar. No celular, desde 22/12/2026, os cinco moram na barra flutuante de baixo, e a cena em pé fica livre (`docs/design.md`,
  "No celular, os cinco botões moram na barra flutuante"). As barras das necessidades são quadradinhos com contorno (`--meter`, coral quando baixa). A cena em si não
  mudou de tamanho nem de moldura.
- **A barra de habilidades** (23/12/2026, o dono: "na parte de baixo da cena tivesse os ícones das skills (...)
  que mostra o cooldown, se tá sem garra, talvez fique com uma cor diferente"). Três encaixes de 46 px no pé da
  cena: o poder do elemento, com a matéria do segundo no canto (`petMagic.icon` e `petMagic.chip`), a habilidade dos talentos e a da
  arma equipada (24/12/2026), com o ícone colorido dela em três vezes sobre o verde-azulado `#2f6672`, mais claro que o da
  habilidade para o contorno escuro da arma não sumir; sem garra, o ícone perde a cor. O estado se lê pela cor: o aro âmbar é pronto; o relógio escuro com os segundos é a recarga; a ardósia
  com o lilás subindo é a falta de garra (o lilás é só da garra, o mesmo da barra em cima dele); o aro branco e mais luz é em uso;
  hachurado é vazio. Encaixe novo entra em `petSkillSlots`; a barra lê a reprise e não tem regra dela.
  Trocado no meio da luta (24/12/2026), o encaixe perde a cor e escurece (`espera`) até a próxima. O ícone do poder é o de quem
  lidera o par: com o Elixir do avesso, a afinidade, e não o elemento de nascimento.
- **A raridade nas listas é um cartão sólido** (22/12/2026, o dono, sobre a grade de comida: "só uma bordinha do lado e
  uma borda não sólida no restante não tá combinando em nada com estilo atual"). O item raro (`.prar`: a comida, a
  feira, o baú, a ficha, o rancho) é o mesmo cartão de papel do comum, com o contorno de tinta inteiro. O papel puxa a
  cor da raridade, sólido (`color-mix` com `--panel`, de 18% no incomum e no raro a 30% no lendário), e a beirada de
  baixo vira uma faixa de 5 a 6 px na cor dela. Fica de fora: a barrinha do lado, o degradê transparente, o brilho
  borrado em volta, o pulso do lendário e o anel no ícone. O épico e o lendário mantêm o reflexo, e o lendário mantém
  as faíscas. O nome fica na cor escura da raridade, porque o degradê dourado some no papel claro. A pílula
  (`.rarchip`) é uma etiqueta de canto de 4 px, com contorno de tinta. As regras ficam no fim do `campo.css`.
- **Chip é etiqueta, cartão de dentro é folha colada** (22/12/2026, o dono: "esses chips com esse tanto de corner não
  tá combinando"). Pílula redonda (999 px) não entra mais: o chip tem canto de 4 a 5 px e contorno de tinta, e o que se
  toca tem a sombra dura. Os cartões de dentro (o lugar, o Momento Formador, a frente da Ruptura) são papel com contorno
  inteiro e sombra dura. A cor do assunto vai na faixa de baixo, como na raridade (o roxo da Ruptura). O que falta
  conquistar é hachurado (as listras a 45°), nunca tracejado. O retrato da ficha é a foto colada com o nome numa
  etiqueta, e os rótulos da ficha vão em Jersey, como os campos de uma ficha de campo. Os detalhes estão em
  `docs/design.md`, "O chip é etiqueta".
- **As etiquetas do mapa são estacas** (22/12/2026, o dono escolheu a B entre a placa de papel, a estaca e a fita): a
  placa escura de contorno claro, em Jersey de 14 px, com a pontinha que aponta o lugar; o aberto em âmbar. Não use
  placa clara sobre o mapa: ela rouba a leitura do desenho (`docs/design.md`, "As etiquetas do mapa são estacas").
- **Os ícones do menu são de pixel e de uma cor** (`PET_ICONS`, `PET_SKILL_ICONS`): viram SVG na cor do texto (`petIcon`). O talento, a
  escolha e a habilidade têm um ladrilho pintado, com o fio na cor da raridade (`petSkillBadge`, desde 29/12/2026). Ícones de um mesmo conjunto têm
  silhuetas diferentes entre si (os iguais levam a toque errado).
- **O ícone do talento junta as marcas do que ele mexe.** O escudo é a guarda (a Casca, a Pedra, a Guarda arcana); o
  leque de raios é o poder que estoura (a Vastidão, o Estouro); a lança na diagonal é o crítico (a Ponta da Lança). O
  desenho que fica dentro do escudo protege (a Guarda arcana tem a estrela entalhada no meio); o que fura sai da
  silhueta. A **Fresta Arcana** (11/12/2026, a irmã da Ponta da Lança no poder) é o escudo de topo reto, partido de
  cima a baixo por uma fresta de 1 pixel em zigue-zague, e o leque do poder saindo do outro lado, separado por uma
  linha vazia. A estrela em cima do escudo e a fresta com a estrela dentro foram testadas e descartadas: a primeira
  lia como brasão, e a segunda como a cruz de um escudo de cruzado. O ícone se confere no medalhão de verdade, a 44, 34
  e 26 px, nos dois temas, ao lado dos vizinhos da árvore (`bichinho_vitrine.py --parte icones` mostra todos juntos).
- **O talento na árvore é uma janela, não um medalhão** (23/12/2026, o mapa dos talentos): quadrada, com a cor cheia da
  raridade, o xadrez e o contorno em degrau (`.ptal-win`), e o desenho de 9 em pixel inteiro (27, 36 ou 45 px). De papel
  enquanto não tem ponto. O ladrilho com o fio da raridade (`petSkillBadge`) segue nas listas, no caminho e no histórico.
- **As pedras-chave** (23/12/2026): foram ao ar sem desenho e sem cor, e apareciam como a estrela do Brilho, branca sobre o
  papel. Agora cada uma tem o seu, em ouro sobre petróleo: a mira (Atirador), a caveira (Execução), a revoada de estilhaços
  (Lançador), o raio (Sobrecarga), a torre (Bastião) e o muro de tijolos (Muralha). Talento novo sem desenho quebra o
  `tests/test_pet_talentos_mapa.py`.
- **Suporte** (13/12/2026). O medalhão do ramo mostra a cruz sobre a mão. Cada talento tem silhueta de 9×9. Na luta, a cura acende uma cruz no aliado, a bolha desenha o arco azul enquanto a proteção absorve dano e o manto conserva o arco na cor do elemento enquanto vale. O chamado marca o caído com uma ampulheta. As habilidades (23/12/2026) usam o verde da ajuda (`PET_AID_K`): a Casca Emprestada voa até o amigo e fecha em volta dele com uma cruz no alto (a do tanque é de mel e favos), o Abraço passa os braços de luz em volta dos dois com um coração, e o Compasso abre um anel no chão a cada batida, com as notas subindo.
- **Os botões redondos do menu** têm 48 px (44 até 359 px), com o ícone e o nome embaixo; o escolhido fica mais escuro
  (`aria-pressed`), sem cor de destaque.
- **As barras** (fome, alegria, energia, saúde, experiência) usam a barra fina das forças (`.petstatbar`), sem cor de
  destaque. O gosto é uma palavra ("adora", "detesta"), não um número nem uma cor.
- **A exceção: a barra das forças no treino mostra a origem de cada ponto** (o dono, 10/12/2026: "cor x pra parte que
  representa de onde nasceu, cor y pro que veio dos talento, cor z pro que veio dos lvl, cor k pro que veio investido").
  Quatro faixas lado a lado, com 1 px de fresta, nesta ordem: o nascimento, os níveis, o investido (o treino, o campo, as
  pipelines, os itens, a forma rara) e os talentos da árvore (`petOriginBar`, `.petorigin`). As quatro cores têm o mesmo
  tom em OKLCH (`--st-l`, `--st-c`; mais claro no escuro) e só o matiz muda (60 terra, 175 verde-água, 250 azul, 330
  rosa), para nenhuma gritar mais que a outra e nenhuma lembrar a raridade, o dourado da ação ou o vermelho da barra
  baixa. A legenda vem uma vez, embaixo das seis forças; o número de cada parte vai no nome acessível e no `title` da
  barra. O bônus dos itens fica fora da barra (é o `+N` ao lado do número). O servidor divide em `pet.stat_origin`: o
  começo guardado ao nascer (`born_stats`) ou, nos de antes, refeito das cartas, da semente do ovo ou dos pais da fusão.
- **O fôlego da entrada na defesa** (03/12/2026; o dono: "nos primeiros segundos eles ganham uma vida extra bem elevada,
  e essa vida extra some ao longo de 2 a 3 segundos"; a regra em `docs/decisoes.md`). A barrinha do monstrinho ganha uma
  segunda barra de 2 px colada em cima da vida, na cor azul-gelo do ar (`PET_BREATH`: o miolo `#74cdf0`, a luz de cima
  `#b8eeff`, o fundo `#163246`), longe do verde, do amarelo e do vermelho da vida e do branco do escudo de golpes (os
  pontinhos sobem 3 px enquanto ela aparece). Ela esvazia em linha reta com o tempo e cai a cada acerto; o pedaço do
  último acerto fica branco meio segundo, como na barra da Reunião. Enquanto há fôlego, a barra da vida aparece embaixo, mesmo cheia
  (lê como "isto vem antes da vida"). O golpe que bate no ar acende uma chispa azul no peito (o miolo branco e quatro
  riscos que abrem em 0,25 s), sem número: os golpes comuns da defesa não mostram número, e "-0" leria como erro. O sinal
  de que ele entra tomando fôlego é o anel azul-gelo no chão, debaixo dele, que apaga junto com a barra, e duas bolinhas de
  ar subindo (paradas com "reduzir movimento"). Nada de contorno no corpo: a leva entra amontoada na beira, e um contorno
  em cada um virava uma mancha. As barrinhas dos monstrinhos ficam inteiras dentro da cena (na entrada, o centro dele
  ainda está na beira). Os acertos valem no tempo do desenho: o golpe comum voa 0,25 s; o poder, o combo e o fogo batem na
  hora (`petBreath`).
- **A cor não é a única pista:** a raridade também vem escrita ("raro") e em estrelas; o perigo, em texto.
- **Estado se lê sem ler** (o covil, 18/11/2026; o dono: "tem uma porrada de texto e nada muito visual prático... mal dá
  para ver o que passei e não passei"): o que se gasta vira marcas (as tentativas do dia, as gastas riscadas), os degraus
  têm três estados de forma diferente (o feito cheio com o visto, o próximo na cor da ação, o fechado tracejado com o
  cadeado) e a coroa no melhor de sempre; o prêmio é uma fileira de ícones com o número, o progresso é régua ou barra, e
  a regra longa fica no toque (os chips das mecânicas) ou no "Como funciona". Os ícones novos (`energia`, `item`, `po`,
  `pedra`, `reliquia`, `frag`, `feito`, `coroa`, `espelho`, `curandeiro`, `imune`) estão em `PET_ICONS`. O salto do covil
  (08/12/2026) reusa o `subir` (o "⇈" de treinar e elevar: subir rápido) ao lado do "×5" e do "×10", sem ícone novo; o
  passo a passo está em `docs/design.md`, no covil.
- **Os objetivos e a lembrança** (19/11/2026, pedido do dono): o dia de relance é o chip `2/3` por cima da cena, embaixo
  das moedas (`petGoalsChip`, o ícone `alvo`; o `feito` quando fecha os três), e o toque leva ao painel no Cuidar
  (`petGoalsHtml`). Cada objetivo é a mesma linha: o quadrado do feito (cheio com o visto ou vazio), o nome com a barra
  fina, o `n/need` e o prêmio em ícone com o número (moeda no dia, pó na semana; apagado depois de recebido). Os três da
  semana viram três marcas ao lado da pedra. A vida são dez medalhas redondas com o desenho de cada marco
  (`PET_LIFE_ICONS`): cheias as feitas, vazadas as que faltam, o nome no toque; embaixo, o cristal (ícone `cristal`) com
  o quanto já valem. A lembrança (`petMemoryHtml`) fica em cima da cena, no destaque da escolha única (`.petunique`),
  porque é a escolha do nascimento, uma vez só, e confirma antes.
- **A rota de cada viagem no mapa** (23/11/2026, até três moradores viajando juntos): do rancho até o destino, o tracejado
  de 3 px aceso e 3 apagado, que anda na direção do destino, com 1 px de sombra embaixo e sem os 4 px das pontas (que
  ficam embaixo dos pinos). Os pontos soltos piscando de antes sumiam no mapa cheio. O pino do destino leva o desenho de
  quem está lá. No cartão do destino, o guardião é uma linha com o desenho dele (um pedaço da sala, `petTripGuardImg`), o
  nome e uma frase curta; a explicação inteira fica no toque.
- **O chefão no mapa** (23/11/2026; o dono: "deixa a miniatura do boss aparecendo no mapa no lugar que ele está presente,
  semelhante à do jogador ou à da expedição; isso vale tanto para o boss de tempo em tempo quanto para os invocados do
  covil"): cada lugar com `live_boss` ganha no pino (`petPinsHtml`, `petBossPinImg`) o desenho do chefão em 32 px, um
  pixel do desenho por pixel da tela, ao lado do bichinho (24 px: o chefão é maior). A Rainha das Doze é o retrato dela
  deitado (`petQueenImg`, 44×26), com a cabeça da forma de agora na frente. O contorno de 1 px em volta da silhueta
  (`drop-shadow` nos quatro lados) tem a cor do anel pulsando no chão do lugar (`petMapBossRings`, no vale e na
  fronteira): vermelho o de evento, dourado o chamado no covil. Sem o contorno, o Ent sumia na mata e o Dragão na lava.
  O chamado leva o grau do covil em romano na pílula do nome (escondido abaixo de 400 px, como as horas: fica no cartão);
  no cartão do lugar, o chip da coroa diz o grau e, no toque, até que horas ele fica e a fase.
- **A Rainha no lugar** (14/12/2026; o dono: "quando é feito a oferenda pra rainha o mapa precisa refletir mais esse
  evento extraordinário, algum efeito no local cairia bem, ou até na cena ao entrar no lugar que está fica com tom mais
  escuro"). Antes, ela era só mais um pino com o anel dourado do chamado. A lore manda no desenho: as doze relíquias
  voltam para o corpo dela e ela sobe do fundo do vale. Desde 14/12/2026 a Rainha só vem pela oferenda da Reunião dos Filhos, e o efeito acompanha a oferenda até a queda dela.
  | Onde | O quê |
  |---|---|
  | No mapa (`petMapQueen`, no lugar do anel em `petMapBossRings`) | o chão do lugar afunda no vinho-escuro dela (`PET_QUEEN.Q`), racha em sete fendas com a luz coral por dentro, o anel coral pulsa devagar (o de evento pulsa mais depressa) e as doze joias dos filhos (`PET_QUEEN.GEM`) giram em volta, as de trás apagadas, as da frente com a sombra e o brilho. O contorno do pino é coral (`.petpinbossfig.queen`), não o dourado do chamado |
  | Na Reunião (`petQueenCalled`) | o mesmo desenho no lugar da Reunião, desde a oferenda, por cima do anel dos três: com a oferenda feita, em 60%; na descida (`queen.state` "preparo"), de 70% a 100% (`petQueenComing`), com a roda das joias fechando |
  | A oferenda feita (14/12/2026, a segunda volta; o dono, com a primeira no ar: "quando ele foi feito no mapa não tem destaque algum... não tem nada me indicando que algo muito especial vai acontecer ali") | a primeira, em 25%, sumia embaixo do pino do Bosque, na beira do mapa, e na mata. Agora, três sinais que se veem de longe: a **coluna** coral que sobe do lugar até o céu, por cima das árvores e do pino (`petMapBeacon`: o miolo claro, o coral e o halo vinho, mais forte embaixo, em degraus de 4 px, pulsando), com as doze joias subindo por ela (as relíquias indo para a mãe); a **nuvem vinho** no alto da coluna, girando devagar, com a beira de baixo acesa em coral (contra o branco das montanhas); e a **silhueta dela no pino**, ao lado das dos três filhos (`petQueenPinShade`: o desenho dela em vinho, com o contorno coral). O pino diz no toque que ela desce depois dos três. A coluna e a nuvem saem quando ela desce (aí vale o desenho do chão) |
  | Na cena (`petQueenVeil`, por cima do tempo e embaixo do escuro da noite e da luz das tochas) | o lugar multiplicado pelo vinho dela (`multiply` pelo `Q[4]`, a 75%: a mistura comum lavava a areia em névoa cinza, e o coral claro quase não escurecia a mata), a beira mais funda (a vinheta suave, pintada uma vez por tamanho; os degraus em retângulo liam como moldura), a luz da roda dela (desde 26/12/2026: em volta, ela e quem luta ficam na cor de verdade, e o vinho fecha até 120 unidades) e catorze brasas coral, com uma dourada a cada cinco, subindo do chão. A tocha, a lava e o cristal continuam acesos por cima (`petGlow`). Na Reunião, o véu chega antes dela, na mesma medida do mapa: 60% com a oferenda feita, de 70% a 100% na descida (`petQueenHere`). Com "reduzir movimento", o véu sem as brasas |
- **A expedição na página** (20/11/2026): o painel de baixo da sala diz quem foi ("Viagem de Fagulha", com o Voltar
  para o seu), a frase da sala de agora, os gomos e a trouxinha. Os gomos são um por sala, com três formas: a passada
  cheia, a de agora com a borda e o quanto ele já andou nela, e as que faltam apagadas; o rótulo ("Sala 3 de 16") e a
  hora da volta ficam em cima, porque com 16 a 19 gomos a barra vira trilho e o número é que se lê. A trouxinha é a
  fileira de chips com o desenho de cada achado e o número (ou o nome, no que vem um só), mais o acontecimento da
  personalidade com o ícone dele; é o que chega na volta. Por cima da sala, a pílula da trouxinha (o ícone `trouxa`) conta
  o que ele já pegou e cresce na reprise, quando a coisa chega voando. No cartão do destino, o que a viagem pode trazer
  são chips com o desenho e a chance em palavras ("às vezes", "com sorte", "muito raro"), sem o número cru; o número
  inteiro fica no toque.
- **Os baús do lugar** (24/11/2026; o dono: "hoje preciso recorrer muito para o diário pra saber o que aconteceu... cada
  lugar deve ter sua experiência"; e, da defesa e do chefão: "baú que se acumula no lugar, ao clicar ali ele vê o que
  conseguiu naquele lugar... pode ficar reluzente se tiver algum épico"). O prêmio entra no bolso na hora, como antes
  (`petchest.py`, tabela `pet_chests`); o baú só mostra, e o diário continua com a linha. A frase "Enquanto você estava
  fora" saiu: o balão da cena aponta para o caixote.
  - **Dois baús, duas silhuetas** (`PET_LOOT_ART`): o **caixote de tábuas** da defesa (baixo, de tampa reta, alças de
    corda; um por lugar, junta tudo desde a última abertura) e o **baú do chefão**, que é da matéria do dono (abaixo). O do evento
    leva o selo de cera vermelho, e o do covil, a medalha de ouro: o vermelho e o ouro dos anéis do chefão no mapa. Nenhum lembra o
    baú do equipamento do rancho (o de cintas de ferro e fechadura de ouro, que fica lá).
  - **Um baú por chefão** (26/12/2026; o dono: "os chefões podem ter seus próprios baús hoje todos tem um baú especial mas ele é
    genérico"; espera o aval dele no PR). Uma pintura de três estados (fechado, abrindo, aberto) por dono, em
    `docs/cenas/chefes/baus.png`, com 16 donos:
    | Dono | O baú |
    |---|---|
    | A Gosmatriz | a caixa de gelatina que escorre, com as moedas à vista por dentro e a pérola no alto |
    | O Dragão de Brasa | o basalto rachado em brasa, com dois chifres na tampa e o coração no fecho |
    | O Kraken | a arca de naufrágio, com cracas, abraçada por dois tentáculos |
    | O Ent Ancião | o toco de raízes, com o musgo e o broto na tampa |
    | A Ave-trovão Gigante | o cesto coberto de penas azuis, com o raio no fecho |
    | A Sombra Faminta | o escuro, com dois olhos amarelos e cristais lilás nas quinas |
    | O Sapo-rei | a madeira limosa, com o nenúfar em cima e a língua de fora |
    | O Mamute de gelo | o bloco de gelo, com a tampa de pelo e as duas presas |
    | O Escorpião-rei | o lápis-lazúli e o ouro da tumba, com a coroa em cima e a gota de veneno no fecho |
    | O Grifo da tempestade | o mármore com patas de leão, e as asas índigo fechadas na frente |
    | O Devorador do abismo | a casca de placas, com os dentes na tampa e a lanterna na haste |
    | O Golem Colossal | a pedra lavrada, com o ferro das braçadeiras e a runa acesa |
    | A Rainha das Doze | a escama vinho com quinas de nácar, as doze joias na tampa e o pé de ouro |
    | A Reunião dos Filhos | a mesma escama, menor, com a coroa em cima e três gemas nas cores do Escudo, do Curandeiro e do Golpe |
    | A Hora dos Chefes | o azul da noite, com o relógio na frente e o sino em cima |
    | A Grande Ruptura | a pedra escura, rachada de roxo |

    O baú se reconhece fechado, a 24 px, no pino do mapa. Ele sai da mesma lista do prêmio (`petchest`: o `boss` diz de quem é). O
    prêmio não mudou.
  - **O caixote enche em três estados** pelos níveis que juntou (`petchest.FULL`: até 9, fechado; até 39, as moedas
    aparecendo; de 40 em diante, transbordando, com a tampa caída ao lado e uma maçã em cima).
  - **A pilha cresce de verdade** (o dono, da primeira proposta, que era um "×3": "parece saída preguiçosa, deveria
    visualmente eles irem acumulando"): uma arca; duas, uma em cima da outra; três, a pirâmide; de quatro em diante, o
    monte de ouro atrás (que cresce até três tamanhos), a espada fincada, a taça e o ouro que transborda na frente
    (`petLootPile`). Até três arcas à vista, e a de melhor prêmio vai no alto. Na cena estreita (o celular), onde a
    pirâmide não cabe fora do caminho, a pilha vira a torre de duas arcas com o ouro no pé.
  - **O brilho é o melhor que tem dentro** (`petLootShine`): comum e incomum, parado; raro, a fresta azul e uma
    estrelinha; épico, os feixes roxos subindo da fresta, a luz em volta e duas estrelinhas; lendário (e a relíquia), os
    feixes dourados, quatro estrelinhas e o pulinho a cada 2 s. Cada arca da pilha brilha pelo dela: a pilha diz de longe
    se tem coisa boa e onde.
  - **O lugar no chão** (`petLootSpots`): o caixote de um lado e a pilha do outro, no ponto que a receita de cada lugar guarda para
    eles (`loot`): fora das rotas, dos contatos e das pílulas de cima (o lugar, a hora, as moedas e os objetivos), contando o brilho.
  - **A abertura** (`petLootOpening`, uns 3 s; um toque pula): os três tempos dos efeitos. A antecipação (0,5 s: treme e
    a fresta acende); o impacto (o clarão branco e a estrela, a tampa do caixote voando e girando, as arcas abrindo para
    trás com o ouro aceso); e a dissipação, com as moedas em leque e as coisas saindo uma a uma em arco, a comida antes,
    o melhor item por último, depois de uma pausa, com o feixe na cor da raridade. Com "reduzir movimento", ou de longe
    (o mapa), vai direto à ficha.
  - **A trouxinha da volta** (24/11/2026, a sugestão #21 da caixa: "como sabemos o que o bichinho pegou numa expedição?";
    o dono pediu a trouxinha fechada no mapa, parecida com os baús do lugar). Uma terceira silhueta (`PET_LOOT_ART.trouxa`,
    24×22): o saco de aniagem com o nó, as duas pontas e a corda vermelha, o mesmo saco do ícone `trouxa`, com um remendo; não
    lembra o caixote nem a arca. Uma só arte, no pino e na ficha (sem fresta: no brilho entram só o halo e as estrelinhas, e
    o feixe do épico sai do nó). Fica no pino da expedição (`petPinsHtml`, só com `chests[destino].bags`) e numa linha igual
    à dos baús no cartão do destino (`petTripLootRow`); o brilho é o do `tier` (ovo e cristal dão épico, visual dá raro). A
    ficha (`petLootSheet`, `kind === 'trouxa'`) mostra "Trouxinha de <morador> · <destino>", a fileira, as notas, as frases
    do caminho e o guardião. Sem cena e sem abertura: o destino não é um lugar onde ele pode estar.
  - **O prêmio da liga** (25/11/2026; o dono: "ganhei a arena... e nem sei o que ganhei, não vi"). O pagamento da liga
    diária fica na Arena como um baú (`petchest`, `kind 'liga'`) até a pessoa abrir, como a trouxinha. Duas silhuetas
    novas em `PET_LOOT_ART.premio(cup)`, que não lembram as três de antes: a **taça de campeã** (22×22: o pedestal de
    madeira escura com a plaquinha, a haste com o nó, o bojo de ouro de boca aberta, as duas alças em C e o rubi na
    frente; o brilho é o lendário, e na ficha os feixes saem da boca) e a **medalha do dia** (18×22: o disco de bronze
    com a borda em relevo e as espadas cruzadas gravadas, pendurado na fita azul em V com a listra branca; mais modesta,
    sem ouro, para a taça continuar sendo a maior honra). O azul da fita separa a medalha da corda vermelha da
    trouxinha. Uma só arte no pino (1:1) e na ficha (2×).
  - **O baú da Reunião dos Filhos** (03/12/2026; o dono: "o baú precisa vir um único baú com desenho diferente"). Um só por
    Reunião (`kind 'reuniao'`), no lugar dela, quando ela acaba. Desde 26/12/2026 é uma pintura, com o mesmo sentido de antes: a
    coroa em cima (o presente é da mãe) e três gemas na frente, nas cores dos papéis: a prata do Escudo, o verde do Curandeiro e o
    vermelho do Golpe. Na ficha, o bloco mostra os três irmãos com o retrato
    do pino (o ✕ escuro em cima de quem caiu), "você estava lá", a parte do dano em barra, o ovo com a chance ("Você estava em 2 das
    3 quedas: 67% de chance do ovo") e, quando é da conta, a linha do lendário da Reunião.
  - **O cristal de memória no baú** (03/12/2026; o dono: "O cristal que vem é um dos itens mega importante, a experiência
    visual de obter ele deve ser mais próxima de um item lendário do que a que tá hoje"). Ele saiu da fileira de números:
    na abertura (`petLootFly`), voa por último, depois de todo o equipamento, como o lendário (o feixe de ouro, o halo
    maior, a estrela dourada e uma segunda na cor roxa dele), com 0,8 s de suspense antes (o melhor item comum espera
    0,35 s). Na ficha, fecha o bloco do baú no cartão aceso do lendário (`.petlootcrystal`, `prar-lendario`), com o
    desenho em 48 px e o que ele faz ("Troca o efeito único de um item épico ou lendário e vai de presente para um
    amigo"). O brilho do baú que traz cristal sobe para o lendário no servidor (`petchest._tier`).
  - **O ovo no baú, com o que se sabe dele** (11/12/2026; o dono: "Quando vem um ovo tá ruim a experiência, nem tá
    mostrando como um item lendário, e se o ovo for lendário não tem distinção alguma de um ovo normal"). Substitui a regra
    de 03/12 ("o ovo no baú, sem a raridade"). O servidor manda o que se sabe (`pet.egg_known`: a raridade fixa, ou o piso,
    o teto e a chance do lendário da tabela) em `eggs` e em `chests[].eggs`, com o desenho do ovo de verdade
    (`petchest` guarda os `egg_ids`). A surpresa da tabela continua na chocadeira (a decisão de 03/12): mostra-se o piso,
    nunca o resultado.
    - **Na abertura** (`petLootFly`), o ovo voa depois de tudo, até do cristal, com o desenho dele (`petRanch.eggs.sprite`,
      mais alto que os itens: o pé fica no mesmo lugar e o leque abre 15 px em vez de 12). O ovo lendário tem o
      tratamento do cristal: 0,8 s de suspense, o halo grande, o feixe de ouro e duas estrelas. O de sorteio tem o
      suspense curto e o feixe na cor do piso (o azul do raro na Reunião); o piso comum (o covil) não acende: o brilho não
      promete o que o sorteio não garante. Cada destaque soma o suspense dele na duração (`petLootWait`).
    - **Na ficha** (`petLootEggHtml`), o ovo fecha o bloco do baú, depois do cristal, no mesmo cartão aceso
      (`.petlootcrystal.petlootegg`, `prar-<raridade ou piso>`), com o desenho em 48 px e a sombra na cor do cartão: "Um
      ovo lendário · Ele nasce lendário. Abra na chocadeira do rancho." ou "Um ovo raro ou melhor · 3,4% de lendário · a
      raridade sai na hora de abrir". No baú da Reunião, o mesmo bloco, com "você estava em N das 3 quedas"; sem ovo, a
      linha de antes (a chance pela presença). O texto solto "Um ovo para abrir na chocadeira" saiu das notas.
    - **O brilho do baú fechado** sobe para o lendário quando traz o ovo lendário (`petchest._tier`).
  - **A ficha** (`petLootSheet`) mostra um bloco por baú com o desenho, a história e os prêmios daquela origem.
    O Ladrão de Presentes vem primeiro. Mesmo quando dois baús dão o mesmo item, cada um mostra sua quantidade.
    O equipamento leva uma seta verde (`.petup`, ▲) quando o nível do item passa o
    do que o bichinho ativo veste no mesmo lugar (o lugar vazio também conta, e a raridade não importa); o `title` e o
    `aria-label` dizem o nível do item vestido. A história da defesa é "do nível X ao Y", os chefões do nível e a coroa; a do
    chefão, a parte do dano em barra, a posição e os combos. O "Guardar" fecha, e o baú sai do chão.
  - **No mapa:** o pino do lugar leva o baú fechado em 1:1, com o contorno na cor do brilho, e o cartão do lugar, a
    linha com o desenho e o Abrir (sem levar o bichinho até lá).
- **A chocadeira e a abertura de todo nascimento** (03/12/2026; o dono: "O ovo de recompensa precisa ser um ovo, e ele
  precisa ser aberto... ter uma chocadeira e usar ela pra abrir, algo parecido mas melhorado do giro de lá, e todos bichos
  precisam nascer dessa forma... mas também precisa de experiência visual"). A lore está em
  `docs/bichinho-lore/itens/chocadeira.md`.
  - **A figura** (`petRanch`, 32×32 unidades, pintada em 28/12/2026): a irmã da máquina de cápsulas. O vidro do globo virou a redoma, sobre o
    ninho de palha. Embaixo, o armário de madeira com as cantoneiras de latão e a janelinha da lamparina. Os ovos guardados aparecem dentro, até
    três, nas cores da casca de cada um, lidas do próprio desenho do ovo (`petRanch.eggs.shell`: o contorno, o tom abaixo do meio, o meio, o claro e
    a pinta mais saturada). O do meio vai na frente dos outros, e a beira do ninho passa na frente do pé deles.
  - **Na cena do rancho:** fixa como o baú, entre o feno e o poço (`PET_HATCH_AT`, 0,745 da largura, pé em 52); o enfeite
    sorteado não nasce no chão dela. Com ovo, a luz da lamparina no chão respira e um dos ovos pende um pixel a cada 5 s
    (parado com "reduzir movimento"). Tocar nela abre a lista (`petHatchery`).
  - **No painel Bichinhos do rancho:** o bloco "Chocadeira" (a figura em 2 vezes, quantos ovos e o "Abrir a chocadeira");
    com ovo esperando, no alto do painel; vazia, junto do "Novo monstrinho", que é onde se nasce.
  - **A lista:** cada ovo com o desenho dele em 48 px, "Ovo da Reunião dos Filhos" (de onde veio), o que se sabe e quando
    chegou, e o Chocar (o principal com um ovo só; com vários, todos `ghost`). Desde 11/12/2026: o ovo lendário vem no
    cartão aceso do lendário (`li.prar-lendario`, a sombra de ouro no desenho) com o chip "Lendário"; o de sorteio diz
    "Raro ou melhor · 3,4% de lendário" (ou "Comum ou melhor · até raro", quando o lendário fica abaixo de 0,1%); o
    selvagem, "Comum".
  - **O ovo lendário tem casca própria** (11/12/2026), em todo lugar onde o ovo aparece (a lista, a chocadeira, o baú, a ficha e a abertura do
    nascimento): a casca vira ouro pela luz (`GOLD`, no `petranch.js`), com o contorno marrom-escuro e a cinta acesa que dá a volta na barriga. As
    pintas ficam as do bichinho. Lê como "o ovo de ouro" a um olhar, na cena pequena e em 48 px. Testado: só o contorno e a cinta de ouro numa casca
    comum (a casca rosa com uma faixa amarela não se distinguia do ovo comum de longe). O **ovo de sorteio** mostra o piso de forma discreta: a
    cinta fina na cor dele (`PET_LOOT_GLOW[piso]`). O piso comum não marca nada. O lendário vai sempre entre os três à vista.
  - **A abertura** (`petHatchShow`, a mesma para o ovo da chocadeira, a pipeline e a fusão; o visor de 128×96 pixels da pintura, a
    16 quadros por segundo, para o pixel andar inteiro), nos três tempos dos efeitos:
    - a antecipação: a manivela gira, a lamparina acende e o ovo balança no ninho, enquanto o servidor responde (no mínimo
      0,9 s); depois a redoma sobe e some;
    - o suspense, pela raridade (`PET_HATCH_SUS`: comum e incomum, duas sacudidas em 1,5 a 1,7 s; raro, três em 2,3 s;
      épico, três em 2,9 s; lendário, quatro em 4 s): cada sacudida mais forte, a última com o pulinho; a rachadura cresce
      em quatro estágios (`PET_HATCH_CRACK`) e, da segunda sacudida em diante, vaza a luz da raridade (`petRarGlow`),
      com o halo em volta; o épico e o lendário soltam os raios da rachadura; o lendário escurece o visor em volta, sobe o
      feixe de ouro com as estrelinhas e para de mexer por meio segundo antes de estourar (o silêncio);
    - o impacto e a dissipação: o clarão branco, depois na cor da raridade, os cacos voando nas cores da casca, ele no
      ninho entre as duas metades da casca (o fundo em zigue-zague à esquerda e a tampa virada à direita), as estrelinhas
      em volta (uma por estrela, mais três brancas no brilhante) e, no lendário, as quatro estrelas de quatro pontas.
    - O nome vem no fim, embaixo dele ("Dê um nome", com o nome sugerido), no ovo da chocadeira; na pipeline e na fusão, o
      nome vem antes, como já era. Um toque no visor pula para o fim; com "reduzir movimento", vai direto ao fim.
  - **A fusão** ganhou a mesma abertura (antes era só uma frase). Ela não traz o desenho do ovo: a casca sai pintada nas
    cores dele (`petRanch.eggs.shell`).
- **O troféu da Arena: onde está e com quem** (25/11/2026; o dono: "tem algum identificador visual do local que o campeão
  da arena está atualmente? ... no mapa saber que o campeão está no vulcão e ao ir pro vulcão seria legal saber com quem tá
  o troféu (uma aura ao redor do bichinho talvez?)"). A conta campeã de ontem tem o troféu o dia inteiro, e a defesa do
  lugar onde o bichinho dela está anda mais depressa. Duas marcas, uma para cada pergunta:
  - **No mapa, onde:** a tacinha de ouro (o ícone `taca` de `PET_ICONS`, 9×8: o bojo, as alças, a haste e o pé) antes do
    nome, dentro da pílula do pino (`.petpincup`, só com `q.cup`). É o ícone solto, sem pílula própria, de propósito: o
    baú do prêmio (`PET_LOOT_ART.premio`) é o desenho fora da pílula e é para abrir; o "!" e o grau do chefão são pílulas
    de texto. Ouro `#f6c64a` com a sombra de 1 px no pino escuro; no pino marcado (branco), o ouro escuro `#a4701e`. Fica
    também no celular estreito (é o que responde "onde").
  - **Na cena, com quem:** o bichinho do time com `trophy` (`D.data.team`) ganha o contorno de ouro de 1 px em volta do
    desenho (o quadro pintado todo em ouro, `PET_TROPHY_GOLD`, posto 1 px para cada lado atrás dele), que respira devagar
    (de 55% a 90%, uns 5 s por volta), e o anel de ouro no chão, aceso do lado da luz (`petRing`, raio 10), atrás; na
    frente, a cada 3 s, a estrela de quatro pontas (`petStar4`, raio até 3) acende num ombro, um de cada vez
    (`petTrophyBack`, `petTrophyFront`). O contorno segue o tranco do ataque, e o anel fica no pé. Não briga com o
    lendário (os pontinhos que sobem, que continuam), nem com o anel grande do chefão chamado, nem com o combate (não pisca
    no ritmo dos tiros e não tem cor de elemento). Caído na sobrevivência ou escondido, sai. Com "reduzir movimento", o
    contorno e o anel ficam parados e a estrela sai.
- **Os desenhos de lista** (a miniatura do bichinho, a comida, o item) saem do mesmo desenho da cena, ampliados um
  número inteiro de vezes.
- **O Elixir do avesso** (24/11/2026, a sugestão #20; o dono: "Precisa de ícone, sem isso perde total sentido"). O frasco
  redondo de gargalo comprido e rolha, com dois líquidos em redemoinho, um entrando no outro: o laranja quente e o azul
  frio, em S. A ideia é o par que troca de lugar, sem seta nem texto. Testados e descartados: o S de
  yin-yang com uma gota de cada cor na outra (em 12×12 a gota vira sujeira), as metades trocadas em quatro quadrantes
  (lê como xadrez ou bandeira), a faixa na diagonal (lê como o sinal de proibido) e as setas em volta do frasco (em 12×12
  viram duas espadas; em 16×16 sairia de outra escala de pixel que o resto da lista). **As duas cores são fixas, nunca as
  do par do bichinho:** o elemento é palavra fora da cena (seção 1, as paletas), e na ficha o par vem escrito ("Raio
  lidera, Sombra em segundo"). Aparece em 48 px (4 vezes, como o equipamento) na linha do boticário e na ficha, no bloco
  "Os dois elementos", e na cena ele toma o frasco inteiro (o `comer` com `sip`, como o guaraná). Na mesma conferência:
  o remédio forte e o tônico saíam com o desenho do biscoito. Agora são os da barraca: o vidro grande e vermelho com a cruz, e o tônico, com silhueta própria (baixo, de
  ombro reto, rosa e com bolhas), para os dois frascos do boticário não se confundirem.
  Fica de fora por ora: a barraca do boticário (o nível 6 já leva o açaí, e o balcão não tem vão) e a mochila (`RESOURCES`,
  que ainda é só texto: quando ganhar desenhos, o elixir entra com este).
- **O Elixir do avesso é lendário** (o dono, 25/11/2026: "Esse elixir do avesso precisa ficar com aspecto de lendário").
  Nenhum brilho novo: ele usa o tratamento de raridade que já existe, como o néctar dourado. No desenho, a rolha e o anel
  do gargalo em ouro (a rampa do lendário, `#fff2b0`, `#f6c64a`, `#c0801a`) e as três faíscas brancas da comida rara
  (`rare: 3`); o redemoinho fica igual. Na linha do boticário e na ficha, a linha `prar prar-lendario` (desde 22/12/2026,
  o cartão dourado sólido com a faixa embaixo, o reflexo e as faíscas: veja "A raridade nas listas é um cartão sólido") e a pílula "Lendário" (`petRarChip`).
  Na ficha, o título da linha passou a ser o nome do item, e o par ("Raio lidera, Sombra em segundo") foi para a frase de
  cima: com o degradê dourado no par, o lendário parecia ser o elemento. No gole, as dez faíscas da comida lendária,
  pelo `tier: 'lendaria'` do desenho (`PET_FX.comer` usa `fx.rare || spec.tier`), sem mexer no servidor. A raridade aqui
  é só visual: o preço e a regra não mudam.
- **Os elixires do molde e do esquecimento** (o dono, 14/12/2026: dois irmãos do avesso no boticário, lendários, um por
  semana; a lore em `docs/bichinho-lore/itens/elixires.md`). Os três dividem a rolha e o anel de ouro, as três faíscas, o
  `tier: 'lendaria'` e o `sip`; o que separa um do outro é a **silhueta do frasco**, para ler sem a cor (no cinza e em
  preto, os três são formas diferentes): o avesso é redondo de gargalo comprido, o **molde** é a cabaça de duas bolhas com
  a cintura de quatro pixels (a argila que a mão aperta), cheia de barro terracota, e o **esquecimento** é o vidro estreito e
  alto, de lados retos, com o lilás desbotado do cristal de memória no fundo e a névoa em pontilhado que fica mais rala até
  a rolha (o que se aprendeu evaporando; o pontilhado aqui é textura, não sombra). Testados e descartados: o molde com
  pintas de creme no barro (em 12×12 viram sujeira) e o vidro do esquecimento claro demais (`#c9d4e4`: a névoa sumia no
  vidro; foi para `#a9b4cc`). Nenhum dos dois usa o laranja e o azul do avesso.

- **Os três berrantes, um de cada cor, e todos lendários** (o dono, 07/12/2026: "Agora temos 3 berrantes mas os 3 iguais,
  coloca cada um de uma cor pra não confundir facilmente do jeito que tá hoje e coloca eles como lendários"). O chifre é
  o mesmo, com as três faíscas do lendário, e cada um troca a paleta e ganha um enfeite que muda a forma,
  para ler também sem a cor: o Berrante fica de marfim com o bocal de ouro; o de reforço é de ferro azulado com um aro de
  bronze no meio do chifre; o de comando é carmim com a borla de ouro pendurada embaixo. Na loja, os dois de baixo
  ganharam a linha `prar-lendario` e a pílula "Lendário", como o primeiro, e o título virou "Berrantes". Cada tela usa o
  seu: o botão "Chamar reforços" e o diálogo da defesa, o de reforço; o "Berrante de comando" da Reunião, o de comando (o
  ícone do alvo fica para quando o foco já está escolhido). A lore está em `docs/bichinho-lore/itens/berrantes.md`.
- **A Trombeta do Desafiante, da família dos berrantes e com silhueta própria** (o dono, 09/12/2026: "precisa ter um
  desenho diferente das outras trombetas, pode ser parecido pq elas são meio parecido mesmo"). Os berrantes são um chifre
  em U compacto; a trombeta é a corneta reta na diagonal de canto a canto, que é o comprimento máximo do 12×12 e a faz ler
  "mais longa" sem sair da medida. O que a distingue de relance, nesta ordem: a silhueta diagonal, a boca larga de ouro
  (o brilho de troféu; o miolo da boca é um tom quente de marrom, não o preto, senão a boca vira um furo e o desenho lê
  como uma lupa ou uma colher) e as duas pontas da fita penduradas embaixo, a vermelha e a azul. A fita em listras
  diagonais de um pixel virou xadrez nos rascunhos: o nó é de uma cor só e cada ponta tem a sua. Mesmo contorno, mesma
  luz e as três faíscas do lendário, como os berrantes. A lore está em `docs/bichinho-lore/lugares/arena.md`.
- **O bilhete da encomenda** (o dono, 07/12/2026: "Na encomenda do ferreiro, coloque alguma identidade visual"). Ao lado
  do texto da encomenda, o papel creme com a borda escura e o canto de cima dobrado, a peça riscada a carvão (o
  peça de bronze do tipo passada para quatro tons de carvão pela luminância, até a lente e o brilho; desde 28/12/2026, pintada), a
  pedra pedida na cor dela (e anotada na margem, porque nem todo desenho tem engaste) e o lacre de cera vermelha no
  canto. Ele muda quando a pessoa troca o tipo ou a pedra (`onchange` do diálogo da feira). Sem material nem raridade: a
  peça ainda não existe.

- **A tela da cena em pé** (a Praça, 30/11/2026; o dono, depois de três rodadas de proposta: "Bota o nível e vida do
  lugar próximo ao nome do lugar... na versão web não precisa ter os overlay pra aproveitar melhor a tela"). No celular,
  tudo fica por cima da cena: em cima o lugar e a hora, a defesa logo embaixo do lugar, e as moedas e os objetivos à
  direita; embaixo, os cinco botões redondos soltos sobre a cena, sem faixa de fundo (o escolhido claro, os outros no
  vidro escuro, o nome com sombra), e o balão da frase acima deles. O balão é discreto, no mesmo vidro escuro dos
  botões, e tem um × que o fecha até a frase mudar (o dono, 30/11/2026: "esse balão da msg em Branco tá ruim, precisa de
  uma forma de tirar ele ou fechar"). A cena em pé enche a largura da caixa (a largura do desenho arredonda para cima,
  até 240), e o fundo da caixa é escuro: no celular de 430 px, os 200 de antes deixavam uma faixa verde de cada lado. Preso embaixo da cena, o painel largo e baixo do
  bichinho (`petTallUnderHtml`): o nome, o nível, a barra da experiência e o talento numa linha, e as quatro barras lado a
  lado; ele é da cena (escuro nos dois temas). No computador, nada fica por cima: a cena fica sozinha na coluna da
  esquerda, no tamanho dela, e o lugar, a defesa, a hora, as moedas, o bichinho e os botões vão para o cartão do lado
  (`petTallSideHtml`, `#pet-side`), em cima dos cuidados. Ao tocar outro bichinho, na expedição e na Arena, a cena volta
  para o arranjo de sempre.

- **Os baús do ateliê** (03/12/2026; o dono: "a parte do baú precisa de ícones dos baús de 80 e 100, tá sem apelo
  visual, vamos criar de 120, 140"). A identidade vem do ateliê da Mestra Agulha: é o baú da costureira, e cada um sobe de
  tamanho e de material, para que se leia "maior e melhor" antes do número. O de 80 é de tábua, de tampa reta, com as cintas
  de ferro e a fita rosa da barraca; o de 100, de tampa redonda, com as cintas e a fechadura de ouro; o de 120, de madeira cor
  de vinho, com as cintas e as cantoneiras de prata e o laço de fita azul amarrado em cima (a fita é do ateliê); o de 140, de
  veludo roxo capitonê (os botões em losango), com a moldura de ouro, a pedra turquesa na fechadura e o brilho em volta.
  Todos têm o contorno quase preto puxando o tom, a luz de cima e da esquerda (a coluna da esquerda e a beira da tampa um tom
  acima; a direita e a fresta, um abaixo) e a fechadura no meio, sobre a fresta. Pintados uma vez (`petChestImg`).
  O botão "Abrir baú" do Equipamento mostra o baú que a conta tem (03/12/2026, o dono: "no botão de abrir baú precisa
  por a arte do baú atual da pessoa"), em 24 px (`petChestOf(p.chest_cap)`). Quem não comprou nenhum tem o de 60, o de
  começo: tábua mais escura e ferro, sem fita, menor que o de 80.
- **O que fica em volta: as auras e as asas** (03/12/2026; o dono: "coisas que não modifica no personagem diretamente,
  exemplo auras em volta dele, ou asas espectrais"; aprovado com "toca aí"). A lore está em
  `docs/bichinho-lore/itens/em-volta.md`. Cinco à venda no ateliê, no tipo `aura` ("Em volta": um lugar só, junto com o
  rastro): a Brasa mansa (o anel de chamas baixas no chão), o Anel de bolhas (cinco bolhas em órbita na barriga), o Pó de
  estrela (quatro estrelas lilás em espiral, com o anel de pó no chão), as Asas de fumaça e as Asas de luz. As regras:
  - **Fora do corpo, e nunca como a raridade.** A raridade já tem o seu jeito em volta dele (a faísca do raro, os
    pontinhos que **sobem** do épico e do lendário). A aura comprada **gira** ou **fica no chão**; a asa fica nas costas.
  - **A profundidade:** a metade de trás da órbita se pinta antes do corpo, e a da frente depois (`petAround(…, 'back')` e
    `'front'`, no desenho de cada bichinho da cena). As asas só atrás.
  - **A asa é uma forma cheia**, não um leque de penas soltas (a primeira versão lia como patas de aranha): a borda de
    cima sobe até a ponta e a de baixo recorta as penas (`petWing`). Rasterizada na meia-grade, com o contorno onde a forma
    acaba, a borda de cima clara (a luz) e as penas um tom abaixo; a de fumaça se esfarela embaixo e solta fiapos na ponta,
    a de luz pisca um brilho. Sai do ombro: o meio da asa em 58% da altura do corpo, e a envergadura em metade da altura.
    **Opaca**: a transparência somava nas bordas do meio pixel e fazia grade.
  - **O meio pixel preso à tela** (`petHalf`, `petSnap`): numa escala quebrada, o meio pixel cai entre
    dois pixels e a borda borrada vira grade. Desde 28/12/2026 a cena tem sempre um número par de pixels por unidade, e isso só acontece fora dela. Cada desenho de meia-grade (o rastro, a aura, a asa, os ícones)
    guarda a escala da tela antes (`c.petD`), e cada meio pixel ocupa 1 ou 2 pixels inteiros do aparelho.
  - **O ícone** (`petVeilImg`): a silhueta de um bichinho na tinta do visor com a aura ou as asas em volta, no
    quadradinho de 48; o anel encolhe para caber (`r` = 0,78). A vitrine tira a folha e o GIF (`--parte emvolta`).
  - **Os preços** (25 mil as duas auras simples, 40 mil o Pó de estrela, 60 mil e 80 mil as asas) são um gasto de verdade
    para quem guarda centenas de milhares.
  - **A segunda leva** (03/12/2026, o dono: "Pode aplicar e ir pra próxima leva"): os Tentáculos de sombra e da maré e as
    Raízes vivas (70, 70 e 50 mil), o Vagalume (35 mil), o Orbe guardião (45 mil) e o Halo de luz (55 mil). O tentáculo é um
    braço que sai **do chão**, nunca do corpo (`petTentacle`): o contorno, a luz na esquerda, a sombra na direita, as
    ventosas (ou os nós) no lado de dentro e a ponta que enrola; dois atrás, dos lados, e um baixo na frente. A raiz é o
    mesmo braço, mais grosso e lento, com o broto na ponta. O vagalume dá voltas na altura da cabeça com o risco de luz, e
    a luz dele é em cruz, nunca um quadrado (o primeiro rascunho tinha um quadrado cinza). O orbe boia ao lado do ombro. O
    halo é um anel fino, com a sombra só embaixo (o primeiro, de contorno inteiro, parecia uma rosca), e a metade de trás
    passa atrás da cabeça.
  - **O alto da cabeça de verdade:** cada espécie tem a sua altura. O halo e o vagalume pousam na ponta da cabeça que o esqueleto diz
    (`petRig.point`, `crest`), e não no alto da caixa. As asas
    seguem a altura do corpo, que já caía no ombro.
- **O ateliê vende só o rastro** (03/12/2026; o dono: "remove a parte de chapéu e tintas, nos novos bichinhos isso não ficou
  legal, quem comprou devolve dinheiro*5"). A tinta mudava o tom de um corpo que é desenhado à mão
  com a rampa dele, e o chapéu cobria a crista e os penachos, a silhueta deles. O que se vende para o visual daqui em diante
  fica fora do corpo (o rastro, a aura em volta dele e, um dia, outra cor de laço). O `paint` e o `hat` do
  `petart.sprite` e o desenho do chapéu de explorador nos achados da expedição ficaram no código, sem uso (veja "Os
  problemas conhecidos").

### O saco de Natal da expedição (24/12/2026)

- O dono: "Durante evento de natal o sacos de recompensa da expedição podiam ser saco de presente de natal".
- **O desenho** (`petGiftSack`, em `petnatal.js`, 24×22, a mesma tela da trouxinha): o saco vermelho e largo no chão, a barra de
  pelo branco, a corda de ouro e, na boca, um presente azul e a bengala doce. O vermelho é o do presente do chefão; o que separa
  os dois é a silhueta, redonda contra a caixa.
- **Onde:** no pino, no cartão do destino e na ficha, só na Semana do Natal (`PET_LOOT_ART.trouxa` escolhe). O brilho continua o
  do melhor que tem dentro. O ícone `trouxa` das listas não muda: ele quer dizer "expedição", não o prêmio.

### O Ladrão de Presentes (25/12/2026)

- **O desenho** (`petThiefArt`, em `petnatal.js`): esculpido em 40×40, maior que todo monstrinho: o pelo verde, o gorro torto, o
  casaco vermelho, os olhos amarelos e o saco nas costas. Dois quadros de passo e dois de provocação, com o saco no chão.
- **O destaque enquanto nada pega nele:** o escuro em volta, o facho de luz e a bolha de ouro, que pisca no último segundo e meio.
  Depois, os cinco quadrados vermelhos em cima dele são os acertos que faltam. Pego, os presentes voam.
- Com "reduzir movimento", ele e a bolha ficam parados.
- **O baú dele** (`petThiefChestArt`; o dono: "não faço a menor ideia se já encontrei e derrotei um ou não, precisa ficar um
  baú bem diferente dele"): a cara do ladrão virou a arca: a tampa é peluda e verde, com os olhos amarelos, os dentes na fresta e o
  gorro, e a caixa é de madeira, com a fita vermelha. Aberto, a tampa vira a gargalhada dele. Desde 28/12/2026 é pintura
  (`docs/cenas/itens/ladrao.png`). Fica ao lado do caixote, sempre aceso em ouro, e a etiqueta diz quantos sacos juntou (`×3`).
  No mapa, o pino do lugar mostra ele antes dos outros baús. Na ficha, o bloco dele vem primeiro, com a borda verde.

### O presente do primeiro Natal (24/12/2026)

- **O baú de presente** (`petXmasTrunk`, 34×32): a arca de tampa abaulada, e não a caixa dos outros presentes. O papel é vermelho
  de bolinhas, a fita é verde, e as quinas, o fecho e o laço são de ouro. A neve assenta na tampa. A fita verde o separa do
  presente do chefão, que é vermelho com ouro. O mesmo desenho vai no pino em 1:1, no aviso e no palco em 3 ou 4 vezes.
- **O palco** (`petXmasStage`): a noite em cinco azuis, os pinheiros mais altos nas beiras, o fio de luzinhas em cima e o chão de
  neve. O meio fica livre para o baú.
- **A abertura:** ele treme por 0,55 s, vem o clarão, e as doze armas saem em leque, uma a cada 0,05 s. A arma ganha aparece em
  cima do baú, em 2 vezes, com o feixe e as estrelas do lendário.
- **A janela de cada arma:** o papel de bolinhas na cor da build (azul no arcano, vermelho no golpe, verde no tanque), com a neve
  na beira. O ícone fica numa etiqueta creme: as armas escuras (a Adaga, o Garfo) sumiam direto no papel.

## 8. Efeitos (VFX)

- **As peças do golpe dos monstrinhos** (25/12/2026) são pinturas soltas, separadas do corpo: a mordida, a garra, a pancada, o
  respingo, a água, o fogo, os esporos, o choque, o gelo, a luz, a poeira, o som e as folhas. Mais duas servem a todos: a fumaça
  de quem cai e a chama do furioso. Cada uma tem quatro quadros (nasce, cheia, abre e some), e o cheio dura mais que o começo e
  o fim (`petMobs.beat`). As regras:
  - **A peça estoura no alvo, e não em quem bate.** É por ela que se vê onde doeu.
  - **A peça toma a cor do elemento de quem ataca.** A mordida, a garra e a pancada são brancas em todo elemento: são contato, e
    não magia.
  - **Uma peça serve a várias espécies.** O jeito vem do corpo e do salto. O Besouro e o Morcego dividem a mordida, e ninguém
    confunde os dois.
  - **O golpe que não tirou nada não estoura.** Quando a guarda segura tudo, o monstrinho salta e bate, e a peça não aparece.
  - Elas moram na camada leve de cima (`petLive`), e por isso correm a 30 quadros por segundo com a cena a 8.
- **As habilidades da build** (21/12/2026; a v2 dos talentos foi ao ar sem desenho, e o dono perguntou se estava "algo único e
  diferenciado pra ficar evidente quando está sendo usado"; sobre onde desenhar: "não seria o fato de ter uma animação única
  indiferente do lugar onde for usar?"; e sobre o tamanho: "Pode ser tudo meio grande mesmo"). **Um desenho só por
  habilidade, o mesmo em toda luta.** As lutas (a Arena, a defesa, a Reunião, o covil e os chefões, que usam as reprises da
  defesa e da Reunião) guardam o registro `skills` (`[hora, quem, a habilidade, quantos pegou, ...]`; o modo leva a hora em
  que acabou de verdade, e o Meteoro, o ponto da queda) e chamam `petAbilityLayer`, que só pergunta onde está cada um. Para
  uma habilidade nova: o desenho em `petMagic.skills`, o ladrilho em `icones` e o tempo em `PET_ABILITY`; nenhuma luta muda. O que
  se vê em cada uma está na [lore](bichinho-lore/magias/habilidades.md). As regras:
  - **Cada poder do Leque tem o seu desenho no alvo dele.** Na defesa, a chave do `petLive` leva o número do poder na leva. Com a chave
    só da hora e de quem soltou, a camada guardava o primeiro e descartava os outros (o dono, 24/12/2026: "não vejo mais que um poder
    das plantinha saindo"). Na Reunião, a luta grava em `replay.area` quem mais o poder pegou: cada alvo do Leque ganha o poder no pé
    dele, e o irmão que só estava perto, o acerto do elemento no corpo; nos do seu bichinho, cada um com o seu número (o dono,
    24/12/2026: "não dão hit em um único chefe, então deveria sim ver").
  - **O Meteoro avisa:** a sombra cresce no segundo antes, e quem anda rápido sai de baixo.
  - **A Carapaça racha com o tempo.** É por ela que se vê quanto falta.
  - Em toda habilidade, o ícone sobe em cima de quem soltou. O seu ganha o nome embaixo da cena, e a Arena diz na frase de baixo
    ("Lito soltou o brado!"). O tremor só no Meteoro, que é poder. Com "reduzir movimento", fica a marca parada, sem partícula nem tremor.
  - A vitrine: `scripts/bichinho_vitrine.py --parte habilidades` (as doze pelo mesmo `petAbilityLayer`, a folha e o GIF).
- **A arma em cena** (24/12/2026, o oitavo item; a lore em `docs/bichinho-lore/itens/armas.md`). É o golpe do chefão em ponto
  pequeno, e entra pela mesma camada das habilidades: as lutas passam `arms`, e a camada pergunta o ponto da regra (`spot`) e
  onde está quem ela pegou (`foes`). O nome, a frase, as cores e os tempos ficam em `PET_ARMS`, e o desenho, em `petMagic.arms`,
  com até quatro alturas: `floor` (embaixo de todos), `back` e `near` (em volta de quem usa) e `air` (por cima). A cor é a da
  arma; **onde há dano (o raio, o veneno e a mordida), é a do elemento do bichinho**. As regras:
  - **O Sumiço apaga aos poucos.** O corpo some em 0,12 s e volta em 0,15 s debaixo da fumaça das duas pontas (`petArmDim`, o mesmo nos
    três campos; de uma vez, piscava). Na luta dos chefões (24/12/2026, a Adaga o tira da mira), sumido: o chefão e as crias não se viram
    para ele, o laço do chamado e a mira do pulo o largam, e a aura, as asas, o rastro e o brilho dele param. **O golpe que sai do breu é o
    que se lê:** sem o véu de `PET_ON_BOSS.shot` e por cima do ícone da Adaga, com o número amarelo do crítico de sempre, sem efeito novo.
  - **Quem recebe mostra.** O gelo no pé, a raiz que cruza o corpo, a bolha do veneno, as estrelas no tonto: o efeito fica em quem levou
    enquanto dura.
  - O ícone da arma sobe em cima de quem usou, no tamanho simples (no Pisão não sobe: a marreta já está em cena). O seu ganha o nome
    embaixo da cena. Com mais de quatro na sala, o golpe dos outros vem a 65%: doze armas juntas cobriam a luta.
  - Nenhuma arma treme a cena (o tremor é do poder). Com "reduzir movimento", fica a marca parada. Na Arena, quem se atrapalha
    com a arma ganha a gota de suor e o bafo cinza (`petMagic.mark`, `slip`).
- **A opacidade do poder subiu de novo** (21/12/2026, o dono: "nos colocamos os poderes meio opaco e eu já não gostei muito,
  até pode subir um pouco mais a opacidade de novo"): no chefão, de 60% para 75% (`PET_ON_BOSS.power`); na Reunião, o seu de
  60% para 75% e o dos outros de 45% para 55%. O combo ficou como ele aprovou (60%).

- **O rastro** (redesenhado em 03/12/2026; o dono: "a parte do rastro precisa ser feito um capricho melhor, hoje elas não
  combinam mais com o novo estilo dos personagens (Taku, Dante, Leiteiro) e dos lugar (praça)"). Antes, cada rastro era um
  carimbo de um pixel da cena, de cor chapada, sem contorno, todos na mesma linha do pé e na mesma idade: lia como uma fila
  de pontinhos ao lado de um personagem de 48 px. As regras de agora:
  - **A meia-grade.** O rastro se pinta com o pixel dos personagens novos (48 numa caixa de 24): cada pixel do desenho mede
    meio pixel da cena (`petTrailDraw`, que arredonda para a meia-grade e nunca borra). A cena e a camada dos efeitos têm
    2, 4 ou 6 pixels por unidade, então o meio pixel é sempre inteiro.
  - **O desenho de cada um** (`PET_TRAIL_ART`, `PET_TRAIL_PAL`): o contorno puxando o tom, a luz de cima e da esquerda (o
    pixel claro no alto à esquerda, o escuro embaixo à direita) e um brilho só. As estrelas são o brilho de quatro pontas
    em três tamanhos, que pisca; o coração, com o reflexo; a bolha, translúcida, que estoura em quatro gotinhas; a folha, em
    dois quadros (deitada e de lado), que roda, cai e assenta no chão, e uma em cada quatro é dourada; as fagulhas, três brasas
    que esfriam do branco ao vermelho escuro (`PET_TRAIL_HOT`); a nota, a colcheia ou a dupla, em onda; o arco-íris vira uma
    fita de seis cores em onda que emenda de um passo para o outro e afina de fora para dentro; a pegada, a pata. O rastro do
    chefão de evento (`rastro_chefao`), que não tinha desenho, é a chama de ouro com a ponta vermelha da coroa. Os três das
    botas lendárias ganharam a meia-grade também: a poça com a onda que abre e a gota; o vento em curva e a folha que rodopia;
    o estalo com contorno e o eco em arco rente ao chão.
  - **Cada marca tem a vida dela** (`s`, de 0 a 1, fixo por marca: o lado, o balanço, a altura e a cor), e nada sai em fila
    nem na mesma linha do pé. **Os três tempos:** nasce num estalo (o desenho pequeno no primeiro quadro), vive subindo ou
    caindo com o balanço, e some encolhendo para o desenho pequeno e apagando no último meio segundo (`petTrailAlpha`). Dura
    16 quadros (2 s) a 8 por segundo, na cena; para com "reduzir movimento".
  - **O ícone da loja é o próprio rastro** (`petTrailImg`): três marcas em idades diferentes no quadradinho de 48 do baú e
    dos únicos, no lugar do glifo de uma cor. A vitrine (`bichinho_vitrine.py --parte rastros`) tira a folha e o GIF a 8
    quadros por segundo.

- **Três tempos:** a antecipação (junta a força), o impacto (o pico: o clarão, o maior tamanho, o tremor) e a
  dissipação (some devagar, em partículas que perdem o tamanho e a cor). O golpe rápido pode pular a antecipação; o
  poder grande não (1,3 s).
- **O desenho do elemento em todo efeito:** a bola de fogo com fagulhas, a gota com o brilho, a folha girando, o raio
  que acende de uma vez, a bola de sombra com fumaça, a pedra em arco (`petMagic.shot`, `hit`, `cast` e
  `mark`). As cores vêm de `PET_EL`.
- **O suco (*juice*) com medida:** o tremor e o clarão da cena (`PET_SCREEN`, `petScreen`) só no poder e no combo, mais
  fortes no combo. Efeito em toda ação cansa e esconde o que importa.
- **Os três tempos a 8 quadros por segundo** (23/11/2026, a reforma dos poderes, com a referência do pixelfx): o poder
  dura 1,3 s (uns 11 quadros) e o combo 1,6 s (uns 13). A antecipação é o `petCharge` (0,35 s antes: os riscos do
  elemento correm para ele, o anel no chão fecha e a bola de luz cresce em cima da cabeça). O impacto ocupa os dois
  primeiros quadros: o clarão (`petFlare`: o miolo branco, a borda do elemento e a cruz de luz, nunca menos que um quadro
  inteiro, senão some entre um quadro e o outro) e a onda de choque no chão (`petShock`), que abre rápido, assenta,
  afina e esfria do branco ao escuro do elemento. O corpo do poder vem depois, e a dissipação ocupa os últimos 25% a 30%.
- **A forma some em pontilhado** (`petFade`, o Bayer de 4×4 em 16 níveis): a coluna, a onda, os ramos, as pedras.
- **A luz, a fumaça e a sombra são translúcidas** (24/11/2026, o dono, vendo a segunda versão: "ainda longe da referência
  enviada, no número de riqueza de partícula, movimento, luz / translúcidez e sombra"). Isto muda a regra de antes (o
  efeito sem transparência): a luz do efeito é um brilho suave somado ao que está embaixo (`petHalo`, o degradê radial em
  `lighter`), a fumaça e a poeira são discos translúcidos com volume (a sombra embaixo à direita, o corpo e a luz em cima
  à esquerda) e o que está no ar deixa a sombra no chão (`petShade`: a pedrinha, o olho da Maldição, a bola do Plasma).
  O pixel continua inteiro: nada de desfoque nem de escala quebrada.
- **As partículas** (`petParts`, 24/11/2026): cada poder solta as dele, em emissores (`FLY` e `SPARKLE`, no `petmagic.js`; são pintadas e tomam a cor da matéria), e o caminho de cada uma é conta (o arrasto, o peso e o chão, sorteados pela semente), não
  simulação: a reprise, a vitrine e o quadro pulado dão sempre o mesmo desenho. Os tipos (`PET_PART`): a faísca (o risco
  na direção em que voa, que para no chão), a brasa (pisca subindo), a labareda solta (encolhe e esfria pela rampa), a
  fumaça e a poeira (translúcidas, crescem), o ponto de luz (com o rastro e o brilhinho), a estrelinha, a pedrinha (com a
  face da luz e a sombra no chão), a gota (e o pinguinho no chão), a folha (vira caindo) e o que é puxado para o meio
  (`inward`, a força que se junta no começo do combo e o redemoinho do Abismo). A referência é o pilar de fogo do pixelfx:
  70 faíscas, 60 grãos e 14 fumaças só no estouro.
- **O movimento: a camada dos efeitos a 30 quadros por segundo** (`petLive`, `#pet-fxl`, 24/11/2026). A cena anda a 8
  quadros por segundo, que é o ritmo do sprite e da vida à toa (`petStep` anda a cada desenho, então a cena não pode
  desenhar mais vezes). O poder e o combo da defesa e da vida à toa se pintam numa tela transparente por cima dela, do
  mesmo tamanho, a uns 30 quadros por segundo e só enquanto há um na tela; com "reduzir movimento", nada vai para a
  camada e o efeito se pinta na cena, como antes. A arena da luta já andava com o relógio contínuo. A vitrine dos poderes e
  dos combos sai a 24 quadros por segundo, a camada de verdade.
  **O golpe de todo dia também vai na camada** (03/12/2026; o dono: "mesmo quando tem imune a sombra o golpe de fogo do
  leiteiro não aparece"). Ele voa em 0,25 s e acerta em 0,15 s: a 8 quadros por segundo, eram dois quadros de voo e um
  de acerto, e na Praça em pé (o voo de uns 90 px, o triplo dos lugares baixos) a bola pulava uns 45 px de um quadro
  para o outro e virava um piscar. Quem bate pouco, como o Leiteiro, sumia. Na camada são de 4 a 6 quadros por golpe,
  por cima do escuro da noite e do tempo. A regra: **efeito de menos de meio segundo vai na camada**, porque a 8 quadros
  ele não chega a ser visto. O rastro do golpe usa um passo fixo em pixels na direção do voo (`petShotBack`, 1,5 px por
  gota), e não uma fração da distância, que espalhava as gotas no voo longo.
  **A camada tem a densidade da cena** (`petSceneDensity`, 03/12/2026). Desde 02/12/2026 a cena se pinta com mais de um
  pixel da tela por unidade, e `petLiveFrame` desenhava sem essa escala: o poder, o combo e o golpe saíam
  encolhidos no canto de cima, e o dono via "o poder do Leiteiro não aparece". Tela nova que recebe desenho em
  coordenadas da cena aplica a densidade dela antes de desenhar.
  **O clarão do acerto pisca e descansa** (`petHitFlash`, 03/12/2026). O corpo branco durava
  0,1 s depois de cada golpe; com o Taku batendo umas 17 vezes por segundo, um clarão emendava no outro, e a Sombra
  Faminta virou uma silhueta branca o tempo todo ("continua saindo errado"). Agora é um quadro de clarão e 0,6 s de
  descanso, por alvo: o golpe continua se sentindo, e o desenho continua à vista. Vale para o chefão de evento, os chefões
  do caminho e os monstrinhos.
- **A cor esfria com a vida** (a rampa `petHot`: o branco, o claro, a cor e a sombra do elemento): as faíscas
  (`petSparks`, que saem do ponto, caem com o peso ou sobem, com `g` negativo, e deixam um rastro um tom mais frio), o
  chão queimado da Labareda (do amarelo ao marrom) e a própria coluna de fogo, que começa branca no miolo e termina
  vermelha, soltando a fumaça. Cada partícula tem a vida dela (`petN`, fixo por partícula): nada sai em fila.
- **Sem forma fechada** (23/11/2026, o dono, vendo a primeira versão: "tô achando esse refactory visual muito geométrico
  ainda parece o que tínhamos antes"). Os efeitos que se leem como magia não têm elipse perfeita nem coluna reta: a borda
  ondula com o ruído (`petNoise`), cada linha tem a largura dela de cada lado (`petPool` nas poças e manchas, e a coluna
  da Labareda pixel a pixel), o anel de choque se quebra em pedaços e é mais grosso na metade de cá (`petRing` com
  `brk`), a faísca é um risco na direção em que anda, não um ponto, e o efeito acende o que está em volta (`petHalo`:
  o brilho suave; a primeira versão, em degraus, virava um alvo de anéis). O fogo é feito
  como no pilar de fogo da referência: oito tons do miolo para fora pela distância ao meio, os fios mais quentes torcendo
  por dentro, os pulsos que sobem, a borda rasgada (o tom mais de fora cai em metade dos pixels), o meio que balança com
  a altura, as línguas da coroa e as rachaduras acesas no chão, que esfriam em fuligem.
- **Os poderes, um por um** (o que mudou em 23/11/2026): a Estrela virou a estrela de quatro pontas (`petStar4`), que abre
  no clarão, encolhe e solta o pó de estrela, com os dois anéis; a Labareda ganhou o clarão, a terra que esfria, as
  brasas e a fumaça no fim; a Onda deixou de ser um morro azul e virou onda (a frente em pé, as costas descendo, a crista
  de espuma enrolando para a frente e a quebra em espuma); o Cipó trocou as bolinhas da ponta (pareciam pirulitos) por
  folhas dos dois lados e o broto em ponta, com a terra que espirra e as folhas caindo; a Corrente não tem mais quadro
  vazio enquanto cai (grossa no clarão, piscando no fim) e deixa o chão queimado e os estalos correndo; a Maldição ganhou
  o círculo de runas, as mãos com a borda da luz e o olho que abre, olha e fecha, mais perto do poço; o Tremor ganhou as
  faces de luz e de sombra nas pedras, as lascas que pulam e a poeira atrás.
- **O combo tem a cara dele** (23/11/2026, o dono: "queria que o combo mudasse visualmente"). Antes eram os dois
  poderes um em cima do outro, e o Vapor era fogo e onda juntos. Agora todo combo abre igual, que é o que diz "combo"
  de relance (`meet`, no `petmagic.js`: as duas bolas das cores giram para o meio em cima do círculo de runas, que fecha; no
  encontro, o clarão e os dois anéis, um de cada cor), e o resto é o desenho do par (`petMagic.combo`), que conta o nome e a
  regra dele (`petpower._PAIRS`). A identidade é o nome: o desenho responde a ele.
  | Par | Combo | O desenho |
  |---|---|---|
  | brasa + mare | Vapor | o chão quente ferve e solta os bolos de vapor, do chão para cima, com os fiapos e as gotas |
  | brasa + folha | Incêndio | a fileira de línguas de fogo (`petTongue`) sobre os galhos e o chão queimado |
  | brasa + raio | Plasma | a bola de plasma que incha com os arcos na borda e estoura no anel grande |
  | brasa + sombra | Fogo-fátuo | as chamas de alma, roxas com o coração laranja, rodando em volta da marca escura |
  | brasa + rocha | Magma | a casca preta rachada, com as rachaduras acesas pulsando, a boca que borbulha e as pedras em brasa |
  | folha + mare | Pântano | a lama verde, os juncos com a ponta marrom, as folhas redondas e as bolhas |
  | folha + raio | Espinho elétrico | o Cipó, com o raio correndo de ponta a ponta |
  | folha + sombra | Espinheiro | os galhos quase pretos em arco, com os espinhos claros |
  | folha + rocha | Muralha | os blocos de pedra que sobem do meio para os lados, com a raiz enrolada |
  | raio + mare | Choque d'água | a poça, com os raios correndo do meio até a beira |
  | mare + sombra | Abismo | o redemoinho que gira e puxa, da espuma azul ao preto do fundo |
  | rocha + mare | Lamaçal | a coroa de gotas de lama, a poça molhada e a casca rachada nas beiras |
  | raio + sombra | Eclipse | o sol preto no alto com a coroa piscando, a sombra no chão e os raios que caem dele |
  | rocha + raio | Ímã | a pedra que flutua, as linhas de força tracejadas andando para dentro, as lascas puxadas e o baque |
  | rocha + sombra | Cripta | as lápides que sobem com a runa roxa acesa, e as almas escapando |
  | dois iguais | Ressonância | o poder maior, o eco que bate de novo em pontilhado e três anéis de vibração |
  | com a luz | Estrela cadente | a estrela cai do alto com o rastro na cor do outro, bate e o poder do outro sai maior (sem a abertura) |
  O tremor e o clarão da cena também vêm do par quando ele pede (`PET_COMBO_SCREEN`: o Eclipse escurece, o Plasma
  clareia, a Muralha treme mais); os outros usam os do elemento, mais fortes. Os feixes de quem soltou junto e o nome
  embaixo da cena (`petBanner`) continuam.
- **O tempero do arcano no poder** (24/11/2026, o dono: "nada deve ser só visual, o visual deve refletir o real"). Quem
  pende para o arcano solta o poder com uma parte do efeito do segundo elemento (`petpower.spiced`), e a reprise diz qual
  entrou (o `segundo` de `powers_log` na defesa e de `R.powers` na arena; null quando não entrou). O desenho mostra só
  isso, e na medida do que entra: o segundo vai **na beira do estouro, nunca no miolo** (o poder continua lendo como o do
  elemento dele) e cresce com a fração (`PET_SPICE`, o espelho de `petpower.SPICE` e `petarena.SPICE`/`SPICE_EL`: 50% na
  defesa, 25% na arena, 5% com a brasa de segundo na arena). Com A = fração / 0,5: as formas na beira são 4 × A (4, 2 ou
  nenhuma), as partículas e a luz vão na mesma conta, e o anel de choque na cor do segundo só aparece de 25% para cima.
  Na carga (`petCharge`), uma parte dos dez riscos é do segundo (5, 2 ou nenhum). A assinatura de cada um
  (`RIM` e `spice`, no `petmagic.js`): a brasa, as línguas de fogo e as brasas subindo; a maré, as poças molhadas e a coroa de gotas; a
  folha, os brotos que furam o chão (`petSprout`) e as folhas soltas; o raio, os estalos na beira e o salto da Corrente
  até quem levou; a sombra, as mãos de fumaça roxa e as almas; a rocha, as lascas que pulam do chão (`petShard`) e as
  pedrinhas; a luz, o pó de estrela. As formas somem no pontilhado (`petFade`); as partículas e a luz, sozinhas. Sem o
  tempero, o poder sai igual, pixel a pixel. O efeito de estado no alvo já vinha das marcas reais (`petMagic.mark`).
- **O efeito também é pixel:** sem desfoque, sem transparência em degradê fino (o sumiço é o pontilhado do `petFade`). A transparência vale para a sombra de
  contato, o halo de luz (em degraus de elipse, como a luz do bichinho), a névoa e a coisa que passa na frente do seu
  (inteira, de uma vez).
- **O poder, o combo e o golpe no chefão saem menores e meio transparentes** (03/12/2026; o dono: "Combo pode parecer
  mais transparente, um pouco menor sim"; 04/12/2026: "O que acho que precisa de transparência talvez seja o golpe normal
  ou na defesa ainda, porque o combo em chefe me pareceu bom de transparência do jeito que tá"). Com um time forte sai um
  combo a cada 1,2 s, e o desenho dele (o Abismo, a nuvem escura) ficava no meio do corpo: o Kraken do covil sumia atrás
  dele quase o tempo todo. Quando o alvo é um chefão, o efeito inteiro passa por um véu (`petVeil`: pinta numa tela à parte
  e põe na cena com uma opacidade só, de uma vez, como a coisa que passa na frente do seu) e a escala cai (`PET_ON_BOSS`).
  Os chefões são o de evento, o chamado, a Rainha, um irmão da Reunião (o `px < 0` do registro) e, desde 04/12, o chefão
  do lugar, que anda no caminho da defesa (o `hops[0]` do registro é um `m.boss`).
  - O combo fica a 80% da escala e 60% de opacidade (o dono achou bom; não mexer sem ele).
  - O poder fica a 85% da escala e 75% de opacidade (era 70% até 04/12, 60% até 21/12; veja "A opacidade do poder subiu de novo").
  - O golpe de todo dia (o tiro que voa e o acerto) fica a 65% de opacidade. Antes ele não tinha véu, e uma rajada de seis
    postos virava uma mancha no meio do corpo.
  - No chefão do lugar, a escala do poder e do combo cai mais 20% (`PET_ON_BOSS.small`), porque o corpo dele tem a metade
    do de evento. Antes ele levava o poder cheio, que cobria o corpo inteiro: o quanto o efeito muda a cor do corpo caiu de
    uns 40% para uns 20% na rajada medida.
  - Na Reunião, a escala já era menor e só entra o véu. Nos monstrinhos do caminho, nada muda: lá o efeito é a leitura do
    acerto.
- **O acerto se espalha pelo corpo do chefão** (04/12/2026; o dono: "Os golpes podem não sair exatamente bem um em cima
  do outro? Exemplo bater um pouco deslocado do centro pra evitar de ter muito overlap de poder no mesmo lugar?"). Cada
  golpe, poder e combo que acerta um chefão bate num ponto do corpo, não no meio (`petSpread`, com os atalhos
  `petEventSpread`, `petBroSpread`, `petTrackSpread` e o `spreadL` da Reunião solta).
  - O ponto vem da semente do golpe: a hora e quem soltou (`petHitSeed`). Ele fica guardado, então é o mesmo em todos os
    quadros e na camada dos efeitos (`petLive`), e o número do dano vai junto.
  - O ponto cai sempre dentro da silhueta: o pixel e mais 2 px em volta, no corpo parado da fase 1. Ele vai até 30% da
    largura e 22% da altura do corpo a partir do meio de antes (`PET_SPREAD`). Fora do corpo, ele volta para perto do
    meio, em quatro passos.
  - Na Rainha do cerco, que não tem uma tela só, vale a caixa do corpo, sem a silhueta. Na luta solta ela é uma tela só
    (`petQueenCv`), e o `spreadL` usa a silhueta dela.
  - Nos monstrinhos do caminho, nada muda: o poder é em área, e o lugar dele é o do acerto. Numa rodada medida de seis
    bichinhos, dois poderes caíram juntos (a menos de 0,6 s e 8% do caminho) só 2 vezes em 30.
- **O clarão do golpe pinta só o corpo, a 45%** (19/11/2026; a medida é de 26/12/2026). A sombra de contato e a poça no chão ficam como
  estão. Com o corpo grande e pintado, o branco cheio ofuscava a cena e escondia a pose.
- **O protegido e a bolha** (19/11/2026, a regra do nível 1000 em `docs/bichinho-imunes.md`): o monstrinho que não
  sente o próprio elemento anda dentro de uma bolha na cor do elemento a que ele é imune (`bubble`, no `petmonsters.js`).
  Ela abraça o corpo inteiro (o tamanho do monstrinho, mais três unidades), com o miolo clarinho atrás dele (20%), o anel
  na frente com a luz de cima e da esquerda, o brilho em cima à esquerda e a borda escura só na metade de baixo e da
  direita, que é o que a deixa ler no chão de neve do Pico. Ela não pode lembrar a casca do blindado (a
  placa cinza em cima), o pisca do esquivo nem os efeitos de status (que ficam em cima da cabeça): por isso é o corpo
  todo dentro de uma forma, e não uma marca. Um brilho corre pelo alto do anel a cada 4 s (parado com "reduzir
  movimento"). Desde 25/12/2026 ela é feita no pixel da pintura, como o monstrinho. Testamos o contorno do recorte
  (some na neve com o raio e a rocha; o duplo parece "selecionado") e o anel tracejado (parece frágil): a bolha cheia
  com a borda escura venceu.
- **O golpe que não pega (o acerto de `flag` 10):** o golpe comum voa como sempre e, no lugar do acerto, bate na bolha
  no lado virado para quem atirou: o anel acende (branco em cima, a borda escura em volta) por 0,2 s, a estrela de
  quatro pontas com a borda escura do elemento e o miolo branco fica 0,3 s, e três faíscas espirram para fora caindo um
  pouco (`petSealTink`). Sem número e sem o clarão branco do corpo (ele não apanhou). O poder, a faísca que salta e o
  espinho não voam: só batem. O servidor manda o tipo do acerto segurado na sexta posição do tiro. Com "reduzir
  movimento", fica a estrela, sem as faíscas. O erro (`flag` 3) continua o sopro branco em cima: um é "não acertou",
  o outro é "acertou e não pegou".
- **O que entra ou sai sem esticar o pixel:** a gosma que se levanta da poça e a Gosmatriz que afunda nela são o mesmo
  desenho, recortado na linha do chão e subindo ou descendo, nunca ampliado ou achatado (o que daria pixels de tamanhos
  diferentes).

- **O momento de cada chefão** (23/11/2026; o dono: "hoje eles tão um saco de pancada"; a regra em
  `docs/bichinho-chefoes-momentos.md` e `petdefense.MOMENTS`): de 30 em 30 s o chefão do campo faz a coisa dele, e os três
  tempos são **os mesmos para os doze**, para a pessoa aprender uma vez: o **aviso** (1 s antes: o "!" amarelo com o
  contorno escuro em cima da cabeça, nunca atrás da faixa da vida, e a pose de antecipação), o **momento** (o desenho de
  cada um) e a **janela de cansado** (ele baixa 2 px, para de flutuar e sua: as gotas azuis caindo dos dois lados da
  cabeça). O nome do momento ("Tempestade!") e o "Cansado: leva 50% a mais" saem na linha de baixo da cena (`petBanner`),
  sem tremor: o suco fica no poder e no combo. O código: `petMomentAt` lê `replay.moments`, `PET_MOMENT_FX[chave]` tem o
  `body` (o corpo no lugar do de sempre: sumir, afundar, apagar), o `over` (por cima dele), o `ground` (no chão, por cima
  das coisas do pé dele) e o `scene` (a cena inteira, por cima dos bichinhos); `PET_MOMENT_STRIKE` é o golpe em cada
  posto (`boss_log` com "momento"). As medidas saem do que está pintado na tela do chefão (`petOpaqueBox`), não da tela
  com a folga em volta: a casca do Golem pela tela inteira cobria meia cena.
  | Chefão | O momento na cena |
  |---|---|
  | Ave-trovão | sobe e some; a sombra dela (o corpo e as asas) corre no chão; o raio cai do alto da cena no posto, com o anel no chão antes e a fumaça depois; na janela, desce |
  | Grifo | dois anéis de traços brancos com a sombra azul embaixo, girando em sentidos contrários; a rajada no posto (as linhas de vento nos olhos) |
  | Escorpião-rei | afunda cortado no chão; o montinho de areia (com o contorno escuro) anda até quem ele vai picar; no tempo, o ferrão sai debaixo dele (e o veneno de sempre); na resposta, é arrancado depressa, com a areia voando |
  | Dragão de Brasa | o peito aceso e as brasas subindo; a bola de fogo da boca no posto (o mesmo sopro) e o chamuscado; na janela, a fumaça cinza sem fôlego |
  | Golem Colossal | a casca de pedra fecha de baixo para cima (três tons, a luz em cima e à esquerda, as juntas), uma rachadura com a brasa de dentro por combo, e o estouro em pedaços com o peso na resposta; no tempo, abre de cima para baixo |
  | Mamute de gelo | a nevasca na cena inteira (o branco que embaça e os flocos de dois tamanhos); no posto lento, a geada no pé e o floco girando em cima |
  | Kraken | some na nuvem de tinta (o corpo apagado embaixo); cada combo afina a nuvem, e ela se espalha no fim |
  | Sapo-rei | a língua estica, gruda e volta com o bichinho na ponta; ele some do posto (`D.gulp`) até ser cuspido, e a papada rosa balança. Na luta solta, desde 08/12/2026, o momento engole com o mesmo desenho do golpe da lore (a seguir, "A língua e a lama do Sapo-rei na luta solta") |
  | Sombra Faminta | o apagão de uma vez (sem desvanecer) com os olhos dela acesos, e a luz volta devagar; no posto, a sombra nos olhos |
  | Devorador | a boca aberta puxa as faíscas lilases para dentro e fecha um anel em cada combo que come |
  | Ent Ancião | as raízes (claras, com a sombra embaixo e o broto na ponta) correm do pé pelo chão; cortadas, se partem em lascas; no tempo, voltam para o pé |
  | Gosmatriz | a ninhada (as gosmas do caminho) e a bolha de gelatina em volta dela, que treme |
  A Rainha das Doze usa o momento da forma que veste. No cerco, só com o que vai por cima (o corpo dela não some nem
  afunda). Na luta solta (o chefão de evento, desde 07/12/2026), o mesmo desenho anda com o corpo; o que muda está na seção
  8, "O chefão de evento na luta solta". Lá, ela some, afunda e apaga como o filho da forma (o `body` do momento recebe a
  tela dela), porque luta como ele.

- **O golpe que tira vida** (30/11/2026; o dono: "Desenha mas usa de inspiração esse repositório aqui:
  https://github.com/patch-gg/pixelfx aprende com ele como fazer e depois adota prós chefão"; a regra em
  `docs/bichinho-chefoes-golpe.md`). O código é `petBossStrikeDraw` (chamado em `petDefenseDraw` quando a reprise tem
  `boss_strike`; a Rainha continua no `petQueenArcane`). As regras que vieram do pixelfx e valem para todo efeito novo:
  - **O golpe é uma cadeia de deixas**, como os "moves" de lá (carga → entrega → estouro): cada pedaço é um desenho
    pequeno que se reaproveita (`petStrikeGather`, a entrega de cada chefão, `petPowerFx`), e não um desenho só que faz
    tudo.
  - **O acerto cai na hora da regra.** A reprise sabe a hora da mordida (`bites`); a entrega começa `lead` antes
    (`PET_BOSS_MOVES`), para o número, a barra e o estouro caírem no mesmo quadro. "O acerto fora de hora se acerta
    mudando a chave do acerto para a constante do próprio efeito, não para um tempo de olho." A pose de golpe do chefão
    (`atk` 2) vem quando ele solta, não quando acerta (`D.strikeLead`).
  - **A carga acelera chegando e pulsa antes de soltar:** os riscos correm para o ponto cada vez mais depressa (a
    distância cai com o quadrado do tempo, o risco estica), a bola cresce e bate duas vezes (o floco da nova de gelo
    deles), com a luz em volta. O quadro do estouro é branco por inteiro (`petFlare`, pelo menos um quadro da cena).
  - **A onda no chão é a metade de cá** de uma elipse achatada (`PET_WAVE_SY` 0,42): a de lá passaria por cima dele. A
    beira da frente é branca e quente, o resto esfria pela rampa do elemento e fica ralo no pontilhado de 4×4 (o alfa
    vira o limiar do Bayer, como o `dot` deles), com a borda escura do lado de fora para ler em neve e em areia
    (`petWaveBand`). Ela abre com a desaceleração cúbica (`petWaveR`), e quem está mais longe apanha depois: a hora de
    cada um sai da conta inversa (`petWaveAt`), e a mordida espera a beira chegar (`D.biteLag`). A faixa fica no chão,
    embaixo dos bichinhos; o que ela levanta (`PET_WAVE_BITS`, pelo elemento: fogo, gotas, folhas, faíscas, fumaça,
    pedrinhas) vai na camada dos efeitos, por cima.
  - **O acerto cai no meio do corpo de quem apanha** (03/12/2026): o `petDefEventPoint` devolve o "pé" do chefão como o
    de um monstrinho (o golpe acerta 8 acima dele), e esse pé sai do meio do corpo de cada um (`petChiefs.waist`, a metade da altura da
    pintura). Era o pé menos 18 para todos,
    e nos altos o golpe, o poder e o combo caíam no chão. Conferido sobre o desenho de cada um, com o retângulo pintado
    (`petOpaqueBox`) ao lado. A Reunião continua no `petReuHit` (o pé menos 10), no tamanho menor dela.
  - **Um acerto precisa de um corpo que reage:** o clarão de um quadro no alvo, o anel no pé, as faíscas que caem
    (`petStrikeHit`) e o pedaço da vida que some fica branco um instante na barra antes de sumir (`petSurvivalDraw`).
  A tabela abaixo é a de 30/11/2026; desde 04/12/2026 o golpe de cada um é o da regra seguinte ("O golpe de cada chefão,
  o mesmo no covil e na Reunião"), e o poder do elemento no alvo saiu: o estouro é o de cada chefão.
  | Chefão | O golpe |
  |---|---|
  | Dragão de Brasa | a bola de fogo da boca (o sopro de sempre) e a Labareda no alvo; antes, a boca acende |
  | Ave-trovão | a carga de raio na crista e o raio de sempre até o alvo, com a Corrente |
  | Escorpião-rei | o veneno do ferrão (o de sempre), com a luz acendendo antes, e a Labareda no alvo |
  | Sapo-rei | a carga verde na boca, a língua que estica (com a barriga, em três tons), estala no alvo espirrando baba e volta |
  | Ent Ancião | a raiz corre por baixo do chão do pé dele até o alvo, com a terra pulando na ponta e os brotos, e o Cipó fura ali |
  | Mamute de gelo | o jato de água gelada da tromba, em arco, com a ponta de espuma e as gotas que se soltam, e a Onda no alvo |
  | Os seis da onda | a carga no meio do corpo, o quadro branco, e a onda no chão no elemento dele (a Gosmatriz sem elemento, perolada) |
  - **O Golpe firme quebrou** (`boss_log` "interrompido"): a estrela dourada na cabeça de quem quebrou e o risco dourado
    que sobe até a boca do chefão, chegando quando ele ia soltar; a bola estoura (`petStrikeFizzle`: o clarão dourado, as
    lascas que caem apagando, o anel que racha e a fumacinha) e a entrega não sai. O "quebrou!" continua em cima dele.
  - **Quem cai e volta** (`post_out`): no baque, o clarão cinza e a poeira para os lados; deitado, as estrelinhas tontas
    rodando em cima (as de lá mais apagadas) e o relógio no chão, um anel cinza que acende em dourado até a volta, com os
    segundos do lado (`petDownFx`). Meio segundo antes de voltar, a coluna de luz desce até ele (só 40 px, para não passar
    por cima do chefão); na volta, o clarão, o anel dourado no pé e as estrelinhas subindo (`petRiseFx`).
  - **No encontro**, o ícone `numso` (a seta que desce num bichinho) e o `onda` (os arcos sobre três).

- **O golpe de cada chefão, o mesmo no covil e na Reunião** (04/12/2026; o dono, vendo a Reunião solta: "os golpes dos
  chefes precisam ser especiais visualmente também, indiferente de onde tá sendo a batalha se é do covil de evento ou do
  trio. Manda o agente de arte trabalhar olhando o que é o golpe e consultando o https://github.com/patch-gg/pixelfx de
  referência"; e o rumo: "grande chance de esse modelo estilo arena ser nosso modelo final pra todos chefe, tanto covil
  quanto de evento"). Antes, o covil desenhava o golpe em três pedaços que não conversavam (o ataque de longe de
  `PET_BOSS_SKILL`, a entrega de `PET_BOSS_STRIKE` e o poder do elemento no alvo), e a Reunião, em outros (os riscos
  genéricos do sopro e das raízes, a onda roxa da tinta, o anel de geada no pisão do Golem): quem dividia a regra dividia
  o desenho. Agora cada chefão tem um golpe, o da identidade dele, numa função só, chamada pelos dois lugares no tamanho
  de cada cena. As regras:
  - **O código:** `PET_BOSS_MOVES[chave]` (`kind`, o golpe da regra; `early`, quando a carga começa; `lead`, quando ele
    solta; `len`, quanto fica; `area`, se no covil é a onda em todos) com `draw(c, o, T, q, tk, layer)`. `petBossO` monta
    quem solta (o pé, o tamanho, a fase, o lado, o ponto da pintura de onde sai, `petChiefs.muzzle`, o achatado do chão e
    a escala `s`: perto de 1 no covil e de 0,55 na Reunião); `T` são os alvos (o pé, o meio do corpo, o principal e a hora
    em que a onda chega em cada um, `petBossAim`); `q` é o segundo em relação à hora da regra (a carga é negativa). As
    camadas: `floor` (a marca no chão embaixo de quem apanha), `far` e `ground` (a metade de lá e a de cá da onda) e `air`
    (o resto, na camada dos efeitos, `petLive`, andando com quem apanha na Reunião). `petBossMoveDraw` escolhe a camada e,
    com "reduzir movimento", desenha só o anel parado no alvo. Quem chama: o covil em `petBossStrikeDraw` (o ataque de
    longe do chefão de evento não se pinta mais à parte: o golpe dele já leva a carga e a entrega; o escuro da Sombra e do
    Devorador, a cura do Ent nos monstrinhos e as crias da Gosmatriz continuam, porque pegam o lugar), a Reunião em
    `petReuFreeDraw` e a vitrine na parte `golpes`. Levar ao modelo solto é passar o `o` e o `T` da arena: nada a redesenhar.
  - **A cadeia de deixas** (a de 30/11 continua): a carga no ponto do corpo (a boca, a crista, o ferrão, o sifão, o punho,
    a pata, a bengala, a lanterna), a entrega até o alvo e o estouro no alvo na hora da regra; o que fica no chão some
    devagar (a mancha, a poça, a raiz, o chão queimado). A pose de soltar vem quando ele solta (`lead`) e a de carga dura a
    carga dele (`petReuAct` lê o `early` do golpe na Reunião; o covil, o `D.strikeLead`). De área, o golpe sai quando a
    onda sai (o pisão bate, a tinta voa), e cada um apanha quando a beira chega nele.
  - **A rampa e a onda de cada um** (`PET_BOSS_LOOK`, `PET_BOSS_BITS`): a onda de área do covil e a onda de sempre do
    Escudo e do Curandeiro na Reunião saem na rampa do chefão e levantam o que é dele (a pedra, o gelo, a areia, as folhas,
    a tinta, a lama, a gelatina, as penas, a fumaça, as brasas da lanterna). No golpe da lore, cada alvo da onda leva
    também o que é só dele (`PET_BOSS_GRAB`: as mãos de sombra, os dentes do chão, a laje de pedra, a espuma, a bola de
    gelatina, o redemoinho). A onda de sempre (a cada 2,4 a 2,6 s) não leva esse extra: a identidade vai na cor e no que
    ela levanta, e o desenho cheio fica para o golpe da lore.
  - **O golpe de sempre do Golpe** (o porradeiro da Reunião, a cada 1,2 s, num só) é o de cada um (`PET_BOSS_MELEE`): as
    garras que rasgam (`petClawRake`, da leitura do *claw swipe*: as marcas uma depois da outra, o miolo branco esfriando
    pela rampa, fechando das pontas para o meio e deixando a cicatriz pontilhada, com a sombra embaixo para ler em
    qualquer chão) em brasa no Dragão, em raio com a faísca na Ave-trovão, em vento com a pena no Grifo e em sombra na
    Sombra; o Devorador morde (a boca de sombra é dele). No fim da arrancada, as mesmas garras maiores, o clarão e o choque
    na rampa dele. O rastro do salto é o raio da Ave-trovão, o vento e as penas do Grifo e, nos outros, as cópias do corpo
    na cor de cada um (o fogo do Dragão, o roxo da Sombra e do Devorador).
  - **Quem divide a regra não divide o desenho:** o ferrão do Escorpião não é o sopro do Dragão, a lama do Sapo-rei não é a
    tinta do Kraken, o pisão do Golem racha a pedra e o do Mamute é de gelo, a arrancada da Ave-trovão é o raio e a do
    Grifo é o vento, o escuro da Sombra são as mãos e o do Devorador, os dentes.
  | Chefão | O golpe (a regra) | Antes, no covil | Antes, na Reunião | Agora, nos dois |
  |---|---|---|---|---|
  | Dragão de Brasa | o sopro, num só (sem bater 2 s) | a bola de fogo da boca e a Labareda no alvo | três riscos genéricos até o mais perto; a mordida de sombra; o salto com as cópias vermelhas | as brasas entram na boca, a bola de fogo em arco, o clarão, a explosão com as chamas e a fumaça, e o chão queimado com as rachaduras de brasa esfriando; as fagulhas nos outros; as garras em brasa e o salto em fogo |
  | Escorpião-rei | o ferrão, num só | o veneno do ferrão e a Labareda no alvo (lia como o fogo do Dragão) | os mesmos três riscos do Dragão; a onda na cor da brasa | a gota acende no ferrão, o bote, o veneno em arco (o risco grosso com a luz em volta), a picada (a estrela comprida que fura e o anel) e a mancha de veneno; a onda de sempre levanta a areia |
  | Sapo-rei | a lama (erram metade); no evento, a língua num só | a tinta roxa genérica saindo do meio do topo, a língua e o Cipó no alvo | a onda roxa da tinta, a do Kraken | o papo enche de lama, as bolas em arco com o pingo atrás, a coroa de lama e a poça no pé; de longe, a língua em quem ele escolheu; a onda de sempre levanta torrões de lama; o chefão do caminho (de dez em dez) cospe a mesma lama (`petSapoLama`). Na luta solta, desde 08/12/2026, a língua que engole é o golpe da lore e a lama vai na onda de sempre (a seguir) |
  | Kraken | a tinta, de área; desde 08/12/2026, os braços prendem quem ela pega (antes, empurrava) | a tinta do sifão e a onda azul do elemento | a onda roxa | o manto enche, as bolas de tinta do sifão em cada um, a onda escura na rampa dele e a espuma em cada um; quem ela pega fica preso nos braços (o braço que sai da poça de tinta, na seção 2, "O Kraken") |
  | Ent Ancião | as raízes: num só no evento (e a seiva que cura os monstrinhos); na Reunião, prendem | a raiz por baixo do chão e o Cipó no alvo | dois riscos marrom e verde; a onda verde | a bengala acende, a raiz corre por baixo do chão até cada um levantando a terra, e as raízes furam o chão em volta dos pés (as de lá atrás dele), apertam com o estalo e o broto e se esfarelam em lascas de casca |
  | Mamute de gelo | o pisão (atordoa os perto); no evento, o jato num só | as pontas de gelo, o jato da tromba e a Onda no alvo | as pontas de gelo e o anel de geada (o mesmo do Golem) | as patas batem quando a onda de gelo sai, as pontas estouram até cada um e os cacos voam; de longe, o jato gelado em quem ele escolheu |
  | Golem Colossal | o pisão, de área | a rachadura até cada um e a onda cinza genérica | a rachadura e o anel de geada do Mamute | os punhos batem quando a onda de poeira e pedra sai, a rachadura acesa de brasa (o núcleo dele) corre até cada um, e a laje fura o chão do lado de cada um, racha acesa e desmorona |
  | Ave-trovão | a arrancada; no evento, o raio num só | o raio da crista e a Corrente no alvo | o salto com as cópias vermelhas e o clarão vermelho; a mordida de sombra | a crista junta a carga e o raio cai (da crista no covil; do alto, no fim do mergulho, com o raio no caminho), o clarão, o chão rachado de luz e a Corrente pulando para os outros; as garras em raio com a faísca. Na luta solta, desde 10/12/2026, o raio em todo o time e o grande no mais frágil, e o mergulho sem dano (a seguir, "O raio e o mergulho da Ave-trovão na luta solta") |
  | Grifo da tempestade | a arrancada; no evento, de área | as fitas de vento até o alvo e a onda amarela do raio | o salto com as cópias vermelhas; a mordida de sombra | a faísca nas pontas das asas, as três fitas de vento com as penas e o redemoinho no alvo, e a onda de vento com as penas em todos; no mergulho, as linhas de vento; as garras em vento com a pena |
  | Sombra Faminta | o escuro, de área (na Reunião, some) | a luz puxada para a boca, o apagão e a onda roxa genérica | a mordida de sombra e o salto vermelho | a luz de cada um corre para a boca dela, a onda de sombra e as mãos que sobem do chão em volta de cada um; o apagão continua; as garras de sombra e o salto roxo |
  | Devorador do abismo | o escuro, de área; na luta solta, desde 09/12/2026, o escuro com a boca (a mordida num só) | a boca que fecha sobre a cena e a onda roxa genérica | a mordida (a dele) e o salto roxo | a lanterna incha e puxa a luz de cada um, a onda escura com as brasas da lanterna e os dentes que sobem do chão e fecham em volta de cada um; a boca sobre a cena e a mordida continuam. Na luta solta, a boca que fecha sobre a cena, a isca, a cabeça que morde e a fome (a seguir, "O escuro, a boca e a fome do Devorador na luta solta") |
  | Gosmatriz | a ninhada; no evento, de área | as crias no caminho e a onda perolada | a onda perolada e a ninhada | ela treme e incha (os anéis perolados e a carga no meio), a onda de geleia e a bola de gelatina que estoura em cada um; as crias continuam (a seguir) |
  A folha de cada um (a carga, a entrega, o acerto e o que fica, no tamanho do covil e no da Reunião, e o GIF a 24 quadros
  por segundo) sai da vitrine: `bichinho_vitrine.py --parte golpes`.
- **As crias da Gosmatriz na Reunião** (04/12/2026; o dono: "elas morrem em menos de um segundo e quase não se veem"; com a
  vida de 2,5 s do dano da sala, do `bichinho-design`, cada uma vive uns 3,8 s). Voam da bolsa que estoura até onde pousam,
  levantam da poça (o `sink` de `petMobs.draw`: recortadas no chão, sem esticar o pixel), andam aos pulinhos viradas para o bichinho
  mais perto, piscam brancas quando o golpe de alguém chega nelas (o tiro, 0,25 s depois de sair) com a barrinha da vida
  em cima (a do caminho delas; aparece depois do primeiro golpe) e estouram em pingos, com a poça que some.
- **A ninhada que guarda a Gosmatriz na luta solta** (08/12/2026, proposta; a regra: o jeito que o dono aprovou, a
  Gosmatriz contra o alvo único e a favor da área, pela ninhada, em `petdefense.BOSS_TUNE["reigosma"]` e
  `petreunion.DEFENSE`). Na luta solta (o evento, o covil e a Reunião), a cria sente só a metade do golpe comum e do
  crítico (`soak`; o poder, inteiro, e ele pega as outras em volta), a guarda dela vale inteira (0,90) só enquanto há uma cria
  de pé e cai para 0,85 sem nenhuma (`window` "ninhada"), e a ninhada vem de 16 em 16 s, mais depressa furiosa. Quem joga
  precisa ver a janela sem texto novo: com a ninhada em volta ela está protegida; sem nenhuma, exposta. O desenho:
  | O quê | Como |
  |---|---|
  | Os trechos | `petReuPrep` junta, por irmão, os trechos com pelo menos uma cria dele de pé (`P.guards`, do nascer na regra à queda); fora deles, ela está exposta. A bolha, o estouro e as bolsas leem os mesmos trechos |
  | Protegida | a bolha de gelatina perolada em volta dela, refeita (era um anel de pontos claros a 70%, que quase não se via no chão da Praça): o domo que para no chão, a linha contínua na luz (branca em cima à esquerda, perolada no resto), a borda escura de fora a 50% (lê na grama clara e na pedra), o miolo ralo a 13% por cima dela e o reflexo, um risco branco por dentro, em cima à esquerda. Treme de 1 px. Abre em 0,3 s quando a ninhada sai (`petReuBubble`, com `u`) |
  | A última cria cai | a bolha estoura em 0,55 s (`petReuBubblePop`): a linha inteira branca no primeiro quadro, depois ela abre 22% e se rasga em pedaços (o ruído decide qual pedaço some), e doze pingos de gelatina saem da linha para fora e caem com o peso, com o respingo no chão. É a deixa da janela: o "agora" de bater nela |
  | Exposta | as bolsas murcham (em dois quadros: enchendo por 0,15 s, depois murchas), escuras e vazias, e enchem de novo até a próxima ninhada: murchas até 55% do tempo entre a queda da última cria e a próxima ninhada, enchendo até 90% e cheias no fim (`petGosmaPouch`; sem próxima ninhada na rodada, conta 16 s). A lore: ela gasta as bolsas para refazer as crias. No começo da rodada, sem ninhada ainda, ela começa exposta e as bolsas enchem até a primeira |
  | O golpe que afunda | o golpe comum e o crítico na cria voam como sempre; no toque, em vez do estouro do elemento e do branco, a ponta do golpe entra e desce 5 px dentro dela, na cor do elemento, apagando; a pele ondula (o anel achatado claro que abre, e um segundo menor atrás), duas bolhas de ar sobem e estouram na pele (`petGosmaSoak`, 0,45 s depois do toque, andando com ela). A cria cede 2 px e depois 1, recortada no chão, sem esticar o pixel, com o contorno descendo junto. No crítico, a ondulação é maior e o número (o seu) sai perolado e sobe menos: o golpe abafado |
  | O poder estoura | o poder e o combo na cria continuam como antes: o poder abre por cima dela e, quando ela cai, o clarão branco, a bolsa que estoura e os pingos (`petGosmaPop`). A cria que o poder acerta ainda pisca branca; só o golpe comum deixou de piscar |
  | O golpe que derruba | a cria cai na hora em que o golpe sai (a regra) e estoura ali; o golpe chega 0,25 s depois e não afunda em nada (sem a ondulação no ar) |
  | Reduzir movimento | a bolha parada e já aberta, sem o estouro; as bolsas sem o quadro de murchar; a cria não cede |
  A folha quadro a quadro e o GIF saíram de uma reprise de estúdio: a reprise de verdade do servidor de teste (um chefão
  de evento na Praça, Admin → Chefões) com só os golpes que interessam e as crias num lugar livre, servida no lugar de
  `/api/pet/defense` no Playwright, com o relógio da cena parado (`petDefTime` trocado, `petLive` desligado para tudo cair
  na cena) e cada quadro recortado da tela da cena. O antes roda o `app.js` do HEAD com a mesma reprise.
- **A língua e a lama do Sapo-rei na luta solta** (08/12/2026, proposta; a regra: o jeito que o dono aprovou, "contra quem
  luta sem tanque, castiga com tempo e não com dano", em `petreunion.SKILLS["lingua"]`, `LORE_SKILL` e
  `petdefense.BOSS_TUNE["saporei"]`). Na luta solta (o evento, o covil, a Rainha e a Reunião), o golpe da lore dele é a
  língua: a cada 12 s ela pega quem mais ameaça (`[t, k, "lingua", ...]` em `hits`) e ele fica 8 s na boca (`[t, i, "gulp",
  até]` em `fx`); a lama vai na onda de sempre do Curandeiro (`[t, i, "mud", até]`, 3 s, anda mais devagar). Ele não sai do
  lugar (`stride` 0): vira para o alvo e respira, sem andar. O desenho, o mesmo no evento e na Reunião, e o momento "A língua"
  engole com ele (`petSapoGulps`, a partir de `P.gulps` em `petReuPrep`):
  | O quê | Como |
  |---|---|
  | A carga (0,45 s antes) | ele abre a boca e a ponta da língua treme na fenda. Na luta solta, a pose de golpe dele é a `atk` 3: a boca aberta sem a língua pendurada do cerco, porque a língua, a bola de lama e o cuspe saem desenhados à parte |
  | A pega (0,22 s antes até 0) | a língua sai rápida e assentando (`petOut`), em três tons com a luz em cima e a ponta redonda (`petSapoTongue`, o mesmo do golpe do covil), e gruda no meio do corpo pintado dele (`petGulpChest`: o filhote é baixo). Na hora da regra, o tique branco e a baba que espirra |
  | A volta (0,12 a 0,36 s) | o puxão de 1 px, e ela volta acelerando com ele na ponta, na pose machucada, com a ponta grudada por cima dele. Ele sai do chão na hora da regra, com o anel e a vida (`D.gulp`) |
  | Entra na boca (0,36 a 0,46 s) | quem vem de baixo (a sala fica embaixo dele) sobe pela fenda e some acima da beira de baixo da boca; quem vem do lado entra pelo canto. É recorte, não escala: o pixel não estica (`petGulpBlit`, `petGulpIn`) |
  | A papada cheia | quando ele some, a papada enche com um soluço (vai a 1,35 e assenta em 0,2 s) e fica embaixo da boca: o papo rosa (`PET_SAPO_PINK`, o rosa da cabeça dele na Rainha) com a luz em cima e à esquerda, a sombra embaixo à direita e o brilho, balançando de 1 px. Quem está dentro chuta: um calombo num dos lados, de vez em quando (embaixo pareceria um pingo). Dois dentro, ela fica maior. De boca aberta (a lama, a cura), a fenda escura vai por cima dela: o papo cheio embaixo da boca, e não uma língua para fora (`petSapoSacFree`). Na luta solta ela substitui a do momento (`PET_MOMENT_FX.saporei.over` fica para o cerco) |
  | O cuspe (0,32 s antes do fim) | a papada aperta e esvazia de uma vez, ele sai da boca pela fenda (recortado) e dá um pulinho em arco até o lugar dele, com a baba pingando atrás; na hora em que a regra o solta, ele pousa: o anel de baba no pé, os pingos que pulam e a pose machucada (`petSapoSpit`, `petSapoLand`) |
  | Pego de novo lá dentro | a regra pode pegar quem já está na boca (o momento logo depois da língua, ou a língua em quem o momento engoliu): ele não é cuspido, a papada pula de novo e o cuspe fica para o fim (`P.gulps` junta os trechos) |
  | A lama (a onda de sempre) | não é mais a faixa no chão: o papo enche de lama na boca, com o brilho verde do pântano (`petSapoCharge`), e ele cospe uma bola em arco em cada um, com o pingo atrás, que estoura em coroa no corpo na hora da regra (`PET_BOSS_ONDA.saporei`, `petSapoMud`; a bola no tamanho 0,75, porque o corpo da luta solta é menor que o do cerco) |
  | A lama no pé (`mud`) | um trecho só enquanto as ondas renovam (`P.muds`: a poça não pisca a cada uma). Embaixo dele, a poça marrom (19 px, a beira escura embaixo à direita, o brilho molhado à esquerda) e a bolha do brejo que sobe e estoura; na frente, a lama em volta dos pés, com os calombos (atolado), e os respingos que pulam a cada bola. No fim, ela seca no pontilhado. Nunca roxa (`PET_MUD`, `petMudMark`) |
  | Quem está na boca | não apanha à vista (a onda e a lama passam por ele; o número também), e a linha diz "Sapo-rei engoliu Musgo." e, quando é o seu, "Na boca do Sapo-rei · 6 s" (o castigo é o tempo) |
  | Reduzir movimento | sem a língua, o cuspe e os respingos: ele some na hora da regra e volta na hora em que ela o solta; a papada cheia parada e a poça sem a bolha |
  A folha quadro a quadro e o GIF saíram de uma página de teste que chama as mesmas funções (o sapo, um bichinho da sala e o
  chão do Pântano); a cena, de uma reprise do servidor congelada em cada segundo (os caminhos na resposta da entrega).
- **O escuro, a boca e a fome do Devorador na luta solta** (09/12/2026; a regra: o dono, depois da Reunião de 08/12, "ia atrás
  das contas fortes e nem fazia cócega", a ideia dele, "ele pode ter corta cura, isso ninguém tem", e, sobre trocar o escuro
  pela boca, "o momento sombra é o que a tela toda ficava escuro e aparecia a mordida? Aquele poder era legal e bem único
  dele, não gosto da ideia de remover"; em `petreunion.SKILLS["escuro"]` e `LORE_SKILL`). Na luta solta (o evento, o covil, a
  Rainha e a Reunião), o golpe da lore dele junta as duas coisas: a cada 7 s (mais rápido com a fúria) ele some no escuro
  por 1,5 s (`[t, k, até]` em `hides`, fora de alcance) e, no mesmo segundo, a boca morde quem mais ameaça e arranca 40% da
  vida dele atravessando a casca (`[t, k, "escuro", [[i, dano]]]` em `hits`), e deixa a fome por 14 s (mais que o intervalo da mordida: quem foi mordido não enche a vida antes da próxima), em que quem foi
  mordido não se cura (`[t, i, "fome", até]` em `fx`). Ele não come quem cai nem se cura pela mordida (`eats` é só da
  Sombra). O desenho sai da lore (o pescador do fundo: a isca atrai, a boca fecha) e é o mesmo em todas as lutas soltas:
  | O quê | Como |
  |---|---|
  | A isca (0,55 a 0,15 s antes) | uma faísca de âmbar sai da lanterna dele e voa em arco até em cima de quem ele escolheu, e para ali balançando, com a luz que pinga dela e o anel de âmbar que fecha no pé (`petDevoradorBite`, as camadas `floor` e `air`). É o aviso: a luz da lanterna caiu em você. Ele, na pose de carga (`atk` 1: a boca aberta e a lanterna quente e maior), pelos tempos de `PET_REU_LORE["devoradorrei:escuro"]` (`PET_DV_BITE`) |
  | A boca da cena (0,45 s antes a 0,7 s depois) | o escuro do evento antigo, na luta solta: a cena inteira escurece (82%) e as mandíbulas de sombra entram pelas bordas, com os dentes que se cruzam (a 15% da altura, e não a 40% do evento antigo, para o campo continuar à vista); fecha de vez na mordida, fica 0,2 s e abre em 0,5 s. Dentro, só duas luzes: a lanterna dele, com o halo de âmbar, e a luz da isca em quem ele escolheu (o furo no escuro, com a beira de 2 px a meia força, de 0,4 s antes a 0,3 s depois; os dentes não passam por cima dela). É ali que a mordida aparece (`petDevoradorNight`, `petNightVeil`, `petDevoradorJaws` com `deep` e `dim`; vem de `hides`, então o escuro sem ninguém de pé também fecha) |
  | O bote (0,15 s antes) | o corpo avança até 9 px na direção de quem ele morde e volta em 0,3 s (só o desenho, em `petReuBros`). Em quem ele morde, a cabeça dele de lado entra do lado dele, com o risco do bote atrás da nuca, e abre em volta: a casca de placas (grossa na nuca, fina no focinho, com as juntas e a borda acesa), a gengiva vinho, a mandíbula pálida e os dentes que nascem uns entre os outros, com a presa grande na ponta; a haste sai da nuca e a lanterna fica na frente, por cima do focinho (`petDevoradorChomp`, `petDevoradorStalk`). Abre como a do corpo: a de cima sobe e a de baixo quase não desce. Colado nele (o evento), a junta encurta até a boca de verdade dele, e a boca abre menos |
  | A mordida (na hora) | ela fecha de uma vez no meio dele, os dentes cruzados, o estalo (o clarão vinho e âmbar), o pedaço que voa (as faíscas na cor do elemento dele), a pose machucada e o número dourado (o grande); o tremor quando é o seu |
  | A volta (0,14 a 0,62 s) | a boca recua para o lado dele e some no pontilhado; a isca volta em arco para a lanterna, que incha uma última vez e apaga: ele segue sumido no escuro até o fim dele (`petDevoradorHide`, a pose 3, a lanterna só uma brasa; o momento não acende a lanterna enquanto ele está sumido). A isca volta âmbar, nunca na cor de quem foi mordido, e não sobe cura: a mordida não o alimenta |
  | A fome (14 s) | a boquinha dele presa na ponta direita da vida de quem foi mordido (7 px: a lanterna na haste, a casca, os dentes cruzados e a mandíbula pálida, `PET_DV_JAW`), e o que falta da barra fica vinho em vez de cinza (a vida que não volta). A cada 1,2 s, a cura tenta: a cruz verde sobe do corpo até a boquinha, ela abre, fecha na cruz, e a cruz vira cinza e cai em farelos (`petDevoradorHunger`). Não é uma ferida no corpo: a ferida de boca aberta, no rosto do bichinho, passava pela boca dele. Nada roxo (a tinta é do Kraken) nem de raiz (o Ent) |
  | O roubo de vida (0,42 a 1,2 s depois) | o pedaço que ele arranca vira vida dele (`drain`, 09/12/2026, o dono: "isso ajuda ele a ser um atacante único"). A isca volta para a lanterna levando o pedaço pendurado, na cor de quem foi mordido; quando chega, a lanterna se farta (o clarão de âmbar, o halo que abre e o bulbo maior), duas cruzes verdes sobem dela e o número verde com o quanto voltou aparece na ponta da barra dele, que acende verde. É a cura dele mesmo em `heals` (`[t, k, k, pontos]`, no segundo da mordida): sem a pose de cura do Curandeiro e sem a linha "se curou" (a linha da mordida conta). Sem roubo de vida, a isca volta âmbar e a lanterna só incha uma vez antes de apagar (`petDevoradorBite`, `fed`) |
  | A linha | "Devorador mordeu Taku no escuro." e, quando é o seu, "Mordida: sem cura · 4 s". "Comeu" é só da Sombra |
  | Reduzir movimento | sem a viagem da isca, o bote e a volta: a boca fechada nele, com a lanterna, de 0,1 s antes a 0,35 s depois; a boca da cena parada (80%) de 0,1 s antes a 0,7 s depois, sem fechar nem abrir; a boquinha fechada parada e os farelos da cura embaixo |
  As capturas saíram de dois servidores de teste com o Abismo e seis contas (o chefão de evento do painel e uma Reunião do
  painel no Abismo: o Golem, a Gosmatriz e o Devorador), com a cena congelada em cada momento da mordida. O que mudou junto:
  o que anda no corpo dos filhos na luta solta (`petChiefs.live`: a lanterna, a chama) acompanha o balanço do corpo (`l.bob`);
  sem ele, a lanterna do Devorador ficava até 2 px fora da haste.
- **A refeição e o susto da Sombra na luta solta** (09/12/2026; a regra, aprovada pelo dono: ela "sai do escuro para comer",
  para ficar diferente do Devorador, que ataca de dentro do escuro; em `petreunion.SKILLS["some"]`, `meal` e `eat`). Na luta
  solta (o evento, o covil, a Rainha e a Reunião) ela some 3,5 s a cada 6,5 s (`hides`), e quando um bichinho cai perto ela
  sai do escuro e come por 1,5 s, à vista: o golpe comum a acha, e o poder ou o combo que a acerta comendo a espanta (não
  come, a cura se perde). A reprise traz `meals` (`[começo, irmão, fim, "comeu" | "espantada"]`), `scares` (`[t, irmão, quem
  espantou, cura perdida]`) e `eats` só no fim da refeição comida. A cena (`petSombraMealAt`, `PET_SB_MEAL`, chamada em
  `petReuBros` e em `petReuFreeDraw`) faz:
  | O quê | Como |
  |---|---|
  | A saída (0,2 s) | ela sobe da sombra do chão (a subida de `petSombraSink`, mais curta que a de 0,3 s do escuro), mesmo no meio da janela de `hides`: durante a refeição ela fica à vista, com o contorno e o clarão do acerto (é a hora do golpe) |
  | A refeição (até o fim) | o corpo chega até 8 px em quem caiu, desce 2 px e abre a boca (`atk` 2): curvada sobre ele, virada para ele. O rastro dela no chão até lá, com a beira lilás, a mão de sombra fechada em cima de quem caiu e o brilho dele (na cor do elemento dele) escorrendo em três gotas, em arco, até a boca, sem parar (`petSombraFeed`) |
  | O gole (comeu, 0,6 s) | o fim do comer de sempre (`petSombraCome` de 0,6 a 0,95): o clarão na boca e a cruz verde subindo; o número verde da cura na ponta da barra dela, que acende verde (o mesmo do roubo de vida do Devorador, na conta de `pts`). Depois ela volta em 0,3 s: afunda de novo se o escuro ainda vale, ou fica de pé |
  | O susto (espantada, 0,7 s) | o clarão e a onda de choque no pé dela na cor do elemento de quem espantou; o corpo recua 9 px para longe de quem caiu, sobe 5 px e apaga em 0,55 s (o primeiro quadro, branco: o acerto); a fumaça (doze fiapos de anil claro com a beira lilás, para ler no chão escuro) se solta, sobe para trás e desce de volta para a sombra no chão; o brilho que ela roubava volta em arco para quem caiu. Por cima das barras, o "!" grande na cor de quem espantou, do lado de lá, com os riscos do susto (`petSombraScare`, `petSombraScareMark`). Ela fica afundada até o fim do susto e depois volta em 0,3 s (de pé, se o escuro já acabou) |
  | A linha | "Sombra saiu do escuro para comer Taku." no começo (passa à frente de "Taku caiu.", menos quando é o seu), "Sombra comeu Taku." no fim, e "Dante espantou a Sombra da refeição." no susto (o peso sobe quando quem espantou é o seu) |
  | Reduzir movimento | sem a subida, o bote e a fumaça: ela à vista e curvada, a mão e as gotas paradas no arco; no gole, a cruz e o número parados; no susto, o clarão parado e o "!", e ela afundada |
  A reprise antiga (sem `meals`) continua com o comer de sempre a partir de `eats`. O cerco da defesa (`petSombraComeAt`) não
  mudou: lá ela continua comendo do escuro. As capturas saíram da cópia com dados reais, com uma sessão de evento na Gruta,
  nove bichinhos na sala e a rodada refeita pelo `petreunion.fight` com os mais fracos perto dela (só para ter as duas
  refeições), congelada em cada tempo.
- **O ferrão e o veneno do Escorpião-rei na luta solta** (09/12/2026; a regra: `petreunion.SKILLS["ferrao"]`, separado do
  sopro do Dragão; a lore diz que ele "não chega perto, porque o ferrão alcança de longe"). Na luta solta (o evento, o covil,
  a Rainha e a Reunião), a cada 8 s o ferrão crava em quem está mais colado nele, de qualquer distância: a picada pequena
  (`hits`, o golpe `ferrao`), a dormência de 1 s (`fx` `disarm`, o "sem bater" de sempre) e uma dose de veneno que pinga
  por 16 s (`fx` `veneno`; o pingo vem em `hits` como `[t, irmão, "veneno", [[bichinho, dano]]]`, uns a cada 0,5 s). Quem
  segue colado leva outra picada com a primeira dose ainda correndo, e as doses somam. A cena (`PET_FERRAO`,
  `petEscorpiaoLash`, `petVenomDrip`, `petVenomTag`, `petVenomDoses`, `PET_VENENO`, chamadas em `petReuBros` e em
  `petReuFreeDraw`) faz:
  | O quê | Como |
  |---|---|
  | A carga (0,55 s antes) | `PET_REU_LORE["escorpiao:ferrao"]`: o rabo arma para trás (`o.atk` 1) e o corpo recua 2 px; a gota de veneno acende na ponta do ferrão, pulsando, com a luz em volta |
  | O bote (0,14 s) | o rabo dá o bote (`o.atk` 2) e o corpo avança 3 px na direção do alvo; a cauda estica do ferrão dele até o meio do bichinho num arco baixo, quase reto (alto, ele se confundia com o próprio rabo quando o alvo estava atrás): gomos um tom mais claros que o corpo, com o reflexo de âmbar em cima, o veneno aceso correndo por dentro e a borda verde de veneno em volta (é ela que separa a cauda do corpo escuro e da areia); na ponta, a bolsa de veneno e a agulha curva |
  | A picada (0,12 s cravada, 0,26 s de volta) | a estrela comprida e o anel de veneno no alvo, o número da picada como o de sempre e o X cinza do "sem bater" em cima da cabeça por 1 s; a cauda volta encolhendo para o ferrão |
  | O veneno (16 s por dose) | a poça embaixo dele, a luz verde pulsando no corpo, as gotas que juntam e pingam até o pé e as bolhas que sobem ao lado da cabeça e estouram; na ponta da vida, uma gota por dose. Duas doses: quatro gotas mais depressa, três bolhas, a poça maior e a luz mais forte. A queda limpa as doses (a regra também) |
  | O pingo | o número pequeno em verde (`PET_VENENO.ink`), com a gota do lado, alternando os lados da cabeça e subindo devagar; sem o tranco do golpe, sem a pose de machucado e sem virar o chefão para ele |
  | A carapaça | o golpe comum que acerta resvala (o tique e as lascas de `petReuGlance` na cor da casca); o crítico racha: a fenda acesa em zigue-zague, cinco lascas da casca que pulam e caem e as faíscas de brasa (`petEscorpiaoChip`). Só o desenho: a conta da carapaça é da regra (`DEFENSE["escorpiao"]`) |
  | A linha | "Escorpião-rei cravou o ferrão em Taku." na picada; o seu, logo depois, "Envenenado · 2 doses: saia de perto" por uns 2 s; e "O veneno derrubou Taku." quando a queda vem com o veneno correndo e sem golpe nele naquele instante |
  | Reduzir movimento | sem a carga, o bote do corpo e o anel: a cauda esticada parada enquanto vale, a estrela, as gotas e as bolhas paradas, sem a luz pulsando |
  O veneno é verde-arroxeado (`PET_VENENO`), em todo contexto, desde 09/12/2026 (decisão do dono): em âmbar, a gota na
  ponta da vida e as gotas no corpo liam como chama num chefão de brasa. O esguicho da defesa e do evento, a bolsa do
  corpo e o ferrão do fim do momento usam o mesmo verde. A reprise antiga, sem o golpe
  `ferrao`, continua como estava (o `sopro` dele desenha o esguicho). As capturas saíram de um servidor de teste com cinco
  bichinhos nas Dunas e uma sessão de evento, congelado em cada tempo.
- **A casca do Golem na luta solta: só a rachadura entra** (10/12/2026; a regra: `petdefense.BOSS_TUNE["golem"]["seam"]`,
  a lore: "Só a rachadura entra: a pedra que racha deixa o golpe passar"). O combo de dois bichinhos no Golem racha a casca e
  passa inteiro (a guarda não o segura); o golpe e o poder de quem bate sozinho batem na casca. A reprise traz `cracks`
  (`[t, irmão, quem fechou o combo]`); o combo continua em `shots` com o tipo 5. A cena (`petGolemSeam`, `petGolemSeamTag`,
  `PET_GOLEM_SEAM`, em `petReuFreeDraw`) faz:
  | O quê | Como |
  |---|---|
  | A rachadura (0,6 s) | por cima do combo, no ponto do acerto: a fenda em zigue-zague abre em 0,1 s para cima, para baixo e para o lado, com a beira escura embaixo à direita e o núcleo das runas aceso por dentro (`PET_GOLEM.RU`, mais largo e mais claro perto do acerto), a luz do núcleo saindo, o estalo branco, seis lascas de pedra (a face clara em cima) que pulam e caem e o pó; depois fecha das pontas para o meio: a pedra se junta |
  | O número | o do combo que atravessou sai na cor clara do núcleo (e não no rosa do combo), com a fendinha (`PET_GLYPHS.seam`) do lado: o seu e o do seu par |
  | O resvalo | o golpe de quem bate sozinho no Golem: o tique e as lascas cinza de `petReuGlance`, sem fenda e sem luz; o poder sozinho, o mesmo, mais claro. Só na reprise com `cracks` |
  | A linha | "Tufo e Pingo racharam a casca do Golem." (o par vem do poder dele no mesmo irmão logo antes; sem o par, "O combo de Tufo rachou a casca do Golem.") |
  | Reduzir movimento | a fenda meio aberta e as lascas paradas, sem a luz e o pó |
  A reprise antiga, sem `cracks`, segue como estava (sem a rachadura e sem o resvalo). As capturas saíram de um servidor de
  teste com cinco bichinhos na Pedreira e uma sessão de evento, congelado em cada tempo.
- **O raio e o mergulho da Ave-trovão na luta solta** (10/12/2026; a regra: `petreunion.SKILLS["raio"]`,
  `LORE_SKILL["avetrovao"]`, e a arrancada sem dano, que voltou no mesmo dia por decisão do dono; a lore: "Quando sobe inteira, gigante, no evento, ela fica no alto e
  atira os raios de lá" e "ela carrega o raio na crista e nas asas e o solta no bichinho"). A cada 9 s a tempestade cai em
  todo o time: `hits` traz duas entradas `raio` no mesmo segundo, a dos outros e, por último, a do raio grande no mais
  frágil (a menor vida); se ele o machucou de verdade, o `stun` de 1,5 s no mesmo segundo (o choque). Quem tem vida segura
  o choque: leva o raio sem o `stun` (o choque vale de 10% da vida dele para cima). A arrancada é o jeito de ela chegar ao
  alvo: `dashes` traz o mergulho, uns a cada 8 s, até quem mais ameaça, e `hits` não traz golpe `arrancada` dela (sem
  dano). A cena (`PET_AVE_RAIO`, `petAveRaio`, `petAveZap`, `PET_REU_LORE["avetrovao:raio"]`, `petReuPrep` com `raios` e
  `zaps`, e `petAveDash` no mergulho) faz:
  | O quê | Como |
  |---|---|
  | A pose | a carga do raio é sempre a do alto (`atk` 3: as asas para cima, o bico aberto e o raio estalando da crista à ponta da asa). O mergulho tem a pose própria (`atk` 4: as asas para trás e o corpo esticado), de 0,2 s antes a 0,15 s depois da chegada, e vence a carga |
  | O mergulho | só deslocamento: o corpo vai do começo ao fim em 0,2 s, com as cópias pelo caminho e o raio que fica no rastro (`petAveDash`; no salto curto, menos de 10 px do fim, a cópia não sai, porque ficava em cima dela e a apagava). Sem a mira vermelha do pulo que bate, sem número e sem o tranco no bichinho. A linha: "Ave-trovão mergulhou até Pingo." |
  | O raio e o mergulho juntos | caem no mesmo segundo às vezes (a cada 9 s e a cada 8 s). A carga e o raio leem a crista de agora a cada quadro (a camada de 30 quadros passa pelo `D.moveRef`): se ela mergulha na carga, a bola da crista vai junto, e o raio sai da crista do mergulho, de onde ela chegou; a pose do mergulho dura só 0,35 s e volta para a do alto |
  | A carga (0,55 s antes) | a crista junta o raio grande (`petStrikeGather`); as pontas das asas acendem, com a faísca pulando |
  | O raio em todos (0,22 s) | as asas soltam o raio para cima e ele cai fino, do alto (64 px acima), em cada um, com o estalo lá em cima, o clarão pequeno e as faíscas |
  | O raio grande (0,34 s) | sai da crista até o mais frágil, mais grosso (o tronco dobrado), com o clarão maior; o número dele em dourado |
  | O choque (1,5 s) | dois arcos de raio que atravessam o corpo e passam da beira dele, trocando de lugar a cada quadro, com a sombra escura embaixo (lê no corpo claro e na neve), as estrelas tontas e a pose de machucado (parado) enquanto vale; pisca no fim (`petAveZap`). O choque não conta como ataque da Tempestade (`mfx`) |
  | Quem segura | o raio bate e escorre: as gotas de luz descem do meio do corpo até o pé e o anel amarelo abre no chão e se quebra; sem estrelas |
  | A linha | "O raio da Ave-trovão caiu em todo o time; Pingo ficou sem bater." ou "...; Pingo segurou o choque."; se o raio o derrubou, só "caiu em todo o time" (a queda tem a linha dela) |
  | Sem tremor | o raio não treme a tela nem a pisca (o suco só no poder e no combo) |
  | Reduzir movimento | sem a carga e as faíscas: os raios parados enquanto valem, o anel parado em quem segura e os arcos fixos no choque |
  Na Tempestade (o momento, sumida no céu), o raio cai do alto da cena. A arrancada da defesa do Pico (`petAveDash`) e o raio
  do evento antigo (`petAveStrike`) seguem como estavam. As capturas saíram de um servidor de teste com cinco bichinhos no
  Pico e uma sessão de evento, congelado em cada tempo.
- **As pontas de gelo do Mamute na luta solta** (11/12/2026; a regra: `petreunion.SKILLS["gelo"]` e
  `LORE_SKILL["mamute"]`, separado do pisão do Golem; a lore: "ele empina nas patas de trás, levanta a tromba e bate as da
  frente no chão, e o gelo do chão estoura em pontas até o bichinho"). Na luta solta (o evento, o covil, a Reunião e a
  Rainha), a cada 10 s: o mais perto fica atordoado 2 s (`fx` `stun`), e todos em volta (até 18 do corpo; ninguém perto, o
  gelo corre até o mais perto) levam o dano (`hits`, o golpe `gelo`) e ficam com o pé no gelo, o golpe 1,3 vez mais devagar
  por 20 s (`fx` `frost`, à parte do enrosco da Nevasca). Na defesa do caminho, o pisão segue como estava
  (`petMamutePisao`, `PET_BOSS_MOVES.mamute`). A cena (`PET_MAMUTE_GELO`, `petMamuteGelo`, `petIceSpike`, `petIceLife`,
  `petFrostFoot`, `PET_REU_LORE["mamute:gelo"]`, `petReuPrep` com `gelos` e `frosts`) faz:
  | O quê | Como |
  |---|---|
  | A empinada (0,38 s) | a pose de preparar: as patas da frente no alto e a tromba levantada; a neve cai das patas e o chão embaixo delas acende de geada |
  | As patas no chão (0,22 s antes do dano) | a pose 2; o baque é o anel branco que abre no chão (sem o clarão: o branco sobre a neve lia como um borrão) |
  | O anel de pontas | dois anéis de pontas de gelo em volta dele (6 no de dentro, 10 no de fora, no raio do golpe), que estouram da frente para os lados, ficam 0,3 s e afundam de volta no chão, sem cacos (com sete na cena, os cacos dos anéis viravam chuvisco). A metade de lá vai atrás do corpo; a de cá, na frente. A geada no chão abre com o baque e some em pixel |
  | A fila até cada um | do anel de dentro até o pé de cada um que pega, uma ponta a cada 7 px, uma atrás da outra; a última chega quando o dano chega |
  | A moita no pé | no da frente (o atordoado), três pontas grandes que seguram 0,6 s e quebram em cacos; nos outros, duas pequenas, 0,3 s |
  | A ponta | `petIceSpike`: o azul forte da casca (`PET_MAMUTE.I`), a face da luz à esquerda, o contorno escuro do lado da sombra e o pé escuro; o azul claro sozinho sumia na neve da Geleira |
  | O gelo no pé (20 s) | `petFrostFoot`: um bloco baixo de gelo em cada pé (3 px de alto), com a face de cima clara e a pontinha entre os pés; cresce em 0,25 s, brilha (a estrela pequena) a cada golpe que o renova e derrete nos últimos 3 s (encolhe, a poça embaixo e a gota que pinga). Os trechos se juntam: o golpe a cada 10 s renova os 20 s, então a crosta fica enquanto ele estiver perto, e por isso é baixa e sem nada em cima da cabeça |
  | Contra a Nevasca e o atordoado | a Nevasca (`petFrostMark`, o `slow` e o `chill`) é a linha de geada no chão e o floco girando em cima da cabeça; o atordoado são as estrelas tontas. O gelo no pé fica só no pé, em azul forte |
  | A linha | "Gelo no pé de Bolota e Musgo: golpe mais lento."; mais de dois, "Gelo no pé de Bolota e mais 4: ..." quando o seu está entre eles, senão "Gelo no pé de 5 bichinhos: ...". A frase do pedido ("As pontas de gelo prendem o pé de...: o golpe sai mais devagar.") cortava na pílula de 390 px |
  | Sem tremor | como o raio: o suco só no poder e no combo. O número do golpe sai dourado, como o do pisão |
  | Reduzir movimento | sem a empinada, os anéis e a fila: a ponta parada no pé de quem pegou enquanto o golpe pega, e a crosta parada (sem o brilho e a gota) |
  O pisão do Golem racha a pedra (a fenda acesa, a laje e a onda de poeira); o Mamute levanta gelo azul em pontas e não tem a
  onda de sempre. As capturas saíram de um servidor de teste com cinco bichinhos na Geleira e uma sessão de evento,
  congelado em cada tempo.
- **A queimada do Ent Ancião na luta solta** (10/12/2026; a regra: `petdefense.BOSS_TUNE["ent"]["burn"]`, a lore: "a seiva
  dele fecha qualquer ferida, menos a queimada: árvore tem medo de fogo"). Na luta solta (o evento, o covil, a Reunião e a
  Rainha), o dano de quem vence a Folha (a Brasa e a Sombra, `pet.edge`) não entra na ferida que a cura do Curandeiro fecha.
  A reprise não tem um campo para isso: a cena acha a queimada pelo elemento de quem bate (`d.team[i].element` contra o do
  Ent, `PET_WHEEL_EDGE`) em cada golpe dele no Ent (`shots`; o erro e o golpe no escuro não contam, e a sangria conta na
  linha sem deixar marca). A cena (`PET_ENT_BURN`, `petEntBurns`, `petEntHealBurns`, `petEntScorch`, `petEntSap`,
  `petEntLeaf`, `petEntSmoke`) faz:
  | O quê | Como |
  |---|---|
  | A marca | no ponto do acerto (o mesmo `petSpread` do golpe), andando com o corpo: o carvão torto, de uns 7 por 4 unidades no pixel da pintura (`petStamp`), com a fresta em brasa no meio, um fio em zigue-zague. Um ponto aceso no escuro lia como o olho dele (os olhos bravos são laranja): a fresta é o que separa. Na Sombra, a brasa é roxa |
  | O esfriar (9 s) | no acerto, a beira acesa um instante e a fagulha que sobe; a fresta esfria das pontas para o meio em quatro passos (amarelo, laranja, vermelho, vinho) e respira de vez em quando no fim; fria, vira cinza com a luz em cima e à esquerda, e some no pontilhado no último 1,5 s. Dura mais que os 5 s entre duas curas, então a cura sempre a encontra. As quatro mais novas de cada Ent |
  | A cura no Ent | as folhinhas novas brotam na casca (o caule que sobe e as duas folhas em V, verdes de broto, contra a copa velha dele) em três pontos longe das marcas: em cima da queimada não brota. Por cima, a luz verde e as cruzes de sempre (`petReuMend`) |
  | A fumaça | na cura que deixou queimada (houve queimada nos 5 s antes dela), cada marca solta um fio de fumaça cinza que sobe balançando: a seiva não fecha a queimada, e a marca segue |
  | A linha | "A seiva do Ent não fecha a queimada de Bolota e Gota." (os dois últimos que queimaram), uma por cura, no lugar de "Ent se curou." |
  | Sem tremor | nada de clarão nem tremor: o suco é a brasa pequena |
  | Reduzir movimento | sem a beira acesa, a fagulha e o respirar; a fresta esfria do mesmo jeito, as folhinhas já abertas e a fumaça parada em cima da marca |
  As capturas saíram de um servidor de teste com cinco bichinhos no Bosque (três da Brasa, um da Sombra) e uma sessão de
  Reunião, congelado em cada tempo, com os golpes antes de uma cura voltados para o Ent.
- **O fogo triplo do Dragão na luta solta: ele pede o tanque** (11/12/2026; a regra: `petreunion.SKILLS["sopro"]` e
  `petdefense.BOSS_TUNE["dragao"]["bare"]`, a lore: "Não corre atrás de ninguém: espera chegar perto e sopra"). Na luta
  solta (o evento, o covil, a Reunião e a Rainha), a cada 8 s o sopro vai no mais perto, com 2 s sem bater: sem Provocação,
  o fogo sai triplo; com ela, normal. A reprise traz `breaths` (`[t, irmão, bichinho, 3 ou 1]`: 3, o triplo; 1, o tanque
  segurou), no mesmo segundo do golpe `sopro` em `hits`; a luta sai idêntica com o campo (conferido com a mesma semente). A
  cena (`petDragaoFireball` com `hot` e `guard`, `petDragaoGuard`, `petDragaoScorched`, `PET_BOSS_MOVES.dragao`,
  `petReuPrep` com `blazes`) faz:
  | O quê | Como |
  |---|---|
  | O fogo triplo | os três tempos maiores: a puxada junta 9 brasas de 15 px (eram 6 de 10), a bola tem 6 px com o miolo branco e o rastro de 6 cópias, o clarão 13×9 (era 9×6), 14 brasas mais longe, cinco chamas até 1,1 s e duas fumaças; o chão queima 1,5 vez; o número sai dourado, como o dos golpes grandes |
  | Chamuscado (3,5 s) | as chamas no corpo enquanto ele não bate (duas até 1,2 s, uma até 2 s, piscando no fim), a fuligem no corpo com duas brasas acesas, as fagulhas que sobem e a fumaça da chamuscada (`petBurntMark`); depois dos 2 s, o X some e a fuligem e a fumaça ficam até 3,5 s, sumindo em pixel |
  | O tanque segura | a bola chega do mesmo tamanho e estoura no escudo: o arco de luz na cor do Escudo (`PET_REU_ROLE.escudo.ink`, com a beira escura de fora) a 9 px do corpo, do lado de onde o fogo vem, com o escudinho no meio, que acende branco e apaga em pixel em 0,45 s; o clarão pequeno no escudo, as brasas que desviam pela borda (para cima, para baixo e para o lado do dragão), um fio de fumaça e o chão queimado só no pé do escudo. Sem chamas no corpo; o X dos 2 s sem bater segue (a regra) |
  | A linha | "Fogo triplo em Gota: chegou perto sem provocar." (curta: cabe na pílula de 390 px) ou "Tufo provocou e segurou o fogo do Dragão." |
  | Sem tremor novo | o sopro no seu segue com o tremor de sempre; o triplo não treme mais (o suco é o tamanho) |
  | Reduzir movimento | na luta solta, o anel parado de sempre (`petBossCalm`) nos dois; o triplo deixa as chamas, a fuligem e a fumaça paradas no corpo. Fora dela (`petDragaoFireball` direto), o triplo com três chamas paradas e o segurado com o escudo parado |
  O Fôlego de fogo (o momento) e a defesa do Vulcão seguem como estavam. A reprise antiga, sem `breaths`, também. As
  capturas saíram de um servidor de teste com cinco bichinhos no Vulcão e uma sessão de evento, congelado em cada tempo
  (sem o momento, para a linha aparecer; o segurado, com o sopro marcado à mão, porque os bichinhos do teste não
  provocam), e de uma folha quadro a quadro das três versões.
- **O momento de cada irmão na Reunião solta** (09/12/2026; o dono: "o chefe que dá poder no covil não pode simplesmente não
  ter esses poderes em outro contexto"): a reprise da Reunião traz o momento de cada irmão em `moments_bro` (`[início, fim,
  como, janela, irmão]`, desencontrados de 8 s), e o do chefão de evento sozinho continua em `moments`. A cena junta os dois
  por irmão (`petReuPrep`: `mos[k]`, o ataque do momento de cada um em `mfxBro` e os combos que entraram nele em `combosBro`)
  e desenha cada um no corpo dele, como o do chefão de evento: o aviso (o "!" em cima da barra de cada irmão), o `body`, o
  `over`, a cena e o chão do momento, o ataque do momento saindo do corpo de quem está nele, a marca do momento no bichinho
  (`PET_MOMENT_MARK` do irmão certo), o golpe que bate e não entra (a Casca de pedra do Golem, no irmão em que o golpe
  chegou) e o contorno dourado da janela. A linha leva o nome dele: "Golem: Casca de pedra! · 9 s", "Devorador: A fome! ·
  11 s", "Golem: Cansado: leva 50% a mais · 5 s"; com dois ao mesmo tempo, vale o que está acontecendo (o mais novo). Na
  Reunião, a página não sabe a duração do momento (a resposta da Reunião traz só o nome) e conta até o fim de verdade.

## 9. A conferência (QA de asset)

### As ferramentas

| Para | Comando |
|---|---|
| Os bichinhos pintados, por espécie, idade, ação e ficha, em folha ou andando | servidor de teste no ar e `uv run -q --with playwright python scripts/qa_bichinho.py "$SCRATCH/qa" folha.png --especies ave --resumo --acoes walk,attack,eat` (saída `.gif` para ver andando) |
| Tudo o que ele faz na página (os cuidados, os treinos, as atividades, os encontros), atrás de erro | servidor de teste no ar e `uv run -q --with playwright python scripts/qa_vida.py "$SCRATCH/qa"` (`--so par:danca` com uma saída, para ver) |
| Os itens nas telas em que aparecem, em 390, 320 e 1200 px, atrás do esticado, do que não chegou e do que vaza | servidor de teste no ar e `uv run -q --with playwright python scripts/qa_itens.py "$SCRATCH/qa"` (`--so bau,feira`, `--calmo`) |
| O sprite de reserva (corpos, fases, poses, silhuetas, sementes, raridades) | `uv run python scripts/bichinho_folha.py "$SCRATCH/folha" --modo corpos` |
| Os desenhos da página (cenas, salas das expedições, monstros, espécies, chefões, coisas, rancho, comidas, equipamento, ícones, mapas, as barracas de cada nível e a obra) | servidor de teste no ar e `uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte todas` (`--parte poderes` e `--parte combos`: os 37 poderes e os combos, um quadro em cada três na folha; `--parte habilidades` e `--parte talentos`: as doze habilidades e os 94 ícones e andando juntos num GIF a 24 quadros por segundo, com `--fundo escuro` para a noite; `--parte salas`: as 29 salas das expedições, cada uma nas três variantes, sem ele, na largura de `--largura`; `--parte barracas`: as quatro barracas do 1 ao 10 lado a lado (em outra porta que não a 8765, exporte `CARDLINE_QA_PORT`); `--parte obra`: os quadros da obra) |
| A aba como a pessoa vê (com outra sessão usando a porta 8765: `--port 8770` no servidor de teste e `CARDLINE_QA_PORT=8770` nos scripts) | `uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/qa" "#/inicio/bichinho"` (o servidor de teste não cria bichinho; para ver a cena com ele, use a cópia `scripts/qa_copia.py`) |
| As magias no tempo (os poderes por par, os combos, os golpes, as habilidades, as armas em uso e as marcas), num lugar de verdade | servidor de teste no ar e `uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --poder todos` (`--combo`, `--golpe`, `--habilidade`, `--arma`, `--marca`, `--tamanho`, `--noite`, `--calmo`; `--saida` em .gif para ver andando) |
| Os chefões, a Rainha com cada cabeça, os baús e os golpes | a mesma vitrine, com `--parte chefoes`, `rainha`, `baus` ou `golpes` |
| A luta de um chefão, quadro a quadro (o evento, a Reunião e a Rainha com as cabeças que você escolher) | servidor de teste no ar e `uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" praia --golpe tinta` (`--momento`, `--segundos`, `--fase`, `--tipo`, `--cabecas`; `--saida` em .gif para ver andando) |
| A leitura do bichinho na cena (a borda contra o fundo, o quanto fica coberto e o ruído em volta, em cada lugar e elemento, de dia e de noite) | servidor de teste no ar e `uv run -q --with playwright python scripts/bichinho_leitura.py "$SCRATCH/qa" --noite` (`--tempo` com o tempo de cada lugar; `--marcar` pinta de magenta a borda que se funde; `--ajuste "JS"` compara uma afinação sem mexer no app.js) |
| As réguas do sprite de reserva (a forma em 8×8, de relance em 6×6, os quadros que encostam na beira) | `uv run python scripts/bichinho_folha.py "$SCRATCH/folha" --modo regua` |
| Os testes do bichinho pintado (o esqueleto, as ações, a ficha, nenhum pedaço solto) | `uv run -q pytest -q tests/test_pet_rig_art.py` |
| Os testes do sprite de reserva, da folha e da leitura | `uv run -q pytest -q tests/test_pet.py tests/test_bichinho_folha.py tests/test_bichinho_leitura.py` |

As folhas se olham com a ferramenta de leitura. Para mostrar ao dono, mande o PNG.

### O checklist de cada desenho

1. A silhueta se lê em preto, em um segundo, e não se confunde com a de outro do mesmo conjunto.
2. A luz vem de cima e da esquerda, e o contorno é escuro embaixo.
3. As rampas puxam o tom (a sombra para o frio, a luz para o quente).
4. Nenhum pixel solto, serrilhado, dobrado ou em faixa sem querer; a sombra não é de travesseiro.
5. O tamanho do pixel é um só. Em cima da pintura, ele é a meia unidade da cena; nada de escala quebrada.
6. Lê no 1:1 do celular (2 vezes) e em cima dos chãos claro e escuro (`--fundo` na folha); na cena, a leitura passa
   no padrão da seção 4 (`bichinho_leitura.py`).
7. Cabe na tela dele, com o pé no lugar certo e sem encostar na borda.
8. As cores são as da paleta dele (nada de cor solta no meio do desenho).
9. A animação tem antecipação e impacto onde precisa, e para com "reduzir movimento".
10. É original: não lembra personagem nem monstro de outro jogo.
11. Fica igual na cena, na lista e na miniatura, e o teste do desenho passa.
12. A identidade vem antes (seção 1): a lore do que foi trabalhado está escrita em `docs/bichinho-lore/`, o desenho sai
    dela e a identidade de antes continua (ou a troca foi aprovada pelo dono antes do desenho).
13. As poses de uma mesma coisa têm a mesma cor e as mesmas marcas. O que só existe numa delas pisca com ele andando.
14. Ferido não sangra: o estrago é na matéria dele, e o vermelho fica no olho e na boca.
15. O corpo se confere se mexendo. O defeito de junta (a pata que se solta, a cauda que atravessa o chão) não aparece parado.
16. O que fica em volta do bichinho se confere no menor e no maior corpo: a Moringa filhote e o Tamanduá veterano.
17. A magia não promete área maior que a da regra, e dois pares do mesmo elemento se separam de longe.

### Os problemas conhecidos, por prioridade (a conferência de 18/11/2026)

Saiu das folhas de todos os modos, da vitrine inteira e da aba com um bichinho de verdade (Pico, veterano de raio e
sombra, em 390 e 1200 px, com o Cuidar, a Ficha, os Lugares e o Treino abertos), mais a leitura dos efeitos que o
servidor manda (`fx` no `pet.py`) contra os que a página desenha (`PET_FX`). A ordem é o quanto atrapalha quem joga, e dentro de cada item a correção vai da mais
barata à mais cara. O que troca a cara de algo que o dono já viu vai para ele com o antes e o depois.

**Prioridade 1: o que quem joga sente agora**

2. ~~**Originalidade (a regra que não se negocia):** o cogumelo vermelho de pintas brancas com rosto lembra o cogumelo de um
   jogo famoso de plataforma.~~ **Resolvido em 25/12/2026:** o Cogumelo tem o chapéu laranja e liso. A gosma de coroa já tinha
   saído em 19/11/2026, quando o Rei Gosma virou a Gosmatriz (seção 2).
20. ~~**O equipamento completo engole o corpo.**~~ **Resolvido em 19/11/2026** (seção 2, "O equipamento é um detalhe
    forte"): o conjunto completo, medido no miolo (sem o contorno), foi de 56%–76% de metal para 37%–50%, e o corpo se
    lê debaixo dele em 92% (antes, 66%). O que sobra: seis peças num corpo de 24 pixels ainda pesam juntas (a meta de um
    terço não coube sem as peças deixarem de ser reconhecíveis), e quando o corpo e o equipamento têm o mesmo tom (o
    prata num bichinho de rocha, o ouro num de raio) eles se fundem. Caminhos, a decidir com o dono: o corpo mostrar só
    as três peças mais raras (as outras ficam na Ficha), ou o equipamento ganhar o tom contrário ao do corpo.
4. **As poses e as expressões quase não mudam.** Nas 18 poses só mexem um ou dois pixels da boca e dos olhos: o corpo
   não agacha, não inclina, não levanta o braço, e atacar, defender, ficar triste e machucado parecem o mesmo quadro.
   No corpo vermelho os olhos somem. Correção: a pose no corpo (o comprimir e esticar, a inclinação, o braço, o pulo) e
   o olho com o claro em volta e o brilho (`petart.POSES`, `_face`, `_mouth`); a pele pontilhada mais calma perto do
   rosto, para não brigar com a expressão.
3. ~~**As silhuetas dos corpos não se separam.**~~ **Resolvido em 19/11/2026** (seção 2, "A forma-assinatura de
   cada corpo"): pela forma, de 82%–89% para 96%–98% (a bolota, de 62% para 95%); os toques na beira, de 23 mil
   para nenhum. O que sobra dele nos bichinhos de quem joga há mais tempo é o equipamento: o item 20.

**Prioridade 2: o que ainda não tem arte nem animação** (pedido do dono, 18/11/2026: "muita coisa não tem arte
associada ainda, ou temos muita oportunidade de ter animações em determinadas ações que não tem e temos muita coisa na
Hud que poderiam virar elementos visuais incorporado a área do jogo")

A prioridade 1 conserta o que existe; esta preenche o que falta. Os itens 5 e 6 dão o maior retorno pelo custo, e o
item 8 é o que mais muda a cara do jogo. O que entra na cena com os itens 8 e 9 passa pela medida da leitura (seção
4, "O herói se lê em todo lugar") e substitui um enfeite do lugar, em vez de se somar a ele.

5. **Os momentos grandes passam sem cena.** Crescer de fase (filhote, jovem, adulto, veterano), ganhar a forma nova e
   trocar o segundo elemento são as maiores mudanças no desenho dele, e a cena não mostra nada: só a subida de nível
   tem as estrelas (`app.js:4432`) e o nome embaixo (`petBanner`). Proposta: a mesma moldura do ovo (`petReveal`), com
   o brilho na cor do elemento, a silhueta piscando entre a velha e a nova, o clarão e a pose feliz. Sem tremor (o
   tremor é só do poder e do combo).
6. **Ações que respondem só com texto.** O servidor manda o efeito, e a cena não tem o desenho dele: dormir
   (`fx: dormir`), viajar e a expedição (`fx: ir`: ele some e depois reaparece entrando pela borda) e comprar na feira
   (`fx: comprar`). O `PET_FX` tem dez cenas (`app.js:3356`). Outras nove ações usam a mesma cena genérica do vestir:
   forjar (o acerto e a falha saem iguais), a estrela, o cubo, elevar, trocar o efeito, o ferreiro, girar a máquina,
   arrumar o rancho e o estilo. Proposta, da mais barata à mais cara: dormir com o "z" e a luz baixando; a partida com
   a trouxinha e a poeira; a compra com a moeda saindo e o pacote chegando; a forja com a bigorna e as faíscas (a
   falha com a fumaça); o cubo com as três peças virando uma.
7. **Telas sem desenho.**
   - ~~A Ficha não tem o retrato dele~~ (resolvido em 18/11/2026, o dono: "na parte da ficha ter uma imagem maior dele
     pra poder ver os detalhes, hoje mal dá pra entender"): o retrato (`petPortraitHtml`, `.petportrait`) abre a Ficha.
     É o idle com o que a cena põe em volta (a sombra, o rastro comprado, as faíscas do brilhante, os pontinhos do item
     épico ou lendário e a faísca do raro; o emblema do lendário já vem no desenho), recortado no que foi pintado (o filhote baixinho
     também enche o retrato) e aumentado um número inteiro de vezes, até 204 px no celular, 170 px no estreito e 240 px
     no computador, ao lado do hexágono. Os dois quadros do idle trocam no ritmo de respirar dele; com "reduzir
     movimento", fica parado no primeiro.
   - ~~Os Recursos (a mochila, `petResourcesHtml`) são só texto.~~ **Resolvido em 28/12/2026:** cada um tem o desenho que sai do baú.
   - ~~A comida aparece pequena na lista.~~ **Resolvido em 28/12/2026:** 48 px, com o dobro de detalhe.
   - Os sinais de fonte no meio do pixel: ✦ e ◆ no item único e no conjunto, ★ na raridade e ▲▼ no que a cabeça
     aprendeu. Viram os ícones de pixel de uma cor (`petIcon`).
   - O diário e "O que aconteceu" são uma lista de frases ("passou do nível 1.190…"). O ícone de cada tipo de
     acontecimento ajuda a passar o olho.
8. **Os sistemas da página viram coisas do mundo.** O dono, em 18/11/2026: "Derivar monstrinho, poderia estar em um
   item como incubadora ou algo assim dentro de um lugar do mapa como o rancho, ao derivar monstrinhos acontecer
   animação e reação dos que tão por lá, outro exemplo subir o nível do ferreiro podia ter animação dele modificando a
   loja e ela ficando mais incrementada (hoje só a Hud tem mais itens mas não reflete visualmente)". Hoje quase todo
   sistema é um painel embaixo da cena, e o mundo não muda quando a pessoa progride. Dois já seguem o caminho certo e
   são o modelo: o baú do rancho (tocar nele abre o baú, `PET_CHEST_AT`) e as bancas da Feira
   (`petStallsHtml`). O padrão está na seção 4 ("O sistema mora no mundo").

   | Sistema (o painel de hoje) | Onde mora no mundo | A animação | Quem reage |
   |---|---|---|---|
   | Os moradores do rancho (o grupo Trabalhando do painel Bichinhos, `petBichosHtml`): só uma lista, eles não aparecem na cena | andando no rancho, cada um no posto do ofício: a Brasa no braseiro, a Maré no lago, a Folha na horta, o Raio no para-raios, a Sombra garimpando, a Rocha nas pedras | o trabalho em dois quadros e a produção do dia empilhada ao lado (o pó, o peixe, as moedas) | o bichinho visita quem trabalha |
   | Derivar um monstrinho (a Reserva, `petDerive`: um diálogo) | a incubadora no rancho, um objeto novo com o ovo da vez | o ovo balança, racha e abre na cor da raridade (o `petReveal` levado para a cena) | os moradores e o bichinho chegam perto, olham e pulam quando ele sai |
   | ~~O nível das barracas (`petshop`, de 1 a 10)~~ **Feito em 18/11/2026** (seção 4, "A Feira que cresce") | a própria barraca, um desenho por nível, com o que o nível abre (no ferreiro, a fornalha no 3, a pedra no 7 e o baú da aposta no 8) | a obra: o andaime, as marteladas e a placa nova pendurada | quem atende comemora, e quem está na feira olha |
   | A máquina de cápsulas (`petMachineImg`: só no painel) | no rancho ou na praça | a manivela gira, e a cápsula cai e abre (o `petCapsule` levado para a cena) | quem está perto corre para ver |
   | ~~A expedição (`petTripsHtml`)~~ **Feita em 20/11/2026** para os moradores (seção 4, "As salas da expedição"): tocar no destino do mapa troca a cena pela sala de agora, e no mapa ele aparece no destino | a sala da viagem, no lugar da cena | a reprise das salas, com o corte seco | falta a saída pela porteira do rancho, com os moradores acenando |
   | O salão (os que morreram e se despediram: o grupo Salão do painel Bichinhos, `petBichosHtml`, e `petHallHtml` no perfil de outra pessoa) | um memorial no rancho, com uma lápide ou estatueta para cada um | a vela acesa no dia em que ele se foi | o bichinho para em frente de vez em quando |
   | A fusão e a herança (`petLegacyHtml`, `petFuse`) | um altar ou santuário | os dois entram, a luz das duas cores, e sai um | os moradores se afastam e voltam |
   | O Monstrodex e o álbum das formas (`petDexHtml`, `petAlbumHtml`) | o observatório do rancho (já existe como item) ou um mural | a figurinha nova colada na parede | |
   | Os troféus (a pílula "11 troféus") | uma estante no rancho, com uma peça por troféu | o troféu novo brilha | |

   Ordem sugerida, pelo custo e pelo retorno: os moradores na cena (o servidor já manda o sprite de cada um, em
   `petranch.residents_view`); a incubadora,
   que depende dos moradores para a reação; a máquina; a expedição; e por fim o memorial, o altar, o mural e a
   estante.
9. **Os números de cima e de baixo da cena que podem virar desenho.** Faz sentido onde o desenho substitui um texto, e
   não onde se soma a ele:
   - **A fome, a alegria, a energia e a saúde:** o corpo e o lugar contam. Ele fica magrinho, com olheira, pálido ou
     sujo, e o comedouro do rancho fica vazio. O balão já faz um pouco disso (`app.js:4443`). As barras ficam, mais
     discretas, porque a cor e o desenho não podem ser a única pista e o leitor de tela não lê o canvas.
   - **As moedas:** o monstrinho que cai solta a moeda, que voa até a pílula do topo. Hoje só o número muda.
   - **"Enquanto você estava fora…":** feito em 24/11/2026, com os baús do lugar (seção 7). A frase saiu da cena e do
     painel da defesa; o caixote no chão é tocado e abre a ficha, que é texto (o leitor de tela lê).
   - **O talento novo e a escolha única:** um "!" no balão em cima dele, que abre a Ficha. Hoje é um link embaixo das
     barras.
   - **As vidas da defesa:** desde 03/12/2026, no relicário do Primeiro Ovo (seção 4, "O relicário do Primeiro Ovo"): a
     luz desce na janela e a casca racha. A pílula "14 vidas" continua, porque o número exato não se lê no desenho.
   - **Fica como está:** o relógio, o nome do lugar e os números das forças e da experiência. São leitura rápida, e a
     cena de 108 px de altura não comporta mais nada.

**Prioridade 3: a coerência do estilo**

10. ~~**Os monstrinhos são de outro estilo.**~~ **Resolvido em 25/12/2026** (seção 2, "Os monstrinhos das fases"): as 74
   espécies foram pintadas no tom dos cenários, cada uma é um bicho, todas mudam com o elemento e o gigante tem folha própria.
11. **Os ícones repetidos:** "cuidar" e "carinho" são o mesmo coração (`PET_ICONS`). ~~Uns cinco talentos eram o mesmo círculo~~: resolvido em
   29/12/2026, cada talento tem o seu ladrilho pintado.
12. **A cor da raridade mora em três lugares** com tons diferentes (`petart.GLOWS`, mais escuro; `PET_RARITY_GLOW` e
   `PET_LOOT_GLOW` no `app.js`). Correção: uma fonte só. (A outra metade deste item, a raridade que
   não se lia no corpo, foi resolvida em 19/11/2026: seção 2, "Cada estrela muda o desenho".)
13. ~~**O equipamento é todo dourado e chapado**~~ **Resolvido em 28/12/2026** ("Os itens pintados", no alto): a raridade é a matéria da
   peça, com volume, luz e uma pedra que diz o elemento.
14. ~~**Os itens do rancho e algumas coisas são chapados**~~ **Resolvido em 20/11/2026** (seção 4, "O rancho, a casa"): os
   23 itens e as coisas fixas do rancho (a cabana, a casinha, o poço, a caixa de correio, a cerca, a horta e o laguinho)
   ganharam o material, o contorno seletivo, a sombra de contato e o tamanho pela raridade. Falta o resto das coisas de uso
   geral do cenário (a barraca de praia, a lâmpada, o banco...), que não são do rancho.
15. ~~**Os chefões irregulares**~~ **Refeitos em 26/12/2026**, no PR que espera o aval do dono: os doze, a Rainha e os baús são pinturas
    (seção 2, "Os chefões são pinturas").

**Prioridade 4: o acabamento e a dívida**

16. ~~**O pontilhado fingindo degradê** no chão do Pico e do Abismo e na Fronteira do mapa.~~ **Resolvido em 25/12/2026**: os lugares e o
    mapa são pinturas, sem pontilhado.
1. **O bichinho some na própria cena.** Rebaixado para cá pelo dono (19/11/2026: "esse foi praticamente
    insignificante, nem consegui perceber direito a diferença, ele deveria ser um item de prioridade baixa"). Feito
    em 18/11/2026 (seção 4, "O herói se lê em todo lugar"): a medida melhorou muito (o pior caso, de 34% para 11% da
    borda fundida de noite), mas o que ela media quase não se vê na tela de quem joga. A lição está na seção 10.
17. ~~**Sprites que encostam na borda.**~~ **Resolvido em 19/11/2026**, junto com o item 3 (nenhum quadro encosta).
18. ~~**`petart._fantasma` está escrito duas vezes.**~~ **Resolvido em 19/11/2026**: ficou só o fantasma novo.
21. **A miniatura do lendário nas listas não tem escala inteira.** A casa da lista tem 48 px (o 24 em 2 vezes); o
    lendário entra recortado no que foi pintado (`petImg`, uns 26 a 30 pixels) e fica entre 1,6 e 1,85 vezes, com os
    pixels de tamanhos um pouco diferentes (no celular de tela 3x quase não se vê; no computador, sim). A barra do foco
    (36 px) já fazia isso com o de 24. A correção é a casa de 64 px para o lendário na lista (o desenho em 2 vezes, que
    passa um pouco da casa dos outros).
22. **O ouro do lendário some no corpo amarelo.** No de raio (o corpo amarelo), as asas, a crina e a borda em ouro se
    misturam com o corpo; a carta e o leque, na cor da joia, ainda se leem. A correção barata é o contorno de dentro
    mais escuro nas peças de ouro quando o corpo é quente; a cara, a peça na cor da joia no lugar do ouro.
19. **A folha de raridades** escreve a estrela do brilhante num caractere que a fonte não tem (sai um quadrado).
23. ~~**O ateliê não cresce**~~ **Feito em 24/11/2026:** o ateliê ganhou nível no `petshop` (23/11) e o desenho dele cresce
    do 1 ao 10 como o das outras barracas (seção 4, "A Feira que cresce"; a lore em `personagens/mestra-agulha.md`).
25. **As crias da Gosmatriz nascem cinzentas.** A regra dá às gosmas da divisão o elemento do lugar, e a Praça não tem
    (`roster_gosma`, `petdefense.py`): elas saem de rocha, de uma mãe de qualquer cor. A cena contorna: as crias aparecem
    escuras dentro da bolsa e voam na cor delas, e não na da mãe. Caminho, a decidir com o `bichinho-design` (é regra:
    muda a fraqueza das gosmas): as crias nascerem do elemento da mãe.
24. **O seletor das barracas no diálogo aperta em 320 px:** "Quitanda" encosta em "Boticário" e "Ferreiro" corta
    (`.petstallseg`). A correção barata é a letra e o respiro menores abaixo de 360 px.
26. **As coisas do lugar ficam na frente do chefão do evento** (19/11/2026): ele fica no meio, no fundo, e a cena pinta
    as coisas dela por cima. No Vulcão a tocha caía na cabeça do dragão (resolvido virando ele, `PET_EVENT_DIR`); na
    Pedreira, no computador, a picareta fincada no meio fica na frente do peito do Golem Colossal e corta a runa. O
    caminho é deixar livre o meio do fundo de cada lugar na hora do evento (sumir ou afastar a coisa que cai ali), que é
    mudança da cena, e não do chefão.
27. **O empurrão no Caranguejo das pedras usa a pose do golpe** (23/11/2026): o bichinho não tem a pose de empurrar, então
    na Ilha ele "bate" no caranguejo como bate na carta das Ruínas. Lê como luta, e não como empurrão. Caminho, se o dono
    quiser a diferença: uma pose `push` de 2 quadros no `petart.POSES` (o corpo inclinado para a frente, as patas
    esticadas), que serve também para o rancho (empurrar o carrinho). A miniatura do caranguejo no cartão do destino
    (24×24) corta a ponta da pinça e a pinça pequena: ele tem 34 px de largura.
28. **A Rainha das Doze atrás das coisas do lugar** (23/11/2026): é o item 26 com ela, que é a mais larga. Na Pedreira, o
    carrinho de mina cobre a cabeça do Golem; no Vulcão, a tocha passa pela bolha da cabeça da frente; na Praia, o
    guarda-sol. O caminho é o mesmo do 26. Também: o peito de nácar (a Escama) lê como uma placa clara, e não como
    escamas; a cabeça do Golem ainda parece um capacete; e o retrato do cartão (64×32) deixa as cabeças de trás pequenas
    demais para reconhecer.
29. **O manequim do ateliê atrás da fornalha em 320 px** (24/11/2026): a fornalha do ferreiro (nível 3 em diante) cobre
    parte do manequim (6 em diante), que sai 26 px para a esquerda, em celulares de 320 px; a 390 px aparece inteiro. O
    ferreiro já foi de .62 para .58 para liberar o cesto e as caixas. Caminho se incomodar: o manequim vira para dentro
    (em cima do balcão) ou o ferreiro vai mais para a esquerda.
30. **O golpe dos chefões, o que ficou para depois** (30/11/2026; resolvido em 04/12/2026): a lama do Sapo-rei sai da boca
    dele (o golpe de cada chefão, seção 8), e com "reduzir movimento" o golpe desenha só o anel parado no alvo. Com o
    movimento reduzido, a cena da defesa fica parada (o relógio dela não anda), então nada do golpe aparece: é a regra de
    antes, conferida de novo. O Mamute solta o jato da ponta da tromba levantada (a pose de golpe).
31. **Os lugares em pé que não são a Praça ainda usam o chão de 108** (04/12/2026): o Bosque, o Forte, a Gruta, a Arena, o Pico, a Praia, a Pedreira e o Vulcão em pé são o desenho de sempre
    esticado. O chão continua com o pontilhado de pixels soltos e os tufinhos de 1 px (a regra da Praça é nada de pixel
    solto), as coisas do lado (`side`) são cortadas pela beira, e o chefão de evento ainda para no pé 62, no alto da
    cena (a Praça tem o `bossFoot` dela). Os próximos lugares entram do mesmo jeito; o chão de cada um fica para o
    redesenho, quando o dono pedir.

32. **O chefão sem a queda dele sumia da luta solta** (07/12/2026, resolvido no mesmo dia): o dono viu o Sapo-rei chamado
    no grau LXV sumir da cena ("o sapo tá sumindo"). Cada chefão tinha a sua função de queda, e a
    do Sapo-rei faltava: no lugar, saía só a sombra cinza. A queda hoje é uma só para todos (`petChiefs.fall`), com o
    jeito de cada um na tabela `ENDS`, então chefão novo já entra com ela. O que fez ele cair tão cedo (no primeiro segundo da rodada,
    com o Jougofix dando cerca de 50 mil vezes a vida dele) é regra do grau do covil, do `bichinho-design`. Em 08/12 o dono viu o
    resto: com o sapo caído, a barra continuava caindo e a língua seguia engolindo o bichinho. Eram três relógios: a cena derrubava pela
    parte dos pontos (`petlive._cross`, no primeiro golpe), a barra espalha a queda pela rodada (a regra de 30/11) e a
    reprise segue até o fim. Agora a cena e o servidor usam a conta da barra: ele cai no golpe que zera a barra. A regra:
    a cena, a barra e o fim do chefão saem da mesma conta.

- **Os baús no Pico do celular** (24/11/2026): o caminho do Pico ocupa quase todo o chão a 390 px (e a 320 px, também o
  Vulcão), e a torre das arcas fica na beira do caminho, com o caixote atrás dela. A conta não acha lugar melhor sem
  mexer no caminho; a saída barata é uma posição à mão para esses dois lugares, a cara é um caminho mais curto.

- **A Reunião dos Filhos** (02/12/2026, o acabamento do evento dos três chefões; a lore em
  `docs/bichinho-lore/chefoes/reuniao-dos-filhos.md`). O pedido, com a Reunião no ar: as três barras do topo ficavam por
  cima das pílulas da cena, o Curandeiro do meio sumia atrás dos efeitos e as barras da cabeça quase não se viam. O que se
  achou: todos os golpes, poderes e combos iam no meio da cena (o tiro usava o ponto do chefão de evento, e o poder e o
  combo não passavam quem soltou), e todos os bichinhos ficavam nos postos do caminho, em cima do Curandeiro. As regras:
  | O quê | Como |
  |---|---|
  | Os três | o Escudo, o Curandeiro e o Golpe a 20%, 50% e 80% da largura, com o pé em `PET_REU_FOOT` (62). Cada grupo fica em fileiras de três na frente do irmão dele, de frente para ele (`petReuPost`), e o golpe, o poder e o combo vão no irmão de quem soltou (`petReuHit`) |
  | A faixa dos chefões | com um chefão na cena (o de evento ou os três da Reunião), a faixa de cima, até o pé dele, é só dele (o dono, 02/12/2026: um bichinho ficava desenhado em cima do chefão). `PET.band` sobe o chão (`PET_FLOOR.top`): o plano à toa, a caçada e os postos não deixam o alto do bichinho passar do pé do chefão. No chefão de evento, quem passa da primeira fileira fica na frente dela (para baixo e meio passo de lado), não mais atrás |
  | Escolher em quem bater | tocar num dos três escolhe ele como foco (`petReunionTapsHtml`: um botão transparente do meio do corpo ao pé, 46 px do desenho, 72 px ou mais no celular, longe das pílulas do topo), e tocar de novo volta ao Automático. A seta em cima da barra da cabeça marca em quem os seus estão batendo: dourada quando você escolheu, branca no Automático. A pílula embaixo à direita diz o foco ("Automático" ou "Escudo ×", que volta ao Automático). Usa a rota de sempre (`POST /api/pet/reuniao/foco`) |
  | A vida na cabeça | por cima de tudo (`petReunionHeads`, na altura 996, como a dos bichinhos na sobrevivência): a marca do papel de 5×5 com contorno (o escudo cinza `#d0dae2`, a cruz verde `#7cf09a`, o estouro vermelho `#ff6a5a`) e a barra de nove camadas de 30 px (24 no celular) e 3 de altura, com a moldura preta de 1 px, o brilho de cima e o pedaço do último golpe branco por meio segundo. A barra fica 7 px acima do alto do corpo (`petCvBox`, a caixa do que é opaco) e desce até passar das pílulas e das barras do topo (`petReuCovers`) |
  | As barras do topo | na segunda fileira, da beira esquerda até antes do chip dos objetivos, com a mesma marca de cor antes do papel; no celular, só a marca e a barra (`docs/design.md`) |
  | A aura | a do Escudo é a casca de placas cinza (cinco pixels com uma fresta, a borda escura embaixo para ler na neve) em volta dos irmãos, com um brilho que corre; a do Curandeiro, a cruz verde que sobe do corpo dos irmãos e some em pontilhado (`petFade`). As cores são as das marcas, para ligar o efeito a quem o dá |
  | A fúria | o contorno vermelho de 1 px do corpo inteiro (`petCvTint`), piscando, a veia da raiva no alto da cabeça e o fôlego curto (sobe e desce de 1 px, mais depressa). O círculo vermelho no chão de antes saiu |
  | A queda | o clarão branco do corpo, ele afundando 45% no chão em cinza frio (`petCvTint` 'cinza') e a poeira para os lados, em 1,5 s; quem já estava caído fica afundado e apagado, com o X cinza e a barra vazia. O "caiu" de antes não aparecia: as letras de pixel (`petText`) só têm os números e umas maiúsculas |
  | O poder e o combo | estouram no chão do irmão (o pé), menores: o do seu grupo a 0,8 (o poder) e 0,75 (o combo), o dos outros dois grupos a 0,55 e 0,5 (no resto, 1 e 1,3). O tremor e o clarão da cena só no do seu grupo: são três lutas numa cena, e o corpo deles fica à vista |
  | O presságio | nas 24 h antes, no lugar dela: três faixas de luz ondulando no alto, logo abaixo das pílulas, uma na cor de cada irmão (a do elemento do lugar; a Gosmatriz, perolada) e mais forte no lado em que ele vai ficar. A borda escura lê no chão claro e a luz somada (`lighter`) brilha no escuro; a força cresce até a hora (`petReunionOmen`). Com "reduzir movimento", paradas |
  | Os golpes (03/12/2026, o épico; o dono: "não pode ter chefão parado visualmente, eles precisam soltar poder e fazer suas rotinas") | cada golpe sai do corpo de quem soltou (`boss_log[6]`, `petReunionStrikes`): o desenho próprio, exato quando o ponto do desenho aceita o tamanho da Reunião (`PET_REU_EMIT`: o punho do Golem no pisão, o sifão do Kraken na tinta), ou o do chefão de evento (`PET_BOSS_SKILL`, `PET_MOMENT_STRIKE`) levado do meio da cena até o pé dele. O de área solta a onda no chão do pé dele até o último atingido (`petWaveBand`); o genérico junta a carga no corpo antes. A Ave-trovão mergulha até o alvo na arrancada e volta, com os rastros. O Golpe firme estoura a bola na boca dele (`petStrikeFizzle`). O tremor só no golpe de quem bate nos seus |
  | Os momentos | os três, não só o do foco: cada um com o desenho do chefão de evento (`PET_MOMENT_FX`: a Casca de pedra, a Nuvem de tinta, a Tempestade, a nevasca, o apagão), o aviso e o cansaço, a caixa `B` de cada um (`petReuLayout`) e o nome na faixa |
  | O ocioso | cada um vira para o próprio grupo; quem está sem grupo inclina para o vizinho (4 px, balançando) e vira para ele; antes de cada golpe, a pose de carga; furioso, o fôlego curto. Os três ficam na frente das coisas do cenário (altura 990: o monte de areia da Pedreira passava por cima do Kraken) |
  | O combo dos chefões | o anel de runas vermelho e dourado no chão (`petReuRunes`), que fecha na antecipação de 0,8 s enquanto os dois juntam a carga; os feixes grossos dos dois até o meio, o clarão, o combo a 0,95 (o dos bichinhos fica entre 0,5 e 0,75), o choque vermelho em cada atingido, o tremor e o clarão vermelho, mais fortes quando pega o seu grupo. Quem cai por ele leva o clarão, o choque de 20 px e as lascas vermelhas |
  | O pino | as três silhuetas em 20 px (`petReunionPinFigs`): no anúncio, pretas com o contorno na cor de cada um (o vale sabe que vêm, não quem); quando chegam, o desenho com o anel vermelho do evento, e quem caiu, cinza. O selo tem a coroa apagada da mãe que sonha e a hora curta ("1d", "9h", "agora"), vermelho escuro no anúncio e o do evento depois; perto da beira direita, a pílula cresce para dentro |

- **A Reunião solta** (03/12/2026; a luta em `docs/bichinho-chefoes-luta.md`, "A luta solta no jogo"). O dono, depois da
  primeira Reunião, na Pedreira: "todos se embolaram no mesmo lugar", "o golpe em área do kraken nem parece que empurrou e
  deixou os bichinhos lentos", "O healer não parecia tá curando", "O cara que defende mesmo [...] caiu no mesmo tempo que os
  outros", "virou monte de coisa flat, sem personalidade"; e o pedido: "solta os chefes estilo arena também e solta os bichos
  estilo arena, onde tem dois times". A reprise da luta solta (`replay.free`) traz o campo em pé (70 × 110), o caminho de
  cada um e cada golpe com quem deu e quem levou, e a cena só desenha (`petReuFreeDraw`). A tabela de cima continua valendo
  para a reprise antiga (o chefão de evento, o chamado e a Rainha); na Reunião, vale esta:
  | O quê | Como |
  |---|---|
  | O campo | de ponta a ponta na largura (8 px de margem) e, na Praça em pé, do alto do largo (y 96, o pé dos irmãos) até a entrada (y 264, acima dos botões redondos do celular): a luta fica no largo da rosa dos ventos, e quem volta sobe pelo caminho de baixo (`petReuField`). O achatado do campo (0,6 a 0,7) é o do chão pintado: o octógono do largo tem 0,6. Nas cenas baixas (108), o campo achata até elas ficarem em pé |
  | Os três | andam pelo caminho deles, com o corpo em z 1,1 × 1,3 na Praça (o dono, 10/12/2026: "aumentar o tamanho dos chefes pra eles parecerem mais imponência, acho que uns 30% a mais"), o pé na ordem da profundidade (12 px à frente, para quem encosta neles ficar atrás do corpo: o Devorador é baixo e sumia atrás dos bichinhos) e o contorno de 1 px na cor do papel por cima da multidão (`petReuRim`, a 70%): o corpo continua lido com os bichinhos na frente. Furioso, o contorno é vermelho e pisca. Viram para o alvo do golpe deles ou para o bichinho mais perto; a pose de carga antes de cada golpe, cura, chamado e ninhada (`petReuAct`), e a de soltar depois |
  | Ninguém embolado | o corpo desenhado é maior que o tamanho na regra (o irmão tem 6 de raio, o bichinho fica a 5 do outro), então só o desenho afasta: os bichinhos colados se separam na elipse de 15 × 7 px, quem está dentro do pé de um irmão sai para a beira dele, nunca mais que 12 px do lugar da regra; dois irmãos colados se afastam até 14 px (`petReuFrame`). Quem sai do aviso do combo de uma vez, na regra, corre até o lado de fora em 0,35 s, com o "!" e a poeira |
  | O seu e o foco | o anel no chão de cada bichinho na cor do irmão em que ele bate (o cinza do Escudo, o verde do Curandeiro, o vermelho do Golpe); o seu, dourado e maior, com a moldura dourada na vida. A seta em cima da barra do irmão do seu foco, como antes |
  | As vidas | a de cada irmão em cima da cabeça, andando com ele (a marca do papel e as nove camadas; a moldura acende verde na cura), e as três do topo andam com a rodada (`petReuBarsLive`: a vida está no caminho de cada um). A de cada bichinho em cima da cabeça (14 px, o pedaço que a pancada levou fica branco meio segundo) |
  | O chamado do Escudo | o grito (três arcos grossos que abrem dos dois lados da cabeça e o "!" grande), o anel do alcance (`taunt_r`) que abre no chão na cor do Escudo e o laço até cada um que ele puxou: forte no grito, depois pontilhado andando até soltar, e o escudinho em cima da vida de quem está no agro |
  | A cura | a curandeira junta a luz verde, o fio de gelatina verde que ondula vai dela até quem recebe (com a gota correndo nele), as cruzes sobem, a moldura da barra acende verde, a ponta da barra brilha e o número verde sobe, na mesma unidade dos golpes dos bichinhos (`pts`: o "+1,2K" da cura e o "-1,3K" do Taku se comparam). Nela mesma, as gotas voltam para o corpo |
  | O porradeiro | antes da arrancada, a mira em quem ele vai pular (o anel vermelho que fecha no pé e o "!"); o salto com o rastro de cada um (as cópias do corpo na cor dele; o raio da Ave-trovão; o vento e as penas do Grifo) e o risco no chão; na pancada, as garras dele maiores, o clarão e o choque na rampa dele, o número dourado e o tremor quando é o seu. O golpe de sempre é o de cada um (as garras em brasa, em raio, em vento ou em sombra; a mordida do Devorador), desde 04/12/2026 |
  | O combo dos irmãos | o aviso no chão durante os 2 s, no raio da regra: o miolo vermelho ralo, o relógio laranja que enche do meio até a borda no estouro, o anel vermelho e dourado que gira e o "!" piscando na reta final. A metade de lá fica embaixo de quem está dentro e a de cá na frente (quem está no círculo se vê dentro dele). Os dois juntam a carga e soltam os feixes até o meio; no estouro, o combo dos elementos deles a 0,95 com o nome na faixa ("Combo dos irmãos: Estrela cadente!"), o choque em cada um que ficou e o número dourado; o tremor e o clarão vermelho só se pegar o seu |
  | A onda e o golpe da lore | desde 04/12/2026, o golpe de cada um, o mesmo do covil (`PET_BOSS_MOVES`, a regra acima, "O golpe de cada chefão"). A onda de sempre abre do pé dele até o raio da regra (`wave_r` mais o tamanho dele), nas duas metades e no achatado do campo (`petReuWave`), na rampa dele e com o que ela levanta, 0,25 s antes da regra, e cada um apanha quando a beira chega |
  | O que fica no bichinho | durante todo o tempo que vale (`fx`, de t até `até`): atordoado (as estrelas tontas), sem bater (o X cinza), cego (a faixa escura nos olhos e as gotas roxas), preso (as raízes que sobem em volta do pé), preso nos braços (o braço do Kraken saindo da poça de tinta e enrolado no tornozelo; a poça vai embaixo dele, em `PET_REU_UNDER`, e o laço logo na frente, na ordem da cena, e não por cima de tudo como os outros), empurrado (a poeira atrás do pé, o primeiro segundo, e a pose machucada; sem uso desde 08/12/2026, quando o empurrão do Kraken saiu), lento (as gotas azuis e a água no pé) (`PET_REU_FX`) e, desde 08/12/2026, a lama do Sapo-rei (a poça marrom e os pés atolados, `petMudMark`) e a boca dele (some até ser cuspido, `petSapoGulps`); desde 09/12/2026, a fome do Devorador (a boquinha dele na ponta da vida, que come a cura, e o que falta da barra em vinho, `petDevoradorHunger`). A página não mostra o nome do efeito (o `FX_LABEL` do `petreunion` não é lido por ninguém): o desenho é a leitura |
  | A ninhada | a bolsa dela incha, estoura (`petGosmaPop`) e as crias voam em arco até onde pousam; a cria levanta da poça, anda aos pulinhos virada para o bichinho mais perto, pisca branca no golpe com a barrinha da vida em cima e estoura em pingos quando cai (a regra acima, "As crias da Gosmatriz na Reunião"). Enquanto houver uma, a bolha de gelatina perolada em volta da mãe (ela sente a metade); desde 08/12/2026, a bolha mais forte, o estouro dela quando a última cria cai, as bolsas murchas e o golpe que afunda na cria (seção 8, "A ninhada que guarda a Gosmatriz na luta solta") |
  | O escuro | a névoa escura fecha em volta de quem some, e o golpe comum dos bichinhos atravessa o corpo e segue, sumindo (o tiro 6 da reprise); quem cai perto é comido (`petSombraCome`). Desde 09/12/2026, o escuro do Devorador na luta solta é o dele, não a névoa: a boca que fecha sobre a cena, com só a lanterna e a luz da isca acesas, e a mordida dentro (seção 8, "O escuro, a boca e a fome do Devorador na luta solta"); depois ele fica sumido com a lanterna apagada (`petDevoradorHide`). Na luta solta só a Sombra come quem cai, e desde 09/12/2026 ela sai do escuro para comer, à vista (`meals`, `scares`; seção 8, "A refeição e o susto da Sombra na luta solta"); o chão que come do Devorador (`petDevoradorCome`) fica para a defesa do caminho e para a reprise antiga |
  | O golpe dos bichinhos | o do elemento voa e acerta como na defesa; o erro (o tiro 3) passa ao lado e solta o sopro branco. O poder: o do seu a 0,5 e 60%; o dos outros a 0,35 e 45%, e só os dois mais novos (com sete na sala, o Curandeiro virava uma nuvem de fogo e de Maldição). O combo dos bichinhos com o par que soltou no mesmo irmão logo antes |
  | A queda e a volta | quem cai fica deitado onde caiu, apagado, com o baque, o relógio no chão e os segundos que faltam; meio segundo antes da volta, a luz desce na entrada, embaixo, e ele levanta lá (`petRiseFx`). O irmão que cai no meio da rodada leva a queda dele (a poça da Gosmatriz, o Mamute ajoelhando, a lanterna do Devorador apagando) e o tremor; quem já tinha caído fica nos restos, no lugar dele |
  | A linha da luta | o último acontecimento grande, curto, com o primeiro nome de cada irmão ("Mamute chamou 4 bichinhos.", "Saia do círculo vermelho!", "Devorador pulou em Taku!", "Taku caiu. Volta em 10 s."); sem nada, "Reunião · 7 de pé". No celular, a pílula desce para baixo das três barras do topo, e a do foco sobe para baixo do chip dos objetivos (embaixo fica o menu redondo) |
  | A virada da rodada | a regra começa cada rodada com todos nos lugares de começo: quem estava olhando vê cada um andar do fim da rodada anterior até lá em 1,2 s |
  | Reduzir movimento | sem os voos, o tremor, o clarão e a camada rápida; as poses, os anéis e os números ficam |

- **O chefão de evento na luta solta** (07/12/2026; o pedido do dono: o chefão de evento sai do cerco e luta solto, com um
  chefão só, como na Reunião; a regra em `docs/bichinho-chefoes-luta.md`, "O chefão de evento na luta solta"). A reprise é
  a da Reunião solta (`replay.free`, um irmão só, `k` 0) com `moments` no formato do cerco (`[início, fim, como acabou, fim
  da janela]`), e a cena é a da Reunião solta (`petReuFreeDraw`) com o momento do cerco no corpo que anda. O que muda da
  tabela de cima, só quando a reprise tem um irmão e nenhuma Reunião (sem `moments`, a cena é a mesma da Reunião):
  | O quê | Como |
  |---|---|
  | O nome e o elemento | o irmão leva o nome e o elemento do chefão (`scene.boss`): a linha diz "Dragão se curou.", "Dragão pulou em Gota!" (era "Um se curou.") e, sem nada, "4 de pé contra o Dragão" (no lugar de "Reunião · 4 de pé"); o golpe e a onda saem na rampa do elemento dele |
  | O momento no corpo | o desenho do cerco (`PET_MOMENT_FX`) com a caixa do corpo que anda (`petReuMomentBox`: o meio, o pé, o alto e a boca do que está pintado; a do Dragão e a do Sapo pelo ponto do desenho). A Casca de pedra fecha e racha a cada combo, a Nuvem de tinta apaga o Kraken e afina a cada combo, o Escorpião afunda e o montinho anda até quem o ferrão vai pegar, a Ave-trovão sobe e a sombra dela corre o campo, a papada do Sapo balança, a boca da Fome puxa as faíscas, o Escudo de vento gira em volta do Grifo e o peito do Dragão acende. A nevasca vai por cima de todos (`y` 994) e as raízes do Ent no chão, embaixo de quem pisa nelas, com 1,8 vez o comprimento do cerco (o corpo é menor e o campo maior: elas correm até perto de quem bate) |
  | O que some com ele | sumida no céu, enterrado ou na tinta, sem o contorno do papel (ele revelava a silhueta por cima da nuvem); na casca, também sem contorno (a pedra é a silhueta). Sumida ou enterrado, sem a barra da cabeça: a vida fica na faixa do topo |
  | O aviso | 1 s antes: a pose de antecipação e o "!" amarelo em 2 vezes, piscando, no lugar da seta em cima da barra (`petReuWarn`, em `y` 999: as barras dos bichinhos ficam na mesma altura e cobriam o de 1 vez) |
  | O ataque do momento | é o efeito sem golpe junto na reprise (`fx` no tempo do momento que nenhum golpe da lore explica; o pisão atordoa, o sopro desarma, a tinta cega e as raízes prendem, um por alvo: `petReuPrep`, `mfx`). Sai do corpo dele até o bichinho, como no cerco (`PET_MOMENT_FREE`): o raio da Tempestade cai do alto da cena, a bola de fogo do Fôlego sai da boca num arco menor (10 em vez de 16), a rajada sai do meio do corpo e a língua estica, gruda e volta com ele (o engolido some do campo, com o anel e a vida, até ser cuspido: `D.gulp`). Desde 08/12/2026, a língua do momento é a mesma do golpe da lore (`petSapoGulps`, seção 8, "A língua e a lama do Sapo-rei na luta solta") |
  | A marca no bichinho | a do cerco (`PET_MOMENT_MARK`, as funções `petBurntMark`, `petGustMark` e `petFrostMark`, que o cerco também chama): chamuscado pelo Fôlego, picado pelo ferrão do fim, o vento nos olhos da rajada, a geada no pé e o floco da nevasca (`slow`, e `chill` se a reprise mandar o lento assim). O resto usa `PET_REU_FX` (as estrelas, a tinta nos olhos) |
  | O golpe que não entra | na Casca de pedra e na Raiz funda, o golpe barrado (o tiro 6) bate e solta as lascas para cima (`petReuGlance`, na cor da pedra ou da casca da árvore); nos outros, atravessa como no escuro |
  | A janela de castigo | ele baixa 2 px e para de flutuar, sua (`petMomentTired`, sem o limite da linha 34 do cerco) e o contorno vira dourado, piscando: a hora de bater se vê no meio da multidão |
  | O fim | pela resposta: o clarão e o choque dourado no pé (`PET_ANSWER_K`), além do desenho de cada um (a casca estoura, a tinta se espalha rala, o Escorpião é arrancado, as raízes se partem). No tempo, só o desenho do cerco (a casca abre de cima, a tinta grossa, ele sai da areia devagar com o ferrão, as raízes voltam) |
  | A linha da luta | o momento vem antes de tudo, menos da queda do seu: "Fôlego de fogo! · 7 s" (os segundos até o fim do tempo, então a resposta corta a conta), "A casca quebrou!", "A tinta limpou!", "Arrancado da areia!" ou "A raiz saiu do chão!" por 1,8 s no fim pela resposta, e "Cansado: leva 50% a mais · 3 s" (Cansada na Ave-trovão) na janela. Nas cenas em pé, no celular, a pílula desce para baixo da faixa do chefão (`top: 68px`): o nome do momento é mais comprido e passava por cima dela. No computador, a linha vai para o cartão do lado, como antes |

- **A Rainha das Doze na luta solta** (07/12/2026; o pedido: a Rainha vai para a luta solta na forma da fase, o chefão
  sorteado de cada terço da vida, e aparece como ela mesma, não com o sprite do filho). A reprise traz o irmão com a `key`
  da forma (`devoradorrei`, `golem`...), e `scene.boss.queen` traz `as`, `phase`, `heads`, `immune` e `until`. Ela continua
  sendo a serpente coroada do cerco (`petQueenCv`), com a cabeça da forma da rodada na frente e as outras duas atrás, e luta
  com o jeito do filho. O que muda da tabela de cima, só quando `scene.boss.queen` existe:
  | O quê | Como |
  |---|---|
  | O corpo | `petQueenFree`: a cabeça da frente é a `key` da reprise (a fonte de verdade da rodada) e a fase é a posição dela em `queen.heads` (sem a lista, `queen.phase`). A que já lutou pende atrás. A barra, o meio do corpo e quem ela empurra usam o corpo sem os pescoços (`PET_QUEEN_BODY`), porque eles balançam |
  | O bote | a cabeça da frente tem duas pinturas, a calma e a do bote. Na carga (`atk` 1), o pescoço recua; quando solta (`atk` 2), a boca abre e ele avança; na janela de castigo (`atk` 5), ele afunda na enroscada. Com quem pisa ou ferroa (o Mamute, o Golem, o Ent e o Escorpião-rei), a garra da cauda desce no chão junto. É o mesmo `atk` dos filhos (`petReuAct`, o aviso do momento, a Fome) |
  | De onde sai | o golpe da forma (`PET_BOSS_MOVES`) sai da boca da cabeça da frente. O pisão do Mamute e do Golem e a raiz do Ent saem da garra da cauda, no chão, e o ferrão, da ponta dela (`garra` e `ferrao`, na receita). O momento usa a boca dela (`petReuMomentBox`), e quem a Sombra ou o Devorador come manda o brilho até a boca dela (o `at` de `petSombraCome` e `petDevoradorCome`) |
  | O que é do filho e não entra | o que anda no corpo do filho (`petChiefs.live`) não é desenhado nela, porque os pontos são do corpo dele. Só a lanterna do Devorador continua acesa na cabeça dela. O resto do jeito dele vale com o desenho dela: o escuro do Devorador, o afundar da Sombra, a arrancada com as cópias do corpo (a Ave e o Grifo com a silhueta branca dela) e o `body` do momento (sobe, afunda, some na tinta) |
  | A imunidade | enquanto `queen.immune` vale pela hora de verdade (`replay_since` mais o segundo da rodada, contra `until`), a bolha do cerco em volta da cabeça da frente (`petQueenFreeMark`, `petQueenShield`). No escuro do Devorador ela fica fraca (40%), e some junto com a Sombra afundada (`petVeil`). O combo com o elemento dela (`kind` 5, um dos dois elementos do par igual ao da forma, dentro da janela) não estoura: os dois raios vão até a bolha, no lado virado para quem soltou (`petQueenShieldAt(sx, sy, Q)`), batem com o tink do cerco (`petSealTink`, 0,5 s) e sobe "IMUNE" na cor clara do elemento no lugar do dano, sem o tremor do poder; a linha diz "Imune a Sombra: o combo não pega". Para o "IMUNE", a fonte de pixel ganhou o I e o U (`PET_GLYPHS.dI`, `dU`) |
  | A troca de cabeça | a mesma do cerco: quando a fase sobe na frente de quem olha, o clarão branco de dois quadros e o anel do elemento que abre em volta da cabeça nova (`PET.reuQueenSwap`, 14 quadros) |
  | A queda | `petQueenFall`: o clarão, o chão se abre numa cova de terra revirada, ela desce com a roda por último, e fica o ninho: a pele que ela largou e o ovo de nácar, com a estrela piscando. Com "reduzir movimento", o ninho direto |
  | No campo | a caixa dela não é simétrica (a cabeça vai longe do pé): ela fica dentro da cena pela caixa de verdade e mais 4 px para a bolha, e os bichinhos se afastam do meio do desenho, não do pé |
  | O cartão | o texto da fase diz que a cabeça da frente luta como o chefão dela e que o combo com o elemento dela não pega nos 20 minutos; o texto do covil também perdeu o poder de 6 em 6 s |

### O desfecho da Rainha (22/12/2026)

A cena do resultado (`petQueenStage`, 104 de altura, 2 ou 3 vezes) usa o que já existia: o chão do lugar (`petScenery`), ela
(`petQueenCv`), a queda com o ovo (`petQueenFall`) e os bichinhos com o desenho deles. Três tempos: 1,5 s em pé sob o vinho, 4 s
de queda, em que o vinho sai e a cor do lugar volta, e o ovo com o halo de ouro. Se a relíquia saiu, ela voa 2 s até quem ganhou.
Os bichinhos ficam dos dois lados do ovo, virados para ele, com quem olha sempre na cena; o 1º leva a coroa. Consertado junto: no
último quadro da queda a opacidade do buraco ficava negativa, o canvas a ignorava e o buraco voltava preto (também na luta ao
vivo). Conta que chega a zero por divisão leva `Math.max(0, …)` antes de virar `globalAlpha`.

### Pendências da Rainha no lugar (14/12/2026)

- A oferenda foi conferida com os dados reais (a cópia, o Bosque, no celular e no computador). Ela no campo, só na
  vitrine (a Praia, o Vulcão e a Gruta, e o mapa no Vulcão): na terça, olhar a cena de verdade e a fronteira (a mancha
  ainda não foi vista no chão da fronteira).
- ~~O véu vai por cima dela também e a apagava.~~ Resolvido em 26/12/2026: a roda das joias abre uma luz no véu (`PET_QUEEN_VEIL.light`).

### Pendências do ateliê (03/12/2026)

- **O chapéu e a tinta adormecidos no código.** Saíram da loja e do corpo, mas continuam lá: o `paint`, o `hat` e o `hat_colors` do
  `petart.sprite` e o `_hat`, e o desenho do chapéu de explorador nos achados da expedição (`achado-explorador`, que não cai
  mais). Saem junto com quem mexer no `petart.py`.
- **A fagulha no fundo claro.** A brasa branca do começo some no verde claro do visor (o ícone da loja); na cena, sobre a
  grama e as pedras, lê bem. Correção barata, se incomodar: o contorno de um pixel mais escuro só no ícone.

### Pendências da chocadeira e do cristal (03/12/2026)

- **O ovo nos baús de antes de 11/12/2026** não traz o desenho dele (o baú não guardava o `egg_ids`): a ficha usa o ovo
  creme da expedição, vestido pelo tipo do baú (a Rainha, lendário; a Reunião, raro ou melhor).
- **A cerejeira da Praça cobre a pilha das arcas** quando o lugar escolhido fica atrás dela (`petLootSpots` não conta as
  copas): a abertura acontece por trás das folhas. Visto ao conferir o ovo (11/12/2026); é do lugar, não do ovo.

- **O nome depois de ver:** a página manda o nome novo em `POST /api/pet/eggs/name` (`{pet_id, name}`, devolve o `view`),
  que o servidor ainda precisa ter; sem ela, o nome sugerido fica.
- **Os textos do servidor** que ainda dizem a raridade do ovo (o aviso do sino, a linha do diário e o "ovo lendário" do
  chamado da Rainha no covil) são do backend.
- **A fusão sem o desenho do ovo:** se o servidor passar a mandar o `egg` no resultado da fusão, a casca sai a dele.
- A chocadeira foi conferida na cena do rancho a 390 e 1200 px com ovos simulados; com o servidor no ar, falta olhar a
  primeira abertura de verdade.

### Pendências de arte da Reunião dos Filhos (02/12/2026)

- **O baú da Reunião no mapa e na cena com dados de verdade** (03/12/2026): conferido na folha (`PET_LOOT_ART`, a pilha
  com as outras arcas) e na ficha com dados montados à mão; a primeira Reunião com o baú novo pede uma olhada no pino e na
  abertura.

- **Os golpes levados do chefão de evento** (o Dragão, o Escorpião, a Sombra, o Grifo) saem do pé certo, mas no tamanho do
  evento: o ponto da boca fica alguns pixels mais longe. Conferido só na Pedreira (o Golem, o Kraken e a Ave-trovão).
- **A Praça em pé no celular**: conferida em 03/12/2026 com a Reunião solta (390, 320 e 1200 px).
- **A Reunião solta, o que ficou** (03/12/2026): com sete bichinhos, a luta fica no terço de cima do largo, colada nos três
  (a regra põe todos a 5 de distância e o Golpe em cima de quem mais bate): o desenho afasta até 12 px, mas a multidão
  continua cheia. A distância mínima da regra (`petreunion.SEP`) subiu para 8, o tamanho do bichinho no campo (04/12, o
  `bichinho-design`: a luta leva o mesmo tempo, 122 min contra 120); falta conferir na cena de terça. As crias e os golpes
  de cada irmão ganharam o desenho deles em 04/12/2026 (seção 8). As cenas baixas achatam o campo até ficarem em pé.
- **A sala cheia esconde o golpe** (04/12/2026, nas capturas com a sala de 03/12): com sete bichinhos colados nos três, o
  golpe de cada irmão passa por cima de muita gente e se lê pior que na folha; no covil, o combo dos bichinhos no chefão
  (o Fogo-fátuo, o Vapor) cobre a carga na boca dele. Caminho barato, se o dono achar pouco: a carga do chefão com o
  halo um pouco maior, e o combo dos outros mais ralo enquanto o chefão carrega.
- **O desenho antigo da Reunião** (`petReunionStrikes`, `PET_REU_EMIT`, a faixa dos três parados) não é mais chamado: a
  reprise da Reunião é a solta. Sai quando a luta solta virar a de todos os chefões.
- **O golpe do momento** (`PET_MOMENT_STRIKE`, de 30 em 30 s no covil) continua o de 23/11/2026; não entrou nesta
  rodada.
- **O presságio na gruta** fica fraco: as cores do Escudo (rocha) e do Golpe (sombra) são as do próprio lugar.
- **Os efeitos saem na camada de cima** (`petLive`), então nada da cena (a barra, a seta) passa por cima deles. O combo do
  grupo de quem olha já não cobre o irmão (03/12/2026, o véu de `PET_ON_BOSS`), mas ainda fica por cima da barra.
- **A Rainha das Doze como chefão de evento** não foi conferida com a faixa de cima (`PET.band` usa o pé 62, e ela é maior).

### Pendências do chefão de evento na luta solta (07/12/2026)
- **A Rainha na luta solta** (07/12/2026), o que ficou:
  - A lore (`docs/bichinho-lore/chefoes/rainha-das-doze.md`) ainda diz que ela solta o poder a cada 6 s: quem mexe na
    lore é o `bichinho-design`, junto com a regra.
  - Com a sala cheia, os bichinhos de cima ficam em cima do pescoço e da cabeça da frente (a regra põe todos colados nela,
    e a cabeça vai longe do pé); o contorno do papel por cima da multidão segura a leitura. Caminho barato, se o dono achar
    pouco: o afastamento do desenho (`petReuFrame`) pela caixa dela inteira, não só pela elipse do pé.
  - O anel da troca de cabeça na cor da Rocha (o Golem) é cinza e quase não se vê no chão escuro do Vulcão; é o mesmo do
    cerco.
  - A queda e o ovo foram vistos só na folha (a rodada de teste não derruba ela).
  - Conferido no Vulcão nas três fases (o Devorador, o Golem e o Mamute) a 390, 320 e 1200 px, nos dois temas; o tink, com
    um combo forçado na reprise, só no navegador.
- **O `petText` só tem números e algumas maiúsculas** (achado em 07/12/2026): o "quebrou!" do Golpe firme no cerco
  (`app.js`, `skill === 'interrompido'`) não aparece, porque a fonte de pixel não tem minúsculas. Correção barata: escrever
  "QUEBROU" e pôr as letras que faltam (Q, R, O) na fonte, como o I e o U do "IMUNE".
- **O popover das vantagens do chefão no computador**: ele abre centrado no botão e, no tema claro, a ponta da esquerda
  passa por cima da cena escura, e o texto escuro fica difícil de ler ali. É o popover de todo o site (`openInfo`); a
  correção é do `layout`.

- **As cenas baixas** (Dunas, Geleira, Pântano, Cidadela e Abismo): o campo da luta solta começa no alto da cena (y 40) e o
  chefão fica embaixo das pílulas e da faixa do topo, com a barra da cabeça atrás delas. Vale para a luta inteira, não só
  para o momento. O caminho certo é o que o Vulcão já fez: o lugar em pé (`PET_TALL`). O barato, se não der: a faixa do
  chefão nas medidas das capas (`petReuCovers`) e o campo começando mais baixo só no chefão de evento.
- **A nevasca na Geleira** quase não se vê: o branco que embaça é da cor do chão. A geada no pé de cada bichinho carrega a
  leitura; se o dono achar pouco, o floco maior e um azul frio no véu.
- **A Fome do Devorador na luta solta**: desde 09/12/2026 o golpe dele é o escuro com a boca, e o momento (A fome) aparece no evento e na Reunião
  (a linha diz "A fome! · 11 s"). Falta conferir o desenho do momento com a boca aberta e as faíscas no navegador, com calma:
  na reprise, o combo que ela come chega como o tiro 6 (o que atravessa), e a cena o desenha atravessando o corpo, como no
  escuro, e não sendo comido.
- **O ataque do momento no segundo do fim**: a reprise solta mais um ataque no mesmo segundo em que o momento acaba (o sexto
  raio da Tempestade, o quinto fogo do Fôlego, a segunda nevasca e a segunda tinta que duram mais 12 e 10 s depois do fim, o
  segundo engolido do Sapo, que fica 8 s dentro dele já na janela). A cena desenha o que a reprise traz; a regra é do
  `bichinho-design`. Desde 08/12/2026, quem o Sapo pega de novo já dentro não é cuspido: a papada pula e o cuspe fica para o
  fim (`P.gulps`).
- **A Reunião não foi vista no navegador** nesta rodada (ela é às terças): o que mudou só vale com um irmão e sem Reunião, e
  a conferência foi pelo código.

### Pendências da língua e da lama do Sapo-rei (08/12/2026)
- **Quem está na boca ainda apanha na regra**: a reprise manda a onda (com o dano) e a lama em quem a língua engoliu, e a
  língua pode escolher quem já está dentro (o momento e a língua no mesmo bichinho). A cena esconde a onda e o número de quem
  está dentro e junta as pegas (a papada pula), mas o certo é a regra: quem está na boca fora do alcance da onda e da língua.
  É do `bichinho-design` (`petreunion.fight`).
- **A sala colada nele**: no evento, a sala fica a poucos pixels da boca e a língua sai curta; quem lê a pega é a papada que
  enche e a linha ("Sapo-rei engoliu Musgo."). Na Reunião, com o campo maior, a língua atravessa a cena.
- **O Pântano é uma cena baixa** (o item das cenas baixas, acima): no evento, a faixa do chefão cobre a coroa e os olhos dele
  a 390 px; a boca, a língua e a papada ficam abaixo dela e à vista. O certo é o Pântano em pé.
- **A Rainha com a cabeça do Sapo-rei** usa a boca da cabeça da frente para a língua e a papada (`petSapoFreeMouth`), sem a
  fenda redesenhada por cima (a cabeça é outra): não foi vista no navegador.
- **O cerco antigo** (`PET_MOMENT_STRIKE.saporei`, o caminho de dez em dez) continua com a língua de 23/11/2026, sem o cuspe:
  só vale para a reprise antiga.

### Pendências do escuro, da boca e da fome do Devorador (09/12/2026)
- **Duas palavras "fome"**: o momento do evento se chama A fome (come o combo e o poder) e o efeito da mordida também se chama
  `fome` (não se cura). Na linha da luta, "A fome! · 11 s" aparece enquanto os mordidos estão com a boquinha na vida. O
  desenho separa os dois (a boca aberta dele com as faíscas, de um lado; a boquinha na vida de quem foi mordido, do outro),
  mas o nome é um só. É do dono e do `bichinho-chefoes`: trocar o nome de um dos dois (por exemplo, o efeito vira "a mordida"
  e o momento continua A fome).
- **A mordida e a arrancada no mesmo segundo**: a regra de antes (a boca de 6 em 6 s e a arrancada de 8 em 8) juntava as duas a
  cada 24 s. Com o escuro de 7 em 7 s, a coincidência ficou mais rara, mas pode acontecer (as cópias roxas do salto passam
  por cima da boca, no escuro). A cena desenha o que a reprise traz; separar os relógios é da regra.
- **A linha da mordida perde para a do momento**: enquanto A fome (ou outro momento de um irmão) vale, a linha mostra o
  momento ("A fome! · 7 s") e não "Devorador mordeu Taku no escuro." nem "Mordida: sem cura · 4 s". O desenho conta a
  mordida; se o dono quiser a linha, o peso da mordida no seu sobe para 3 (passa à frente do momento).
- **A Reunião não conta a duração do momento**: a resposta da Reunião (`petreunion.state`, `bros[].moment`) traz só o nome;
  a linha conta até o fim de verdade, que pode ser antes (pela resposta). O certo é a resposta trazer o `len`, como o do
  chefão de evento (o `bichinho-chefoes` e o contrato das automações).
- **Os dentes no celular**: a 390 px a cena do Abismo tem 216 px de altura, e com a boca fechada os dentes de baixo cobrem
  quem está no pé da cena por 0,7 s; a luz da isca abre o furo em quem ele morde, e os outros ficam no escuro (é a leitura do
  escuro). Se o dono achar demais, a boca de baixo mais rasa que a de cima (como a do corpo).
- **A sala colada nele**: no evento, quem ele morde costuma estar encostado na boca dele, e a cabeça que morde passa por
  cima da cabeça de verdade (a junta encurta até a boca dele, de 17 para 10 px, e abre menos). Lê como a boca dele
  avançando; se o dono achar duas cabeças, o caminho barato é, colado nele, só a mordida fechando (sem a cabeça aberta).
- **O covil e a Rainha** não foram vistos no navegador: só o chefão de evento e a Reunião no Abismo. A Rainha com a cabeça
  dele usa a boca e a cabeça da frente (`l.Q.mouth`, `l.Q.head`) para a isca e para a lanterna no escuro.
- **A boquinha na beira da cena**: quem está colado na beira direita tem a boquinha cortada (ela fica à direita da vida).

### Pendências da refeição e do susto da Sombra (09/12/2026)
- **O clarão do acerto na refeição (resolvido em 09/12/2026, com o dono)**: à vista, com a sala inteira batendo nela, o
  branco do acerto (0,45) a deixava cinza e transparente. Na refeição (`meal.st === 'eat'`, `petReuBody`) ele desce para
  0,2, só nela; os outros irmãos seguem com 0,45.
- **Na sala cheia, quase toda refeição é espantada**: na rodada refeita para a captura (nove bichinhos, os mais fracos perto
  dela), dez de onze refeições terminaram no susto. O desenho do gole quase não aparece no jogo de verdade com sala grande. O dono aceitou assim (09/12/2026: na sala
  forte quase ninguém cai). É
  da regra (`bichinho-chefoes`, `bichinho-design`): o poder que espanta, o tempo da refeição ou o raio.
- **O "!" no celular**: a 390 px ele tem 2 px de largura na cena (4 na tela) e fica do lado de lá de quem caiu; quando ela
  está na beira da cena, ele pode sair dela. Se o dono achar pequeno, o "!" em dois tamanhos (maior no celular).
- **O covil, a Rainha e a Reunião** não foram vistos no navegador: só o chefão de evento na Gruta. Na Rainha com a cabeça
  dela, o recuo do corpo não aparece (só o clarão, a onda, a fumaça e o "!"), e as gotas vão para a boca da cabeça da frente.

### Pendências do ferrão e do veneno do Escorpião-rei (09/12/2026)
- **A cor do veneno (resolvido em 09/12/2026, com o dono)**: o dono aprovou o verde-arroxeado (`PET_VENENO`), e ele vale
  em todo contexto: a bolsa e a gota que pinga dele bravo (`petChiefs.live`), o esguicho da defesa e do evento (`petEscorpiaoSpit`, `PET_BOSS_MOVES.escorpiao`, com o respingo
  nos outros), a marca e a ponta do ferrão do fim do Enterrado (`petEscorpiaoVenom`) e a luta solta. A casca e as faíscas
  da racha seguem em âmbar (`PET_ESCORPIAO.V`). Em âmbar, a gota no bichinho lia como chama num chefão de brasa.
- **Colado de verdade (resolvido em 09/12/2026, com o dono: fica como está)**: com a sala inteira encostada nele, a cauda
  vai curta e passa por cima do corpo; a borda verde é que a separa.
- **O covil, a Rainha e a Reunião** não foram vistos no navegador: só o chefão de evento nas Dunas. Na Rainha, a cauda sai
  da boca da cabeça da frente (`l.Q.mouth`), sem o bote do corpo.
- **O texto da habilidade na defesa** (`petdefense`, o `sopro`) continua sendo da regra.

### Pendências da ninhada da Gosmatriz (08/12/2026)
- **As bolsas murchas pesam pouco no celular**: no tamanho da luta solta (`z` 1,05 a 1,25) a bolsa tem uns 6 px, e a diferença
  entre cheia e murcha é a cor (clara com os olhos da cria contra escura e opaca). Quem carrega a leitura é a bolha (e o
  estouro dela); se o dono achar pouco, o próximo passo barato é ela ceder 1 px e parar de flutuar enquanto exposta (o que a
  janela de castigo dos outros já faz, então com cuidado para não confundir).
- **A cria cai antes do golpe chegar**: a regra derruba a cria na hora em que o golpe sai, e o estouro vem ali; o golpe
  chega 0,25 s depois, no vazio. Já era assim antes (com o estouro do elemento no ar). O certo é o estouro esperar o golpe
  (a queda em `s.down` mais 0,25 s quando quem derruba é um golpe), na cena.
- **A ninhada sai sempre da bolsa de trás**, mesmo na fase 2 e 3 da Reunião, quando ela já estourou (a pele rasgada): o
  estouro da ninhada aparece onde não há bolsa. Era assim antes.
- **A Reunião não foi vista no navegador**: a conferência foi no chefão de evento sozinho na Praça (o mesmo desenho). O
  momento antigo do cerco (`PET_MOMENT_FX.reigosma.over`, a bolha verde) ficou como estava: só vale na reprise antiga.

### Pendências de arte dos lendários de 02/12/2026

- **Os momentos das regras na luta.** A reprise grava o reflexo da Viseira do Abismo com o mesmo tipo dos espinhos (o 9),
  e a cura do poder e o revide não têm marca própria. Com a marca (um tipo novo no tiro, decisão do `bichinho-design`,
  porque mexe na reprise), sai barato: a Viseira pisca a faixa roxa e o tiro volta roxo (`PET_HIT_FX`); o Cachecol solta
  duas folhinhas que sobem de quem soltou o poder; o Colar acende a lasca do meio por meio segundo e o golpe seguinte sai
  com o brilho turquesa; as Luvas do Tremor fazem o poder crítico rachar o chão (`petMagic.mark`). Nada disso pinta
  todo quadro: só no instante do tiro, como os outros efeitos.
- **Dos dez de 29/12/2026, só dois aparecem em quem levou:** a ferida das Pinças e o corta-cura do Dente. O jantar dos Olhos, a casca que a Gosma
  atravessa, o poder que pega pela metade nas Patas e o crítico que a Obsidiana apaga pedem, como os de cima, um tipo novo no tiro.
- **O "Recursos" da ficha rola de lado no celular** com os números da conta real (902,1 mil moedas, 12,8 mil pó de
  forja): o `summary` passa de 390 px. Visto em 02/12/2026, na cópia com os dados reais; não é dos ícones novos.

### Pendências de arte do chamado de amigos (24/11/2026, a sugestão #18)

A tela do chamado saiu **funcional e sóbria**, com os padrões e o ícone que já existiam (a lista `.petshoplist`, o diálogo
estreito, a lente de vidro). Falta pedir ao `bichinho-arte`:

- ~~**O ícone do Berrante**~~: feito (o chifre de marfim; desde 07/12/2026 os três berrantes têm cada um a sua cor e o seu enfeite). Falta a mochila, que ainda é só texto.
- **O efeito de chegada** (o amigo chegando de longe ao posto do chefão) **e o de volta** (a saída do lugar quando o chefão cai
  ou vai embora), e o selo no posto do chamado ("chamado, volta às 13:00").
- **A faixa "Chamado por @fulano, volta às 13:00 [Tirar de lá]"**, hoje uma linha de texto no cartão do chefão.
- **A prévia**: o retrato do bichinho de cada amigo, o veredito (forte, ajuda, pouco, nada) com forma além da cor, e o total do time.
- **A lore de Mestre Bigorna** (ainda sem arquivo em `docs/bichinho-lore/personagens/`): o berrante vem da forja dele; o Professor
  Apito tem o apito, e os dois não se confundem.

### Para depois dos cenários pintados (25/12/2026)

O dono, sobre os três: "deixa anotado, vamos pegar depois esses pontos". Nenhum atrapalha o jogo, e todos já existiam antes da pintura:

- **O Ouriço da toca não tem desenho.** É o guardião da Trilha da mata (`pet.TRIP_GUARD`): a sala mostra a toca vazia, e a luta
  acontece sem ninguém nela. O guardião de pedra, das Ruínas, e o Caranguejo das pedras, da Ilha, têm corpo.
- ~~Os itens do rancho, o baú do equipamento e o caixote da defesa continuam desenhados em código.~~ Pintados em 28/12/2026.
- **A capa do site** (`scripts/make_landing.py`, `cardline/web/landing/bosque-noite.webp`) ainda é o Bosque de 18/12/2026, e não o
  pintado que está no jogo.

### Para depois dos bichinhos vivos (28/12/2026)

- **Outras cores de laço e outros adereços no ateliê.** Ideia do dono, para depois. A cor do laço é a raridade: a venda precisa dizer para onde ela
  vai. Passa pelo `bichinho-design`.
- **A peça de ouro do lendário**, uma por corpo: a proposta está em "Os bichinhos vivos", no alto desta bíblia. O dono adiou (28/12/2026: "não, no
  momento temos outras prioridades").
- ~~As comidas continuam em código, com o pixel maior que o do bichinho que as come.~~ Pintadas em 28/12/2026.
- **A capa do site** mostra o bichinho pintado em cima do Bosque antigo.
- **A ferramenta que corta a pintura em ossos** mora no PC do dono, fora do repositório ([o que ela faz](pets-producao.md#a-ferramenta-que-corta)).
- **O `pyproject.toml`** ainda cita `scripts/bichinho_rig.py`, que saiu. É só um comentário, num arquivo que pede a aprovação do dono.

### Para depois dos chefões pintados (26/12/2026)

- ~~Os ícones das relíquias são de 12×12, em código.~~ Pintados em 28/12/2026: é o mesmo objeto que o chefão deixa no chão.
- **O Golem ferido e cansado** tem o núcleo à vista, mas não a pedra rachada das outras quatro poses.
- **O Ent quase não se mexe andando:** o passo é o mesmo desenho com o tronco inclinado. Um passo de verdade pede outra pintura das
  raízes.

### Para depois das magias pintadas (29/12/2026)

- **A poça dos combos podia deixar ver o chão:** o Pântano, o Choque d'água e o Fogo-fátuo tapam o monstrinho que está dentro. **Proposta:** só a parte de
  chão a 78%.
- **As marcas dos chefões** (a raiz, o frio e a lentidão no bichinho) ainda são desenhadas em código. As peças pintadas das armas servem.
- **O combo dos chefões** na Reunião usa o desenho dos bichinhos. Falta a diferença.

## 10. Como esta bíblia se mantém

- Asset novo que cria um padrão (uma medida, uma rampa, um jeito de animar) entra aqui no mesmo commit.
- A decisão do dono entra com a data e a frase dele, como no `docs/design.md`.
- O problema achado na conferência entra em "Os problemas conhecidos" e sai quando for corrigido.
- A referência nova entra em "As fontes", com o que se tirou dela.
- A lore de cada coisa trabalhada (o bichinho, o lugar, o chefão, o monstrinho, o personagem) fica no arquivo dela em
  `docs/bichinho-lore/` e muda no mesmo commit do desenho, do nome ou da regra.
- **A prioridade é o que o dono vê** (a lição do item 1, 19/11/2026): a medida diz se o problema existe e quando ele
  acabou, mas não quanto ele importa. Antes de escolher o item, a pergunta é "quem joga vai perceber na primeira vez que
  abrir a aba?". O bichinho dele, que ele vê toda vez, vem antes de um caso de canto do cenário. E o antes e o depois
  se mostram com os bichinhos de verdade (os do banco, só lendo), não só com as sementes de teste: foi assim que o item
  20 apareceu.

## As fontes

Lidas em 18/11/2026, para montar esta bíblia e o agente.

- **A bíblia de arte e o guia de estilo:** o guia do [Liberated Pixel Cup](https://lpc.opengameart.org/static/LPC-Style-Guide/build/styleguide.html)
  (feito para gente de fora desenhar no mesmo estilo: a câmera de cima, uns 60°, ortográfica; a luz de cima, e de lado
  só pela esquerda e pouco; a rampa que muda o tom; o pontilhado raro) e o resumo de quatro bíblias públicas
  ([Makko](https://blog.makko.ai/what-public-game-art-bibles-say/): o estilo com referências, a paleta, o nível de
  detalhe, a câmera, a lista de assets e as regras separadas de personagem, ambiente e interface).
- **As criaturas:** [ConceptStart, linguagem das formas e silhueta](https://conceptstart.net/art-learning/improve-shape-language-silhouette-in-concept-art-design-illustration),
  [Creative Bloq, 15 dicas de criaturas](https://www.creativebloq.com/features/15-tips-for-better-creature-design) e
  [Proko, silhuetas](https://www.proko.com/course-lesson/silhouettes): a silhueta como o primeiro teste, as formas como
  um alfabeto e o reconhecimento em um segundo.
- **As expressões em tamanho pequeno:** as conversas da [Pixel Joint](https://pixeljoint.com/forum/forum_posts.asp?TID=26937)
  e do [Aseprite](https://community.aseprite.org/t/i-cannot-figure-out-these-eyes/24563): o contraste carrega a
  expressão, o cabelo e a roupa se separam da pele, e é melhor um detalhe forte do que cinco.
- **O ataque visto de cima (lida em 25/12/2026):** Slynyrd, [Pixelblog 56](https://www.slynyrd.com/blog/2025/5/23/pixelblog-56-top-down-character-attack-animation)
  e [Pixelblog 9](https://slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks), pelo resumo da busca. O que se tirou: o preparo e a
  volta são longos e o golpe é curto (o ataque de espada de lá dura 200, 50, 50, 50, 150 e 50 ms), o rastro só aparece no golpe,
  nunca no preparo nem na volta, e um quadro dele costuma bastar. O preparo longo atrapalha quem controla o herói, mas ajuda no
  inimigo: é o aviso.
- **A técnica:** o [tutorial do Arne (androidarts)](https://www.androidarts.com/pixtut/pixelart.htm) (as linhas em
  degraus, os cachos, o banding, o pillow shading, a rampa com giro de tom, o contraste guardado para o que importa), a
  [Pixel Parmesan sobre pontilhado](https://pixelparmesan.com/dithering-for-pixel-artists) e
  [sobre antisserrilhado](https://pixelparmesan.com/anti-aliasing-fundamentals-for-pixel-artists), e o
  [contorno colorido da Lospec](https://lospec.com/articles/pixel-art-outlines-part-2-using-color).
- **Os efeitos (lida em 23/11/2026):** a biblioteca [pixelfx](https://github.com/patch-gg/pixelfx) (MIT; só lida, nenhum
  código nem desenho veio dela), o guia de autoria e os efeitos arcanos (a bola, o círculo de runas, o estouro de mana) e
  a explosão pequena. O que se tirou: o estouro em três tempos (junta, o clarão branco e os anéis que abrem com a
  desaceleração cúbica, afinando e esfriando do branco para a cor), o círculo de runas achatado no chão com as de lá mais
  apagadas, a rampa de cor pela vida da partícula (o fogo esfria subindo e vira fumaça), o chão queimado que esfria do
  branco ao fuligem, as faíscas com peso e o rastro mais frio, e "linhas e luz, não preenchimento", com o miolo branco e a
  borda de 1 px. Em 24/11/2026, olhando os efeitos rodando (o `montage.gif` e o pilar de fogo), mais: a coluna de fogo
  linha a linha (a largura de cada lado com ruído, oito tons pela distância ao meio, os fios mais quentes, os pulsos que
  sobem, a borda rasgada e a coroa de línguas), as rachaduras acesas no chão, o tanto de partículas de cada estouro, a
  fumaça translúcida com luz em cima e a luz somada em volta de tudo.
  Em 30/11/2026, para os chefões, de novo só lida (clonada à parte, nada rodou e nenhum código veio), olhando a skill
  (`skills/pixelfx/SKILL.md`), o guia de autoria (`docs/AUTHORING.md`, as "acts": a carga, o congelar no contato, o alvo
  que reage), a nova de gelo, o golpe no chão (`impacts/ground-slam`) e os golpes encadeados (`moves/fireball-throw`). O
  que se tirou e virou regra (seção 8, "O golpe que tira vida"): o golpe em cadeia de deixas, o acerto preso à constante
  do efeito, a carga que acelera e pulsa, a onda como faixa na metade de cá com a beira quente e o resto ralo no Bayer, a
  hora de cada alvo pela conta inversa da desaceleração, e o alvo que reage. A licença é MIT (Copyright (c) 2026 Patch e
  Hugo Duprez); como nada foi copiado, fica só a fonte aqui.
  Em 04/12/2026, para o golpe de cada chefão, lida de novo (clonada à parte, no commit 5294518, de 12/11/2026; nada rodou
  e nenhum código veio), olhando o que é cada golpe: os golpes encadeados (`moves/earth-stomp`, `moves/dash-strike`: a
  carga para o lado contrário, a troca grande de silhueta no quadro em que solta, o congelar no contato e o golpe que
  passa do ponto), o sopro (`fire/fire-breath`: quente na boca, esfriando para a borda), a picada (`melee/thrust`: a
  estrela comprida na ponta e o anel que se solta dela), as garras (`melee/claw-swipe`: as marcas uma depois da outra,
  brancas esfriando, fechando das pontas e deixando a cicatriz pontilhada), as raízes que prendem
  (`nature/root-snare`: furam, enrolam, apertam com o estalo, seguram e se esfarelam), a laje que fura
  (`nature/earth-spike`: sobe de uma vez com as lascas, racha e afunda), o golpe no chão (`impacts/ground-slam`), as
  pontas de gelo (`ice/ice-spikes`), o respingo que estoura em coroa (`nature/acid-splash`), as mãos que sobem do chão
  (`shadow/grasping-hands`) e o raio que cai (`lightning/lightning-strike`). O que virou regra está na seção 8, "O golpe de
  cada chefão": a cadeia de deixas de cada um, o que fica atrás do alvo (as raízes de lá) e na frente, e a marca no chão
  que some devagar. A regra de lá que vale para nós: "lines and light, not fills", o miolo branco e a borda de 1 px.
- **As paletas:** [Slynyrd, Pixelblog 1](https://www.slynyrd.com/blog/2018/1/10/pixelblog-1-color-palettes) (a rampa
  com até 20° de giro por passo, a saturação no meio, nunca 0% nem 100%) e a
  [lista de paletas da Lospec](https://lospec.com/palette-list).
- **Os lugares:** [Slynyrd, Pixelblog 43 (tiles de cima)](https://slynyrd.com/blog/2023/3/26/pixelblog-43-top-down-tiles-part-2),
  [28 (o fundo dá profundidade sem roubar a leitura da frente)](https://slynyrd.com/blog/2020/5/21/pixelblog-28-side-view-tiles),
  [13 (a pedra em faces)](https://slynyrd.com/blog/2019/1/22/pixelblog-13-rocks),
  [21 (os objetos vistos de cima)](https://www.slynyrd.com/blog/2019/9/18/pixelblog-21-top-down-objects),
  [44 (a copa em tufos, sombreada como esfera)](https://www.slynyrd.com/blog/2023/5/22/pixelblog-44-top-down-trees),
  [51 (a casa do telhado para baixo, com a sombra do beiral)](https://slynyrd.com/blog/2024/7/25/pixelblog-51-city-builder) e
  [62 (o fundo em planos: o de perto mais saturado, cada um para trás mais claro)](https://www.slynyrd.com/blog/2026/5/27/pixelblog-62-landscape-backgrounds).
- **A animação:** Slynyrd, os Pixelblogs [22](https://www.slynyrd.com/blog/2019/10/21/pixelblog-22-top-down-character-sprites),
  [55](https://slynyrd.com/blog/2025/3/24/pixelblog-55-top-down-character-animation) e
  [56](https://www.slynyrd.com/blog/2025/5/23/pixelblog-56-top-down-character-attack-animation) (o boneco de partes
  lisas antes do detalhe, os ciclos de andar e de correr e o tempo de cada quadro do ataque), os
  [tutoriais do Pedro Medeiros (saint11)](https://saint11.org/blog/pixel-art-tutorials/) e os doze princípios da
  animação (Thomas e Johnston, *The Illusion of Life*).
- **Os efeitos:** [VFX Apprentice, o tempo dos efeitos](https://www.vfxapprentice.com/blog/the-soul-of-effects-what-is-timing-in-vfx)
  (a antecipação, o pico e a dissipação; o golpe que começa no pico; o ritmo lento para o que cura e o rápido para o
  que ataca) e o suco das palestras *Juice it or lose it* (Jonasson e Purho, 2012) e *The art of screenshake*
  (Nijman, 2013), [resumidas aqui](https://gamejuice.pages.dev/articles/juice-it-or-lose-it-lessons).
- **A leitura do herói na cena** (lidas em 18/11/2026, para o item 1): o escuro como uma camada com um furo em volta de
  cada luz, e o furo de borda macia em degraus, não seco;
  as quatro saídas para o herói atrás de uma coisa (sumir, pontilhar, recortar e a silhueta), escolhida a de sumir
  inteira, que é a mais limpa no pixel ([Automaton, a árvore some ou a silhueta aparece](https://automaton-media.com/en/news/do-you-make-the-tree-fade-or-show-the-characters-silhouette-game-developers-discuss-best-way-to-depict-foreground-objects/);
  [80.lv, jeitos de manter o personagem à vista](https://80.lv/articles/check-out-different-ways-to-keep-the-in-game-player-character-visible-at-all-times/));
  a ação principal no contraste mais forte da tela, e o fundo com menos saturação ([Ice Wyrm, reduzir a confusão
  visual](https://icewyrmgames.github.io/research/reducing-visual-confusion-in-your-game)); e medir o contraste contra o
  trecho do fundo que menos contrasta, não contra a média da tela ([Xbox, guia de acessibilidade 102](https://devdocs.xbox.com/gaming/accessibility/xbox-accessibility-guidelines/102)),
  que é o que a `bichinho_leitura.py` faz pixel a pixel na borda.
- **A gelatina e o chefão** (lidas em 19/11/2026, para a Gosmatriz): o [tutorial de gosmas do itch.io](https://itch.io/t/1471610/pixel-tutorial-slimes)
  (o contorno claro faz a gelatina parecer translúcida, o que está dentro aparece como uma sombra escura e o brilho sai de
  perto dele, e a base espalha para ela não parecer dura), os tons de uma cor só, o claro em cima e o escuro embaixo, e o reflexo branco pequeno, que deixa a gosma molhada; e o
  [Game Developer sobre o aviso do ataque](https://gamedeveloper.com/design/enemy-attacks-and-telegraphing) (quem joga
  precisa saber antes que o golpe vem: uma espera curta e clara, com a animação e o efeito juntos). Daí saíram o contorno
  seletivo e nunca preto, as crias escuras atrás da bolsa clara, o grito antes da divisão e a silhueta que muda a cada
  fase. A luz das fontes vem da direita; aqui, da esquerda, como em todo o resto.
- **A brasa e a lava** (lidas em 19/11/2026, para o Dragão de Brasa): a lava joga uma borda vermelha nas pedras escuras em volta;
  o [Pixel Grimoire sobre a luz](https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-4-f57f51dcfa02)
  (a borda clara vem de uma segunda luz, mais fraca, e a passagem da luz para a sombra é seca, sem degradê); e a pedra escura
  deixa a lava parecer mais quente. Daí saíram a casca mais escura que o chão, as rachaduras com o tom mais claro só no meio e a borda de
  baixo acesa pelo fogo de dentro, além da luz de cima, que fica.
- **O escorpião que esguicha** (19/11/2026, para o Escorpião-rei): o [*Parabuthus transvaalicus*, na Wikipédia](https://en.wikipedia.org/wiki/Parabuthus_transvaalicus),
  um escorpião do deserto do sul da África que esguicha o veneno pelo ferrão a até um metro. Daí saiu o ataque de longe dele
  (o veneno em arco, e não o fogo do dragão); o resto do desenho é a anatomia comum dos escorpiões (a cabeça, as costas em
  placas, as quatro pernas de cada lado, as pinças e os cinco gomos do rabo com a bolsa e a ponta do ferrão).
- **O pescador do fundo** (20/11/2026, para o Devorador do abismo): o [Smithsonian, sobre as bactérias que acendem a esca do
  pescador-abissal](https://ocean.si.edu/ocean-life/fish/meet-tiny-bacteria-give-anglerfishes-their-spooky-glow) e a
  [Wikipédia, sobre o grupo](https://en.wikipedia.org/wiki/Anglerfish): a esca (a lanterna) na ponta do ilício (a haste,
  um raio da nadadeira dorsal), num copo que reflete a luz. Daí saiu a haste com a lanterna que atrai; a luz de verdade é
  azul-esverdeada, e a dele é âmbar (decisão de gosto, na seção 2).
- **A cura cortada** (09/12/2026, para a fome do Devorador): o efeito que dura vai num ícone pequeno preso à vida, e não no corpo. O ícone é dele
  (a boquinha com a lanterna) e conta o efeito andando (a cura que sobe e é comida).
- **As salas da expedição** (20/11/2026): as salas saem da semente da viagem, com uma peça por tela, a entrada de um lado e a saída do outro.
- **A reprise e os gomos** (20/11/2026): a volta de quem estava fora é um dos momentos que mais seguram a pessoa. A reprise é isso, contada sala por
  sala. A barra em gomos só serve quando o número de passos é conhecido ([Guidewire, a barra de passos](https://docs.guidewire.com/jutro/documentation/10.10/progress-indicator-step-bar))
  e se lê até uns 5 a 7 gomos ([Siteimprove, a barra de vários segmentos](https://fancy.siteimprove.com/lab/components/Data%20visualization/Multi%20segment%20progress%20bar/));
  com mais, o rótulo compacto ("passo 2 de 5") carrega o número ([UXPin, sobre os rastreadores de progresso](https://www.uxpin.com/studio/blog/design-progress-trackers/)).
  Daí saíram o "Sala 3 de 16" em cima da barra e a sala de agora com a forma própria.
- **A interface:** os princípios de ícone em conjunto (a silhueta diferente, a cor de cada barra sempre a mesma, a cor que
  não é a única pista).

- **As magias** (28/12/2026), para a forma, a matéria e a sonda:
  - A área desenhada é a área da regra, e o golpe comum não disputa com o grande.
  - Um elemento domina e o outro entra nos realces; o claro só no impacto; não empilhar transparência.
  - O anel de alcance sempre aceso polui, e daí a sonda que descansa.
  - Os ícones: [Pixune](https://pixune.com/blog/how-to-design-game-icons/), [Made Good Designs](https://madegooddesigns.com/?p=5494) e
    [mobilegamer.biz](https://mobilegamer.biz/how-to-make-an-iconic-icon/): uma ideia só, a silhueta forte e a cor do fundo por família.

## O sprite de reserva

O `petart.py` faz o bichinho em quadros de 24 pixels (32 no lendário), por código, a partir da semente. Até 28/12/2026 ele era o bichinho da
página. Hoje ele é a reserva: vai para os programas que jogam pelo token, para o navegador que embaralha a leitura do canvas e para o que se
desenha enquanto a pintura não chega. O que segue é a história e as regras de quem mexe nele. **Para desenhar um bichinho, não comece
aqui:** comece por [Bichinhos: da ideia ao jogo](pets-producao.md).

### As medidas da reserva

| O quê | Tela | Onde fica o pé | Mora em |
|---|---|---|---|
| Bichinho | 24×24 | linha 22 (a 23 é do contorno) | `petart.py` (`SIZE`, `FLOOR`) |
| Bolota de Raio, Rabo-de-Cuia e Golem de Brasa | 48×48 nativos numa caixa de 24×24 na cena | alinhado ao mesmo chão | `pettaku_art/`, `petcuia_art/`, `petleiteiro_art/` e `petFrameScale` |
| Fases do bichinho | filhote 0,62 · jovem 0,76 · adulto 0,9 · veterano 1,0 | | `petart.STAGE_SCALE` |

As poses são as de `petart.POSES`: parado, piscando, feliz, comendo, dormindo, bravo, triste, olhando, andando, atacando, defendendo e
machucado. As de dois quadros ficam em `TWO`. Confira com `bichinho_folha.py --modo silhuetas` e meça com `--modo regua`.

### As regras do desenho da reserva

- **Os bichos em três quartos, virados para o lado em que andam** (decidido pela direção de arte em 19/11/2026, a
  pedido do dono, que mandou como referência uma página de lendários de um jogo famoso de criaturas: "talvez essa ideia
  de ser sempre de frente costa é algo que precise ser trabalhado junto com um isométrico ou não"). De frente e
  espelhado, todo corpo é simétrico e tende ao monte, e o bichinho que anda para os lados desliza como um adesivo; em
  três quartos, o focinho, o pescoço, a cauda e as asas saem para os lados, cada corpo ganha uma anatomia que se lê de
  longe, e ele anda de verdade. Isométrico não: é a câmera do cenário, e os bichos dos jogos isométricos também são
  desenhados em três quartos. Da referência saem só os princípios (a vista de lado, a anatomia própria de cada um, o
  raro maior e mais elaborado), nunca as formas. **Aplicado em 19/11/2026** (o dono: "pode aplicar"), em
  `petart.py`, com as regras da vista:
  - o tronco fica no meio do quadro, e cada par de membros é simétrico em volta dele (o de lá à esquerda, o de cá à
    direita): as luvas, as botas e os braços acham os dois lados pelo espelho do quadro; a cabeça e o focinho vão para a
    frente (`_legs34`);
  - o membro de lá sai mais escuro (a rampa `Q`): é o que dá a profundidade;
  - o rosto tem o centro à frente do centro da cabeça (`cx`), e o olho de lá sai um pixel mais estreito (`turn`); a
    boca vai para o lado do focinho (`mouth_dx`), e os óculos seguem o rosto, não a cabeça;
  - as orelhas espelham em volta do centro da cabeça (`_Axis`); a cauda, a cauda do lendário, a de peixe e a estola saem
    para trás (`tail_dir`, `_Flip`); o pingente e a medalha se penduram no meio do peito (`_chest_col`), que em três
    quartos não fica embaixo da cabeça.
  As réguas em três quartos (`bichinho_folha.py --modo regua`): a forma de 97% a 99% em cada fase, de relance de 98% a
  100%, e nenhum quadro na beira. O que fica para depois: as poses próprias de cada corpo de lado (o item 4).
- **O lendário é maior e tem a sua identidade** (o pedido: "pode criar novos bichinhos pra raridades diferentes mas
  sempre respeitando a identidade visual mais elaborada para bichos mais raros"; **aplicado em 19/11/2026**, o dono:
  "faz o lendário"). Nos jogos de criaturas, o lendário ocupa mais espaço que os outros, e 24×24 era pouco para um
  desenho elaborado. As regras:
  - **O quadro é de 32×32, no pixel nativo, nunca ampliado.** É o mesmo `petart.py`, carregado de novo com o quadro
    maior (`_grand`, `_SIZE`): o meio, o chão (`FLOOR`), o `ROOM` (10) e o `ZOOM` (1,2: o corpo é 20% maior que o dos
    outros na mesma fase) saem do tamanho, e as fases continuam as mesmas (o filhote lendário ainda tem cara de filhote).
    `sprite` e `frame` mandam o lendário para lá sozinhos. A página põe o quadro maior em pé no mesmo chão e no mesmo
    meio (`petBlit`, `petTopRow`, `petShadowR`, o retrato e a miniatura recortada): quem chama continua passando o alto
    do quadro de 24.
  - **O emblema do elemento é a marca do lendário** (22/12/2026, decisão do dono: no aidlepets a carta do cardline perdeu o
    sentido, e ele pediu algo do elemento, no traço da Bibi, do Dante e do Jougofix). Ele flutua atrás da cabeça, nunca na
    frente do rosto: a chama, a gota com a onda, a folha com a nervura, o raio, o cristal com os dois menores e a lua com a
    estrela. É só desenho: não tem efeito no jogo.
    - **No quadro de 32×32** (`LEGEND_EMBLEMS`, `_legend_emblem`): 7×8 do jovem em diante e 5×5 no filhote, nas cores do corpo
      (a tinta comprada muda as duas), com um pixel de vão até o corpo, subindo e descendo um pixel com o quadro.
    - Testado e descartado: o emblema na cor da joia sorteada (a chama azul parecia água), o símbolo do aidlepets em ouro
      (lia como outra coroa) e o vaga-lume (pequeno, igual em todos).
  - **Cada corpo tem a forma dele** (`_legend_form`), a peça grande que muda o contorno, no corpo dele:
    | Corpo | A forma do lendário |
    |---|---|
    | bolota | o anel de planeta: a metade de trás atrás do corpo, a da frente por cima |
    | bípede | o manto, dos ombros ao chão, abrindo atrás, com a barra de ouro |
    | quadrúpede | a crina, da nuca ao meio das costas, alta perto da cabeça |
    | ave | as asas abertas para cima e para trás, pena a pena (sobem quando ela bate) |
    | serpente | o leque do pescoço atrás da cabeça, com as varetas em ouro |
    | fantasma | mais dois emblemas pequenos girando embaixo, na frente e atrás |
    | inseto | as asas de luz em pé nas costas, com a borda de ouro (a de lá mais escura) |
    | golem | as torres de cristal nos ombros |
    | anfíbio | a crista ondulada das costas, da nuca à cauda |
    A coroa (5 tipos) e a cauda (3) continuam sorteadas pela semente (`legend`), com a joia (7 pedras) e o elemento:
    dois lendários quase nunca saem iguais. Saíram as costas sorteadas (a forma ficou no lugar delas), as marcas na
    pele (viravam confete perto do resto), a auréola da página (o emblema já é o que flutua) e o topázio (no ouro da
    raridade, as peças viravam uma mancha dourada; no lugar dele, o peridoto).
  - **A régua do lendário** (`bichinho_folha.py --modo regua`, `folha.lendarios`): a forma própria de cada corpo se lê
    entre os lendários (a massa sem o emblema solto, contra os moldes dos lendários) em 94% a 97% por fase; ele tem de 1,5
    a 1,6 vezes a massa do épico da mesma fase; todos trazem o emblema, e nenhum quadro encosta na beira. Contra os moldes
    do comum ele cai menos (a forma muda o contorno de propósito), então a conferência de que cada um ainda é do tipo
    dele (o quadrúpede de quatro, a ave de bico e asa) é de olho, na folha das fases.
- **O bichinho** tem 35 cores (`petart.COLORS`), em índices de base 36 (de `1` a `z`, o fim do `PET_IDX` da página).
  São a rampa do corpo (`DEEP`, `SHADE`, `BASE`, `LIGHT` e `SHINE`, mais o `LINE`), o enfeite (`ACC_D`, `ACC`, `ACC_L`),
  a barriga, os olhos, as quatro do equipamento, as da raridade (`GLOW`, `GLOW_L` e o escuro `GLOW_D`, de 19/11/2026,
  que dá volume às peças da raridade), do jeito, da história, dos talentos e do chapéu. Cor nova entra no fim, sobe o
  `COLORS` e o `PET_IDX` da página (que hoje vai até `z`: a 36ª cor pede mudar a página), e o teste confere.
- **A forma-assinatura de cada corpo** (19/11/2026, o redesenho dos corpos; antes, cinco deles eram o mesmo monte com
  um enfeite em cima). A vista é de frente e espelhada (o rosto, o equipamento e os chapéus se penduram nas âncoras de
  cada corpo: `head`, `eye`, `neck`, `chest`, `hands`, `feet`, `tail`, `side`), e a forma é o que diz o corpo:
  | Corpo | A silhueta |
  |---|---|
  | bolota | a bola: tão alta quanto larga, com os pezinhos embaixo dela (não dos lados) |
  | bípede | o boneco: a cabeça grande em cima do corpo estreito, o pescoço marcado, as pernas compridas com o vão entre elas e os braços soltos do corpo (no filhote, chibi: o cabeção e as perninhas) |
  | quadrúpede | a mesa: o corpo largo no alto das quatro patas, com os vãos entre elas (as de trás na beira, as da frente embaixo do peito), e a cabeça em cima, na frente |
  | ave | o T: o corpo de ovo, estreito, e as asas abertas para os lados, afinando para a ponta, com as penas da ponta embaixo |
  | serpente | o S num prato: a rodilha larga no chão, o pescoço fino que sobe curvando para um lado e a cabeça bem mais larga que ele (com o capuz, mais) |
  | fantasma | a vírgula solta do chão: o alto redondo e largo, o corpo que afina para baixo e a ponta que enrola para um lado. O fantasma de lençol (o arco de barra em pontas) ficou de fora: lembra um jogo famoso |
  | inseto | as antenas, o corpo em gomos e as seis patas abertas |
  | golem | o bloco: o tronco alto de cantos cortados, a cabeça afundada nele e os braços grossos até o chão |
  | anfíbio | o M chato: a altura presa à largura (sempre mais largo que alto) e os calombos dos olhos saltados por cima |
- **O quadro cabe tudo** (`ROOM`, `WIDE` no petart): o corpo mais alto deixa 7 linhas livres em cima (a chama de 5 do
  enfeite, o contorno e a linha vazia da beira), o mais largo deixa 3 colunas de cada lado, e o rabo, as asas e os punhos
  encolhem antes da beira. Nenhum quadro encosta na beira (antes do redesenho, 23 mil em 104 mil).
- **A régua das silhuetas** (`bichinho_folha.py --modo regua` e `tests/test_bichinho_folha.py`): cada corpo pintado de
  preto em 40 sementes, e cada silhueta vai para o molde (a média) do corpo mais parecido. O padrão: pela forma (a
  silhueta recortada e reduzida a 8×8), 95% ou mais no geral em cada fase e nenhum corpo abaixo de 85%; de relance (a
  silhueta inteira em 6×6, no adulto e no veterano), 95% no geral. No filhote, o corpo cabe em 2×2 blocos de 6×6 e só a
  régua da forma vale. Antes do redesenho, a forma dava de 82% a 89% (a bolota, 62%); depois, de 96% a 98%.
- **A semente faz o indivíduo:** as medidas, as orelhas, a cauda, os olhos, a boca e o desenho da pele (`_genes`). Dois
  da mesma espécie se distinguem pelo jeito (`quirks`: a orelha caída, a mancha, o dente, os olhos de duas cores).
- **A fase é o que já apareceu:** o filhote é pequeno e sem orelhas; o jovem ganha as orelhas e a primeira forma; o
  adulto, a cauda, os braços e a marca da criação; o veterano, a segunda forma e os pelos brancos. O enfeite do elemento
  também cresce: no filhote ele é um broto (a chama de 2, o broto de duas folhas, a pontinha do cristal, o raio curto, a
  barbatana de 1), para não engolir a forma do corpo, que no filhote tem 8 a 10 pixels.
- **Cada estrela muda o desenho, e o lendário é único** (o dono, 19/11/2026: "os bichinhos ainda se parecem bastante,
  principalmente os de raridade mais alta precisavam ser algo único mesmo"; antes, do comum ao lendário mudavam 13% dos
  pixels, e o lendário era o épico de olho dourado). Na cor da raridade (`GLOWS`, a rampa `R`), em `petart._rarity`:
  | Raridade | O que ganha |
  |---|---|
  | incomum | as marcas na pele (listras, manchas ou divisas, sorteadas) e as pontas das orelhas e da cauda |
  | raro | as marcas e a peça do corpo (`_raro`), na cor do corpo com a ponta na da raridade: a crista da bolota, o rabo de leão do bípede, a crina do quadrúpede, o penacho longo da ave, a barbatana da cabeça da serpente, as fitas do fantasma, as antenas de pena do inseto, os cristais do golem, as guelras do anfíbio |
  | épico | a peça do corpo, a coroa do elemento na cabeça (`_epico`: as três chamas, o leque de barbatanas, a galhada de folhas, os chifres de raio, os chifres de lua, a coroa de cristais), o enfeite do elemento no tamanho cheio, os olhos acesos e a borda roxa (o contorno do lado da luz na cor da raridade) |
  | lendário | o quadro de 32×32 com o corpo maior, a forma própria de cada corpo, a coroa e a cauda sorteadas (`legend`), o emblema do elemento que flutua, a borda de ouro, a joia (o enfeite e a barriga numa pedra sorteada: o rubi, a safira, a esmeralda...) e os olhos de ouro (seção 1, "O lendário é maior") |
- **A peça da raridade não enche os vãos nem engorda os lados** (19/11/2026): ela sobe do alto (a crista, a coroa, as
  asas recolhidas atrás dos ombros) ou segue um contorno que já existe (o rabo, as antenas). Os tufos dos lados faziam a
  bolota virar sapo, a gola fechava o vão dos braços do bípede, e as asas abertas faziam de todo lendário uma ave. Traço
  de um pixel sozinho para fora lê como perna de aranha: a peça é um tufo (a base de dois e a ponta de um, `_tuft`). E o
  que é padrão por cima do corpo (a pele do elemento, que foi testada) vira chuvisco a 24 pixels: um detalhe forte vale
  mais que cinco fracos. Quem tem asas (a ave, a forma rara, o Alado) ganha as asas em ouro no lendário. O lendário é a
  exceção que muda o contorno de propósito, no quadro maior (seção 1).
- **A régua da raridade** (`bichinho_folha.py --modo regua`, `tests/test_bichinho_folha.py`): cada estrela muda mais
  pixels do comum (o incomum 9%, o raro 20%, o épico 34%; o lendário, no quadro maior, 86%), o corpo continua se lendo
  pela massa até o épico (a silhueta sem os traços finos, contra os moldes do comum: de 84% a 94%), e dois lendários do
  mesmo corpo e elemento se distinguem mais que dois comuns (70% contra 59%). O lendário tem a régua dele (seção 1).
- **A história fica no corpo:** as cicatrizes, a barriga ou o magrinho, a medalha.
- **O equipamento aparece pela raridade do item** (o dono, 19/11/2026: "o que precisa ser perceptível são itens de
  raridade maior e eles precisam ter um visual mais único, mas vai haver momento onde vão tá com todos slot com essa
  raridade"; antes, as seis peças pintavam de 56% a 76% do miolo de metal, e o bichinho de quem joga há mais tempo
  parecia um robô ou um baú). Cada item leva a raridade dele até o desenho (`pet._art`, `petart._gear`):
  | Raridade do item | No corpo |
  |---|---|
  | comum e incomum | nada: ficam na Ficha e no baú (o chapéu comprado aparece no lugar do elmo) |
  | raro | a marquinha na cor do item, sobre o corpo, sem mudar a forma (`_gear_raro`): a faixa no alto da cabeça, o aro e a lente nos olhos, a faixa no pescoço, o pingente, a mão e o pé |
  | épico | o detalhe que muda o contorno num ponto (`_gear_epico`): a calota do elmo, a meia-armação, a faixa e a capinha, o pingente, o punho, a bota |
  | lendário | o visual único, em cor de joia (`_gear_lendario`): o diadema, os chifres ou a coroa de joia, o olhar de joia, a estola que esvoaça, a joia que flutua na frente do peito, as mãos de joia e as asinhas nos pés |
  O lendário tem um elemento forte numa zona só de cada peça e no máximo um brilho por peça: seis brilhos espalhados
  viraram chuvisco (testado e corrigido). Com as seis peças de uma raridade (`bichinho_folha.py --modo regua`): as
  raras pintam de 15% a 25% do miolo, as épicas de 37% a 50% e as lendárias de 19% a 28%, quase todas em volta do corpo,
  e o corpo se lê debaixo delas em 86% a 95%. O elmo raro e o lendário não cobrem a cabeça: as orelhas e o enfeite do
  elemento ficam à vista.

### Os três corpos de 48 pixels

#### O Rabo-de-Cuia

O Rabo-de-Cuia tem quadros de 48×48 nativos em `cardline/petcuia_art/`. A cabeça redonda e a cauda nadadora
do filhote dão lugar às patas curtas e à cuia rasa do jovem. O adulto ganha o corpo erguido e a cuia cheia.
O segundo elemento aparece em faixas largas e muda a borda da cuia, com a abertura e a água visíveis. O rosto e
o olho dourado ligam as fases à natureza de Maré. A ficha amplia o quadro inteiro e os visores baixos usam meia
escala. A origem e as cinco variações aprovadas estão na lore de `bichinhos/rabo-de-cuia.md`.

#### A Bolota de Raio

A Bolota de Raio usa quadros nativos de 48×48 em `cardline/pettaku_art/`. A crista em V desigual, o corpo
arredondado e os punhos apoiados vêm do Taku. Os braços se formam à medida que cresce, e as mechas surgem no
veterano. O segundo elemento colore os rajados nas laterais. Chapéus cosméticos se apoiam acima dos olhos,
na altura em que começam os penachos. A lore e as fases estão em `bichinhos/taku.md`.

#### O Golem de Brasa

O Golem de Brasa tem quadros nativos de 48×48 em `cardline/petleiteiro_art/`. O desenho parte do Leiteiro.
O filhote é um seixo com uma fenda em brasa. Os cristais crescem nos ombros, em duas alturas, e se separam do
rosto à medida que o golem cresce. As faixas laterais mostram o segundo elemento. O emblema do lendário é a
chama, ao lado das torres. A lore está em `bichinhos/leiteiro.md`.

### O que ficou para trás nos bichinhos

Para ninguém refazer: entre novembro e dezembro de 2026, 13 espécies ganharam modelos próprios, um de cada vez, em quadros de 48 e de 384 pixels, com
peças e pontos de encaixe por quadro. Os outros 50 corpos ficaram no desenho por código, e os dois jeitos apareciam lado a lado na Praça. O que se aprendeu com
eles continua valendo:

- **O tamanho é o peso visual, e não a área.** O dono (02/12/2026): "O taku tá num tamanho que eu gosto, já o leiteiro e Bibi e Dante
  parecem um pouco menor do que gostaria". A bola concentra a massa, e o corpo deitado a espalha. Os 63 de hoje têm perto da mesma área pintada
  em cada idade, maior que a de antes, e cada corpo se confere ao lado do Taku.
- **Um esqueleto por espécie não escala.** Cada uma tinha o seu gerador, os seus pontos e os seus erros. Hoje os ossos têm nomes fixos, e a
  ação não sabe de que espécie é.
- **A afinidade desenhada à mão multiplica por seis.** Hoje ela é a cor das pontas.
- **O contorno dourado do troféu acompanha o corpo do quadro**, inclusive no golpe.
- **O tiro sai da boca ou da mão do quadro em que ele bate**, para o lado em que ele olha.
