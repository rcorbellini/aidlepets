# #81: o baú cheio e o raro novo

**Vamos fazer (23/12/2026), pela opção B.** Issue #11, PR #17.

## 1. O resumo

Com o baú cheio, o comum, o incomum e o raro novos tiram o lugar do guardado de nível mais baixo da mesma raridade, se ele
for de nível menor. O elemento só desempata no mesmo nível. O PR, como chegou, poupava o elemento antes do nível, e a medida
mostrou que isso jogava fora a peça melhor.

## 2. A sugestão e o problema

O pedido: com o baú só de raro para cima, poupar no desmanche automático quem tem elemento, efeito ou conjunto, e deixar o
item novo deslocar o pior da mesma raridade. O problema por trás: a regra de 08/12 (a sugestão #49) só tirava raridade menor,
então o raro novo virava pó mesmo sendo melhor que um raro guardado, e a pessoa desmontava uma peça na mão a cada sessão.

## 3. O que existe hoje

- De 16 a 23/12, pelo menos 273 raros e 422 incomuns novos viraram pó com o baú cheio. Nenhum épico: a #49 já o protege.
- O elevar (`petgear.fuel`) usa o tipo e o nível do combustível, nunca o elemento. Vestido no bichinho do mesmo elemento, o
  item vale 15% a mais (`MATCH`), uns 2,4 níveis (`GROWTH`).
- Nenhum raro tem efeito, e todo épico tem: poupar pelo efeito não muda a escolha.

## 4. A escada

Degrau 1, ajustar: a ordem e o filtro de `petgear.spare_for`. Nenhum recurso, tela ou ação nova.

## 5. As opções

| | O que é | A favor | Contra |
|---|---|---|---|
| A | O PR como chegou: poupa o elemento e o efeito, e só o raro sem elemento sai por outro raro | é o pedido | sai o raro de nível 500 e fica o de 100 com elemento; quando só sobra raro com elemento, o novo volta a virar pó |
| **B (escolhida)** | Sai o de nível mais baixo; o elemento desempata; vale até o raro | o combustível melhora sozinho | pode sair um raro baixo guardado pelo elemento ou pelo conjunto |
| C | B, com um cadeado por item | protege também o conjunto | coluna, botão e rota; o refino +1 já protege |

## 6. O antes e o depois

`uv run python scripts/bichinho_bau_cheio.py`: 60 itens (80% raros, 20% épicos) chegando em três baús reais, 200 vezes. Os
níveis são os dos itens reais; o tipo e o elemento são sorteados.

| | Antes | A | **B** |
|---|---:|---:|---:|
| Raro em pó tendo um pior guardado (contas A / B / C) | 24 / 48 / 22 | 20 / 35 / 24 | **0 / 0 / 0** |
| Nível médio do melhor combustível de cada tipo | 4.549 / 566 / 1.208 | 4.546 / 732 / 1.447 | **4.610 / 907 / 1.740** |

## 7. Os pontos sensíveis

- **A economia:** o pó da troca de raro por raro é o mesmo. As moedas caem um pouco, porque o desmanche paga pelo nível e
  agora sai a peça de nível menor. O combustível melhor pode gastar mais pó no elevar, que sobra.
- **O começo, o meio e o fim:** vale para quem enche o baú, do meio em diante.
- **A defesa, os chefões, a arena e a progressão:** nenhum número da luta muda. O combustível de nível maior chega mais cedo, no
  mesmo teto (`CAP_K`). Não medido.
- **As builds e as escolhas:** o épico e o lendário não tiram outro igual, porque o efeito pode ser o que a pessoa guarda.
- **A energia, a personalidade, o social, o tempo trabalhando:** não mudam.
- **Quem já joga:** nada a converter.
- **A complexidade:** nada novo.

## 8. O que muda para quem joga

O baú cheio melhora sozinho. O que saiu continua no boletim, pelo nome. O item refinado, o vestido e a relíquia nunca saem.

## 9. A conferir

Uma semana depois da publicação: os raros novos em pó (a mesma régua, com `--desde` na data da publicação) e se alguém reclama
de um raro de conjunto ou de elemento que saiu (a resposta guardada é o cadeado, a opção C).

## 10. A decisão

O dono escolheu a B em 23/12/2026. A resposta que foi para a caixa:

> Vamos fazer, com um ajuste: com o baú cheio, o raro novo tira o raro guardado de nível mais baixo, em vez de virar pó. O
> elemento só desempata, porque o elevar usa o nível da peça. Para guardar uma peça, refine: a refinada nunca sai sozinha.
