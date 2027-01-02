# As armas: a habilidade que cada chefão deixa

O pedido do dono (23 e 24/12/2026): "agora vai ser a terceira via da habilidade", "a habilidade traz uma mecânica nova" e "não pode
haver um item onde ele é soberano como um todo". O código é `cardline/petarms.py`; a régua, `scripts/bichinho_armas.py`; a lore,
`docs/bichinho-lore/itens/armas.md`.

## O resumo

A arma é o oitavo lugar do bichinho, sempre lendária. Não soma força nem Poder: traz um golpe de chefão em ponto pequeno, que sai
sozinho assim que a recarga zera e há alguém ao alcance. Os doze chefões dão treze armas diferentes. Cada uma sorteia o
tempo bom, os tempos ruins, o entalhe, a qualidade e o conjunto.

## A escada: criar, com as peças que já existiam

Os quatro primeiros degraus não serviam: nenhum item dava uma habilidade que sai sozinha, e o único muda números, não abre um
golpe. O resto veio de casa:

| Peça | De onde veio |
|---|---|
| as doze habilidades originais | os chefões (`petdefense.BOSSES`), um por lugar |
| o lugar sem força e sem Poder | a relíquia |
| a recarga | as habilidades dos talentos |
| o tempo do lugar, o dia e a noite | `pet.weather`, `petlean.is_night` |
| o refino | `petgear.refine_info`, sem mudar nada |
| a qualidade de 0 a 100 | os atributos do lendário |
| o controle que rende cada vez menos nos chefões | o atordoado (`petreunion.stun_boss`) |

**O que não entrou:** moeda, pedra ou loja nova. A melhoria gasta armas, então a que não serve tem uso.

## As regras

- A arma fica disponível aos 3 s de cada vida e não gasta garra. A recarga de base é de 1 s no Sinete e de 13 a 15 s nas outras.
- **Quando sai:** assim que a recarga zera, com alguém ao alcance, no relógio da luta; não espera o golpe, o poder, a habilidade nem a
  garra, e sai até no treino de defesa (30/12/2026, o dono: "zerou cooldown solta"). Atordoado, não sai. Perto de 10% das vezes ele
  se atrapalha e perde 3 s, mais no teimoso e menos no disciplinado.
- **Em quem vai:** cada arma tem a sua escolha em cada campo (`petarms.FIELDS`); sem ninguém que sirva, vai no mais perto.
- **O dano:** no elemento da arma, o do chefão que a deixa (Cetro do Trovão, raio; Agulha das Dunas, brasa; Garfo do Abismo, sombra),
  na roda, na resistência e no protegido, como um poder daquele elemento; o segundo elemento dele não soma (30/12/2026, o dono: "o
  dano ser do tipo da arma e não do personagem"). O tamanho do dano continua saindo do poder dele.
- **O sorteio:** um tempo bom; de um a quatro ruins (dois e três são os mais comuns, e o dia e a noite nunca juntos); o entalhe (ligeiro,
  fundo ou leve); a qualidade; o conjunto. O tempo que aparece menos pesa mais: dia e noite 20%, sol, vento e névoa 30%, chuva
  e calor 45%, tempestade e neve 60%. O nublado é neutro.
- **A melhoria:** o refino de todo item, até o +50; uma arma apaga o tempo ruim que é o bom dela; 1, 2, 3 e 4 armas sobem a
  qualidade para 25, 50, 75 e 100.
- **A conta da força:** base × (refino × qualidade × entalhe) elevado a 0,7 × tempo. Sem teto: o último + e o tempo bom sempre
  contam.
- **De onde cai:** o sorteio da Grande Ruptura (a arma do chefão da última frente que cair), o covil (1% na primeira vitória da
  semana contra cada chefão) e, desde 01/01/2027, o sorteio do Torneio dos Trios (qualquer modelo, quando os pontos de todos batem a meta).

## O Sinete do Colosso

O Golem da Pedreira alterna entre a Marreta e o Sinete a cada segunda-feira. No covil, vale uma única chance de 1%
na primeira vitória contra ele na semana, em qualquer grau. Na Grande Ruptura, se a Pedreira for a última frente a cair,
o sorteio dá a arma anunciada na prévia. Ela é a da semana de início da edição. As edições criadas antes da alternância
mantêm a Marreta. O presente do Natal de 2026 continua com as doze armas originais.

A cada uso, o **Selo de pedra** deixa uma marca, até três por portador e alvo. Entre os alvos disponíveis, o portador
prefere marcar e atacar o que tem mais marcas suas. No empate, continua no primeiro que marcou. Só o golpe comum ou
poder do portador consome as marcas dele naquele alvo, mesmo se errar. O alvo pode atacar sem perdê-las.

O Sinete preserva o elemento do golpe ou poder que gasta as marcas. O ganho por marca depende do refino, qualidade,
entalhe e tempo. Com 2% por marca e três marcas, o impacto direto no
alvo principal ganha 6%. O bônus fica fora da área, do segundo acerto do golpe duplo e do dano ao longo do tempo.
A arma pode marcar sem interromper a espera dos lendários do Golpe pesado. A régua
`scripts/bichinho_golpe_pesado.py --campos` mede a combinação na Arena, na defesa e nos chefões.

## As medidas das doze armas originais

Estas medidas são de dezembro de 2026, quando a arma ainda gastava metade da garra de um poder. O custo saiu em
29/12. Em 30/12, a recarga passou a decidir a hora de usar a arma e o dano direto dela passou a usar o elemento do chefão.

**O um contra um da Arena**, nível 400, lendário nos seis lugares, as três builds nos seis elementos (324 pares, 3 lutas em cada). A arma só
de um lado, em pontos de vitória a mais. "No meio" é +15, qualidade 50 e tempo neutro; "perfeita" é +50, qualidade 100, sem tempo
ruim e com um tempo raro (neve ou tempestade) no céu, o melhor caso.

| Arma | Chefão | Habilidade | No meio | Perfeita | Perfeita: golpe · arcano · tanque |
|---|---|---|---|---|---|
| Cetro do Trovão | Ave-trovão Gigante | Raio do céu | +1,6 | +6,6 | +6,5 · +5,6 · +7,7 |
| Adaga do Breu | Sombra Faminta | Sumiço | +2,5 | +5,2 | +7,1 · +9,3 · -0,6 |
| Tridente da Maré | Kraken | Onda | +0,2 | +2,4 | +6,8 · +1,5 · -1,2 |
| Sopro Engarrafado | Dragão de Brasa | Baforada | +1,3 | +6,5 | +11,4 · +4,6 · +3,4 |
| Cajado de Raízes | Ent Ancião | Raízes | +1,7 | +5,3 | +10,8 · +2,5 · +2,8 |
| Lança de Gelo | Mamute de gelo | Chão gelado | +2,0 | +6,3 | +8,3 · +5,6 · +4,9 |
| Chicote-Língua | Sapo-rei | Puxão | +3,0 | +4,1 | +8,6 · +0,3 · +3,4 |
| Catavento do Grifo | Grifo da tempestade | Desvio | +1,2 | +3,6 | +4,6 · +3,4 · +2,8 |
| Agulha das Dunas | Escorpião-rei | Ferroada | +2,0 | +7,0 | +8,0 · +5,6 · +7,4 |
| Garfo do Abismo | Devorador do abismo | Mordida | +2,7 | +5,1 | +5,9 · +3,7 · +5,9 |
| Frasco de Gosma | Gosmatriz | Gosminhas | +2,1 | +3,4 | +5,9 · +4,3 · +0,0 |
| Marreta do Colosso | Golem Colossal | Pisão | +2,0 | +6,5 | +12,7 · +4,0 · +2,8 |

As metas eram a perfeita até +7 e a do meio de +1 a +3. A Onda fica abaixo: ela é arma de defesa. Nenhuma célula com arma ganha de
todas as outras. Uma média de três lutas por par oscila perto de 2 pontos.

A Adaga de 24/12/2026 (com o crítico do escuro) mede +3,0 no meio e +4,8 perfeita.

**O muro da defesa**, no Pico, no Forte e no Abismo, seis bichinhos por célula: a perfeita muda de −0,8% a +1,7%. O Catavento, que nem
sai ali, "muda" +1,6%: é o tamanho da sorte. Nenhuma arma muda o muro.

**O chefão de evento**, os doze lugares, 8 sementes, a arma perfeita, depois da revisão de 24/12/2026 (abaixo). O dano a mais ou a menos:

| Arma | Golpe | Arcano | Tanque | Golpe, num time de cinco com a mesma arma |
|---|---|---|---|---|
| Adaga do Breu | +9,9% | +4,5% | +5,8% | +7,7% |
| Frasco de Gosma | +1,5% | +3,0% | +1,6% | +0,6% |
| Cetro do Trovão | 0 | +5,2% | +29,1% | +0,1% |
| Garfo do Abismo | −0,6% | +2,9% | +10,3% | +1,3% |
| Agulha das Dunas | −1,3% | +4,4% | +22,7% | −1,7% |
| Marreta do Colosso | −2,4% | +3,4% | −2,5% | +3,3% |
| Catavento do Grifo | −2,4% | +1,7% | −0,8% | −1,0% |
| Tridente da Maré | −2,6% | −2,2% | −5,2% | +1,6% |
| Cajado de Raízes | −3,5% | −0,6% | −1,3% | −2,6% |
| Sopro Engarrafado | −4,4% | −0,5% | −6,7% | −2,3% |
| Lança de Gelo | −5,6% | −2,4% | −6,3% | −4,4% |
| Chicote-Língua | 0 | 0 | 0 | −6,3% |

- **O tanque tira perto de um quarentavo do dano do golpe:** os +29% dele são menos de 1% da luta.
- Na época, o golpe gastava meia garra. As armas de controle trocavam dano por proteção e a Adaga rendia mais contra chefão.
- **A mediana da Adaga empata** (−0,6% sozinho, +0,8% no time): o ganho vem com a melhoria.
- **O Garfo contra o Kraken** (o que mais se refaz) dá +24% sozinho e +42% com cinco.

**A decisão do dono (24/12/2026): meia garra em todo lugar.** Um quarto só nos chefões tirava a perda, mas era uma regra por lugar, e a
Adaga nova iria a +17%. Essa regra valeu até 29/12/2026.

## A Adaga e a revisão dos efeitos (24/12/2026)

**A ideia do dono:** "uma arma de deixar invisível pro chefão nao mirar ele [...] e ele continua atacando invisível". Parou no
degrau de estender: a Adaga já sumia, mas o chefão seguia mirando nela e o poder a achava (+0,1% no golpe). Invisível de verdade dá
+2,8%; com todo golpe do escuro crítico, perto de +10%. Na Arena quase nada muda (a média da perfeita fica em +4,8).

**O que foi medido e recusado para o mesmo nicho:** furar a guarda (−0,9% no golpe; é do tanque), golpe duplo (−3,0%) e garra em dobro
(−4,5% a −6,6%).

**Cada arma em cada chefão** (`scripts/bichinho_armas.py efeito`: os usos por luta e o que ela fez, no evento, no covil, na Reunião, na
fúria e na Rainha). O que estava errado e foi consertado:

| Arma | O que acontecia | Agora |
|---|---|---|
| Puxão | contra sete chefões, um uso o prendia em quem puxou até o fim da luta | solta no fim do tempo e volta para o alvo de antes |
| Baforada | só valia se o golpe caísse dentro da janela: 0,6 a 1,1 s por uso | o golpe de sempre e a arrancada param o tempo todo: 1,5 a 1,8 s |
| Catavento | não saía contra o Devorador, não desviava a arrancada do Grifo nem a dose do Escorpião, e gastava garra na língua do Sapo-rei | sai e desvia nos três, e espera contra a Gosmatriz, a Sombra e o Sapo-rei |
| Mordida | saía a qualquer hora e pegava a cura por sorte | espera a cura e corta metade (`BITE_CUT`; cortando inteira, o Kraken ficava 79% mais fácil para cinco) |
| Ferroada | a de um bichinho apagava a do outro | o veneno de cada um corre à parte |

**Sem hora em alguns chefões, de propósito:** a Onda não sai no Sapo-rei, que não anda; as Raízes, em quem não corre atrás de ninguém; as
Gosminhas e a Onda, quando o chefão está em outro. A garra fica guardada. Na Rainha, a arma de dano do elemento imune não fere, como o poder.

**Sem arma, nada muda:** as lutas da Arena, da defesa e dos chefões de antes e de agora saem iguais, tiro a tiro.

**O tempo até a perfeita**, em 3 mil vidas simuladas, com o que cai gasto na arma principal:

| Classificados na Ruptura | Chefões do covil por semana | Mediana | O quarto mais rápido |
|---|---|---|---|
| 5 (como na de 23/12) | 12 | 0,9 ano | 0,7 |
| 5 | 6 | 1,1 ano | 0,8 |
| 10 | 12 | 1,3 ano | 0,9 |
| 10 | 6 | 1,8 ano | 1,2 |
| 20 | 12 | 1,7 ano | 1,2 |

A conta não inclui o refino até o +50, e supõe que a conta se classifica em toda Ruptura e que ela sempre é vencida.

A tabela é de antes do sorteio dos Trios (01/01/2027). Ela dá umas 15 armas até a perfeita. Com a arma dos Trios toda semana, a conta que
também joga o torneio junta as 15 mais cedo: com cinco classificados na Ruptura e seis times, de 0,9 para uns 0,6 ano; com dez e dez, de 1,3
para uns 0,9 (conta feita da tabela, sem simular de novo).

## Os riscos

- **A arma pode partir no refino** do +10 em diante, como todo item. É a mesma regra, mas a arma custa mais a repor.
- **Mais gente na Ruptura alonga o ano.** Com dez classificados, um segundo sorteio traz a conta de volta. Não foi feito.
- **O duelo entre dois do golpe é curto** (perto de 4 s): a primeira arma decide mais ali do que nos outros.

## O que ficou para depois

- As habilidades dos talentos que quase não saem na Arena (o Avatar): entrega separada.
- A arma desenhada na mão do bichinho.
