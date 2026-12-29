# O perto e o longe: o Olho de águia que se sente e o talento de brigar colado (29/12/2026)

> **Pedido do dono (29/12/2026):** "o jogo incentiva várias build pra atacar de longe mas não de ir lá perto, fico na dúvida se um item
> poderia ter isso ou se faz mais sentido algo no talento do tank (que tá faltando), e precisa ajustar o olho de águia pq ele quase não faz
> diferença alguma hoje na batalha real fica todo mundo embolado, nem que pra isso ele ganhe uma desvantagem, tipo andar mais lento, e o do
> tank que diminuiria a distância do ataque ganhasse vantagem de andar mais rápido."
>
> **Aprovado pelo dono em 29/12/2026 ("Sim pras 3") e implementado**, no mesmo PR dos lendários ([`unicos-novos.md`](unicos-novos.md)).
> A régua é `scripts/bichinho_distancia.py` (`--antes` mede o jogo sem o par).

## 1. O resumo

- **É talento, e não item.** A árvore do tanque é a única que não fecha: usa 62 dos 80 pontos, e as outras três usam os 80. O lendário sai
  em 0,15% dos itens, então um item resolveria para quase ninguém. E a troca mora no talento, como o dono pediu em 30/11.
- **O Olho de águia passa a valer o dobro, com preço:** alcança bem mais longe, anda mais devagar e tem um pouco menos de vida.
- **O tanque ganha o Corpo a corpo,** o contrário dele: anda mais rápido, alcança menos e só para quando está colado.
- **O resultado:** o golpe passa o dobro do tempo batendo sem ninguém alcançá-lo, o tanque passa a maior parte da luta colado, e os três
  lados do triângulo chegam mais perto da meta de 65% a 80%.

| No grau V, na Arena (nível 400) | Alcance | Passo | Vida | Como luta |
|---|---|---|---|---|
| Olho de águia hoje | +33% | igual | igual | bate de longe e não paga nada por isso |
| **Olho de águia novo** | **+62%** | **−30%** | **−6%** | bate de bem mais longe, mas quem corre o alcança |
| **Corpo a corpo (novo, tanque)** | **−21%** | **+28%** | igual | chega até a lentidão em volta dele pegar no outro |

No grau I, o Olho de águia novo dá +17% de alcance, −11% de passo e −2% de vida; o Corpo a corpo, −7% de alcance e +8% de passo.

## 2. O problema, medido

- **O alcance quase não sobe para quem investe.** As faixas dele na Arena contam inteiro até 32, metade até 40 e 1/16 daí em diante. Um
  golpe sem o talento, só com destreza, alcança 40,6; outro, com o talento no V, 38,4.
- **O Olho de águia muda o lugar, mas não o resultado.** Com o talento, o #12 fica livre (bate sem ninguém alcançá-lo) em mais de 30% do
  tempo na arena de seis, contra 3% sem ele. Mesmo assim o placar dele quase não muda: 98% do dano que ele leva é de poder, quase todo de
  dois arcanos de nível muito maior.
- **Brigar perto quase não paga, nem para o tanque.** A lentidão em volta dele, que ele paga com talentos para ter, pega até 19 de
  distância. Ele para a 24, quase tão longe quanto o arcano (26), e ela raramente alcança alguém. Fora isso, de perto só se erra um pouco menos.
- **Uma parte do embolado é do desenho.** Com três ou mais na areia, cada corpo fica coberto por outro em 17% a 18% do tempo, porque a
  luta usa 128 dos 188 de largura da tela. Isso nenhum talento resolve.

## 3. Antes e depois

Nível 400 e 600, a árvore que está no ar, itens lendários do conjunto de cada build, habilidade ligada, sem únicos. São 576 lutas por
número com dois elementos e 504 com um.

| Quem vence quem (a meta é de 65% a 80%) | Hoje | Com o par |
|---|---|---|
| Tanque × golpe, 400 | 43% | **68%** |
| Golpe × arcano, 400 | 68% | **76%** |
| Arcano × tanque, 400 | 98% | **92%** |
| Tanque × golpe, 600 | 42% | **68%** |
| Golpe × arcano, 600 | 71% | **78%** |
| Arcano × tanque, 600 | 97% | **89%** |
| Os três com um elemento só, 400 | 44 · 76 · 96% | 67 · 83 · 84% |

| Arena de seis, 400 | Placar (1 = a média) | Livre | Colado | Bate a |
|---|---|---|---|---|
| Golpe | 0,85 → 0,87 | 11% → **22%** | 18% → 23% | 27 → 27 |
| Tanque | 0,96 → 0,97 | 1% → 1% | 21% → **62%** | 24 → **12** |
| Arcano | 1,14 → 1,12 | 2% → 12% | 17% → 23% | 26 → 25 |

| Fora da Arena | Hoje | Com o par |
|---|---|---|
| Golpe na defesa (o muro médio), 400 | 2.000 | 2.000 |
| Tanque perto do muro dele, 400 (quantas levas passa) | 95% | 91% |
| Golpe nos chefões de evento, 400 (dano da rodada) | 172,6 mil | 173,3 mil |
| Tanque nos chefões de evento, 400 | 1.508 | 1.531 |

- **Nenhum dos dois é obrigatório.** O tanque com o Corpo a corpo vence o tanque sem ele em 54% (180 lutas), e fora do galho ele não
  ajuda: o golpe que o leva até o grau II cai de 82% para 69% contra o arcano.
- **O arcano com o Olho de águia no grau II** já era a escolha de fora do galho mais forte, e continua: contra outro arcano vai de 66% para
  73%, e contra o golpe cai de 53% para 42%. Na arena de seis, 1,14 → 1,18.

### Nos bichinhos de verdade, muda onde lutam, e não quem ganha

| Na arena de seis | Placar | Livre ou colado |
|---|---|---|
| O golpe #12 (415), com o Olho de águia no V | 0,56 → 0,58 | livre 32% → 38% |
| O tanque #112 (236), com o Corpo a corpo no V | 0,91 → 0,90 | colado 31% → 55% |
| Os dois arcanos mais fortes (701 e 569), com o Olho de águia no II | 3,19 → 3,16 e 1,92 → 2,00 | igual |

As diferenças de placar estão dentro do erro. Do 236 ao 701, o nível decide a Arena antes de qualquer talento.

## 4. A escada do reaproveitamento

Parou no degrau 4, **estender**.

- **Ajustar o número (degrau 1) não basta sozinho.** Só esticar o alcance leva o golpe a vencer o arcano em mais de 90%: precisa do preço.
- **O que foi reaproveitado:** o alcance, a velocidade dos passos e a vida, que todo bichinho já tem, e a lentidão que o tanque já espalha
  em volta dele e hoje quase não usa. Não entra recurso, tela nem moeda.
- **O que entra no motor:** um campo no lutador (o passo do talento) e uma linha no andar da Arena (parar mais perto).
- **A referência:** o Path of Exile tem o mesmo par de opostos, um que rende mais de perto e menos de longe
  ([Point Blank](https://poedb.tw/us/Point_Blank)) e outro que rende mais quanto mais longe ([Far Shot](https://poedb.tw/us/Far_Shot)).

## 5. As opções

| | O que entra | A favor | Contra |
|---|---|---|---|
| **A. O par** (recomendada) | o Olho de águia novo e o Corpo a corpo | os três lados do triângulo melhoram juntos; fecha metade do buraco da árvore do tanque | o tanque perde de 1 a 5 níveis de muro |
| B. Só o Olho de águia | o alcance com o preço | a menor entrega | brigar perto continua sem motivo |
| C. O par num item | um lendário para cada lado | rende mais variedade | quase ninguém teria; o Olho de águia continuaria fraco |

**O outro buraco da árvore do tanque fica aberto** (9 pontos) até um problema pedir um talento.

## 6. O que foi medido e saiu

Para ninguém repetir:

- **O preço no ritmo do golpe:** resolve a Arena, mas tira 18% do dano nos chefões, onde o golpe vive.
- **Só andar mais devagar, sem a vida:** o golpe passa a vencer o arcano em 88% a 94%.
- **Recuar de quem chega, e não só do alvo:** 2 a 4 pontos a mais de tempo livre.
- **A areia que cresce com a turma:** todos batem mais de perto, e na tela fica mais embolado.
- **Passos menores para todos:** o golpe vence o arcano em 86% a 90%.
- **O Corpo a corpo trazer lentidão própria:** não muda nada nos tanques de verdade e na régua leva o tanque acima da meta
  contra o golpe (83% a 85%).
- **A Mira de longe e o recuo do Atirador** já tinham saído em 11 e 16/12, e não voltaram aqui.

## 7. Junto com os lendários novos

O par e os dez lendários ([`unicos-novos.md`](unicos-novos.md)) mexem no mesmo triângulo, e por isso foram medidos juntos. Com o tanque aguentando melhor o
golpe, as Luvas de Gosma ganharam um pouco mais **só na Arena** (75% da casca não segura, contra 65% em todo lugar), do mesmo jeito que o dono pediu para o
Dente. As viradas e as trocas de cada peça estão na seção 12 de lá.

## 8. Os riscos

- **O check do triângulo media uma árvore que saiu do jogo,** e daria um resultado pior do que é. Ele passou a medir a árvore de hoje antes, no PR #218.
- **Quem já tem o Olho de águia muda sem pedir.** São três bichinhos, dois deles do dono.
- **Não medido:** os torneios de trios, o suporte e a Grande Ruptura.

## 9. As etapas

1. O check do triângulo passa a medir a árvore de hoje (só a régua, nada no jogo).
2. O Olho de águia novo e o Corpo a corpo, com os testes, a fotografia dos números, o manual, o contrato e a tradução.
3. Os dez lendários, com o que muda só na Arena ([`unicos-novos.md`](unicos-novos.md)).
4. O desenho, com o `bichinho-arte`: o ícone do Corpo a corpo, e a luta usando quase toda a areia (152 × 66 no lugar de 128 × 56). Em nove ciclos de
   verdade, o corpo coberto por outro caiu de 8,5% para 5,2% do tempo, sem mexer em número nenhum.

## 10. O que o dono decidiu

Os três, em 29/12/2026:

1. O par com estes números (a opção A).
2. O nome: **Corpo a corpo**.
3. Um Elixir do esquecimento para as duas contas que já têm o Olho de águia, porque o talento delas muda. Ele entra uma vez, na
   atualização do banco (`db._eagle_potion`), e o diário de cada bichinho conta o que mudou.

**O que ficou no jogo** são os números da seção 1, sem ajuste. No extremo (a destreza 50 vezes a das outras forças, com o talento no V), o alcance vai a 57
na Arena, onde os rivais começam a 76, e a 67 dos 100 do caminho na defesa. Antes eram 44 e 52.

