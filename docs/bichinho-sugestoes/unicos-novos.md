# Os lendários novos: cada um vira a balança num lugar e paga nos outros (29/12/2026)

> **Pedido do dono (28 e 29/12/2026),** a partir dos itens que existem e da issue #14 (os lendários): "item que corta cura, item que
> aumenta dano contínuo (veneno / sangramento) [...] Quero mais propostas". E a regra que manda em tudo aqui: "os itens tão aí pra
> mudar essa balança natural, um tank que naturalmente perderia pra um mage, com uma combinação de item pode ganhar dele, mas não
> ficar tão efetivo na defesa dos mapa ou nos boss, ou em pvp contra golpe, sempre precisa ter uma troca. E acredito que ter mais
> interações com os elementos secundários também seria interessante."
>
> **O dono decidiu (29/12/2026):** entram as dez peças (a opção C), e o Dente do Devorador tem "o número base 15% pra tudo e na parte
> onde tem os efeitos de cada lugar adiciona mais na arena". As peças entram junto com o par de talentos do perto e do longe
> ([`perto-e-longe.md`](perto-e-longe.md)), porque os dois mexem no mesmo triângulo.
>
> **Aprovado pelo dono em 29/12/2026 ("Sim pras 3") e implementado** no mesmo PR do par de talentos. As peças estão em
> `cardline/petunique.py` (`TRADES`), as regras em `cardline/petpower.py` (`GEAR_RULES`), e a régua é
> `scripts/bichinho_unicos_situacao.py --novos`. O que ficou diferente da proposta está na seção 12.

## 1. O resumo

- **Hoje os lendários reforçam a balança em vez de virar.** Com os seis únicos da build nos dois lados, o tanque vence o golpe em 100%
  e o arcano vence o tanque em 98% a 100%. E não há outra combinação para tentar: cada build tem uma peça por espaço (o golpe tem duas
  botas, e o arcano, dois óculos).
- **Quase nenhum tem troca.** 15 dos 20 melhoram os três confrontos e os chefões ao mesmo tempo. Nenhum mexe em dano contínuo, em cura
  ou no segundo elemento.
- **A recomendação são sete peças.** Cada build ganha um jeito de vencer justamente quem costuma vencê-la, e paga por isso em outros
  lugares.

| Quem veste | O que vira | O que paga nos duelos | Defesa (passa a leva) | Chefões (dano) |
|---|---|---|---|---|
| Golpe: Pinças + Cogumelo + Dente | tanque, de 0% para **64%** | golpe, de 51% para 7%; arcano, de 49% para 19% | de 89% para 68% | −20% |
| Golpe: Luvas de Gosma | tanque de um dos dois elementos dele, de 0% para **71%** (os outros seguem em 0%) | golpe, de 51% para 37%; arcano, de 49% para 38% | de 89% para 85% | −23% |
| Tanque: Manta + Patas | arcano, de 2% para **40%** (perto de 95% se for de um dos dois elementos dele, 10% se não for) | golpe, de 100% para 64%; tanque, de 50% para 37% | de 92% para 86% | −33%, e cai 1,2 vez por luta (era 0,2) |
| Arcano: Obsidiana | golpe, de 57% para **74%** | arcano, de 50% para 39% | igual (88%) | −23% |

Como foi medido: nível 600, a árvore de talentos que está no ar, os dois lados com os seis únicos de hoje, e a peça nova no lugar da
que ocupava aquele espaço. São 216 lutas por número nos duelos (erro de uns 7 pontos), cruzando seis pares de elementos dos dois lados,
com sorte diferente da usada para ajustar os valores. No nível 400 o desenho se repete (59%, 20%, 38% e 71% no lugar de 64%, 19%, 40% e
74%). A defesa é perto do muro, nos doze mapas. Os chefões são os doze de evento. A habilidade padrão de cada build estava ligada. Ficaram de fora as outras
habilidades, os elixires e a ressonância das peças novas.

## 2. As sete peças

O texto da regra é o que a pessoa leria no item. Cada nome sai de algo que já existe no mundo, como manda a lore dos únicos.

| Peça | Espaço · build · elemento | A regra | O preço no próprio item | De onde vem |
|---|---|---|---|---|
| **Pinças do Escorpião-rei** | luvas · golpe · Brasa | Cada golpe abre uma ferida, e as feridas somam. | O golpe sai 28% mais fraco. | as Dunas: "Uma segura, a outra corta, e nenhuma solta." |
| **Chapéu de Cogumelo** | elmo · golpe · Folha | O veneno e a ferida crescem até o triplo em 8 s, se não pararem. | O golpe sai 15% mais fraco. | o Pântano: "Começa como coceira." |
| **Dente do Devorador** | amuleto · golpe · Sombra | Quem ele fere se cura 15% menos, por 4 s. **Na Arena, 50% menos.** | Quem veste também: 15% menos, e 50% menos na Arena. | o Abismo: "O que ele morde não fecha. Em quem o carrega, também não." |
| **Luvas de Gosma** | luvas · golpe · Maré | Contra quem é de um dos seus dois elementos, só um terço da casca segura o golpe (a defesa, a guarda e os espinhos). | Nenhum: contra os outros, ela não faz nada. | a Gosmatriz: "Gosma passa por dentro do que é igual a ela." |
| **Manta do Mamute** | lenço · tanque · Maré | 70% da guarda passa a segurar o poder e deixa de segurar o golpe. Parte dos espinhos vai junto. | Ele bate 15% mais devagar. | a Geleira: "Segura o frio que vem de longe. O soco, não." |
| **Patas do Grifo** | botas · tanque · Raio | O poder de quem é de um dos seus dois elementos pega pela metade. | O poder dos outros quatro pega 20% mais. | a Cidadela: "Meio leão, meio águia: conhece os dois por dentro." |
| **Óculos de Obsidiana** | óculos · arcano · Brasa | Metade dos críticos que ele leva vira golpe comum. | A guarda contra o poder cai 15 pontos. | o Vulcão: "No vidro negro, ninguém acha a fresta." |

- **O corta-cura e o dano contínuo são ideias do dono.** O dano contínuo é o que faz a build de dano por segundo existir: hoje a ferida
  não soma (vale só a mais forte), e só cabe uma por alvo na sala inteira.
- **O segundo elemento entra por uma regra só,** usada por duas peças: "quem é de um dos seus dois elementos". As Patas defendem do
  poder desses, e a Gosma fura a casca deles. A pessoa escolhe quais rivais vira quando escolhe o segundo elemento.
- **As Pinças e a Gosma disputam o mesmo espaço** de propósito: são dois jeitos de vencer o tanque, e não se somam.

### Peça por peça, contra rivais vestidos

| | × tanque | × golpe | × arcano |
|---|---|---|---|
| **Golpe com os seis de hoje** | 0% | 51% | 49% |
| Pinças | 0% | 23% | 29% |
| Cogumelo | 0% | 23% | 37% |
| Dente | 0% | 41% | 49% |
| Pinças + Cogumelo | 41% | 9% | 18% |
| Pinças + Cogumelo + Dente | **64%** | 7% | 19% |
| Gosma | **19%** | 37% | 38% |
| **Tanque com os seis de hoje** | 50% | 100% | 2% |
| Manta | 43% | 82% | 29% |
| Patas | 49% | 99% | 9% |
| Manta + Patas | 37% | 64% | **40%** |
| **Arcano com os seis de hoje** | 100% | 57% | 50% |
| Obsidiana | 99% | **74%** | 39% |

Uma peça da ferida sozinha não vence o tanque completo. É a combinação que vira, como o dono pediu.

### Quem ainda não tem único

É o caso de quase todo mundo: das contas do jogo, só 42 únicos estão vestidos. Aqui ninguém dos dois lados tem único, e a peça entra sozinha.

| | × tanque | × golpe | × arcano |
|---|---|---|---|
| Golpe sem único | 56% | 52% | 80% |
| Pinças | 91% | 42% | 67% |
| Pinças + Cogumelo + Dente | 100% | 47% | 81% |
| *Três de hoje: Punhos + Gorro + Colar* | *92%* | *90%* | *94%* |
| Tanque sem único | 49% | 40% | 4% |
| Manta + Patas | 38% | 3% | 37% |
| *Duas de hoje: Capa + Botas da Carapaça* | *67%* | *92%* | *10%* |
| Arcano sem único | 99% | 31% | 48% |
| Obsidiana | 99% | 60% | 38% |
| *Duas de hoje: Tremor + Medalha* | *100%* | *67%* | *81%* |

As de hoje sobem tudo, e as novas sobem um lado só. É a diferença que esta proposta quer.

## 3. O que existe hoje

- **20 únicos:** 7 de golpe, 7 de arcano, 6 de tanque e nenhum de suporte. Em cada espaço há três ou quatro.
- **O uso:** 188 lendários nas contas, 133 deles únicos, e 42 vestidos.
- **As queixas de quem joga** na issue #14 e na sugestão #71 apontam para o mesmo lado: as Sandálias da Maré Cheia no nível 4.738
  perdem uns 35% para uma lendária comum do 2.313 contra chefão. Um único que é "o melhor item" vira espaço obrigatório ou decepção.
- **O segundo elemento quase não pesa:** a roda na Arena vale 8%, e o segundo soma 5% quando vence o alvo. No arcano ele tempera o poder.
  No golpe e no tanque, só tem a roda.

## 4. O que os outros jogos ensinam

Conferido nas páginas em 29/12/2026.

- **A ferida que soma tem preço.** No Path of Exile, uma pedra da árvore deixa o sangramento somar até oito vezes, e em troca cada um tira
  metade ([Crimson Dance](https://poedb.tw/us/Crimson_Dance)). As Pinças e o Cogumelo seguem isso: a ferida soma, e o golpe cai.
- **O corta-cura é uma válvula, e não uma compra obrigatória.** No League of Legends ele existe para a cura empilhada ter resposta, e os
  designers preferem que ninguém precise levá-lo no lugar de algo mais interessante ([a nota deles](https://www.leagueoflegends.com/en-us/news/dev/quick-gameplay-thoughts-7-29/)).
  Ele nunca corta tudo: é 30%, e 50% no reforçado ([12.10](https://leagueoflegends.com/en-gb/news/game-updates/patch-12-10-notes)). O nosso também é
  parcial, não soma com outro igual e custa a cura de quem veste.
- **Menos únicos bons em tudo.** Na quinta temporada, o Diablo 4 passou a querer menos únicos bons em qualquer situação e mais únicos feitos
  para uma build ([a análise](https://blizzardwatch.com/2024/07/08/diablo-4-season-5-new-philosophy-uniques/)).

## 5. A escada do reaproveitamento

Parou no degrau 4, **estender**. Não entra recurso, tela, moeda nem sorteio novo.

- **Ajustar um número não resolve:** dar mais dano aos de hoje sobe todos os confrontos juntos.
- **Ligar o que existe resolve uma parte:** trocar os dois elementos de lugar já existe, no Elixir do avesso, então não virou peça.
- **O que foi reaproveitado:** a ferida, o veneno, a guarda, os espinhos, os dois elementos, o sorteio do lendário e a troca de efeito
  por 3 cristais.

## 6. As opções

| | O que entra | A favor | Contra |
|---|---|---|---|
| A. As sete (era a recomendada) | a ferida, a Gosma, a Manta, as Patas e a Obsidiana | cada build ganha um jeito de vencer quem costuma vencê-la; traz as ideias do dono e o segundo elemento | as luvas passam de três para cinco opções |
| B. Só as três da ferida | Pinças, Cogumelo e Dente | a menor entrega | não resolve o tanque contra o arcano e deixa o segundo elemento de fora |
| **C. As dez (a escolhida)** | as sete e as três da reserva | mais variedade | dilui o sorteio, e uma delas fortalece o golpe contra chefão, onde ele já é o que mais tira |

**O sorteio dilui um pouco.** Trocar o efeito custa 3 cristais e sorteia entre os outros do espaço. O desejado sai, em média, por 6
cristais com três opções, 9 com quatro, 12 com cinco e 15 com seis. Com as dez, elmo e amuleto passam a 9; lenço e botas, a 12; óculos e
luvas, a 15.

### As três que entraram com a opção C

| Peça | Onde é boa | O preço |
|---|---|---|
| Olhos da Sombra Faminta (óculos, golpe) | a Arena cheia: come quando derruba | −15% nos chefões |
| Casca de Tartaruga (luvas, tanque) | cura metade do que a habilidade Carapaça segurou, que hoje ninguém usa | −19% nos chefões |
| Coleira da Fome (lenço, golpe) | +16% nos chefões: quanto menos vida, mais forte | 35% menos vida e nada o cura; perde uns 12 pontos nos duelos |

### As que não se pagaram

Foram medidas e saíram, para ninguém repetir: o Capuz de Esporos (a ferida que passa adiante), a Gola de Ouriço (os espinhos que viram
ferida), as Luvas do Estopim (o poder que estoura a ferida), as Botas do Breu (some depois do poder), as Lentes do Avesso (o poder sai
como o combo dos dois elementos), as Luvas das Duas Faces (o golpe com o efeito dos dois elementos), a Luneta das Dunas (o Tiro que abre
ferida) e o crítico garantido contra quem é do mesmo elemento. Todas custavam nos duelos e não ganhavam lugar nenhum.

## 7. Os pontos sensíveis

- **O pilar:** o gacha. O lendário passa a valer por motivos diferentes, e não só por ser o mais forte.
- **A economia e a energia:** nada entra. O cristal ganha um pouco mais de uso, na troca de efeito.
- **O começo e o meio:** quase nada. O lendário sai em 0,15% dos itens.
- **A defesa:** nenhuma das sete ajuda no muro. O conjunto da ferida perde 7 níveis de muro; a Gosma, 2; a Manta com as Patas, 1.
- **Os chefões:** todas tiram menos que a peça de hoje do mesmo espaço, fora o Dente no Kraken. Uma sala com cinco golpes de Pinças e Cogumelo tira 1,37 vez o dano da sala sem único; com Punhos e
  Gorro, que já existem, 1,48.
- **O Dente no Kraken é o ponto de atenção.** O Kraken se cura, e um só Dente a 50% faria a sala de cinco tirar 1,74 vez o dano nele. Com
  os 15% que o dono fechou, 1,22 vez no Kraken e 1,02 na média dos doze; cinco Dentes na sala dão o mesmo que um. Com as Pinças e o
  Cogumelo juntos, 1,41 na média e 1,67 no Kraken. O `bichinho-chefoes` confere o Dente e a Coleira antes de entrar.
- **O suporte:** o Dente não piora a vida dele. O trio que o enfrenta vence 82% com ou sem o corte (120 lutas).
- **A personalidade:** o Teimoso, que não troca de alvo, deve aproveitar mais o Cogumelo (não medido).
- **Quem já joga:** nenhum lendário que existe muda. Não pede conversão.
- **A complexidade:** dez regras novas no motor, e nenhum sistema.

## 8. O que muda para quem joga

O lendário que cair, ou o efeito trocado por cristais, pode ser um dos dez. A pessoa guarda um equipamento para cada rival: o de sempre
para os mapas e os chefões, e o de virar a balança para a Arena e os torneios.

## 9. As etapas

1. **As regras no motor,** nos três campos de luta (a Arena, a defesa e os chefões), com os testes. A fotografia dos números muda e pede
   a aprovação do dono.
2. **As dez peças no catálogo,** com a ressonância, o texto (o que muda por lugar vem à parte, como no Dente), o manual, o contrato das
   automações e a tradução.
3. **O desenho,** com o `bichinho-arte`: o ícone, o traço no corpo e o efeito (a ferida que soma precisa aparecer no alvo).
4. **A conferência uma semana depois,** com `scripts/bichinho_painel.py`: quem veste o quê e quem vence quem.

## 10. Os riscos

- **A combinação da ferida pede três lendários certos.** Vai levar tempo para alguém montar: há 45 cristais em todas as contas.
- **A ressonância foi medida com as peças** (seção 12): só a da Coleira precisou cair.
- **O tanque completo com a Manta e as Patas** vence perto de 95% dos arcanos dos dois elementos dele. Se for demais, a alavanca é a metade das Patas.

## 11. O que o dono decidiu

Em 29/12/2026: a opção C, o Dente com 15% de base e 50% na Arena, e os números do par de talentos
([`perto-e-longe.md`](perto-e-longe.md)).

## 12. O que entrou, com os números finais

**O que ficou diferente da proposta,** depois do par de talentos e da ressonância:

- **Chapéu de Cogumelo:** a ferida cresce até o triplo em todo lugar, sem o extra só na Arena. A ferida que soma ficou mais forte com o alcance novo, e o
  extra levava os três juntos a 86% contra o tanque.
- **Luvas de Gosma:** 65% da casca não segura, e 75% na Arena.
- **Olhos da Sombra Faminta:** valem quando o rival cai ao alcance dele, e não só colado, e curam 30% da vida (eram 15%). Com o número da proposta
  não rendiam na Arena cheia.
- **Manta do Mamute:** a guarda inteira muda de lado e segura 25% a mais do poder; os espinhos caem pela metade; ele bate 10% mais devagar.
- **Óculos de Obsidiana:** o preço é o poder pegar 15% mais nele, e só na Arena.
- **Coleira da Fome:** a ressonância é de 5% de dano no crítico, porque com 10% ela passava do aprovado contra chefão. E tira 30% da vida, e não 35%:
  parte do rendimento medido na proposta era um furo. O chefão bate pela vida do bichinho do meio da sala, e quem vestia a Coleira o deixava
  mais fraco. Consertado o furo, ela caía para 1,11; com 30%, volta ao aprovado.

**Os duelos,** no nível 600, com os dois lados vestidos, dois elementos e 216 lutas por número:

| | × tanque | × golpe | × arcano | Chefões (dano) | Defesa (o muro, erro de uns 2) |
|---|---|---|---|---|---|
| **Golpe com os seis de antes** | 0% | 50% | 75% | 1 | a referência |
| Pinças | 0% | 27% | 48% | 0,82 | −4,5 |
| Cogumelo | 0% | 30% | 56% | 0,88 | −4,7 |
| Dente | 0% | 45% | 74% | 0,91 | −0,7 |
| Pinças + Cogumelo | 37% | 12% | 39% | — | — |
| **Pinças + Cogumelo + Dente** | **62%** | 7% | 40% | — | — |
| Gosma | **21%** (64% contra os dois elementos dele, 0% contra os outros) | 38% | 61% | 0,80 | −2,0 |
| Coleira | 0% | 44% | 72% | **1,17** sozinho, e cai 2,7 vezes (era 1,9); 0,93 numa sala de cinco | +1,0 |
| Olhos | 0% | 49% | 73% | 0,85 | −0,2 |
| **Tanque com os seis de antes** | 52% | 100% | 14% | 1 | a referência |
| Manta | 39% | 77% | **47%** | 0,63, e cai 1,2 vez (era 0,2) | 0,0 |
| Patas | 48% | 100% | 23% (56% contra os dois elementos dele, 6% contra os outros) | 0,99 | +1,8 |
| Manta + Patas | 38% | 59% | **47%** (67% e 38%) | — | — |
| Tanque com a Carapaça | 54% | 100% | 25% | 1 | a referência |
| Casca de Tartaruga (com a Carapaça) | 48% | 100% | 26% | 0,80 | +1,3 |
| **Arcano com os seis de antes** | 90% | 36% | 56% | 1 | a referência |
| Obsidiana | 90% | **57%** | 43% | 0,79 | +2,2 |

- **Os Olhos rendem na Arena cheia:** com volta e placar, o golpe passa de 0,76 para 0,79 vez a média (480 rodadas, erro de 0,01). A Coleira perde 0,04 ali.
- **A Casca rende para quem ainda não tem os outros:** sem mais nenhum único, o tanque com a Carapaça vai de 78% para 88% contra o golpe e de 35% para 50%
  contra o arcano.

**Quatro furos que a revisão dos chefões achou,** consertados antes de a peça chegar a alguém. Cada um tem o seu teste:

1. **A Reunião não via a ferida que soma.** Três golpes com as Pinças e o Cogumelo a deixavam até 1,9 vez mais fácil, e a trava do dono é que ela não
   fique mais fácil. Agora ela fica de 0,95 a 1,02 do que era.
2. **A ferida não contava como ameaça.** Quem lutava de ferida sumia da mira do Grifo, do Devorador e do Sapo-rei, que vão em quem mais ameaça.
3. **A Manta não segurava o veneno do ferrão,** que é poder. Agora segura.
4. **A Coleira deixava o chefão mais fraco para a sala inteira.** Agora o preço é só de quem a veste.
