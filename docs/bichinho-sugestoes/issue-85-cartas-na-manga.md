# A issue #85: "cartas na manga para cada bichinho" (análise, 25/12/2026)

> **Pedido do dono (24/12/2026):** analisar a [issue #85](https://github.com/rcorbellini/aidlepets/issues/85) de forma crítica e com números,
> ver o que não faz sentido e o que dá para aproveitar. Não veio da caixa do rancho: não tem status lá. **Nada mudou no jogo.**
>
> A tríade e os elementos saíram de `scripts/bichinho_equilibrio.py`, com as variantes numa cópia do jogo. Os talentos contra chefão têm
> análise própria: [`talentos-nos-chefoes.md`](talentos-nos-chefoes.md).

## 1. O resumo

- **Os números dela conferem.** A tríade no nível 400, com a mesma régua: 58 · 73 · 86 na issue, 58 · 73 · 87 aqui (tanque > golpe, golpe >
  arcano, arcano > tanque). Com mais lutas, 57 · 75 · 83. A meta é de 65 a 80 em cada lado.
- **Ela achou defeitos de verdade:** o controle que trava a luta, a garra que some e a variação da Vastidão que não vale contra chefão.
- **O remédio é grande demais.** São cinco camadas novas de escolha grátis. Só no Arcano, 252 combinações para equilibrar (6
  especializações, 2 essências, 3 habilidades e 7 estados de metamagia). Quatro consertos pequenos resolvem os defeitos.

**Recomendação:** não levar o pacote. Aproveitar os quatro consertos da seção 4, nesta ordem.

## 2. O que ela pede, e o problema por trás

| A proposta | O problema por trás |
|---|---|
| Soltar o efeito do elemento, como especialização | A luta entre iguais se decide no elemento de nascença |
| A roda com +20% e +10%, e a essência pura ou dupla | O elemento pesa pouco como escolha |
| Limite de 1/3 na garra perdida | Quem quebra a concentração trava quem paga caro pelo poder |
| Habilidades automáticas, e um papel para cada uma do Arcano | Na Arena, algumas habilidades quase não saem |
| Metamagias, técnicas do Golpe e posturas do Tanque | Falta o que ajustar entre uma luta e outra |
| A Noite da Arena em rounds de 10 minutos | O mesmo |

## 3. O que não fecha

- **A premissa.** Ela quer um bichinho só, bom em tudo. A regra do nascimento (21/12/2026) diz o contrário: cada um nasce melhor em algum
  contexto, e fora dele "não vai tirar o melhor proveito".
- **O efeito solto não equilibra três builds com um número.** São de 11 a 13 pares desequilibrados em 45, como ela mediu. Mas 9 ou 10 são tanque
  contra tanque, e nenhum é do golpe. A Brasa é o melhor efeito do Tanque (88% de vitórias) e o pior do Arcano (33%).
- **A roda +20/+10 quase não muda a Arena.** Dá 4,7% a mais de dano na média. Contra chefão, o ganho é só de quem joga.
- **A essência rende pouco:** acertar a escolha vale 2,9% de dano na média, e 6,8% no melhor caso.
- **As metamagias não são escolha num alvo só.** Potencializar sempre ganha (+6,7%) e Transmutar sempre perde (−4%). Ampliar, Duplicar, Estender
  e Sutil perdem de 20% a 50% do dano.
- **As habilidades do Arcano foram medidas em duelo,** onde o Leque e o Meteoro não foram feitos para sair. Quantas vezes cada uma sai por
  ciclo, com 2, 3 e 6 bichinhos na areia: o Leque, 0,7 · 5,3 · 8,8; o Meteoro, 0,1 · 5,8 · 10,1; o Avatar, 8,0 · 7,9 · 8,8. E nenhuma das cinco
  variantes dela deixa os dois lados do Arcano entre 65% e 80%.
- **"Quem ajusta leva vantagem" premia o robô.** Em dez dias, 45% das ações vieram pelo token de acesso (2.114 de 4.662). A troca de habilidade já
  é livre desde 21/12, e duas contas a usaram.
- **A Noite em rounds:** a troca já vale no ciclo seguinte, a cada 3 minutos. O round de 10 minutos faria esperar mais.
- **As outras builds ficaram de fora.** O Suporte não aparece. O Golpe e o Tanque só têm exemplos, sem medida.

## 4. O que dá para aproveitar

### 4.1 O empurrão entra na regra do controle repetido

Ela cita de passagem, e é o mais grave. O preso e o atordoado repetidos já duram metade (`petarena.DR_K`, `DR_WIN`). O empurrão ficou fora. No
400, contra o Arcano da Maré, o Tanque não solta **nenhum** poder.

| O Arcano da Maré vence | 400, hoje | 400, com a regra | 120, hoje | 120, com a regra |
|---|---|---|---|---|
| o Tanque | 98% | 92% | 82% | 78% |
| o Golpe | 18% | 16% | 51% | 42% |
| outro Arcano | 65% | 49% | 74% | 45% |
| *poderes do Tanque por luta* | *0,0* | *8,2* | | |

É o degrau 2 da escada: ligar o empurrão numa regra que já existe.

### 4.2 O limite de 1/3 na garra perdida

| | Hoje | Com o limite |
|---|---|---|
| Tanque > golpe, no 400 | 57% | **66%** |
| Golpe > arcano, no 120 | 62% e 65% | 59% e 62% |
| Golpe > arcano, no 60 | 79% e 82% | 74% e 76% |

São duas sementes no 60 e no 120. O dono pediu para evitar tetos na Arena (30/11/2026), e abriu a exceção do preso e do atordoado. Há duas
saídas sem teto, e as duas são piores:

- a regra do controle repetido na garra chega a 65%, mas tira de 9 a 10 pontos do golpe contra o arcano no 60 e no 120;
- metade da chance do Golpe firme só chega a 60%.

**Os dois consertos juntos:** 66 · 74 · 82 no 400, e 45 · 59 · 75 no 120. Na Arena de seis nada muda: os pontos do Golpe, do Arcano e do Tanque
vão de 0,91 · 1,09 · 1,00 para 0,90 · 1,09 · 1,00 vez a média.

### 4.3 Os talentos sem efeito contra chefão

O erro que ela aponta existe, e é maior: 20 efeitos, nas builds Arcano, Tanque e Golpe. Veja [`talentos-nos-chefoes.md`](talentos-nos-chefoes.md).

### 4.4 As habilidades no um contra um

Em 96 duelos por habilidade, o Leque e o Meteoro saem em 2% das lutas, a Cambalhota em 8% e a Investida em 12%. Isso importa: 52% dos ciclos de
verdade da Arena têm só dois bichinhos. O conserto é a ocasião de cada uma (`petskills.FIELDS`). Deixar todas automáticas, como ela pede, leva a
tríade a 59 · 86 · 66.

## 5. Os pontos sensíveis (dos quatro consertos)

- **A Arena:** a tríade no 400 fica dentro da meta em dois lados e a 2 pontos dela no terceiro.
- **O começo e o meio:** o golpe perde de 3 a 6 pontos contra o arcano, e segue na frente.
- **As builds:** quem perde é o Arcano da Maré. Os outros elementos dele não mudam com o empurrão.
- **A economia, a energia e a progressão:** nada.
- **A defesa:** não medida. A garra perdida e o empurrão são da Arena.
- **Os chefões:** só o item 4.3.
- **A complexidade:** nada novo. São os degraus 1 e 2 da escada.

## 6. As etapas, se o dono quiser

1. O empurrão na regra do controle repetido, com teste.
2. O limite de garra, com teste.
3. A ocasião das quatro habilidades no um contra um, medida antes.
4. Os talentos contra chefão, no pacote deles.

As três primeiras mudam número da Arena: pedem a fotografia nova, o `BALANCE` e a aprovação do dono.

## 7. Os limites desta medida

- Os bichinhos são simulados, todos lendários e no mesmo nível (60, 120 ou 400). O erro na tríade é de 3 a 7 pontos.
- No jogo de verdade, só três ativos passam do 400, e são todos arcanos.
- O Salto, o Lampejo, as metamagias, as técnicas e as posturas não foram simulados. As contas das metamagias são de papel.

## 8. O que o dono decide

1. **Aceita o limite de garra, mesmo sendo um teto?** Recomendo que sim, como a exceção do preso e do atordoado.
2. **Os talentos contra chefão:** a decisão está na análise deles.
3. **A troca grátis:** a barra de habilidades troca habilidade, poder e arma num toque desde 24/12. Recomendo medir o uso dela por duas semanas antes
   de criar outra escolha.

## 9. Rascunho da resposta para a issue

Para o dono postar, se aprovar os quatro consertos:

> Obrigado pela análise. Refizemos os seus números e eles conferem.
>
> Não vamos levar o pacote inteiro. O bichinho nasce melhor em algum contexto, e essa é uma regra do jogo. Cinco camadas de troca grátis apagariam
> isso, e dariam mais vantagem a quem usa automação.
>
> Os defeitos que você achou são reais, e vamos tratar deles: o empurrão que trava a luta, a garra perdida sem limite, os talentos que não valem
> contra chefão e as habilidades que quase não saem no um contra um.
