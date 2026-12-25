# Os talentos sem efeito contra chefão, build por build (análise, 25/12/2026)

> **Pedido do dono (24/12/2026),** a partir da análise da [issue #85](issue-85-cartas-na-manga.md): "o que mais me preocupa [são] os
> talentos sem efeito em chefão, e isso pra todas as builds, registra e vamos olhar elas mais de perto". **Nada mudou no jogo.**
>
> A régua é `scripts/bichinho_talentos_chefoes.py`. O aviso no texto de cada talento e item já está escrito, no ponto 2 da issue #130
> (PR #131, um rascunho que espera o dono). Aqui fica o que ele deixou em aberto: **ligar ou não, com números, build por build**.

## 1. O resumo

- **O chefão ignora 20 efeitos do jogo.** A ficha que ele lê (`petfighter.as_brawler`) não os leva, desde que a luta dos chefões
  deixou o motor da defesa (07/12/2026). Vale para o evento, o covil, a Reunião, a Rainha e a Hora dos Chefes, porque é a mesma luta.
  A issue #130 chegou à mesma lista por outro caminho.
- **O peso não é igual entre as builds.** No Arcano, 4 em cada 10 pontos não rendem nada, e outros 2 só rendem com a habilidade certa. O
  Tanque perde a parte que o protegeria do chefão. O Golpe quase não sente. O Suporte não perde nada.
- **Duas pedras-chave pioram o bichinho contra chefão:** a Sobrecarga (Arcano) só tira 10% da vida, e a Muralha (Tanque) só tira 10%
  do ritmo. Cada uma custa 4 pontos.
- **São três causas, e só uma é cara de ligar.** Em umas, a regra existe e o chefão não a lê. Em outras, falta um segundo alvo. As do
  elemento esticam um efeito que não existe contra chefão.
- **Ligar as duas primeiras causas corrige uma distância, e não cria outra.** No nível 400, com itens iguais, o Golpe tira 5,2 vezes o
  dano do Arcano no evento (a mediana). Com elas ligadas, 2,9 vezes.
- **O preço está na Reunião.** Com os bichinhos de hoje, o trio cairia em cerca de metade do tempo. A vida dele teria de subir junto. No evento
  e no covil a mudança é pequena.

| Build | Pontos em graus e pedras | Valem | Valem em parte | Só pela habilidade certa | Não fazem nada | Só cobram |
|---|---|---|---|---|---|---|
| Arcano | 48 | 19 (40%) | 0 | 10 (21%) | 15 (31%) | 4 (8%) |
| Tanque | 38 | 19 (50%) | 5 (13%) | 10 (26%) | 0 | 4 (11%) |
| Golpe | 48 | 34 (71%) | 10 (21%) | 0 | 4 (8%) | 0 |
| Suporte | 48 | 48 (100%) | 0 | 0 | 0 | 0 |

A árvore é a da régua no nível 400. Os nós de atributo ficam fora da conta, porque valem em todo lugar. O Tanque gasta o resto dos
pontos em magias.

**Recomendação:** a opção B da seção 7. O texto avisa agora. As duas primeiras causas se ligam num pacote só, com a regra que a Arena já
usa e a vida dos chefões refeita. O efeito do elemento continua desligado.

## 2. Build por build

Como ler: "hoje" é o dano dele com o talento ÷ sem o talento, na mesma luta e com a mesma sorte (evento · covil · Reunião). "Ligado" é o
que o protótipo da seção 5 mediu. ×1,00 é nenhum efeito. São 48 lutas por número no "hoje" e 24 no "ligado", nos doze chefões, com um erro
de uns 2% no dano.

### Arcano: o mais atingido

| Talento | O que promete | Hoje | Ligado | Causa |
|---|---|---|---|---|
| Canalizar | o poder mais forte | ×2,36 · ×2,38 · ×1,29 | — | vale |
| Eco arcano | o poder se repete | ×1,26 · ×1,27 · ×1,25 | — | vale |
| Lançador (pedra) | a garra enche antes | ×1,27 · ×1,15 · ×1,28 | — | vale |
| Foco | o poder sai antes | ×1,03 · **×0,85** · ×1,04 | — | vale, e atrapalha no covil (seção 9) |
| **Sobrecarga** (pedra) | o poder acerta crítico, por 10% da vida | ×0,99 · ×1,00 · ×0,99 | **×1,31 · ×1,41 · ×1,32** | 1 |
| **Fresta Arcana** | o poder atravessa 35% da guarda | nada | **×1,21 · ×1,20 · ×1,15** | 1 |
| **Selo Arcano** | o segundo poder no mesmo alvo bate mais | nada | **×1,16 · ×1,18 · ×1,06** | 1 |
| **Poder concentrado** (variação da Vastidão) | mais dano no alvo principal | nada | ×1,12 · ×1,10 · ×1,04 | 1 |
| **Vastidão** | o estouro maior e um alvo a mais | só com o Leque ou o Meteoro (×1,09 na Reunião) | ×1,00 · ×1,00 · **×1,37** | 2 |
| **Transbordo** | a sobra do dano passa adiante | só com o Meteoro | ×1,00 · ×1,00 · ×1,00 | 2 |
| **Os seis do elemento** | o efeito do elemento dura mais | nada (a Corrente longa, ×1,04 do poder) | depende do elemento (seção 5) | 3 |
| **Eco do elemento, Vidente** (escolhas) | o efeito do elemento, a área | nada | — | 2 e 3 |

- **Juntas:** Sobrecarga, Fresta e Selo dão ×1,83 · ×1,99 · ×1,62. Com a Vastidão e o Transbordo, ×1,84 · ×2,01 · ×2,26.
- **Antes do 400:** no 220, ×1,58 no evento. No 120 nada muda, porque a árvore da régua ainda não chegou nesses talentos.
- **As outras escolhas únicas valem:** Arcano, Estouro, Ampulheta e Oráculo inteiras, e a Lua sem a parte do elemento.

### Tanque: perde o que o protegeria

| Talento | O que promete | Hoje (o quanto leva) | Ligado | Causa |
|---|---|---|---|---|
| Casca grossa | segura o dano | ×0,79 · ×0,99 · ×0,66 | — | vale |
| Provocação | chama os inimigos | ×0,82 · ×0,99 · ×0,74 | — | vale |
| Bastião (pedra) | a defesa vira golpe | dano ×1,04 · ×1,10 · ×1,04 | — | vale |
| Vigor | mais vida, e recupera depois do controle | a vida vale | a recuperação, ×1,00 | 1, em parte |
| Espinhos | devolve parte do dano | dano ×1,04 · ×1,00 · ×1,12 | — | vale só contra onda (seção 9) |
| **Pele gelada** | quem bate fica lento | só com a Investida | **leva ×0,77 no evento e ×0,76 na Reunião, e cai menos** | 1 |
| **Guarda Arcana** | segura o poder, e deixa passar mais do golpe | só com a Carapaça | leva ×1,08 no evento e **×0,88 na Reunião** | 1 |
| **Muralha** (pedra) | devolve 3% do poder, por 10% do ritmo | dano ×0,92 · ×0,90 · ×0,96 | ×1,00: ligar não basta | 1 |

- **Tudo ligado:** ele leva ×0,79 no evento, com 0,38 queda a menos por rodada, e ×0,63 na Reunião. O dano dele cai um pouco (×0,95 e
  ×0,83), porque o chefão mais lento bate menos nos espinhos. O dano do time na Reunião fica igual (×1,02).
- **As escolhas únicas:** Guarda, Titã e Montanha valem, menos a parte da lentidão. O Colosso vale inteiro.

**A Muralha é um problema dela, e não do chefão.** Mesmo ligada, 3% de volta não aparece. Na Arena também não: com ela, o Tanque vence
46% dos duelos contra o Golpe, 2% contra o Arcano e 91% contra o Tanque. Sem ela, 49%, 2% e 88%. São 120 duelos por par, dentro do erro.

### Golpe: quase nada

| Talento | O que promete | Hoje | Ligado | Causa |
|---|---|---|---|---|
| Letal, Lança, Firme, Ímpeto | crítico, fura-guarda, força, ritmo | de ×1,35 a ×1,75 no evento e no covil | — | vale |
| Execução (pedra), Certeiro | crítico | ×1,17 · ×1,19 · ×1,18 e ×1,15 · ×1,12 · ×1,10 | — | vale |
| Olho de águia | alcance | ×1,02 · ×0,99 · ×1,07 | — | vale, e pesa pouco |
| Golpe duplo | dobra o golpe, e mais a cada acerto seguido | ×1,13 · ×1,14 · ×1,16 | a sequência, ×1,01 | 1, em parte |
| Sangria | a ferida, e o crítico a adianta | ×1,08 · ×1,06 · ×1,06 | o adianto, de ×0,97 a ×1,00 | 1, em parte |
| **Atirador** (pedra) | escolhe o alvo e ignora a Provocação | nada | só na Reunião, no Automático: ×0,97 dele, ×1,03 do time | 2 |

- **Ligar as peças que faltam não muda o Golpe:** ×0,98 · ×1,00 · ×1,00. A pedra Atirador é a única perda inteira.
- **As escolhas únicas valem.** Só o Dragão perde uma parte, a do elemento. A Estrela-guia vale e quase não pesa (×1,02).

### Suporte: a regra chega, o peso é que varia

Nenhuma peça dele é ignorada. O que ele faz aparece no time, em quedas a menos por rodada (evento · covil · Reunião, o erro é de uns 0,2):

| Pesa | Muda a luta e quase não pesa | Raro |
|---|---|---|
| Golpe de Socorro (−0,36 · −0,44 · −0,75) | Bolha de Guarda, Partilha de Fôlego, Reserva de Vida, Cura que Transborda | Limpar a Ferida: só o Escorpião envenena (4 lutas em 72) |
| Passo de Resgate (−0,25 · −0,64 · −0,50) | Ombro Amigo: ele leva de 1,4 a 1,8 vez mais, e o time não cai menos | Chamado de Volta (14 lutas em 72) |
| Triagem, na Reunião (−0,81) | Abrir a Guarda: repassa parte do golpe dele, que no 400 é um nono do golpe da build Golpe | Último de Pé: a ocasião não veio em 72 lutas |

Não é o mesmo problema. É uma build nova (23/12/2026), e o peso de cada ajuda pede uma medida própria, com o time dela.

## 3. As três causas

| Causa | O que é | Quem está nela |
|---|---|---|
| **1. O chefão não lê a regra** | A Arena usa, e serviria contra um chefão só | Sobrecarga, Fresta, Selo, Poder concentrado, Pele gelada, Guarda Arcana, Muralha, e parte do Vigor, do Golpe duplo e da Sangria |
| **2. Falta um segundo alvo** | Contra um chefão só não há o que fazer. Na Reunião e com as crias da Gosmatriz, há | Vastidão, Transbordo, Atirador |
| **3. Falta o efeito do elemento** | O talento estica um efeito que não existe contra chefão. Não dá para ligar o talento sem ligar o efeito | os seis do elemento, Eco do elemento, Vidente, e parte da Lua e do Dragão |

**O que já foi decidido:**
- O efeito do elemento contra chefão ficou "fora do pacote 1, para o dono" em 15/12/2026 (`docs/bichinho-motor-unico.md`, item 13). Medido
  naquele dia, a terça refeita caía de 85,8% para 62,3% da noite. As causas 1 e 2 nunca passaram por uma decisão.
- A Fresta ficou fora dos chefões "como a Lança" (11/12/2026). A Lança entrou em 15/12, e o motivo venceu.
- "Os talentos não podem ficar apagados" (I5) e "uma regra só, o lugar é que se ajusta" (I11, 16/12/2026), no checklist da v2. A I11 já dá o
  roteiro: conferir que o lugar usa a mesma regra do `petfighter` e, se faltar equilíbrio, ajustar o lugar.

## 4. Os itens têm o mesmo buraco

`scripts/bichinho_talentos_chefoes.py campos` lista todos. Os piores:

- **Sandálias da Maré Cheia:** o bônus "contra os chefões" delas é justamente um efeito que o chefão não lê.
- **Luvas do Tremor:** as duas partes que valem sempre (o crítico do poder e a área) não fazem nada.
- **Persistência, Geada e Tentáculo do Kraken:** nada.
- **Conjuntos:** Praia (2 e 4 peças), Pântano (2 e 4), Gruta (2), Geleira (2) e Cidadela (4): nada.

Ligar a causa 1 e a 2 acende também a parte desses itens que usa os mesmos campos.

## 5. O que acontece se ligar

**O protótipo.** Uma cópia do jogo (`06f630b7`) com um interruptor por regra, cada um com a conta que a Arena já usa. Com tudo desligado,
a luta sai idêntica à do jogo nas nove combinações testadas (três builds, três lugares). Ele não entrou no código: ficou no branch local
`prototipo/talentos-nos-chefoes`, com as medidas.

**Na régua oficial dos chefões** (`scripts/bichinho_chefoes_habilidades.py --conferir`, nível 400), com as causas 1 e 2 ligadas:

| Chefão | Golpe ÷ Arcano, hoje | Ligado | O dano do trio |
|---|---|---|---|
| Gosmatriz | 2,66 | 1,39 | ×1,07 |
| Dragão | 5,40 | 4,09 | ×1,01 |
| Kraken | 1,17 | **0,63** | ×1,38 |
| Ent | 5,03 | 2,89 | ×1,10 |
| Ave-trovão | 6,02 | 4,45 | ×1,11 |
| Sombra | 2,66 | 1,51 | ×1,30 |
| Sapo-rei | 4,86 | 2,75 | ×1,11 |
| Mamute | (sem este alvo) | | ×1,09 |
| Escorpião | 5,56 | 3,35 | ×1,13 |
| Grifo | 6,40 | 4,76 | ×1,12 |
| Devorador | 7,40 | 5,76 | ×0,99 |
| Golem | 5,19 | 2,80 | ×1,12 |
| **A mediana** | **5,19** | **2,89** | **×1,11** |

- **O Golpe segue na frente em 10 dos 11,** como o dono quis ("o golpe é focado em chefe", 21/12/2026).
- **O jeito dos chefões melhora onde estava furado.** Três deviam cair mais depressa para o Arcano (alvo de 0,8 ou menos), e hoje nenhum cai.
  Ligado, o Kraken volta ao alvo. A Gosmatriz e a Sombra andam mais da metade do caminho.
- **Nove alvos passam a falhar.** Quatro são só a vida do chefão (Kraken, Sombra, Escorpião, Grifo). Cinco pedem o agente
  `bichinho-chefoes`: o sopro do Dragão na Reunião, o Ent e o Sapo-rei na escala, a arrancada do Grifo e o gelo furioso do Mamute.

**Com os bichinhos de verdade.** São os nove com talentos que lutaram contra chefão desde 22/12, com a árvore e os itens deles:

| Onde | O dano do Arcano, sozinho | O que acontece com o chefão |
|---|---|---|
| Evento | ×1,41 na mediana, de ×1,29 a ×2,25 | com a sala toda, cai uns ×1,15 mais depressa (de ×1,06 a ×1,20) |
| Covil | ×1,75 na mediana, de ×1,55 a ×3,84 | o Arcano sobe uns 8 níveis, menos de um grau. O maior salto são quase 2 |
| Reunião | — | **o trio cai em cerca de metade do tempo:** ×0,55 no trio de 22/12, ×0,44 no de 29/12 |

- **As outras três builds** ficam onde estão: de ×0,98 a ×1,05 do dano.
- **No evento, o jogo já segura quem bate mais.** O dano entra pela conta côncava (`petdefense.free_points`): ×1,41 de dano vale ×1,12 de vida.
- **Na Reunião, o freio não veria as regras novas.** Ele sai da ficha (`petreunion.tame`), como a garra não entrava até 11/12. Os números da tabela
  já são com ele corrigido. Sem corrigir, o trio cai em um terço do tempo (×0,38 e ×0,31).
- **A parte das outras builds no dano encolhe:** no evento, de 26% para 23%. Na Reunião, de uns 23% para uns 13%.
- **Quem paga hoje é o Arcano:** 41% dos pontos desses quatro (de 29% a 49%) estão em talento sem efeito próprio contra chefão, e a Sobrecarga
  é comum entre eles. Ninguém tem a Muralha nem o Atirador.
- **O salto grande é uma soma.** A Sobrecarga (50%) e as Luvas do Tremor (até 45%) juntas levam ao poder quase toda a chance de crítico do
  golpe. Só isso vale até ×2,25 do dano, no covil.

Na Reunião vale a comparação, e não o minuto: a régua põe os nove na luta o tempo todo, e na noite de verdade eles entram e saem. Três sorteios por
número, com um erro de uns 3%.

**O efeito do elemento (a causa 3), à parte.** No Arcano, no evento, com a conta da Arena:

| Sombra | Brasa | Rocha | Maré | Folha | Raio |
|---|---|---|---|---|---|
| **×1,69** | ×1,31 | ×1,15, e leva 16% menos | ×1,07 | ×1,02 | só com outro alvo |

Na Reunião, uma Sombra faria o time inteiro bater ×1,48. Ligado assim, ela vira obrigatória e a Folha vira erro de nascença. Precisa de uma dose
por elemento antes de entrar.

## 6. O que outros jogos fazem

O controle não some contra o chefão. Vira uma regra menor, a mesma para todos:

- **Diablo 4:** a lentidão, o frio, o congelamento e a provocação enchem uma barra do chefão. Cheia, ele para por um tempo
  ([Game8](https://game8.co/games/Diablo-4/archives/410475)).
- **Guild Wars 2:** cada controle tira um tanto por segundo da barra do chefão, o frio 33 e a lentidão 50
  ([wiki do jogo](https://wiki.guildwars2.com/wiki/Defiance_bar)).

E a área tem o lugar dela: no **Path of Exile**, o chefão sozinho é o alvo da força, e a área se paga nas crias e nos outros alvos, como já é aqui
(`docs/bichinho-talentos-v2-arcano-chefoes.md`).

O que serve daqui: não precisa de barra nova. Se a Pele gelada pesar demais, o desconto já existe, a regra do controle repetido, que as armas já
usam contra chefão (`petreunion.ail`).

## 7. As opções

| | A. Só avisar | **B. Avisar, e ligar as causas 1 e 2 (recomendada)** | C. Ligar tudo |
|---|---|---|---|
| O que muda | o texto (PR #131) | o texto agora. Depois, os talentos valem contra chefão com a regra da Arena | B, mais o efeito do elemento |
| Golpe ÷ Arcano no evento, no 400 | 5,2 | 2,9 | conforme o elemento |
| Tanque na Reunião | igual | leva 37% menos | igual a B |
| Vida dos chefões | igual | Reunião, de ×1,8 a ×2,3. Evento, uns ×1,15. Covil, igual | refazer por elemento |
| Alvos dos chefões a rever | 0 | 9 (4 só de vida) | os 9, e os do efeito (6 na medida de 15/12) |
| O que resta apagado | tudo | os seis do elemento e o Eco do elemento. A Muralha e o Transbordo ligam e não pesam | a Muralha e o Transbordo, que não pesam |

**A escada do reaproveitamento:** B para no degrau 2, ligar. Não cria regra, recurso nem tela: usa contas que a Arena já tem. "Ajustar" (o
degrau 1) não resolve, porque não há número que mude uma regra que não é lida.

**Por que não só avisar:** o aviso é honesto e entra já. Mas deixa 15 dos 48 pontos do Arcano mortos no conteúdo que ele mais joga, e
mantém uma exceção de lugar que o dono já pediu para não criar.

## 8. Os pontos sensíveis (da opção B)

- **A economia:** cada chefão paga uma vez, quando cai. Cair antes não paga mais. O que muda é cair quem hoje escapa. A medir junto.
- **O começo e o meio:** nada até o 120. A partir do 200, o Arcano sobe.
- **O fim:** no covil, menos de um grau na mediana.
- **A defesa e a Arena:** nada muda.
- **Os chefões:** o agente `bichinho-chefoes` refaz a vida e os cinco alvos de jeito.
- **As builds:** com itens iguais, o Arcano se aproxima do Golpe e só passa no Kraken, o anti-golpe. O Tanque ganha função na Reunião.
- **A Reunião é o maior risco.** A trava do dono é "a tensão de não passar". A vida sobe, e o freio (`petreunion.tame`) passa a ver as regras
  novas. Mesmo assim, a noite fica mais presa a ter um Arcano forte na sala.
- **Quem já joga:** ninguém fica mais fraco. Quem gastou pontos nesses talentos passa a receber por eles. A parte das outras builds no prêmio da
  Reunião encolhe.
- **O crítico do poder:** a Sobrecarga e as Luvas do Tremor somam, como na Arena. Contra chefão isso só pesa no covil. Eu manteria a regra igual.
- **A complexidade:** cai. Vinte exceções viram cinco: as três do elemento, o revide do Colar de Lascas e o poder de longe do Cachecol de Musgo.

**O que esta medida não cobre:** o Mamute sem a razão entre as builds; o laço, que também não conta contra chefão (issue #130); a Rainha e a
Hora dos Chefes, que usam a mesma luta e não foram medidas à parte; e o Suporte com um time montado para ele.

## 9. Achados à parte

- **O Foco atrapalha no covil** (×0,85, em 24 de 24 lutas). Cada golpe que adianta o poder o deixa mais fraco, e a carapaça do grau come um pedaço
  de cada poder. As escolhas Arcano (×0,95) e Oráculo (×0,97) têm o mesmo tropeço. No evento as três ajudam. A v2 já chamava o Foco de "a
  armadilha do 400".
- **Os Espinhos só voltam em onda.** Sozinho, o Tanque não devolve nada a cinco dos doze: Dragão, Ave-trovão, Sombra, Grifo e Devorador.
- **A defesa também não lê quatro:** a Fresta, a Muralha, o Atirador e o alvo a mais da Vastidão. Os três primeiros, hoje, só valem na Arena.
- **A régua dos chefões já falha no 400, sem nada ligado:** a terça refeita dura 77% da noite (o alvo é 94%), e a vida do Mamute, do Grifo e do
  Golem passa do desvio de 5% (5,0, 5,3 e 6,5).

## 10. As etapas, se for a B

1. O texto, no PR #131. A lista dele (`petpower.BOSS_MUTE`) e o teste impedem que ela envelheça: ligar um efeito é tirá-lo da lista.
2. As regras do Arcano: Sobrecarga, Fresta, Selo, Poder concentrado e Vastidão. Um commit por regra, com teste.
3. As do Tanque (Pele gelada, Guarda Arcana, Vigor) e as do Golpe (Duplo, Sangria, Atirador).
4. A vida da Reunião e do evento, o freio da Reunião e os cinco alvos de jeito, com o agente `bichinho-chefoes`.
5. A fotografia dos números, o `BALANCE` e a aprovação do dono. Conferir uma semana depois.

As etapas 2 a 4 vão ao ar juntas: sem a 4, a Reunião cai em metade do tempo. A Muralha vai ao agente `bichinho-design`, porque ligar não a conserta.

## 11. O que o dono decide

1. **A, B ou C?** Recomendo a B.
2. **A Muralha:** ganha outro trabalho? Recomendo que sim. Hoje ela não paga os 4 pontos em lugar nenhum que medi.
