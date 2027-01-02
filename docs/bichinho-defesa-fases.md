# A defesa por fases: o item pesa menos, e o monstrinho cresce mais a cada fase

Pedido do dono, em 01 e 02/01/2027. Este documento guarda o problema, a regra e a medida de antes e depois.

## O problema

A vida dos monstrinhos crescia 7,5% por nível, e o poder dos seis itens, 8,5%. Com números desse tamanho, o nível do item decidia
quase tudo na defesa e no covil. Tirar o treino e os níveis inteiros de um bichinho forte custava uns 70 níveis de defesa, e mil
níveis de item valiam mais de mil. O dono: "não me parece saudável esses números da defesa".

As regras que ele deu para a solução:

- "A única coisa que pode variar em contexto é o quanto o poder multiplica em determinado contexto." O efeito do Poder (mais golpe,
  mais poder, mais vida) é o mesmo em todo lugar e vem só do nível do item.
- "Ainda quero que na defesa e covil precise de nível dos itens, se não a economia quebra pq ninguém vai upar mais nada."
- "Os saltos ainda devem existir pq eles são a mudança de lvl. Easy / normal / hard."
- "Quem tiver abaixo do 4k não deveria sentir quase nada, mas acima dele já começa a sentir e acima do 6k precisa sentir."

## A regra

| Nível da defesa | A vida cresce por nível | Salto na porta |
|---|---|---|
| até o 2.000 | 0,6% | |
| do 2.000 ao 4.000 | 0,65% | umas 7 vezes |
| do 4.000 ao 6.000 | 0,75% | umas 9 vezes |
| acima do 6.000 | 1,1% | umas 16 vezes |

- **O item:** um nível nos seis itens soma 0,68% no golpe, no poder e na vida (`petgear.SIEGE_GROWTH`). Cem níveis de item rendem uns 113 de
  defesa até o 2.000, 104 até o 4.000, 90 até o 6.000 e 62 acima. Antes rendiam uns 113 em toda a subida.
- **O começo:** a vida do nível 1 foi de 8 para 15 e ganha um vinte e cinco avos dela a cada nível (`HP_RAMP`). Com 0,6%
  desde o nível 1, o começo ficaria reto demais: o recém-nascido continua parando perto do 40.
- **O covil** usa as mesmas fases pelo nível do grau (o grau 141 é o 2.000, o 341 é o 4.000 e o 541 é o 6.000), com a escala do chefão 2,5 vezes
  a de antes (`petreunion.LAIR_SCALE`). Cada grau fica 7% a 12% mais duro que o anterior. Antes eram 2,1 vezes.
- **O que não muda:** a Arena, a Reunião, a Rainha, os chefões de evento e a Grande Ruptura. As levas da Ruptura rodam no motor da
  defesa com o bichinho nivelado, e por isso ganharam o perfil `ruptura` e a curva de antes (`petdefense.event_hp_at`).

## A medida

Uma subida de verdade: o bichinho luta cada leva de chefão, de dez em dez níveis, até a primeira que perde por falta de força em quatro
tentativas. As levas comuns entre elas foram conferidas uma a uma, e nenhuma segura antes do chefão. Os dois primeiros bichinhos são de
verdade, montados pelos números da Ficha. Os outros são os da régua, no nível em que vestem aqueles itens.

O nível em que cada um para, no Pico e na Gruta:

| Bichinho | Itens | Antes | Agora |
|---|---|---|---|
| Lendário arcano, nível 608 | 5.770 | 5.999 | 6.019 a 6.029 |
| Lendário arcano, nível 745 | 4.760 | 5.009 | 5.149 a 5.179 |
| Lendário arcano da régua | 3.000 | 3.269 a 3.289 | 3.319 a 3.359 |
| | 4.000 | 4.119 a 4.129 | 4.149 a 4.359 |
| | 5.000 | 5.249 | 5.009 a 5.249 |
| | 7.000 | 6.969 a 7.069 | 6.219 a 6.489 |
| Lendário de golpe da régua | 3.000 | 3.229 a 3.259 | 3.229 a 3.269 |
| | 4.000 | 4.069 | 4.009 a 4.019 |
| | 5.000 | 5.209 | 4.819 a 4.859 |
| Raro arcano da régua | 3.000 | 3.209 a 3.259 | 3.009 a 3.029 |
| | 5.000 | 5.189 a 5.199 | 4.579 a 4.699 |
| Raro de golpe da régua | 3.000 | 3.209 a 3.219 | 2.839 a 2.969 |
| | 5.000 | 5.169 | 4.319 a 4.609 |

O item que cada um precisa para passar a porta:

| Bichinho | 4.000 | 6.000 | 7.000 |
|---|---|---|---|
| Lendário arcano, nível 608 | 3.060 a 3.230 | 5.730 a 5.850 | 7.460 a 7.520 |
| Lendário arcano da régua | 3.580 a 3.590 | 6.110 a 6.290 | 7.730 a 7.940 |
| Lendário de golpe da régua | 4.140 a 4.180 | 6.760 a 6.860 | 8.450 a 8.510 |
| Raro arcano da régua | 4.060 a 4.260 | 6.780 a 6.890 | |
| Raro de golpe da régua | 4.330 a 4.400 | 7.070 a 7.140 | |

O grau do covil que cada um vence sozinho, na média dos chefões:

| Bichinho | Itens | Antes | Agora |
|---|---|---|---|
| Lendário arcano, nível 608 | 5.770 | 608 | 574 |
| Lendário arcano, nível 745 | 4.760 | 493 | 495 |
| Lendário da régua | 3.000 | 293 | 330 a 338 |
| | 5.000 | 520 | 510 a 522 |
| | 6.000 | 633 | 580 a 589 |
| | 7.000 | 746 | 642 a 649 |
| Raro da régua | 3.000 | 290 | 294 a 298 |
| | 4.000 | 403 | 388 a 398 |
| | 5.000 | 517 | 479 a 488 |
| Recém-nascido com itens herdados | 6.000 | 628 | 547 a 555 |

## Os lugares

Com a vida crescendo devagar, a diferença entre um lugar e outro também vira mais níveis. Antes o lendário de nível 608 parava no 5.999 em
quase todo lugar. Agora ele para no 6.019 a 6.039 na Praça, no Pico, na Gruta e no Forte, no 5.999 no Abismo e na Cidadela, e entre o 5.569 e o 5.759
na Geleira, nas Dunas, no Vulcão, na Praia e na Pedreira. O Abismo virou o mais duro para os outros: o de nível 745 cai de 4.879 para 4.129 lá, e o
lendário de golpe da régua com itens 5.000, de 5.119 para 4.479.
Onde o elemento do lugar é o do bichinho, os protegidos (`petdefense.PROTECTED`) seguram quem está sozinho, como antes.

## Quem já está acima de onde vai parar

- **Na defesa, ninguém perde nível, recorde nem marco.** Quem está acima do novo muro segura o nível e continua recebendo o rendimento do
  muro, que sai pelo recorde. O que para é a subida, até os itens, o treino ou a ajuda alcançarem.
- **No covil, o topo perde renda.** O prêmio grande da semana só sai nos graus perto do melhor já vencido (`petlair.WINDOW`, dois abaixo), e repetir o
  melhor também pede vencer de novo. Quem tem recorde acima do grau que vence agora fica sem os dois até voltar. O de nível 608 tem itens 5.770 e
  precisaria de uns 6.350 para vencer o grau 608 de novo. A perda começa perto do grau 390 para o raro e do 510 para o lendário.
- **O melhor grau fica como está (o dono, 02/01/2027).** A outra opção era baixá-lo uma vez para quem ficou acima. Sem a conversão, quem está acima
  recebe fragmentos no covil até vencer de novo perto do recorde, com item, treino, talentos ou ajuda. Ninguém perde grau já vencido.

## Onde a regra sai do pedido

"Abaixo do 4k quase não sentir" vale para o lendário, que fica igual ou um pouco à frente. O raro sente antes: com itens 3.000, o arcano para uns 220
níveis mais cedo, e o de golpe, uns 310. Uma parte vem do item pesar 0,6%, e não da fase: com 0,6% em toda a
subida, os mesmos dois parariam uns 75 e 170 níveis mais cedo.

Nos níveis baixos a régua da esteira mostra que também se sente, mais para cima do que para baixo (todos os lugares, cada build sozinha):

- **Lendário de nível 200, itens 800:** para perto do 1.000 antes, e de 970 a 1.425 agora.
- **Lendário de golpe ou arcano de nível 400, itens 1.960:** onde parava perto do 2.060, para agora de 2.190 a 2.410. Ele já passava a porta do 2.000.
- **Épico de nível 60, itens 280:** de até 90 níveis mais cedo (o de golpe ou tanque nas Dunas e no Abismo) a uns 30 mais tarde.
- **Tanque de nível 400 sozinho:** em dois lugares para bem antes (Vulcão, 2.016 para 1.535; Pântano, 1.664 para 1.023). O tanque fica para outro ajuste.
