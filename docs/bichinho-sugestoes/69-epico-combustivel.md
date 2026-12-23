# #69: o épico como combustível do lendário

**Em proposta (23/12/2026), à espera do dono.** Issue #13. O protótipo está neste mesmo PR.

## 1. O resumo

O lendário passa a aceitar um épico como combustível do elevar, e só o que a pessoa escolher. O automático não muda, e o
custo também não: o pó, que sobra, segura a subida.

## 2. A sugestão e o problema

O pedido: elevar o lendário com épico, "sempre escolhido por mim". Quem pediu tem o baú cheio de épico e quase nada das
outras raridades. O problema por trás: no fim de jogo, a peça que se guarda (o épico) é a única que não serve para subir a
peça que se usa.

## 3. O que existe hoje

- `petgear.FUEL`: comum, incomum e raro, do mesmo tipo e de nível maior. Vale para qualquer raridade que sobe: o épico já
  sobe com raro, e o raro também sobe com raro. Por isso a regra "só raridade menor" tiraria opção de quem tem, e o que
  falta é só o épico no lendário.
- O item do chefão da defesa sai incomum em 54%, raro em 40%, épico em 6% e lendário em 0,6%. Combustível cai muito.
- Mesmo assim ele some. De 09 a 22/12, em cinco contas, de 74% a 97% do desmanche foi do baú cheio; em quem pediu, nenhum (o
  desmanche é feito à mão). Só o boletim da defesa entra nessa conta.
- O pó sobra: na semana de 16/12 entraram uns 239 mil e saíram 177 mil, 130 mil no elevar.

## 4. A escada

Degrau 2, ligar o que existe: o épico entra no elevar. Nenhum recurso, tela ou ação nova. O degrau 1 (só um número) não
serve, porque o que falta é uma permissão.

## 5. As opções

| | O que é | A favor | Contra |
|---|---|---|---|
| **A (recomendada)** | O épico sobe o lendário, só escolhido, com o custo de hoje | resolve o pedido e gasta o pó que sobra | o épico alto passa a valer mais que o desmanche |
| B | A, com o pó 1,5 vez maior no épico | freia mais | duas tabelas de custo para explicar; o pó já freia |
| C | O baú cheio poupa o melhor combustível de cada tipo | ajuda as contas menores | não resolve a de quem pediu, que desmonta à mão |

## 6. O antes e o depois

Os lendários vestidos de cada conta (o ativo e os moradores) em 23/12, usando o combustível de maior nível do baú. O pó conta
um combustível por peça, sem descontar o mesmo item usado em duas.

| Conta | Lendários vestidos | Sobem hoje | Com o épico | Pó para subir todos: hoje | Com o épico | Pó guardado |
|---|---|---|---|---|---|---|
| A1 | 11 | 1 | 4 | 3.302 | 81.862 | 76.911 |
| A2 | 6 | 6 | 6 | 148.761 | 148.761 | 64.220 |
| A3 | 1 | 1 | 1 | 477 | 2.984 | 7.780 |
| A4 (quem pediu) | 6 | 4 | 4 | 39.197 | 66.345 | 19.499 |
| A5 | 1 | 1 | 1 | 5.106 | 5.106 | 14.809 |
| A6 | 4 | 2 | 3 | 11.309 | 21.475 | 18.023 |

O muro do bichinho ativo, sozinho, no lugar dele (`scripts/bichinho_muro.py`), depois de elevar tudo **sem olhar o pó**: é o
teto do efeito, não o que se alcança num dia.

| Conta | Agora | Tudo elevado, regra de hoje | Tudo elevado, com o épico | O épico soma |
|---|---|---|---|---|
| A1 | 2.000 | 2.000 | 2.000 | 0 |
| A2 | 1.024 | 3.790 | 3.790 | 0 |
| A3 | 576 | 619 | 746 | +127 (21%) |
| A4 (quem pediu) | 4.000 | 4.374 | 4.745 | +371 (8%) |
| A5 | 1.020 | 1.022 | 1.022 | 0 |
| A6 | 1.670 | 1.670 | 1.790 | +120 (7%) |

## 7. Os pontos sensíveis

- **A economia:** mais ralo de pó e de moedas; nenhuma torneira nova.
- **A energia, a experiência, os talentos, a personalidade:** não mudam.
- **O começo e o meio:** quase nada, porque pede um lendário.
- **O fim:** o teto do item (12 vezes o nível, `CAP_K`) continua: o épico só leva o lendário a um nível que já caiu.
- **A arena e os chefões:** não medidos nesta análise. O item pesa neles pelo nível, e o nível de chegada já era possível com
  um raro do mesmo nível.
- **As escolhas:** o épico passa a ter três usos (vestir, o cubo e o combustível), e a pessoa escolhe.
- **Quem já joga:** nada a converter.

## 8. O que muda para quem joga

No baú, o Elevar do lendário ganha a lista dos épicos que servem. Escolher um troca o nível e o custo, e a confirmação avisa
que é um épico e se ele tem refino. Pelo token: `elevar` com `ID:COMBUSTIVEL`, e as opções em `items[].elevate_picks`.

## 9. Os riscos

- Gastar um épico bom sem querer: só entra escolhido, com a confirmação em vermelho.
- O PR #17 (o baú cheio) mexe em `spare_for`, e não nestas funções: os dois podem entrar em qualquer ordem.
- Conferir uma semana depois: o pó que sai no elevar e o estoque de épico.

## 10. O que o dono decide

A, B ou C, ou nada. Rascunho da resposta para a caixa, se for a A:

> Vamos fazer: o lendário vai aceitar um épico como combustível, do mesmo tipo e de nível maior, e só o que você escolher. O
> automático continua usando comum, incomum ou raro. O custo em pó e moedas é o mesmo de hoje.
