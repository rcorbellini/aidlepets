# O Avatar do elemento na defesa e nos chefões (24/12/2026)

> O pedido (o dono): "tô achando o avatar fraco demais"; "valida o muro dele se muda, valida contra os chefes que arcano deveria
> ganhar, e valida na arena, comparando com os outros, ele não pode ser soberano também". As réguas: `scripts/bichinho_avatar.py`
> (o muro, os chefões) e `scripts/bichinho_avatar_alvos.py` (os alvos oficiais dos chefões com cada habilidade do arcano).

## O problema

Quem já solta um poder por golpe (do 220 em diante) trocava o poder por um estouro do mesmo tamanho, com 60% do raio, e perdia a
garra que passava do teto. E no Kraken o estouro errava na tinta, onde o poder não erra: 0,69 do arcano sem habilidade.

## O que mudou (só na defesa e nos chefões)

- O estouro tem o raio do poder (`field_radius` 1,0; na arena segue 0,6).
- Um quarto da garra que passaria do teto vai para os estouros (`field_surplus` 0,25).
- Na tinta do Kraken o estouro não erra, como o poder.

## A medida

O muro, em níveis a mais que o arcano sem habilidade (folha, sombra e maré; quatro lugares; 1 a 2 níveis podem ser ruído):

| Nível | antes | **agora** | sobra 50% | sobra 100% | Leque | Meteoro |
|---|---|---|---|---|---|---|
| 120 | +0,6 | **+1,4** | +1,9 | +4,3 | +6,7 | 0,0 |
| 220 | −2,0 | **+1,3** | +2,8 | +3,6 | +3,9 | −0,4 |
| 400 | −1,0 | **+3,7** | +3,4 | +4,3 | +3,6 | +0,2 |

Os chefões na régua oficial (golpe ÷ arcano no evento, 8 sementes; antes → agora · com o Leque):

| Chefão | 60 | 120 | 400 |
|---|---|---|---|
| Kraken | 0,60 → 0,38 · 0,54 | 0,51 → 0,35 · 0,42 | 1,75 → 0,92 · 1,17 |
| Gosmatriz | 0,16 → 0,16 · 0,25 | 0,28 → 0,26 · 0,30 | 3,74 → 3,16 · 3,93 |
| Sombra | 0,28 → 0,27 · 0,48 | 0,50 → 0,46 · 0,55 | 2,51 → 2,13 · 2,66 |

O arcano sozinho com o Avatar ÷ com o Leque, a média dos doze: 1,42 no 60 (era 1,36), 1,16 no 120 (1,06) e 1,28 no 400 (1,03).
Os alvos que passam com o Avatar: 96 → 97 no 60, 100 → 103 no 120 e 102 → 104 no 400, de 107 (com 50% ou 100% da sobra, 102 no 400).

A arena não muda: 2.184 resultados do um contra um no 400 e 60 lutas inteiras idênticos com e sem a mudança. O placar do ciclo
(500 rodadas): o Avatar 1,02 no 220 e 1,05 no 400; o Leque 1,21 e 1,16. Nenhuma célula no dobro dos pontos.

## O que fica aberto

- O Dragão no 120 com o Avatar: 1,74, e o alvo é 1,80. A régua dos alvos usa o Leque, então o `--conferir` não mostra isso.
- A Gosmatriz e a Sombra seguem do golpe no 400 com qualquer habilidade do arcano (a Fúria).
- O arcano da maré com o Avatar vence 53 de 62 por 75% ou mais no um contra um do 220. Já era assim.
- (Fechado no mesmo dia) O Meteoro na Gosmatriz: 0,22 do arcano sem habilidade no 400. Veja a ficha dos chefões, ponto 20.
- (Fechado no mesmo dia) A fotografia dos números não cobria as habilidades; desde este PR, o `petskills` entra nela.
