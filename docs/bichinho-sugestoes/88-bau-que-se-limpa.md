# #88: o baú que se limpa sozinho

**Vamos fazer (01/01/2027).** Issue #252, PR #253. O dono leu duas versões de regra fixa e decidiu: "precisa ser configurável e
dinâmico", no automático e no seletor em massa.

## 1. O resumo

A pessoa diz ao baú o que não quer guardar, numa regra só: as raridades, até que nível, quantas das melhores ficam e de que tipos. A
regra marca as peças no desmonte em lote e, se ela ligar, desmonta sozinha o que a defesa e o covil trouxerem. Antes de gravar, a tela
mostra o que sairia.

## 2. A sugestão e o problema

O pedido: uma regra que desmonta, na entrada, o item até a raridade e abaixo do nível que a pessoa escolher. Em uma semana de 177
visitas de hora em hora, 79 acharam o baú em 140/140, 82 desmontaram na mão para abrir lugar, e em 53 a defesa tirou um
guardado para o novo entrar.

O problema por trás são dois. O saque de rotina enche o baú, e baú cheio trava a compra, a encomenda e a aposta do ferreiro e o
prêmio dos marcos da defesa. E escolher o que sai é um trabalho repetido, que não é jogo. O dono trouxe o terceiro: cada um guarda
por um motivo. Ele segura todos os épicos para subir de raridade, e para ele o raro já não serve.

## 3. O que existe hoje

- Com o baú cheio, sai o guardado de raridade mais baixa e, nela, o de nível mais baixo, de qualquer tipo (a #49 e a #81).
- O elevar usa o comum, o incomum ou o raro do mesmo tipo e de nível **maior** que o da peça. O que não passa do nível da equipada não
  eleva nada.
- O cubo junta três peças iguais no tipo e na raridade e sobe uma de raridade, do comum ao épico.
- O desmonte em lote marcava só "comuns e incomuns". Os raros, que são quase tudo num baú do fim, a pessoa escolhia um a um.

## 4. A escada

Degrau 4, estender: o desmanche automático do baú cheio (`petgear.add`) e o seletor do lote passam a perguntar à mesma regra
(`petscrap`). Os de baixo não servem: um baú maior (ajustar) só adia, porque o saque não para, e a #81 (ligar o nível) já melhora a
troca, mas o baú continua cheio. Nenhum recurso novo. A regra é uma preferência da conta (`users.prefs`).

## 5. As opções

| | O que é | A favor | Contra |
|---|---|---|---|
| A | O pedido: até a raridade e abaixo de um nível fixo | é simples | o nível envelhece, e a regra leva a peça melhor que a vestida |
| B | Fica a melhor peça de cada tipo; a sobra sai (a segunda versão do PR) | não tem número para acertar | uma regra só para todo mundo; quem guarda por conjunto ou para o cubo perde peças |
| **C (feita)** | A pessoa monta a regra, vê a prévia, testa no lote e só então liga o automático | atende a A, a B e o caso do dono | é um painel a mais; o começo precisa ser cauteloso |

As escolhas da regra:

- **Raridades:** comum, incomum e raro. O épico não entra em regra nenhuma: no lote, ele se marca um a um, com o aviso de sempre.
- **Nível:** até o da equipada no ativo (o começo), até o da mais baixa que ele e o rancho vestem, abaixo de um número ou qualquer um. No
  mesmo nível, a peça mais rara que a equipada fica. Com o lugar vazio no ativo, nenhuma entra.
- **Guardar sempre:** a melhor de cada tipo (o começo), as três melhores (o trio do cubo) ou nenhuma. Em **Mais opções**, contar as
  melhores em cada conjunto.
- **Tipos de peça:** em **Mais opções**, com os seis ligados.

## 6. O antes e o depois

`uv run python scripts/bichinho_bau_cheio.py --semana`: sete dias de saque de chefão da defesa em três contas inventadas, com uma visita
por dia que eleva o que ele veste (a média de 10 semanas). Quem liga o automático marca pela regra uma vez, no começo.

| Conta no fim / no meio / no teto | Desligado (hoje) | A de começo | Com o raro | Com o raro, guardando o trio |
|---|---:|---:|---:|---:|
| Tempo com o baú cheio | 93% / 74% / 61% | 72% / 63% / 23% | **0% / 5% / 0%** | 1% / 10% / 0% |
| Itens no fim da semana | 140 / 60 / 60 | 140 / 60 / 60 | 133 / 60 / 25 | 138 / 60 / 29 |
| Nível médio do que ele veste no fim | 5.175 / 1.240 / 1.200 | 5.175 / 1.240 / 1.200 | 5.177 / 1.251 / 1.200 | 5.177 / 1.251 / 1.200 |
| Épico ou melhor em pó | 0 | 0 | **0** | 0 |

A regra de começo alivia pouco de propósito: ela não toca no raro. Quem enche o baú de raros escolhe o raro. Não medido: as contas de
verdade. A régua inventa o nível e o ritmo do saque (de 1 a 3 itens por hora).

## 7. Os pontos sensíveis

- **A perda sem escolha:** o automático nasce desligado para todos. Ao ligar, a tela diz quantas das peças de hoje sairiam. Ligado, só mexe no que
  caiu depois: o que já estava no baú fica, e mudar a regra começa a conta de novo. O Diário e o baú do lugar dizem, pelo nome, o que saiu.
- **O que nunca entra:** o épico, o lendário, a relíquia, a arma, a peça refinada, em uso ou de um equipamento salvo de qualquer bichinho da
  conta. A compra, o presente e o prêmio de evento não passam pelo automático.
- **A economia:** paga as moedas e o pó do desmonte à mão. Entra antes o que ficaria parado no baú; por item, nada muda.
- **O começo, o meio e o fim:** o bichinho novo, sem peça no lugar, não perde nenhuma pelo nível.
- **A defesa, os chefões, a arena e a progressão:** nenhum número da luta muda.
- **O idle:** serve a ele. Quem entra duas ou três vezes por dia acha o baú com lugar.
- **A energia, a personalidade e o social:** não mudam.
- **A complexidade:** quatro escolhas, com as duas menos usadas dobradas. A prévia responde a cada toque.

## 8. O que muda para quem joga

No baú, a linha **Desmanche automático**, com **Configurar**. Em **Desmontar vários**, **Marcar pela regra** no lugar de "Marcar comuns e
incomuns", e o mesmo **Configurar**. Pelo token: `POST /api/pet/gear/regra` (sem `save`, só a prévia), o `scrap_rule` e o
`items[].marked` de `GET /api/pet/gear`.

## 9. Os riscos

- Quem escolhe o raro e não guarda o trio perde raros que o cubo usaria. A prévia mostra quais, e o menu diz para que servem os três.
- O baú de quem guarda épicos ainda enche, bem mais devagar.

## 10. A conferir

Uma semana depois da publicação: quantas contas mudaram a regra, quantas ligaram o automático, quantas ainda vivem com o baú cheio e se
alguém reclama de uma peça perdida.

## 11. A resposta

> Vamos fazer, e dá para configurar do seu jeito: as raridades, até que nível (o do equipado nele, o do rancho ou um número), quantas das
> melhores de cada tipo ficam e os tipos de peça. A mesma regra marca as peças no desmonte em lote e, se você ligar, desmonta sozinha o que a
> defesa e o covil trouxerem. Você vê a prévia antes, e o que já está no baú fica. Épico nunca entra.
