# O poder do item que rende menos a cada nível, na Arena (29/12/2026)

> **A ideia do dono (29/12/2026):** "não faz sentido o poder que os itens recebem por lvl não ser linear, talvez só pra arena, isso vai ajudar a
> encurtar a distância dos jogadores, sem precisar mexer em todo balanceamento?" E o exemplo dele: "item lvl 10 poder lvl 100, item lvl 20
> poder lvl 150, os números são só um exemplo precisa medir". Não é igualar ninguém: "Não falei pra igualar...".
>
> **Situação:** medida. Nada mudou no jogo. A escolha é do dono (seção 5). A régua é `scripts/bichinho_item_arena.py`, que só lê o banco.

## 1. A resposta

- **O nível do item já não é linear na Arena.** Dobrar o nível de um item dobra o Poder dele na defesa e nos chefões. Na Arena, dá só 7% a mais
  de vida e 0,6% a mais de golpe, porque o Poder entra pelo logaritmo.
- **Por isso a curva só no item não encurta nada:** os três melhores fazem 8 vezes os pontos dos três piores, com ou sem ela.
- **O que separa os jogadores são as forças:** o nível, o treino, a raridade, o refino e os talentos. O bichinho mais forte tem Poder dos itens
  menor que o do segundo, do terceiro e do quarto.
- **O que mais encurta, sem mexer em número de luta, é o placar:** derrubar alguém de nível maior valer mais.

## 2. O problema, nos ciclos de verdade

Dos 103 ciclos da Arena com três bichinhos ou mais, de 22 a 29/12: o primeiro leva 73% dos pontos da rodada, o segundo, 13%. O de nível maior é o
primeiro em 90% das vezes.

## 3. O que foi medido

Os dez bichinhos que mais lutam na Arena, do nível 149 ao 703, em 240 rodadas de seis com volta e placar, e em duelos de cada par. **A distância**
são os três melhores divididos pelos três piores. Foram três rodadas de medida no dia, com sortes diferentes: o jogo de hoje deu 8,1, 8,9 e 8,4, então
o erro é de uns 0,5. Onde há dois números, são as duas medidas daquela regra.

| A regra | Distância | O de nível menor vence o duelo | Quanto dura uma vida |
|---|---|---|---|
| Hoje | 8,1 a 8,9 | 11% a 12% | 2,0 a 2,4 s |
| **A curva só no item** (dobrar o nível rende 1,5 vez: o exemplo do dono) | 8,1 | 10% | 2,2 s |
| A curva só no item, mais forte (rende 1,3 vez) | 7,5 | 11% | 2,4 s |
| **A mesma curva nas forças, já com os itens** (dobrar rende 1,5 vez) | 6,7 | 12% a 13% | 2,8 a 3,2 s |
| A curva nas forças, mais forte (rende 1,3 vez) | 5,9 | 13% | 3,6 s |
| **O placar: quem é maior vale mais, até 2 vezes** | 5,6 a 6,1 | nada muda na luta | nada muda |
| O placar, até 3 vezes | 5,1 a 5,6 | nada muda | nada muda |
| O placar, até 5 vezes | 5,4 | nada muda | nada muda |
| A curva nas forças e o placar até 3 vezes | 4,0 | 13% | 2,8 s |
| *O limite: todos com itens do mesmo nível* | *7,4* | *11%* | *2,2 s* |
| *O limite: todos com as mesmas forças* | *4,6* | *14%* | *4,6 s* |

- **O limite explica o resto:** nem apagando por inteiro a diferença do nível dos itens a distância sairia de 7,4.
- **O triângulo aguenta qualquer uma.** Entre bichinhos iguais, a curva nas forças fica em 59 · 77 · 90% no 400 e 66 · 75 · 89% no 600 (tanque
  contra golpe, golpe contra arcano e arcano contra tanque). Sem ela, 67 · 75 · 93% e 68 · 77 · 90%.

### Quem ganha e quem perde lugar

Os pontos de cada um numa rodada, em vezes a média, do nível maior para o menor:

| | 703 | 573 | 540 | 415 | 304 | 260 | 238 | 208 | 153 | 149 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hoje | 4,34 | 2,49 | 0,64 | 0,68 | 0,41 | 0,43 | 0,49 | 0,38 | 0,21 | 0,26 |
| O placar até 2 vezes | 4,09 | 2,30 | 0,58 | 0,64 | 0,45 | 0,51 | 0,59 | 0,45 | 0,32 | 0,39 |
| A curva nas forças | 3,64 | 2,40 | 0,75 | 0,86 | 0,49 | 0,48 | 0,61 | 0,43 | 0,26 | 0,33 |

A curva ajuda quem está no meio (o 415 e o 540), e o placar ajuda quem está embaixo (do 304 para baixo).

**O que o placar pagaria a mais:** a rodada passa de 271 para 299 pontos (+10%) com o limite de 2 vezes, e para 307 (+13%) com o de 3. A liga do dia
conta até 30 pontos por ciclo de cada conta (`pet.ARENA_CYCLE_CAP`), e os dois mais fortes já passam disso hoje: o que entra a mais vai para os
outros.

## 4. A escada do reaproveitamento

- **O placar para no degrau 1:** é um número a mais numa conta que existe (`petarena.score`). Não toca em luta, talento, item nem chefão.
- **A curva nas forças para no degrau 4** (estender): um campo novo no perfil da Arena (`petfighter.Profile`). Encosta em duas travas do dono:
  "a força conta em todo lugar" e "a arena não tem liga nivelada: o esforço do farm tem de aparecer em algum lugar". O mais forte continua muito
  à frente, mas o nível, o treino e o refino dele passam a render menos lá.

## 5. As opções

| | O que muda | A favor | Contra |
|---|---|---|---|
| **A. O placar** (recomendada) | derrubar, ajudar a derrubar ou estar no time de quem derruba alguém de nível maior vale mais, na proporção dos níveis, até 2 vezes. Contra igual ou menor, nada muda | a que mais encurta sozinha; nenhum número de luta muda; dá motivo para os pequenos se juntarem contra o grande | não muda quem vence a luta: o pequeno continua caindo depressa |
| B. A curva nas forças, só na Arena | dobrar as forças rende 1,5 vez | encurta na própria luta, e ela dura uns 40% mais | o treino e o nível de quem investiu rendem menos na Arena |
| C. As duas | A e B juntas | a que mais encurta (4,0) | os dois contras de B, e mais uma regra para explicar |

**A curva só no item, como na ideia, não entra na lista:** mudaria a conta de todo item na Arena sem mudar o resultado.

**Fica de fora desta medida:** a Noite da Arena e os torneios de trios, que têm prêmio próprio, e os duelos de dois, que são a maioria dos
ciclos fora dos eventos.
