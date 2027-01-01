# #88: o baú que se limpa sozinho

**Vamos fazer (01/01/2027).** Issue #252, PR #253. A primeira versão do PR era o pedido ao pé da letra; o dono pediu para resolver
a dor do jeito que fosse melhor.

## 1. O resumo

O baú ganha o **Desmanche automático**, desligado no começo. Ligado, o que a defesa e o covil trazem só fica se for a melhor
peça do tipo. A sobra vira moedas e pó. Vale até o comum, o incomum ou o raro, pela página e pelo token. E **Marcar sobras**, no
desmonte em lote, limpa num toque o que já está guardado.

## 2. A sugestão e o problema

O pedido: uma regra que desmonta, na entrada, o item até a raridade e abaixo do nível que a pessoa escolher. Em uma semana de 177
visitas de hora em hora, 79 acharam o baú em 140/140, 82 desmontaram na mão para abrir lugar, e em 53 a defesa tirou um
guardado para o novo entrar.

O problema por trás são dois. O saque de rotina enche o baú, e baú cheio trava a compra, a encomenda e a aposta do ferreiro e o
prêmio dos marcos da defesa. E escolher o que sai é um trabalho repetido, que não é jogo.

## 3. O que existe hoje

- Com o baú cheio, sai o guardado de raridade mais baixa e, nela, o de nível mais baixo, de qualquer tipo (a #49 e a #81).
- O refinado, o vestido e a relíquia não saem. Refinar é o jeito de proteger uma peça.
- O elevar usa o comum, o incomum ou o raro **do mesmo tipo** e de nível maior, um por vez: do segundo melhor em diante, a peça só
  serve ao cubo ou ao conjunto.
- O desmonte em lote marca "comuns e incomuns". Os raros, que são quase tudo num baú do fim, a pessoa escolhe um a um.

## 4. A escada

Degrau 4, estender: o desmanche automático do baú cheio (`petgear.add`) passa a valer também com lugar, com outra pergunta ("o
baú tem uma igual ou melhor deste tipo?"). Os de baixo não servem: um baú maior (ajustar) só adia, porque o saque não para, e a
#81 (ligar o nível) já melhora a troca, mas o baú continua cheio. Nenhum recurso novo, nenhuma tela nova: uma linha no baú.

## 5. As opções

| | O que é | A favor | Contra |
|---|---|---|---|
| A | O pedido: até a raridade e abaixo de um nível fixo (`raro:2000`) | é simples e a pessoa manda | o nível envelhece: baixo, não pega nada; alto, leva a peça melhor que a vestida, o combustível e tudo o que um bichinho novo acha |
| **B (feita)** | Fica a melhor peça de cada tipo; a sobra sai | não tem número para acertar, acompanha o bichinho e serve ao novo | não olha o conjunto nem o elemento |
| C | B, sempre ligado para todos | resolve sem ninguém configurar | muda o baú de quem já joga sem avisar, e quem junta raros perde peças |

A sobra é a peça comum, incomum ou rara que tem no baú outra do mesmo tipo igual ou melhor **na raridade e no nível**. O raro de
nível 500 faz sobrar o raro e o incomum de 500 para baixo, e não o incomum de 501.

## 6. O antes e o depois

`uv run python scripts/bichinho_bau_cheio.py --semana`: sete dias de saque de chefão da defesa em três contas inventadas, sem desmonte à
mão (a média de 20 semanas). O saque passa pela própria `petgear.add`.

| | Desligado (hoje) | A, `raro:2000` | **B, até o raro** |
|---|---:|---:|---:|
| Tempo com o baú cheio: no fim / no meio / no teto | 100% / 82% / 65% | 100% / 0% / 0% | **0% / 0% / 0%** |
| Itens no fim da semana | 140 / 60 / 60 | 140 / 22 / 11 | **49 / 31 / 17** |
| Nível médio do melhor combustível | 5.202 / 1.303 / 1.200 | 5.202 / 0 / 0 | **5.207 / 1.312 / 1.200** |
| Épico ou lendário em pó | 0 | 0 | **0** |

Não medido: as contas de verdade. A régua inventa o nível e o ritmo do saque (de 1 a 3 itens por hora).

## 7. Os pontos sensíveis

- **A economia:** a sobra paga as moedas e o pó do desmonte à mão. Entra antes o que ficaria parado no baú; por item, nada muda. Na
  Grande Ruptura, o bônus do lugar já valia para o desmanche do baú cheio e vale para este.
- **O começo, o meio e o fim:** o bichinho novo guarda a primeira peça de cada tipo e troca por melhores.
- **A defesa, os chefões, a arena e a progressão:** nenhum número da luta muda. O melhor combustível fica sempre.
- **As builds e as escolhas:** o conjunto e o elemento não contam, como na #81. Quem junta raros de um conjunto, ou para o cubo, para no
  incomum ou refina as peças. A peça de um equipamento salvo do bichinho ativo não sai.
- **O idle:** serve a ele. Quem entra duas ou três vezes por dia acha o baú com lugar.
- **A energia, a personalidade e o social:** não mudam.
- **Quem já joga:** desligado no começo, nada muda até a pessoa ligar.
- **A complexidade:** uma escolha no baú e um botão no lote. O nível fixo ficou de fora.

## 8. O que muda para quem joga

No baú, **Desmanche automático**: desligado, só o comum, até o incomum ou até o raro. Em **Desmontar vários**, **Marcar sobras**. O boletim e o
baú do lugar dizem, pelo nome, o que saiu por ele, sem culpar o baú cheio. Pelo token: a ação `desmanche_auto`, o `auto_scrap` e o
`items[].surplus` de `GET /api/pet/gear`.

## 9. Os riscos

- Quem liga com raros guardados por conjunto os perde quando chega um melhor do tipo. A tela diz isso e diz para refinar.
- O épico não sai por ele: um baú só de épicos ainda enche, bem mais devagar. Quem decide é a pessoa.

## 10. A conferir

Uma semana depois da publicação: quantas contas ligaram, quantas ainda vivem com o baú cheio e se alguém reclama de um raro de conjunto.

## 11. O que o dono decide, e a resposta

Se ele continua desligado no começo ou se vem ligado para as contas novas (a opção C, só para elas).

> Vamos fazer, de um jeito mais simples: o baú ganha o Desmanche automático. Ligado, fica a melhor peça de cada tipo do que a defesa e
> o covil trazem, e a sobra vira moedas e pó. Sem nível para acertar: ele acompanha o bichinho. E Marcar sobras limpa num toque o que já
> está guardado.
