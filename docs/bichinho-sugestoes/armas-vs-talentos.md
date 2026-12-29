# Armas contra as habilidades dos talentos

Proposta, ainda sem mudança no jogo. O pedido do dono (29/12/2026): as armas parecem fracas pelo que gastam de garra e de
recarga, perto das habilidades dos talentos, e são bem mais difíceis de conseguir. Cabe um buff geral?

## O que está implementado no branch (29/12/2026)

- A arma não gasta garra (`petarms.COST` 0); o entalhe "leve" passa a recarregar 8% mais depressa.
- As que ferem batem pelo maior entre o dano por segundo da ficha e um poder: `× v × 2,5` na defesa e nos chefões (`HIT`) e
  `× v × 0,6` na Arena (`HIT_ARENA`).
- Arena medida (arma sozinha, veneno, trovão e mordida): nova +2 a +4, meio +3,4 a +4,5, perfeita +7,6 a +9. As metas são
  meio de +1 a +3 e perfeita até +7: passa um pouco, e o tanque é quem mais ganha.
- **Não medido:** defesa, chefões e o treino. A espera pela Fúria não foi feita. A fotografia dos números mudou e pede
  `dono-aprovou` no PR.

## Correção (29/12/2026): o treino do dono mostra que a recomendação abaixo não basta

No treino com o Professor Apito, um arcano forte, 30 s: o poder fez 13.124.591 (386.017 por uso, 34 usos) e a Agulha das
Dunas saiu uma vez, com 54.705. É **0,4% do dano**, e um uso dela vale um sétimo de um poder.

A causa está no código. O dano da arma é `petreunion.dps(ficha) × v` (`petfighter._arm`), e esse `dps` é a conta seca da
ficha: taxa de ataques × golpe ou poder. Ele não vê o que a luta põe por cima do poder (`petarena.py`, o estouro:
`POWER_K`, a Estrela, o Eco, o foco, a sobra da garra, o crítico do poder). Quanto mais a build cresce, mais a arma fica para
trás. A medida anterior (bichinhos sintéticos, chefões com +81 de Fúria e arma de até +15) não pegou isso no treino.

**Recomendação revista:** o dano da arma sai do poder de verdade, pela mesma conta do estouro, e não da ficha seca. Partida a
medir: um uso da arma nova vale 2 poderes e o da perfeita, 4 (hoje, 0,14 no caso acima). As de efeito (segundos e parte) não
mudam com isso. A garra zero e a espera da Fúria continuam valendo como segundo passo.

**Falta:** medir na Arena, nos chefões e na defesa; entender por que ela saiu só uma vez em 30 s, com recarga de 14 s.

## A conclusão (antes da correção)

**Não cabe subir a força de todas.** O que pesa é a garra: a arma tira do poder e da Fúria quase tanto quanto entrega.
A recomendação é **a arma deixar de gastar garra (só a recarga a segura) e esperar a Fúria acabar**, sem mexer na força.

## O que foi medido

Motor de verdade, nível 400, lendário com o conjunto do tipo, golpe, arcano e tanque (o suporte ficou de fora). Os pontos da
arma: nova (+0, qualidade 0), meio (+15, qualidade 50) e perfeita (+50, qualidade 100, sem tempo ruim, tempo raro no céu).
Arena: 324 pares, 4 lutas cada. Chefões: o evento, doze chefões, um bichinho sozinho, 8 sementes.

### Cada uma sozinha, contra não ter habilidade nem arma

Na Arena, em pontos de vitória a mais; nos chefões, em % de dano (a média das doze armas).

| | Golpe | Arcano | Tanque |
|---|---|---|---|
| Arena, habilidades | Fúria +14,8 · Tiro +4,9 · Cambalhota +0,7 | Leque -0,2 · Meteoro +0,2 · Avatar +4,6 | Investida -0,7 · Brado 0 · Carapaça +11,3 |
| Arena, arma nova / meio / perfeita | +5,3 / +6,2 / +10,8 | +1,5 / +2,0 / +4,3 | -0,3 / -0,2 / +3,3 |
| Chefões, habilidades | Fúria +81 · Tiro +15 · Cambalhota +1 | Leque 0 · Meteoro +0,7 · Avatar +13 | Investida -6 · Brado 0 · Carapaça +1 |
| Chefões, melhor arma perfeita | +15 (Adaga) | +5 | +14 (Trovão) |

- **Na Arena a arma já vale tanto quanto uma habilidade média.** Só a Fúria e a Carapaça ficam claramente acima.
- **Nos chefões a distância é a Fúria** (e, menos, o Tiro e o Avatar). Várias habilidades também medem zero ali.

### A arma por cima da habilidade, que é o jogo de quem tem as duas (chefões, % de dano)

| Variante | Nova | Meio | Perfeita | Casos abaixo de -0,5% (nova / meio / perfeita, de 36) |
|---|---|---|---|---|
| hoje | -2,0 | -1,5 | +0,8 | 29 / 25 / 18 |
| força x1,5, com a curva do refino achatada (`GROW` 0,45) | -3,5 golpe | -3,2 golpe | -2,4 golpe | quase não muda |
| espera a Fúria | -0,3 | +0,3 | +2,6 | 19 / 15 / 9 |
| meia garra vira um quarto, e espera a Fúria | -0,2 | +0,5 | +2,8 | 18 / 14 / 8 |
| força x2, e espera a Fúria | +0,4 | +1,5 | +5,8 | 11 / 10 / 5 |
| **sem garra, e espera a Fúria** | **+0,5** | **+1,1** | **+3,5** | **7 / 5 / 5** |

Dobrar a força quase não resolve a arma nova e leva a perfeita a +37% num caso. Tirar a garra resolve o começo, que é a
queixa, e o fim sobe pouco.

Pela garra, o dano da arma não é baixo: o Cetro novo do golpe dá perto de 950 com meio poder, contra 43 de um poder dele.
Pela recarga (13 a 17 s) é que ele é pouco: perto de 5% do dano por segundo.

## O custo de conseguir

A habilidade pede 10 pontos no galho (um ponto a cada 5 níveis). A arma cai no sorteio da Grande Ruptura ou com 1% na
primeira vitória da semana contra cada chefão do covil; a perfeita leva perto de um ano (`docs/bichinho-armas.md`).

## A recomendação

1. `petarms.COST` de 0,5 para 0, e o entalhe "leve" (hoje 30% menos garra) passa a precisar de outra troca. Sugestão: 8%
   menos força e recarga 8% mais curta, ainda não medida.
2. A arma espera enquanto a Fúria está ligada, nos três campos.
3. A força (`v`), a recarga e a melhoria ficam como estão.

Se depois disso o dono ainda achar fraca, o passo seguinte é encurtar a recarga, medindo antes.

## O que não foi medido

- **A Arena com a mudança.** É obrigatório antes de entrar: a arma já soma na Arena, e sem garra deve somar mais. As metas
  são a perfeita até +7 e a do meio de +1 a +3.
- **A defesa** com a mudança (antes dela, nenhuma arma mudava o muro).
- O covil, a Reunião e a Rainha; o time de cinco; o suporte; níveis abaixo de 400, inclusive o do bichinho de quem pediu.
- Os triângulos das builds e a fotografia dos números.

## O que depende do dono

- Aprovar a mudança. Ela desfaz o "meia garra em todo lugar" que ele decidiu em 24/12/2026.
- Escolher o que o entalhe "leve" passa a fazer.
- O PR muda números e espera a etiqueta `dono-aprovou`.
