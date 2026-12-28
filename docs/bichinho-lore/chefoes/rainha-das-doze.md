# A Rainha das Doze, a mãe dos chefões

O desfecho (22/12/2026, `petQueenStage`): quando ela volta para o fundo do vale, o vinho dela sai do lugar, a cor volta e fica
o ovo, com quem lutou em volta. A relíquia, quando sai, sobe de onde ela sumiu e vai até quem devolveu os doze pedaços.

A lore e a identidade dela, para quem for mexer no desenho, no texto ou na regra. O modelo destes arquivos está em
`docs/bichinho-lore/README.md`. No código: `petlair.summon_queen`, `settle_queen` e `QUEEN_*` (a regra),
`petdefense.queen_spec` e `queen_form` (as fases), `petgear.RELICS` (`escama`, `garra` e `olho`, as relíquias lendárias) e,
na página, `petQueenHtml` e o cartão do chefão (`petEventHtml`).

## O ponto inicial (23/11/2026)

| O quê | O que já existia |
|---|---|
| A ideia do dono | "um boss especial que pra invocar ele precisa consumir todas as relíquias e todas precisam estar lvl 5 (...) um boss late game e inviável de se derrotar se não tiver um time quase todos itens lendários set fechados e lvl considerável" |
| A regra das fases (o dono) | três fases pela vida; nos primeiros 20 minutos de cada uma, imune ao elemento novo; ela ataca sozinha, soltando o poder do elemento da cabeça, e o tanque segura (a primeira versão, o revide em quem mais batia, saiu: "ela não revida quem mais ataca, ela ataca em idle") |
| O nome (o dono) | "Carta Primeira" (a primeira proposta) foi recusado: "ele é tipo uma quimera com partes de vários chefões, precisa ser algo mais" grandioso, a mãe de monstros de várias cabeças. Ficou **Rainha das Doze**, escolhido pelo dono entre três |
| As relíquias | pedaços dos doze chefões (a Geleia da Gosmatriz, o Coração do Dragão, a Presa do Mamute...), uma por chefão, que só caem no covil |

## A identidade

A mãe de todos os chefões do vale. Uma quimera enorme e coroada, com uma cabeça de cada filho no pescoço: o dragão, o
kraken, a ave-trovão, o mamute, o escorpião... Não odeia ninguém. Dorme porque os filhos levaram embora os pedaços dela, e
acorda quando alguém os devolve, todos, e cuidados até o fim. Acordada, ela testa quem a acordou como testaria um filho.

## A lore

Cada chefão do vale nasceu de uma cabeça da Rainha. Quando os doze saíram para tomar um lugar cada um, levaram um pedaço
dela: a geleia, o coração, o tentáculo, a raiz, a pena, o véu, a língua, a presa, o ferrão, a pluma, a boca e o núcleo. Sem
eles, ela dormiu, enrolada no fundo do vale, e ninguém mais a viu.

As relíquias que os bichinhos tiram dos chefões são esses pedaços. Quem junta os doze, cada um com todas as estrelas, e os
devolve, acorda a Rainha. Ela vem até onde o bichinho está, e as relíquias voltam para o corpo dela: foram o preço.

Na luta, uma cabeça de cada vez toma a frente. A cabeça nova chega inteira, presa no jeito do filho dela: faz o momento dele
uma vez atrás da outra, sem respirar, e o elemento dela não fere a Rainha. Força bruta não a cansa. Ela só cansa quando
alguém responde como se responde àquele filho (o tanque que segura o fogo do Dragão, quem vence a Maré na nevasca do Mamute, o
combo que racha a casca do Golem): a mãe testa se o time sabe lidar com cada filho. Cansada, fica exposta, até perder um terço
da vida e outra cabeça assumir. Se ninguém responde, a cabeça acaba cansando sozinha, mas tarde. Ela não se cansa de atacar: a cabeça
da frente luta como o filho dela lutaria, com o golpe, o momento e a casca dele.

Antes dos doze, ela pôs um ovo que não virou chefão: o Primeiro Ovo, que o herói de bronze trouxe para o vale e de onde
nasceram os bichinhos. A casca dele está guardada em cada lugar com defesa, e é ela que os filhos vêm buscar em levas
enquanto a mãe sonha (`itens/primeiro-ovo.md`, 03/12/2026).

Quando cai, às vezes ela deixa uma parte de si: a escama, a garra ou o olho. E sempre deixa um ovo, um filho novo, ainda
sem lugar no vale, que nasce lendário.

Há uma segunda porta (11/12/2026): na terça, se os três filhos da Reunião caem antes de o sonho acabar, a queda do último a
acorda sem relíquia nenhuma. Ela sobe do fundo do vale em um quarto de hora e desce onde os filhos caíram, com as cabeças
deles na frente, na ordem em que caíram. Nessa noite, ninguém a chamou: ela não deixa a escama, a garra nem o olho, mas
choca o ovo que mandou aos que acordaram o vale e deixa um filho novo, lendário, para um deles
(`reuniao-dos-filhos.md`).

## A regra contada pela lore

| A regra | Na lore |
|---|---|
| Pede as doze relíquias de chefão, cada uma com 5 estrelas, e consome todas | os pedaços dela que os filhos levaram; voltam para o corpo |
| Fica três horas no lugar de quem chamou, como o chefão de evento, e quem estiver lá bate junto | ela vem até quem a acordou; acordar a mãe é coisa de time |
| Três fases pela vida, cada uma na forma de um chefão (o ataque, o elemento e a fraqueza dele) | a cabeça de um filho toma a frente |
| A cabeça nova (12/12/2026): presa no momento do filho, um atrás do outro, e imune ao elemento da forma (o combo com ele, e o golpe e o poder de quem é dele) até o time dar a resposta daquele momento; no máximo os 40 minutos da fase (eram 20 até 14/12/2026) | a cabeça nova chega inteira, no jeito do filho; a mãe testa se o time sabe lidar com ele, e a cabeça só cansa com a resposta certa |
| Na luta solta (07/12/2026), luta como o chefão da forma: o papel, o golpe, o momento e a defesa dele; quem cai fica 10 s fora. No cerco, até então, soltava o poder do elemento da cabeça a cada 6 s (cheio em quem provoca) | a cabeça da frente luta como o filho dela |
| A vida pede dois bichinhos com tudo lendário, o conjunto fechado e o item no teto, de elementos diferentes | a mãe de todos: um elemento só não passa |
| 10% (quem chamou) e 5% (quem ajudou) de uma das três relíquias lendárias, com os fragmentos dela | a escama (tanque), a garra (golpe) e o olho (arcano): partes dela |
| O ovo lendário garantido | um filho novo, que ainda não escolheu lugar |
| Na Reunião (a fase 2, 11/12/2026): desce 15 min depois da queda do último filho, com as cabeças dos três filhos da noite na ordem da queda e cada uma sem fúria | a queda do último a acorda; ela vem buscar os filhos que perderam, como mãe, não com raiva |
| A oferenda (12/12/2026, o dono: "ela vem só com oferenda, se não perde o especial dela"): ela só desce se alguém ofereceu as doze relíquias naquela Reunião; as doze vão com ela se ela cair. Desde 14/12/2026 ela não se chama avulsa (`petreunion.offer`) | a mãe não atende a um chamado: ela acorda quando os doze pedaços voltam para ela, devolvidos na noite em que os filhos se reúnem. Sem os pedaços, o sono dela segue fundo, e a terça é só dos três filhos |

## De onde sai cada parte do desenho (para o `bichinho-arte`)

O desenho é a pintura de 26/12/2026, montada na hora em camadas (`petChiefs.queen`, `docs/cenas/chefes/rainha/`). Espera o aval do
dono no PR.

| Da identidade | No desenho |
|---|---|
| a mãe coroada, maior que qualquer chefão | a serpente em pé no meio da própria enroscada, com a roda das doze pontas atrás e três pescoços em volta. Com tudo, uns 118 por 102 unidades: a maior coisa do jogo |
| enrolada no fundo do vale, dormindo | o corpo enrolado: ela acordou, mas não saiu do lugar onde dormia. Ela mesma balança devagar, como uma naja |
| a mãe de todos, de nenhum elemento | o vinho-escuro com a luz coral, que não é a cor de nenhum elemento nem de nenhum filho |
| os doze pedaços que voltam | uma joia de cada filho em cada ponta da roda. A do filho da vez fica acesa |
| uma cabeça de cada filho | em cada fase, a cabeça do chefão da forma na frente, grande, com as cores e os traços dele (o chifre do Dragão, o olho do Kraken, a copa do Ent...). As outras duas do chamado ficam atrás |
| os filhos nasceram dela | a pele do filho desce da cabeça pelo pescoço e se desfaz em manchas até virar a escama dela. Nenhuma cabeça parece encaixada, e não há gola nem aro de ouro |
| ela não precisa de braços | sem braços (o dono, 26/12/2026: "não fica melhor sem eles? Ela já tem monte de cabeça"). Quem ataca é a cabeça da frente |
| a cabeça que se cansa | a que já lutou pende atrás, de olho fechado. A que espera fica em pé |
| ela testa como testaria um filho | o terceiro olho, na coroa pequena, fechado na calma, aberto em ouro quando furiosa e a meio quando ferida |
| a cabeça nova, imune | a bolha na cor do elemento em volta da cabeça da frente enquanto ela está presa (até a resposta, no máximo os 40 minutos). O golpe desse elemento bate na bolha |
| ela cansa com a resposta certa | a cabeça da frente afunda na enroscada, e o corpo se deita, de olho fechado |
| ela luta com o golpe do filho | sai da boca da cabeça da frente, ou da garra da cauda com quem pisa ou ferroa |
| as relíquias voltam para o corpo dela, e ela sobe do fundo do vale | no mapa, o chão do lugar afunda no vinho dela e racha com a luz coral, e as doze joias dos filhos giram em volta; na cena, o lugar inteiro escurece no vinho, com as brasas coral subindo do chão (14/12/2026). Na Reunião, desde a oferenda, uma coluna coral sobe do lugar até uma nuvem vinho no céu, as joias sobem por ela, a silhueta dela aparece no pino ao lado dos três e o lugar escurece; na descida, a roda fecha |
| ela volta para o fundo do vale | ela não morre: o chão se abre numa cova de terra revirada e ela desce, com a roda por último |
| sempre deixa um ovo | o ninho: a pele que ela largou, enrolada, e o ovo de nácar no meio |
| a escama, a garra e o olho | no corpo dela: o peito de nácar, a garra na ponta da cauda (que desce no chão com os filhos que pisam ou ferroam) e o terceiro olho da coroa; e os ícones das três relíquias lendárias |
| o prêmio que a mãe guarda | o baú de escama vinho, com quinas de nácar e as doze joias na tampa |

As cabeças são doze, uma por filho. A da Gosmatriz aparece quando ela é um dos três da Reunião: a gelatina escorre pela escama, com as
duas bolsas de crias na nuca. Ela não tem elemento, e por isso fica sem a bolha.

## As âncoras (o que não pode mudar sem o dono)

- O nome, Rainha das Doze, e o papel: a mãe dos doze chefões.
- O preço: as doze relíquias com todas as estrelas, consumidas inteiras, agora como a oferenda da Reunião (só se ela cair).
- Ela é rara: vem só na Reunião e só com a oferenda (o dono, 12/12 e 14/12/2026).
- As três fases pela vida, a cabeça da frente que luta como o filho dela e a cabeça nova, presa no momento do filho e imune
  ao elemento dela até a resposta, no máximo 40 minutos (a imunidade de 20 minutos de antes virou o teto, 12/12/2026, e o teto subiu para 40, 14/12/2026, o dono).
- É um teste de time no fim do jogo: inviável sozinho e sem itens lendários.
- O prêmio único: as relíquias lendárias que só caem dela e o ovo lendário garantido.
- Na Reunião, as cabeças são sempre os filhos daquela noite, na ordem em que caíram.
- No desenho: a serpente vinho de luz coral, enrolada, com o peito de nácar, o terceiro olho e as doze joias. Sem braços e sem aro de
  ouro no pescoço, com a pele de cada filho descendo da cabeça até a escama dela (o dono, 26/12/2026).

## O que mudou

- **23/11/2026:** a Rainha nasce (as doze relíquias, as três fases e a imunidade de 20 minutos).
- **07/12/2026:** a luta dela vira a luta solta: ela luta como o chefão da forma.
- **11/12/2026:** a segunda porta: a Rainha da Reunião, com os filhos da noite como cabeças, sem fúria.
- **12/12/2026:** a cabeça nova (aprovada pelo dono em 11/12): presa no momento do filho, um atrás do outro e imune ao
  elemento dela, até o time dar a resposta daquele momento; os 20 minutos viram o teto. Para isso os doze momentos acabam
  pela resposta em todo lugar (eram quatro), e a Gosmatriz, a Sombra e o Sapo-rei, presos, fazem o momento deles por cima do
  golpe da lore.
- **26/12/2026:** o desenho novo, pintado (o dono: "principalmente a rainha ela não tem nem perto do nível de qualidade que precisamos
  ela é a peça central do jogo"). Quem ela é não mudou. Saíram os dois braços de garra e os aros de ouro. As doze pontas foram da
  coroa para a roda atrás dela, a garra foi para a ponta da cauda, e o pescoço passou a virar a cabeça aos poucos. A referência da
  passagem, dada pelo dono, foi a Tiamat: só a ideia.
