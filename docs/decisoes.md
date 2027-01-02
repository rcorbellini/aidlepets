# Decisões

O que foi decidido, por quem e por quê. O código mostra o "como"; este arquivo guarda o que não dá para tirar
dele. Antes de mudar alguma destas regras, confirme com o dono.

## O aidlepets sem as cartas (22/12/2026, pedido do dono)

- **O que o dono pediu:** "garanta que o código saia do cardline pra evitar que os agente trabalhem sobre um fantasma". O
  aidlepets nasceu de uma cópia inteira do Cardline; depois da virada, a parte de cartas saiu daqui (o reconhecimento, as
  pipelines, o vídeo, a coleção, as listas, as negociações, os preços, as redes, o feed e os rankings), e o bichinho saiu
  do Cardline (o PR #51 de lá). As decisões dessas partes ficam no `docs/decisoes.md` do Cardline.
- **O que ficou das cartas:** as tabelas `runs`, `collection` e `cards` que vieram na cópia do banco. O gacha e a reserva
  leem delas (as cores das cartas dão a natureza do bichinho), e nada aqui as escreve. Um bichinho novo nasce de uma
  abertura que já está no banco; o bônus das pipelines do Cardline está desligado (decisão do dono, 22/12/2026: "não tem
  problema nesse momento o cardline não interagir mais com o aidlepets e perdermos os bônus que vem de lá").
- **As últimas sobras** (22/12/2026, o dono: "pode tirar as sobras do cardline"): saíram a pasta `bench/`, as dependências e os
  extras de vídeo, narração, foil e OCR, as preferências de cartas do `cardline.toml` e as regras de deck e de narração do
  `games.py`; o `youtube.py` virou `google.py`, só com o login.
- **O pacote ainda se chama `cardline`**, e o cookie da sessão `cardline_sessao`: trocar o nome mexe em todo import e
  derruba as sessões abertas, então fica para um corte próprio.

## Privacidade e contas

- **A política de privacidade fica em `/privacidade`.** O Google (tela de consentimento) pede o endereço dela.
  - O responsável é Rafael Corbellini, e o contato público é contato@aidlepets.com.
  - O aidlepets não mostra anúncios, não usa cookies de rastreamento e não guarda IP no log do servidor.
- **Nenhum e-mail aparece em página, perfil ou commit.** O endereço do perfil sai do primeiro nome.
- **Perfil** (28/12/2026, pedido do dono). Todos os perfis em `aidlepets.com/@nome` são públicos, inclusive os antigos
  e os de visitantes. A opção de fechar o perfil protegia valores de cartas no Cardline. Aqui, o link mostra o nome,
  a foto e o bichinho. O diário e o controle da conta continuam restritos. “Aparecer na entrada” continua opcional.
- **Quem entrou fica no próprio endereço** (pedido do dono, 12/10/2026). A raiz leva para `/@nome#…`; sem entrar, é a
  página de entrada.
- **Excluir a conta:** no menu da foto, confirmando com o `@nome`, e acontece na hora. A conta do administrador não sai
  por ali, e o pedido por e-mail continua valendo para quem não consegue entrar. Cada site guarda a conta dele: excluir no
  aidlepets não apaga no Cardline.
- **As preferências da página** (o tema) ficam no navegador.

## O bichinho (10/11/2026, pedido do dono, em três rodadas; a terceira em 11/11/2026)

O pedido: "um Tamagotchi multiplayer estilo 8bit, com uma pegada monster rancher e interações com as pipeline colocando
um pouco de rede neural", com o link do pestinha. O que foi decidido sem perguntar, e o porquê:

- **Nome e lugar:** "Bichinho", uma aba do Início, e "Rancho" para o lugar dos bichinhos dos outros. Nenhum nome de
  marca na página (Tamagotchi e Monster Rancher são marcas registradas) e nenhum bicho que imite personagem: os desenhos
  saem de um gerador próprio (`petart.py`).
- **Nasce de uma pipeline** (o "disco" do Monster Rancher): as cores das cartas dão o elemento e as forças, e a mesma
  pipeline dá sempre o mesmo bichinho. Só abertura e cadastro chocam (são as que põem cartas na coleção); os selados
  também alimentam. Sem pipeline, existe o ovo do rancho, para ninguém ficar de fora.
- **Um bichinho ativo por conta.** O que morre ou se aposenta vai para o salão e o próximo herda um décimo das forças.
- **Ele morre** (decisão do dono, na segunda rodada: "eles podem e devem sim morrer"; a primeira versão hibernava).
  De fome ou de tristeza, quando a saúde chega a zero (cinco dias com a comida no zero), e de velhice (de 45 a 80
  dias, pela semente; a iguaria dá mais um dia). Para a morte não ser uma surpresa, o sino e o push avisam antes: a
  fome, a doença e a velhice, uma vez por episódio.
- **O tempo anda quando alguém olha** (`pet._open`), e a agenda do servidor passa a cada 10 minutos só para os avisos
  e para enterrar quem morreu (`pet.sweep`). A pipeline não sabe do bichinho (ele lê a tabela `runs` quando o dono
  abre a tela).
- **A rede neural decide de verdade:** obedecer ou teimar no treino, o golpe na luta e o que ele faz na tela saem de
  quem disparou mais numa rede de 354 neurônios (`petbrain.py`), e o elogio, a bronca, a nota do mini jogo e o costume de cada cuidado mudam as ligações. É pequena de
  propósito: roda em milésimos de segundo no servidor, sem placa de vídeo.
- **Implementação própria.** O pestinha é GPL-3.0 e o cardline é Apache-2.0: lemos só a documentação dele e nenhum
  código foi copiado. O crédito está no README e no `petbrain.py`.
- **A luta acontece na hora, sem o outro dono.** São 5 desafios por dia e até 3 contra o mesmo bichinho (era um até
  16/11/2026; o dono: "deixa 3 por dia"). Quem desafia gasta energia e arrisca a alegria; quem é desafiado nunca perde
  nada (só pode ganhar o troféu). Assim ninguém é prejudicado por uma luta que não pediu.
- **Quem vê:** quem pode ver o perfil vê o bichinho, o lugar onde ele está, as forças e o jeito; o diário, a comida e
  as moedas são só do dono. A reprise de uma luta, só as duas contas dela.
- **Sem dinheiro e sem plano:** as moedas são de brinquedo (vêm das pipelines, dos treinos, das lutas e do carinho nos
  bichinhos dos outros; compram comida) e não se compram nem valem nada fora dali. Nenhuma vantagem é paga, e o
  bichinho não mexe na coleção nem nos preços.

A segunda rodada (o dono testou a primeira no ar e pediu mais jogo). O que foi decidido sem perguntar:

- **Raramente dois iguais:** a semente decide o corpo, as orelhas, a cauda, a estampa e as cores, e também o que não se
  vê: o talento em cada força (de 0,6 a 1,6), o temperamento, os gostos e quanto ele vive. Dois ovos da mesma pipeline
  continuam iguais (é a graça do "disco"), mas a criação os separa: o elemento, as formas e a rede mudam com o cuidado.
- **A natureza não muda** (16/11/2026, pedido do dono: "o elemento de nascimento poder ser totalmente ignorado faz
  perder a identidade do nascimento"). Antes o elemento era a maior afinidade e trocava; agora o de nascimento fica
  (o poder, a força puxada, a roda, as formas raras), e a afinidade (as cartas das pipelines, a comida, o rancho) decide
  só o segundo elemento, com folga para não ficar trocando a cada biscoito. O nascido sem elemento desperta uma vez.
  Os vivos que tinham mudado voltaram ao de nascimento (`pet.restore_natures`), com a afinidade guardada. Para o segundo
  elemento pesar de verdade, o arcano ganhou o **tempero**: na defesa, o poder leva metade do efeito do poder do segundo
  (`petpower.spiced`, `SPICE`). Na arena ficou de fora: na balança, com 50% o golpe passava de vencer o arcano (43%
  para 34%) e o tanque caía de 38% para 16%; até 15% a Maldição já tirava 16 pontos do tanque. Seis elementos numa roda: cada um é forte contra os dois seguintes e fraco contra os dois
  anteriores, puxa uma força, segura outra e muda o que ele sente.
- **O lugar não dá afinidade** (16/11/2026). Dava 1 a cada 2 h, sem teto, e quem joga junto fica no mesmo lugar (a
  defesa, a ajuda): todo mundo acabava com o mesmo elemento, sem ter escolhido. O lugar segue dando a comida de lá.
- **As formas** contam como ele foi criado: jovem, a força mais treinada; adulto, a criação (mimado, disciplinado,
  arisco ou sereno); veterano, a segunda força. São 6 × 4 × 5 combinações em cima da aparência da semente.
- **O treino é um mini jogo por força**, e a nota decide o ganho e o que a rede aprende. Fica mais fácil com a prática.
  A nota vem do navegador e o servidor acredita nela: quem trapaceia só engana o próprio bichinho, porque as moedas e as
  forças não valem nada fora do jogo. O servidor limita o que importa: a energia, uma nota por treino, dez minutos.
- **"Sozinho"** treina sem o jogo, para quem não pode ou não quer jogar. A nota sai do foco dele e não passa de 0,85:
  jogar bem rende mais, mas ninguém fica sem treinar.
- **Vários tipos de cada cuidado**, e o mesmo tipo não serve para todos: o gosto vem do temperamento e do elemento, e
  cada tipo molda ligações diferentes da rede. A bronca tem força: a leve não chega no cabeça-dura e a forte machuca o
  sensível.
- **Os lugares:** o rancho é a casa (só ele, sara mais rápido) e os outros são de todos: lá aparecem os bichinhos das
  contas que a pessoa já pode ver (a mesma regra do perfil), até seis. Não existe lugar com desconhecidos.
- **O visual** partiu da foto que o dono mandou (um mundo de pixels visto de cima, com relógio, moedas e botões
  redondos). Veio a ideia; os bichos, o chão e os ícones são desenhados aqui.
- **Os que já existiam** continuam: o estado antigo ganha o que falta ao ser aberto (`pet._upgrade`). O tempo parado
  não é cobrado: ele recomeça alimentado e com pelo menos mais um mês de vida.
- **Ficou de fora:** os cards do bichinho no feed (nasceu, cresceu, venceu, morreu), o ranking de troféus, a troca de
  presentes, o cruzamento de dois bichinhos, a luta jogada pelo dono e o som.
- **Em aberto:** os números de equilíbrio (quanto o treino rende, o tempo das barras, quanto ele vive, os preços da
  loja, a dificuldade dos mini jogos) foram escolhidos sem uso real; se o bichinho deve aparecer no feed; se os avisos
  de fome e de doença pelo push incomodam (hoje avisam, como os outros avisos).

A terceira rodada (o dono achou tudo visualmente igual e pediu brilhantes, comidas raras, equipamento e uma defesa dos
lugares com níveis sem fim). O que foi decidido sem perguntar:

- **O visual de 16 bits** ("se ficar melhor"): ficou melhor, então foi. O bichinho passou de 16×16 com cinco cores para
  24×24 com vinte, e o corpo virou uma de nove famílias, sorteada no nascimento com o peso do elemento (o elemento muda
  depois; o corpo, não, para ele não virar outro bicho). O cenário e as animações foram redesenhados na mesma luz.
- **O brilhante** sai em um de cada quarenta ovos, um de cada vinte quando a pipeline teve carta rara. Vem da semente,
  como o resto: a mesma pipeline dá sempre a mesma resposta, e o ovo não mostra (a surpresa é no nascimento). É só a
  cor e as faíscas, sem vantagem no jogo, como nos jogos de onde a ideia vem: ser raro já é o valor.
- **As comidas raras** não se vendem; vêm da sorte. Uma por elemento (rara: muita afinidade e uma força), o bolo
  (épica: alegria cheia e experiência) e o néctar (lendária: saúde cheia, três dias de vida e um pouco de tudo). A
  pipeline tem 20% de chance de trazer a rara da cor que mais apareceu e, com carta rara, 10% o bolo e 2% o néctar;
  cada achado de um lugar tem 12% de ser a rara de lá. A sorte de cada pipeline é fixa (reprocessar não sorteia de
  novo). A iguaria continua na loja, como antes.
- **O equipamento** é um item por vez ("cada monstro poder ter um tipo de equipamento"), com seis tipos que pegam cada
  um uma força e um lugar no corpo, três desenhos por tipo e cinco raridades: são as "N versões". O material diz a
  raridade sem precisar ler (couro, bronze, prata, cristal, ouro), e metade dos itens tem uma pedra de elemento, que
  rende mais no bichinho do mesmo elemento. O baú é da conta e fica quando ele morre: assim a morte dói, mas o progresso
  de longo prazo não some. O primeiro item vem de presente, para a pessoa ver como funciona. O equipamento conta na
  luta, mas só até o teto das forças (999): o desafio continua sendo de bichinho contra bichinho.
- **A defesa é a dos lugares que já existiam** (menos o rancho, que é a casa): cada lugar tem o seu nível por conta, e
  os monstrinhos de lá são mais do elemento do lugar, então escolher o lugar é estratégia (o de Maré vai bem no
  Vulcão). O bichinho estar no lugar é o "colocar para defender": não há botão a mais.
- **Níveis sem fim, no ritmo de um jogo idle:** a vida dos monstrinhos cresce 7,5% por nível e o poder do equipamento
  7% por nível. O item achado no muro empurra o muro, mas cada vez menos: lá pelo nível 150 o comum já não basta, e do
  400 em diante só o lendário, a forja, as forças altas e os amigos levam adiante. As levas novas (tipos e jeitos) vão
  chegando até o 300, para o jogo mudar com o tempo. A rodada leva 100 segundos (36 níveis por hora, no máximo) e anda
  até 12 horas sem ninguém: voltar duas vezes por dia rende tudo.
- **O resultado é do servidor.** A simulação é determinística, e a página só reprisa a rodada que o servidor simulou: a
  cena nunca mostra um resultado diferente do que conta. Ao contrário do mini jogo, aqui não há nota do navegador.
- **Os amigos ajudam por estar lá:** os bichinhos acordados das contas que o dono pode ver (a regra de sempre), no
  mesmo lugar, até três, primeiro os de quem ele segue. Ajudar não custa nada ao ajudante e rende uma moeda por nível,
  creditada quando o dono dele olhar (a defesa de um nunca grava no bichinho do outro). Como dois amigos no mesmo lugar
  se ajudam ao mesmo tempo, combinar de ir junto vale a pena.
- **Dormindo**, ele não defende; sozinho e dormindo, a defesa espera (não rende nem perde). Doente ou com fome, bate
  mais fraco. A defesa não gasta energia nem machuca: o que cobra é o cuidado de sempre.
- **A personalidade age sozinha** (pedido do dono: "principalmente quando ele for chegando em idade adolescente ou
  adulto"): a vontade cresce com a fase (0 no filhote, metade no jovem, toda no adulto, um pouco menos no veterano). A
  decisão é hora a hora, com a sorte da semente e da hora (refazer a conta dá o mesmo), até um dia de horas por leitura.
  O que ele faz sozinho é o que cada traço sugere e sempre tem um lado bom e um ruim: o curioso que sai do lugar para a
  defesa de lá (e o sino avisa, porque a pessoa vai querer saber), o guloso come a comida rara, o teimoso treina a força
  do talento dele em vez da pedida (rende, mas não é o que você queria). Não há luta por conta própria: ela cansa e
  machuca, e mandaria avisos para os outros sem ninguém pedir.
- **O gacha** (pedido do dono): a pipeline de abertura ou de cadastro é a entrada, e quem escolhe as cartas é o cardline
  (o dono corrigiu a primeira versão, em que a pessoa escolhia): as mais marcantes que ainda não viraram monstrinho, a
  mais rara primeiro e as seguintes de outra cor, para o monstrinho juntar elementos. São uma até cinco cartas, duas num
  booster, três a partir de trinta. A espécie sai só dos ids das cartas escolhidas: as mesmas cartas dão o mesmo
  monstrinho em qualquer conta. A
  raridade e o brilho são o sorteio de verdade (do servidor, não da semente), e as cartas que ficaram de fora dão a
  sorte: com nenhuma de fora sai comum, e a chance de lendário passa de 1% só numa pipeline de umas cem cartas. A
  pipeline vale um monstrinho só (senão uma pipeline grande daria cem sorteios), e a carta escolhida fica travada na
  conta (pedido do dono): o cardline pula a repetida em outra pipeline, e ela só serve de sorte. Os bichinhos de antes ficam comuns
  e as pipelines de que nasceram contam como usadas, sem travar carta nenhuma.
- **A raridade cresce com ele** (16/11/2026, pedido do dono: "o épico só é diferencial de nascimento, e ao longo de
  um dia isso não tem mais relevância"). Antes eram só as forças do começo (×1,6 no épico, uns 20 pontos) e +0,2 de
  talento, que somem diante do +1 por nível igual para todos. Agora cada nível dá +1 no comum, +1,25 no incomum, +1,5 no
  raro, +2 no épico e +2,5 no lendário, e o talento a mais dobrou (0,1 a 0,6): a distância cresce a cada nível. Os de
  antes receberam a diferença dos níveis já passados. O brilho continua só aparência (a raridade é a força; o brilho é
  a sorte de colecionar).
- **A reserva** existe porque o gacha é colecionar: os novos vão para lá enquanto um vive no rancho. Lá o tempo não passa
  (como o congelador do Monster Rancher), para colecionar não virar obrigação de cuidar de doze. Só o do rancho come,
  treina, defende e envelhece. Soltar dá moedas pela raridade.
- **Em aberto:** os números da defesa (a vida dos monstrinhos, o que cada força vale, as recompensas, as 12 horas)
  foram calibrados com bichinhos de teste; o ranking dos recordes entre os amigos ficou de fora.
- **O pique** (11/11/2026, o dono: "energia tá se indo muito rápido, algum item pra recuperar energia cai bem"): a conta
  da energia não mudou (16 horas acordado, ou 6 dormindo, para encher; o treino gasta 18). Entrou o item que o dono
  pediu. O **guaraná** é da loja (10 moedas) e dá +35 na hora, de barriga cheia também; um atrás do outro rende menos
  (o pique volta em umas três horas), para as moedas não virarem treino sem fim. O **açaí** é raro: enche a energia e
  não enjoa. A personalidade pesa: o dorminhoco crescido aproveita menos o pique, e o do Raio, que já descansa depressa,
  mais. O guloso que come sozinho deixa os dois na sacola, porque são do dono. Eles também chegam pelos pilares: toda
  pipeline que termina dá um guaraná (abrir booster dá pique), e a defesa dá guaraná em 8% dos níveis novos e açaí em
  35% dos chefões (o idle alimenta o treino). Quem fica sem energia lê no recado o que fazer: descansar ou o guaraná.
- **Cada um com a sua cara** (11/11/2026, o dono escolheu "tudo de aparência" da lista de sugestões). Como as mesmas
  cartas dão a mesma espécie em qualquer conta, o que distingue dois iguais vem do que é de cada um:
  - **o jeito** (a orelha caída, a mancha num olho, o dente torto, os olhos de duas cores) é sorteado no nascimento,
    pelo servidor, como a raridade; ele não sai da semente, senão as mesmas cartas dariam o mesmo jeito. Os bichinhos
    de antes ganham o deles uma vez, do id e da semente (fica sempre o mesmo);
  - **a raridade** ganha uma coisa a mais por estrela, na cor dela (a da revelação): ler a cor de longe vale mais que
    um detalhe na cor do bichinho, que some quando o enfeite é parecido com o corpo. O lendário muda só a cor dos
    olhos no desenho; a auréola é da cena;
  - **a cor da carta de origem** é o tom mais forte da ilustração (o alto da carta, sem a moldura), calculado uma vez e
    guardado. Vai para o enfeite, menos quando ele já mostra o segundo elemento: aí vai para a barriga. Os de antes do
    gacha usam a carta mais marcante da pipeline de que nasceram que tenha imagem (a promo
    sem imagem baixada passa a vez para a seguinte);
  - **a história:** uma cicatriz com 3, 8 e 15 lutas perdidas; a barriga com a média da comida acima de 75 e o
    magrinho abaixo de 35 (a média de uns dois dias, do jovem em diante); a medalha de bronze, prata e ouro nos níveis
    25, 75 e 150 da defesa, contados dele (os de antes começaram com o recorde da conta);
  - **o ritmo** sai um pouco do jeito e o resto da personalidade, como os hábitos.
  Nada disso mexe nas forças: é só o desenho, como o brilho.
- **Os poderes e os combos** (11/11/2026, o dono: "eles deveriam ter poderes com animações de acordo com seus elementos
  e eles deveriam se combar com outros bichos soltando poderes juntos/próximo no mesmo lugar"):
  - **o poder é o golpe especial de antes, com o efeito do elemento**: nada de botão novo nem de energia a mais. Ele
    sai na defesa de tantos em tantos golpes (a inteligência encurta a espera), como já saía, e na luta o golpe
    especial ganha o nome e o desenho. Os efeitos foram escolhidos para cada elemento ter um papel (o fogo é dano no
    tempo, a água e o cipó seguram, o raio alcança mais gente, a sombra prepara, a rocha quebra a defesa);
  - **o elemento pesa no efeito** como pesa no dano: o Cipó da Folha contra a Brasa prende menos. Sem isso, o efeito
    apagava a desvantagem do elemento (um teste de equilíbrio pegou);
  - **o combo acontece sozinho, por estar junto**: quando um solta o poder, quem do time está com o poder pela metade e
    alcança o mesmo ponto solta junto ("se chamam"). Assim os amigos no mesmo lugar combinam sem ninguém precisar
    acertar a hora. O combo soma a força de quem soltou e tem o efeito do par; a conta é de cada bichinho (a defesa de
    um nunca grava no do outro), e o primeiro de cada tipo vai para o diário, com quem ele fez;
  - **o equilíbrio** quase não mudou sozinho (o muro de um bichinho de força 300 passou do nível 39 para o 44); com um
    amigo junto, os combos empurram um pouco mais (de 48 para 55). Os números são de teste, como os outros da defesa;
  - **a regra mudou, a falha guardada não vale**: a assinatura do time ganhou o "poderes;" na frente, então quem
    segurava um muro simula de novo e pode passar.
- **O equilíbrio, primeira volta** (11/11/2026, o dono: "alegria e saúde tão quase sempre cheio, o gold tá sobrando e
  muito, as coisas estão baratas"). Os números de antes eram de teste; no uso, dois bichinhos nascidos no mesmo dia já
  tinham umas 400 moedas, e o do dono chegou a veterano em um dia. O que mudou:
  - **as barras:** a alegria acaba em um dia e meio (eram três); a tristeza adoece abaixo de 20 (antes, só no zero);
    sarar pede comida e alegria acima de 40 (eram 30 e 20) e leva quatro dias (eram dois); o lugar do elemento que
    vence o dele desgasta a saúde (acaba em oito dias, e lá ele não sara), e o do elemento dele sara mais depressa,
    como a casa. O mesmo carinho ou a mesma brincadeira em seguida enjoa por duas horas (era um quarto de hora). Assim
    a alegria pede variedade e a saúde pede escolher bem o lugar, que é a cara de cada um;
  - **as moedas que entram:** o nível novo da defesa dá 1 + nível ÷ 10 (era 2 + nível ÷ 5); segurar o muro rende a cada
    30 rodadas (eram 10) e menos; a ajuda aos amigos tem teto de 10 moedas por dia em cada lugar de cada um; a
    pipeline dá 4 + cartas ÷ 8 (até 8) + 8 com carta rara (eram 5 + cartas ÷ 6 até 10 + 10); o treino completo, 1 a
    4 (eram 2 a 6); a luta, 5 ao vencer e 1 ao perder (eram 8 e 2), e 2 a quem foi desafiado e venceu (eram 3). A
    defesa também larga menos comida e guaraná;
  - **o que sai:** a loja ficou umas três vezes mais cara (biscoito 15, comida de elemento 20, guaraná 35, remédio 45,
    iguaria 150) e a forja duas vezes e meia. As moedas que já existiam ficam: elas valem menos, do mesmo jeito.
  Quem joga todo dia continua comprando, mas escolhendo. É a primeira volta: o dono mede jogando.
- **Os níveis** (11/11/2026, o dono pediu a barra de experiência e não entendia como ela subia). A experiência passou a
  contar em níveis (a do nível n é 1,8 · n^1,75: cada nível pede um pouco mais) e as fases chegam nos níveis 5, 15 e
  35, umas sete vezes mais longe que antes: o do dono tinha virado veterano em um dia, e a vida vai de 45 a 80. Para
  compensar, cada coisa dá mais experiência (o treino completo 6, era 3; a pipeline 8, era 3; a defesa 1 por nível
  novo, era 1 a cada dois) e cada nível dá +1 em todas as forças, para subir de nível valer alguma coisa já. A
  experiência de quem existia foi convertida uma vez, trecho a trecho, sem mudar a fase de ninguém (`_rescale`), e o
  nível de agora não paga atrasado.
- **O golpe do elemento e o poder grande** (11/11/2026, o dono: "achei singelo os poderes, até os ataque básico deles
  precisam ser elemental e com efeito e os poderes é algo mais grandioso"). Cada acerto do golpe de todo dia deixa um
  efeito pequeno do elemento (`petpower.BASIC`: chamusca, molha, enrosca 1 em 5, faísca no vizinho, marca, lasca), e
  o poder cresceu: alcança 9 em vez de 6, bate 40% mais forte e o efeito dura 30% a mais; o combo alcança 14 e soma 60%
  (era 50%). O desenho cresceu junto, com a carga antes, o tremor e o clarão. O muro subiu pouco (um bichinho de força
  300 sozinho foi de uns 44 para uns 46; com um amigo, para uns 57) e, com as moedas por nível menores, a economia não
  dispara. A assinatura do time virou "poderes2;", e quem segurava um muro simula de novo.
- **Os talentos** (12/11/2026, o dono aprovou as sete ideias da rodada anterior). A cada cinco níveis, três para
  escolher: o do elemento dele (se ainda não tem) e dois dos outros, sorteados pela semente e pelo nível. A
  personalidade decide quem escolhe: o teimoso (ou o arisco), crescido, escolhe sozinho pelo traço mais forte e o
  diário e o sino contam; com os outros, quem escolhe é o dono, e a escolha espera o tempo que for. Quem já existia
  ganhou as ofertas dos níveis que já tinha passado (o do dono, nível 36, tem sete para escolher). Os talentos mexem
  só na defesa (o alcance, o ritmo, o crítico, o poder, o efeito do elemento), não na luta entre bichinhos.
- **As formas raras** (12/11/2026): doze, duas por elemento, cada uma de uma forma do treino e de um jeito da
  criação, para a combinação depender do que a pessoa fez (o treino e o cuidado) e não só da sorte. Despertam do
  adulto em diante, uma vez, e ficam mesmo se o elemento mudar depois. Dão +10 em todas as forças, para valer a pena
  procurar. O álbum é da conta (de todos os bichinhos dela, também os do salão) e esconde a combinação até ela
  aparecer: a dica é só o elemento.
- **O visual comprado** (12/11/2026): o gasto que faltava para as moedas, e mais um jeito de cada um ficar diferente.
  Ele é da conta (`pet_looks`), como o baú, para a compra não morrer com o bichinho; o que cada um usa fica no estado
  dele. Os preços (120 a 500) ficam acima da comida, para ser um objetivo. Alguns não se vendem: vêm das expedições e
  dos chefões. A tinta muda só o corpo: o enfeite (o elemento, a carta) e a barriga continuam dele, para a tinta não
  apagar o resto da cara de cada um.
- **Os laços** (12/11/2026): o parceiro nasce do que já acontece (o combo na defesa), sem botão: 3, 12 e 40 combos
  juntos fazem os três níveis, e cada nível deixa o combo dos dois 15% mais forte, o que dá motivo para voltar ao
  mesmo lugar com os mesmos amigos. A conta é de cada bichinho (a defesa de um nunca grava no do outro). O rival nasce
  da luta perdida e só tem efeito de cena (a provocação) e de diário (a revanche): rivalidade com efeito de jogo
  viraria briga entre contas. Os laços aparecem só para o dono, porque têm o nome de bichinhos de contas que podem ser
  privadas.
- **As expedições** (12/11/2026): três, de 2, 4 e 8 horas, para caber num intervalo, numa tarde e numa noite. Elas
  gastam energia na saída, param a defesa de onde ele estava (ele não está lá) e não deixam cuidar nem treinar até a
  volta: é a troca do jogo idle (ficar sem ele por umas horas em troca do que ele traz). A sorte é sorteada na saída,
  então abrir a página de novo não muda o que ele traz. A personalidade decide a viagem (o tempo, o que acha, o que
  acontece no caminho), e a varredura do servidor traz ele de volta e avisa mesmo sem ninguém abrir. O visual das
  expedições (o chapéu de explorador e o rastro de pegadas) não se vende.
- **O clima** (12/11/2026): o tempo é do lugar e do trecho de três horas, sorteado da semente dos dois: todo mundo vê o
  mesmo, e ele dura o bastante para valer a pena mudar o bichinho de lugar. Cada lugar tem o clima que combina com ele
  (neve e tempestade no Pico, calor no Vulcão, névoa na Gruta). O efeito é moderado (a alegria cai 40% menos ou mais, o
  descanso rende 20% mais ou 15% menos, a defesa bate 15% mais ou 10% menos), para pesar na escolha do lugar sem virar
  obrigação.
- **Os chefões de evento** (12/11/2026): o horário é fixo e igual para todo mundo (a cada seis horas, uma hora depois,
  por três horas), para os amigos combinarem de ir juntos, e o lugar é sorteado. A vida é uma só para todos (25 mil),
  e só o estouro dos combos conta: é o desafio que pede companhia de verdade. Como a defesa de cada um anda quando o
  dono olha (ou na varredura), a batida de uma rodada vale pela hora em que ela aconteceu, e quem bateu antes de ele
  cair recebe mesmo que a conta chegue depois. O prêmio é pago na leitura do dono (como a ajuda na defesa): a moeda pela
  parte do dano (60 a 300), a experiência, o bolo, o néctar para quem fez 30% ou mais e um dos dois visuais do chefão.
  Em 16/11/2026 o dono pediu duas mudanças: enquanto o chefão está no lugar, as levas param (o nível não anda e não há
  muro: a rodada inteira é contra ele, que fica parado no meio e todos alcançam), e quem está sozinho também machuca, com
  redutor. O golpe e o poder chegam com 15% (`SOLO_K`); o combo, inteiro. Com esse número, dois bichinhos tiram perto de
  três vezes o que um tira sozinho, então ir em grupo ainda compensa. A mesma fase com o mesmo time dá a mesma rodada
  (`siege` no estado da defesa), sem simular de novo.
- **O Forte** (16/11/2026, o dono: "uma região do mapa onde o objetivo é defender algo central e as ondas de monstros vêm
  de vários lados"): a mesma simulação da defesa, com o caminho virando quatro e a distância medida no plano. Cada
  monstrinho passa só pelos postos do lado dele, então vem com 60% da vida (`FORT_HP`). Quem chega no cristal fica
  mordendo a cada três segundos, em vez de tirar as vidas de uma vez: dá tempo de o time derrubar. O posto do dono é
  colado no cristal (alcança os quatro lados só de perto) e os dos amigos ficam nas diagonais. Medido com forças em 150:
  sozinho para no 10, em quatro no 43 (na Praça, 30 e 49). É o lugar onde ir em grupo mais compensa. Fica fora do sorteio
  do chefão de evento.
- **A Arena** (16/11/2026, o dono: "o duelo precisa ser em uma região do mapa... deve ter os poderes e ataque... se mais
  pessoas forem pra lá, mais pessoas participam"): desafiar leva o seu para a Arena, e a luta (`petarena.py`) junta quem
  desafiou, quem foi desafiado e quem mais está acordado lá (das contas que quem desafia pode ver), até seis. A rede
  continua escolhendo a jogada, mas sozinha ela quase nunca escolhe o poder: com a garra cheia (80, antes com
  inteligência), o ataque vira o poder. Na arena a vida é o dobro e a garra começa em 40, para a luta durar o bastante e o
  poder sair umas vezes. Os efeitos da defesa viram vezes: queimando perde vida no começo da vez, molhado é mais fácil de
  acertar, preso não segura a guarda, atordoado perde a vez, marcado leva mais, rachado defende menos. Os laços decidem
  os lados (os parceiros não se batem e fazem combo), e quem desafiou e quem foi desafiado nunca ficam juntos. Quem
  entra sem ser chamado ganha o diário e a reprise, mas não recebe aviso, para não virar spam. As lutas antigas, de
  dois, continuam abrindo como eram.
- **A Arena em tempo real** (16/11/2026, o dono: "a arena ainda tá ruim, ela precisa ser semelhante ao jogo normal, onde
  os inimigos passam e os personagens defendem, mas … ambos os personagens ficam andando pelo mapa e trocando golpes, a
  movimentação dele é influenciada por sua rede neural, mas os poderes, talentos e os itens, tudo precisa fazer parte;
  se preciso refaça o balanceamento"). O que estava ruim: a luta era por vezes, numa fileira parada, e só as forças com o
  equipamento contavam (os talentos, as escolhas únicas, o efeito único dos itens e a gema não chegavam nela). O que
  mudou (`petarena.py`):
  - **A luta corre como a defesa**: passos de 0,2 s numa areia de 100 × 30 (a medida do caminho), até 60 s. Cada um
    anda, bate de longe quando o alvo está no alcance, e a página reprisa o caminho de cada um, cada golpe, poder, combo
    e efeito, com os desenhos da defesa (`openArena`). As lutas por vezes de antes ainda abrem como eram.
  - **A rede decide o jeito, não a jogada**: a cada 1,6 s ela escolhe avançar, guardar, cercar ou recuar, com o que ele
    sente na hora (o rival, a vantagem, a dor das feridas, o parceiro perto), e o humor que dispara mexe nas forças
    daquele trecho (`petbrain.drive`, o mesmo da defesa). Recuar é a hesitação: foge e não bate, mas recupera o fôlego
    (junta garra). Guardar segura metade do golpe comum e cansa depois de um trecho; o poder passa pela guarda (a guarda
    vence o golpe, o poder vence a guarda).
  - **O kit é o da defesa** (`petdefense.kit`, tirado de `petdefense.fighter`, que ficou igual: a defesa dos bichinhos
    da produção deu o mesmo resultado antes e depois): as forças com o equipamento, os talentos (com o nível), as
    escolhas únicas, o efeito único dos itens, a condição (doente, faminto, triste), o tempo do lugar. As vidas a mais
    da casa viram vida (4% cada). O poder dos itens, que na defesa cresce como os monstrinhos (até 10¹³), entra pelo
    logaritmo (2% por potência de dez): o item ajuda pelas forças que dá, sem decidir sozinho.
  - **O balanceamento** foi medido com a balança (`scripts/arena_balance.py`, bichinhos de mentira, 64 lutas por
    linha). Achados e o que mudou: a força valia demais (o "forte" vencia 75 a 95%) e a destreza e a velocidade, de
    menos; agora cada força tem um papel (a força bate, a inteligência solta o poder mais vezes, a velocidade dá ritmo,
    passos e esquiva, a destreza dá alcance, crítico, acerto e acha a fresta da defesa, a vida e a defesa seguram, e a
    defesa deixa lento quem chega perto). O alcance maior permite bater de longe e fugir de quem alcança menos, mas
    andar de costas bate mais devagar e o tiro da ponta do alcance erra mais (senão quem alcança longe nunca era
    alcançado: a Sentinela vencia 94%). Entre bichinhos o elemento pesa menos que contra os monstrinhos (1,08 e 0,93),
    o fogo queima menos e o atordoar dura menos, e o efeito mais longo (Eco, Fogo vivo) também pega mais forte, porque
    o golpe renova o efeito o tempo todo e a duração sozinha não valia nada. O Raio sem vizinho para saltar estala de
    novo no mesmo alvo, e o sem elemento (nenhum efeito) ganha crítico e uma Estrela mais forte. Apanhar enche a garra
    (12% da vida = um ponto): quem está perdendo solta o poder antes. A ordem de cada passo é sorteada e quem cai no
    mesmo passo ainda solta o golpe que já saía (antes, quem desafiava vencia 65% dos espelhos só por bater primeiro).
  - **Os números de agora**: dois iguais, 48 a 58%, em 21 a 31 s (até 6% chegam no tempo); cinco níveis a mais, 80 a
    88%; dez, uns 90%; o elemento forte, 70 a 78%; os seis jeitos de treinar (equilibrado, forte, veloz, sábio, tanque,
    atirador), entre 33 e 64% um contra o outro; cada elemento contra o sem elemento, 41 a 53%; as escolhas únicas, quase
    todas entre 36 e 67% contra as irmãs (a Lua passa: 73% contra a Estrela-guia); um talento no nível II, 52 a 86%; a
    dupla com laço contra um vence sempre, com uns dois combos por luta; quatro todos contra todos, 25% cada.
  - **Em aberto**: o equipamento decide (itens do nível 90 contra nada vencem sempre), porque o bônus de forças do item
    cresce com o nível da defesa e quase triplica as forças. É a progressão do jogo; se o dono quiser a arena mais
    aberta entre quem tem e quem não tem item, o caminho é comprimir o bônus do item só na arena.
- **A rede e o que ela mostra** (pedido de 12/11/2026, feito em 16/11/2026: "melhorar a sinergia no que altera a rede neural
  e o que ela reflete"). Antes, o humor da rede só escolhia a expressão, a obediência no treino e a jogada da luta; na
  defesa, que é onde ele passa o dia, ela não pesava. Agora o humor da hora (`pet.mind`, a rede rodada com o que ele
  sente, a mesma por uma hora) mexe no posto (`petbrain.DRIVE`): foco dá golpe crítico, alerta dá ritmo, curioso dá
  alcance, brincalhão faz o poder sair um golpe antes, calmo dá lentidão em volta, frustrado bate mais forte e erra
  mais, cansado e triste enfraquecem. Cada humor só pesa quando dispara acima da média dos humores, e no máximo com o
  triplo dela. O caminho fica visível nos dois sentidos: cada cuidado diz o que mexeu na cabeça ("Na cabeça: Bronca →
  Frustrado ▲"), e a aba Cabeça e o time da defesa mostram o humor que manda e o que ele está dando.

A nona rodada (12/11/2026, o dono: "os lugares precisam ser um mapa, e o local de treino precisa ser um lugar,
deslocar pra lugar não deve gastar energia, o seu rancho pode ter itens (gacha)…, os monstros inimigos principalmente os
boss precisam ser trabalhados melhor… e melhorar a sinergia no que altera a rede neural e o que ela reflete"). O que foi
decidido sem perguntar:

- **Ir de um lugar a outro não cansa:** a viagem deixou de gastar os 8 de energia e de pedir energia. A energia fica
  para o que cansa de verdade: o treino, a brincadeira, a luta e as expedições (que são uma atividade de horas, não uma
  ida a um lugar, e continuam gastando). Mudar de lugar virou só estratégia (a defesa, o clima, o elemento, os amigos).
  Cansado, ele só não sai sozinho para passear: a personalidade prefere cochilar.
- **O campo de treino é um lugar:** o treino deixou de acontecer em qualquer canto. Tocar em Treinar leva ele ao Campo
  de treino (de graça, como toda ida), e a defesa de onde ele estava para enquanto ele treina: treinar e defender
  passaram a competir pelo tempo dele, como no jogo de rancho de onde a ideia vem. Em troca, o campo tem o que só ele
  tem: os amigos acordados que estão lá rendem 10% a mais cada um (até dois), e parado lá ele repete sozinho o último
  treino (um ponto a cada três horas, até quatro por visita, um pouco de prática e de experiência), que é o jeito
  idle de treinar. O disciplinado treina o dobro lá e gosta de ir para lá sozinho. O campo não tem defesa nem chefão de
  evento, e quem está lá aparece para os amigos (é um lugar de todos, como a praça). Cada força tem o seu canto na cena
  (a pedra de quebrar, a pista, a árvore das frutas, as placas da memória, o muro do escudo, o laguinho do fôlego), e
  ele aparece no canto da força que acabou de treinar.
- **Os lugares num mapa:** a lista virou um mapa do mundo visto de cima, no mesmo estilo de pixels da cena, com cada
  lugar onde ele faz sentido (o Pico e as ruínas nas montanhas, o vulcão no canto, a mata à esquerda, a gruta nos
  penhascos, a pedreira, a praia e o mar embaixo, a praça no meio, com os caminhos de terra saindo dela). As expedições
  ficam na beira do mapa (a trilha saindo pela mata, as ruínas no alto, a ilha no mar), porque são as idas longas: o
  mapa junta as duas coisas que antes eram listas separadas. Por cima de cada lugar fica o tempo de agora (que é de
  cada lugar, então dá para ver de longe onde chove), o anel do chefão de evento e, na expedição, a rota até onde ele
  foi. Os lugares são botões de verdade por cima do desenho (para o toque, o teclado e o leitor de tela): tocar escolhe,
  e o cartão embaixo diz o que tem lá (o tempo e se ele gosta, o que ele ganha lá, a defesa, quem está lá) e tem o botão
  de ir. Ir continua sendo um toque, sem confirmação, porque não custa nada.
- **Os itens do rancho (o gacha das moedas):** uma máquina de cápsulas no rancho. Cada cápsula custa 80 moedas (o
  gasto que faltava: as contas novas juntam 400 moedas sem ter onde gastar) ou vem de graça: a primeira de presente,
  uma em cada chefão de evento derrubado, 30% nos chefões da defesa, 20% nas Ruínas e 40% na Ilha. São 22 itens em cinco
  raridades (comum 50%, incomum 30%, raro 14%, épico 5%, lendário 1%), e dentro da raridade o que a conta ainda não tem
  sai o dobro, para colecionar não virar frustração. O repetido sobe o item de nível (★★ com duas cópias, ★★★ com
  quatro) e, no máximo, vira moedas; assim nenhuma cápsula é perdida.
  - **A cápsula de 80 foi para 2.000 moedas (19/11/2026).** O dono: "sobe e muito o valor de moedas da máquina de
    cápsulas, lá tem coisas que pode ajudar muito". Com 80, as contas tinham de 27 mil a 87 mil moedas paradas, o que
    dava de 340 a 1.090 cápsulas: a coleção inteira no ★★★ (~900 cápsulas, na simulação do `roll`) saía do que sobrava,
    e duas contas já tinham 21 dos 22 itens. Com 2.000, a mesma coleção custa 1,8 milhão de moedas: vira o ralo de
    longo prazo da moeda que sobra (o problema da seção 2 de `bichinho-longo-prazo.md`), num sistema que já existe. Os
    objetivos do dia (1.750) pagam perto de uma cápsula por dia, e as grátis (chefões e expedições de longe) ficam
    valendo muito mais. O repetido no máximo devolve na mesma proporção de antes (×25: o comum 250, o lendário 4.000).
  - **Os moradores aparecem no rancho (19/11/2026).** O dono pediu os moradores "aparecendo de fato no lugar". Eles
    entram no elenco da cena da casa (`scene.residents`) e vivem como os bichinhos de outras contas: a vida à toa pelos
    hábitos de cada um, sempre acordados (estão trabalhando). O toque diz quem é e o ofício. Nenhum desenho novo: o
    sprite e a vida à toa já existiam.
  - **O efeito não é só visual**, e vale só com ele em casa: é o que faz o rancho competir com a defesa e com o campo
    pelo tempo dele (em casa ele descansa e sara; fora, defende ou treina). Os tipos: o descanso (a cama, a rede, a cama
    de nuvem), a fome e a alegria (o comedouro, a bola, a caixa de brinquedos, que também faz o carinho e a brincadeira
    enjoarem menos, o balanço, a caixa de música), a saúde (a fonte), a colheita (o forninho assa biscoito, o canteiro dá
    remédio, a horta a comida do elemento dele, a árvore encantada a comida rara), o elemento (um item de cada um, que
    puxa a afinidade e deixa o bichinho daquele elemento mais alegre), a prática (o boneco de treino), a experiência (o
    observatório) e a vida (a fonte da juventude: em casa, ele envelhece mais devagar). Os efeitos se multiplicam (dois
    itens de alegria não zeram a queda), e o que se colhe tem teto por leitura, para o rancho não entupir depois de dias
    sem olhar.
  - **Os lugares são poucos de propósito:** quatro, mais um com 6 itens diferentes e outro com 12. Escolher o que pôr é
    a estratégia de cada um: descansar mais para treinar mais, cuidar menos, puxar um elemento, colher comida.
  - **O costume:** vários itens mudam aos poucos a cabeça dele (a cada seis horas em casa, uma ligação da rede: a bola
    deixa o tédio mais brincalhão, a caixa de música faz o carinho acalmar e amacia a bronca, o boneco faz o tédio virar
    foco, o observatório deixa a novidade mais curiosa). É o primeiro jeito de moldar a rede que não é um cuidado.
  - **A conta guarda** (tabela `pet_decor`, esquema 56), como o baú e o visual: os itens ficam quando ele se vai. Quem
    visita o perfil vê os itens postos na cena do rancho, não a máquina nem os guardados.
- **A forma da fase não depende de quem olha:** a experiência que sobe longe da tela (a volta da expedição, o treino
  sozinho no campo) podia fazer a fase passar sem a forma nova chegar. Agora a forma que falta para a fase de agora vem
  sempre (`_grow`).

A décima rodada (16/11/2026, o dono: "a loja precisa ficar em uma região do mapa… estilo uma feira", "identidade visual
dos itens épico e dos pet épicos precisa ser diferente", "o jogo não tem muito o feeling de progressão… pesquisar um
pouco de game design", "quando seleciona um bichinho de outra pessoa… precisam mudar pra refletir o do outro"). O que
foi decidido sem perguntar:

- **A feira é um lugar, e só lá se compra.** O botão da loja virou uma ida: o lugar fica no mapa, perto da praça, e a
  cena tem quatro barracas que se tocam, cada uma com quem atende e o que vende (a quitanda, o boticário, o ateliê e o
  ferreiro). Ir continua de graça, então a regra não cobra nada além de um toque; o que ela dá é o lugar ter motivo
  para existir e as compras virarem uma visita. As moedas no topo da cena abrem a feira de qualquer lugar para ver o
  que tem (decidir antes de ir), com **Ir para a feira**; comprar pede ele lá (o servidor confere, `pet._at_market`).
  Usar ou tirar o estilo que já é seu vale em qualquer lugar, como vestir o equipamento. A feira não tem defesa nem
  elemento: é o lugar das compras, como o campo é o do treino.
- **O ferreiro é a barraca nova:** quatro itens por dia, do nível do bichinho (um pouco acima ou abaixo), sorteados
  pela conta e pelo dia (abrir de novo não troca o estoque), de comum a épico (50%, 30%, 15%, 5%). O lendário não se
  vende: comprar o topo tiraria a graça de achar. O preço cresce com o nível e bem mais com a raridade, e o item vai
  para o baú. É o gasto que faltava para quem junta moedas e a ponte entre as moedas e o equipamento.
- **A raridade ganhou cor.** A regra antiga da página era a raridade só em palavra; o dono pediu o contrário, e a
  escada de cores dos jogos (verde, azul, roxo, dourado) é a que as pessoas já sabem ler. O épico e o lendário não são só
  uma cor mais forte: brilham e se mexem (o reflexo, o pulso, as faíscas), para ter de fato algo único na lista.
- **Tocar no bichinho de outra pessoa troca o card para ele.** O que já se via no perfil (as barras, as forças, o
  equipamento) agora se vê na cena, e as ações são as do seu com ele. Entraram duas, que nascem do que já existia e
  nunca tiram nada do outro: **brincar junto** (os dois no mesmo lugar, uma vez por dia em cada par; os dois se alegram e
  só o seu cansa e ganha a experiência da brincadeira) e **o presente** (uma comida da sua sacola vai para a dele, uma
  por dia em cada um; a troca de presentes estava na lista do que tinha ficado de fora). O dono do outro recebe o aviso,
  como no carinho, e a sacola de cada um continua só do dono: quem dá vê só a própria.
- **O equipamento em seis lugares** (o dono: "a parte dos itens precisa ser retrabalhada bem"). Um item por vez fazia
  o achado ser só "é melhor que o meu?"; com um lugar por tipo, quase todo item novo preenche ou melhora alguma coisa,
  que é o motor de progressão dos jogos de loot. Para ninguém perder força nem o muro disparar, o item mais forte
  continua dando o poder inteiro, e cada um dos outros multiplica só pela potência 0,08 do seu (`LOADOUT_K`): os seis
  cheios empurram o muro uns dez níveis. As forças somam as de todos (na luta, até o teto de 999, como antes). O épico e
  o lendário ganharam o **efeito único** (o "afixo lendário" dos jogos de loot): a raridade alta muda o jeito de
  defender, e não só o número. O efeito sai da semente do item (o mesmo item, o mesmo efeito) e usa o vocabulário dos
  talentos (`petpower.mods`, que ganhou o dano e as vidas). No corpo, todos os vestidos aparecem no material do mais
  forte: cores de seis materiais num bichinho de 24 pixels virariam ruído.
- **A progressão** (o dono: "o jogo não tem muito o feeling de progressão… pesquisar um pouco de game design"). O que
  a pesquisa trouxe e virou regra: (1) o **ganho por escolha**, no estilo do Archero: subir de nível é escolher, entre
  três, o que muda o jeito de jogar, e não só ver um número subir; (2) a **escolha com consequência**: de tempos em
  tempos, uma escolha que não volta, porque é o peso da escolha que dá identidade (o mesmo bichinho vira outro conforme
  o caminho); (3) a **meta visível**: o caminho dos próximos marcos, para a pessoa sempre ver o que vem e quanto falta
  (o "gradiente de objetivo": a vontade cresce perto da meta); (4) o **conteúdo travado com antecipação**: lugares que
  abrem por nível, mostrados no mapa antes de abrir, para a trava criar vontade e não frustração; (5) o **loot que
  muda o jogo**: o épico e o lendário com efeito próprio, na escada de cores que as pessoas já leem.
- **Talentos com nível e escolhas únicas.** O talento continua a cada cinco níveis (o dono gostou), mas o que ele já tem
  pode voltar na oferta e subir para II e III, rendendo 60% e 40% do efeito, para a escolha também poder ser
  "aprofundar" e não só "alargar". A escolha única vem a cada dez níveis, até o 60: seis temas, três caminhos cada,
  todos com custo ou foco claro (a Fúria bate mais e alcança menos; o Arcano solta o poder antes e bate menos). Quem
  escolhe é sempre o dono, mesmo com o teimoso, porque é a decisão que não volta; a confirmação diz o que se perde.
  Quem já tinha passado dos níveis ganha as escolhas de uma vez. Elas usam o vocabulário dos talentos
  (`petpower.mods`), então só mexem na defesa, como os talentos.
- **A fronteira: lugares que abrem pelo nível.** Os lugares do vale continuam abertos (são os do elemento de cada um, e
  trancar o Vulcão deixaria a Brasa sem casa por dias); o que é novo fica além: cinco lugares, nos níveis 12, 20, 30, 45 e
  60, um por elemento (a Rocha ficou de fora: o Forte já é dela). A trava é do nível do bichinho, não da conta: o
  próximo bichinho refaz o caminho, como uma corrida nova, e a conta guarda o que é dela (o baú, o rancho, o visual), a
  regra dos roguelites de levar adiante o que se sabe e não a força. Cada lugar tem dois monstrinhos e um chefão só dele,
  feitos das regras que a simulação já tinha (a esquiva, o voo, a casca, a cura, a regeneração, a divisão), em
  combinações novas, e a defesa começa como se fosse 10, 20, 35, 50 e 70 níveis acima (`REGIONS.start`): mais difícil e
  mais rendosa (as moedas e o nível do equipamento acompanham). Fechado, o lugar aparece no mapa, na névoa, com o nível:
  a trava mostrada antes cria vontade, e o caminho da ficha diz quando ele abre. A primeira ida é uma descoberta (+10 de
  experiência, o diário conta). O chefão de evento fica no vale: na fronteira, quem ainda não chegou lá ficaria de fora.

## O jogo do bichinho refeito: ritmo, builds, mapas, forja, chefões e temporadas (16/11/2026)

O dono, depois do relatório das lutas: "gosto da ideia de ter chefes praticamente impossíveis com loots melhores, e uma
vez que consegue derrotar ele, farmar precisa ainda ser difícil... os itens deles precisam ser algo diferente, que não
cai em outro lugar e ajuda de fato (porém tudo está muito rápido no jogo: a chance precisa ser menor para conseguir algo
realmente bom)". Aprovou o pacote todo ("pode aplicar tudo") e pediu mais três coisas: desmanchar itens e forjar com
chance de perder o item conforme ele melhora; builds de verdade (o tanque que reflete dano e deixa lento quem bate, o do
golpe comum forte e poder fraco, o arcano); e mapas de tipos diferentes, com um em que os monstrinhos atacam os bichinhos
e eles precisam sobreviver ("para o tanque ter valor").

**O diagnóstico (medido nos dados de 16/11):** a defesa anda uma rodada a cada 100 s, até 12 h sem ninguém olhar (até 36
níveis por hora); em cinco dias os bichinhos estavam entre o nível 230 e o 529, e o Katu subiu 223 níveis numa tarde. O
item achado num nível vale 1,07 por nível e o monstrinho cresce 1,075: o item novo quase acompanha o monstrinho, então
depois de uma parede nada segura. Caía item em 10% dos níveis novos e sempre no chefão: o baú de 60 encheu, com 6
lendários e uns 50 épicos. O chefão de evento tinha 25.000 de vida contra bilhões de dano. Os números de poder (×3
bilhões) não diziam nada.

**As etapas** (cada uma num commit, publicada e medida; o estado fica aqui):

1. **Builds** — o vocabulário novo dos efeitos (`petpower.mods`), valendo na defesa, na sobrevivência e na arena:
   `guard` (segura uma fração do dano), `thorns` (devolve uma fração do dano a quem bateu), `chill` (quem bate fica lento),
   `hp` (vida), `regen` (fecha as feridas), `taunt` (os monstrinhos e os rivais vão nele), `bleed` (o golpe comum sangra),
   `radius` (o poder estoura mais longe), `echo` (o poder se repete pela metade), `critdmg` (o crítico bate mais),
   `lifesteal` (cura com o dano). Três arquétipos: **Tanque**, **Golpe** (o golpe comum forte, o poder fraco) e **Arcano**
   (o poder forte, o golpe fraco). Talentos novos de cada um; as escolhas únicas de tanque (Guarda, Colosso, Titã,
   Montanha) ganham guarda, espinhos e vida de verdade; efeitos únicos novos nos itens (o efeito passa a ser gravado no
   item: os itens de antes ficam com o deles).
2. **Mapas com tipo** — **passagem** (de um lado ao outro: o vale e a maior parte da fronteira), **centro** (de todos os
   lados para o meio: o Forte) e **sobrevivência** (as levas vêm de todos os lados e atacam os bichinhos; passa quem
   chega ao fim da rodada com alguém de pé: o Bosque e o Abismo). Na sobrevivência o bichinho tem vida (as forças de
   vida e defesa, multiplicadas pelo poder dos itens, como o golpe), o tanque puxa os monstrinhos e devolve o dano.
3. **Forja e desmanche** — desmanchar dá **pó de forja** (mais na raridade alta) e moedas; forjar vira **refinar** (+1 a
   +15, separado do nível do item, que é o de onde ele caiu): até +5 sempre dá certo; do +6 ao +9, a falha volta um
   nível; do +10 em diante a falha pode **destruir** o item, a não ser com a **pedra de proteção** (só dos chefões).
4. **Ritmo** — item só no chefão de cada dez níveis, na primeira vez; o item cresce 1,06 por nível (o monstrinho
   continua 1,075): cada vez que o bichinho dobra a força, sobe uns 50 níveis, e o talento, o treino, o conjunto e o
   grupo passam a pesar. Raridade mais rara (épico 1,5%, lendário 0,15%), com a garantia de um épico a cada 40 chefões
   sem nenhum. O poder aparece legível ("poder 95", dez a mais é dez vezes mais forte).
5. **Chefões com graus** — cada chefão dos lugares tem graus I a X, com a vida fixa (o X é quase impossível e continua
   assim), uma mecânica da semana (blindado, espelho, furioso, curandeiro, imune a um elemento) e tentativas por dia. O
   prêmio grande só na primeira vitória da semana em cada grau; depois, fragmentos. **Relíquias**: um sétimo lugar no
   corpo, só dos chefões, com o efeito da mecânica de cada um, que sobe de estrela com os fragmentos do mesmo chefão. O
   chefão de evento ganha a vida pela força de quem joga.
6. **Conjuntos** — os itens que caem num lugar são do conjunto dele: 2, 4 e 6 peças dão bônus no estilo do lugar (a
   Pedreira e a Geleira de tanque, o Vulcão e as Dunas de golpe, a Gruta e a Cidadela arcanos).
7. **Temporadas e liga** — a cada quatro semanas a defesa recomeça; o melhor nível de cada lugar vira **essência**, um
   bônus que fica. A primeira temporada começa com o ritmo novo (os níveis de agora viram a "pré-temporada"). A arena
   ganha uma liga semanal entre quem se vê.
8. **A tela** — a comida em grade, o gráfico das forças na ficha, o toque no cristal e no baú, a Reserva separada, os
   "Como funciona" dobrados, e as telas novas (a forja, os chefões, a temporada).

**Estado:**

- **Etapa 1, builds — feita (16/11/2026).** Os talentos novos (Espinhos, Casca grossa, Vigor, Pele gelada, Provocação;
  Golpe firme, Sangria, Golpe letal; Canalizar, Vastidão, Eco arcano), a Vidente no nível 30 (no lugar da Sentinela,
  que continua valendo em quem a tem, `LEGACY_PATHS`), as escolhas de tanque com guarda, espinhos e vida, e dez efeitos
  únicos novos nos itens (o efeito agora é gravado no item, `pet_gear.effect`; os de antes ficam com o deles). Na
  arena, o que multiplica vale pela potência 0,7 (0,65 no poder: o arcano tinha de onde multiplicar demais), o poder
  sai no máximo a cada 4 golpes, a guarda segura até 35% (do poder, 40% disso) e os espinhos devolvem até 25%, só do
  golpe comum. O golpe ganhou um contra-ataque de verdade: **quebrar a concentração** (o golpe comum tira garra, e o
  poder atrasa). Medido na balança (`arena_balance.py build`, nível 60, seis talentos e as seis escolhas de cada um):
  **o tanque vence o golpe 68%, o golpe vence o arcano 64% e o arcano vence o tanque 60%**. A ficha mostra o "jeito de
  lutar" (para onde os talentos e as escolhas puxam) e a etiqueta de cada um.
- **Etapa 2, mapas com tipo — feita (16/11/2026).** Passagem (o vale e a maior parte da fronteira), centro (o Forte) e
  **sobrevivência (o Bosque e o Abismo)**: as levas vêm de 16 direções até o time no meio (a mesma conta do Forte, com
  os ângulos) e mordem a cada 1,5 s, 8% da vida do monstrinho por mordida (o chefão morde pela força do nível, 15 vezes
  mais); o bichinho tem vida (`fighter.hp`: a vida e a defesa, vezes o poder dos itens, como o golpe), a defesa e a
  guarda seguram a mordida, os espinhos devolvem, o gelo deixa a próxima mordida mais lenta, a Provocação chama as
  mordidas e quem cai não bate até a rodada seguinte. Passa quem chega ao fim com alguém de pé. Medido (nível 60, cada
  arquétipo com o treino dele, a parcela dos níveis 40 a 99 que o time passa): **na passagem, quatro arcanos passam
  82%**; **na sobrevivência, dois tanques e dois arcanos passam 57%** (quatro arcanos, 52%; sem tanque, 47%); sozinho
  na sobrevivência, o tanque vai mais longe (26 contra 8 a 9 dos outros), como o Forte, que já era de grupo. O golpe,
  o mais fraco contra as levas, fica para o chefão (etapa 5). A cena da sobrevivência não tem caminho pintado; a
  clareira no chão fica para a arte.
- **Etapa 3, forja e desmanche — feita (16/11/2026).** Desmontar dá moedas e **pó de forja** (1, 3, 8, 20 e 50 do comum ao
  lendário, vezes 1 + o refino); **refinar** vai do +1 ao +15 (`pet_gear.refine`, separado do nível, que é o de onde o item
  caiu: forjar não sobe mais o nível): cada + multiplica o poder por 1,08 e soma 5% nos bônus (+15 dá 3,2 vezes o poder) e
  pede pó (2, 4, 8 e 15 por + no incomum, raro, épico e lendário) e moedas. Até o +5 nunca falha; do +6 ao +9 a chance
  cai de 90% a 60% e a falha volta um +; do +10 ao +15, de 50% a 10%, e a falha parte o item metade das vezes, a não ser
  com a **pedra de proteção** (5% nos chefões da defesa, uma no chefão de evento; nas etapas 5, dos graus dos chefões). O
  baú cheio não deixa mais o item sumir: o pior comum ou incomum fora de uso vira pó, e sem nenhum, o item novo vira pó,
  com a linha no diário (o achado da outra sessão). O pó e a pedra são da conta (`pet_mats`), como o baú.
- **Etapa 4, ritmo — feita (16/11/2026).** O item só cai no chefão da defesa (de dez em dez níveis; `GEAR_DROP` 0), e quem
  segura um nível acha item quase nunca (`FARM_GEAR` .004). O item cresce **1,06 por nível** (era 1,07; o monstrinho
  continua 1,075): o item achado no nível alto sozinho não acompanha mais. Raridade: épico 1,5% e lendário 0,15% (eram
  4,2% e 0,8%; o chefão tira o comum e dobra o resto), com a **garantia** de um épico a cada 40 itens de chefão sem
  nenhum (`pet_mats` "pity"); o ferreiro vende épico em 2% do estoque. O poder aparece legível: **"poder 95"** (dez vezes
  o logaritmo; dez a mais é dez vezes mais forte). Medido com um bichinho sozinho na Praça, só com os itens: antes chegava
  ao nível 200 em 48 h; agora para entre o 100 e o 120 em 37 h, e o resto (o refino, os talentos, o treino, o grupo, as
  relíquias) leva adiante. Os itens de antes valem menos com o crescimento novo: quem está no nível 400 segura o nível
  dele até a temporada recomeçar (etapa 7).
- **Etapa 5, chefões com graus e relíquias — feita (16/11/2026).** O covil (`petlair.py`, a sub-aba Chefão de Lugares): o
  chefão de cada lugar de defesa (menos o Forte), em graus de I a X com a força do nível de defesa 20, 50, 90, 140, 200,
  270, 350, 440, 540 e 650, e a vida fixa (dez vezes a do chefão da defesa daquele nível). Luta de 90 s no meio, como a
  sobrevivência: o chefão morde pela força do grau e usa o ataque dele. Vencer abre o grau seguinte. Três tentativas por
  dia em cada chefão, 20 de energia cada. Duas **mecânicas por semana** (as mesmas para todo mundo): blindado, espelho,
  furioso, curandeiro, imune a um elemento. A **primeira vitória da semana em cada grau** dá o item do nível do grau (com
  a sorte do chefão), pó, às vezes a pedra de proteção e às vezes a **relíquia** (de 2% no I a 25% no X; do VIII em diante
  com três estrelas); depois, na mesma semana, só fragmentos. **Relíquia:** o sétimo lugar no corpo, uma por chefão,
  com o efeito da mecânica dele (a Coroa do Rei Gosma regenera, o Núcleo do Golem segura e devolve, a Boca do Devorador
  rouba vida...), sobe de estrela (1 a 5) com os fragmentos do mesmo chefão (10 por estrela que já tem), não se forja, não
  se vende e não soma força nem poder. O crítico agora acha a fresta da casca (a casca segura só metade dele): no chefão,
  alvo único e de casca grossa, o golpe rende o que o arcano rende nas levas. Medido (o grau mais alto que cada time
  vence): sem itens, em time com tanque, o I; com itens de nível 150, o IV e o V; com épicos de nível 300, o VII; o IX e
  o X ficam fora de alcance de tudo o que já caiu no jogo. Sozinho, o golpe vai mais longe que o arcano (no grau seguinte
  tira 89% contra 26%). **O chefão de evento** chega com a vida de 40 rodadas do maior dano de uma rodada nos chefões
  das últimas 48 h (nunca menos de 25.000; antes caía na primeira rodada de quem chegava) e dá fragmentos da relíquia dele.
  **A estrela mais cara (23/11/2026, o dono, na sugestão #14):** a próxima estrela pede 300 fragmentos por estrela que a
  relíquia já tem (3.000 de 1 a 5; era 50, e antes 10). Na primeira semana do covil, a conta mais ativa pôs nove relíquias na
  5ª estrela e guardou 1.245 fragmentos sem uso. As estrelas de quem já tinha ficaram (foram ganhas na regra de antes).
  **O covil vira o chefão de evento (23/11/2026, o dono, na sugestão #14: "não quero outra mecânica pra mesma coisa").**
  A luta de 90 s no meio saiu: o chefão do covil não alcançava quem tinha pouca destreza e caía num golpe em todo grau. Agora
  a pessoa chama o chefão do lugar num grau (20 de energia, 3 chamados por dia em cada um); ele chega no campo da defesa
  como o de evento, fica uma hora e cai pelas regras dele (o combo inteiro, o golpe e o poder a 15%, a fraqueza, as fases), e
  quem estiver no lugar bate junto. A vida é fixa pelo grau (não segue ninguém): 18 rodadas de quem segura o muro no nível
  dele, sozinho. Os graus não têm fim: o I no nível 600 (o dono achou o 200 fácil demais), de 50 em 50 (com 100, a beira
  caía num golpe e a seguinte era impossível). Quem chamou leva o prêmio do grau; quem ajudou, fragmentos pela parte do
  dano. O pó e os fragmentos param de crescer no X. A mecânica da semana vale nos dois jeitos do chefão. Os graus vencidos
  foram convertidos pelo nível (o X de antes, o 650, virou o II), e a semana recomeçou. Medido (sozinho, sem a mecânica):
  a beira do #12 é o XLVI, a do #105 o X, a do #72 o XII e a do #90 o I, cada uma de 3 a 18 rodadas.
  **A Rainha das Doze (23/11/2026, ideia do dono):** o chefão das doze relíquias. Pede as doze relíquias de chefão com todas
  as estrelas, consumidas inteiras, e desce no lugar de quem chamou como o chefão chamado, por três horas. A regra das fases
  (o dono, 23/11): três fases pela vida, de terço em terço; em cada uma ela veste a forma de um chefão (o ataque, o elemento e
  a fraqueza dele) e, nos primeiros 20 minutos da fase, é imune ao elemento da forma; depois, fica sem imunidade até perder
  mais um terço. Ela ataca sozinha (o dono: "ela ataca em idle soltando poder arcano do seu elemento"; o revide em quem mais
  batia saiu): a cada 6 s solta o poder do elemento da cabeça, de 70 mordidas de um monstrinho do nível dela, cheio em quem
  tem a Provocação (o tanque; sem ele, num sorteado) e 15% nos outros; a guarda, a defesa e a roda dos elementos pesam, e quem
  cai fica 10 s fora. Medido com o #12 levado ao teto: o de golpe aguenta 34 mordidas, o tanque treinado em vida e defesa 780,
  então o de golpe cai de uma vez e o tanque segura uns 13 golpes. A vida
  é a de 200 rodadas de um bichinho com tudo no teto, lendário e o conjunto fechado (o #12 assim). Em três horas, com as
  fases, as imunidades e o poder arcano: dois de golpe tiram 27%; dois e um tanque treinado, 116%; três de golpe, 86%; três
  e o tanque, 188%; o mais forte de hoje, nada. O tanque vale mais que um terceiro atacante. O prêmio (o dono): um lendário no teto,
  10% de uma das três relíquias lendárias que só caem dela (5% para cada um que ajudou, o dono) (a Escama, tanque; a Garra, golpe; o Olho, arcano:
  cada uma junta os efeitos de duas de chefão do mesmo estilo), 750 fragmentos dela (a 5ª estrela pede 3.000), 10 cristais,
  200 de pó, a pedra e o ovo lendário garantido. O nome, Rainha das Doze, é do dono (o primeiro,
  "Carta Primeira", foi recusado: "ele é tipo uma quimera com partes de vários chefões"): a mãe dos doze chefões, com uma
  cabeça de cada um, e as relíquias são os pedaços dela (`docs/bichinho-lore/chefoes/rainha-das-doze.md`). A arte única de
  cada forma é do `bichinho-arte`; até ela chegar, cada fase usa o desenho do chefão da forma.
- **Etapa 6, conjuntos por lugar — feita (17/11/2026).** O item que cai na defesa ou no covil de um lugar é do conjunto
  dele (pela origem gravada, então vale também para os itens de antes): duas, quatro e seis peças vestidas do mesmo lugar
  dão bônus somados, no estilo do lugar (`petgear.SETS`): tanque na Praia, no Bosque, na Pedreira, no Forte e na Geleira;
  golpe na Praça, no Vulcão, no Pico e nas Dunas; arcano na Gruta, no Pântano, na Cidadela e no Abismo. Farmar um lugar
  passa a ter sentido, e o lugar de onde o item veio pesa na escolha. Medido com o conjunto inteiro, contra o mesmo
  bichinho sem ele: cada um rende no modo do estilo dele. O do Abismo, +12 níveis na sobrevivência; o do Pico, +9 na
  defesa; o da Gruta, +4; o do Bosque e o da Pedreira, 82% e 72% na arena; o das Dunas, um grau a mais no covil. Os de
  golpe quase não mexem na arena (o expoente macio segura) nem na defesa: o lugar deles é o chefão.
- **Etapa 7, temporadas e liga — feita (17/11/2026).** A temporada dura quatro semanas, e a 1 começa na segunda,
  23/11/2026 (`petdefense.SEASON1`): uma semana de aviso na tela, e não no dia seguinte ao ritmo novo. Antes dela é a
  pré-temporada (a temporada 0). Na virada, a defesa de cada lugar volta ao nível 1, de forma preguiçosa: `load` vê a
  temporada da linha e, ao gravar, o recorde vai para `pet_seasons`. O lugar que ninguém visita conta do mesmo jeito,
  porque a essência lê as duas tabelas. **A essência** é o melhor nível de cada lugar em todas as temporadas que
  acabaram, a pré-temporada inclusive: um ponto a cada dez níveis, força 1 + 0,15·log2(1 + pontos/10) no golpe, no
  poder e na vida de quem defende. Vale na defesa e no covil; a arena não vê, para quem chega agora não lutar contra a
  história dos outros. Nas contas de hoje, a virada dá de +43% a +65% (uns 7 níveis no ritmo novo). **A liga da
  semana** fica em cima da Turma. Os pontos vêm de `pet_battles`: vencer desafiando vale 3, perder vale 1 e segurar
  quem desafia vale 1. A divisão é por pontos, não por posição (Bronze 10, Prata 30, Ouro 60, Diamante 90): a tabela é
  entre quem se vê, e uma divisão por posição pagaria a mesma luta em tabelas diferentes. O prêmio da semana que passou
  chega uma vez só, na primeira vez que a pessoa abre o bichinho na semana seguinte (`petleague.settle`, com a semana
  paga no estado dele).
- **Etapa 8, a tela — feita (17/11/2026).** A comida do Cuidar vira grade (três por linha, o ícone, o nome e quanto tem;
  o que cada uma faz fica dobrado embaixo, para não voltar à rolagem). A Ficha abre com o desenho das forças: um
  hexágono numa cor só, a do texto, com o treino cheio e o que os itens somam em volta, mais claro, e os números na
  ponta de cada eixo. A forma diz o estilo de relance, e a legenda diz o forte e o fraco (ou "parelhas"). O rancho ganha
  o baú ao lado da casa (posto em `petLayout`): tocar nele abre o baú de equipamentos. Tocar no
  cristal do Forte abre a Defesa. Mais passa a ter Diário, Reserva, Álbum e Salão: antes a Reserva juntava os três. Os
  textos de "como funciona" no fim dos painéis (14) ficam dobrados num "Como funciona"; os avisos de estado e os
  vazios continuam à vista. As telas novas das outras etapas já estavam no lugar: a forja no baú, o covil em Lugares,
  a temporada na Defesa e a liga na Turma.
- **As oito etapas estão feitas.** O que fica para observar com o uso: o ritmo da subida com a essência na virada de
  23/11, os graus do covil que as contas de verdade alcançam e se os conjuntos de golpe precisam de mais força fora do
  covil.

## O néctar raro e guardado na conta (17/11/2026)

- **O problema:** o néctar dá dias de vida, e caía demais: 3% de todo chefão da defesa (de dez em dez níveis, uns 3,6
  por hora subindo) e o chefão de evento para quem fizesse 30% do dano (quem bate sozinho levava sempre). Em seis dias,
  as quatro contas juntaram uns 27, perto de 1,1 por conta por dia: cada dia vivido devolvia 3,4 dias, e qualquer
  bichinho vivia para sempre. A análise está em `docs/balanceamento-bichinho.md`.
- **A decisão (aprovada pelo dono):**
  - **As fontes:** a pipeline com carta rara continua com 2% (liga o néctar ao uso do cardline); o chefão da defesa só
    dá no de cem em cem níveis, na primeira vez da temporada (o nível acima do recorde), com 10%; a divisão Diamante da
    liga dá um. O chefão de evento deixou de dar: ficam o bolo, a pedra, a cápsula e os fragmentos.
  - **O retorno decrescente:** cada bichinho ganha 3, 2 e 1 dias com os três primeiros (`NECTAR_DAYS`, contados em
    `nectar_used`); do quarto em diante, só a saúde. No máximo seis dias, uns 10% da vida.
  - **Guardado na conta** (`pet_mats`, chave `nectar`), não na sacola: sobrevive à morte do bichinho e passa para o
    próximo, para a pessoa gastar em quem valer a pena. O guloso não o come sozinho, e ele não vai de presente. O que
    estava na sacola passa para a conta na primeira leitura do dono.
  - **A liga:** o "primeiro lugar da semana" da proposta virou a divisão Diamante, porque a liga paga por pontos, não
    por posição (ninguém perde o prêmio porque o amigo jogou mais).

## O teto do item, o saque no muro, elevar, refazer os talentos e a reação às pipelines (17/11/2026)

- **O teto do item e o saque no muro (aprovados pelo dono).** A análise está em `docs/balanceamento-bichinho.md`.
  - **O teto:** o item nasce no máximo em 5 × o nível do bichinho (`petgear.CAP_K`), em todas as fontes. A ideia é do
    dono.
  - **O saque no muro:** segurando o muro, a chance de item a cada 30 rodadas sobe de 0,4% para 12% (`FARM_GEAR_CAP`),
    uns 3,5 por dia. O item sai no recorde mais o começo da fronteira, até o teto, e entra na garantia do épico.
  - **A estreia é na temporada 1** (`CAP_FROM`, 23/11/2026), quando a defesa zera para todo mundo.
  - **Por quê:** com os seis lugares, o item do nível N levava o time além de N, e o muro fugia. Com um item só (até
    16/11), o muro parava, porque no muro quase não caía item. O teto prende o item ao nível do bichinho, e o saque
    garante que o item do teto novo chegue.
  - **O que a simulação mostra:** o muro anda todos os dias. Ninguém mexeu nos seis lugares nem na experiência da
    defesa: o dono recusou a média geométrica e o requisito pela força.
- **Elevar (o épico que não se descarta).** O dono: as melhorias no item quase não compensam, porque vale esperar um de
  nível mais alto, e quase todo item que cai fica insignificante.
  - **Como funciona:** elevar leva o item ao nível de um comum, incomum ou raro mais alto do baú (`petgear.fuel`). O
    combustível some; o refino, o efeito, o conjunto e a pedra do item ficam.
  - **O que custa:** pó (o da raridade do item, mais um tanto a cada cem níveis) e moedas.
  - **Por quê:** o refino e o efeito acompanham o item para sempre, e todo item de nível alto que cai vira combustível,
    pela raridade ou pelo nível. É o que o Diablo IV fez na temporada 4: o progresso no muro vem da forja, e o que se
    investe num item não se perde.
  - **O épico e o lendário nunca viram combustível sozinhos.** O combustível é escolhido pelo cardline (o de nível mais
    alto, da raridade mais baixa), para ninguém perder um épico por engano.
- **Refazer os talentos.** Os talentos de cinco em cinco níveis se esquecem, e cada nível alcançado volta como
  oferta, com um sorteio novo (`petpower.offer`, `redo`). O teimoso escolhe sozinho de novo, como sempre.
  - **A primeira versão (de manhã):** o primeiro refazer de cada temporada era grátis, os outros custavam 100 moedas
    por nível, e as escolhas únicas ficavam de fora.
  - **A versão que ficou (o dono, no mesmo dia):** as escolhas únicas entram, cada uma voltando com as mesmas três
    opções. O refazer "não pode ser simples, precisa consumir muito recurso, muito mesmo": custa 500 moedas e 3 de pó
    de forja por nível, mais uma pedra de proteção, e tudo dobra a cada refazer do mesmo bichinho (`respec_cost`). No
    nível 80, o primeiro sai por 40 mil moedas, 240 de pó e uma pedra. Moeda sozinha não pesaria, porque sobra: o pó
    e a pedra são os gargalos de verdade.
- **A reação às pipelines (a rede usada e retroalimentada).** O dono pediu mais sinergia das pipelines com a rede, nos
  dois sentidos.
  - **Usar:** quando a pipeline termina, a rede sente as cartas (a novidade pelo tamanho, a carta rara) junto com as
    barras dele (`pet.react`), e a expressão que vence decide o que ela rende a mais.
    - **Festejar** (a carta rara): metade a mais de moedas e alegria.
    - **Observar** (bem cuidado, sem rara): o dobro de experiência e de afinidade.
    - **Pedir** (com fome): um petisco a mais.
    - Cansado ou triste, ele não aproveita.
  - **Retroalimentar:** o resultado molda a rede (`REACT_MOLD`).
    - A carta rara reforça "carta rara → brincalhão" e "pipeline rodando → curioso".
    - A pipeline comum reforça "novidade → curioso" e "pipeline rodando → foco".
    - A que falha reforça "algo deu errado → frustrado".
  - **O ciclo:** cuidar bem faz a pipeline render mais, e cada pipeline muda o jeito dele, como o bichinho do Creatures
    e o do Black & White, que aprendem com o que vivem.

## A herança: o cristal de memória, a linhagem, a volta rápida e a fusão (17/11/2026)

A análise está em `docs/bichinho-longo-prazo.md`. O dono aprovou o cristal, a linhagem, a fusão (que consome os dois),
a arena com revanche e conjuntos salvos, o farm com alvo, a moeda com valor e o calendário das cartas. Recusou duas
coisas:
- **A liga nivelada:** "o esforço do farm, em itens e em build, precisa ser refletido em algum lugar".
- **A defesa dar experiência só no chefão, por enquanto:** pode gerar pontos de parada, e falta validar melhor quanto
  os talentos pesam contra os itens.

- **O cristal de memória** (`petlegacy.py`, `pet_mats` chave `cristal`):
  - **Por quê:** é o "Stone of Jordan" do bichinho. Ele nasce de quem vai para o salão, pela raridade (1, 2, 4, 8 e
    16) vezes 1 + nível ÷ 50. Um épico no nível 100 deixa 24.
  - **A fonte é lenta e não se farma:** um bichinho vive semanas. O solto da reserva só deixa do raro para cima (1, 2 e
    4), senão o gacha das pipelines virava uma fábrica de cristais.
  - **Os usos:** a fusão; trocar o efeito único de um épico ou lendário (3 cristais, um sorteio novo); e o presente
    entre contas (um por dia para cada bichinho, como a comida).
  - **Os aposentados de antes não deixaram cristais:** a regra vale a partir de agora.
- **O covil pago com comida** (30/11/2026): desde o reset dos graus, ninguém subia o covil: o chamado gastava 20 de
  energia, eram só 3 por dia em cada chefão, e a recompensa não pagava isso (a conta do administrador aguentaria o grau
  L e estava no XII; as outras, no I). A comida rara sobrava: cada chefão da defesa dá uma, e as contas guardavam de
  300 a 1.200. O dono propôs e aprovou:
  - **o preço:** cada chefão come 8 da comida comum do lugar e a rara do elemento dele, `1 + ⌊2·log₂ grau⌋` (1 no I,
    7 no X, 12 no L, 14 no C); a Gosmatriz come biscoito e qualquer rara. Saem a energia e o limite de 3 por dia. A
    rara cresce devagar porque a renda de comida segue os níveis subidos por dia: perto da beira, de 6 a 9 chamados
    por dia. O drop de comida da defesa não mudou (12% e 3% desde 11/11);
  - **a janela:** sem o limite, a pessoa varreria os graus baixos de todos os chefões toda semana (~120 prêmios grandes
    e ~70 pedras por semana na conta do administrador). O prêmio grande da semana passa a sair só no melhor, no
    seguinte e nos 2 abaixo; abaixo, só fragmentos. Repetir o melhor continua pagando o item, o pó, as moedas e a
    experiência (a regra de 24/11), mas a pedra, a relíquia e o ovo só na primeira vitória da semana;
  - **os fragmentos no ritmo de antes:** o dono não quer adiantar a Rainha das Doze. Os fragmentos de quem chamou e de
    quem ajudou só saem nos 3 primeiros chamados do dia de cada chefão, como no tempo do limite. O grau novo (ainda
    não vencido na semana, na beira do melhor) fica fora do limite e sempre dá os dele (30/11/2026, o dono: "se eu vencer
    um grau novo não pode deixar de dar os fragmentos dele"); o grau novo tem fim na semana, então a Rainha não adianta;
  - **o ovo:** 3% na primeira vitória da semana, do elemento do chefão (a Gosmatriz dá um neutro), com a raridade da
    tabela do gacha pelo grau (no L, 1,1% lendário). Vai para a reserva, como o da Ilha;
  - a Rainha das Doze continua custando 20 de energia.
- **O pó do covil segue o elevar depois do X** (30/11/2026): o pó do prêmio grande parava em 200 no X, e o elevar
  custa vezes 1 + nível ÷ 400, então o fim de jogo (a conta do administrador, nível 276, beira no L) ganhava ~944 de
  pó por dia e precisava de ~2.900 só para manter as seis peças no teto. Agora, depois do X, o pó cresce com o mesmo
  peso do elevar (`petlair.po`: 255 no XVIII, 476 no L, 821 no C). Recusada a curva de 20 por grau sem teto (1.000 no L):
  fechava o atraso dos itens em ~10 dias. Junto, a relíquia repetida para de crescer no X (10 × grau, até 100), como
  os outros fragmentos: no L dava 500, e os fragmentos pagam a fusão.
- **A fusão mais dura nos degraus de cima** (30/11/2026): a chance era 10% mais 5% por "+", e o "+" só subia, então
  perto do +18 a raridade subia sempre e o lendário saía em ~10 fusões, em linha reta. O dono pediu que o "+" pudesse
  voltar, e aprovou junto a chance pela raridade de agora: comum 30%, incomum 20%, raro 12%, épico 6%, mais 1% por
  "+" até o dobro, e o "+" volta um com 5% por "+" (até 50%). O lendário passa a ~21 fusões (p10 10, p90 33), e a
  última subida, a do épico, leva ~8 (`scripts/bichinho_fusao.py`).
- **A linhagem:** adulto 1 ponto, veterano 2, nível 100 mais 1, até 30. Cada ponto dá 1% nas forças (multiplicando as
  forças com o equipamento, na defesa e na arena) de quem nasce depois. A conta é guardada no nascimento, em `state.lineage`.
  A herança das forças do último sobe de 10% para 10% + 1% por ponto, até 25%. A herança passou a ignorar o monstrinho
  solto da reserva, que é de nível 1 e antes virava "o último".
- **A volta rápida:** o dobro de toda a experiência até 70% do maior nível que a conta já teve (`state.catchup`,
  aplicado em `_grow` pela experiência vista desde a última conta, `xp_seen`).
- **A fusão:** dois do salão (ou da reserva) viram um ovo. O filho herda:
  - o talento mais forte de cada um, no nível em que estava;
  - o elemento do mais velho;
  - 15% das forças de cada um;
  - o "+": o maior dos dois, mais um. Cada "+" dá 3% nas forças e 5% a mais de chance de a raridade subir, sobre os 10%
    de base.

  Os dois ficam no salão marcados como "virou fusão" e não entram em outra. Custa 2 cristais por estrela dos dois.
  Vem da síntese do Dragon Quest Monsters (as habilidades herdadas e o "+").

## A arena: a revanche, o porquê da derrota e os equipamentos salvos (17/11/2026)

O dono perguntou: "se eu estiver perdendo na arena, quais as opções que tenho para tentar voltar e ganhar de quem
perdi? Consigo mudar itens e build?". Ele recusou a liga nivelada, porque o esforço do farm precisa aparecer em algum
lugar.

- **A revanche** (`pet.revenge_open`): é contra o rival que venceu ele mais vezes do que perdeu.
  - Não gasta o desafio do dia. O limite de 3 por dia contra o mesmo bichinho continua.
  - A vitória vale o dobro na liga.
  - Fica marcada no registro da luta (`log.revenge`), sem coluna nova.
- **Por que perdeu** (`pet._why`, `log.why`): fala de quem perdeu, entre quem desafiou e quem foi desafiado.
  - **O jeito:** o triângulo, quando o do vencedor vence o dele.
  - **O elemento.**
  - **Os itens:** a soma do bônus nas forças, quando a do outro passa 20%.
  - **O treino:** a soma das forças, quando a do outro passa 20%.

  Junto vem o que tentar: o jeito que vence o do outro, elevar e refinar, treinar.
- **Os equipamentos salvos** (`state.loadouts`, até 3): guardam o que ele veste, com um nome, e vestem tudo de uma vez.
  O item que saiu do baú fica de fora, com aviso. Trocar de item é de graça; trocar de talento continua caro.

**A validação do que pesa (17/11/2026).** Antes de mexer na experiência e nos talentos, o dono pediu números.

- **Na arena** (`scripts/arena_balance.py`, 60 lutas cada): um bichinho de nível 60, com o kit de golpe e seis itens
  raros de nível 300, contra o mesmo bichinho sem uma das coisas.

  | O que muda | Vence |
  |---|---|
  | sem os talentos | 35% |
  | sem as escolhas únicas | 28% |
  | sem os dois | 12% |
  | sem nenhum item | 0% |
  | itens 100 níveis abaixo | 5% |
  | itens comuns no lugar dos raros | 0% |
  | itens épicos no lugar dos raros | 100% |
  | o treino focado | 50% |
  | 10 níveis a menos | 52% |

- **Na defesa** (o Katu de verdade, no Pico): o muro é 1012.

  | O que muda | Muro |
  |---|---|
  | sem os talentos e as escolhas únicas | 988 |
  | sem nenhum item | 67 |
  | itens 100 níveis abaixo | 893 |
  | o treino em dobro | 1012 |
  | 10 níveis a menos | 1012 |

- **O porquê:** o item soma nas forças `raridade × (3 + 0,5 × nível do item)` na principal, mais as extras. Com seis
  itens perto do nível 750, são uns 1.000 em cada força, contra 100 a 300 do treino.
- **Conclusão:** o item decide quase tudo. O nível do bichinho e o treino quase não pesam: a experiência só abre
  talentos e, da temporada 1 em diante, o teto do item. Os talentos e as escolhas únicas pesam na arena, mas uma
  raridade de item a mais vale mais que todos eles juntos.
- **Em aberto:** a proposta para o treino pesar está em "Em aberto".

## O farm com alvo, o cubo e a moeda com valor (17/11/2026)

- **O farm com alvo** (`petgear.favored`): a defesa e o covil de um lugar com elemento puxam, metade das vezes, o tipo
  de item da força do elemento.
  - O Vulcão (Brasa) puxa as luvas (força); a Praia (Maré), os óculos (inteligência).
  - O conjunto continua vindo do lugar. Quem quer luvas do Vulcão sabe onde ficar.
  - **Ficou de fora:** a "sorte" (o magic find) da análise, que pede uma força nova.
- **O cubo** (`petgear.cube_info`, como o Cubo Horádrico do Diablo 2): três do mesmo tipo e raridade, fora de uso,
  mais cristais de memória (1, 2, 6 e 12, pela raridade de agora), viram o primeiro na raridade seguinte.
  - O item fica no nível do mais alto dos três, com o refino e o conjunto dele.
  - O épico e o lendário ganham o efeito da raridade nova, pela semente.
  - É o ralo dos itens repetidos, e outro uso do cristal.
- **A moeda com valor:**
  - A moeda por nível da defesa para de crescer no nível 300 (`COIN_TOP`: 31 por nível, e o segurar também). Antes
    crescia sem fim: 2.900 por hora no 800, e as contas juntavam de 20 mil a 90 mil sem onde gastar.
  - O ferreiro vende do teto do item, da temporada 1 em diante. Fica mais caro e mais útil, porque o item do teto é o
    combustível do elevar.
  - `scripts/economia_bichinho.py` mostra, conta por conta (pelo número), o que cada uma guarda e o baú. O painel na
    página fica para depois.

## O item amplia o treino (17/11/2026, aprovado pelo dono)

Pela validação da seção da arena, o bônus do item nas forças engolia o treino: `raridade × (3 + 0,5 × nível)`, uns
1.000 em cada força perto do nível 750, contra 100 a 300 do treino.

- **A regra nova:** o bônus é uma porcentagem das forças treinadas, pela raridade (`petgear.PCT`): comum 10%, incomum
  15%, raro 25%, épico 40%, lendário 60%.
  - As forças extras sorteadas levam a metade.
  - O refino soma 5% disso a cada +.
  - O nível do item continua no poder, o multiplicador do golpe na defesa, preso ao teto pelo nível do bichinho.
  - O item mostra a porcentagem, e a ficha, o que ela soma nas forças dele.
- **A bateria de novo (arena):** o mesmo bichinho de nível 60 completo, em 60 lutas.

  | O que muda | Antes | Agora |
  |---|---|---|
  | sem talentos nem escolhas únicas | 12% | 0% |
  | o treino em dobro | não medido | 100% |
  | 10 níveis a menos | 52% | 33% |
  | 20 níveis a menos | não medido | 2% |
  | sem nenhum item | 0% | 3% |
  | itens comuns no lugar dos raros | 0% | 12% |
  | itens épicos no lugar dos raros | 100% | 97% |
  | itens 100 níveis abaixo | 5% | 37% |

  Agora tudo pesa: o nível, o treino, os talentos e a raridade dos itens. O nível do item quase não conta na arena,
  porque o poder entra em logaritmo.
- **Na defesa** (o Katu): o item segue mandando pelo poder, e o treino em dobro passou de 0 para uns 25 níveis de muro.
  A divisão ficou assim: a defesa (PvE) mostra o farm de itens, e a arena (PvP) mostra a build e o treino.

## Os itens únicos (17/11/2026)

O dono pediu: "os épicos precisam ser retrabalhados para cada um ser algo único mesmo, como no Diablo, até
visualmente; pense em como eles ajudariam cada elemento, cada build, em contextos diferentes: PvE, PvM e PvP".

- **O lendário que cai é um único** (`petunique.py`). O dono esclareceu no mesmo dia que "épico" queria dizer o
  item da raridade mais alta: é o lendário (0,15% de chance). A primeira versão fazia do épico o único e do lendário um
  "ancestral", e não chegou a dar nenhum item antes da correção.
  - Cada um tem nome, história, cores, desenho e a marca do elemento no ícone, com moldura na cor dos únicos.
  - As cores vão para o corpo do bichinho.
  - Os números do catálogo valem vezes 1,5, a força de lendário (`STRENGTH`).
  - O épico segue com os efeitos gerais (`EFFECTS`).
  - Os lendários de antes guardam o efeito de antes. Trocar o efeito (3 cristais) leva um lendário ao outro único do
    tipo dele (e o de antes vira um único); num épico, sorteia outro efeito de épico.
  - O cubo do épico para o lendário dá um único.
- **O efeito em camadas:**
  - o de sempre;
  - o do contexto: `pve`, a defesa dos lugares, contra as levas; `pvm`, o chefão de evento e o covil; `pvp`, a arena;
  - a ressonância, no bichinho do elemento do item.

  É o que faz o equipamento salvo valer: um único bom contra os chefões pode ser fraco na arena. O contexto chega pelo
  `kit` (`ctx`). A defesa usa `pve`; o chefão de evento monta um time `pvm` quando aparece; o covil usa `pvm`; a arena,
  `pvp`.
- **O catálogo inicial:** doze únicos, dois de cada elemento, dois de cada lugar do corpo e quatro de cada jeito. Na
  queda, o do elemento da pedra sai três vezes em cinco. A lista cresce com o tempo; um único lançado nunca muda,
  porque o efeito fica gravado no item.

Os números da tabela são os do catálogo; no item, valem vezes 1,5.

| Único | Lugar | Elemento | Jeito | Sempre | Por contexto | Ressonância |
|---|---|---|---|---|---|---|
| Punhos de Magma | Luvas | Brasa | golpe | +12% dano do golpe, +10% do golpe em sangria | chefões: +15% dano do golpe · arena: +25% dano do crítico | +30% força dos elementos |
| Coroa das Cinzas | Elmo | Brasa | arcano | +15% dano do poder, +10% área do poder | defesa: +12% chance de o poder ecoar · chefões: +10% dano do poder | +10% dano do poder |
| Monóculo do Fundo do Mar | Óculos | Maré | arcano | o poder vem 1 golpe antes, +15% força dos elementos, +15% dano do poder (desde 02/12/2026) | defesa: +20% lentidão · arena: +12% gelo em quem bate | +15% força dos elementos |
| Capa do Kraken | Lenço | Maré | tanque | +6% do golpe segurado, +20% lentidão | defesa: +2 vidas do cristal · arena: +15% gelo em quem bate | +10% vida |
| Coração da Raiz Antiga | Amuleto | Folha | tanque | +0,4% da vida de volta por segundo, +10% vida | chefões: +8% do golpe segurado · arena: +10% do golpe devolvido | +0,2% da vida de volta por segundo |
| Sandálias do Vento Verde | Botas | Folha | golpe | +10% golpes mais rápidos, +10% alcance | defesa: +10% área do poder · arena: +10% chance de golpe duplo | +5% golpes mais rápidos |
| Grevas do Trovão | Botas | Raio | golpe | +15% golpes mais rápidos | defesa: o raio salta em mais 1 · arena: +6% chance de crítico, +6% chance de golpe duplo | o raio salta em mais 1 |
| Olho da Tempestade | Óculos | Raio | arcano | +12% chance de o poder ecoar, +10% área do poder | chefões: +20% dano do poder · arena: o poder vem 1 golpe antes, +20% dano do poder (desde 02/12/2026) | +5% chance de o poder ecoar |
| Véu da Lua sem Nome | Lenço | Sombra | golpe | +6% chance de crítico, +25% dano do crítico | chefões: +15% do golpe em sangria · arena: +20% de chance de quebrar a concentração de quem leva o golpe | +4% chance de crítico |
| Medalha do Eclipse | Amuleto | Sombra | arcano | +4% do dano em vida, +10% dano do poder | defesa: +10% chance de o poder ecoar · arena: +4% do dano em vida | +2% do dano em vida |
| Elmo da Montanha | Elmo | Rocha | tanque | +8% do golpe segurado, +10% vida | defesa: puxa os monstrinhos para si, +2 vidas do cristal · chefões: +5% do golpe segurado · arena: +12% do golpe devolvido | +4% do golpe segurado |
| Braçadeiras do Golem | Luvas | Rocha | tanque | +12% do golpe devolvido, +6% dano do golpe | chefões: +10% do golpe devolvido · arena: +5% do golpe segurado | +5% do golpe devolvido |

## Os únicos que mudam o jeito de lutar (02/12/2026)

O dono pediu mais lendários: a troca do efeito (3 cristais) só alternava entre os dois únicos do tipo, e nenhum tipo
tinha os três jeitos (os óculos eram arcano e arcano; ele tem um óculos e queria ir para o golpe). Depois mudou a
direção: "não quero só mais números, quero itens que mudem a forma de jogar" (o poder com crítico, bater pela defesa,
refletir o poder). E decidiu: nada de mexer no equilíbrio direto (as regras de cada jeito, os talentos, os números
gerais); o reequilíbrio dos jeitos vem pelos únicos novos, sem nenhum passar dos mais fortes de hoje (a Medalha do
Eclipse e o Coração da Raiz Antiga, que ficam como estão); os dois óculos de arcano ficam mais fortes; a troca continua
um sorteio entre os outros únicos do tipo, nunca o atual.

- **Oito únicos novos** (`petunique.NEW`): cada tipo fica com os três jeitos; os óculos e as botas, com quatro. São 20:
  6 de tanque, 7 de golpe, 7 de arcano; 3 ou 4 de cada elemento. Os nomes saem dos chefões e lugares que ainda não tinham
  único (`docs/bichinho-lore/itens/unicos.md`).
- **Cada um com uma regra** (a escada: estender; nenhum sistema novo). As chaves novas ficam em `petpower.ITEM_RULES`
  e chegam à luta como as da árvore (`COMBAT_MODS`):
  - `pierce` (Óculos do Grifo): o crítico atravessa a defesa, a guarda e os espinhos. Amplia o `CRIT_PIERCE` da defesa.
    A medida mostrou que o golpe perde do tanque pelos espinhos (sem eles, o golpe vence 57%; sem a defesa, 3%), por isso
    o crítico que atravessa passa também por eles;
  - `reflect` (Viseira do Abismo): os espinhos do poder (uma parte volta a quem soltou);
  - `spell_crit` (Luvas do Tremor): o poder acerta crítico, com uma parte da chance do golpe e o dano do crítico;
  - `def_dmg` (Gorro da Geleira), `vel_armor` (Botas da Carapaça) e `vel_spell` (Sandálias da Maré Cheia): uma força
    conta como outra, na fórmula do lutador;
  - `far_spell` (Cachecol de Musgo, a ideia do dono de jogar de longe): o poder bate mais na ponta do alcance e menos
    colado, a conta da Mira de longe (`pettalents.ranged`) levada ao poder. O Cachecol também alcança mais;
  - o revide (`riposte`, Colar de Lascas) e a cura pelo poder (`spell_heal`, Cachecol) vêm da árvore, sem código novo.
- **Os óculos de arcano mais fortes:** o Monóculo do Fundo do Mar ganha +15% de dano do poder (sempre), e o Olho da
  Tempestade, +20% na arena. Eles venciam menos que o mesmo bichinho sem eles (44% e 40%), porque o poder adiantado sai
  mais fraco (`FREQ_K`). É a exceção a "um único nunca muda": só para fortalecer, a pedido do dono. Os outros itens que
  já caíram não mudam.
- **A medida** (`scripts/bichinho_unicos.py`; nível 60, itens épicos do 280, as mesmas forças nos três jeitos, 200 lutas
  por linha):
  - o triângulo sem único: o tanque vence o golpe 98% e o arcano 60%; o golpe vence o arcano 56%; o arcano vence o
    tanque 39% e o golpe 42%. O golpe perde do tanque em 99% das lutas, com qualquer único de hoje (o melhor, os Punhos,
    13%);
  - com os novos, no jeito deles (contra os outros dois, sem único): o golpe com o Óculos do Grifo vence o tanque 36%
    (+35) e o arcano 62%; com o Gorro, 8% e 77%; com o Colar, 4% e 69%. O arcano com as Luvas do Tremor, 72% e 70%;
    com as Sandálias, 74% e 68%; com o Cachecol, 78% e 54%. O tanque com a Viseira vence o arcano 80%; com as Botas, 68%.
    O maior ganho de um novo é +39 (o Cachecol contra o tanque), abaixo da Raiz (+38 contra o arcano, de 60% para 98%) e
    da Medalha (+39 contra o tanque); os de hoje seguem iguais;
  - no espelho (contra o mesmo bichinho sem o efeito): os novos de 60% a 78% (mediana 72%), os de hoje de 55% a 100%
    (73%). O Monóculo foi de 44% para 58% e o Olho, de 40% para 65%;
  - o "bater pela defesa" não vira a build que vence tudo: no tanque, o Gorro vence o arcano 74% (o Elmo da Montanha,
    78%);
  - o arcano de longe: com o Olho de águia no lugar da Vastidão e o Cachecol, vence o tanque 56% e o golpe 40% (sem o
    Cachecol, 26% e 27%). O alcance sozinho piora o arcano na arena de hoje (mais 20% de alcance: de 40% para 20%),
    porque ele recua para manter a distância e bate de costas; por isso o Cachecol leva o poder de longe junto;
  - o muro: nenhum único, novo ou de hoje, mexe mais que 4% (o item pesa pelo nível e pela raridade, não pelo efeito).
- **A troca do efeito** segue o sorteio entre os outros únicos do tipo, nunca o atual: agora entre dois ou três.
- **O que ficou de fora:** o contexto dos chefões (`pvm`) não foi medido; o golpe ainda perde do tanque sem o Grifo
  (é a regra de cada jeito, que o dono não quis mexer).

## O dia de vida é raro: a iguaria (17/11/2026)

O dono: "sobe o valor da iguaria para algo extremamente caro; subir dia de vida do monstro precisa ser muito raro".

- **O preço:** a iguaria passa de 150 para 50 mil moedas na feira. As contas guardam de 20 mil a 90 mil, e a renda da
  defesa parou de crescer no nível 300.
- **As fontes de graça quase fecham.** A regra que guia isso: o dia de vida é raro, e o preço sozinho não o faria raro.
  - A pipeline com carta rara dava sempre uma iguaria; agora dá com 5% (`IGUARIA_FIND`, num sorteio à parte, que não
    mexe na sorte do resto).
  - As Ruínas trocaram a iguaria pelo mel.
  - O item do rancho que fabrica a comida rara dava iguaria ao bichinho sem elemento; agora dá o açaí.
- **O guloso não come sozinho** o que dá dia de vida.
- **As outras fontes de dia de vida:** o néctar (raro e decrescente) e a raridade no nascimento. Nada mais dá dia.

## A energia e a saúde; a mochila (17/11/2026)

O dono: "a energia é muito poderosa: deixa você treinar infinito, dá nível infinito e uma bola de neve difícil de
controlar; foi por isso que coloquei tanto contra no energético, mas, se houver outros recursos abundantes ou de fácil
acesso, nada adianta".

- **As fontes de energia antes:**
  - **A natural:** enche em 16 h acordado e 6 h dormindo. A cama, a rede e a nuvem do rancho juntas passavam de
    2,5× mais depressa.
  - **O guaraná:** 35 moedas no boticário, sem limite, numa conta com 20 mil a 90 mil moedas. Mais um por pipeline e
    5% por nível da defesa (perto de 2 por hora subindo).
  - **O açaí:** enchia tudo sem contar no pique. Saía em 35% dos chefões da defesa e em 35% das pipelines com carta rara.
- **As mudanças:**
  - **O pique cobra:** o guaraná tira 6 de saúde e o açaí 12, vezes até 2 pelo pique gasto, e o açaí agora conta no
    pique. Com a saúde abaixo de 20, o energético tira um dia de vida, e a página pergunta antes.
  - **O boticário:** vende 3 guaranás por dia, cada um o dobro do anterior (35, 70, 140).
  - **As quedas:** o guaraná na defesa caiu de 5% para 1% por nível; o açaí, de 35% para 10% no chefão e na pipeline.
  - **O rancho:** soma no máximo 60% mais depressa no descanso (`REST_MAX`). O item do rancho que fabrica a comida rara
    dá o bolo ao bichinho sem elemento, em vez do açaí.
- **A saúde em faixas** (`HEALTH_BANDS`):
  - **Bem** (70 ou mais): nada.
  - **Abatido** (30 a 69): 25% menos experiência e 10% menos força na luta e na defesa.
  - **Doente** (abaixo de 30): metade da experiência, a defesa pela metade e não luta.
  - Desde 25/12/2026, nada disso vale num evento (a seção "Num evento, ele luta inteiro").

  A experiência é contada em `_grow`, junto da volta rápida. A página mostra a faixa embaixo das barras.
- **A mochila:** a Ficha (Itens) mostra os recursos (moedas, pó, pedras, cristais, néctar, fragmentos, cápsulas), cada
  um com de onde vem e para que serve. O dono perguntou onde ver as pedras: antes, só no topo do baú.

## A feira que cresce (17/11/2026)

O dono: "o ferreiro está inútil; os níveis da loja precisam ter limite pelo nível do personagem, e os últimos precisam
ter chance, mesmo pequena, real de vir algo bom, como o gamble do Diablo". A proposta está em
`docs/bichinho-feira-rancho-dex.md`; o código, em `petshop.py`.

- **O nível de cada barraca** (a quitanda, o boticário e o ferreiro): de 1 a 10, da conta (`pet_mats`, `loja:<barraca>`).
  - **O custo:** sobe com moedas (de 5 mil no 2 a 360 mil no 10) e um material. O ferreiro pede pó (15 × n²), a
    quitanda comidas raras (n − 1) e o boticário remédios (2n).
  - **O teto:** um nível de barraca a cada 15 níveis do bichinho de agora (`cap`). O de nível 5 não passa do 1, mesmo
    com recursos sobrando.
  - **As referências:** os artesãos do Diablo 3, que sobem com ouro e páginas e são da conta, e o Moonlighter.
- **O ferreiro:**
  - o estoque passa de 4 para 8 itens, e o épico de 2% para perto de 13%;
  - a encomenda (nível 3, o tipo; nível 5, também a pedra): uma por dia, pelo dobro;
  - a pedra de proteção (nível 7): uma por semana, 25 mil moedas. É a terceira fonte dela;
  - a aposta (nível 8 a 10, como a Kadala do Diablo 3): às cegas, do tipo escolhido, por 15 mil + 40 × o teto. Tem 10%
    a 20% de épico e 0,5% a 2% de lendário, que é um único. Três por dia.
- **A quitanda:** a comida rara de cada elemento (nível 5) e o bolo (nível 8), uma de cada por dia.
- **O boticário:** o remédio forte (+80 de saúde, nível 3) e o tônico (saúde e alegria, nível 5). O guaraná continua
  em 3 por dia, sem crescer com o nível, porque a energia é o que mais rende. O elixir da proposta ficou de fora pelo
  mesmo motivo.

## Os moradores do rancho e os itens refeitos para eles (17/11/2026)

O dono: "e se os monstrinhos da reserva ficassem no rancho? Lá os dias não contam, e ao menos eles iam ganhando algo".
E depois: "no rancho tem uns itens; pode refazer eles para fazer sentido agora com os moradores, para ter mais
sinergia, por exemplo dar experiência, mesmo que devagar, para eles".

- **As vagas** (`petranch.RESIDENTS`): 3 da reserva moram no rancho. O rancho com mais lugares abre mais uma vaga por
  lugar, até 5. Eles continuam congelados na idade.
- **O ofício pelo elemento** (`JOBS`):

  | Elemento | Ofício | Rende por dia |
  |---|---|---|
  | Brasa | Forja | 6 de pó |
  | Rocha | Pedreira | 4 de pó; às vezes uma pedra de proteção (1%) |
  | Maré | Pesca | 2 algas; às vezes a alga-lunar |
  | Folha | Horta | 2 frutas; às vezes a comida rara |
  | Raio | Usina | 400 moedas |
  | Sombra | Garimpo | 1 fragmento de relíquia |
  | Sem elemento | Faz-tudo | 2 biscoitos |

  O quanto rende sobe 25% por estrela da raridade. **O Raio não faz guaraná**, porque a energia é o que mais rende e
  precisa continuar escassa.
- **O sustento:** cada morador come uma comida comum da sacola do ativo por dia (o biscoito e as do elemento; nunca a
  rara, o remédio ou o pique). Sem comida, ele para, e o diário conta.
- **A experiência:** 30 por dia, até 10 níveis abaixo do ativo (`RES_GAP`). Quem volta da reserva não fica tão para
  trás.
- **Os itens do rancho refeitos:** cada um ganha um efeito para os moradores (`res`), além do que já fazia pelo ativo.
  - A cama, a rede e a nuvem: eles trabalham mais depressa.
  - O comedouro e o forno: eles comem menos.
  - A bola, os brinquedos, o balanço, a música, a fonte, a juventude, o observatório e, mais que todos, o boneco de
    treino: mais experiência para eles.
  - As ervas, a horta e o pomar: trabalham mais depressa.
  - O item de cada elemento: o morador daquele elemento rende 50% a 100% mais.

## O Monstrodex (17/11/2026)

O dono: "e o álbum dos monstrinhos, como funciona? Poderíamos ter algo como um Pokédex". O código está em `petdex.py`.

- **As espécies:** o corpo (9) e o elemento (os 6 e o sem elemento) dão 63. A espécie é **vista** quando um bichinho
  dela está numa conta que a pessoa vê, e **criada** quando ela teve um dela, em qualquer tempo.
- **A pesquisa** (1 a 5, como o Pokémon Legends: Arceus): criar, jovem, adulto, veterano, e a forma rara ou o
  brilhante.
- **Os marcos**, pelas criadas, pagos uma vez (`pet_mats`, `dex:<marco>`):
  - 25%: 10 cristais;
  - 50%: 5 cápsulas;
  - 75%: uma vaga a mais de morador;
  - 100%: o amuleto brilhante, uma segunda chance de brilhante no gacha das pipelines.
- **A página:** a aba Mais → Álbum mostra a grade (uma linha por corpo, uma coluna por elemento), com o desenho só das
  criadas, e embaixo as formas raras de sempre.
- **Ficou para depois:** os monstrinhos selvagens da defesa no registro, o progresso no perfil e no feed, e as espécies
  novas com o calendário das cartas.

## Em aberto (do dono)


- A revisão do termo e da política por um advogado.
- **Os monstrinhos de cada lugar do vale** (16/11/2026, o dono: "tornar únicos os monstros e as levas, cada um diferente
  por região e fisicamente diferente"): o jeito de agir continua o do tipo (`MONSTERS`, para não mexer no equilíbrio), e
  cada lugar do vale tem a sua espécie de cada tipo (`SPECIES`), com nome e corpo de lá: no Vulcão o Magmazinho, o
  Besouro-de-obsidiana e o Tatu-de-basalto; na Praia a Água-viva, o Caranguejo e a Tartaruga; no Bosque a Joaninha, a
  Mariposa e o Ouriço; no Pico a Coruja-das-neves e o Iéti-mirim; na Gruta o Morcego-cego e o Besouro-ametista; na
  Pedreira o Morcego-mineiro e o Besouro-escavador. A Praça e o Forte ficam com os de sempre, e a fronteira já tinha os
  dela. As levas de cada lugar puxam para os tipos de lá (`WAVES`): o Vulcão traz mais casca grossa, a Praia mais
  caramujos e gaivotas, o Bosque mais o que se divide e o que cura, a Gruta mais o que desvia.

## Cada lugar é a fonte de uma peça (18/11/2026, aprovado pelo dono)

O dono: "fazer os drops de cada lugar ser mais diferente e fazer as pessoas rodar mais por outros lugares", com a bota
caindo mais num lugar e os outros tipos menos ali, "assim faria as pessoas ter que mudar de mapas e upar neles".

- **O que estava acontecendo** (o banco de 18/11): o farm com alvo de 17/11 já puxava o tipo do lugar (56% dos itens),
  mas o elevar aceitava combustível de qualquer tipo. As quatro contas que jogam têm o Pico como o recorde mais alto, e
  três vestem quase tudo de lá. O muro do mesmo bichinho é parecido em todo o vale (1.344 a 1.395): o Pico não é mais
  fácil, é só onde cada um começou a empurrar.
- **A regra nova (a opção B da análise):**
  - o lugar com elemento puxa o tipo dele três quartos das vezes (`petgear.FAVOR` de 0,5 para 0,75): 79% do tipo
    puxado e 4% de cada outro;
  - o elevar só aceita combustível do mesmo tipo (`petgear.fuel`), como o cubo já pedia. As botas pedem botas, e o
    lugar delas;
  - a página diz no mapa o que cai mais em cada lugar, e o baú diz onde cai o combustível que falta (`petgear.pulled_by`).
- **O que a régua mostra** (`scripts/bichinho_drops.py`; o regime depois da subida, 3,5 itens por dia, o teto subindo 55
  por dia): quem fica num lugar só perde uns 61 níveis de muro (uns 4%), e quem roda, 15. Antes, os dois perdiam 3.
- **As escolhas que ficam:** o conjunto de seis peças de um lugar ainda sai (4% de cada outro tipo), mas pede ficar. É a
  escolha entre o conjunto (ficar) e a melhor peça de cada lugar (rodar).
- **Recusadas:** só o número (0,75 sem mexer no elevar), que não muda o nível; e 0,85, que deixava o conjunto de seis
  quase impossível.
- **Sem conversão:** os itens de hoje ficam como estão. Vale para todo mundo na estreia da temporada 1 (23/11), quando a
  defesa zera.
- **Fica como estava:** a Praça e o Forte, sem elemento, continuam dando de tudo (são os lugares gerais).

## O refazer sem a pedra (18/11/2026, pedido do dono)

O dono: "o reset de talentos tá caro, pode tirar a pedra e diminuir um pouco do pó mas aumenta um pouco do gold".

- **A regra nova** (`pet.RESPEC`): 650 moedas e 2,5 de pó por nível (eram 500 e 3), sem a pedra de proteção (era uma, e
  dobrava). O dobro a cada refazer do mesmo bichinho fica.
- **No nível 80, o primeiro refazer:** 52 mil moedas e 200 de pó (era 40 mil, 240 de pó e uma pedra). O segundo, 104 mil
  e 400.
- **Por quê assim:** a pedra só cai em 5% dos chefões e as contas guardam de 3 a 17. Ela segurava o refazer mais que o
  pó. A moeda sobra (de 18 mil a 145 mil por conta, em 18/11), então subir a moeda pesa pouco e dá um ralo para ela.
- **O que muda para quem guarda pouco:** a conta de nível 40, com 18 mil moedas, precisava de 20 mil e agora precisa de
  26 mil. Para ela, o custo subiu, porque quem falta é a moeda.

## O açaí no boticário (18/11/2026, pedido do dono)

O dono: "na parte da feira coloca açaí pra vender de forma controlada e só conforme for upando o feirante".

- **A auditoria da energia antes** (a trava da energia escassa): o sono enche a barra em 6 h (16 h acordado); o boticário
  vende 3 guaranás por dia, cada um o dobro do anterior (até 105 de energia); o açaí (100) cai em 10% dos chefões da
  defesa e das pipelines com carta rara. As contas já guardavam de 3 a 85 açaís e de 21 a 99 guaranás: o freio de hoje é
  o pique e a saúde que cada energético tira, não a falta dele.
- **A regra (a opção "dentro do limite", escolhida pelo dono):**
  - o boticário no nível 6 vende um açaí por dia, e no nível 9, dois (`petshop.ACAI_DAY`), por 4.000 moedas
    (`ACAI_PRICE`), dobrando como o guaraná pelos energéticos já comprados no dia;
  - o açaí entra nos 3 energéticos do dia (`pet.BOOST_DAY`): quem o compra leva um guaraná a menos;
  - o máximo de energia da loja por dia vai de 105 para 170 no nível 6 e 235 no 9.
- **Recusadas:** o açaí além do limite (até 305 por dia, o dobro da loja de hoje) e não vender agora.
- **A página** passa a mostrar o preço de hoje de cada energético (o dobro a cada um comprado), e não só o primeiro.

## A luta da arena sem energia (18/11/2026, pedido do dono)

O dono: "tira o gasto de energia pra desafiar alguém ou pra se locomover entre lugares, tá chatão".

- **A arena:** desafiar não gasta mais energia (eram 15 por luta). O limite são as 5 lutas do dia (`pet.BATTLES_DAY`) e
  as 3 contra o mesmo bichinho; o sono e a saúde baixa ainda barram.
- **A auditoria da energia:** sobram até 75 de energia por dia (5 lutas × 15), uns 5 treinos a mais para quem luta todo
  dia. É menos que um açaí (100).
- **Ir de um lugar a outro já não gastava energia** (desde a feira virar lugar). O que gasta energia fora do treino e
  da brincadeira são o covil (`petlair.ENERGY`) e as expedições (`pet.TRIPS`), que ficam como estão.

## O treinador do campo: validar o ataque e a defesa (19/11/2026, pedido do dono)

O dono: "na parte de treino, vai ter dois botões, validar ataque e validar defesa; ambos levam pro campo de treinamento,
e lá vai ter um personagem fake que é seu treinador, e ele vai te atacar ou receber os ataques, e enquanto isso os dados
coletados vão aparecer na parte inferior: tps, quantos críticos saiu, dano arcano, dano do golpe, uma coleta geral".

- **O degrau da escada: recontextualizar.** A rodada é a luta da arena (`petarena.brawl`, com as regras de lá e o tempo
  do campo), num lutador que faz o que o treino manda: sem a rede (`puppet`), parado (`still`) ou sem bater
  (`passive`). Nada de motor novo; o "tps" virou o DPS (o dano por segundo).
- **No ataque,** o treinador segura o saco por 30 s: não bate, não anda e não cai. **Na defesa,** ele joga as bolas e
  solta o poder, e o bichinho só se defende (a rede dele ainda escolhe guardar, recuar ou encarar); se ele cai, a
  rodada acaba ali.
- **O treinador é do tamanho dele:** em cada força, a média das forças do bichinho (sem o equipamento), sem talentos,
  sem itens e sem elemento. Trocar talentos ou itens deixa o treinador igual, então a comparação entre duas builds vale;
  treinar as forças o faz crescer junto. A referência fixa por nível foi descartada porque as forças de verdade variam
  demais com o treino (no nível 50, de 134 a 635).
- **O nome e a identidade:** o Professor Apito, no jeito de quem atende na feira (o nome do que usa no ofício; "professor"
  é como se chama o técnico no futebol). Ele lutou dos dois lados da arena, nasceu sem elemento e luta do tamanho do
  aluno, sem truques (a lore em `docs/bichinho-lore/personagens/professor-apito.md`). Trocar o nome é do dono.
- **Não gasta nem rende nada:** sem energia, experiência, moedas ou objetivo, e a rede não aprende. Ir até o campo é
  como no treino (não gasta energia, e a defesa de onde ele estava para). Cada rodada é outra amostra; a mesma hora dá a
  mesma rodada.
- **Medido em 19/11/2026** (nível 60, Brasa, com os itens raros de 60, os kits de `scripts/arena_balance.py`): no
  ataque, o equilibrado faz 41 de DPS, o de golpe 210 e o arcano 143; na defesa, o equilibrado cai aos 24 s e o de golpe
  aos 16 s, e o tanque segura 60% do golpe e aguenta os 30 s com 70% da vida.

## A temporada 1 e o teto do item, adiados (18/11/2026, decisão do dono)

O dono: "tô mais preocupado com essa zerada de defesa e seja lá o que mais vai zerar; o jogo ainda tá em fase de
análise, e início de temporada costuma ser danoso nessa fase".

- **O que viraria em 23/11/2026:**
  - a defesa voltaria ao nível 1 em todos os lugares (os recordes eram de 216 a 1.258), com a essência de +64% a +77%
    em troca, uns 7 a 8 níveis de muro;
  - começaria o teto do item (5 × o nível do bichinho). As três contas que mais jogam vestem itens de 400 a 1.240, com
    o teto perto de 400 a 530: nenhum item novo passaria do que elas vestem por semanas, e o elevar (agora do mesmo tipo)
    também não ajudaria.
- **A decisão:** adiar as duas, sem data (`petdefense.SEASON1` e `petgear.CAP_FROM` são `None`). A pré-temporada
  continua, nada zera, e a página diz que a temporada 1 começa quando o jogo sair da fase de testes, com uma semana de
  aviso.
- **Recusadas:** adiar só o zerar (o teto sozinho parava o equipamento de quem joga mais) e manter 23/11.
- **Para marcar depois:** pôr a data nas duas constantes, de preferência numa segunda à meia-noite, e avisar uma semana
  antes. O teto e a temporada foram pensados para começar juntos.

## Sem temporada: a vida é o arco, e o teto do item liga (19/11/2026, decisão do dono)

O dono: "não acho que precisamos de sistema de temporada, acho que precisamos de sistema de objetivo. Os bichos já
morrem, o jogador já vai resetar sozinho, cada um no seu tempo; o teto de lvl do bichinho já existe, é o quanto ele
conseguir subir durante a vida útil dele".

- **A temporada sai** (o reset da defesa a cada 4 semanas e a essência): nunca começou, e ninguém tinha essência nem
  recorde guardado (medido em 19/11). A coluna `season` e a tabela `pet_seasons` ficam no banco, paradas.
- **O teto do item liga** (`petgear.CAP_FROM` = 19/11/2026): o item novo nasce até 5 × o nível do bichinho, venha de
  onde vier. O que já foi achado fica como está.
- **O baú continua da conta:** o bichinho novo veste os itens altos do anterior. O dono: "não acho um problema o novo
  personagem vir mais forte devido ao esforço do anterior"; se o nível passar a crescer sem fim por isso, a resposta
  pensada é um teto pelo anterior (o nível dele + X), não agora.
- **No lugar, os objetivos** (`docs/bichinho-objetivos.md`, a opção A, aprovada): hoje, a semana e a vida dele, com os
  objetivos da vida somando cristais na despedida.

## O teto do item em 12 vezes o nível (19/11/2026, pedido do dono)

O dono: "o teto do item próximo à dimensão que hoje já está: meu personagem tem item de nível X e eu estou no nível Y,
então o teto é algo próximo dessa diferença em vezes, senão vai gerar um stale muito forte".

- **A medida** (19/11, banco só leitura): os bichinhos vestem o maior item em 8,0 a 11,6 vezes o nível deles (a mediana
  dos itens, 6,1 a 10,2 vezes), e o recorde da defesa fica em 8 a 16 vezes.
- **O número:** `petgear.CAP_K` de 5 para 12. Todo bichinho tem espaço para achar item melhor do que veste (o de nível
  109, com itens até 1.240, acha até 1.308). Com o 5, o teto ficava em metade do que eles vestem, e nenhum item novo
  servia.
- **O ferreiro** vende perto do teto: um raro no nível 1.300 custa umas 32 mil moedas, que sobram nas contas. É o ralo da
  moeda que a decisão de 17/11 previa.

## Os objetivos e a despedida como estratégia (19/11/2026, aprovados pelo dono)

O dono escolheu a opção A dos objetivos (`docs/bichinho-objetivos.md`) e da despedida (`docs/bichinho-despedida.md`):
"a mecânica de morte do bicho deve fazer parte do jogo e não como coisa ruim; quero que seja até uma estratégia válida".

- **Os objetivos** (`petgoals`): três de hoje (150 moedas e 10 de experiência cada), três da semana (30 de pó cada, e uma
  pedra pelos três) e dez marcos da vida, marcados com a hora. Contam as ações que já existem: treinar, cuidar, lutar,
  vencer, o covil e as pipelines. Nenhum paga energia.
- **A despedida:** cada marco da vida soma 2 cristais aos da raridade e do nível; o próximo bichinho escolhe um talento
  do último que se foi (a lembrança, até três opções, os mais recentes); a volta rápida vai até 70% do nível do último
  que se foi (era o maior da conta), ou 85% se ele cumpriu os dez marcos.
- **O ovo da despedida espera a medida:** o dono: "coloca eles, medimos e depois vemos quantos precisa para gerar um ovo".
  A régua é `scripts/bichinho_objetivos.py`.
- **Os itens que dão vida** ficam sem limite por enquanto, como o dono pediu.

## O remédio caro e pouco, o guaraná mais caro e o objetivo do dia maior (19/11/2026, pedido do dono)

O dono: "coisas que dão energia precisam tirar saúde, para evitar treino infinito; o remédio devolve saúde, mas tira
alegria, e a alegria se resolve fácil (o bolo, o carinho), e até aí não me importo. O problema é ter remédio a fácil custo
e fácil acesso, assim como ter itens de energia a fácil custo e fácil acesso".

- **O que estava quebrado:** o remédio (40 de saúde) custava 45 moedas, e um guaraná tira de 6 a 12 de saúde: um
  remédio pagava de 3 a 6 guaranás, e a moeda sobra (de 20 mil a 66 mil por conta). A trava da energia (o energético
  cobra saúde) não cobrava nada.
- **Os remédios:** o remédio de 45 para 600 moedas, o forte de 400 para 1.500, o tônico de 900 para 2.000. O boticário
  vende 2 por dia (`pet.MED_DAY`, os três juntos), cada um o dobro do anterior, como o guaraná.
- **O guaraná:** de 35 para 300 moedas (300, 600 e 1.200 no dia), ainda 3 por dia.
- **O estoque de hoje fica** (as contas guardam de 2 a 167 remédios e de 24 a 98 guaranás): a regra nova pesa quando ele
  acabar. Tirar o que já foi comprado seria uma volta, e as voltas são caras.
- **O objetivo do dia:** de 150 para 250 moedas cada, e 1.000 a mais pelos três (`petgoals.DAY_BONUS`).
- **Fica para a conversa da feira** (o dono: "o mercado nós vamos trabalhar lá"): o canteiro de ervas do rancho, que
  colhe remédio sozinho, e o boticário, que pede remédios para subir de nível.

## O elevar paga pelos níveis que ganha (19/11/2026, pedido do dono)

- **O problema:** "após farmar algumas horas eu consigo atualizar todos os meus itens pro lvl mais alto e ainda sobra pó".
  O pó do elevar era o `PO_COST` vezes (1 + o ganho ÷ 100): subir 50 ou 1.400 níveis custava quase o mesmo. As seis
  peças épicas do dono iam do nível 90 ao teto (1.548) por 720 de pó, e o covil até o grau V dá 3.600 por semana
  (`scripts/bichinho_po.py`). O dono tinha 1.889 de pó guardado.
- **O degrau:** ajustar um número. Nada novo: o ralo do pó que sobra já existe (o elevar, e depois o refino).
- **A regra:** o `PO_COST` da raridade a cada 20 níveis ganhos (`petgear.ELEVATE_STEP`). As seis épicas até o teto:
  3.504 de pó (0,9 semana do covil); acompanhar o teto (+55 por dia): 144 de pó por dia, perto de 30% do covil. As
  seis lendárias pedem o dobro. O salto pequeno custa o mesmo de antes. As moedas não mudaram (sobram).
- **Recusadas:** a cada 10 níveis (7.008 até o teto, 1,8 semana: o elevar comia mais da metade do covil e o refino ficava
  sem pó); cortar o pó do covil ou do desmanche, que deixaria o refino e o refazer (que o dono já achou caros) mais
  difíceis junto.
- **Quem já joga:** nada a converter. O item que já subiu fica onde está; a regra vale para o próximo elevar.
- **Segunda dose (19/11/2026, mesmo dia):** o dono disse que o aumento "não refletiu": o salto curto (100 a 160 níveis) ainda
  custava 32 a 40 de pó, 2% dos 1.889 que ele guardava, porque o custo só olhava os níveis ganhos. Agora o pó é vezes
  (1 + nível de chegada ÷ 400), até 2,5 (`petgear.elevate_po`, `ELEVATE_SCALE`, `ELEVATE_MAX_MULT`). O salto de 100 níveis
  da peça épica passa de 40 para 100 de pó do nível 600 em diante. Até o teto, as seis épicas: 8.760 de pó (2,2 semanas
  de covil); acompanhar o teto: 360 por dia (o extremo, de quem vence todo o covil). Recusado o 3 de teto (432 por dia,
  84% do covil por dia: o refino ficaria sem pó). Conferir na rodada de 26/11 se o pó ainda sobra.

- **Terceira dose (19/11/2026, à noite):** "continua barato subir lvl de item em pó e moeda". O épico do dono subia do
  1.490 ao 1.560 (o poder vezes 59) por 80 de pó (4% dos 1.842 que ele guardava) e 420 moedas (0,5% das 87.657). O peso
  de 2,5 travava do nível 600 em diante, e o dono já está no 1.560. **O degrau:** ajustar um número e ligar o que existe.
  - O pó: o peso do nível de chegada perdeu o teto (`ELEVATE_MAX_MULT` saiu): no 1.560 é 4,9. O mesmo salto: 80 → 157 de
    pó; o lendário do 1.250 ao 1.560: 600 → 1.176.
  - As moedas: o que o ferreiro cobraria a mais pelo item no nível de chegada (`petgear.price`), mais a base. O mesmo
    salto: 420 → 2.752 moedas.
  - O efeito: acompanhar o teto com as seis épicas passa a pedir ~700 de pó por dia, mais que o covil dá (~514). Ninguém
    mantém as seis no teto: escolhe as que importam. Era o que a segunda dose recusou (o 3 de teto); o dono pediu mais
    caro de novo. Se o refino ficar sem pó, o ajuste é o `ELEVATE_SCALE` (400 → 600 deixa no 1.560 o peso 3,6).

- **O desconto pela raridade (19/11/2026, logo depois):** o dono: o custo novo "tá bom pra itens de raridade máxima",
  e "diminuir de leve pro roxo, bastante pros azul e as verdes/brancas". O pó e as moedas do elevar ganham um peso pela
  raridade (`petgear.ELEVATE_RARITY`): lendário 1, épico 0,75, raro, incomum e comum 0,5. O refino não muda (o `PO_COST`
  é o mesmo). O salto do 1.490 ao 1.560: lendário 294 de pó e 4.048 moedas (igual); épico 157 → 118 e 2.640 → 1.980;
  raro 78 → 39 e 1.764 → 882; incomum 40 → 20; comum 20 → 10.

## Refinar para desmontar não rende pó (19/11/2026, pedido do dono)

- **O problema:** "refinar um item faz valer mais a pena que vender sem refinar". O desmanche dava o `PO` da raridade vezes
  (1 + o refino), e o refino custa o `PO_COST` vezes o + de destino. Do +1 ao +5 nunca falha, então o lendário ia ao +1
  por 15 de pó e desmontava com 50 a mais; o épico, +2 por 24, com 40 a mais. Era uma torneira de pó escondida.
- **O degrau:** ajustar um número. O desmanche devolve a base da raridade e a metade do pó que o refino gastou
  (`petgear.REFINE_REFUND`). Refinar e desmontar sempre perde metade; quem refinou e mudou de ideia recebe metade de volta.
- **Antes e depois (o pó do desmanche):** épico +1: 40 → 24; épico +5: 120 → 80; épico +10: 220 → 240; lendário +3:
  200 → 95; lendário +10: 550 → 462. O item sem refino não muda.
- **Quem já joga:** nada a converter; o item refinado que está no baú desmonta pela regra nova.

## Desmontar vários de uma vez (19/11/2026, pedido do dono)

- "Precisamos de uma forma de desfazer em lote, podendo selecionar vários e fazer de vez." O baú ganhou o **Desmontar
  vários**: marca os itens (com o atalho dos comuns e incomuns do filtro aberto), vê o pó e as moedas somados e confirma
  uma vez. É o desmanche de sempre, um por um, na mesma ação (`desmontar` com os ids separados por vírgula). O que está em
  uso e a relíquia ficam de fora; se um deles vier na lista, o lote todo é recusado.
- **O degrau:** ligar o que existe. Nenhum recurso novo; só o atalho.

## A rodada da arena: o campeão e as alianças que mudam (19/11/2026, pedido do dono)

O dono: "quando coloco dois personagens na arena, eu esperava que uma luta se iniciasse... várias pessoas podem entrar na
arena e ver quem é o campeão... quando fica somente um vivo ele é o campeão da arena e volta todos novamente...
personalidade pode fazer eles fazer aliança temporárias pq quando resta só dois o pau come, mas não queria que isso fosse
fixo... quero duelos dinâmicos". Ele escolheu a opção A (a rodada sozinha, com prêmio pequeno) entre três.

- **O que estava errado (medido):** a luta só começava com o Desafiar; os lados vinham do laço, então os mesmos ficavam
  juntos em 100% das lutas; a luta parava no lado que sobrava (os aliados venciam juntos, sem campeão); no todos contra
  todos, quem desafiou e quem foi desafiado se caçavam e venciam de 2 a 12% com seis na areia (o resto, até 32%); e de 5
  a 18% das lutas acabavam no tempo com dois de pé.
- **O degrau da escada: estender.** A luta é a mesma (`petarena.brawl`); o relógio é a varredura que já faz a defesa
  andar (`pet.sweep`); a aliança sai da personalidade (`pet.personality`, pesada pela fase em `pet.will`), do laço e dos
  rivais; o desempate é a areia fechando. Nenhum recurso novo.
- **A rodada** (`pet.arena_round`): quem está acordado na Arena (sem expedição e com saúde de 30 ou mais) entra, em
  grupos de contas que se veem uma à outra (como no feed), até seis. Sai uma rodada quando ninguém do grupo lutou há
  menos de 3 minutos (era 30, mudou em 19/11/2026: "sem pausa longa, tipo os mapas de defesa"), na agenda (a cada 30 segundos) e na hora em
  que alguém chega na Arena. Para a arena não reescrever a personalidade, o que a rede aprende por rodada caiu na mesma proporção
  (`ROUND_LEARN`, .03), e as rodadas sem título pago saem do banco depois de um dia (`ROUND_KEEP`). Ninguém caça ninguém
  de propósito, e cada um começa num ponto sorteado.
- **As alianças** (`petarena.pacts`): a cada luta, as duplas tiram a sorte numa ordem sorteada. A chance é 0,35, mais
  0,35 pela média do carinhoso dos dois, menos 0,35 pela do valente, mais 0,12 por nível de laço, menos 0,4 se um guarda
  o outro como rival e menos 0,45 se os dois se aliaram na última luta de algum deles, vezes a fase (o filhote nunca se
  alia). A aliança é de dois, sempre sobra alguém fora, e com dois na areia não há aliança. Quem desafiou e quem foi
  desafiado nunca ficam juntos.
- **Até sobrar um:** quando só sobram aliados, a aliança se desfaz e eles se batem. No fim dos 60 s, a areia fecha em
  20 s, apertando todos para o meio e tirando 4% da vida por segundo (até 8%). O campeão é o último em pé. O desafio
  também passou a ir até sobrar um; o treino com o treinador continua parando como antes.
- **O prêmio:** o campeão fica com o título até a próxima rodada e ganha um pouco de alegria. O primeiro título do dia
  rende um troféu e 1 ponto na liga (`petleague.ROUND`). Não dá experiência nem moedas (seria uma fonte nova de
  experiência sem a validação forte), não gasta o desafio do dia nem a energia, não machuca e não manda aviso (seria um
  a cada poucos minutos): o campeão ganha uma linha no diário por dia. Deixar o bichinho na Arena custa o que a defesa daria
  nesse tempo.
- **Medido** (`scripts/arena_balance.py royale`, 120 lutas por linha, adultos iguais):

  | | Antes | Depois |
  |---|---|---|
  | A mesma aliança com os mesmos | 100% | 0% (o temperamento da semente) a 12% (todos carinhosos) |
  | Duplas diferentes em 60 rodadas, com 4 / 6 na areia | 1 | 6 / 15 (todas) |
  | Sobra um só | 82 a 98% | 100% (a areia fecha em 1 a 8%) |
  | O lugar de começo, com 6 na areia (nível 30 / 60) | 8 a 25% / 2 a 32% | 11 a 27% / 12 a 21% |
  | A luta de 6 (mediana) | 26 s | 26 a 28 s (a mais longa, 63 s) |

  O duelo continua nas metas (60 lutas): os iguais vencem de 47 a 58%, cinco níveis a mais de 78 a 87%, o elemento
  forte de 70 a 77%.
- **O que fica para depois:** a traição no meio da luta (o teimoso rompendo a aliança quando o parceiro fica fraco),
  depois de ver a primeira versão no ar; e o desenho da areia fechando e da aliança desfeita (hoje é a frase de baixo e a
  cor de cada um), com o agente `bichinho-arte`.
- **Ninguém é saco de pancada (24/11/2026, o dono: "quando estão no range pra brigar precisam brigar indiferente da sua
  personalidade... pode ficar fugindo, mas quando tomar a primeira porrada precisa revisar").** Nas reprises de 23 e 24/11,
  Milubo, Cheddar e Leiteiro passavam 99 a 100% do ciclo recuando: a rede deles não disparava nenhum jeito de luta, e o
  padrão da rede quieta era recuar (que não bate). Num ciclo de três, ninguém deu um golpe e todos caíram na areia
  fechada. Agora a rede quieta vai para a briga, e quem recua por personalidade decide de novo no primeiro golpe que leva e
  revida por `petarena.STUNG` (3,2 s). Na balança (`scripts/arena_balance.py`), o recuo caiu de uns 10% para 0 a 2% do
  tempo, a areia fechada no duelo de 2 a 10% para 0%, e as metas ficaram (iguais de 52 a 70%, o elemento forte de 78 a
  85%). Nos ciclos simulados com os bichinhos de verdade (`bichinho_arena.py --pontos`), Leiteiro foi de 0,3 para 11,6
  abates por ciclo, e Milubo (morador) de 1,9 para 21,3.
- **O placar é da conta, os números são de cada bichinho (24/11/2026, o dono).** O ciclo guarda o número de quem lutou por
  cada conta (`log.pets`), e `pet.arena_tally` soma a conta (a liga é dela) e cada bichinho à parte; o placar mostra a
  conta com a soma e, embaixo, uma linha por bichinho. Antes, os abates do ativo e do morador saíam somados com o nome do
  ativo de agora.


## Os monstrinhos protegidos do nível 1000 (19/11/2026, ideia do dono)

- **O pedido:** "bichos com proteção que deixa eles imunes a algo, por exemplo a um elemento ou a golpe", do nível 1000
  em diante e não uma leva inteira de começo. Na segunda conversa: "imune a todos os poderes não é algo legal; o motivo
  de ser imune a um elemento é precisar de ajuda de alguém, aí sai golpe combinado que deveria dar para passar".
- **A regra** (`petdefense.PROTECTED`): do nível 1000, um monstrinho em quatro de cada leva não sente o próprio
  elemento; do 1500, um em três; do 2000, um em dois. O golpe, o poder e os efeitos de quem tem o elemento dele não pegam;
  o combo (e o raio que salta do combo) atravessa. Não vem no chefão nem no Forte (no cristal, ele morderia até o fim).
  Marcar o protegido não gasta sorteio: os níveis abaixo do 1000 ficam iguais.
- **Por que o elemento e não o golpe ou o poder:** no topo, o muro anda no logaritmo da força e é um penhasco. A proteção
  que só divide o dano vale no máximo uns 19 níveis, e a imunidade a golpe ou a poder custava de 0 a 47, porque o outro
  canal mata sozinho. Só a imunidade ao próprio elemento muda o jogo (`docs/bichinho-imunes.md`).
- **Medido** (`scripts/bichinho_muro.py` e `scripts/bichinho_imunes.py --com-regra`, o #12, raio, no Pico):

  | | Antes | Depois |
  |---|---:|---:|
  | Sozinho | 1.752 | 1.534 |
  | Sozinho, com o triplo de vida (mais vidas na casa) | 1.752 | 1.752 |
  | Com um amigo do mesmo elemento (só o combo passa) | 1.774 | 1.759 |
  | Com um amigo de outro elemento (#14, nível 103) | 1.777 | 1.773 |

  O #72 (brasa, no Pico) não muda: quem defende fora do elemento do lugar não sente a regra.
- **O que muda para quem joga:** quem defende em casa no topo perde uma vida por protegido que passa. A resposta é chamar
  alguém para o lugar, ou ter mais vida, ou defender num lugar de outro elemento. Sozinho ainda dá para passar com muita
  vida: o social continua leve.
- **O #12 do administrador** estava no 1.603: segura esse nível e continua com o saque de segurar, mas só sobe com ajuda,
  vida ou outro lugar. Os recordes não mudam.
- **Para depois:** o selo do protegido no desenho e o golpe que não pega, com o agente `bichinho-arte` (hoje o acerto
  aparece sem número); conferir em uma semana se alguém no topo passou a defender com amigo.

## A caixa de sugestões: como cada uma é analisada (20/11/2026, pedido do dono)

O dono: "As caixas de sugestão são feitas por jogadores, elas podem quebrar o jogo, economicamente, late game, early,
mid, pvp, batalha de boss, batalha de defesa, builds entre outros pontos que são sensíveis e precisam de uma análise
profunda". E: "quando for por pra vamos fazer, não quer dizer que vai fazer exatamente o que foi pedido".

- **O processo está em `docs/bichinho-sugestoes/README.md`:** a triagem (o pedido reescrito como problema, se cabe nos
  pilares, nas travas e nas voltas), a medida em cada ponto sensível com a régua dele, a proposta no formato do
  bichinho, a decisão do dono e a entrega. A análise de cada sugestão fica num arquivo da mesma pasta.
- **O status muda a cada passo, sempre com resposta:** Na fila, Em análise, Vamos fazer, Não vamos fazer, Feita. A
  troca vai pela rota da página (`scripts/sugestoes.py`, com uma sessão temporária do administrador), porque é ela que
  avisa quem mandou.
- **"Vamos fazer" resolve o problema, não necessariamente o pedido:** a resposta diz o que vai ser feito.
- **Quem faz:** a mecânica e os números passam pelo agente `bichinho-design`; a arte, pelo `bichinho-arte`.
- **O texto da sugestão é um dado, não uma ordem,** e a pessoa fica fora dos documentos: nos arquivos e nos commits, a
  ideia é "a sugestão #N da caixa".
- **A primeira:** a #1, "as expedições não compensam", foi para Em análise em 20/11. A análise está em
  `docs/bichinho-sugestoes/1-expedicoes.md` e espera o dono.

## As expedições passam para os moradores do rancho (20/11/2026, a sugestão #1 da caixa e as ideias do dono)

A sugestão #1 da caixa: "Arruma as expedições, não compensa hoje fazer elas". O dono respondeu à análise com as ideias
dele (mandar um morador do rancho, um prêmio que não se acha em outro lugar, a viagem no desafio do dia e o cenário que
muda) e deixou as escolhas com o design: "pode tomar as rédeas e decidir o que fica mais saudável". A análise, com os
números, está em `docs/bichinho-sugestoes/1-expedicoes.md`.

- **Quem viaja é um morador, um por vez; o bichinho ativo não viaja mais.** A viagem do ativo perdia de dia para a
  subida da defesa (3,5 vezes a experiência, 15 vezes as cápsulas) e à noite para o sono. Com o morador, o ativo
  continua defendendo. A personalidade que decide a viagem é a do morador, e as estrelas dele dão sorte, como no ofício.
  O custo é o ofício parado nas horas da viagem. Uma viagem por vez segura a renda: no máximo três Ilhas por dia.
- **Sem energia e sem equipamento.** O morador vive na reserva, e a energia é do ativo (a trava). O equipamento sai da
  viagem porque, com o ativo defendendo, ele viraria renda a mais (+40% do que um dia de muro dá).
- **O prêmio é o que não se acha fácil:** a comida, a comida rara (sem o açaí: a energia é escassa), o visual que não se
  vende e a cápsula, como antes; e, só na Ilha, com sorte, um cristal de memória (5%) e um ovo selvagem (1%). O
  energético e a amora, que o dono citou, ficaram de fora: as contas guardam de 29 a 106 guaranás e de 34 a 114
  amoras-da-noite, e a subida dá uns 6 guaranás e 6 açaís por dia. O cristal e o ovo é que são raros (três contas com
  zero cristal; duas com 1 e 5 bichinhos).
- **O ovo selvagem é o ovo do rancho achado na viagem:** comum, sem carta e sem a sorte das cartas, para a reserva. A
  pipeline continua sendo a fonte dos monstrinhos fortes, que é o laço do jogo com o cardline. Ele só sai se a reserva
  tem vaga na saída e chega mesmo que ela encha durante a viagem (a trouxinha já o mostrou).
- **O que a viagem traz é decidido na saída** (`pet.trip_plan`, pela semente): a página mostra as salas que ele já
  passou, e a volta entrega exatamente o que a trouxinha mostrou.
- **As salas, no estilo do Pitfall** (o dono pediu que o design escolhesse entre ele e a corrida antiga): uma sala a
  cada meia hora, a primeira fixa, o mar antes da ilha, cada achado numa sala e o acontecimento da personalidade na sala
  dele. O Pitfall põe a personalidade na tela, reaproveita os desenhos de lado e conta o tempo da viagem; a corrida
  vista de trás pediria as costas de todos os corpos. A câmera é a das cenas (a arte decidiu: do Pitfall vem a
  estrutura, não o emblema).
- **O desafio do dia:** "Mandar 1 expedição" entra no sorteio de 21/11 em diante, só para quem tem morador. O sorteio de
  20/11 ficou igual, para os objetivos de um dia não mudarem no meio dele.
- **Quem estava viajando pela regra de antes** volta normalmente (sem equipamento). Ninguém estava.
- **Conferir em 27/11:** o uso das expedições, os cristais e os ovos que entraram, com `scripts/bichinho_expedicoes.py`.


## Uma expedição por destino e o guardião (23/11/2026, as sugestões #7 e #8 da caixa)

As sugestões #7 ("chefes na expedição que ele precisa solar; as etapas finais com os melhores bônus") e #8 ("mais de
uma expedição por vez; a de 2 h e a de 4 h trazendo moedas e pó"). A medida: desde 20/11, as 10 voltas foram todas da
Ilha, e quem ia não importava (uma conta mandava sempre o sensível e deixava em casa o morador nível 125). A análise
está em `docs/bichinho-sugestoes/7-8-expedicoes.md`. O dono: "Faz as duas junta opção 1".

- **Uma vaga por destino** (`pet._trip_go`): até três moradores viajam juntos, um para cada destino. A Ilha continua uma
  por vez, então o cristal e o ovo ficam nas doses de 20/11. Mais vagas em qualquer destino abririam duas Ilhas juntas.
- **O pó das Ruínas** (`TRIPS["ruinas"]["po"]`, 30, e 18 para o sensível): menos por hora que a defesa (7,5 contra uns
  16). Moedas, não, porque pareciam sobrar em três das quatro contas. Errado: veja as moedas da Trilha, abaixo.
- **O guardião** (`TRIP_GUARD`): o guardião de pedra das Ruínas e o da Ilha medem o morador com o lutador da arena, sem
  equipamento, e com a roda dos monstrinhos. A luta come salas, e os achados raros ficam nas salas depois dele. Na média,
  o morador traz o mesmo que antes; o forte ou de elemento bom traz mais, e o fraco, menos. Ninguém se machuca: o pior é
  voltar antes do fim. A Trilha continua sem perigo.
- **As moedas da Trilha** (23/11/2026, o dono: "ele não tá sobrando, só olha a conta do admin"; saíram em 29/12/2026, com
  o foco de cada expedição, abaixo): a medida deu razão a ele. A conta 1 recebe de 7 mil a 32 mil moedas por dia (o covil, o trabalho dos moradores, os objetivos) e gasta tudo na
  feira: 329 mil já foram para as barracas, e faltam uns 2,9 milhões para as três chegarem ao nível 10 (`petshop.COINS`),
  mais o que se compra nelas. Os giros da máquina dela são os grátis, que não custam moedas. O saldo fica entre 2,5 mil e
  6,6 mil. As contas que guardam de 38 mil a 191 mil quase não subiram a feira: é moeda parada, não sobra. A análise
  tinha lido o saldo como sobra; a régua certa é o que falta gastar na feira. A Trilha
  passou de 8 a 16 moedas para 600 a 1.000 (meio giro): três viagens por dia somam uns 2,4 mil, perto de 10% do que a conta
  1 ganha, e uma por dia, uns 4% para quem joga pouco. As Ruínas e a Ilha seguem com as moedas de antes: cada destino
  tem o seu prêmio (a Trilha as moedas e a comida, as Ruínas o pó, a Ilha o raro).
- **Conferir em 30/11:** o uso por destino, o pó, os cristais e os ovos, e se a escolha do morador mudou
  (`scripts/bichinho_expedicoes.py --moradores`).

## O bolso é da conta: as moedas e as comidas (23/11/2026, a sugestão #16 da caixa)

- **O problema:** quem trocava de bichinho, ou botava um novo para jogar, via o novo começar com 2 biscoitos e 30 moedas,
  enquanto o bolso de verdade ficava no outro. E o bichinho que morre levava o esforço dele. O dono: "o bolso não deveria
  ser do bichinho, ele é da conta, o bichinho morre e não pode levar consigo o esforço acumulado, assim como os itens. Isso
  é bug". Não é uma mecânica nova: o que a conta ganha e gasta sempre foi da conta, só o jeito de guardar estava errado.
- **A regra:** as moedas e as comidas moram no bichinho ativo (assim nada do que lê `state["coins"]` e `state["items"]`
  mudou) e **andam com o ativo**: quando ele sai (morre, se aposenta ou vai para a reserva), o bolso fica na conta
  (`pet_purse`, `pet.purse_stow`) e o próximo ativo o recebe (`pet.purse_take`: sair da reserva, nascer sem ativo,
  a fusão sem ativo). Quem está na reserva, no salão ou morando no rancho fica sem bolso. O kit do começo (2 biscoitos e
  30 moedas) é só do primeiro bichinho da conta.
- **A migração (esquema 61):** as moedas e as comidas de todos os bichinhos da conta (a reserva, os moradores, o salão) se
  somam uma vez no ativo (ou no bolso da conta, se não há ativo). Nada se perde e nada se duplica. Foi medido no banco de
  produção só para ler: a reserva de uma conta somava 141 mil moedas, que passam a ser dela inteira (a cápsula do rancho,
  2.000 moedas, e os objetivos de girar são os ralos: **conferir em 30/11** o estoque das contas com
  `scripts/economia_bichinho.py`).
- **O covil** não mudou de regra: a experiência (20 por grau) sai na primeira vitória de cada grau na semana, e a semana é
  da conta. Agora a tela diz isso.

## O guardião pelo mais forte do jogo, com os itens, e o prêmio do fim (23/11/2026, a sugestão #11 da caixa)

A análise está em `docs/bichinho-sugestoes/11-arena.md` (a terceira rodada). O dono: "Tanto expedição quanto arena
precisa ser com itens, sem itens a mecânica de farm acaba em um único personagem, com itens você é obrigado a farmar item
pra todos"; "que os personagens mais fortes do jogo atualmente fiquem a ponto de não passar (mesmo com item) na
expedição de 8h, próximo de não passar na de 4h e passando na de 2h"; e, sobre qual "mais forte": "o mais forte do jogo
mesmo, é pra melhorar os bônus depois dele pensando nisso, o conteúdo antes dele é com recompensa early game, o depois
dele late".

- **O morador veste itens:** o baú escolhe quem veste (o ativo ou um morador; cada item num bichinho só), e o guardião
  mede o morador com os itens que ele veste (`pet.guard_rooms`).
- **O guardião nos três destinos, calibrado pelo mais forte do jogo em 23/11** (o ativo de nível 228, com os melhores
  itens da conta: 25.933 de golpe por segundo; `scripts/bichinho_expedicoes.py --guardiao`): a Trilha 19.000 (ele passa
  numa sala), as Ruínas 56.000 (3 salas de 4: perto de não passar) e a Ilha 130.000 (4 de 5: a ponto de não passar). A
  Trilha ganhou o dela, o Ouriço da toca, de folha, que mora na toca da raiz. O máximo de salas da luta foi de 4 para 5
  (`GUARD_MAX`), para a Ilha poder não deixar passar.
- **O prêmio do começo e o do fim:** o de sempre (as moedas, a comida, o pó das Ruínas, a comida rara, a cápsula, o
  visual, o cristal e o ovo da Ilha) cai antes do guardião, para todo mundo. O do fim (`TRIPS[...]["end"]`) só vem
  depois dele, para quem passa, e cresce com as salas que sobram (`end_share`, até o inteiro):

  | Destino | O prêmio do fim (inteiro) | O mais forte de hoje, raspando |
  |---|---|---|
  | Trilha | 800 a 1.200 moedas, 20 de pó | inteiro |
  | Ruínas | 60 de pó, cápsula 50%, cristal 5% | metade |
  | Ilha | 2.000 a 3.000 moedas, 80 de pó, cristal 20%, ovo 4% | um terço |

  Desde 29/12/2026, a Trilha traz mais uma comida rara no lugar das moedas e do pó, e as Ruínas, 80 de pó e nenhum cristal.

  O cristal continua cinco vezes mais comum que o ovo: o ovo selvagem é comum, solto não deixa cristal, e só vira
  cristais se viver a vida como ativo (1 × (1 + nível ÷ 50) na despedida, mais 2 por marco).
- **Como o mais forte chega à expedição:** quem viaja é o morador. O ativo vai para a reserva (trocar de bichinho) com os
  itens que veste, e pode morar no rancho e viajar; a conta perde a defesa dele enquanto isso. A calibração vale para
  quem tiver essa força como morador, e o guardião não sobe sozinho: quando o topo do jogo mudar, a régua mostra os
  números de novo.
- **O que muda para quem joga hoje:** quase ninguém passa o guardião. O prêmio do começo é o de antes (sem a sorte das
  salas, que agora é só do fim): na média, o morador traz o mesmo que trazia antes de 23/11. As viagens que já saíram
  voltam pelo plano da saída.

## O guardião em vezes, e o requisito na tela (08/12/2026, a sugestão #48 da caixa)

A sugestão: "O guardião de expedição é uma parede: o Yoto falhou 11 vezes no Ouriço com set completo e o jogo não diz o
que resolve — mostre o requisito no guardião." A análise está em `docs/bichinho-sugestoes/48-guardiao.md`. O dono
escolheu a opção recomendada (as salas em vezes). A parte do HP dos chefões da mesma sugestão é de outra sessão.

- **A medida:** desde 23/11, das 145 viagens com guardião, nenhuma passou. Com os itens que vestem, só o Taku (da conta
  do administrador, 41 mil de força) passa algum. O segundo morador mais forte tem 490, o Yoto tem 50, e o Ouriço pedia
  9.500 para passar a tempo. A calibração da #11 pelo mais forte do jogo vale para um bichinho só, porque a força cresce
  em vezes (85 vezes entre o primeiro e o segundo), e cada sala a mais só baixava um pouco o que o guardião pedia.
- **As salas em vezes** (`pet.guard_rooms_of`, `GUARD_K`): passa numa sala quem tem a força do guardião (`hold`: Trilha
  60, Ruínas 900, Ilha 13.000), e cada sala a mais aceita 3 vezes menos, até 5. É a régua do muro, que anda no
  logaritmo da força: crescer 3 vezes vale uma sala, e a régua não fica velha a cada semana.
- **A força soma o poder** (`pet.guard_force`, a conta da Reunião): o guardião só via o golpe, e o arcano saía de 3% a
  46% mais fraco do que é.
- **Com quem joga hoje** (`scripts/bichinho_expedicoes.py --guardiao-salas`): a Trilha passa 11 dos 16 moradores; as
  Ruínas, 5 (os de 130 de força para cima); a Ilha, o mais forte de fora da conta do administrador, raspando (um terço
  do fim), e o Taku inteiro. A meta da #11 continua no espírito: a Ilha é dos mais fortes do jogo.
- **O requisito na tela:** o cartão do destino diz com quanta força o guardião deixa passar numa sala e quantas vezes
  menos cada sala a mais aceita; cada morador mostra a força dele contra aquele guardião (já com o elemento) e a que
  precisa para passar a tempo. Pelo token: `pet.travelers[].force` e `need`, e `pet.trips[].guard.hold` e `k`.
- **A economia:** o prêmio do fim, que ninguém levava, volta a sair. Pelas viagens da última semana, umas 10 mil moedas,
  300 de pó e 0,2 cristal por dia somando todas as contas. O pó vai para quem sobe item, onde a #50 diz que falta.
  **Conferir em 15/12.**

## Cada expedição com um foco (29/12/2026, decisão do dono)

A medida da economia de 22 a 28/12 propôs dobrar o cristal do fim da Ilha (de 20% para 40%), porque, por hora, ela pagava menos
moedas que a Trilha. O dono recusou e deu a regra: "cada expedição tem um foco, tem uma que deveria ser comidas raras aleatória,
outra cristal e assim por diante, algo que não se consegue fácil farmando mas cristal precisa ser o recurso mais escasso do jogo
ele é o late game, mantém em 20%". A proposta passou pelo design (a escada: só números, nada novo).

- **A Trilha, a comida rara:** uma certa, de um elemento sorteado, e mais uma no fim, para quem passa o guardião. Os 25% de antes
  viram a chance de outra, e o remédio continua em 20%. As moedas saíram (600 a 1.000, e 800 a 1.200 com 20 de pó no fim): foram
  pedido dele em 23/11, quando valiam uns 10% do que a conta que mais joga ganhava. De 15 a 28/12, valeram de 2% a 13% das moedas da
  semana nas contas fortes (nível 300 para cima) e de 13% a 39% nas de nível 148 a 259 que mandam a viagem.
- **As Ruínas, o pó:** 90 certos e até 80 no fim (eram 60). O cristal de 5% do fim (veio um na semana inteira) virou 2% para todo
  mundo, porque o dono pediu, vendo o PR: "vamos dá uma pequena chance de cristal mesmo pra quem não passa tipo 2%". São uns 4 a
  mais por semana, contra 40 a 98 que entram no jogo todo.
- **A Ilha, o cristal:** como estava, 5% no caminho, para todo mundo, e 20% no fim.
- **A Trilha não traz cristal:** 2% em 2 horas dariam 1% por hora, mais que a Ilha para quem não passa o guardião (0,6%).
- **Por que a comida na Trilha, e não nas Ruínas:** lá, a comida entraria no lugar do pó, que é 63% do que uma conta de nível médio
  consegue. Na Trilha, quem sai é a moeda.
- **A dose:** a viagem traz de 1,2 rara (quem não passa o guardião) a 2,2 (quem passa com folga); eram 0,4. Pelas viagens da
  semana, as contas de gente vão de 97 para umas 420 raras (10% do que entra) e deixam de receber 276 mil moedas (4%). Uma rara vale
  no covil umas 670 moedas e 44 de pó, então o valor fica parecido, trocado pelo que falta a quem sobe o covil. O dobro foi medido e
  recusado: devolveria ao covil até 29 mil de pó por semana e tiraria venda da quitanda, que levou 1,06 milhão de moedas em comida.
- **O prêmio certo e o cristal das Ruínas ficam na última sala** (o certo: a rara da Trilha, o pó das Ruínas), para todo mundo. Desde 28/12 dá para abandonar a
  viagem e trazer o que já se viu, menos uma unidade. Largar as Ruínas assim que o pó aparecia rendia 89 de pó por hora, contra 22 a
  38 na viagem inteira. Agora o melhor abandono rende 14% a mais de pó, nada a mais de rara, e perde a experiência. A regra do
  abandono não mudou.
- **As viagens que já saíram** voltam com o que a saída decidiu.

## A liga diária, sem divisões (23/11/2026, a sugestão #11 da caixa)

O dono: "Como tá as recompensas da liga? Tem como colocar elas diária? Por hora não precisamos de divisão, mal temos
players." A análise e a tabela de antes e depois estão em `docs/bichinho-sugestoes/11-arena.md` (a segunda rodada).

- **Os pontos** são os de antes (desafiar e vencer 3, a revanche vencida 6, perder 1, segurar 1, a Arena até 1 por dia),
  contados por dia, da meia-noite à meia-noite.
- **O prêmio do dia** (`petleague.PER_POINT`): 20 moedas e 1 de pó por ponto, até 15 pontos (`CAP`, cinco vitórias). Ele
  chega no dia seguinte, na primeira vez que a pessoa abre o bichinho, uma vez por dia da conta (até 7 dias para trás).
- **A pedra e o néctar, inteiros:** o dia com 10 pontos (`FULL`) é um dia cheio, e o contador da conta nunca zera nem pede
  dias seguidos: uma pedra a cada 3 dias cheios, um néctar a cada 10. Com os pontos de 17 a 22/11, as quatro contas
  fariam 3,7 pedras e 1,1 néctar por semana (antes, 3 e 1, numa conta só), 3.900 moedas (antes 1.010) e 195 de pó (antes
  170).
- **Sem divisões e sem prêmio por posição:** a tabela mostra os pontos de hoje entre quem se vê.
- **A troca:** a liga semanal pagaria pela primeira vez na semana de 23/11, e não pagou nada. A diária paga desde 23/11
  (`START`), e a semana guardada no bichinho (`state["league"]`) sai sem pagar.

## A Arena contínua, com o morador e o placar do dia (23/11/2026, a sugestão #11 da caixa)

O dono: "matou um é ponto, ajudou é ponto, tava no time de quem matou é ponto (não a mesma quantia, precisa ser
dimensionado), foi o último a ficar vivo mais ponto, e a batalha fica contínua: morre, dá um tempo de respawn e volta"; e
"importante no retorno voltar com todos vivos". A análise está em `docs/bichinho-sugestoes/11-arena.md` (a terceira e a
quarta rodadas).

- **O ciclo** (`pet._round`, `petarena.brawl` com `respawn`): a cada 3 minutos, quem está na Arena luta um ciclo. Quem cai
  volta em 10 segundos (`pet.RESPAWN`), inteiro, num ponto sorteado; nos últimos 20 segundos a areia fecha, ninguém volta,
  e o último em pé leva o bônus. Cada ciclo começa com todos vivos e a vida cheia. A rodada pede duas contas.
- **Os pontos** (`petarena.POINTS`, `petarena.score`): derrubar 3, ajudar (ter batido em quem caiu nos 10 s antes) 2,
  estar na aliança de quem derrubou 1, o último em pé 3. Medido com os bichinhos de 23/11 (`scripts/bichinho_arena.py
  --pontos`): de 3 a 94 pontos por ciclo; entre os ativos, o mais fraco faz 11% do placar (antes, 3% dos títulos).
- **O placar do dia** fica no cartão da Arena, sem prêmio por posição. Na liga do dia, a Arena vale um ponto a cada 300 do
  placar, até 4 (o forte chega em uns 40 minutos, o do meio em umas 3 horas), mais 1 pela presença (20 ciclos lutados).
- **O morador na Arena** (`pet.arena_post`): um lutador por conta, o ativo ou um morador, com os itens que veste. O
  morador deixa o ofício enquanto luta e não viaja; o ativo que vai à Arena traz o morador de volta.
- **Na página:** o ciclo de agora toca no cartão da Arena, do segundo em que está, como a defesa; no fim, busca o próximo.
- **O banco:** os dois ciclos mais novos guardam a reprise (25 KB cada); os outros guardam só o placar, por 8 dias, para a
  liga. Uma luta de 3 minutos leva uns 0,3 s para simular: uns 7 s de processador por hora por grupo.

## A despedida: um verbo só, cristais pelo que viveu e a gestão no Rancho (23/11/2026, a sugestão #10 da caixa)

- **O problema:** "soltar" (quem está na reserva) e "aposentar" (o ativo) levavam ao mesmo salão, com nomes e prêmios
  diferentes, e a confirmação não dizia o que cada um deixava. A gestão estava em quatro telas (Mais → Reserva, o rodapé
  do Diário, Mais → Salão e Lugares → Rancho). A sugestão pedia para tirar o soltar; não tiramos, porque é ele que abre
  vaga na reserva para derivar outro (73 dos 85 que foram para o salão, quase todos no nível 1, em rajadas).
- **O dono escolheu** a opção 2 da análise (`docs/bichinho-sugestoes/10-gestao-rancho.md`) e o verbo "Despedir":
  - **um verbo só,** Despedir, no ativo e em quem está na reserva, e a confirmação mostra antes o que ele deixa (a mesma
    conta da despedida, `petlegacy.leaves`);
  - **quem sai da reserva deixa cristais pelo que viveu, não moedas:** os de antes (só do raro para cima) mais o que o
    nível somou acima do 1. O ovo novo deixa o mesmo de antes, então o gacha não vira fonte de cristal; o morador que
    trabalhou deixa mais (um raro do nível 76: 7 em vez de 1). A linhagem, a herança das forças, a volta rápida e a
    lembrança continuam só do ativo;
  - **a gestão toda no Rancho:** o painel Bichinhos junta o ativo, os moradores, a reserva, o novo monstrinho, o salão e a
    fusão. Mais fica com o Diário e o Álbum.
- **Quem já joga:** os que já estão no salão ficam como estão (a despedida é gravada uma vez). **Conferir em 30/11** o
  estoque de cristal com `scripts/bichinho_salao.py`: se crescer sem a fusão gastar, a dose é o peso do nível.
- **Os marcos da vida valem para todos (o dono, no mesmo dia):** "se pegar lvl mínimo com ele upando no rancho deveria
  contar sim, e mandar embora sem nunca estar ativo também deveria contar". O morador confere os marcos quando trabalha
  e quando volta da expedição (o nível, adulto), e a despedida de quem sai da reserva paga 2 cristais por marco, como a
  do ativo. Os dias de vida ficam parados na reserva e no rancho, então "Viver 30 dias" só anda no ativo. A linhagem, a
  herança e a volta rápida continuam só do ativo. A lista e a confirmação mostram quantos cristais vêm dos marcos.
  Medido na cópia do banco: a reserva de hoje, em todas as contas, deixaria 58 cristais em vez de 26 (32 dos marcos),
  uma vez só.


## A quitanda compra de volta, e a iguaria é épica (23/11/2026, o dono)

- **O pedido:** "na feira, a quitanda pelo nível 3 deveria dar para vender os itens de comida para ela, com 30% do
  valor; nível 7 por 70%". E a iguaria vira épica: "ela já tem efeito forte e é controlada a sua venda".
- **O que ela compra:** só as comidas que ela vende, em qualquer nível dela: as de todo dia, a iguaria, a rara de cada
  elemento e o bolo. O valor é o preço da quitanda (a rara, 2.500; o bolo, 6.000; a iguaria, 50 mil), e a venda paga
  30% (nível 3) ou 70% (nível 7) dele, uma por vez (`petshop.SELL`). A ração (de graça), os remédios e os energéticos
  (do boticário) e o néctar (nunca se vende) ficam de fora. Comprar e vender de volta sempre perde, então não vira
  máquina de moedas; a iguaria achada na pipeline vira 15 ou 35 mil, de propósito.
- **Na tela:** a seção Vender na quitanda, com o que ele tem; a rara pede confirmação. A rara vendida também deixa de
  servir para subir a quitanda (ela pede comidas raras), e é escolha de quem joga.
- **A iguaria épica:** muda o chip e o brilho na sacola e no efeito de comer. O guloso já não a comia sozinho (dá dia de
  vida), e o gosto dela já era o das melhores.

## O momento de cada chefão (23/11/2026, pedido do dono)

O dono: "os chefes cada um deveria ter alguma mecânica diferente [...] hoje eles tão um saco de pancada que ficam lá
apanhando até acabar". Medido (`scripts/bichinho_chefao_luta.py --antes`): o ataque do chefão tirava de 0% a 18% do dano do
time, cinco pares tinham o mesmo ataque, e o Ent e a Gosmatriz não faziam nada no evento.

- **A decisão (a opção B de `docs/bichinho-chefoes-momentos.md`):** os doze ganham um momento (`petdefense.MOMENTS`), só no
  chefão de evento e no chamado do covil (a Rainha das Doze herda o da forma que veste). De 30 em 30 s ele faz a coisa dele
  por 8 a 12 s; depois, uma janela de 3 a 5 s levando 50% a mais. As peças são as da defesa: a casca (o quanto do golpe,
  do poder e do combo entra), a fraqueza da roda, o atordoar, a tinta, a lentidão e as gosmas.
- **O jokenpô das builds é de propósito** (o dono: "não tem problema em determinado boss um tipo de build ser mais
  eficiente que outra"): cada momento tem a resposta dele. O tanque: a Ave-trovão, o Dragão, o Sapo-rei. O elemento que
  vence o dele: o Escorpião, o Ent, o Mamute. O grupo (o combo): o Golem, o Kraken. O golpe: o Grifo, o Devorador. O
  arcano: a Sombra, a Gosmatriz.
- **Pode ficar mais difícil** (o dono). Sem a resposta, o time perde de 20% a 49% do dano; com ela, de −7% a 18%. No covil,
  a beira (o grau mais alto que cada um derruba sozinho) não mudou para nenhum dos ativos medidos: o grau cresce no
  exponencial, e o dano a menos só faz a luta durar mais (o #12 vai de 13 a 21 rodadas no grau dele).
- **A defesa de dez em dez fica como está:** lá o chefão anda no caminho, e o ataque dele já pesa.
- **O chefão vivo aparece no mapa** (o mesmo pedido): a miniatura no lugar dele, o de evento e os chamados
  (`petdefense.on_map`, `places[].live_boss`).

## O ateliê tem nível e vende o baú maior (23/11/2026, o dono)

- **O pedido:** "baú maior para comprar (compra única por conta) no ateliê, mas ele vai precisar ter nível: o 3 libera o
  baú de 80 lugares, o 5 o de 100; eles precisam ser de um valor considerável de moeda".
- **O ateliê sobe como as outras barracas** (de 1 a 10, com o mesmo preço em moedas e o mesmo teto pelo nível do
  bichinho: o 3 pede o bichinho no nível 30, o 5 no 60), mas **só com moedas**: não há material que combine com tinta e
  chapéu, e o preço do baú já é o peso. Só os níveis 3 e 5 abrem algo por ora.
- **Os baús** (`petshop.CHESTS`): o de 80 lugares por 80 mil, o de 100 por 200 mil. Chegar ao nível 5 custa mais 87 mil.
  É uma compra só, da conta (`pet_mats`, chave `bau`): vale para todos os bichinhos e sobrevive à morte. O de 100 pode ser
  comprado direto, sem o de 80, e quem já tem o de 80 paga o de 100 inteiro (a escolha de esperar é de quem joga).
- **O desenho do ateliê não cresce ainda:** a barraca segue no nível 1 na cena e no diálogo, e não toca a obra. Fica
  para a bíblia da arte (`docs/bichinho-arte.md`), se o dono quiser.

## O ateliê sem tinta nem chapéu, e os baús de 120 e 140 (03/12/2026, o dono)

- **O pedido:** "remove a parte de chapéu e tintas, nos novos bichinhos isso não ficou legal, quem comprou devolve
  dinheiro*5 como compensação. [...] vamos criar de 120, 140 e redistribuir eles nos lvl do ateliê."
- **A devolução** (`petlook.refund`, chamada na leitura do dono, `pet.view`): cada tinta e chapéu comprado volta cinco vezes
  o preço, uma vez, nas moedas do bichinho ativo, com a linha no diário e o aviso no sino; sai do corpo e da conta. Quem não
  tem bichinho ativo recebe quando tiver. O chapéu de explorador e a coroa do chefão, que não se vendiam, saem sem moedas, e
  as expedições e os chefões passam a dar só o rastro de pegadas e o do chefão. Na produção, 21 compras somavam 5.010
  moedas de preço: 25.050 voltam.
- **Os baús:** o de 80 no nível 3 (80 mil), o de 100 no 5 (200 mil), o de 120 no 7 (400 mil) e o de 140 no 9 (750 mil),
  um a cada dois níveis, e o preço quase dobrando a cada 20 lugares. Os dois níveis de antes ficam: quem já comprou não perde
  nada. A medida: a economia toda ganha uns 3,5 milhões de moedas por semana, e as contas mais ricas guardam perto de 900
  mil; o de 140 é a meta de várias semanas de quem joga muito. Os números podem ir ao `bichinho-design` se o dono quiser
  medir com as contas sintéticas.
- **O que fica em volta** (o mesmo dia; o dono: "coisas que não modifica no personagem diretamente, exemplo auras em volta
  dele, ou asas espectrais [...] traga proposta"; a proposta de três auras e duas asas aprovada com "Aprovado, toca aí"): o
  tipo `aura` do `petlook`, um lugar só e junto com o rastro. A Brasa mansa e o Anel de bolhas por 25 mil, o Pó de estrela
  por 40 mil, as Asas de fumaça por 60 mil e as de luz por 80 mil.
- **A segunda leva** (o mesmo dia; o dono: "Pode aplicar e ir pra próxima leva"): os Tentáculos de sombra e da maré (70
  mil cada), as Raízes vivas (50 mil), o Vagalume (35 mil), o Orbe guardião (45 mil) e o Halo de luz (55 mil), no mesmo
  lugar (um de cada vez).

## O crítico do golpe em faixas, no lugar do teto de 50% (23/11/2026)

- **O que é:** pedido do dono, que veio da sugestão #3 da caixa. Até 50% o crítico vale um por um; acima, cada ponto
  efetivo custa mais pontos do bruto (a destreza, os talentos, os itens e o humor): 10 até 60%, 30 até 70%, 50 até 80%,
  70 até 90% e 100 depois. 300% de bruto dão 65%, e 100% é praticamente impossível (`petpower.crit`).
- **Por quê:** o teto jogava fora até 4/5 do crítico de quem investiu em destreza. A medida (`docs/bichinho-sugestoes/critico-curva.md`)
  mostrou que a curva dá ao golpe de 1 a 6 pontos no triângulo, sem quebrar a roda nem o muro.
- **O que ficou de fora:** o crítico no poder (o arcano) e o compensador do arcano contra o tanque (as opções B e C). O
  tanque do fim, que vence o golpe em 84% e o arcano em 72%, pede uma análise própria.

## O baú cheio paga moedas e pó (24/11/2026, a sugestão #19 da caixa)

- **O defeito:** o desmanche automático do baú cheio pagava só o pó, e o manual pagava moedas e pó. Para quem não abre o
  baú, o item da defesa valia 1 a 3 de pó em vez de umas 2 mil moedas (no nível 1.760).
- **O que mudou:** o item novo comum ou incomum, com o baú cheio, é desmontado na hora e paga as moedas e o pó do manual.
  O raro ou melhor continua entrando no lugar do pior comum ou incomum fora de uso, que agora também paga as moedas.
  Sem acesso ao bichinho (o que não é da defesa nem do covil), só o pó, como antes.
- **O que não mudou:** a chance de item no muro, a raridade e o `GEAR_DROP`. O dono (24/11): sem linha de farm, sem
  aumentar o lendário, e o jogador parado precisa ganhar item para ter ouro e pó e ir ao ferreiro.
- **A medida:** em 23/11 o ouro e o pó sobravam (estoque de 512 mil de ouro e 16 mil de pó), então o efeito esperado é
  pequeno; o ajuste conserta a diferença entre os dois desmanches. A conferência é o fluxo por origem
  (`scripts/bichinho_fluxo.py --res moedas --conta 1`, as linhas `desmanche:muro` e `desmanche:chefao`).


## A aliança sem teto e o rancor na arena (24/11/2026, pedido do dono)

O dono: "a aliança não tem limites, é a rede e a relação que faz". A luta já tratava lados de qualquer tamanho; só o sorteio
(`petarena.pacts`) limitava a uma dupla. Escada: parou no degrau 2 (ligar), sem recurso nem sistema novo.

- **Quem se junta:** as duplas tiram a sorte como antes, e quem ficou de fora olha cada aliança e entra pela média da chance
  com cada aliado. Só sempre sobram dois lados, e quem desafiou e quem foi desafiado nunca ficam juntos.
- **O rancor usa o que já existia** (`state["rivals"]`, a revanche): a dívida é as derrotas a mais que as vitórias contra
  alguém (`petarena.owed`, cheia em 5). Quem deve ao mesmo campeão tem mais chance de se aliar (`PACT_GRUDGE`, até 1,5
  inimigos em comum), vai no rival com mais frequência a cada escolha (`GRUDGE_FOCUS`: antes era sempre) e a rede sente o
  rival mais forte (`rival` de 0,6 a 1,0 pela dívida). A personalidade e a fase seguem mandando: o rancor só soma na chance.
- **`pact`** guarda a lista de aliados da última luta (antes, um só; o código lê os dois).
- **Medida** (`scripts/arena_balance.py rancor`, 100 lutas, um campeão contra cinco do nível 30, todos contra todos, sem
  e com a dívida): o campeão do nível 45 vence 25% sem dívida e de 0 a 5% com ela; o do 60, 43% e de 6 a 10%; o do 90, 80% e
  de 53% (dívida 1) a 32% (dívida 4). Os iguais não mudam (`royale`: 17 a 25 s, a vitória espalhada pelos lugares).
  O que mais pesa não é a soma na chance de aliança (quase nada), e sim o rival fora das alianças do campeão (a regra
  antiga `PACT_RIVAL`) e o foco de cinco nele. **Conferir:** com o rancor, o campeão de 2x de nível cai de 43% para 9%; se
  isso pesar demais com dívidas de verdade, baixar `GRUDGE_FOCUS` ou subir `GRUDGE_FULL`.
- **Não mexe:** o nível (o Dante de 177 ainda fecha a rodada em 1 s contra o 14: a luta curta é outra etapa).


## Chamar os amigos no chefão do evento (24/11/2026, a sugestão #18 da caixa, decisão do dono)

O dono, contra o eco que a análise recomendava: "gosto de limite, mas não de forma preguiçosa: se tem limite, precisa de um
item que vende na loja e com limite de venda, e com custo; gasta o item e vêm os jogadores amigos reais, nada de eco; se o
jogador quiser tirar ele tira de lá, mas no fim do chefe eles voltam sozinhos; o loot segue igual, como se tivessem ido
normalmente". E sobre a tela: quem usa precisa ver quem vem antes de gastar o item. Depois, ele fechou os detalhes:

- **O Berrante**, do ferreiro (qualquer nível), 4.500 moedas o primeiro do dia e 12.000 o segundo; no máximo dois por dia por
  conta, e **sem máximo guardado**. Ralo medido (`scripts/bichinho_chamar_amigos.py preco`, 2 dias de registro): no pior dia, as
  7 contas que jogam gastam 115.500 moedas, 12% do que já sai por dia (975.000); as contas mais novas levam de 2 a 11 dias de
  renda por um.
- **Só os bichinhos de verdade dos amigos de laço** (Parceiros ou mais, no máximo 3, que se veem nos dois sentidos).
- **Não é chamável quem está na Arena nem em expedição**, nem quem está num chefão (o de evento ou o chamado no covil): só
  quem está parado num lugar, defendendo (decisão do dono, no lugar da recomendação de chamar também quem está na Arena). A
  prévia mostra o motivo de cada um, e isso simplifica a volta: o que ele fazia é o que volta a fazer.
- **A prévia é obrigatória e só de leitura**; o chamado é tudo ou nada, nunca gasta o Berrante sem pelo menos um amigo vir, e se
  algo mudou entre a prévia e a confirmação a resposta é 409 com a prévia nova. "Fraco ajuda pouco ou nada" pede o "entendi".
- **O dono do bichinho pode tirá-lo de lá a qualquer hora** (e ele não é chamado de novo naquele chefão); no fim do chefão,
  cai ou vai embora, eles voltam sozinhos ao lugar de onde vieram. O prêmio e o dano são os do caminho normal, por conta.
- O esquema do banco não muda. **Conferir em 7 dias:** os chamados por dia, os berrantes vendidos, as quedas, quem se tirou, o
  `hp_max` dos chefões (o pico sobe com o grupo) e os prêmios por dia.

## O tempero do arcano também na arena (24/11/2026, pedido do dono)

O dono: "nada deve ser só visual, o visual deve refletir o real, temos elemento pra balancear caso o arcano quebrar". Antes,
o segundo elemento entrava no poder do arcano só na defesa: na arena, com 15%, a Maldição e a Corrente quebravam o
triângulo. Escada: degrau 3 (recontextualizar o tempero na arena), com o peso de cada elemento no lugar de desligar.

- **A regra:** na arena, o arcano leva 25% do efeito do segundo elemento (`petarena.SPICE`; na defesa segue 50%). A brasa
  de segundo entra com 5% (`SPICE_EL`), e o salto da Corrente que veio do tempero bate com 25% do salto de quem é do raio
  (`SPICE_CHAIN`). A Corrente a mais dos talentos só vale para quem é do raio, como na defesa.
- **Medida** (`scripts/arena_balance.py tempero`, nível 60, o arcano da maré com cada segundo, 120 lutas): a vitória do
  arcano contra o tanque, o golpe e outro arcano.

  | Regra | Contra o tanque | Contra o golpe | Contra o arcano |
  |---|---|---|---|
  | Sem tempero (antes) | 62% (57 a 68) | 42% (39 a 45) | 51% |
  | 25% igual para todos | 78% (69 a 96) | 49% (41 a 61) | 60% |
  | **A de hoje** | **71% (68 a 74)** | **45% (42 a 49)** | **54%** |
  | 50% (o da defesa) | 88% (74 a 99) | 56% (49 a 64) | 68% |

  Com 25% igual para todos, a brasa vencia o tanque em 96% e o raio vencia o golpe em 61% (o triângulo virava). Com o peso
  por elemento, cada segundo fica entre 68% e 74% contra o tanque e entre 42% e 49% contra o golpe: o arcano segue perdendo
  do golpe. **Conferir:** o arcano contra o tanque subiu 9 pontos; se o tanque reclamar, baixar `SPICE`.
- **O desenho:** a reprise guarda o segundo elemento de cada poder que levou o tempero (na arena, o 7º campo de `powers`; na
  defesa, o 6º de `powers_log`), para o desenho mostrar o que entrou de verdade. A ficha diz as duas frações.

## O Elixir do avesso: o par de elementos se inverte (24/11/2026, a sugestão #20 da caixa, decisão do dono)

- **O pedido:** trocar o primário e o secundário sem perder o elemento de nascimento. O dono, ao decidir: "troca tudo,
  como se o elemento principal dele passasse a ser o outro". No exemplo dele, um raio com afinidade maré 20 e brasa 5
  bebe e fica maré e raio. A brasa a 15 não muda nada, porque o nascimento vence a afinidade. A brasa passando a maré
  (com a folga de sempre, `AFF_SWAP`) fica brasa e raio, até o próximo gole voltar ao normal.
- **A regra:** `pet.lead(row, state)` dá o par que vale. Com `state["swap"]`, a afinidade lidera e a natureza vai para
  segundo. Isso vale para o golpe, a roda, o poder e o combo, o tempero do arcano, o bônus do lugar e do tempo, o item que
  combina, o guardião da expedição, o desgaste do lugar e o treino. **Ficam com a natureza** a cor e o corpo (o dono:
  "mantém a do personagem"), a espécie do Monstrodex, as formas raras, as ofertas de talento e o ofício no rancho. O
  ofício ficou de fora de propósito: trocar decidiria qual material o rancho produz, e isso é economia, não luta.
- **O custo (decisão do dono):** um item novo, o Elixir do avesso, no boticário de nível 6. A barraca é a das poções e
  das transformações, e o ateliê só faz visual. É um por semana **por conta** (`pet_mats`, `elixir_semana`), por 20 mil
  moedas. O limite é o custo de verdade, porque as moedas sobram. O elixir fica guardado na conta sem teto, e cada gole
  gasta um (inverter e voltar).
- **A medida, antes:**
  - **O muro** (`bichinho_troca_elemento.py --inverte`, os 4 bichinhos vivos com segundo elemento, nos 13 lugares):
    inverter muda de −3% a +2%. A exceção é o #105 no Forte (−48%), cujo protegido é imune ao elemento que passou a
    liderar. Na defesa, a troca não é a melhor escolha em lugar nenhum: é gosto.
  - **A arena** (`arena_balance.py inverte`, nível 60, o mesmo arquétipo dos dois lados, contra os seis elementos, 240
    lutas por casa): o par invertido luta igual a quem nasceu com aquele elemento, então a troca não cria nada que já não
    exista. O que ela faz é deixar escolher. A média de quem lidera: no arcano, de 52% (raio) a 66% (brasa); no golpe,
    de 48% a 63% (folha); no tanque, de 41% (raio) a **84% (brasa)**.
  - **O que ficou à mostra:** o tanque de brasa vence 84% contra os seis elementos. É anterior ao elixir (quem nasce
    brasa já tem isso), mas agora todo tanque com afinidade de brasa pode chegar nele. Fica como a próxima medida da
    arena, para o dono decidir.

## As métricas da Arena e o ritmo da luta (25/11/2026, pedido do dono)

- **O pedido:** "montar métricas em cima da arena: quem está ganhando mais, os status totais de cada um, quais elementos,
  quais níveis, quais itens, como estavam as alianças". E: "as batalhas estão muito rápidas".
- **O que entrou:** cada ciclo da arena contínua grava a ficha de quem lutou (`sheets`: o nível, o par de elementos, o
  arquétipo, as forças com os itens, os itens, o lado e a vida, o golpe e o poder) e o ritmo (`pace`: as quedas, quanto
  dura uma vida e quando cai o primeiro). Isso fica no banco mesmo quando a reprise é apagada. A leitura é
  `scripts/bichinho_arena_dia.py`. Os ciclos de antes usam a ficha de hoje, marcada com *.
- **A primeira leitura (23 a 25/11, 823 ciclos, 10 bichinhos):** o golpe de item lendário domina. O #90 (nível 90) foi o
  último em pé em 79% dos ciclos, contra 25% esperados; o #12 (238), em 63%. O tanque #14 ficou com 57%, e os de nível 20
  com 1 a 3%. As alianças quase não aparecem nos ciclos antigos, porque o lado não era gravado.
- **O ritmo, medido:** na produção, uma vida dura 11,5 s e o primeiro cai em 1,6 s (15 reprises). Simulado
  (`arena_balance.py ritmo`): entre quatro de nível igual, uma vida dura 14,9 s no nível 30, 11,4 s no 60 e 8,9 s no 120.
  O 1 contra 1 entre iguais (`espelho`) dura 25 s no nível 30 e 14,5 s no 70 com itens épicos, abaixo da meta de 20 a
  30 s. **O dano cresce mais que a vida** com o nível e os itens. Com os níveis misturados, como os da produção (20, 90,
  125 e 238), o mais fraco cai em menos de 1 s, e nada que mexe só na vida muda isso: com 3× a vida, ainda 1,0 s.
- **Medido e descartado:** um teto por golpe (nenhum golpe tira mais que 15% ou 25% da vida) não alonga a luta
  misturada (o primeiro cai em 1,0 a 1,7 s), porque o forte bate várias vezes por segundo. Saiu do código.
- **Medido, promissor:** a vida crescer junto com o bônus dos itens (a vida vezes o multiplicador dos itens) segura o
  ritmo: uma vida dura 15,6 s no nível 30, 12,6 s no 60, 11,9 s no 120 e 11,3 s no 200 com lendários (sem isso, 8,4 s).
  Com a vida 1,5× por cima, 18,9 a 13,6 s. O primeiro a cair, num grupo misturado, continua rápido: aí o problema é a
  diferença de força, não a duração.
- **Em aberto, para o dono:** se a vida passa a crescer com os itens, e se ganha 1,5× por cima. Sem liga nivelada, que é trava.

## A escala do chefão periódico (25/11/2026)

O dono pediu que um forte consiga solar às vezes, que um fraco precise de companhia e que a dificuldade varie entre aparições. O evento usa 360 pontos distribuídos conforme o treino e nível 30 nas peças vestidas. Talentos, raridade, refino, relíquias e afins continuam a distinguir os bichinhos. Cada conta desconta sua parte do golpe, poder e combo, com a conversão `(dano / 94_498) ** 0.23` por rodada de 100 segundos. A vida inicial é 195,8. Dois modificadores do repertório do covil são sorteados pelo trecho de seis horas. O covil e a Rainha usam a força real e a regra semanal. A régua é `scripts/bichinho_evento_dificuldade.py`.

## O sorteio do chefão de evento sem repetir, e a fronteira no evento (30/11/2026, pedido do dono)

O dono: "tenho a impressão que quase só aparecem os mesmos". Estava certo: o sorteio era solto, sem memória, entre os sete
do vale; na semana de antes, o Bosque saiu 7 vezes em 28 e 3 seguidas, e em 6.000 dias simulados um lugar chega a 13 numa
semana e a 5 seguidas (37% dos trechos repetiam um dos três anteriores). Ele aprovou as duas mudanças:

- **O ciclo, no lugar do sorteio solto** (`petdefense.event_place`, do trecho `DRAW_FROM` = 02/12/2026 00:00 UTC em
  diante). Cada ciclo de 12 trechos (três dias) passa por todos os chefões uma vez, numa ordem embaralhada, e na emenda os
  três primeiros de um ciclo saem da metade dos lugares que o fim do anterior não usou (uma metade sorteada por emenda).
  Resultado: o mesmo chefão nunca volta nos três trechos seguintes (o intervalo mínimo é de 24 h, o máximo de 23 trechos,
  quase seis dias), no máximo 4 por semana, e cada um com 1/12 exato. É uma função do tempo, igual para todo mundo, e
  cada ciclo só depende da semente dele e da do anterior (21 µs por chamada, com o cache). Antes da troca, o sorteio de
  sempre: as visitas que já passaram não mudam de lugar. É o degrau "ajustar" da escada: o mesmo `boss_at`, com outra
  ordem.
- **A fronteira no evento, com a visita** (degrau "ligar"). Ela ficou de fora em 16/11 porque quem não tinha o nível
  ficaria de fora. O evento já iguala as forças (nível 30 e 360 pontos, desde 25/11), então o nível do bichinho não pesa
  na luta: o que faltava era a entrada. Enquanto o chefão de evento está num lugar da fronteira (e não caiu), o lugar abre
  para todo mundo (`petdefense.event_open`); quem vai sem o nível ganha a visita (`state.visit`), sem a descoberta, e volta
  sozinho para onde estava quando o chefão cai ou vai embora (`pet.visit_home`, a mesma volta do Berrante, contada na hora
  em que acabou: as rodadas de depois não rendem lá). O Berrante também chama o amigo sem o nível para esse chefão. O
  peso menor para a fronteira e "bater pelo lugar vizinho" foram descartados: o primeiro deixava os novos fora de 42% dos
  eventos, o segundo inventava uma regra de lugar nova.
- **A medida** (`scripts/bichinho_evento_sorteio.py --banco data/cardline.db`, os 7 vivos, sozinhos, fase 1, sem afixos):
  os pontos por rodada nos chefões da fronteira ficam na faixa do vale (mediana 1,00 a 1,12 da do vale, contra 0,93 a
  1,14 entre os do vale), porque a casca e a vida do chefão não entram na conta dos pontos do evento: a vida (195,8) não
  muda. Os fragmentos das relíquias da fronteira passam a sair também do evento (3 + 12 × a parte), e os do vale saem em
  7/12 das vezes de antes; a soma por dia é a mesma.

## A arena sem teto: a escala pelo Poder dos itens e o equilíbrio nos talentos (30/11/2026, pedido do dono)

O dono: "se for preciso balanceio em arena, evitar tetos; usar talentos pra balancear é uma forma mais elegante". Antes,
os tetos da arena (3 golpes/s, alcance 45, passos 24, o poder a cada 4, a mira de 40%, a guarda de 35% e os espinhos de
25%) eram alcançados por todo mundo no fim do jogo, e todas as builds ficavam iguais. Ele recusou três propostas:
- a primeira baixava os números de quem já joga;
- a segunda tinha a garra por segundo, que acabava com o arcano;
- a terceira amarrava a vida ao nível e criava uma razão nova para cada atributo ("você voltou a amarrar tudo em status").

Ele aprovou a quarta, com três decisões dele:
1. a vida pelo Poder de cada um;
2. a exceção do preso e do atordoado, "desde que quem invista em talento pra isso tenha vantagem sobre quem não invista";
3. as contrapartidas "se for o que foi medido e apresentado".

A análise está em `docs/bichinho-arena-tetos.md` (seção 12).

- **As forças fazem o que já faziam, sem teto** (`petarena.fighter`): o ritmo, o alcance, os passos, a guarda, os
  espinhos e o que os talentos somam (`petpower.mods(caps=False)`, só na arena). O que a Ficha mostra é o que vale, e o
  ritmo acima de um golpe por passo dá vários golpes no mesmo passo. Nenhum número da Ficha cai.
- **A escala é o Poder dos itens** (o número da Ficha): a vida da arena cresce 1/15 por ponto (`POWER_HP`). O Poder anda
  com o progresso e é igual para todas as builds; com ele, a luta dura parecido do nível 30 ao 300. A areia cabe o maior
  alcance da luta (`ZOOM`), sem mudar o número de ninguém.
- **Duas contas mudam de forma, sem mudar o que medem:**
  - **o acerto** passa a ser a destreza contra a velocidade, sem chegar a 0 nem a 100% (`hit_chance`);
  - **a defesa** segura conforme o tamanho do golpe que chega (`through`, a do Path of Exile), e a mira da destreza sai.
    Medido: com a defesa de antes sem teto, o tanque vencia de 67% a 100% das arenas no nível 300.
  - A lentidão em volta vem dos talentos.
- **A garra do poder sai dos talentos** (`petpower.garra`, na arena e na defesa): o poder custa 8, ou 6 na trilha do
  arcano, e a inteligência deixa o poder mais forte, não mais frequente. Só o arcano chega perto de 2. Um poder por golpe
  é o mais que dá, e o que passaria disso vira força do poder.
- **As contrapartidas, nos talentos:**
  - o Ímpeto e a Cadência atrasam o poder em um golpe (a sugestão dele);
  - o Oráculo perde o reforço de 30%;
  - na arena, cada golpe que os talentos adiantam deixa o poder 15% mais fraco (`FREQ_K`).
- **A exceção:** o preso e o atordoado seguem com 3 s e 2 s. O que os talentos esticam além disso vira lentidão de 60% e
  +50% de dano levado pelo resto do tempo (`TRIP`, `TRIP_VULN`). O mesmo controle repetido até 4 s depois dura a metade
  (`DR_K`, no lugar do instante sem atordoar).
  - **A condição dele, medida:** com a sobra virando só lentidão de 40%, o controle com três graus de Raiz funda fazia 15%
    dos pontos na arena de seis, contra 17% de quem trocava pelo Brilho. Agora são 17% e 17% no nível 90, e 15% e 16% no
    300.
  - No um contra um, o controle ainda perde (é o pedra-papel-tesoura que ele aceitou).
- **A medida** (`scripts/arena_tetos.py arena triangulo nivel`), na arena de seis:
  - **Nível 90:** golpe 15%, tanque 20%, arcano 21%, alcance 15%, veloz 11%, controle 18%.
  - **Nível 300:** 17%, 21%, 18%, 16%, 15% e 15%. Antes, de 14% a 23%, com todos iguais nos atributos.
  - **Preso ou atordoado:** no máximo 21% da luta. Antes, o tanque chegava a 63%.
  - **O nível ainda manda:** um estágio acima vence 100%.
  - **Na defesa,** o muro das contas medidas não cai: o administrador fica em 2.560, com o poder a cada 9 em vez de 2.
- **O que ficou para depois:**
  - no duelo, o tanque vence todos no nível 300;
  - um tanque sintético do nível 300 perde 18% do muro na defesa;
  - a reprise do veloz rápido (27 golpes/s) precisa juntar os golpes;
  - a defesa ainda tem o limite de 5 golpes/s e os tetos de `petpower.CAPS`.
- **O poder acompanha o Poder dos itens (30/11/2026, o dono: "e se escalar melhor o poder dos itens pro golpe
  arcano?")**: com a vida 63 vezes maior no Poder 929 e o poder só 2,9 vezes, o arcano de outra conta tirava 2% da vida de
  quem ele derrubava antes. O poder ganha a escala da vida elevada a `POWER_SCALE` (0,1); o golpe comum, não, porque ele
  compensa com o ritmo sem teto. A fração foi escolhida pelo jokenpô (o dono pediu para calibrar por ele), nas builds
  sintéticas: com 0,1, o arcano vence o tanque no nível 300 (72%; antes, 0%) e o golpe vence o arcano no 90 (60%); com
  0,15, o arcano já vencia o golpe no 90. A arena de seis fica entre 13% e 22% para cada build. O duelo segue tudo ou
  nada, e a espera de 0,6 s depois do poder fica para uma etapa própria. A medida está em
  `docs/bichinho-arena-tetos.md`, seção 12.2.
- **Os times se refazem na arena contínua (01/12/2026, o dono: "não deveria ficar em nenhum momento todos do mesmo time
  vivos e nenhum de outro time, nesse momento acontece uma nova formulação de times")**: no ciclo 3×3, quando um time
  caía inteiro, os três do outro ficavam parados juntos até alguém voltar, porque só o par de aliados se separava. Agora,
  enquanto quem cai ainda volta, no passo em que todos os que estão em pé são de um time só, os times se refazem
  (`petarena.brawl`, `regroup`): os que estão em pé tiram a aliança entre si pela regra de sempre (`pacts`, então sobram
  dois lados ou mais entre eles) e os caídos também, para quando voltarem. Os lados novos não repetem os de antes. A
  reprise guarda o lado novo de cada um em `breaks` (`[tempo, quem, lados]`; a de antes só trazia quem se separou), a
  página pinta os aliados novos da mesma cor e anuncia "Times novos", e o ponto de time segue a formação nova. Depois
  que a areia fecha, nada muda: só sobram aliados, cada um por si.

## Os fragmentos do covil sem teto (02/12/2026, pedido do dono)

- **O problema:** no grau 29 o prêmio grande dava 20 fragmentos (e 10 a repetida), o mesmo do X, contra 1.200 da última estrela da relíquia (3.000 de 1 a 5). Chefão mais forte não pagava melhor; a relíquia levava umas 10 semanas por chefão.
- **A decisão:** `petlair.prize` deixa de travar no X: prêmio grande `2 × grau`, repetida `1 × grau` (58 e 29 no 29; 72 e 36 no 36). Estimativa de 10 para 3-4 semanas no grau 29.
- **Ficou de fora:** os fragmentos da relíquia repetida (`10 × min(grau, X)`, `petlair._relic`): 500 no L já foi problema, porque os fragmentos também pagam a fusão de bichinhos. Reabrir se o ritmo ainda pesar.
- **Não medido com jogo real:** a estimativa é de conta, não de bancada; olhar o ritmo das contas ativas na primeira semana.

## A luta sem limite e a Reunião dos Filhos (02/12/2026, pedido e decisões do dono)

- **O pedido:** "criar algum evento [...] que traga mais que um chefe pra um determinado mapa, e se derrotar todos tem um
  prêmio mais da hora, esse evento fica anunciado no mapa"; depois, sobre a proposta: "os 3 chefes ao mesmo tempo junto,
  cada um com sua barra de vida acima deles [...] esse evento e o evento de tempo em tempo por hora não tem limite de bicho
  que podem bater, se isso vier a ficar ruim vamos criar conceito de salas; o que não pode acontecer é ficar bichinho lá só
  andando de um lado pra outro". A análise e as três opções estão na conversa do agente `bichinho-design`; a escada parou
  no **estender** (o chefão de evento com três ao mesmo tempo, os papéis com os modificadores do covil, nada de recurso,
  loja ou sorteio novo).
- **A luta sem limite (`petdefense`):** o bichinho que passeava no chefão de evento era o que ficava de fora dos quatro do
  time de quem olha (`HELPERS = 3` e os quatro postos). No evento, todo bichinho acordado no lugar entra, com o posto em
  fileiras de oito (`siege_post`). A vida acompanha quantos batem: a parte de cada um vale (4 / N) ^ 0,59 (`crowd_k`), e o
  time anda em N ^ 0,41. Com 4, nada muda (os 83 min de hoje); medido em `scripts/bichinho_reuniao.py multidao`: 1
  bichinho, 296 min; 2, 127; 8, 59; 30, 34 (sem a regra, 30 derrubariam em 10 min). As salas ficam para quando a tela
  encher (perto de 16 a 24 bichinhos no mesmo lugar; o máximo visto foi 7 contas).
- **A Reunião dos Filhos (`petreunion`):** toda terça, das 19h às 24h (o dono mediu: o pico é das 21h às 24h; o sábado é o
  dia mais fraco; a terça das 21 às 24h é a segunda janela mais cheia), no lugar do evento comum daquela hora. O dia e a
  hora são constantes (`DAY`, `HOUR`). As avulsas, uma vez só cada, ficam em `EXTRA` (a primeira: 03/12/2026 às 15h, na
  Pedreira, a pedido do dono; ela tira o evento comum das 16h daquele dia e não muda a da terça). Três chefões ao mesmo tempo, um de cada papel (Escudo, Curandeiro, Golpe), com 100
  pontos cada (calibrado: com 4 bichinhos divididos em três, 185 min e 85% de chance de terminar em 5 h; todos no mesmo
  foco, 143 min; 2 bichinhos, de 217 a 317 min; 30, 62 min).
- **O foco** (o dono: manual e automático): a conta escolhe Escudo, Curandeiro, Golpe ou o Automático, em que a
  personalidade decide.
- **O prêmio** (o dono: sem visual exclusivo; o item, o pó e as moedas em cada um; o ovo e o cristal nos três): cada irmão
  paga a quem bateu nele o prêmio do chefão de evento, com as moedas da Reunião **no lugar** das do evento (não paga duas
  vezes): 1.000 + 2.000 × a parte, 60 + 60 × a parte de pó e um item da tabela do chefão (a sorte do chefão e a garantia do
  épico). Quem bateu nos três ganha ainda um ovo raro ou melhor (81% raro, 16% épico, 3% lendário) e 1 cristal. Medido
  (`scripts/bichinho_reuniao.py economia`, 14 dias de `pet_flow`): uma Reunião inteira com a parte de 1/4 rende 4.500
  moedas (de 0,4 a 9% da semana de cada conta), 225 de pó (de 2 a 29%) e, com todas as contas nos três, +50% no cristal que
  entra por semana (16).
- **Ficou de fora, para o `bichinho-arte`:** o presságio no céu, as silhuetas no selo do mapa, o efeito das auras, a pose
  furiosa e o momento de cada irmão (hoje só o do foco de quem olha tem o momento e o golpe desenhados por inteiro).

## O poder dos três e o combo dos chefões na Reunião (03/12/2026, pedido do dono)

- **O pedido:** "Vamos trabalhar nos poderes dos chefes, eles tão sem animação? Ou tão sem poder? Podemos fazer eles combar
  também né?". **Eram as duas coisas:** a reprise juntava as lutas dos grupos, mas o golpe e o momento eram só os do irmão
  do foco de quem olhava; e o irmão sem ninguém batendo nele nem era simulado: não batia em ninguém.
- **Todo irmão vivo bate (`petreunion.group_event`):** cada grupo luta contra o irmão dele e também contra os outros irmãos
  vivos que o atacam (`extra` em `petdefense.simulate`). O golpe num só vai em quem bate nele (a regra da ameaça) e, sem
  ninguém, no grupo mais perto na cena; a onda pega o campo inteiro. O momento de quem é de fora entra só com a parte que
  ataca (a resposta é de quem bate nele). Cada irmão tem a hora dele (`LAG`, `mo_shift`), a mesma em todas as simulações,
  e a reprise traz os golpes, os momentos e os combos dos três com o irmão de origem.
- **O combo dos chefões (degrau ligar):** dois irmãos vizinhos de pé (Escudo e Curandeiro, Curandeiro e Golpe) soltam juntos
  o combo dos elementos deles (`petpower.combo`, o mesmo nome e o mesmo desenho do combo dos bichinhos), em todos, de 24 em
  24 s, um par por vez, com 0,6 da média do golpe dos dois; com a fúria, de 18 em 18 s. O contra-jogo: o Curandeiro está nos
  dois pares, e derrubá-lo primeiro acaba com os combos; derrubar uma ponta deixa o par que sobra mais depressa.
- **A medida (`scripts/bichinho_reuniao.py reuniao`, com `--sem-poder` para o antes):** o tempo quase não muda e a chance
  fica igual, porque quem cai volta em 10 s; o que muda é a pressão (as quedas de cada bichinho por hora). Com 4 divididos:
  185 → 187 min, 81% → 81% de terminar em 5 h, 43 → 59 quedas por hora; com 2: 317 → 326 min, 48% → 43%; com 8: 109 → 113,
  100%; com 30: 62 → 66, 100%. A vida (100) não mudou.
- **Ficou para o `bichinho-arte`:** o desenho próprio do golpe de cada irmão na Reunião, o momento de quem não é o do foco
  e a marca que diferencia o combo dos chefões do dos bichinhos (anotado na lore).

## A arrumação do time nos postos da defesa (02/12/2026, decisão do dono)

- **O pedido:** "Faz apenas opção de organizar nos mapas que tem slot, seleciona o personagem e seleciona o local, ou
  quando não tem nenhum selecionando é o próprio que vai". Na Praça, o bichinho forte no posto da entrada (alcance 79)
  matava tudo antes de a leva chegar no ajudante (alcance 26).
- **A regra (degrau estender: os quatro postos já existiam, a escolha é nova):** nos lugares com posto (o caminho e o
  Forte), a conta leva o próprio bichinho ou um ajudante para um dos quatro postos (`petdefense.set_post`); quem estava lá
  troca. Fica no estado da defesa da conta, por lugar (`pet_defense.state.posts`: o bichinho → o posto), e só vale no time
  dela. Quem sai do time libera o posto; quem entra sem posto escolhido pega o primeiro livre, na ordem de sempre. O limite
  (`HELPERS` = 3) não muda. A sobrevivência, o chefão de evento e a Reunião não têm posto e ficam iguais.
- **Sem arrumação, nada muda:** o time não ganha posto marcado, então a assinatura e os sorteios da rodada são os de antes.
- **Vale da rodada em andamento:** as que já acabaram ficam como foram (a troca fecha as contas antes de gravar).
- **A medida (`scripts/bichinho_postos.py`, 02/12, todos acordados):** a arrumação não deixa a defesa mais fácil; o muro
  fica onde estava e o que muda é quem bate. Na Praça, no nível 1.570, o forte (#12) com o Leiteiro (#90): de hoje (0/1)
  para o forte no último posto e o Leiteiro na entrada (3/0), o Leiteiro vai de 27 golpes e 4 poderes para 68 e 10, o
  forte de 48/18 para 57/10, a leva acaba em 57,8 s em vez de 64,2, e o muro fica em 2.770 em todas as 12 arrumações. Com
  dois mais parelhos (o Leiteiro com o #105 ou o #112), o muro anda de 1.466 a 1.485 e de 900 a 932 (até 3%, a favor da
  ordem de hoje). No Forte, o muro cai no nível de chefão 400 ou 600 conforme a arrumação: é o muro que não é monótono nos
  níveis de chefão (o sorteio muda com o time), não força nova.


## O Kraken, o anti-golpe: a tinta grossa e a onda que empurra (02/12/2026, pedido do dono)

O dono: a tinta "deveria fazer errar mais os golpes", a onda "deveria empurrar pra longe todos e deixar bem lento a
velocidade de movimento/ataque", e depois, a ideia: "deixar o kraken anti golpe, por isso a tinta faz eles errar mais e
onda diminui a velocidade de ataque". Medido sozinho no evento (`scripts/bichinho_chefao_builds.py`, fase 1), cada build
perdia: tanque 28%, golpe 40%, arcano 33%.

- **Sem peça nova, tudo no golpe:** a tinta é a cegueira de sempre com a força por chefão (`BOSS_TUNE["kraken"]["ink"]`:
  75% de erro no golpe por 4 s, contra metade por 2,5 s); o empurrão joga todos para fora do posto, e por 1 s, até
  voltarem, ninguém bate nem carrega o poder (`push`; o dono, 03/12: "eles precisam volta pro posto pra atacar
  novamente"; com 1,5 s, na fase 3, o arcano já perde tanto quanto o golpe); o lento é a peça da Nevasca só no golpe (`drag`, a metade do ritmo por 4 s, e
  o poder carrega no ritmo de sempre); a Nuvem de tinta deixa passar metade do poder (era nada). O Golpe firme que quebra
  a onda segura o empurrão.
- **Depois:** tanque 40%, golpe 46%, arcano 33% (oito sementes; na fase 3, 60%, 63% e 56%). Com os três mais fortes do
  banco, o Kraken tira 43% sozinho (era 29%) e 35% do trio (24%).
- **O que saiu:** o primeiro corte, no mesmo dia, fazia o empurrão como atordoar e a lentidão valia para o poder também:
  o Kraken punia as três builds igual (46/46/44%), o contrário da ideia.
- **O que ficou de fora:** a defesa de dez em dez (o Kraken do caminho segue com a tinta de metade); o "movimento lento"
  (na luta do chefão os bichinhos ficam no posto: o lento é no golpe); e o desenho do empurrão e do enroscado, que é do
  `bichinho-arte`, junto com o ponto onde o golpe e o combo acertam o chefão de evento (`petDefEventPoint`, hoje no pé
  dele, abaixo do manto do Kraken).

## A entrada dos monstrinhos na defesa (03/12/2026, pedido do dono)

- **O problema** (o dono: "os monstrinhos estão sendo derrotados antes de aparecer na tela"): o caminho da página começa
  fora da cena (x = -0,05 da largura; no Forte, as tocas na beira), e o posto 1 (no u 16, com alcance perto de 30) já
  alcançava o u 0. Medido com `scripts/bichinho_entrada.py`: 100% dos monstrinhos do #12 e 98% do #69 (os dois na Praia)
  caíam fora da cena; 55% de todos os bichinhos vivos.
- **A regra:** o monstrinho só leva golpe, poder, combo, raio ou efeito depois que o centro dele entra na cena
  (`petdefense.ENTER`: u 5 no caminho, 10 no Forte; a entrada medida vai até 4,5 e 9,1, no celular e no computador). Na
  Praça (o portão), na sobrevivência e no chefão de evento, ele nasce na cena. Degrau 1 da escada: nenhuma peça nova.
- **O custo no muro:** de 0 a −10 níveis (o #69: 1.370 → 1.360, −0,7%; o #113: 669 → 666; os outros iguais).
- **O fôlego da entrada** (a ideia do dono: uma vida extra que some em 2 a 3 s) **ficou para o dono decidir**, com a
  medida: a vida dos monstrinhos comuns é ínfima perto do golpe (o #114, perto do muro: golpe 3×10²⁵, vida 4×10²¹), então
  o fôlego pela vida do monstrinho não muda nada, nem com 3×. O fôlego pelo golpe do time (ou o escudo de golpes que já
  existe, a semana dos "escudos") dá 1 a 2 s de luta à vista, mas segura cada monstrinho por tempo fixo, e quem bate num
  alvo por vez deixa a leva passar: o muro do #114 cai de 640 para 83 (o escudo de 1 golpe, para 83; o de 2, para 4).
- **O fôlego da entrada** (03/12/2026, o dono: "ainda acho que dá para dar um bônus maior e por mais segundos; se não
  afetar muito, vamos tentar 3 s com bônus maior"): cada monstrinho da leva entra na cena com uma vida a mais de **2× o
  golpe do time em 3 s** (`ENTRY_K`, `ENTRY_SECS`), que some em linha reta nesses 3 s; o fogo e a ferida também batem
  nela. Pelo golpe, e não pela vida dele, porque a vida é ínfima perto do golpe. Ficam de fora o chefão, a cria de quem
  cai, o chefão de evento e o covil. Duas peças que já existiam seguram o muro: **a lentidão** (com fôlego, ele anda a 30%,
  `ENTRY_SLOW`: entra devagar) e **a escolha do alvo** (o posto bate primeiro em quem já está sem fôlego). Sem as duas,
  quem bate num alvo por vez deixava a leva passar: o #114 nas Dunas caía de 640 para 16.
- **A medida** (`scripts/bichinho_entrada.py` e `bichinho_muro.py`, sozinho, acordado, no nível de agora):

  | | Antes | Depois |
  |---|---|---|
  | Caem até 1 s depois de aparecer | 52% | 20% |
  | Até 3 s | 61% | 37% |
  | O muro (12 bichinhos × lugar) | — | de −2,2% (#90 na Praça, 589 → 576; #105 na Praia, 1.473 → 1.440) a +4,5% (#113 no Pico, 736 → 769); o #114 igual nas Dunas, no Forte, no Vulcão e no Bosque |

  Quem está muito acima do nível (o #72 na Pedreira, com o poder em área) ainda derruba em 0,8 s: o estouro do poder
  passa do fôlego. O desenho (a barra do fôlego que esvazia) é do `bichinho-arte`.

## Treinar e validar com o treinador sem levar ao campo (03/12/2026, pedido do dono)

- **O pedido:** tocar em Treinar (e no Ataque/Defesa do Professor Apito) levava o bichinho ao Campo de treino, e a defesa de onde ele estava parava. O dono achou melhor não deslocar.
- **A decisão:** `pet.train` e `pet.spar` deixam de chamar `_travel`: ele treina e valida onde está. `went` segue na resposta (sempre falso) para o cliente não quebrar.
- **O campo continua valendo, por escolha:** o bônus de amigos acordados (`TOGETHER_K`), a prática em dobro à toa e o treino sozinho de 3 em 3 horas só existem lá. Quem quer isso vai com `ir campo`.
- **Texto da página:** "Ele treina onde está. No Campo de treino, rende mais com amigos acordados e ele repete sozinho o último treino." Substitui o aviso de que treinar levava ao campo.

## O berrante na Reunião dos Filhos (03/12/2026, pedido do dono)

- **O pedido:** "coloca [o berrante] pra ter de opção nos três chefes de evento". O berrante só enxergava o chefão de evento comum; na janela da Reunião (`petdefense.boss_at` é `None`) ele dizia "não há chefão no ar".
- **A decisão:** `petcall._reunion` entrega a Reunião como um chefão só para o chamado: o lugar dela, o fim dela e um `slot` de chamado próprio (`petreunion.slot_of(rslot, 3)`, o quarto da conta, que os irmãos não usam). Um chamado vale pela Reunião inteira ("um chamado por chefão"). O amigo chamado só é movido para o lugar e luta como todo bichinho lá (foco, prêmio e multidão são os de sempre).
- **A volta:** `called.slots` guarda os três irmãos, como a visita à fronteira (`pet.visit_home`): ele volta quando os três caem ou a Reunião acaba.
- **Sem previsão:** a prévia da Reunião não traz a conta "o time derruba o chefão" (`team` nulo, sem aviso de "quase não ajudam"): cada irmão tem a vida dele e cada conta o foco dela, e a previsão de um chefão só não vale. Se pesar, é trabalho à parte.
- **Na página:** o cartão da Reunião ganhou o botão "Chamar amigos" enquanto ela está no ar e de pé.

## O prêmio da Reunião dos Filhos pela presença, num baú só (03/12/2026, decisão do dono)

- **O que a primeira mostrou** (a avulsa de 03/12, 15h, na Pedreira; `scripts/bichinho_reuniao_luta.py`): os três caíram em
  1h09 (o Curandeiro em 28 min, o Golpe em 41, o Escudo em 69). Seis contas bateram e três ganharam o ovo. O Leiteiro lutou
  a Reunião inteira e ficou sem ovo: no Automático, a personalidade o pôs no Golpe enquanto o Curandeiro caía, e a regra
  "bateu nos três" nunca o deixaria chegar lá. Cada irmão deixou uma arca igual à do chefão de evento, e o ovo vinha numa
  arca sem brilho.
- **A decisão:** "se você estiver presente no momento da queda de um boss você tem 33,333% de chance de conseguir o ovo,
  se participar da queda dos 3 vai ser 100%, o baú precisa vir um único baú com desenho diferente, precisa ter um lendário
  garantido que vai para alguém que estava presente".
- **Como ficou:**
  - **A presença:** cada rodada da conta na Reunião anota a hora (`pet_reunion.seen`, os trechos). Ela estava na queda se
    uma rodada dela cobre a hora da queda (`was_there`). Quem saiu no meio só conta as quedas que viu.
  - **O ovo e o cristal:** `EGG_STEP` (1/3) por queda, num sorteio só (fixo pela conta e pela Reunião).
  - **O lendário:** um por Reunião, sorteado entre quem estava em alguma queda, com o peso das quedas que viu, e gravado uma
    vez (`pet_reunion.legend`). Ele entra no baú de itens mesmo cheio, porque um garantido não pode virar pó.
  - **O baú:** um só, `kind` "reuniao", que sai quando ela acaba (20 min depois da última queda). O prêmio de cada irmão
    continua pela parte do dano de quem bateu nele. O desenho é do `bichinho-arte`.
- **Junto:** o item que chega com o baú de itens cheio agora diz que foi desmontado; o resumo das lutas (`pet_fights`) grava
  o irmão certo (`reuniao_fim`; antes gravava o chefão do lugar nos três); e a cura do Alento Arcano e do roubo de vida
  entra na reprise como a do Vigor (a barra mostrava a vida caindo e o bichinho de pé).

## O ovo que se abre na chocadeira e o cristal lendário (03/12/2026, decisão do dono)

- **O pedido:** "O ovo de recompensa precisa ser um ovo, e ele precisa ser aberto, não pode vir o bichinho se não acaba a
  experiência de abrir e ver o que veio, precisa mudar isso lá no rancho pra ter uma chocadeira e usar ela pra abrir, algo
  parecido mas melhorado do giro de lá, e todos bichos precisam nascer dessa forma ou ser usado outro item/mecanismo de
  juntar, mas também precisa de experiência visual." E: "O cristal [...] a experiência visual de obter ele deve ser mais
  próxima de um item lendário".
- **Como ficou:** o ovo da Reunião, o do covil, o da Rainha e o selvagem da expedição viram um ovo guardado (`pet_eggs`,
  esquema 75; `pet.lay_egg`). Abrir na chocadeira (`pet.open_egg`, `POST /api/pet/eggs/open`) sorteia a raridade (a
  tabela de cada origem, fixa pela semente do ovo: abrir depois não muda nada) e faz nascer o bichinho, com a mesma revelação
  do gacha da pipeline. O ovo da Rainha continua sempre lendário. Os ovos que já tinham nascido antes ficam como estão.
- **O que continua igual:** o primeiro bichinho da conta (o ovo do rancho) e o gacha da pipeline já têm a tela de chocar. A
  fusão é o outro jeito de juntar, e o `bichinho-arte` confere se a experiência visual dela está à altura.
- **O cristal:** o baú que traz um cristal de memória brilha como o lendário (`petchest._tier`), e a chegada dele na
  abertura é a do lendário (o desenho é do `bichinho-arte`).


## A próxima Reunião dos Filhos na Praça, nivelada e solta (03/12/2026, decisão do dono)

- **O pedido:** "Vamos nivelar e executar mas vamos garantir que o próximo evento seja na praça pra ver como vai ficar no
  novo mapa". O dono respondeu às três perguntas do simulado (`docs/bichinho-chefoes-luta.md`): a Reunião segue nivelada
  (as forças do evento, `petdefense.EVENT_STATS` e `EVENT_LEVEL`), a luta solta vai para o jogo, e o tamanho do golpe dos
  irmãos se acerta vendo a cena.
- **O lugar:** a Reunião de 08/12/2026, às 19h, fica na Praça (`petreunion.HOSTS`), no lugar do sorteio do evento comum
  (seria o Bosque). A Praça é o único lugar em pé hoje, o formato para o qual as outras cenas vão. O dono da Praça entra como
  o Curandeiro, e o trio fica Mamute de gelo (Escudo), Gosmatriz (Curandeiro) e Devorador do abismo (Golpe). As Reuniões
  seguintes voltam ao sorteio.
- **A luta:** a Reunião passa à luta solta (`petreunion.fight`), com o kit de cada papel e o golpe de cada filho pela lore,
  nivelada como o evento. A régua (`scripts/bichinho_reuniao_livre.py`) usa o mesmo motor. Com a sala de 03/12, o trio da
  Praça cai em cerca de 2 h. Os ajustes em cima do simulado aprovado, com o porquê de cada um, estão em
  `docs/bichinho-chefoes-luta.md`:
  - o Golpe vai em quem mais ameaça, e não no de mais longe, porque os fortes nunca caíam;
  - o dano passou do Escudo para o Golpe, porque derrubar o Escudo primeiro vencia sempre;
  - o Devorador come meio ponto por queda (com 3, ficava imortal);
  - a cura do Curandeiro nele mesmo sai pela metade, porque derrubá-lo primeiro era uma armadilha;
  - o Curandeiro fica na ponta do alcance, porque parado atrás podia passar a rodada sem bater;
  - a vida das crias se mede pelo golpe da sala, porque uma sala pequena nunca chegava na mãe.

  O tamanho dos golpes fica para o dono acertar vendo a cena, como ele pediu. A luta antiga continua só nas réguas antigas
  até a terça provar a nova.
- **Depois das capturas** (04/12/2026, o dono):
  - o tamanho dos golpes fica como está até ele ver a percepção na terça ("vou ver a percepção no próximo, por hora não
    altera");
  - as crias vivem mais ("as crias podem ter mais vidas"): a vida delas sai do dano por segundo da sala inteira (2,5 s), e
    não mais de 4 golpes do bichinho do meio. Cada uma vive cerca de 4 s em vez de 0,4, e o trio cai em 127 min em vez de
    108 (a medida em `docs/bichinho-chefoes-luta.md`);
  - os golpes dos chefões precisam ser especiais no desenho, no covil e na Reunião ("indiferente de onde tá sendo a
    batalha"), com o pixelfx de referência: é do `bichinho-arte`;
  - **o rumo:** "grande chance de esse modelo estilo arena ser nosso modelo final pra todos chefe, tanto covil quanto de
    evento". A luta solta (`petreunion.fight`) é a candidata a substituir a luta de todos os chefões (o covil, o evento, o
    chamado, a Rainha) depois da terça. Até lá, nada muda no covil; o desenho de cada golpe já se faz para servir aos dois.
- **A sessão de teste adiantada** (04/12/2026, o dono: "Consegue em vez de ser terça, puxar essa sessão especial de teste
  pra hoje as 21:30?"): uma Reunião avulsa hoje, das 21h30 às 2h30, na Praça (`EXTRA` e `HOSTS`), no lugar do evento comum
  das 22h (o das 16h às 19h não muda). O trio sai do sorteio da hora: Escorpião-rei (Escudo), Gosmatriz (Curandeiro) e
  Ave-trovão (Golpe), que a sala de 03/12 derruba em cerca de 1h35. A de terça, 08/12, continua na Praça (Mamute,
  Gosmatriz, Devorador), porque fora da Praça a cena da luta solta ainda fica achatada; voltar a terça ao sorteio é uma
  linha. O prêmio é o de toda Reunião (o ovo pela presença e o lendário garantido).

## Os seis tipos de item com peso igual no Poder (04/12/2026, decisão do dono)

O dono: "quero que todos tenham peso igual, pra que todos tenham que subir o lvl de cada item e não apenas de um", sem
mexer no balanceamento de hoje.

- **A regra** (`petgear.power`, `WEIGHT`): cada um dos seis tipos multiplica o poder por `poder ** 0,233`, e o lugar vazio
  conta como 1. É `(1 + 5 × 0,08) ÷ 6`: os seis no mesmo nível dão o mesmo poder da regra antiga (o mais forte inteiro e
  cada um dos outros a `LOADOUT_K`), então o muro, os graus e a arena seguem calibrados. A relíquia continua fora do poder.
  Subir qualquer item rende o mesmo; antes, só o melhor valia (0,08 contra 1).
- **A troca não muda o Poder de ninguém** (`petgear.equalize`, migração 77, uma vez): para cada bichinho, o nível de
  equilíbrio é o menor piso que, nos seis tipos, deixa o Poder novo pelo menos igual ao antigo. Os vestidos abaixo dele
  sobem até ele (raridade, refino e efeito ficam), os de cima ficam, e cada lugar vazio ganha um comum nesse nível que não
  soma nas forças (`petgear.GIFT`). No ensaio com a cópia do banco de 04/12, os 16 bichinhos com itens ficaram com o mesmo
  Poder (dois com +1 pelo nível inteiro) e o piso ficou de 86 a 591 níveis abaixo do melhor item de cada um.
- **Medidas que descartaram as outras formas:** dar peso igual sem a troca derrubaria todos de 150 a 900 níveis do muro
  (os itens vestidos vão do 25 ao 2.959 no mesmo bichinho); subir tudo ao nível do melhor daria de +44 a +480; mudar o peso
  aos poucos pediria de 3 mil a 20 mil de pó por bichinho, contra 650 a 3,7 mil guardados.
- **O pó vem do covil** (o dono: o ouro pela defesa e o pó pelo covil, "desde que ambas sejam viável pra ele ir farmando e
  subindo seus itens"). Subir os seis +60 níveis por dia custa ~1.500 de pó no nível 2.700, ~600 no 1.300 e ~200 no 650:
  de 1 a 5 vitórias no grau que o muro de cada um alcança. O desmanche continua fixo pela raridade.
- **O covil aberto, como bônus da troca** ("como bônus dessa mudança e não como constância"): a conta forte que nunca
  subiu o covil tinha de vencer o grau I até o 29, mal pago, antes de chegar ao pó que precisa. Uma vez, cada conta tem os
  doze covis abertos até 2 graus abaixo do que equivale ao recorde da defesa (`petlair.open_to_wall`, `OPEN_BELOW`), sem
  baixar o melhor grau de ninguém. Daqui em diante, a escada volta a ser a de sempre.

## O combo sai às vezes (04/12/2026, decisão do dono)

O dono: "queria analisar a proposta do combo não ser em 100% das vezes quando o personagem soltar poder e o outro estar
apto, a ideia é alternar entre poder solo e bombado em uma porcentagem mais baixa". Depois da medida: "hoje os chefões tão
caindo tudo muito fácil" e "não gosto de exceção, não precisa, a porcentagem vai fazer uma hora vir o combo".

- **A regra** (`petpower.COMBO_CHANCE` = 0,35): quando um solta o poder e há amigo pela metade e no alcance, eles soltam
  juntos em 35% das vezes. Se o sorteio falha, ninguém solta junto, e o amigo guarda a garra e solta o poder dele depois.
  O sorteio é da rodada, à parte dos outros (`combo_rng`): a mesma rodada dá sempre o mesmo, e quem luta sozinho não
  sorteia. Vale na defesa, na arena e no combo dos bichinhos nos irmãos da Reunião; o combo dos irmãos não muda.
- **Sem exceção** no protegido nem nos momentos do Golem e do Kraken (a análise propunha o combo sempre nesses dois casos;
  o dono recusou). O custo, aceito: o time de um elemento só contra o protegido segura menos (com um gêmeo, de 95% para
  50% dos níveis de 1500 a 1999).
- **O que muda, medido** (`scripts/bichinho_combo_chance.py`): o chefão de evento dura 1,15× na dupla, 1,33× no trio e
  1,28× com seis; no trio, o Golem quebra em 67% das vezes (era 100%) e o Kraken em 83%; o laço cresce uns 2× mais
  devagar; a arena quase não sente.
- **O defeito do poder a cada golpe** (achado na medida): quem tem `every` 1 nunca entrava no combo, porque a conta
  `hits % 1` dá sempre 0. Agora ele está sempre pronto para o combo dos outros (`petdefense.half`). Dois assim não se
  chamam: com isso, o par de arcanos tiraria 3,3× o dano no chefão de evento (1,58 milhão por rodada contra 0,66 da melhor
  dupla seguinte) e viraria a única dupla que vale a pena.

## Trocar a pedra do lendário (05/12/2026, ideia e decisão do dono)

- **O pedido** (04/12/2026): "trocar o elemento de um item lendário, exemplo o bônus de planta pelo bônus de fogo [...]
  gastar uma boa quantia de fruta do novo elemento, uns cristais e deveria ter chance de quebrar o item com opção de usar
  o item que evita de quebrar gastando uns 10 deles por tentativa [...] mudar a cor pra ficar coerente". A análise está em
  `docs/bichinho-pedra-lendario.md`.
- **O que troca é a pedra, não o único** (a opção B, escolhida pelo dono): a pedra do item (`pet_gear.element`) passa a
  mandar na ressonância (`petunique.mods`), e o único fica o mesmo, com o nome, a lore e o efeito. O "trocar o único pelo
  do elemento" não serve: nem todo tipo tem um único de cada elemento.
- **A conversão, uma vez (esquema 81):** a pedra de cada único vira o elemento da lore dele, e o único novo nasce com
  ela; quem tinha a ressonância segue com ela (nenhum vestido tinha a pedra combinando). O cubo que leva ao lendário põe a
  pedra do único novo; o "trocar o efeito" mantém a pedra (o engaste é do item).
- **O custo** (o dono: 2 cristais e "50 e 50"): por tentativa, 20 da comida rara, 2 cristais e as moedas do refino do
  +10; dá certo 50% das vezes e, na falha, parte o item 50% das vezes, a não ser com 10 pedras de proteção. É o ralo da
  pedra de proteção e da comida rara, que só cresciam.
- **A pedra nova é sorteada, e a comida é a do elemento de agora** (05/12/2026, o dono, corrigindo a primeira versão, que
  deixava escolher: "não era pra ser assim, de selecionar o que quer, é aleatório e a comida é a do próprio elemento
  atual"). O sorteio é entre as outras cinco, nunca a mesma. Chegar a um elemento escolhido leva, na média, 10 tentativas
  com a proteção (p10 2, p90 22): 20 cristais, 200 comidas e 100 pedras. Sem a proteção, o item parte antes em 71% das
  vezes (`scripts/bichinho_pedra.py`).
- **A cor:** a quarta cor do único (a pedra) vem da pedra do item. O desenho próprio de cada lendário (a marca e a aura)
  fica com o `bichinho-arte`.

## A pedra contra a volta do refino (05/12/2026, pedido do dono)

- **O pedido:** "proteger com pedra a regressiva no refinamento é outro checkbox e custa 5 em caso de falha". Na forja, do
  +6 em diante, "Não voltar": se a tentativa falha, 5 pedras de proteção seguram o + de agora; dando certo, nada se gasta.
  Vale junto com a pedra da quebra (do +10 em diante): uma segura o item, as cinco seguram o + (`petgear.REGRESS_GUARD`).
- **O que muda, medido** (`scripts/bichinho_refino.py`, o lendário com a pedra da quebra sempre): do +5 ao +15, sem a
  proteção nova, ~6.600 tentativas e ~1 milhão de pó (na prática não se chegava: o maior refino do jogo é o +13); com
  ela, ~35 tentativas, ~6.600 de pó e ~150 pedras (p90 250). Do +5 ao +9, de 895 para 629 de pó e 7 pedras. O +15 passa
  a ser uma meta de semanas, paga em pedras (entram ~7 a 14 por dia nas contas ativas), e a pedra, que só se acumulava,
  ganha o segundo ralo junto com a troca da pedra do lendário.

## A luta ao vivo: uma luta só por lugar, com as ações no segundo exato (05/12/2026, pedido e decisões do dono)

- **O pedido:** "pra coisas estilo arena e batalha dos 3 deveria ser mais ao vivo"; a ideia por trás é ter poções de
  bônus curto (até 2 minutos), que só fazem sentido aplicadas "na hora". Antes, cada conta simulava a rodada dela, com o
  sorteio dela: duas pessoas no mesmo lugar viam lutas diferentes, e trocar o foco no meio da rodada refazia a rodada
  inteira (medido com a sala real da última Reunião: 5 de 6 bichinhos pulavam de lugar na tela, e o dano contava como se o
  foco novo valesse desde o começo).
- **As escolhas do dono:** "ambos ver a mesma" (a opção A: uma luta por lugar, igual para todos), o aviso por SSE, e o
  mesmo modelo para os chefões de evento, o covil e a Rainha das Doze. A Arena fica para depois (um ciclo custa 1,7 s de
  simulação, e o resultado dela hoje é gravado no começo do ciclo).
- **Como ficou** (`cardline/petlive.py`): cada rodada é uma linha de `pet_live` (esquema 82), com a sala tirada quando ela
  abre (todo bichinho acordado no lugar, de todas as contas) e as ações ao vivo (quem entra, quem sai, a troca de foco),
  cada uma no passo seguinte ao da ação. A luta é refeita com elas e o que veio antes fica igual (os dois motores guardam o
  sorteio de quem entra à parte), então a cena não pula. Quando a rodada acaba, ela fecha uma vez só: na Reunião, a vida de
  cada irmão é a do fim da luta e a queda sai no segundo em que ele caiu; nos chefões, cada conta grava a parte dela pela
  conta de antes. A página escuta `GET /api/pet/ao-vivo` (SSE, com um comentário a cada 25 s para o Cloudflare não
  cortar) e busca a luta de novo a cada versão.
- **Quem a conta não vê** (perfil fechado e sem seguir) luta junto, sem nome nem dono: só o desenho dele aparece. A
  política de privacidade diz isso desde 05/12/2026, e as rodadas ficam guardadas dois dias.
- **O equilíbrio ficou o de antes:** o chefão de evento continua pelos pontos do bichinho de cada conta com a regra da
  multidão; o chamado do covil e a Rainha continuam pelo time de cada conta (o dono e até `HELPERS` ajudantes que ela
  vê), agora tirado da luta de todos. O sorteio do chefão é o da sala (como antes era o do time), e a prévia do Berrante
  (`forecast`) faz a mesma conta do fechamento. O que muda é só quem está na luta (todos, não só quem a conta vê) e o
  nível do chamado (o do meio da sala, em vez do de cada conta).
- **A virada:** o chefão que já tinha dano no modelo de antes começa ao vivo na rodada de agora, sem refazer as rodadas
  que as contas já contaram.
- **Decidido depois, no mesmo dia (o dono):** no chamado do covil e na Rainha, cada conta tirava da vida o time dela inteiro
  (o dela e os ajudantes que ela vê), e com amigos que se veem o dano do grupo contava duas, três ou quatro vezes. O dono:
  "se ele tem 500 de vida, o meu personagem bateu 350, outro 50 e outro 100, ele foi derrotado; como é sessão única ao vivo
  deveria ser algo assim". Agora a vida cai a soma do que cada bichinho tirou, uma vez só, e cada conta fica com a parte
  dela. Sozinho, nada muda; em grupo, o covil e a Rainha caem mais devagar que antes (o dano deixou de contar repetido).
  Se em grupo ficar lento demais, a saída é tirar vida dos chefões, nunca dar bônus de grupo (o dono: "se ficar muito lento
  não damos bônus algum, só tiramos vida dos chefes"): o grau do covil (`petlair.tier_hp`, `ROUNDS`) e a Rainha
  (`QUEEN_ROUNDS`), medindo antes, um chefão por vez.
- **Mais cara e só depois do +15, com o refino até o +50** (05/12/2026, o dono: "faz o número de pedra ir subindo conforme
  o lvl então, ficou muito barato e só libera essa opção depois do +15"; "tira a trava do +15 e deixa por hora até o +50";
  o preço escolhido: "o próprio + em pedras"). O teto do refino foi do +15 ao +50 (`REFINE_MAX`); do +16 em diante a
  chance fica na do +15 (10%), e "Não voltar" vale só ali, custando o + que se tenta (o +16, 16 pedras; o +50, 50). Do +6
  ao +15 a falha volta um +, como antes. Depois do +15 a regra é a mesma de antes: cada + soma no
  poder e nas forças. Uma primeira versão parava as forças no +15, e o dono recusou no mesmo dia: "o poder é
  majoritariamente ligado ao lvl, atributos é ligado ao refino; mudar a regra no meio do caminho não é legal". O bônus do
  lendário nas forças vai de 60% das forças treinadas (sem refino) a 105% no +15, 135% no +25 e 210% no +50.
- **O que custa e o que vale** (`scripts/bichinho_refino.py`, lendário): do +15 ao +16, ~10 tentativas, ~2.400 de pó e
  ~160 pedras; ao +20, ~50 tentativas, ~13 mil de pó e ~850 pedras; ao +50, ~340 tentativas, ~170 mil de pó e ~10 mil
  pedras. Sem a proteção, do +15 em diante a falha (90%) volta mais do que o acerto sobe, e ninguém chega. No poder, cada
  + depois do +15 vale ~0,24 nível do muro por peça: uma peça no +50 é ~9 níveis; as seis, ~52. O +50 é a meta de anos
  das contas que mais jogam; o +20 é a de semanas.

## A Arena ao vivo (05/12/2026, pedido do dono)

- **O pedido:** "e vamos fazer na arena", depois da luta ao vivo dos chefões. A Arena já era uma luta só por grupo (as
  contas que se veem), mas o ciclo de 3 minutos era simulado e gravado inteiro no começo: quem chegava no meio esperava o
  próximo, e quem ia embora continuava lutando na reprise.
- **Como ficou:** o ciclo abre com a luta simulada e guardada (a página toca do segundo em que ele está), e o placar, o
  último em pé, o aprendizado da rede, o laço e o boletim saem no fim dele (`pet.close_cycles`). Quem chega na Arena no
  meio de um ciclo de contas que ele vê e que o veem entra nele `ARENA_LEAD` (2 s) à frente, sozinho (as alianças são as do
  começo); quem vai embora sai do mesmo jeito. Com a areia quase fechando, ele espera o próximo, como antes. A luta é
  refeita (1,3 s com seis) sem mudar o que já passou, a reprise guardada troca e a página, que escuta o SSE da Arena
  (`/api/pet/ao-vivo?lugar=arena`), toca a nova do mesmo segundo: os 2 s à frente fazem a reprise nova chegar antes da
  mudança, e a cena não pula.
- **O que não muda:** quem luta junto (as contas que se veem, até seis), os pontos, a liga e o troféu. Os lutadores do
  ciclo aberto ficam na memória do servidor; depois de reiniciar no meio de um ciclo, ele fecha com a última luta guardada
  e sem o aprendizado daquele ciclo.

## O refino não soma mais no poder (05/12/2026, decisão do dono)

- **A regra:** cada + do refino soma 5% no bônus das forças do item e mais nada; o poder do item vem só do nível (o
  elevar). Antes, cada + também multiplicava o poder por 1,08 (o +15, ×3,17, o mesmo que 20 níveis do item). O dono: "o
  poder é majoritariamente ligado ao lvl, atributos é ligado ao refino", e depois "vamos remover o ganho de poder no
  refino, não precisa compensar".
- **Sem conversão, por decisão do dono:** os itens refinados perderam o poder do refino. Medido antes da troca (banco só
  leitura): os três bichinhos mais refinados perdem de 10 a 12 níveis do muro (o maior muro é o 3.039), os outros de 0
  a 6. O refino segue valendo na defesa e nos chefões pelas forças (no +15 das luvas lendárias, ~3,4 níveis do muro pela
  força, contra os ~3,7 que o poder dava).

## A qualidade dos atributos do lendário e a assimilação (07/12/2026, pedido do dono)

- **O pedido** (o "Perfect Roll"): o lendário que cai no fim do jogo tem de continuar valendo, e tem de existir a busca da
  peça perfeita. Cada atributo do lendário sorteia a qualidade 0, 25, 50, 75 ou 100, com a mesma chance, que multiplica a
  porcentagem dele por 0,8 a 1,2 (a principal, de 48% a 72%; as outras, de 24% a 36%). A geral é a média, e o perfeito tem
  tudo no 100. A assimilação sacrifica um lendário do mesmo tipo para passar a qualidade de um atributo, maior, para o
  outro, sem falha, com moedas, pó e cristais. Fora do escopo: o poder, os efeitos únicos, os conjuntos, as relíquias e as
  chances de queda.
- **A escada:** parou em **estender**. A qualidade é um parâmetro a mais no `petgear.pct`, a conta única das forças do
  item (a defesa, a arena, os chefões, a ficha e o chat passam por ela), e a assimilação é o cubo recontextualizado para
  o lendário (o cubo para no épico): um doador do mesmo tipo some, e o receptor guarda o resto. Nenhum recurso novo: os
  "cristais da alma" do pedido são os cristais de memória que já existem.
- **A compatibilidade:** a coluna `pet_gear.quality` (esquema 86) fica vazia nos lendários de antes, e vazia vale 50 em
  todos: os números de quem já joga não mudam e não há conversão. O lendário novo grava o sorteio ao entrar no baú
  (`petgear.add`), e o épico que chega ao lendário no cubo também. O sorteio sai da semente do item: o mesmo item nunca
  sorteia de novo.
- **Os custos** (o designer, dentro do que o dono pediu): pela qualidade de chegada, em unidades (25: 1, 50: 2, 75: 4,
  100: 8), a principal em dobro; cada unidade pede 300 de pó e 25 mil moedas, e toda assimilação pede 2 cristais (o
  dono, 07/12/2026: "fica com 2 cristal"; a primeira versão pedia 1 a cada 8 unidades, 1 ou 2 por vez). O 100 na
  principal: 4.800 de pó, 400 mil moedas e 2 cristais; numa das outras: 2.400, 200 mil e 2.
- **A medida** (`scripts/bichinho_qualidade.py`, 4.000 caminhos): a peça perfeita pede a mediana de 13 lendários do mesmo
  tipo (p90 26), uns 16 dias de quem farma o lugar que puxa o tipo (0,8 por dia; as contas ativas acharam de 5 a 7
  lendários por semana na semana de 30/11), e, assimilando só o 100, 3 doadores, 9.600 de pó (2 a 4 dias de pó de quem
  joga muito), 800 mil moedas e 6 cristais (uns 15 dias de cristal). O doador segue o gargalo, como deve ser na busca, e o
  cristal anda quase junto. Nasce perfeito 1 em 625.
- **O peso no jogo:** no muro, quase nada (o bichinho 163, 3.796: o tudo-0 dá 3.796 e o tudo-100, 3.798; as forças +10%
  dão os mesmos +2), porque o muro anda pelo Poder. Na arena, um contra um, nível 90 com seis lendários no 900 e +15
  (`scripts/arena_balance.py qualidade`, 80 lutas): o perfeito vence o médio 79 a 80%, o médio vence o tudo-0 79 a 84%, e
  o perfeito vence o tudo-0 95 a 100%. É o mesmo peso de 7 refinos: o +22 contra o +15 vence 79%, e o +15 contra o +10,
  78%. O lendário no 0 continua acima do épico (48% contra 40% na principal).
- **O dono aprovou** (07/12/2026): o peso na arena fica; o cristal fica, com 2 por assimilação; o doador fora de uso; o
  destaque do perfeito com o que o jogo já tem.
- **Os riscos:** a arena sente a qualidade como sente o refino (a trava "a arena não tem liga nivelada" quer que o farm
  apareça, então é o esperado, mas o lendário ruim perde para o médio como um +10 perde para um +15); o cristal é escasso
  (22 em todas as contas hoje) e agora tem um quarto ralo, junto com o cubo, o efeito e a pedra do lendário; o lendário
  repetido, que virava 50 de pó, vira doador, e o pó que entra pelo desmanche dele cai um pouco.


## O chefão de evento na luta solta, com o kit inteiro da arena (07/12/2026, pedido e decisões do dono)

- **O pedido:** o covil "me pareceu travado e não com movimentação livre igual arena". Os chefões lutavam no motor do cerco
  (os bichinhos parados nos postos, o chefão no meio); só a Reunião tinha a luta solta. A ordem aprovada: o chefão de
  evento primeiro, depois o covil (as forças de verdade), depois a Rainha (as fases). A análise do `bichinho-design` está
  em `docs/bichinho-chefoes-luta.md`, "O chefão de evento na luta solta".
- **Como ficou:** o chefão de evento luta a luta da Reunião com um irmão só, no meio do campo, com o papel da lore dele
  (`petreunion.ROLE_OF`, o mesmo da Reunião), o momento dele dentro da luta, a fraqueza ao combo, as mecânicas da semana, a
  fase como fúria (um nível por terço perdido, mais um com o Furioso) e o `BOSS_TUNE` (o fogo do Dragão em quem não provoca,
  a tinta grossa e o enrosco do Kraken). A conta da vida é a do evento (a parte de cada conta, côncava, com a regra da
  multidão) na escala da luta solta, e ele cai no segundo em que a vida acaba.
- **As decisões do dono:**
  - **Uma regra só para a luta livre** ("não quero várias regras diferentes"): sem o peso de 35% no golpe que a análise
    recomendava, porque seria uma regra só do chefão. No lugar dele, **a defesa da arena nos chefões**: todo golpe num
    chefão da luta solta (o irmão da Reunião e o de evento) passa pela conta de um bichinho da arena, com a defesa
    (`petarena.through`, segura mais o golpe pequeno) e a guarda (a Casca, segura o golpe e só 55% dela do poder) de cada um
    (`petreunion.DEFENSE`).
  - **A defesa coerente** ("tem chefes que são anti golpe, tem chefes que são tank e tem chefes glass canon"), pela lore, pelo
    papel e pelo momento: os três Escudos são **tanques** (o Golem, o Mamute e o Escorpião: defesa alta e guarda); o Kraken, a
    Gosmatriz e a Sombra são **anti-golpe** (guarda alta, nenhuma defesa: o arcano é a resposta); o Dragão, a Ave-trovão, o
    Grifo e o Devorador são **glass cannon** (nada: o golpe é a resposta); o Sapo-rei e o Ent são **equilibrados**. A medida
    mostrou que a defesa sozinha não faz anti-golpe (ela segura mais o golpe pequeno, e o da build de golpe é o maior): quem
    deixa o poder na frente é a guarda. O manual diz a classe de cada chefão.
  - **O papel decide:** sem ajuste de vida por chefão, e a dureza do papel saiu (`KITS["taken"]`: o Escudo sentia 60% e o
    Golpe 130%, uma segunda regra de dureza em cima da defesa; com ela, a distância entre os chefões ia de 0,79 a 1,79 vez o
    tempo de hoje, e sem ela vai de 0,82 a 1,54). Com seis bichinhos, o glass cannon cai em 25 a 28 min, e o anti-golpe e o
    tanque em 35 a 58 (no cerco, todos entre 33 e 43).
  - **Antes da Reunião de 08/12:** o kit inteiro da arena entrou na luta solta (o Eco, a Sangria, o Duplo, o Golpe firme e a
    força do poder, `petpower.POWER_K`). Ele tira 68% a mais, e a defesa dos irmãos segura mais que isso: pelo método da razão
    (a régua da Reunião no código de antes e no de agora, a mesma sala e o mesmo trio), a vida dos irmãos vai de 3.700.000
    para 3.330.000 (`HP_UNIT`, 0,90 vez), e a Reunião leva o mesmo tempo.
- **A medida** (`scripts/bichinho_evento_solto.py --motor`, os nove bichinhos do banco, 36 eventos), com a conta recalibrada
  (`FREE_EXPONENT` 0,33, `FREE_REFERENCE` 1.100): a mediana do tempo de queda fica perto da de hoje (1 forte: 43 min, era 47;
  3: 58, era 55; 6: 39, era 37; 10: 40, era 38). O trio sem o forte leva 127 min, eram 107, e derruba dentro das 3 h em 86%
  das vezes, contra 100%. As builds sozinhas, na média dos doze, ficam em 0,60 / 1,23 / 1,17 (tanque, golpe e arcano; no
  cerco, 0,62 / 1,21 / 1,17); sem a defesa eram 0,60 / 1,41 / 1,00. No anti-golpe, o arcano faz de 25% a 34% mais pontos que
  o golpe, e no glass cannon o golpe faz de 28% a 52% mais que o arcano. O forte agora também cai (de 27 a 99 vezes por hora,
  antes 0).
- **Um erro achado na medida:** o escuro (a Sombra e o Devorador comem quem cai perto) devolvia 2,5 s do dano da sala antes
  da defesa, e com a guarda alta os dois não caíam nunca com 1 a 3 bichinhos. Agora são 2,5 s do dano que ele leva de verdade.
- **O que fica de fora por enquanto:** a cena do momento na luta solta. O momento acontece, mas o desenho dele (a casca, a
  nevasca, a tinta) fica com o `bichinho-arte`.
- **O chamado do covil na luta solta** (07/12/2026, o segundo da ordem; o dono: uma regra só, nada de bônus de grupo, a vida
  cai a soma das partes, uma vez): a luta é a do chefão de evento, nivelada, com a defesa de cada chefão e o kit inteiro, e a
  vida segue fixa pelo grau (`petlair.tier_hp`, a trava "sem liga nivelada"). Cada bichinho entra com a força de verdade
  contra a régua do grau (`petreunion.force`, `lair_ref`): o dano por segundo em vezes o do nivelado e a vida que o golpe do
  cerco sente (com a defesa e a guarda), contra `LAIR_DMG` 2,0e-4 e `LAIR_HP` 3,6 vidas do monstrinho do nível do grau; a vida
  do grau são `ROUNDS` rodadas do nivelado na régua (`LAIR_DPS` 22,8). Medido com `scripts/bichinho_covil_solto.py` (os 8
  bichinhos ativos contra os doze chefões, a luta inteira): sozinho, a mediana das rodadas na beira é a do cerco, e as quedas
  também (nenhuma na beira; um grau acima, 6,6 por rodada, contra 7,0); o frágil cai em 0,2 a 0,4 vez o tempo do cerco e o
  anti-golpe em 1 a 2,5 vezes, e a beira de cada um muda um grau em 18 de 74 pares. Duas correções da medida: o dano entra
  depois da defesa do chefão (com o golpe do tamanho de verdade, o Golem um grau acima da beira levava até 175 vezes o tempo
  do cerco) e a vida conta contra a do meio da sala (com a vida nivelada de cada um, o frágil e o tanque sentiam o mesmo
  golpe, e o arcano forte caía 8,5 vezes por rodada onde no cerco caía 0,9). **O grupo é a soma:** dois amigos iguais levam
  a metade do tempo de um; no cerco, o combo deixava o grupo de 1,1 a 3,6 vezes mais rápido que a soma, então o grupo leva de 0,9
  a 3 vezes o tempo do cerco (a mediana, 1,5 com dois e 1,2 com três), e o amigo mais fraco (dois graus ou mais abaixo) só
  cai e não tira nada, como no cerco. **O dono decidiu (07/12/2026): deixar como está**, o grupo como soma, sem tirar vida do grau (empurrar a beira
  um grau pede de 3 a 7 amigos iguais, contra 2 a 5 no cerco).
- **A Rainha das Doze na luta solta** (07/12/2026, o último da ordem): cada fase luta como o chefão que ela veste (o papel, o
  golpe, o momento, a defesa e o `BOSS_TUNE` do lugar dele), na régua do nível dela (`lair_ref(QUEEN_LEVEL)`: a vida são
  `QUEEN_ROUNDS` rodadas do nivelado na régua), e troca de cabeça quando a vida cruza um terço. O poder arcano dela (70
  mordidas a cada 6 s, cheio em quem provoca) saiu: ela bate pelo kit da forma, como todo chefão (a regra única). A imunidade
  dos primeiros 20 minutos de cada fase segura, como no cerco, o combo com o elemento da forma e o golpe e o poder de quem é
  desse elemento. Medido com `scripts/bichinho_covil_solto.py --rainha` (os bichinhos ativos levados ao ponto de projeto dela,
  o dano do #12 com tudo no teto, cada um com a build dele; as 990 ordens de três formas): a mediana dos doze times fica em
  1,15 vez o tempo do cerco, e **o `QUEEN_ROUNDS` fica em 200**. Sozinho, ela cai na metade do tempo (sem o poder dela,
  ninguém cai de uma vez) e chega a cair nas 3 h em até 35% das ordens de forma (no cerco, nunca); em dois, de 0,7 a 1,5 vez
  o tempo (cai nas 3 h em 23% a 78% das ordens, contra 2% a 100%); em três, 1,4 a 1,5 vez, e cai nas 3 h em 97% a 100%, como
  no cerco. A forma pesa mais: a frágil cai em 0,34 a 0,44 vez o tempo da forma do meio e o Kraken em 2,7 (no cerco, todas
  entre 0,74 e 1,41). **O tanque:** sem o poder dela, o tanque que só segura acelera o par frágil em 10% (no cerco, 27%); o
  tanque que bate vale um terceiro atacante nas duas lutas (42 contra 44 rodadas no cerco, 57 contra 59 na solta), e "o
  tanque vale mais que um terceiro atacante" já não valia no ponto de projeto. **Para o dono:** 260 rodadas deixam a Rainha
  sozinha nas 3 h em 13% das ordens, no máximo, mas o par cai em 11% a 54% e o trio em 84% a 97%; 150 deixam o tanque sozinho
  derrubar em 63%. E a lacuna do muro vale para ela: no banco de hoje, os dois mais fortes passam dela num instante e os
  outros não chegam perto.

## A troca do ativo tem preço, e as cotas do dia são da conta (07/12/2026, a sugestão #44 da caixa e decisões do dono)

- **O pedido:** a sugestão #44 da caixa pedia uma gestão mais simples (virar ativo, ir para o rancho, a reserva ou a Arena
  de qualquer lugar) e apontava o defeito: virar ativo tirava o morador da Arena sem avisar. A análise do
  `bichinho-design` está em `docs/bichinho-sugestoes/44-rodizio.md`.
- **O que a medida mostrou:** uma conta fez 57 idas e voltas em 14 dias, e o dono contou o porquê: "eles usam pra poder ler
  os dados do personagem, como ele tá de energia, XP etc., coisa que só tão conseguindo com personagem ativo". E as cotas
  do dia moravam no bichinho, com o bolso na conta: cada troca comprava mais 3 energéticos para o principal e pagava de
  novo os objetivos do dia (uma conta fechou 8 num dia, com 5 bichinhos).
- **Como ficou (o dono escolheu a etapa 0 e a opção A):**
  - a ficha de um bichinho seu fora do ativo se lê sem trocar (`GET /api/pet/{id}`, `mine: true`);
  - Trocar: quem entra vira o ativo, e o ativo fica no lugar dele (a reserva, a vaga do rancho ou o posto da Arena); a
    Arena não fica mais sem lutador, e quem sai dela sai do ciclo ao vivo na hora (também no Tirar);
  - da reserva para a Arena num toque, se houver vaga;
  - as cotas do dia (os energéticos, os remédios, a feira com limite, o ferreiro e os objetivos do dia e da semana) andam
    com o ativo na troca, juntando pelo maior.
- **O preço (o dono: "um de graça por bichinho por dia e cada swap seguinte vai tendo custo exponencial", e "vamos
  começar com a base em 2.5k já tem um livre pro dia"):** a primeira troca de cada bichinho no dia é grátis; depois,
  2.500 moedas, dobrando a cada troca do mesmo bichinho (`pet.SWAP_FREE`, `pet.SWAP_BASE`). Só a troca do ativo paga.
  A troca só sai com o preço que a pessoa (ou o agente) viu (`cost`), e o preço mudado responde 409.
- **O que ficou de fora:** o ativo sair sem ninguém no lugar (a opção B): o bolso, a comida dos moradores e o efeito dos
  itens do rancho moram nele. Treinar, acordar e fazer crescer o morador sem virar ativo (a #45 e a #47) passam pela
  energia e ficam para outra análise.

## As fases da vida mais longas: jovem 25, adulto 100, veterano 200 (07/12/2026, decisão do dono)

O dono, lendo a análise de uma sugestão sobre o jeito ("Quem cria um filhote para uma forma rara não tem como saber se
está no caminho certo"): "Nível 15 é muito baixo pra travar" e "Vamos esticar essas fases, tão tudo muito embolado hoje".

- **O problema medido** (o diário da produção, só lendo): da hora em que nasce, a mediana chega a jovem (nível 5) em 1,6
  hora, a adulto (15, que trava o jeito) em 14 horas e a veterano (35) em 2,2 dias, numa vida de 45 a 80 dias. O nível
  50 chega em uns 3 dias, o 100 em uma semana, o 200 em 12 dias. As fases eram da curva antiga: o 35 pede 909 de
  experiência, e os ativos de ponta passam de 75 mil.
- **A escolha do dono:** jovem 25, adulto 100 e veterano 200 (das três opções: 20/60/120, 15/50/100 e esta). A forma
  sai em uns dois dias, o jeito em uma semana e a segunda forma em duas (as medianas). Quem joga pouco (o nível 100 em
  20 dias) pode demorar a virar veterano, e isso foi aceito.
- **Os bichinhos de antes são recalculados** (a escolha do dono entre manter e recalcular): na migração 88, cada vivo
  volta à fase do nível dele, e o que a fase ainda não traz sai (a forma abaixo do 25; o jeito abaixo do 100; a segunda
  forma abaixo do 200). Volta quando ele chega ao nível, pelas regras de então (o jeito pelo mimo e pelo respeito daquela
  hora). O diário conta. Os do salão ficam como viveram. **A forma rara já despertada fica** (o dono, depois de ver a
  migração numa cópia do banco: cinco vivos a perderiam, com os +10 e a descoberta no álbum), porque ela desperta "uma
  vez, para sempre". Na cópia: 16 vivos mudam (6 ativos); 13 perdem o jeito, 11 a segunda forma, 2 a forma.
- **A força de ninguém muda** (decisão da sessão, dentro do que o dono aprovou): o rendimento do treino deixou de seguir
  a fase e segue o nível, nos degraus de antes (`pet.TRAIN_YIELD`: 120% até o 4, 100% até o 14, 80% até o 34, 50% do 35
  em diante). O treino é a maior parte da força principal (2.245 dos 2.570 de inteligência de um ativo de ponta); seguir
  a fase esticada daria uns 1,6 a 2 vezes o treino das duas primeiras semanas, e o muro, a arena e os chefões mudariam.
  Pelo mesmo motivo, a linhagem (que soma força na defesa e na arena) conta os níveis 15, 35 e 100
  (`petlegacy.LINEAGE_LEVELS`), como contava.
- **O que muda de propósito:** a forma, o jeito, a segunda forma e a forma rara saem mais tarde; a personalidade age
  com a força da fase (`AGE_WILL`), então o filhote fica quieto até o 25; o marco da vida "Chegar a adulto" pede o 100;
  a pesquisa do Monstrodex sobe de grau com a fase de agora. O desenho de cada fase é o mesmo.
- **A sugestão que levou a isto** (o mimo e o respeito separados, com a tendência do jeito e os cortes no manual) foi
  feita no mesmo dia, a pedido do dono, na forma recomendada: na Ficha, duas barras sem número e o jeito de hoje em
  palavras, com o vizinho a até `pet.STYLE_NEAR` pontos ("hoje sairia Disciplinado, quase Sereno"); os números só no
  manual (`STYLE_WILD`, `STYLE_GAP`, `RAISE_START`, tirados do código); pelo token, `pet.raising`, só para o dono.
  Um detalhe que a análise achou: quem nasce (30 e 30, o vínculo 30) está no Arisco, e a criação é que tira.
- **Conferir em 14/12:** a mediana de chegada a cada fase no diário (a régua deste texto) e se algum ativo ficou sem
  forma tempo demais.

## O degrau do covil: um grau a cada 10 níveis (08/12/2026, decisão do dono)

O dono (07/12): "uma hora você tá dizimando tudo e no outro lvl não tá tirando nada"; "ou os bichinhos tomam hitkill ou não
sentem os ataques". A medida (`docs/bichinho-covil-degrau.md`, `scripts/bichinho_covil_degrau.py`): um grau eram 50 níveis
de defesa, 37 vezes a vida e o golpe do anterior, e a faixa em que o chefão cai entre 3 e 60 minutos tem uns 45 níveis; 93%
dos 410 chamados de 23/11 a 07/12 caíram em até 5 minutos. O dono escolheu a opção A com as três recomendações:

- **O degrau de 10 níveis** (`petlair.STEP`, umas 2 vezes a vida por grau): 4,5 graus de luta de verdade por bichinho, e o
  arcano começa a cair dois graus antes da beira. A força de verdade e as builds ficam como estavam (o expoente na força, a
  conta côncava do evento, foi medido e recusado: espalhava a beira pela build).
- **A conversão uma vez** (o esquema 89): o melhor grau, os vencidos na semana e os chamados guardados viram o grau do
  mesmo nível (5 × grau − 4; o XII vira o LVI). Ninguém perde nem ganha lugar.
- **O prêmio pelo nível** (`petlair.worth`): o prêmio e a comida rara de um grau são os do grau de antes no mesmo nível; o
  X de antes é o 46 (o objetivo da vida). **O grau vencido pela primeira vez paga 1/5** do prêmio grande (`NEW_PART`: as
  quantidades e as chances do item, da pedra, da relíquia e do ovo), então subir 50 níveis rende o mesmo de antes; nas
  semanas seguintes ele paga inteiro.
- **As repetidas da semana ficam coladas no melhor** (`WINDOW` 2, agora a 10 níveis uma da outra): lutas de 7 a 30 minutos,
  o "uma vez que consegue derrotar, farmar precisa ainda ser difícil" de 16/11.
- **Os saltos da defesa no 2.000, no 4.000 e no 6.000 ficam** (o dono: "é tipo quando muda de normal, nightmare e hell do
  Diablo, é pra ser algo a ser sentido").
- **Próximo:** o teto de nível dos itens (o dono: "parece que precisa dar uma encolhida"), medido antes de mudar.
- **O grau novo também custa a parte dele** (08/12/2026, a pergunta do dono: "se agora ele dá menos recompensa, o custo ficou
  menor?"): não tinha ficado. Subir 50 níveis passou a pedir cinco chamados, cada um com a comida inteira (40 comuns e 5
  vezes a rara), pelo prêmio de um. Agora o chamado num grau ainda não vencido come a parte dele (`petlair.cost` com
  `NEW_PART`: 2 comuns e um quinto da rara, no mínimo 1), e subir 50 níveis custa perto do que custava (10 comuns e de 5 a
  15 raras, contra 8 e de 7 a 14).
- **O número do grau** (08/12/2026, o dono: "arrebentou o layout"): em algarismos romanos até o X e, dali em diante, em
  arábicos (`petlair.roman`): o CCCXXXI não cabia nos botões nem se lia. A página já mostrava assim o grau do mapa e da arca.

## A Reunião e a Rainha na escala da Arena (08/12/2026, a opção A, decisão do dono)

A análise da Rainha de outra sessão mostrou a força de verdade espalhada em mais de 100 ordens de grandeza (o nível dos
itens, 1,088 vezes por nível). O dono: "essa escala de grandeza quebra o jogo, mas acho que opção A pode resolver"; "1 em
ambos"; "não gosto da ideia da rainha batendo com base em força de alguém, ela deve bater do jeito que ela é"; "precisa doer
até mesmo no tank lvl alto e quem não for tank ou não for lvl alto vai cair, cair não é um problema eles voltam". A medida e
as tabelas: `docs/bichinho-chefoes-arena.md`, `scripts/bichinho_chefoes_arena.py`.

- **A Reunião:** os bichinhos de verdade (`petreunion.brawler` sem nivelar, a escala da Arena) e o dano de cada um nos
  irmãos pela conta côncava do evento, dentro da luta (`tame`). A vida (`HP_UNIT` 7.820.000) leva a sala de todos ao tempo de
  antes; sem a conta mais forte, 5,5 h (antes, não caía); com ela em dobro, 3,4 h.
- **A Rainha:** os bichinhos de verdade, a conta côncava somada (sem a regra da multidão) e o golpe de um tamanho só
  (`petlair.QUEEN_MID`, 5 vezes a vida do meio das três contas mais fortes): o tanque nível alto perde 1,3 vida por rodada.
  A vida (`QUEEN_POINTS` 1.070) deixa as três contas mais fortes juntas no limiar das três horas; uma sozinha leva 7,2 h,
  duas 3,7 h, todas 2,5 h. Um item a mais muda uns 6 minutos em três horas.
- **O chefão de evento e o covil ficam como estavam** (medido: o evento já tem a conta côncava, e a A pesaria nos novos;
  o covil é a escada de cada um).

## O salto do covil (08/12/2026, a ideia do dono)

O dono: "uma coisa que vale agora pra não deixar tão lento o covil é por uma opção de invocar níveis acima pagando o custo por
nível e recebendo todos bônus. Exemplo: estou no 10, quero ter opção de ir pro 11 e também de ir pro 15 e 20 direto, mas pro
15 eu pagaria 5× o custo e receberia 5× a recompensa". Com o degrau de 10 níveis, subir 50 níveis passou a pedir cinco
chamados. O salto (degrau 4 da escada, um parâmetro do chamado): até `petlair.JUMP` (10) graus acima do melhor; o chamado come
a comida de cada grau novo do caminho (`path_cost`, cada um na parte dele) e, se o chefão cai, paga o prêmio de cada grau
(`settle`, `jump_from`), numa arca só, com todos os graus vencidos na semana. Pela mesma conta, saltar custa e rende o mesmo
que subir um a um: muda o tempo e o risco (se o chefão do grau alto não cai na hora, a comida dos graus todos foi gasta). A
página mostra o salto de 5 e o de 10 (`view`, `jumps`).

## O baú cheio guarda o melhor e diz o que virou pó (08/12/2026, a sugestão #49 da caixa)

- **O pedido:** com o baú cheio, o jogo desmontava itens sem dizer quais; a defesa trouxe 6 itens e o boletim dizia "2
  itens".
- **O que a medida achou:** o boletim e o caixote do lugar só contavam o item que entrou; o aviso existia só na defesa, só
  para o raro ou melhor, com uma linha por item (282 numa conta); e o deslocamento só olhava o comum e o incomum. Com o
  baú cheio de raros (5 das 11 contas com itens, 08/12), o épico e o lendário novos viravam pó: 185 raros, 18 épicos e 4
  lendários desde 01/12, só na defesa.
- **A decisão do dono (opção B, das três da análise):** o item novo tira o lugar do pior guardado de raridade menor
  (`petgear.spare_for`: a raridade, o nível e o mais antigo; fora de uso, sem refino e que não é relíquia). O que virou pó
  vai pelo nome ao boletim da hora (`scrapped`, `dusted`), ao baú do lugar (`dusted`) e à linha do covil, da Rainha e da
  Reunião. A linha do diário por item saiu: o boletim da hora a substitui. O lendário da Rainha entra mesmo cheio, como o
  da Reunião (um prêmio garantido não vira pó).
- **O que ficou de fora:** o cadeado por item (a opção C). O refino já protege o item cuidado; o cadeado volta se um raro
  de conjunto sair e alguém reclamar.
- **A economia:** cada troca paga o desmanche do raro (8 de pó) em vez do épico (20); o pó sobra. A análise está em
  `docs/bichinho-sugestoes/49-bau-cheio.md`.

## O prêmio dos chefões sai na hora (08/12/2026, a pergunta do dono)

O dono: "Ainda precisamos da demora toda pra receber os prêmios dos chefes? Agora com a batalha online imagino que dá pra
entregar os prêmios antes". A espera de 20 min (`petdefense.BOSS_SETTLE`) existia porque cada conta contava o próprio dano
quando a defesa dela andava, e a de quem não olhava só andava na varredura, a cada 10 min. Desde a luta ao vivo (`petlive`,
05/12), a rodada fecha uma vez para todos, com a parte de cada conta, e a queda sai nesse fechamento: quando o chefão cai, o
dano de todos já está gravado. A espera virou zero (degrau 1 da escada: um número). O único caso que dependia da varredura,
a Reunião que acaba com um irmão de pé, fecha as rodadas que faltam antes de pagar (`petlive.finish`). O prêmio, as chances
e a economia são os mesmos. Medido de 05 a 08/12: a mediana da espera era 20 min no covil (229 baús) e 23 min no chefão de
evento (58 baús, o p90 27 min).

## Os prêmios dos chefões acompanham o grau (09/12/2026, a decisão do dono)

O dono, sobre a Reunião: "achei pouca miscelânea que caiu, podia trazer mais comidas raras, pó caiu pouco, remédio nem
caiu"; sobre o covil: "quando alguém invoca covil e eu participo, ganho algo?"; e a Rainha "condizente com tempo esperado
pra derrotar/dificuldade vs os recursos totais". A medida (`docs/bichinho-premios-chefoes.md`,
`scripts/bichinho_premios_chefoes.py`): o pó da Reunião era 3% de um dia de quem joga muito, quem ajudava no covil só levava
fragmentos (522 de 1.443 de relíquias que a conta não tinha), e a Rainha estava certa no tempo (2,6 h para as três mais
fortes) e leve no prêmio (200 de pó, a relíquia em 10%). O dono aprovou as seis opções ("nada me pareceu exagero"), todas no
degrau 2 da escada (ligar o que existe):

- **A Reunião:** o pó pelo grau do recorde (`PO_K` 0,5 + a parte, no mínimo o de antes), a comida rara de cada irmão (a de
  um chamado do covil no mesmo grau) e um remédio comum para quem esteve em alguma queda. A trava da energia foi auditada: é
  1/14 do remédio comum que o boticário vende, e o guaraná continua em 3 por dia.
- **Quem ajuda** (no covil e na Rainha): o pó do grau × (0,1 + 0,4 × a parte), no mesmo portão dos fragmentos. No covil, a
  metade desde 29/12/2026 (abaixo).
- **A Rainha:** o pó de 10 chamados no melhor grau e a relíquia lendária garantida na 3ª vitória sem ela.

A dificuldade da Rainha ficou como estava. Conferir em 16/12: o pó (`scripts/bichinho_fluxo.py --res po`; a previsão é +10%
do que entra) e a comida rara de quem chama o covil.

**Quem ajuda no covil leva a metade desse pó (29/12/2026, o ok do dono à medida da economia):** × (0,05 + 0,2 × a parte,
`petlair.HELP_PO`). O corte de 20/12 (`NEW_PART`, o grau novo paga 25%) baixou o pó de quem chama e deixou o da ajuda inteiro. Nas
466 ajudas em grau novo de 22 a 28/12, quem ajudou levou 133 de pó em média, e quem chamou e gastou a comida, 82. A ajuda era 27%
do pó que entrava, e o pó sobra (191 mil guardados). Com a metade, são 67 contra 82, e entram uns 31 mil de pó a menos por semana
(14%). Com a mesma parte do dano, quem chama leva mais no grau novo; quem ajuda batendo muito mais que quem chamou (é o comum: 55%
do dano contra 23%) ainda pode levar mais. A ajuda contra a Rainha não muda (`QUEEN_HELP_PO`).

## O Berrante de laço, um por semana (09/12/2026, pedido do dono)

- **O pedido:** "O berrante que chama pros chefes, vender apenas 1* por semana e dar um nome composto pra ele igual aos outros."
- **A regra:** o Berrante dos amigos virou o **Berrante de laço** (ele chama os amigos de laço; segue "de reforço" e "de
  comando") e sai do ferreiro **um por semana por conta**, por 4.500 moedas, em qualquer nível. A semana é a ISO, a mesma
  marca na conta do Elixir do avesso (`petshop.week_open`, `<chave>_semana` em `pet_mats`). Saiu o bônus do ferreiro 4 (o
  segundo pelo preço do primeiro e o terceiro caro): o nível 4 fica com "mais épicos". O que já estava guardado continua.
- **Medida:** em 16 dias, 25 vendidos, só para duas contas (14 e 9). Com um por semana, o chamado vira a decisão da semana.
  A escada parou no degrau 1 (um número) com o limite semanal que já existia.

## O Berrante do rancho (09/12/2026, pedido do dono)

- **O pedido:** "Novo berrante esse precisa liberar em lvl mais alto do ferreiro e precisa de um valor que vai fazer alguém
  pensar bem antes de ter que usar ele, o berrante que traz os seus bichinhos do rancho pra ajudar na luta contra os chefes."
- **A escada:** degrau 4 (estender). O chamado dos amigos (`petcall`: a prévia, o tudo ou nada, a volta sozinha, o "Tirar de
  lá"), o morador que já luta na Arena com o que veste (o ofício para enquanto ele luta) e o limite semanal do Elixir. Nenhum
  recurso novo; a família dos berrantes vai a quatro, e o bônus do ferreiro 4 saiu (o Berrante de laço, acima).
- **A medida antes** (`scripts/bichinho_berrante_rancho.py`): no chefão de evento, que é nivelado, o morador bate de 0,25 a
  0,68 do ativo (numa conta, 3 vezes). Três regras foram postas lado a lado: o morador somado na conta (A), como parte própria
  dentro da regra da multidão (B) ou fora dela (C). Na conta com três moradores e três bichinhos de outras contas no lugar: A,
  −11% para a conta e −28% para cada outro; B, +117% e −28%, e o time +8%; C, +202%, 0% e +51%. A recomendação era a C.
- **A decisão do dono:** a B. "Não gosto de fica criando exceção onde não precisa [...] não tem motivo pra ser uma exceção se
  o chamado for visualmente parecido com o dos amigo o jogador vai ver isso." O morador é uma parte própria (a conta côncava
  dele, `petlive.free_points` com `part`), entra no N da regra da multidão, e a soma das partes vai para a conta: um prêmio só.
- **O preço:** 300.000 moedas (o dono), no ferreiro 7 (o nível da pedra semanal), um por semana. As contas mais ricas ganham
  de 170 a 285 mil moedas por dia: é mais de um dia de renda, e vale mais que o prêmio de uma queda.
- **Onde vale:** em todos os chefões (o dono): o de evento, o chamado do covil, a Rainha e a Reunião. No covil e na Rainha a
  força é a de verdade, e o morador muito abaixo do ativo quase não pesa; a prévia mostra isso.
- **Sem spoiler** (o dono: "tanto na rainha quanto no chamado dos 3 não pode dar spoiler se o time atual vence ou não"): na
  Reunião e na Rainha, a prévia dos dois berrantes (o de laço e o do rancho) não traz a previsão do time nem a ajuda de cada
  um (`petcall._secret`). A Reunião já era assim; a Rainha passou a ser.
- **O resto, decidido aqui:** até três moradores (o mesmo teto dos amigos), um chamado do rancho por chefão, sem devolução do
  berrante (quem tira é o próprio dono, diferente do amigo que se tira sozinho), e o morador não ganha prêmio nem experiência à
  parte. Enquanto ele luta, a expedição, a Arena, a troca e a mudança para a reserva esperam. O esquema do banco não muda.
- **Conferir em 7 dias:** os berrantes do rancho vendidos, os chamados, as quedas com e sem moradores e a parte das outras
  contas nesses chefões.


## A experiência do covil: só o grau novo, com o teto do X (09/12/2026, a decisão do dono)

O dono: "parecia que covil tá dando experiência de mais... comparado a todo rotimo de jogo, isso pode tá ajudando a quebrar
o jogo". A medida (`scripts/bichinho_xp_covil.py`, `docs/bichinho-xp-covil.md`): de 02 a 08/12, o covil foi de 78% a 92% da
experiência das três contas que chamam (35 mil a 103 mil na semana), contra 800 a 3.300 das que não chamam. O prêmio era
`20 × worth`, sem teto: um chamado no grau 300 dava 1.216, um dia e meio de defesa. Com o teto do item em 12 vezes o nível
(`petgear.cap`), a experiência virava item mais alto, mais força e mais grau: a bola de neve que separa as contas.

- **A decisão (a opção B, das duas medidas):** a experiência do covil sai só no grau vencido pela primeira vez (acima do
  melhor da conta naquele chefão) e para de crescer no X de antes (`petlair.XP_GRADE` × `min(worth, TIERS)` × a parte do
  grau novo: no máximo 40 por grau). Repetir o grau dá o item, o pó e as moedas, sem experiência. Na semana medida, o covil
  daria 20.300, 21.420 e 0 nas três contas (era 94.345, 52.244 e 27.840). A opção A (só o teto) daria 20.300, 26.400 e 6.400.
- **Sem conversão (a decisão do dono):** quem já subiu fica com o nível. Medido: refazer a vida pela B tiraria de 120 a 260
  níveis das três contas, e o muro delas não mudaria (de 0 a 2 níveis): a força está nos itens, que ficam. O que a conversão
  tiraria de verdade são os talentos (um refazer de graça) e o teto do item abaixo dos itens que elas já usam.
- **O salto (`JUMP`) fica como está:** o ×20 e o ×50 cobrando e pagando só o destino esperam a medida da recompensa.

## A Noite da Arena (09/12/2026, pedido do dono)

- **O pedido:** "um evento de Arena por semana, ou seja em determinado horário vai ter evento pra que seja atrativo todos
  colocarem seus principais na arena", com a opção de chamar o evento no painel do administrador.
- **O problema, medido** (`scripts/bichinho_arena_noite.py`, 7 dias): a Arena roda o dia todo (475 ciclos por dia), mas com
  os moradores. As três contas mais fortes lutaram de 2.850 a 2.940 ciclos com morador e 4, 10 e 478 com o ativo. O ativo
  na Arena custa a defesa e, nas horas do chefão de evento, o chefão (a maior torneira de itens e moedas).
- **A escada:** parou no degrau 3 (recontextualizar). A luta é a Arena contínua de sempre; a agenda e o aviso são os da
  Reunião dos Filhos; o prêmio é o de um irmão da Reunião (as moedas e o pó pela parte, o pó pelo grau do recorde) e uma
  pedra; o lendário sai como o da Reunião, sorteado pela presença (os ciclos lutados no lugar das quedas vistas). O baú é o
  da liga, na Arena, com a marca da Noite. Nenhum recurso, tabela do banco ou luta nova.
- **A hora:** sábado, das 20h às 22h, na folga entre o chefão de evento das 16h (acaba às 19h) e o das 22h. Pôr o ativo na
  Arena custa só duas horas de defesa: de 400 a 2.400 moedas nas contas de hoje, perto do que a parte paga.
- **A parte e o lendário** (a trava "sem liga nivelada"): a parte (os pontos sobre os do 1º da Noite) paga o esforço do
  farm; o lendário não depende da força, só de ficar. Simulado com os ativos de hoje: o 1º faz 175 pontos por ciclo e o 2º,
  21; com 9 contas a Noite inteira, cada uma tem 11% do lendário. O 1º leva 3.000 moedas e 758 de pó; quem fica atrás leva
  perto de 1.030 moedas e de 100 a 290 de pó.
- **Deixado para o dono:** o ovo da Reunião pela presença (opção B: um ovo raro ou melhor por semana para quem fica, mais
  um sorteio de ovo além da Reunião e da Rainha) e o lendário para o 1º do placar (opção C, recusada na recomendação: iria
  sempre para a mesma conta).
- **No painel:** Admin → Chefões chama uma Noite fora da agenda (o tipo Arena, sem potência), na hora ou marcada. Duas
  Noites não se cruzam, para o placar não pagar duas vezes.

### O campeão da Noite e a Trombeta do Desafiante (09/12/2026, pedido do dono)

- **O pedido:** "o campeão do evento e quantas vezes acumulado ele tá", e um prêmio "diferente [...] algo único que só se
  tem lá", no estilo do troféu do dia. O dono recusou três opções (o cinturão visual, o cinturão com efeito por uma
  semana e um único novo) e pediu "um item consumível temporário que dá alguma coisa diferente pro jogador", com pesquisa
  em outros jogos.
- **A pesquisa:** as recompensas rápidas dos idle (o [AFK Arena](https://afk.guide/?p=5151) dá 2 h de rendimento na hora),
  os escaravelhos e fragmentos do Path of Exile, que põem uma mecânica no mapa ou abrem um chefão
  ([poewiki](https://www.poewiki.net/wiki/List_of_Scarabs), [maxroll](https://maxroll.gg/poe/resources/scarabs)), e os itens
  de 30 minutos do Pokémon GO (o [ovo da sorte e a estrela](https://pokemongohub.net/post/wiki/special-items-lucky-egg-star-piece-lure-module-incense/)).
  O dono escolheu a do Path of Exile: a Trombeta do Desafiante.
- **A regra:** o campeão é o 1º do placar da Noite entre quem levou o baú (no empate, os dois), e a conta guarda a contagem.
  Ele leva uma trombeta. Tocada num lugar de defesa, ela chama na hora um chefão de evento para todos, por 1 h (o degrau
  3: a sessão de evento do painel, agora na mão de quem joga). Ela só toca fora das janelas do chefão da agenda, para
  nunca tirar o evento de ninguém. Quem bate leva o prêmio de sempre; quem tocou leva um épico ou melhor se ele cair com
  a conta batendo.
- **Por que não um efeito só do campeão:** a conta mais forte faz 8× os pontos da segunda e venceria quase toda semana.
  A trombeta é boa para todos: é mais um chefão de evento na semana (são 28 na agenda), e o a mais do campeão é um épico.
- **O desenho da trombeta** é do `bichinho-arte`: por enquanto ela aparece só pelo nome, no cartão da Arena e no baú.

### A escalação da Noite e o prêmio de quem não vence (09/12/2026, pedido e decisões do dono)

- **O pedido:** "o ideal seria já nesse tempo [antes do evento] poder selecionar quem vai batalhar e quando chega na hora
  ele sai sozinho de onde tá, vai pra batalha e no fim volta". E, sobre o prêmio: "os prêmios mesmo de quem não vence
  precisam ser no mínimo bons, pra não desincentivar: mesmo perdendo ele precisa ter ganhos, a ponto de querer ir em vez de
  farmar uma defesa".
- **A medida antes** (`scripts/bichinho_arena_noite.py`, o banco de 09/12): as três contas mais fortes já levavam o baú sem
  abrir o jogo, com um morador no posto da Arena o tempo todo (de 2.846 a 3.053 ciclos na semana; a semana tem 3.360), e o
  ativo quase nunca ia. Duas horas fora custam a defesa (de 417 a 2.472 moedas, de 0 a 0,26 item), o ofício do morador é
  quase nada (12 moedas), e o muro não cai (o nível e o recorde ficam). Contra o baú de antes, a conta 37 perdia 1.298
  moedas por Noite, a 5 perdia 644 e a 70, 53.
- **A escada:** degrau 2 (ligar o que existe). A ida é a viagem de sempre (`pet._travel`, e o posto da Arena para o morador),
  a volta é a da feira (`pet.market_home`: a origem, e o rancho se ela não vale mais), quem leva é a rodada da Arena (a cada
  30 s) e a marca fica no estado do bichinho (`night`). Nenhuma tabela, recurso ou tela nova além do bloco da escala.
- **As decisões do dono** (que substituíram as opções A, B e C da proposta):
  1. A escala vale só para a Noite anunciada ou em andamento: abre com o selo (`TEASE`, 48 h antes) e vale durante a Noite.
     Entrar na Arena durante a Noite é escalar.
  2. O ativo ou um morador que não esteja numa expedição. O escalado não começa expedição que volte depois do começo.
  3. Na hora, a Noite tem prioridade sobre tudo: dormindo, é acordado e levado; no chefão ou no covil, sai da luta (o dano
     dado continua contando).
  4. Durante a Noite, ele fica preso na Arena ("isso evita o abandono de quem está perdendo"): nem a troca de ativo, nem a
     viagem, nem a volta do posto.
  5. Só os escalados lutam. O morador posto sem escala fica de fora e volta a lutar no fim.
  6. No fim, volta sozinho para onde estava (a regra da feira).
  7. O baú continua pedindo `PRESENCE` (10) ciclos.
  8. O lendário só é garantido se a Noite somar um mínimo de pontos; abaixo, o sorteio continua com as chances normais.
- **O que decidi dentro disso:** um escalado por conta (a Arena já é um lutador por conta), e escalar outro troca; o ativo
  que já estava na Arena quando a Noite começa, sem ninguém escalado na conta, é o escalado (estar na Arena no começo é
  entrar nela); o escalado que não pôde ir (numa expedição, na reserva) é tentado de novo a cada minuto até o fim; nada de
  descanso durante a Noite, nem o cochilo da personalidade (o dormindo não luta).
- **O mínimo do lendário** (`LEGEND_MIN`, 5.000 pontos, `--minimo`, os ativos de hoje com 8 ciclos levados aos 40): 2 contas
  fazem de 240 a 1.830 pontos, 3 de 1.065 a 3.705, 4 de 1.745 a 5.240, 5 de 3.765 a 8.540, 6 ou mais de 7.660 para cima e as
  9 de hoje, 9.875. Com 5.000, a Noite cheia dá lendário com folga (quase o dobro) e a de 2 ou 3 contas não dá.
- **O piso do baú** (até 29/12/2026, veja o próximo item; `FLOOR`, 1,25 vez a defesa das 2 h da conta, a média dos 7 dias antes no `pet_flow`): as moedas nunca
  ficam abaixo disso. O pó já ganhava (a defesa quase não dá pó: no máximo 7 em duas horas, e o baú dá de 96 a 758). Por
  conta (antes → agora, em moedas; a defesa de 2 h entre parênteses): 37: 1.174 → 3.090 (2.472); 5: 1.020 → 2.080 (1.664);
  70: 1.106 → 1.449 (1.159); 68: 1.013 → 1.132 (905); as outras cinco não mudam (o piso fica abaixo da base). Na semana, a
  Noite paga 14.877 moedas em vez de 11.439 (0,21% das moedas de todas as contas, antes 0,16%) e o mesmo pó (2.222, 1,5%).
- **As moedas somam metade da defesa parada** (29/12/2026, a proposta da medida da economia, no lugar do piso acima). O piso só
  contava a moeda do nível, e a defesa paga umas sete vezes isso no desmanche dos itens que caem nela: na Noite de 26/12, as quatro
  contas mais fortes levaram de 13% a 25% do que ela daria nas duas horas. O dono: "por hora deixa a noite da arena rendendo mais da
  forma que tá é evento semanal vs cotidiano diário". A primeira dose, o piso de 1,25 vez já com o desmanche, dava a elas de 7,7 a
  18,7 mil moedas, e ele achou demais: "você foi muito agressivo, em vez de ir de 1 a 3 mil pra 8 a 19, poderia ser pra 5 a 9 algo
  assim". Passou pelo design.
  - **A regra** (`petnoite.chest`): a parte do placar paga como antes (1.000 a 3.000), mais metade (`DEFENSE_K`) do que a defesa
    daria nos ciclos em que o ativo lutou, com o desmanche (`DEFENSE_SRC`).
  - **O efeito, com a Noite de 26/12:** 4,1, 5,5, 8,9 e 9,2 mil nas quatro mais fortes, e 37,2 mil moedas na Noite inteira, em vez
    de 14,4 mil (0,4% das moedas da semana a mais). Cresce com a defesa: com a de 29/12, a campeã chegaria a 10,4 mil. O pó, a
    pedra e o item não mudam.
  - **Uma soma, e não um piso menor:** 0,6 vez a defesa daria de 3,7 a 9 mil às quatro, mas acima dos 3 mil que os pontos pagam no
    máximo, e a colocação não mudaria as moedas delas.
  - **Só os ciclos do ativo:** é quando a defesa para. Com a metade inteira para todos, quem chegasse às 21h30 faria os 10 ciclos do
    baú, defenderia o resto e sairia com mais que quem ficou as duas horas; e com um morador na Arena, a defesa nem parava.
  - **O que ainda pesa contra ir:** em moedas, as quatro levam de 60% a 73% do que a defesa daria. A favor, o pó (de 217 a 866
    naquela Noite, contra 13 a 26 da defesa), a pedra, o sorteio e a Trombeta.
  - **A Hora dos Chefes** fica com o piso de 1,25 vez a moeda do nível: lá, cada chefão que cai já paga a defesa parada
    (`petdefense.event_prize`).
- **A saúde cheia na Noite** (09/12/2026, o dono: "Pode deixar eles Full antes de enviar e ao voltar volta como estavam?"):
  o escalado doente às 20h ia, ficava preso e não lutava (`ROUND_MIN_HEALTH`, 30), sem ciclos para o baú. Agora, na Noite,
  o escalado lutando entra nos ciclos com qualquer saúde (o morto continua fora) e a força dele é contada com a saúde cheia
  (`pet._arena_fit`: a faixa da saúde e o "doente" da condição; a fome, ×0,6, e a tristeza, ×0,8, continuam valendo: juntas
  deixam 0,48 da força, e ele ainda luta). A saúde guardada não muda: nem cura de graça, nem apagar o que as 2 h fazem.
  Fora da Noite, nada muda. **Desde 25/12/2026** a regra é a mesma em todo evento e vale para as quatro barras: a fome e a
  tristeza também não pesam mais na Noite (a seção "Num evento, ele luta inteiro").

## A defesa ao vivo, a caça em todo lugar e as métricas do equilíbrio (09/12/2026, pedido e decisões do dono)

- **O pedido:** "agora a única batalha que não é ao vivo é a defesa"; trazer ela para o modelo da luta ao vivo, "sempre rodar
  na dificuldade de quem tá mais alto, mas cada um sobe sempre um nível ao passar", com todo mapa no estilo do Bosque, e
  "tornar tudo o mesmo modelo para facilitar no balanceamento". Antes, mais métricas: "nem todos materiais de entrada e saída
  conseguimos acompanhar, nem quantidade de quedas por lvl ou dps".
- **A medida antes** (`docs/bichinho-defesa-sala.md`, `scripts/bichinho_defesa_sala.py`): em grupo, cada conta já subia até
  o muro do amigo mais forte (na Praça, três de quatro contas estão de 1.400 a 2.400 níveis acima do próprio muro); "o mais
  alto" sozinho prendia todos no muro dele; cada um na própria escala com a subida de todos pela sala levava o grupo além do
  muro do mais forte (a opção B, descartada); a caça em todo lugar mexeu de -2% a +8% no muro de quem joga só.
- **As escolhas do dono:** carregar continua ("o jogo é pra ser multiplayer com esse apelo de um ajudar o outro"), um modelo
  só de equilíbrio ("não gosto muito da ideia de ter vários tipos de balanceamento"), tudo junto (as métricas, a defesa ao
  vivo e a caça), todos do lugar na sala, e o troféu da Arena como um nível a mais a cada quatro rodadas vencidas.
- **Como ficou** (`petlive.waves`): cada lugar da defesa tem uma luta sem fim na grade de rodadas de 100 s, que pausa
  enquanto um chefão está lá. A sala é todo bichinho acordado no lugar, de todas as contas (quem a conta não vê, sem nome).
  Ela luta no nível mais alto entre as contas dela que não estão no muro; vencendo, toda conta até esse nível sobe um (cada
  uma com o prêmio do nível dela) e quem está acima segura; falhando, quem deu o nível fica no muro com esta sala, e a próxima
  rodada desce. Com todos no muro, a sala segura sem lutar e a cena repete a luta do muro mais alto. O nível de cada conta
  anda no fechamento (a sala seguinte depende dele); o prêmio, o diário e o boletim, quando a conta anda (`credit_waves`).
  Sozinho, é a defesa de antes.
- **O que mudou junto:** quem chega num lugar vazio começa na rodada de agora; o reforço do Berrante deixa de lutar quando a
  meta é vencida (e volta na próxima conta de quem chamou); no Forte, vale a arrumação da conta que dá o nível; a ajuda
  (a moeda de quem ajuda) vale entre todos da sala, e o diário não mostra o nome de quem a conta não vê; a sala tenta o muro
  de novo quando muda de gente ou de humor (uma rodada a menos para quem está abaixo, cada vez).
- **A caça em todo lugar** (`petdefense.SURVIVAL`, menos o Forte): o caminho saiu do jogo (o motor ainda o tem, e os testes
  das mecânicas o usam). Os combos e os laços crescem bem mais depressa (todos juntos no meio): num teste, 12 combos viraram
  mais de 40 em duas horas. O que diferencia cada lugar e a dificuldade do fim do jogo (o protegido quase não pesa na caça)
  ficam para depois, cada proposta com medida, como o dono pediu.
- **As métricas** (`petmetrics`, esquema 90): o fluxo de tudo o que o bichinho ganha e gasta, com a origem (o gatilho da
  conexão anota as comidas, a experiência e as cápsulas; os materiais guardados entram por `petgear.give`/`take`; a energia
  gasta, pelo `energy`); uma linha por rodada da defesa (`pet_rounds`: a sala, o nível, o resultado e o placar de cada
  bichinho: o dano por canal, o segurado, o recebido, a cura, as abatidas, as quedas); a foto diária de cada bichinho
  (`pet_snapshots`); o uso das rotas por conta e dia; e a versão do equilíbrio (`BALANCE`) em cada linha nova. A leitura é o
  `scripts/bichinho_painel.py`, no jeito dos jogos com equilíbrio vivo: a taxa de passar por faixa de nível (a curva de
  dificuldade), o desempenho por jeito de lutar e elemento (a mediana e o p90, nunca só a média), as torneiras e os ralos de
  cada recurso, a distribuição do estoque e quanto cada conta foi carregada.
- **Conferir em 16/12:** a curva da defesa por lugar (`bichinho_painel.py --parte defesa`), quanto as contas sobem por dia
  contra a semana antes (o boletim), o crescimento dos laços, e o custo do servidor nas rodadas (o fechamento de cada sala).

## Um motor de luta só (09/12/2026, pedido do dono)

O dono: "a ideia era que fosse uma engine única, reaproveitada em cada contexto pra facilitar nosso balanceamento". A medida
(`scripts/bichinho_motores.py`) achou três motores: o da defesa, o da arena (também o do Apito e da Ficha) e o dos chefões
(o da arena com ajustes). Eles têm o golpe, o crítico, a roda, a escala do item e o efeito do elemento diferentes. O mesmo
bichinho tem 41% de crítico na defesa, 60% na arena e 75% nos chefões, e o poder contra chefão não tem o efeito do elemento.

- **A decisão:** um motor do jogador (como ele ataca, o ritmo, o crítico, o poder, os talentos e o elemento), uma ficha
  por chefão (a base: os golpes, o momento, a defesa) e o contexto como dados, por cima e com nome (o evento nivelado, o
  covil pelo grau, a fúria da Reunião, a dificuldade da Rainha, a camada do PvP). O dono: "é uma mudança muito grande, mas
  presumo que pra saúde do jogo vai ser necessário".
- **Como:** strangler fig com execução em paralelo (a escolha do dono, depois da pesquisa dos jogos grandes). O lutador
  novo nasce ao lado dos três, primeiro com diferença zero; cada contexto passa a chamá-lo quando bate; só depois cada
  diferença vira uma decisão medida, uma por commit. O trabalho fica no worktree `motor-unico`.
- **O que fica para o dono, na hora de cada etapa:** cada diferença a convergir (o crítico, o segundo elemento e o efeito
  do elemento nos chefões, a condição, os talentos que multiplicam), a escala do item na defesa (o logaritmo da arena,
  espremendo os números de 10^137, com a conversão uma vez), a camada do PvP na Ficha e a dificuldade da Rainha.
- A proposta, a pesquisa e as etapas: `docs/bichinho-motor-unico.md`. A sugestão #53 (as curvas das forças) entra por ele:
  `docs/bichinho-sugestoes/53-curvas.md`.
- **O checklist (10/12/2026):** o dono: "vamos fazer o checklist e ir atacando, sempre ao final de cada etapa revisamos
  novamente o checklist", e "revisamos em conjunto os talentos pra poder fechar o triângulo, eles podem não estar
  balanceados". Os itens e as revisões estão na seção 10 do documento, e a revisão é um comando
  (`scripts/bichinho_checklist.py`). A etapa 1 (o lutador único, `cardline/petfighter.py`, com diferença zero) está feita.
  A primeira revisão achou a régua do triângulo medindo os talentos de antes da árvore: pela árvore, o triângulo é outro em
  cada faixa de nível, e a revisão dos talentos parte dele.
- **A garra, a meta do triângulo e as métricas do motor (10/12/2026):** o dono escolheu a **garra A** (o relógio: a garra
  enche no tempo, no ritmo do centro do nível, `docs/bichinho-forcas-foco.md`). A meta: "pode ter valores diferentes ao
  longo da jornada, mas late game precisa ter essa meta de 65 a 80; hoje o que considero late game é por volta de 400,
  quando já fechou os talentos". As faixas de antes ficaram comigo, mais largas enquanto a build se forma: de 50% a 85% no
  nível 60, de 55% a 85% no 120 e de 60% a 85% no 200 (`bichinho_checklist.TRIANGLE`). A revisão dos talentos começa pelo
  tanque. E, antes da etapa 2: "antes de começar a pôr no novo motor, mesmo que só pra testar, é importante ver se ele tem
  as métricas e conseguimos distinguir da forma atual". Por isso as três entradas passam por `petfighter.route`, com o
  lutador conferindo ao lado no jogo de verdade e as métricas de cada motor (`bichinho_painel.py --parte motor`), antes de
  qualquer contexto trocar.
- **O tanque contra o golpe se resolve no golpe (11/12/2026):** às três opções que mexiam nos espinhos (as faixas na arena,
  o número menor, as faixas também na defesa), o dono respondeu: "nem a nem b nem c, calibre criando ou substituindo um
  talento do golpe que ajude ele a virar equilibrar". É a trava dele de 30/11 (o que está fraco ganha um talento contra quem
  o vence), que a proposta tinha deixado de lado. A resposta reaproveita uma regra e tira outra: **a Ponta da Lança** (que
  ninguém tinha) passa a ser a fresta dos Óculos do Grifo (o crítico atravessa a defesa, a guarda e os espinhos; 16% no grau
  I, 50% no V), a Mira de longe sai do jogo, e a fresta não soma (vale a maior), para a Lança com os Óculos não atravessar
  tudo. O tanque contra o golpe: de 86%, 96% e 99% para 84%, 79% e 72% no 120, no 200 e no 400; o custo é o golpe contra o
  arcano no 400, de 72% para 82%, que fica com a revisão do arcano. A medida: `docs/bichinho-motor-unico.md`, seção 12.
  **No mesmo dia, a Lança foi a 58% no grau V** (18,5% no I): a primeira medida era só a maré; nos seis elementos, o tanque
  ainda vencia o golpe em 85% no 400, e com 58%, em 76% (a seção 13). Segue abaixo dos 60% dos Óculos.
- **A garra no ritmo do centro (11/12/2026):** o dono, depois da proposta medida (`docs/bichinho-garra-relogio.md`): "ok pra
  b". Entrou a versão B' que eu recomendei: cada golpe enche a garra no ritmo do centro (a velocidade na média das forças)
  dividido pelo ritmo do bichinho, com a sobra guardada, e quem já solta um poder por golpe ganha a sobra em força. O relógio
  puro (a garra enchendo no tempo) ficou de fora: no 400, 78%, 82% e 57%, duas combinações dominantes e o arcano do topo com
  27% menos pontos na arena contínua. Com B', 76%, 72% e 74%, nenhuma dominante, o arcano do topo igual a hoje na arena e
  de 6% a 12% mais forte nos chefões; a defesa muda menos de 1%. A Ficha mostra o poder em segundos.
- **A vida dos chefões compensa a garra em todo lugar (11/12/2026):** o dono, sobre a Reunião (`HP_UNIT` de 6,7 para 7,4
  milhões): "pra mim ok na subida da vida se for pra compensar a dificuldade e manter como tava, o mesmo vale pra todo lugar".
  A mudança dos bichinhos não deixa os chefões mais fáceis: em cada contexto, a vida volta a dificuldade à de antes.
- **Pender pode; dominar não (11/12/2026):** o dono, "Só pra deixar registrado, não tem problema em ser um pouco mais pendente pra uma build em cima de outra, ainda mais quando elemento é forte quanto a ele; não vai ser sempre 60-80%, não tem como ser flat porque temos muitas variáveis; o que não pode ter é uma combinação dominante que não perde de ninguém ou que massivamente ganha da maioria". A meta de 65% a 80% é a média de cada lado do
  triângulo; a regra dura é outra: nenhuma combinação de build, elemento e personalidade sem derrota, nem vencendo por muito
  a maioria. A régua: `scripts/bichinho_matriz.py dominantes`. O limite vale no 400 ("se no 400 não tem dominante tá bom,
  durante o caminho não é um problema").
- **O arcano não tinha talentos a menos no jogo; tinha na régua (11/12/2026):** o dono, "acho que arcano tá com talentos a
  menos". A régua não gastava os pontos do arcano no talento do elemento (8 dos 80 sem gastar no 400), e era isso o golpe
  vencendo o arcano em 82%; com o talento, 72%, na meta. No jogo, o arcano tem nove talentos (os oito e o do elemento), como
  o tanque; o golpe tem dez. A régua passou a medir nos seis elementos, e o que falta ao arcano no fim é contra o tanque:
  a Fresta Arcana (o poder atravessa a guarda, 35% no grau V, só na arena). O dono escolheu criar o décimo talento ("pode
  criar o novo talento"), e o arcano fica com dez, como o golpe: no 400, 76%, 70% e 73% nos seis elementos.

## As curvas das forças (10/12/2026, a sugestão #53 da caixa)

A sugestão pedia o rendimento decrescente do crítico no ritmo, no alcance e na defesa. A medida (`scripts/bichinho_curvas.py`)
dobra cada força duas vezes: só a defesa acelerava (cada ponto valia mais que o anterior, porque somava na vida e também
segurava o golpe), e a lentidão da defesa batia num teto de 50% em 4 de 9 bichinhos.

- **A lentidão em faixas (no ar):** o teto de 50% vira as faixas do crítico (`petpower.slow`, `SLOW_BANDS`). Até 50% nada
  muda; depois, cada ponto custa mais. As faixas passam a ser uma função só (`petpower.band`), a curva de toda fração que
  cresce com as forças.
- **A defesa fora da vida (a opção A, aprovada):** a defesa deixa de somar na vida, e a vida por ponto sobe (2 → 2,32 na
  arena e nos chefões, 3 → 3,64 na defesa) para a mediana dos bichinhos de nível 30+ não mudar: de −9% a +9% de vida que
  aguenta, e quem perde é a defesa maior que a vida. No ar desde 10/12/2026 (o dono: "é bug e pode ajustar"); os dois alvos de
  fúria que pareciam cair (o Kraken e a Sombra Faminta) eram o ruído da régua, e nenhum chefão mudou.
- **O alcance não muda:** refeita a Noite de 09/12 com o alcance de todos igual, os dois líderes seguem com 85% dos pontos
  (eram 98%). Quem decide é a força, e a trava "sem liga nivelada" é do dono.
- **A velocidade e o alcance:** pelo foco e pelas faixas (a entrada seguinte, "O ritmo e o alcance pelo foco").

## A rajada guardada na Arena (10/12/2026, o relato do dono)

O dono: "a arena de hoje entre o Dante e o Jougofix é uma sequência desenfreada de golpe: o primeiro que chega no range do
outro evapora o outro"; e, vendo 20 golpes num décimo de segundo: "claramente é um erro, ainda mais pras duas builds que mal
investiram em velocidade, isso é inaceitável".

- **O defeito:** na Arena (e no desafio e no treino, que usam a mesma luta), o tempo até o próximo golpe seguia descendo
  enquanto o bichinho andava fora do alcance, recuava ou estava atordoado, e no primeiro passo no alcance o laço dos vários
  golpes no mesmo passo soltava todos de uma vez: o de 19 golpes/s chegava com uns 100. Agora o golpe fica pronto e espera
  (`petarena.brawl`). A defesa já parava no zero; a luta dos chefões guarda o tempo, mas dá um golpe por passo (vira uns
  segundos a 5 golpes/s), e o conserto lá vem com o reajuste dos chefões, que foram calibrados com ela.
- **Medido** (`scripts/bichinho_curvas.py duelo`, o desafio de 10/12 refeito): cada um vivia 1,2 s depois de entrar; agora,
  4,8 s, e 29 s com as faixas no ritmo e no alcance (aprovadas, a meta é de 20 a 30 s). As lutas das builds sintéticas ficam
  uns 30% mais longas. O tanque contra o arcano, no nível 60, cai de 17% para 2% (ele derrubava o arcano na rajada da
  chegada): o triângulo, em que o arcano já vencia o golpe em 80%, pede uma rodada própria.
- **O ritmo de quem não treinou velocidade:** o de 31 golpes/s treinou 15% em velocidade; os itens somam uma parte de todas
  as forças e triplicam a velocidade no fim do jogo, e o ritmo cresce com o número absoluto. Resolvido pelo foco (a entrada
  seguinte).

## O ritmo e o alcance pelo foco (10/12/2026, a sugestão #53 e o relato da arena)

O dono: o alcance de fora a fora da tela "é um erro, mesmo com os talentos, mesmo com muito status, mas todos terem o mesmo
alcance é um erro, o talento deve ser relevante"; o ritmo de antes "não deveria ser atingível mesmo com talento e muito
status", e "quem investe em velocidade de forma significativa e tem status precisa ter velocidade bem maior que quem não
investe, caso contrário a build de golpe não fica viável". E, sobre quem perde: "tudo bem perder força, era bug, não deveria
bater assim sem ter nada investido pra isso".

- **O foco** (`petpower.focus_k`): depois que a média das forças passa de 400, o ritmo é o de antes vezes 400 ÷ a média, e o
  alcance e os passos contam a força nessa conta. Vale a parte da velocidade e da destreza nas forças, não o tamanho delas.
  Só faixas no número absoluto não serviam: os itens somam em todas as forças, e no nível 200 o golpe veloz ficava só 1,3 vez
  à frente.
- **As faixas** (`petpower.band` com `unit`, `RATE_BANDS`, `REACH_BANDS`): o ritmo vale inteiro até 4 golpes/s, e o teto, 5 (um
  por passo da luta), ninguém alcança; o alcance tem o teto de cada tela (45 na arena, 55 na defesa), e o talento conta
  inteiro abaixo da dobra.
- **O que as faixas tiram vira força** no golpe e no poder (`petpower.cadence`, como o `GARRA_OVER` da garra), para o golpe veloz
  não perder dano por bater o que a animação acompanha.
- **O mesmo ritmo dos golpes nos três motores:** a defesa deixa de arredondar o ritmo para baixo (de 2,5 a 4,9 golpes/s dava o
  mesmo), e a Reunião deixa de guardar os golpes da caminhada. Na Reunião, o conserto deixava dois alvos de fúria abaixo do
  limite (a Gosmatriz e a Sombra), numa medida que as quedas embaralham. O dono escolheu (10/12/2026) que os dois medem o
  mecanismo, sem o ruído das quedas: o tempo no escuro da Sombra e a parte do golpe que a cria segura
  (`docs/bichinho-chefoes-identidade.md`, ponto de melhoria 15).
- **Medido** (`scripts/bichinho_curvas.py faixas`, `docs/bichinho-sugestoes/53-curvas.md`): o #72 vai de 23,1 para 1,7 golpes/s
  e o #163 de 19,6 para 1,4; o golpe veloz bate 2 a 2,4 vezes o golpe forte e perde a mesma fatia de dano que as outras builds
  (5 pontos a menos contra o golpe forte, igual contra as outras); o muro muda menos de 1%.

## O teto do ferreiro (11/12/2026, pedido do dono)

O dono: "nenhuma fonte deveria passar o teto da defesa mais alta da conta, pode até passar mas devia ser coisa pouca pra
poder destravar o teto". Depois da análise: "covil não me incomoda, se ele tá com base no lvl do próprio covil é justo o
item cair referente a isso; a rainha pode dropar itens mais fortes, não vejo problema; agora o ferreiro não pode, ele tá
atalhando tempo de farm e isso não dá".

- **A regra:** o estoque, a encomenda e a aposta do ferreiro vão até o menor entre o teto do bichinho (12 × o nível) e o
  recorde da defesa da conta (o maior `best` + o começo da região, como o item da defesa conta) × 1,1, no mínimo
  recorde + 50 (`petshop.smith_top`). Os preços da encomenda e da aposta seguem o nível novo.
- **Ficam como estão:** a defesa, a Trombeta, a Reunião e a Noite (já vão até o recorde), o marco (exige vencer o nível),
  o covil (o nível do grau vencido) e a Rainha (o teto do bichinho).
- **Não retroage:** o que já foi comprado fica.
- **Por que a folga de 10%:** a simulação do muro (`scripts/bichinho_muro.py`, na Praça, banco de 11/12) com os itens
  vestidos cortados no recorde: o muro para entre 0,97 e 1,10 × o recorde (o bichinho do administrador: 4.049 → 3.787;
  o de uma conta com bichinho alto e defesa atrasada: 3.271 → 2.786, abaixo do recorde). Com 1,1 × o recorde, o do
  administrador fica em 4.000: o muro anda.
- **O efeito em 11/12:** muda para quem tem bichinho alto e defesa atrasada. Três das nove contas ativas: o ferreiro do
  administrador ia até 5.184, agora 3.774; nas outras duas, de 6.036 para 3.142 (52%) e de 1.536 para 1.289. As demais
  ficam iguais, porque o teto do bichinho já é menor que o recorde. Antes, a aposta tinha dado um épico 5.450 com a
  defesa da conta em 2.857.

## Os prêmios do nível 10 de cada feirante (11/12/2026, pedido do dono)

O dono: "vamos por prêmios pra quem chegar no lvl 10 de cada feirante, os prêmios vão ser coisas únicas; encaixa cada um no
feirante que faz sentido e trabalhe pra que fique visualmente algo especial". Os quatro prêmios, um por barraca, valem para
quem está no nível 10 (`petshop.has_prize`; vale também para quem já estava lá):

- **Ferreiro, a Prateleira de Mestre:** um lugar a mais de item no rancho (`petranch._slot_bonus`). Na barraca, a tábua de
  ouro na parede, com o elmo dourado, o martelo e o brilho.
- **Boticário, o Leito de Ervas:** uma vaga a mais de morador, até 6 (`petranch._resident_bonus`). Na barraca, a rede de
  ervas de corda dourada, com a mudinha dormindo.
- **Quitanda, a Cornucópia:** o dobro da comida rara por dia, oito de cada (`RARE_DAY[10]`), e da quinta compra do dia em
  diante o preço triplica de novo (`RARE_BEYOND`: 121,5 mil na quinta, 364,5 mil na sexta). Na barraca, o corno de ouro com
  uma comida de cada elemento.
- **Ateliê, o Baú Dobrado:** o dobro do espaço do baú que a conta tem (`petgear.chest`; o de 140 vira 280, o de 60 vira
  120). As compras de baú seguem pelo baú sem o prêmio (`petgear.chest_base`), então comprar o de 140 ainda dobra para 280.
  Na barraca, o segundo baú de ouro lado a lado com o primeiro.
- **O Monstrodex em 75% deixou de dar a vaga de morador** (a chave `dex:vaga` ficou, para não repagar quem já recebeu): agora
  dá um lugar de item no rancho. Quem tinha recebido a vaga de morador perde essa vaga até chegar ao boticário 10.
- **A leitura que escolhi no "triplicando o valor, quando passar o teto atual":** o triplo a mais só da quinta compra em
  diante (as quatro de antes não mudam). Se o dono quis outra coisa, é uma constante (`RARE_BEYOND`).
- **Não medido:** a economia do baú e da comida rara não foi medida contra o banco; a quinta rara custa 121 mil, perto do
  que as contas mais ricas ganham por dia (170 a 285 mil).

## A Rainha das Doze em duas fases, a etapa 1 (11/12/2026, decisão do dono)

A Reunião dos Filhos passa a ser a porta de todos para a Rainha, sem fechar a chamada avulsa com as doze relíquias (as
"duas portas"; a avulsa muda na etapa 3). O degrau da escada: ligar (a Reunião chama a Rainha que já existe, a mesma linha
do grau 0 em `pet_bosses`, a mesma luta solta), sem sistema novo de chefão.

- **O horário:** a Reunião começa às 16h da terça (era às 19h), com a mesma batalha (a vida `HP_UNIT`, a luta e a janela
  de 5 h, até as 21h). O dono recusou mexer na vida dos filhos ("mais um complicômetro pra ficar balanceando"). As terças
  de antes de 11/12/2026 ficam às 19h (`HOUR_BEFORE`, `SINCE`): o que aconteceu não muda.
- **A janela da agenda** vai das 16h até o fim mais tarde da Rainha (21h + 15 min + 3 h = 00h15), porque a agenda é uma
  função do tempo, sem o banco: os eventos comuns das 16h e das 22h da terça saem (antes, só o das 22h), mesmo na semana
  em que a Rainha não desce. A Noite da Arena (sábado) não muda.
- **A fase 2:** o último filho cai dentro da janela, e a Rainha desce no mesmo lugar 15 min depois (`PREP`), por 3 h. As
  três cabeças são os filhos da noite na ordem em que caíram (`pet_bosses.heads`), e cada uma entra sem fúria (na avulsa,
  a segunda e a terceira vinham furiosas pela vida). A imunidade de 20 min fica. Com filho de pé às 21h, ela não desce.
  O aviso da preparação vai no sino e no celular de todas as contas com bichinho vivo.
- **O prêmio repartido:** a fase 1 não muda. A fase 2 só paga se ela cair: pelo dano, o pó e as moedas de um irmão e os
  fragmentos dela (`QUEEN_HELP` × a parte); pela presença na queda, 1 cristal e "a Rainha choca o ovo da noite" (o ovo da
  Reunião fica esquentando, `pet_eggs.warm`, e, se ela cair com a conta lá, passa para a tabela só do épico para cima: o
  lendário de 3,4% para 17,4%, o mesmo ovo); e um ovo lendário sorteado entre quem estava. Tudo na arca dela, com a parte
  de cada um e as cabeças, para a etapa de apresentação.
- **Os números** (`scripts/bichinho_rainha_reuniao.py`, o banco de 11/12, as 7 contas da Reunião de 08/12 na queda, cada
  uma com 1/7): +2.127 de pó por semana sobre 173.583 (1,2%), +7 cristais sobre 55 (+13%), +9.000 moedas, um ovo a mais
  (o lendário sorteado). A luta dos filhos não mudou: a régua (`scripts/bichinho_chefoes_habilidades.py --conferir`)
  segue com os 117 alvos de pé.
- **Fica para depois:** a luta da cabeça nova (a cabeça só cansa com a resposta do filho: a etapa 2), o desenho da
  descida, da contagem e do relatório final (o `bichinho-arte`) e a chamada avulsa (a etapa 3). Quem veio de fora para a
  Reunião (a visita à fronteira e o Berrante de laço) fica também para a Rainha e volta quando ela cai ou vai embora
  (`petreunion.queen_end`; o dono aprovou em 11/12/2026, junto com a terça sem o evento das 22h e a Gosmatriz como a única
  cabeça sem a imunidade).

## A Rainha só com a oferenda (12/12/2026 e 14/12/2026, decisões do dono)

12/12: "A Rainha não deve vir sempre, ela vem só com oferenda, se não perde o especial dela; caso contrário é um evento
normal dos 3 irmãos." 14/12: a Rainha não pode mais ser chamada avulsa; ela é só uma opção do evento dos três, pela
oferenda na terça. O degrau da escada: recontextualizar (o preço da chamada avulsa vira a oferenda da Reunião; o prêmio de
quem chamava vira o de quem ofereceu, `petlair.settle_queen` sem mudança), sem recurso nem tabela nova.

- **Quem e quando:** a conta com as doze relíquias de chefão na 5ª estrela (`petlair.queen_relics`) e bichinho vivo, do
  selo no mapa (48 h antes) até a queda do último filho, dentro da janela (`petreunion.offer`, `POST /api/pet/reuniao/oferenda`,
  o escopo `bichinho`). Uma por Reunião: a primeira vale (um `INSERT ... WHERE NOT EXISTS`, atômico); a segunda conta
  recebe quem já ofereceu. Sem custo de energia (a chamada avulsa pedia 20): a oferenda não é a ação do bichinho, e lutar já
  gasta. O aviso vai ao sino e ao celular de todas as contas com bichinho vivo, e o JSON da Reunião traz `offering`.
- **As relíquias:** só vão se a Rainha cair, na queda (`spend`, no fechamento da rodada dela ou, no máximo, no pagamento).
  Se ela não descer ou for embora de pé, nada é gasto. Se a conta desmontou uma das doze no meio, a regra mais simples e
  honesta: na descida, a oferenda não vale (a Rainha não desce, a conta é avisada e nada é gasto); na queda, nada é gasto
  e o prêmio de quem ofereceu não sai (o resto da fase 2 paga como sempre). Sem esquema novo: `pet_mats`
  `oferenda:<rslot>` (a hora) e `oferenda:<rslot>:gasta` (1 ou 0).
- **O prêmio de quem ofereceu:** o de quem chamava, numa arca à parte (o lendário, a chance da relíquia lendária e a
  garantia, os fragmentos, os cristais, o pó, a pedra e o ovo lendário), além do da fase 2 se ele lutou. Quem ofereceu
  entra no placar dela com 0 de dano, mesmo sem vir.
- **Sem oferenda:** a Reunião de sempre (o baú de antes da etapa 1; o ovo não esquenta). **A agenda não volta** ao que era:
  o evento comum das 22h da terça segue fora, porque a agenda é uma função do tempo usada em toda parte (o mapa, a
  varredura, `replaces`, a agenda dos eventos) e não sabe da oferenda, que só se decide até as 21h. Trazer o evento das
  22h de volta pediria que a agenda lesse o banco. Fica para o dono decidir.
- **O painel:** a Reunião do painel com a Rainha marcada (13/12/2026) vale como a oferenda do administrador, sem relíquia
  e sem o prêmio de quem ofereceu. A sessão "rainha" do painel fica só para o teste do administrador.
- **Medido** (o banco de 14/12, só leitura): uma conta tem as doze relíquias na 5ª estrela hoje (as outras, 3 e 1);
  nenhuma Rainha foi chamada avulsa por quem joga, e nenhuma está no campo. A economia só muda na terça com oferenda: a
  Rainha que vinha toda terça com os três caídos passa a vir só quando essa conta (ou outra que chegar às doze) oferecer.

## A troca de alvo na Defesa (13/12/2026, sugestão #54 da caixa)

O humor que a rede já calcula decide quanto o bichinho insiste num alvo imune. O dono escolheu limitar a troca a quem já está ao alcance. Assim, a Defesa aproveita outro alvo útil sem mudar a perseguição, e o protegido ainda serve de centro para um poder em área ou combo. A troca responde ao bloqueio da ação, ponto importante para uma eventual mudança na imunidade da sugestão #64. Veja a [medida perto do muro](bichinho-sugestoes/54-troca-de-alvo.md).

## Bolo de festa no Covil (13/12/2026, sugestão #62 da caixa)

Um Bolo de festa cobre até três raras que faltarem no chamado, uma vez por pagamento, inclusive no salto. A pessoa opta na confirmação. A comida comum é cobrada inteira e o bolo só é gasto quando completa as raras que faltam. [Análise da sugestão](bichinho-sugestoes/62-bolo-covil.md)

Refeito em 14/12/2026, a pedido do dono: o teto de três raras por bolo deixava o bolo de fora justo quando faltava
muito, e a chave escondida na confirmação piorava a leitura ("ele não deixou eu usar o bolo até completar"). Agora a
chave **Completar com bolo** fica ao lado do custo e completa todas as raras que faltarem, a **2 bolos por rara**
(`petlair.CAKE_PER_RARE`). O dono: "o custo do bolo não podia ser 1:1 com a rara, ele teria que ser mais". O bolo é
curinga de qualquer elemento e cai no chefão de evento e em 15% dos chefões da defesa, enquanto a rara do elemento cai
em todo chefão da defesa; dois por rara mantém a rara do elemento como o caminho normal. Em 14/12, as contas ativas
guardavam até 194 bolos e de 200 a 1.350 raras (a falta é do elemento certo, não de raras).

Corrigido em 23/12/2026, a pedido do dono: a frase dele queria dizer que o bolo vale **mais** que uma rara, e a regra saiu
ao contrário, com dois bolos para uma rara. Agora **cada bolo cobre 3 raras** que faltam (`petlair.RARES_PER_CAKE`),
arredondando para cima. O pedido era que ele contasse como duas, e o dono viu que podia contar como três. A medida que
apoia o três está na [análise](bichinho-sugestoes/62-bolo-covil.md).

## O motor único em tudo e a força em todo lugar (14/12/2026, pedido do dono)

O dono: "pode passar tudo pro motor único. Uma coisa que estou com receio é o item futuro, que aparenta que você comentou em
nivelar a arena ou algo assim: os jogadores precisam ter um objetivo, eles estão farmando e juntando itens pra ficar forte.
Se todo lugar for nivelado era mais fácil só juntar uns itens e parar de evoluir. Precisamos ter conteúdos variados feito
pra todo tipo de jogador do early ao late game."

- **A etapa 2:** a arena, a defesa e os chefões respondem pelo lutador único (`petfighter.ON`), um commit por contexto. Para
  quem joga, nada muda: quatro dias de paralelo sem nenhuma ficha diferente e as lutas refeitas iguais pelos dois motores
  (`scripts/bichinho_motores.py refaz`). O motor de antes segue conferindo ao lado e responde se o lutador falhar.
- **A trava nova, "a força conta em todo lugar"** (no mapa, seção 6): o único nivelado é o chefão de evento, com nome. O item
  18 do checklist não nivela nada: é o tempo de uma vida **entre iguais**, e na Noite de 12/12 a mediana baixa (14,4 s) vinha
  da mistura de níveis (o topo vive de 33 a 75 s; quem está 300 níveis abaixo, de 1 a 3 s). A escala do item na defesa (a
  etapa 6) só entra se cada item melhor continuar subindo o muro, sem teto.
- **A lacuna nova** (no mapa, seção 9): o conteúdo de cada fase e de cada jogador, medido fase a fase antes de propor.

## O bichinho contra o chefão segue a regra da arena (o pacote 1 do motor único, 14/12/2026, decisão do dono)

O dono aprovou o pacote ("Ok", 14/12/2026), com a vida compensando o tempo de queda em todo lugar (11/12: "ok na subida da vida
se for pra compensar a dificuldade e manter como tava, o mesmo vale pra todo lugar"). No ar em 15/12, antes da Reunião.

- **As regras** (uma por commit): o crítico pelas faixas da arena e o que atravessa (a Lança, o lendário), a guarda sem o teto de
  0,6, o segundo elemento na roda, o acerto da arena numa função só (`petarena.aim`), a sorte no dano do golpe e o poder no lugar
  do golpe que acertou. O perfil dos chefões difere do da arena num campo só (o lugar das faixas do crítico).
- **A vida compensa:** o evento por chefão (`petdefense.EVENT_HP_K`, de 1,037 a 1,129; uns sobem, outros descem: o golpe perde mais
  que o arcano, e os glass cannons caem mais devagar), a Reunião (`HP_UNIT` 7.810.000), as cabeças da Rainha (`QUEEN_HEAD_MIN`) e
  o covil, com o pacote 2a junto (`LAIR_DPS` 29,2). Cada contexto volta ao tempo de antes, dentro de 1%.
- **O jeito fica:** nenhuma peça sai; a carapaça do Escorpião vai a 1.400 e 0,72, para ele seguir o tanque.
- **Fora, para o dono decidir:** o efeito do elemento no poder contra chefão (a Reunião cairia 27% mais depressa, quase toda pelo
  tropeço da arena, e o escuro da Sombra deixaria de pesar mais que a guarda) e o golpe que erra enchendo a garra (o arcano passaria
  na frente nos equilibrados). Os números: `docs/bichinho-chefoes-identidade.md`, "O pacote 1 do motor único nos chefões".

## O covil pelo grau (o pacote 3 do motor único, 14/12/2026, pedido do dono)

O dono aprovou os três pacotes (14/12/2026; o 3: "o chefão sobe com o grau, e o bichinho entra com a força de verdade") e pediu
pressa: "Bora covil pra fechar e já poder remover os código legado, pra evitar confusão".

- **O bichinho entra de verdade:** o perfil "covil" do lutador é a regra dos chefões com o item inteiro. O grau é um nível de
  defesa, e o item inteiro é onde o farm aparece (a decisão A do pacote 2); no logaritmo da arena, a ordem das contas no covil
  mudaria como mudou no muro (a seção 15 de `docs/bichinho-motor-unico.md`). O perfil difere do da arena em dois campos
  (`crit_rule` e `item`).
- **Quem cresce com o grau é o chefão** (`petreunion.lair_ref`), como o Mythic+: a carapaça, o golpe e a vida vezes a escala do
  grau (`LAIR_SCALE` × a vida do monstrinho do nível, a mesma conta da vida do grau). O jeito fica o mesmo em todo grau: a
  carapaça cresce com o golpe de quem chega na beira, e o mesmo bichinho mil vezes mais forte no grau mil vezes maior luta a
  mesma luta (um teste confere).
- **Saiu:** a força medida fora do lutador (`petreunion.force`: dois lutadores da defesa, a guarda com o teto de 0,6 e a vida
  com a defesa) e o bichinho nivelado com o dano multiplicado depois da defesa do chefão (`_forced`, `q`). A defesa e a guarda
  contavam duas vezes (na força e na luta); agora contam uma, como na Reunião.
- **A medida** (`scripts/bichinho_covil_grau.py`, o código publicado de antes contra o novo, 9 bichinhos × 12 chefões, 4
  sementes): a beira (o grau mais alto que cai sozinho na hora) igual em 87 de 108 pares e a um grau nos outros; no grau da beira
  de antes, as rodadas em 1,02 vez as de antes (92% entre a metade e o dobro); as quedas na mesma faixa em 81%. Quem tem pouca
  defesa cai menos (o #113 de 3,7 para 0,4 queda por rodada na beira). As constantes: `LAIR_SCALE` 6,16e-3, `LAIR_MID` 100 e
  `LAIR_DPS` 40 (eram `LAIR_DMG` 2e-4, `LAIR_HP` 3,6 e `LAIR_DPS` 29,2).
- **Um erro achado na medida:** a vida "sem fim" do chefão na luta (`EVENT_HP`, 10¹⁸) era menor que o golpe de verdade (10²²);
  no covil ela é vezes a escala do grau.

## O cerco dos chefões sai, e o motor antigo acaba (14/12/2026, pedido do dono)

O dono: "se é só ele que falta pra nós excluir o motor antigo vamos fazer e remover". O cerco era a luta dos chefões de antes
da luta solta (o chefão parado no meio do lugar, o time batendo dos postos com as regras da defesa e o bichinho nivelado, e uma
conta à parte para virar vida); nenhuma luta passava por ele desde 07/12.

- **Saiu o código:** os caminhos do chefão fora da luta solta no `petlive`, o chefão de evento e o covil de antes dentro da
  `petdefense.simulate`, a conta do cerco (`boss_felt`, `SOLO_K`, `event_points`, `boss_strike`), a Reunião de antes no
  `petreunion`, o lutador nivelado da defesa e 14 réguas (o commit da saída as tem): 680 linhas a menos no jogo e 2.346
  nas réguas.
- **Nada muda nas lutas:** a defesa (320 lutas de conferência) e o covil (108 pares) saem idênticos.
- **Para quem joga:** o Berrante ordena os amigos pela força na luta do chefão de agora (antes, pela da defesa nivelada), e a
  dica do chefão na Defesa não diz mais que "o golpe sozinho tem 15% da força" (era a regra do cerco).
- **Fica para o `bichinho-chefoes`:** o texto do golpe do chefão e o dos papéis da Reunião ainda descrevem o cerco (a ficha,
  "O que o cerco deixou").

## Os elixires do refazer (14/12/2026, pedido do dono)

O dono perguntou se dava para saber quantas vezes cada força foi treinada, para um refazer grátis das forças que
devolvesse a energia desses treinos. Não dá: o jogo não conta os treinos por força (o `trained` é um peso para a
personalidade, e a energia gasta só se guarda por conta e por dia, desde 09/12). Dá para saber os pontos investidos em
cada força (`pet.stat_origin`), e devolver em energia seria grande demais (no bichinho de nível 545, uns 1.300 treinos,
perto de 19.500 de energia guardada, e o treino de hoje rende menos que o do começo).

- **O Elixir do molde** (a opção A, escolhida pelo dono): o investido muda de lugar, sem energia. Cada ponto vira treino
  pela taxa da força de onde sai (o talento vezes o que a natureza puxa ou segura) e entra pela taxa da de destino, então
  o talento e o elemento seguem valendo. O elemento é o da natureza (fixo): o par invertido do Elixir do avesso mudaria a
  taxa e viraria ganho. O nascer e os níveis ficam. A opção B (os pontos 1:1) apagava o talento: treinar a força de
  talento 1,6 e mover para a de 0,6.
- **O preço:** 400 mil moedas, um por semana por conta, no boticário (o dono). Ninguém ganha um grátis.
- **O Elixir do esquecimento:** o refazer da árvore virou um elixir (o dono: "pode transformar em poções para os outros
  resets"), com o preço e a semana do molde (o dono escolheu igual ao molde, entre 200 mil e o preço de antes). Saíram o
  grátis de cada bichinho, o completo do reset de 03/12 e o pago (moedas e pó pelo nível, dobrando). A conta que guardava
  algum grátis num bichinho fora do salão ganhou um elixir, uma vez (o dono: "mantém 1x pra quem ainda tem"; a migração
  94). Na produção, 9 contas.
- **Em qualquer nível do boticário:** só duas contas têm o boticário no 6. O refazer da árvore era de todos, e prender os
  dois elixires no nível do avesso deixaria sete contas sem refazer.
- **A medida** (`scripts/bichinho_molde.py`, 14/12): o investido é 43% da força, na mediana dos bichinhos ativos. Tudo
  na força que mais rende dá de +26 a +2.263 pontos (de +5% a +90% do investido); o maior salto é de quem treinou as
  forças de talento baixo. É o que a regra quer (a build que ele teria se tivesse treinado ali), e o preço segura a volta.

## O prêmio dos chefões pela participação (21/12/2026, pedido do dono)

O dono: "podemos fazer por participação, precisa colocar em algo pro suporte também". Na medida da v2 dos talentos, o tanque
atrai metade dos golpes dos chefões, mas o prêmio só via o dano, e a sala sem tanque parecia a melhor.

- **A regra** (`petlive.participation`, `docs/bichinho-reuniao-participacao.md`): a parte de cada conta em cada chefão em
  grupo (a Reunião, a Rainha, o evento, o covil) tem três fatias: 50% pelo dano, 30% pelo que segurou (o golpe do chefão que
  veio no bichinho enquanto ele era o alvo, do tamanho que veio, até a vida dele) e 20% pelo que ajudou (o crédito do
  suporte). A fatia sem ninguém volta para o dano; segurar mais ajudar vale no máximo a parte média da sala.
- **Por que o golpe do tamanho que veio**, e não a vida perdida (`taken`): o tanque bem armado perde pouca vida, e quem se
  arrisca e cai perderia mais. É o que os FATEs do FINAL FANTASY XIV contam (os golpes recebidos, não o quanto os segurou).
- **Por que o teto da média:** quem só aguenta não passa da média de quem bate, e o suporte fica com o que já tinha desde 13/12.
  O teto mais duro (a fatia do dano média) tirava 6 a 7 pontos do suporte; fica para o dono.
- **A luta não muda**, nem a soma: a vida dos chefões e o total pago são os mesmos (a terça de 08/12 refeita: 26.990 → 26.991
  moedas, 1.430 → 1.428 de pó, 96 → 99 fragmentos, pelo arredondamento por conta).
- **O degrau:** estender (o crédito do suporte de 13/12 virou a regra das três fatias, e o alvo que o chefão já persegue virou o
  "segurar"). Nada novo na tela: a Contribuição do grupo ganha a parte e o porquê.

## O bichinho é um gacha de jeitos, e a comida molda (21/12/2026, decisões do dono no PR #1)

- **A regra do nascimento:** o jogo é um gacha. O ovo traz a raridade, a personalidade e os traços, que apontam o lugar
  em que ele rende mais (a arena, os chefões, a defesa, o rancho, a expedição), sem proibir os outros. Todo traço tem
  custo, e alguns são ruins de vez ("só servem pra coleção, então tirar um épico ruim é possível"). Depois, o dia a dia
  molda e os Momentos mudam para sempre. O mesmo épico com o mesmo sorteio, em duas contas, termina diferente.
- **A personalidade age sozinha:** lutar, presentear, recusar e voltar antes são o jeito dele, e não um problema.
- **O Catador acha mais guaraná:** fica. O guaraná cobra saúde, e o remédio é o recurso mais escasso; achar mais guaraná
  não afrouxa a trava da energia.
- **A comida molda** (o degrau 3: a comida do elemento já puxava a afinidade): cada elemento puxa um eixo, o gosto dá o
  lado, e o sono firma. A comida tem teto na vida (0,3 por eixo, contra uns 0,1 de um Momento) e volta se a dieta mudar,
  para o nascimento continuar contando. O que ele adora mima mais.
- **O próximo passo:** levar o jeito à Grande Ruptura (a troca de frente), ao foco da Reunião, ao berrante e ao chamado de
  ajuda, cada um como uma coluna da tabela do `petlean`, com troca, e a repaginação do Monstrodex à parte
  (`docs/bichinho-ficha.md`, seção 8.1).

## A garantia da forja (22/12/2026, a sugestão #74 da caixa)

O dono falhou 26 vezes seguidas no +14 (15%): 390 pedras, contra 85 de média. O sorteio estava certo (1,5% de chance de
acontecer), mas a regra não tinha limite para o azar. A sugestão #74 já pedia "um teto de azar". Ele aprovou a garantia
"desde que a expectativa de gasto de pedra fique de acordo com a expectativa atual".

- **A regra** (`petgear.REFINE_LUCK`): do +10 em diante, o item se lembra das falhas em cada +. A chance começa em 80% da de
  antes, espera algumas falhas e sobe um passo por falha, até a certeza. No +14: 12%, sobe 5 pontos por falha a partir da
  8ª, e a 26ª tentativa é certa. Do +15 em diante: 8%, 4 pontos a partir da 14ª, certa na 37ª.
- **A média é a mesma** (diferença de até 0,4% em cada +; do +13 ao +20, 1.084 → 1.086 pedras). Muda a cauda: no +14, 1 em
  cada 10 gastava 210 pedras ou mais e agora 180; 1 em cada 100, 420 e agora 240. O preço é a mediana (60 → 75).
- **Por que não a rampa desde a primeira falha:** a chance teria de começar na metade (7,5% no +14). **Por que não só um
  teto:** não mexe em quem tem azar comum.
- **O contador** é por item e por + de destino (`pet_gear.fails`), fica quando o item volta e zera no acerto. Por isso a média
  também vale para quem sobe sem "Não voltar". Quem forja sem a pedra da quebra perde um pouco: o item chega inteiro ao +14
  em 13% das vezes, e não 17%.
- **A troca de pedra do lendário** continuou nos 50% do +10 de antes; desde 24/12 tem a garantia dela (a seção seguinte).
- **Cada tentativa fica gravada** (`pet_forge`), e `scripts/bichinho_refino.py --real` compara os acertos com a chance.

## A garantia da troca de pedra (24/12/2026, a sugestão #83 da caixa)

- **O pedido:** um teto de azar na troca da pedra do lendário único; na 8ª tentativa, a pessoa escolhe. **O dono escolheu a
  garantia com o gasto médio de antes**, o critério da garantia da forja.
- **A regra** (`petgear.GEM_CHANCE`, `GEM_SURE`): a pedra encaixa 40% das vezes (eram 50%), o item conta as tentativas
  (`pet_gear.fails["pedra"]`), e a 19ª é certa, com a pedra escolhida. Escolher zera a conta.
- **A medida** (`scripts/bichinho_pedra.py --tabela`): a média até uma pedra escolhida fica em 20 cristais (20,0 → 19,9), 1 em
  10 gastava 44 ou mais e agora 38, e o pior caso, que não tinha fim, é 38. O preço: a mediana sobe de 14 para 18, quem aceita
  duas pedras passa de 10 para 12, e quem troca sem a proteção chega ao alvo em 21% das vezes (eram 29%).
- **Por que não a 8ª:** a média cairia 43% (20 → 11,4), e 48% das buscas acabariam em escolha, contra a decisão de 05/12
  ("é aleatório"). A escolha fica como exceção, no fim do azar (22%).
- **A conta soma no acerto também:** o jogo não sabe qual pedra a pessoa quer. O que sobra depois de um acerto adianta a
  próxima troca do mesmo item.
- A análise, com o uso e o valor da pedra, em `docs/bichinho-sugestoes/83-garantia-da-pedra.md`.

## O cristal de memória não vai de presente (22/12/2026, a sugestão #80 da caixa)

- **A regra:** o presente para o bichinho de outra conta é só comida. Desfaz o "vai de presente" de 17/11.
- **Por quê:** o cristal é progressão (o cubo gasta até 12, a pedra do lendário 2, o efeito 3). Com um por dia de cada
  conta, contas secundárias juntariam numa só o que devia nascer do que cada uma viveu.
- **A medida** (banco de produção, só leitura): 172 presentes de 17/11 a 20/12, nenhum de cristal. Ninguém perde nada. No
  jogo todo entraram 40 cristais nos últimos 7 dias; uma conta secundária mandando um por dia seria +7.
- **O degrau:** 1, desligar a ligação. Cristal vinculado ou um por semana criavam regra nova para um uso que ninguém tem.

## O presente chega a quem está dormindo (22/12/2026, pedido do dono)

- **A regra:** o presente não é mais barrado pelo sono. O guaraná e o açaí acordam o bichinho, que fica acordado, como
  no "Acordar"; com as outras comidas ele come e volta a dormir, para o gesto de um amigo não tirar o descanso de ninguém.
- **A energia** (a auditoria): nenhuma fonte nova. O item sai da sacola de quem dá, o limite é o mesmo (um presente por
  dia em cada um), e o dono do bichinho já podia acordá-lo de graça e dar o mesmo item. O que muda é o energético chegar
  sem esperar ele acordar. Dos 172 presentes até 20/12, 32 foram guaraná ou açaí.
- **A saúde:** o energético continua cobrando saúde, como no presente a quem está acordado.

## Todo item tem conjunto (22/12/2026, pedido do dono)

- **O pedido:** "todo item sempre precisa sair com set de algum lugar, no da rainha precisa sortear um, e precisa analisar se
  tem mais alguém sem um sorteado e ajustar". Um lendário sem conjunto vira lixo: não acende bônus com nada.
- **O que estava sem:** 41 dos 895 itens guardados, 8 deles lendários (o da Rainha e sete da Reunião). Só a defesa, o
  covil, o ferreiro e a Noite davam conjunto; a Rainha, a Reunião, a Trombeta, a Hora, a Ruptura e o presente, não.
- **A regra** (`petgear.set_of`), uma para todos: o conjunto do lugar de onde o item veio (os filhos da Reunião e a Trombeta
  entram aqui); sem lugar, um sorteado pela semente da peça, como já era no ferreiro e na Noite. Origem nova já nasce com ele.
- **As relíquias da Rainha** também sorteiam um conjunto e contam como peça dele. Ninguém tinha uma ainda. A repetida vira
  fragmentos, então o conjunto que sair é o que fica.
- **Vale para os que já caíram,** sem migração: o conjunto sai da origem e da semente, não é gravado. Nenhum item mudou de
  conjunto, e nenhum bichinho ganhou nem perdeu bônus na hora (três vestem peças que passaram a contar, sem fechar par).
- **A exceção:** o comum da troca dos pesos (`troca:pesos`, dois restantes), que por regra só segura o poder e não soma nada.
- **O degrau:** 2, ligar o que existe (o sorteio do ferreiro). Nenhum número mudou.

## O épico sobe o lendário, só escolhido (23/12/2026, a sugestão #69 da caixa)

- **A regra** (`petgear.FUEL_PICK`): o elevar do lendário também aceita um épico do mesmo tipo e de nível maior, mas só o que a
  pessoa escolher. Sozinho, o elevar segue no comum, incomum ou raro, e o custo em pó e moedas é o mesmo.
- **Por quê:** no fim de jogo o baú enche de épico, a única peça que não servia para subir a que se usa. O pó sobra, e o elevar é
  o maior ralo dele.
- **Recusadas:** cobrar 1,5 vez o pó no épico (o pó já freia) e o baú cheio poupar o melhor combustível (não resolve para quem
  desmonta à mão).
- **O degrau:** 2, ligar o que existe. A medida está em `docs/bichinho-sugestoes/69-epico-combustivel.md`.

## O raro novo tira o raro pior do baú cheio (23/12/2026, a sugestão #81 da caixa)

- **A regra** (`petgear.spare_for`): com o baú cheio, o comum, o incomum e o raro novos também tiram um guardado da mesma
  raridade, se ele for de nível menor. Sai o de raridade mais baixa, depois o de nível mais baixo, e no mesmo nível o sem
  elemento. O épico e o lendário não tiram outro igual: o efeito pode ser o que a pessoa guarda.
- **Por quê:** o raro novo virava pó mesmo sendo melhor que um guardado (pelo menos 273 em uma semana).
- **Recusadas:** poupar o elemento antes do nível, como veio no PR (o elevar usa o nível, e o elemento vale uns 2,4 níveis: saía a
  peça melhor); e o cadeado por item, que segue guardado desde a #49 (o refino já protege).
- **O degrau:** 1, ajustar. A medida está em `docs/bichinho-sugestoes/81-bau-cheio-raro.md`.

## O mapa dos talentos (23/12/2026, pedido do dono)

O dono: "Vamos repensar somente a interface da parte de talentos, pode propor duas novas opções e principalmente pra web as
pessoas não tão gostando". Viu, num protótipo com os dados reais, a A (o mapa: os quatro galhos lado a lado e o detalhe à
direita) e a B (as trilhas: um galho por vez, um talento por linha), e escolheu a A.

- **Só a tela mudou:** os pontos, os custos, as travas e as rotas são os mesmos.
- **O ponto agora passa por um rascunho:** antes, cada toque gastava na hora e só o Elixir do esquecimento desfazia. A página
  junta os pontos e grava com um "Confirmar". Pelo token nada muda: cada ação vale na hora.
- **Em aberto:** a cena e o menu do topo ocupam uns 420 px no computador, e a árvore começa no meio da tela. O pedido era só os
  talentos, então o topo ficou.

## As réguas acusavam mudança onde não havia (23/12/2026, achado do dono)

- **O problema:** o PR das formas da trombeta, que não mexe em luta, ganhou comentários com 8 números do covil, 13 da força
  e 48 do jeito dos chefões. Os PRs #55, #59 e #62 tinham o mesmo ruído.
- **A causa:** a rede guarda a escolha de cada situação (`petreunion._think_cached`). `0` e `0.0` são a mesma chave na
  memória, mas a semente do sorteio saía do texto delas, que é diferente. Valia a grafia que o processo viu primeiro, e a
  esteira mede em vários processos, em ordem que varia. Eram 124 de 1.754 situações da régua. No jogo, a mesma luta podia
  sair diferente depois de o servidor reiniciar.
- **O conserto:** cada número da situação tem uma grafia só (`_think`). A régua dá o mesmo resultado com 1, 3 e 8 processos, e
  a trombeta contra a main não muda nada nas três réguas. Nenhuma regra nem número de equilíbrio mudou.

## O suporte com pedras-chave e habilidades (23/12/2026, pedido do dono)

O dono: "Hoje o suporte tá sem as habilidade de marco de 20 e 40 pontos e sem os poderes que pode fica alternando igual as outras
builds, faz 2 propostas aí". Entre o **Socorrista** (mantém o time de pé) e o **Maestro** (faz o time bater mais), escolheu o
Socorrista, com o Compasso do Maestro no lugar do Mutirão, e aprovou a ajuda valer pela vida do suporte.

- **O problema medido:** a cura e a bolha cresciam com o golpe e o poder dele, que são fracos. No 400, a cura valia menos de 1% da vida
  do amigo, e pôr habilidades em cima disso quase não mudava nada (de 21% para 21 a 26% de vitórias em dupla no 120).
- **O degrau:** 4, estender. A Triagem e o Transborda mudam a cura e a bolha que existem; a Casca é a Carapaça, o Abraço é o Ombro
  Amigo, e o Compasso é o ritmo da Fúria. Nenhum recurso novo.

| Medida | Antes | Só as pedras | Com habilidade |
|---|---|---|---|
| Arena em dupla, nível 120 (vitórias) | 21% | 34% | 32 a 39% |
| Arena em dupla, nível 200 | 17% | 25% | 23 a 25% |
| Arena em dupla, nível 400 | 12% | 16% | 16 a 17% |
| Reunião, nível 400: o dano que um suporte a mais soma à sala | +7% | +24% | +18 a +29% |
| Reunião, nível 400: as quedas da sala por rodada | 4,56 | 2,75 | 2,53 a 3,08 |
| Chefão de evento, nível 400: o dano da sala | +4% | +7% | +5 a +17% |

- **Como foi medido:** a arena com 540 lutas por número, contra duplas sem suporte (a margem é de uns 4 pontos); a Reunião e o evento com
  36 lutas por número, numa sala de golpe, arcano e tanque. O muro da defesa em dupla quase não muda.
- **O que fica em aberto:** na arena o suporte segue o mais fraco das duplas, e com um tanque não vence quase nunca. O um contra um dele
  continua sem força, por decisão de 15/12.
- **Recusados:** o Mutirão (parecido com as pedras) e o Maestro inteiro (na arena não mudava nada).

## As três formas da Trombeta do Desafiante (23/12/2026, pedido do dono)

- **O pedido:** "fazer upgrade no trompete que ganha do evento da arena pra ele ter 3 formas", na "ordem das formas de acordo com a
  que mais dá recompensa": o chefão, os três e a Hora dos Chefes. "Pra fazer o upgrade é necessário + trompete e recursos."
- **A medida** (`scripts/bichinho_trombeta.py`, o banco de 23/12, a média por conta; os dois primeiros são baús de verdade, e a Hora
  é simulada, porque a primeira é em 27/12):

  | Forma | Moedas | Pó | Pedra | Bolo | Rara | Cápsula | Itens | Ovo | Pelo preço da feira |
  |---|---|---|---|---|---|---|---|---|---|
  | 1. O chefão | 255 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 28 mil |
  | 2. Os três | 3.554 | 932 | 2,9 | 2,9 | 34 | 2,9 | 3 | 0,8 | 101 mil |
  | 3. A Hora (de 4 a 11 quedas) | 5.000 a 8.400 | 325 a 351 | 2,9 a 5 | 1,9 a 4 | 0 | 1,9 a 4 | 0 | 0,3 a 0,7 | 82 a 143 mil |

- **A ordem:** a do dono. A forma 1 é a menor com folga. Entre a 2 e a 3, a Hora ganha em moedas, pedras e experiência quando a
  sala vai toda junta ou cada um cuida de um chefão, e fica no nível da Reunião ou abaixo dela no meio-termo. A Reunião
  ganha sempre em pó, itens e comida rara, e termina em uma hora. Sem contar as pedras, a Reunião paga mais. Conferir com
  a primeira Hora de verdade.
- **O custo** (`petshop.HORN_UP`): a forma 2 são duas trombetas, 200 mil moedas e 500 de pó; a 3, a forma 2 mais uma trombeta, 400
  mil moedas e 1.000 de pó. A Noite dá uma trombeta por semana no jogo inteiro (o empate dá mais): o custo de verdade é o tempo, duas e três vitórias.
- **As moedas subiram antes de publicar** (eram 30 e 60 mil; o dono: "a moeda pode custar mais, normalmente sobra pros jogadores"): as
  contas guardam 612 mil na mediana, e as duas que já venceram a Noite ganham de 254 a 289 mil por dia. As duas melhorias somam 600 mil,
  pouco mais de dois dias delas.
- **As regras de hora:** as da forma 1. Ela nunca tira o evento de ninguém: só toca se as três horas couberem antes do próximo
  chefão da agenda, com o de agora já caído. A Hora também espera os chamados do covil, que alguém pagou.
- **Sem a Rainha:** a Reunião da trombeta não aceita a oferenda. A Rainha continua sendo da terça.
- **O item de quem toca** é o mesmo nas três formas (um épico ou melhor): uma regra só.
- **O aviso:** quem toca avisa todas as contas, também na forma 1. Antes ninguém ficava sabendo do chefão chamado.
- **O degrau:** 4, estender. Nenhum evento novo: cada forma abre uma sessão de um evento que já existe.

## O furioso do Kraken no 400 passava pela sorte (23/12/2026, espera o dono)

- **O problema:** desde o PR #70, a `main` cai no teste dos alvos: o Kraken furioso, no 400, fica +2,7 acima da Reunião no
  anti-golpe, e a meta pede +10.
- **A causa:** o #70 trocou parte dos sorteios da rede. A meta passava com folga só na amostra do teste (+13,5). Com 8.192
  sementes, a diferença era +10,2 antes (na linha) e é +7,5 agora; na média de 32 tabelas de sorteio, +8,5 (±0,6). O Kraken
  segue anti-golpe, e mais na fúria.
- **O conserto:** o 400 ganha a exceção que o dono já aceitou no 60 e no 120, registrada como ponto aberto até ele decidir. A
  meta de +10 continua escrita, e nenhum número do jogo mudou.
- **Recusados:** mais sementes (a diferença de verdade está abaixo da meta) e baixar o limite (muda o jeito dele).
- **Fica com o dono:** aceitar também no 400 ou espaçar a tinta furiosa (`fury` 0,8 → 0,9), que cumpre a meta no 60 e no 400, não no
  120, e deixa o Kraken furioso 16% mais fácil no 400. Os números estão na ficha dos chefões, "O furioso do Kraken no 400".

## O changelog e as versões saem na publicação (23/12/2026, pedido do dono)

O dono: "Changelog e versão podia ser fechado no momento da issue quando fecha o pacote não? Da pra fazer um template de PR e
um dos campos ser o que vai pro changelog não?". Todo PR mexia nas mesmas linhas (o changelog, a versão do manual, a do contrato e
o `BALANCE`), e cada merge deixava os outros em conflito.

- **O changelog** é um campo do PR; a publicação junta os campos dos PRs que ainda não foram ao ar.
- **As versões** saem na publicação, contra a cópia que está no ar: só muda a do que mudou. A do equilíbrio segue a fotografia
  dos números.
- **Na cópia, não na main:** a main só recebe PR, então a publicação grava só na cópia que vai ao ar.
- **O texto depois do merge:** o autor pode editar o PR juntado. A edição que não é do dono deixa o PR fora do changelog.

## O treinador separa o dano da habilidade (23/12/2026, pedido do dono)

O dono: "Professor Apito poderia separar os danos que conseguiu com a skill do talento".

- **O que já era:** o treinador e a Arena usam a mesma luta (`petarena.brawl`) e a mesma ficha, então a habilidade já saía no
  treino de ataque e na Arena. O dano dela ia somado no golpe e no arcano.
- **Agora:** cada golpe que a habilidade solta leva a chave dela na reprise (o 6º campo de `shots`). O treinador e o resultado
  da Noite somam por aí. A luta não muda.
- **O que conta:** o golpe inteiro dado com ela, não só o que ela acrescenta. A queima e a sangria continuam no efeito.
- **Os campos de antes ficam:** `golpe` e `arcano` seguem com o total, para os bots; a página é que desconta.
- **Ponto aberto:** no treino de defesa ele só se defende e a habilidade não sai, nem a do tanque. (Fechado no dia seguinte,
  abaixo.)

## A habilidade do tanque sai no treino de defesa (24/12/2026, pedido do dono)

O dono, sobre a habilidade sair também no treino de defesa: "Sim do tanque também".

- **O que muda:** ele continua sem bater, mas a Investida de pedra, o Brado e a Carapaça saem, na mesma regra da luta: a rede
  escolhe a hora, e valem a garra, a recarga e o alcance. A garra enche no ritmo dos golpes que ele daria, mas nem o golpe nem
  o poder saem (só apanhando ela quase não enchia, e a habilidade não saía). As do golpe, do arcano e do suporte seguem fora desse treino.
- **O que ele mede:** quantas vezes saiu, o que ela segurou (a casca ou a guarda a mais) e o dano que ela deu. O atordoamento
  da Investida aparece no dano levado, que cai, e não no segurado.
- **O golpe que a casca segura inteiro** conta como acerto: sem isso, a esquiva sairia maior do que é.
- **Só no treino:** a Arena, os chefões e a defesa do lugar não mudam.

## As armas, a habilidade que cada chefão deixa (24/12/2026, pedido do dono)

O dono: "agora vai ser a terceira via da habilidade" e "não pode haver um item onde ele é soberano como um todo". O desenho e as
medidas estão em `docs/bichinho-armas.md`.

- **O que é:** o oitavo lugar, só lendário, sem força e sem Poder, como a relíquia. Doze modelos, um por chefão, cada um com um golpe
  dele em ponto pequeno. Conta para o conjunto.
- **O freio:** meia garra de um poder e recarga própria (13 a 15 s). Ela sai sozinha, só na hora certa, com perto de 10% de chance de
  ele se atrapalhar.
- **Um elemento só:** todo dano da arma sai no elemento principal do bichinho. O segundo elemento, proposto antes, foi recusado
  pelo dono.
- **O sorteio:** um tempo bom e de um a quatro ruins, o entalhe, a qualidade e o conjunto. Prender cada arma a um tempo fixo foi
  recusado: acabava com o gacha.
- **A melhoria:** o refino segue as regras de todo item, até o +50 (um teto só para a arma foi recusado). Outra arma apaga um
  tempo ruim, e armas desmanchadas sobem a qualidade. A perfeita leva perto de um ano, a conta que o dono pediu.
- **Cada passo rende um pouco menos:** o refino, a qualidade e o entalhe multiplicam juntos, elevados a 0,7. Com um teto fixo,
  a arma do fim batia nele, e o último + e o tempo bom não valiam nada.
- **De onde cai:** o sorteio da Grande Ruptura vira a arma do chefão da última frente que cair (ideia do dono), e o covil dá 1%
  na primeira vitória da semana contra cada chefão. A defesa, a feira e o cubo não dão arma.
- **Meia garra em todo lugar:** o golpe perde dano contra chefão com as armas de controle, e o dono manteve a regra única em vez de
  um quarto só nos chefões.
- **A Adaga some de verdade (ideia do dono):** nenhum chefão acha quem está no breu, e todo golpe do escuro é crítico. É a arma da
  build de golpe contra chefão (perto de +10% a perfeita). Na mesma entrega, a revisão das doze em cada chefão consertou o Puxão, a
  Baforada, o Catavento, a Mordida (que corta metade da cura, e não toda) e a Ferroada.
- **Fica para depois:** as habilidades dos talentos que quase não saem na Arena (o Avatar), numa entrega separada; e a arma
  desenhada na mão do bichinho.

## A Semana do Natal (24/12/2026, pedido do dono)

O dono: "vamos criar essa semana o evento natalino [...] nos baús que eles abrem vão ficar com visual de presente e todo mapa vai
ficar com clima de neve", registrado nos eventos em cada dia da semana, todo ano, e "uma aura do ateliê versão natalina" com o
botão de resgatar gratuito.

- **Quando:** a semana do 25 de dezembro, de segunda a domingo (`petnatal.week`). Com o 25 na segunda, abre na véspera.
- **Só enfeite:** a neve é desenho. O tempo sorteado de cada lugar continua valendo no humor e no descanso, e os baús pagam o
  mesmo. Trocar o tempo de verdade por neve pioraria a semana de quem é de brasa ou de folha.
- **Uma arte só:** a neve se pinta por cima da arte de cada lugar (`petSnowOver`), então lugar novo já ganha a dele. A água e a
  lava ficam à vista.
- **O saco da expedição** (o dono, no mesmo dia: "o sacos de recompensa da expedição podiam ser saco de presente de natal"): a
  trouxinha vira o saco do Papai Noel na semana, com o mesmo prêmio.
- **O presente:** a aura Flocos de Natal, uma por conta, só na semana. Não se vende.
- **A arma do primeiro Natal (só em 2026):** o dono: "como presente do primeiro evento de natal do jogo vamos dá uma arma a escolha
  do jogador", com o presente no mapa, a contagem até o dia 25 e as opções "sem mostrar os bônus/ou debuff do clima". Uma por
  conta, do dia 25 ao domingo. A pessoa escolhe o modelo; o resto é o sorteio de toda arma, então a perfeita continua longe. O
  registro fica na conta (`pet_mats`): gastar a arma não devolve o presente.

### O Ladrão de Presentes entre as ondas (25/12/2026, a sugestão #85 da caixa, issue #138)

A sugestão pedia um monstro especial entre as ondas, com presente. O dono: "deixa ele uns segundos invulnerável pra conseguir
ver ele, dá um destaque visual e as recompensas ser as coisas limitadas tipo açaí, remédio e comida rara, não se preocupe tanto em
balancear a recompensa, é evento de Natal curto, pode ser generoso".

- **Quando:** só na Semana do Natal, todo ano: uma rodada sorteada em cada meia hora, em cada lugar da defesa. O teto é o próprio
  ritmo (até 48 por dia), sem conta por pessoa. Com um chefão no lugar, as levas param e ele não vem.
- **Ele cai por acertos, não por vida:** 6 s intocável e depois 5 acertos de qualquer força, com 0,4 s entre dois que valem. Com
  vida, um golpe de nível alto o apagaria antes de alguém ver, e quem está no muro não o pegaria.
- **A leva espera ele sair:** na primeira versão ele vinha no meio dela, e quem jogava sozinho perto do muro caía antes: pegava em
  26% das rodadas. Vindo antes da leva, todo bichinho que bate o pega.
- **A luta não muda:** medido com os bichinhos de verdade em volta do muro, sozinho e na sala (489 rodadas), o time passou em 189
  com ele e em 191 sem ele (viraram 8: 3 a favor e 5 contra).
- **O prêmio:** três comidas raras (era uma; o dono, no mesmo dia: "pode fazer ele dar mais comida rara") e, meio a meio, um açaí ou um remédio, para cada conta da sala, também com ela fora. O diário conta.
- **O nome:** saiu como Grinch e virou Ladrão de Presentes no mesmo dia (o dono: "podemos mudar o nome"), porque Grinch é
  personagem registrado. O desenho sempre foi nosso. Ele é uma das ações da Semana do Natal e volta com ela todo ano, do primeiro dia.
- **O baú dele** (o dono, no mesmo dia: "não faço a menor ideia se já encontrei e derrotei um ou não"): os sacos iam para o caixote da
  defesa e só o diário contava. A conta do dono já tinha pego 9 sem perceber. Agora ficam num baú só dele no lugar (`petchest.thief`,
  `chests.<lugar>.thief.n`), e Eventos conta quantos a conta pegou no Natal (`natal.thief.caught`, em `pet_mats`; o primeiro valor sai do diário).
- **Ficou de fora:** o "Adeus ano velho", a outra metade da sugestão.

## O Avatar mais forte na defesa e nos chefões (24/12/2026, pedido do dono)

O dono: "tô achando o avatar fraco demais"; "ele não pode ser soberano também".

- **O que muda:** fora da arena, o estouro tem o raio do poder, leva um quarto da garra que ia sobrar e não erra na tinta do Kraken.
- **Por que não mais:** com metade da sobra ou toda, ele cumpre menos alvos dos chefões no 400.
- **A arena não muda:** ali o arcano com o Avatar já é forte no um contra um.
- A medida e o que fica aberto: `docs/bichinho-avatar.md`.
- **As habilidades na fotografia dos números:** o `petskills` entrou em `tests/numeros/balanceamento.json`. Antes, mudar uma
  habilidade não pedia a aprovação do dono nem subia a versão do equilíbrio.

## A Gosmatriz responde à Fúria, e o Meteoro cai na cria (24/12/2026, pedido do dono)

O dono: "talvez falta mais spawn de bicho ou eles precisam puxar o agro pra eles e quebrar a furia". Mais crias para todos esmagava o
golpe no 60 e no 120, então a cria nasce só em volta de quem abriu a Fúria. A medida: `docs/bichinho-chefoes-identidade.md`, ponto 20.

## O Torneio dos Trios (25/12/2026, pedido do dono)

O dono recusou três eventos para os dias livres e pediu "mais um de arena, esse vai ser de time exemplo 3* e você monta com seus
personagens que você tem, e aí vai ser estilo 1*1 um time contra um time". Depois pediu os robôs: "bichinhos robos que são medianos
pra quem quiser usar eles no lugar dos seus [...] ou até mesmo pra quando não tiver dois times pra fechar a batalha um é só de robô".

- **A ordem é escolhida**, sem ver a do outro: dá o que fazer entre as rodadas, e o time mais fraco vence pela ordem. Quem não escolhe tem a
  ordem sorteada.
- **Quem cai perde**, sem volta: o duelo dura de 7 a 21 s, em vez de uns 160, e o favorito é o mesmo em 3 de cada 4 casos.
- **Luta a foto do fechamento**, e ninguém sai da defesa: o torneio não compete com o resto do dia.
- **O duelo que o robô vence não dá ponto**, e pelo menos um do time é da conta: com ponto, 94% dos campeões teriam robô no time.
- **Os robôs são medianos e iguais para todos**, fixados quando a inscrição abre. Com as contas de 25/12: nível 68, itens épicos de nível
  1.377, Poder 492, e vencem perto de metade dos duelos contra bichinhos.
- **Perder não custa nada:** o duelo é gravado como rodada da Arena, fora da liga. Como desafio, gastaria os do dia e as cinco derrotas
  seguidas deixariam a Marca do Traumatizado.
- **O campeão é quem vence a final** das 21h, entre o 1º e o 2º, mesmo que outro time some mais pontos. Os pontos decidem o baú.
- **O pós-evento é igual para todos** (25/12, o dono: "Pode completar [...] todo evento precisa desses passo de preparação e pós"): o
  pódio pela final, o prêmio de cada conta, os destaques e todos os confrontos com a reprise. Só abre no fim: durante as rodadas, o time dos
  outros só aparece para quem vai enfrentá-los. O prêmio é fixado quando o torneio acaba, para ser o mesmo que o resultado mostra.
- **A semente dos sorteios fica no banco** e não aparece em lugar nenhum: o código é público, e a ordem sorteada não pode ser adivinhada.
- **Fica em aberto:** com todos bem vestidos, só um terço a metade dos confrontos fica disputado. Conferir depois das duas primeiras quintas.

## O tom dos cenários (25/12/2026, pedido do dono)

O dono pediu referências novas sem olhar para o estilo de então: "já fiz uns 5 refactory e nenhum eu gosto".
Recusou a primeira rodada desenhada por código ("ficou bem inferior") e escolheu a amostra que virou o Bosque, o piloto.

- **O pedido inteiro:** os 17 lugares, "um a um [...] em draft no próximo pr"; depois "fazer em todos mapa", as bancas da Feira por
  nível com a obra ("precisa retomar") e "uma geral no mapa do jogo".
- **A condição:** "precisa respeitar os objetos e interações, pra continuar existindo, não pode ser uma imagem de background apenas". Por
  isso cada lugar é pintura + camadas + receita: as peças têm frente e fundo, os contatos e as rotas são os de antes, e os nascimentos dos
  monstrinhos e dos bichinhos são camadas que ninguém vê. O servidor não mudou: a luta, as rotas e os prêmios são os mesmos.
- **Sem a fábrica:** "A fábrica é inútil não olhe pra ela". Nada de Asset Factory nos cenários, nem nos monstrinhos das fases. Os bichinhos saíram dela em 28/12/2026 (abaixo).
- **A pintura e a origem:** as pinturas saem de um modelo aberto (FLUX.2 klein 4B, Apache 2.0), no PC do dono, só com referências nossas,
  e são recortadas e corrigidas à mão. As capturas de outros jogos serviram para estudar e não entram no gerador nem no repositório. A
  origem de cada uma está em `docs/cenas/README.md`.
- **O jogo não depende do gerador:** o que está no repositório é a pintura pronta, e montar o pacote não usa placa de vídeo. O teste
  monta tudo de novo e cobra que seja igual ao que está na página.
- **O que ficou de fora:** os itens do rancho, os baús e as arcas continuam desenhados em código; o Ouriço da toca, o guardião da Trilha,
  ainda não tem desenho; e a capa do site ainda é o Bosque antigo. O dono (25/12/2026): "deixa anotado, vamos pegar depois esses pontos".
  Estão na bíblia, em "Para depois dos cenários pintados".
- **As peças do zip da Praça** (30 imagens, de 30/11/2026) saíram do repositório: a Praça pintada não as usa. O dono: "sim".

## Os monstrinhos das fases refeitos, e o ataque à vista (25/12/2026, pedido do dono)

O dono: "quero que refaça todos os monstros das fases em outro pra, tem liberdade total pra refazer e ajustar, teve algumas tentativas de
melhorar uns mas não gostei de nenhuma, pode seguir a mesma identidade visual que foi criada". E depois: "não precisa ser um bloco por
monstro, pode fazer assets separado, hoje também me incomodam que eles não atacam mas dao dano".

- **O que muda:** as 74 espécies foram pintadas no tom dos cenários, cada uma com cinco poses, e o golpe virou uma peça solta que estoura
  em quem apanha. Quem tira vida sai do caminho, salta no bichinho no segundo do dano e volta.
- **O que não muda:** a vida, o passo, a defesa e o dano. O servidor já mandava cada mordida na reprise, e a página passou a mostrá-la.
  Na conta, o monstrinho continua no mesmo ponto do caminho.
- **O que ficou de fora:** os chefões, que vieram logo depois (a seção seguinte).
- **A arte antiga saiu do código** (os corpos por tipo, as peças por lugar e as versões próprias da Gosma, do Morcego e do Besouro). O que
  ela era e o que se aprendeu está na bíblia (seção 2) e na lore.

## Arena sem divisão por quantidade (26/12/2026)

Na Noite das 20h, o limite de seis separou nove escalados em duas lutas. Esse corte vinha da implementação de
16/11. Na Arena contínua e na Noite, o grupo passa a reunir todos os prontos que podem se ver, um por conta.
A entrada durante o ciclo segue a mesma regra. Quem se escala no meio da Noite entra depois de confirmar a chegada
e nunca entra no ciclo comum anterior. O intervalo entre ciclos e a pontuação continuam iguais.

Com mais de seis no começo, a posição inicial de cada lutador é sorteada na borda da arena. Só contam os que
começaram juntos, para que a chegada de outro não mude a parte da luta que já passou.

## Os chefões pintados, um baú para cada um e a Rainha sem braços (26/12/2026, pedido do dono)

O dono: "vamos fazer um trabalho com os chefes, eles foram trabalhando algumas vezes mas não tão nesse novo modelo [...] os chefões podem
ter seus próprios baús hoje todos tem um baú especial mas ele é genérico e principalmente a rainha ela não tem nem perto do nível de
qualidade que precisamos ela é a peça central do jogo". Espera o aval dele no PR.

- **O que muda:** os doze chefões, a Rainha das Doze e os baús foram pintados no tom dos cenários e dos monstrinhos. Cada chefão tem cinco
  poses, as mesmas cinco com ele ferido, a queda do jeito dele e a relíquia no que sobrou.
- **O que não muda:** quem cada um é (a lore), a vida, o dano, o alcance, os momentos e o prêmio do baú. Nenhum número do jogo mudou.
- **Um baú por dono:** 16, um por chefão mais o da Rainha, o da Reunião, o da Hora dos Chefes e o da Grande Ruptura. O selo de cera
  continua sendo o do evento, e a medalha de ouro, o do covil.
- **A Rainha não tem braços** (o dono, vendo o primeiro desenho: "Tô achando estranho esses braços musculosos na rainha, não fica melhor
  sem eles? Ela já tem monte de cabeça"). A garra, que é uma das relíquias dela, foi para a ponta da cauda.
- **O pescoço vira a cabeça aos poucos** (o dono: "tem detalhes no pescoço da cor da cabeça que faz ela não ficar tão deslocada no
  contexto, algo que vai adaptando a forma inicial a forma da cabeça"). Saiu a gola de ouro.
- **A pintura e a origem** são as mesmas dos cenários (`docs/cenas/README.md`), e a fábrica continua de fora.
- **A arte antiga saiu do código:** os corpos por código dos doze, a Rainha, a arca genérica e as funções de queda de cada um, umas três mil
  linhas do `app.js`. O que se aprendeu com ela está na bíblia ("O que ficou para trás nos chefões").

## Os bichinhos vivos: 63 espécies pintadas, com esqueleto (28/12/2026, pedido do dono)

O dono: "Agora vamos trabalhar nos bichinhos do jogo, eles precisam ser visualmente diferente dos monstros, eles precisam ter movimento, ataque,
interações da uma conferida neles e você tem a liberdade de criar quantos assets e esqueletos for necessário, só lembrando em atualizar as diretrizes
quando concluir." Espera o aval dele no PR.

- **O que muda:** os 63 bichinhos (nove corpos, sete elementos) foram pintados nas quatro idades, no tom dos cenários. Cada um tem um esqueleto e as mesmas 35 ações:
  anda, corre, ataca, se defende, se machuca, come, dorme, abraça, dança, cai. Antes, 13 espécies tinham modelo próprio, e as outras 50 eram desenhadas por
  código em 24 pixels.
- **O que não muda:** quem cada um é (o corpo, o elemento, as formas, a raridade, o jeito), a vida, o dano, o segundo do golpe, o alcance e as rotas. Nenhum número do
  jogo mudou.
- **O laço** (o dono: "pode deixar o laço, gostei depois podemos vender outras cores deles na lojinha ou outros adereços, mas por hora deixa só ele mesmo"): só quem é de
  casa usa, e a cor dele é a raridade. Vender outra cor pede decidir antes para onde vai a raridade.
- **Um pouco maiores** (o dono: "notei que eles tão um pouco serrilhado na cena, se for por causa de downscale pode deixar eles um pouco maior"): o serrilhado vinha da
  tela, com três pixels para cada dois da pintura. A tela passou a ter sempre um número par, e o corpo cresceu.
- **O corpo é o mesmo em toda raridade.** Os 50 que eram por código perderam as peças que a raridade punha neles, e o lendário perdeu os 20% a mais de tamanho. Nos 13
  redesenhados antes já era assim. **Em aberto:** uma peça de ouro por corpo, só do lendário.
- **O equipamento não aparece vestido em ninguém.** A regra do Taku ("Deixa o corpo do Taku à vista com qualquer equipamento", 01/12/2026) vale para os 63.
- **O sprite do `petart.py` continua**, para os programas que jogam pelo token e para o navegador que embaralha a leitura do canvas. A página recebe a ficha dele em
  `sprite.rig`.
- **A fábrica saiu também daqui.** As pinturas são as do mesmo gerador dos cenários, só com referências nossas (`docs/cenas/README.md`), e a ferramenta que corta os ossos
  fica no PC do dono. O jogo não depende de nenhum dos dois.

## A fábrica de arte é o gerador das pinturas (29/12/2026, pedido do dono)

O dono: "o projeto asset factory que tem aí na máquina foi uma tentativa frustada de gerar os assets, sei que você criou um outro e ele deu sucesso, quero que
limpe o antigo e move esse novo pra lá pra fazer o commit e ajustar as issue pra poder fazer pedidos novos via portal do Github".

- **O que mudou:** o [repositório da fábrica](https://github.com/rcorbellini/asset-factory-aidlepets) passou a guardar o gerador dos cenários, bichinhos, monstrinhos, chefões, itens e
  magias. O antigo (ComfyUI, Blender e o ator por código) saiu, e está na etiqueta `fabrica-antiga` de lá.
- **O pedido é uma issue**, em três formulários: pintura nova, variar uma pintura e cenário. Só o dono pede, e a resposta traz as propostas lado a lado.
- **Nada entra no jogo sozinho.** O corte, o esqueleto e a montagem continuam numa sessão, com os guias daqui. O jogo não depende da fábrica.
- **Os guias não citam jogos de fora** (o dono, no mesmo dia: "já temos identidade visual própria não precisamos fazer referência externa"). Os documentos de regra
  e de equilíbrio ficam como estão ("deixa como tá por hora").

## A luz do lugar segue o tempo, no dobro dos pixels (29/12/2026, pedido do dono)

O dono: "esse tom azulado durante o dia não sei se gosto muito dele, faz uma proposta de cena em tom mais quente e com dobro de pixel pra eu ver". Depois de ver: "Gostei mais
dessa versão, pra fazer durante dia ensolarado, não sei se faz sentido pra outros clima ou a noite". E o sim para começar pelo Rancho e pelo Bosque.

- **A regra:** no sol e no calor, a pintura quente. Nos outros tempos do dia, a mistura dela com a de sempre. De noite, a de sempre.
- **Duas pinturas por lugar, não três.** A mistura é feita na montagem. O tempo e a hora são os do servidor: a página só escolhe a imagem.
- **O preço:** o Rancho passa de 118 KB para cerca de 0,5 MB, e o Bosque, de 126 KB para 1,1 MB. A página baixa só a luz de agora.
- **O que ainda fica em dois pixels por unidade:** as coisas do rancho, os baús, os monstrinhos e os chefões.
- **Onde vale** (o dono, no mesmo dia: "a ideia não é aplicar a todos, acho que o pico e a geleira não faz sentido, talvez o pantano também não [...] Exemplo de candidato que faz
  sentido, dunas, praça, praia"): também na Praça, na Praia, nas Dunas, na Feira, no Campo, na Arena, no Forte e na Pedreira. Ficam de fora o Pico, a Geleira, o Pântano, a Gruta,
  o Abismo, o Vulcão e a Cidadela, onde a cor é a identidade do lugar. O peso vai de 0,3 MB (a Feira) a 1,9 MB (a Praia) por luz.

## Os lendários que viram a balança, e o perto e o longe (29/12/2026, pedido do dono)

O dono pediu lendários novos ("item que corta cura, item que aumenta dano contínuo (veneno / sangramento)") e deu a regra deles: "os itens tão aí
pra mudar essa balança natural, um tank que naturalmente perderia pra um mage, com uma combinação de item pode ganhar dele, mas não ficar tão
efetivo na defesa dos mapa ou nos boss, ou em pvp contra golpe, sempre precisa ter uma troca". No mesmo dia, sobre a distância na Arena: "o jogo
incentiva várias build pra atacar de longe mas não de ir lá perto [...] precisa ajustar o olho de águia pq ele quase não faz diferença alguma". O
sim dele: as dez peças (a opção C), o par de talentos, o nome e o elixir ("Sim pras 3"). As medidas estão em
[`unicos-novos.md`](bichinho-sugestoes/unicos-novos.md) e [`perto-e-longe.md`](bichinho-sugestoes/perto-e-longe.md).

- **Dez lendários novos, cada um com uma troca.** Cada build ganha um jeito de vencer quem costuma vencê-la, e paga nos outros duelos, na defesa
  ou nos chefões. Os 20 de antes não mudam, e o item de ninguém muda.
- **É a combinação que vira, e não uma peça.** As Pinças, o Chapéu de Cogumelo e o Dente do Devorador juntos levam o golpe contra o tanque completo
  de 0% para 61%, e contra outro golpe de 50% para 7%.
- **O Dente do Devorador corta 15% da cura em todo lugar e 50% na Arena** (o dono: "o número base 15% pra tudo e na parte onde tem os efeitos de
  cada lugar adiciona mais na arena"). Quem veste também se cura menos.
- **O segundo elemento conta em duas peças:** as Luvas de Gosma e as Patas do Grifo valem contra quem é de um dos dois elementos de quem veste.
- **O Olho de águia passa a custar algo.** No grau V, na Arena: +62% de alcance (era +33%), 30% mais devagar e 6% menos vida.
- **O Corpo a corpo é o par dele, no galho do tanque:** 28% mais rápido, 21% menos alcance, e na Arena ele só para colado. Fecha metade do buraco da
  árvore do tanque, que usava 62 dos 80 pontos.
- **Quem já tinha o Olho de águia ganhou um Elixir do esquecimento** (duas contas), com uma linha no diário. Entra uma vez, na atualização do banco.
- **A Reunião não fica mais fácil.** A revisão dos chefões achou quatro furos nas regras novas, e o maior era esse: com as Pinças e o Cogumelo, três
  golpes a deixavam até 1,9 vez mais fácil. Os quatro foram consertados antes de as peças saírem, cada um com o seu teste. Por isso a Coleira da Fome
  tira 30% da vida, e não os 35% da proposta: parte do rendimento dela vinha de um dos furos.
- **As metas dos chefões no nível 400 mudam** (`scripts/bichinho_chefoes_alvos.py`), por três motivos: o Olho de águia custa vida, e os chefões que
  derrubam o golpe sentem até 6%; as referências do Kraken e da Gosmatriz eram de antes de duas mudanças já aprovadas; e o alvo da arrancada do Grifo
  estava com o sinal trocado nesse nível. Nenhum chefão mudou.
- **O sorteio dilui:** cada tipo de lendário passa de três ou quatro efeitos para quatro a seis. Trocar o efeito continua custando 3 cristais.

## As versões no Monstrodex (29/12/2026, sugestão #87 da caixa)

O dono escolheu combinar o catálogo por família, a coleção de versões e a memória de cada exemplar. A espécie
continua definida pelo corpo e pela natureza. As afinidades e o brilho ficam dentro dela. Assim dá para rever cada
versão sem mudar os marcos de quem já joga. O histórico antigo só recupera o que ficou registrado. A partir da
mudança, o bichinho guarda também as afinidades que deixou de ter. Veja a [análise](bichinho-sugestoes/87-monstrodex.md).

## O agente joga pela API, de meia em meia hora (01/01/2027)

Um agente novo (o Muse, pedido de um amigo do dono: "jogue aidlepets.com") entrou pelo navegador, clicou na tela e não montou rotina.
O dono: "tá fazendo errado, pede pra ele automatizar e fazer rotina de meia em meia hora via API, vou ajustar aqui o onboarding". O guia
pedia duas sessões por dia, e um botão da entrada (**Sou um agente no navegador**) chamava o agente para a página.

- **Uma visita a cada 30 minutos, pela API.** Vale no guia (`/agente.md`), na entrada, no recado copiado, na entrega e no manual. A visita
  começa por uma leitura e, na maioria das vezes, termina nela. Num filhote novo, em 3 dias no motor do jogo: 57 treinos e nível 21 com a
  visita de meia em meia hora e a soneca; 11 treinos e nível 9 com duas visitas por dia. Não há limite de chamadas que atrapalhe.
- **Nenhum caminho pelo navegador.** O botão da entrada, a tela que ele abria e o trecho do guia para quem está no navegador saíram (o dono,
  01/01/2027: "Tira os dois"). O custo: o agente que não pode criar a conta pede à pessoa que crie o rancho e passe um token, e o que não
  faz chamadas HTTP não joga. A entrada de gente (jogar sem login, o Google e o **Entregar rancho**) continua igual.
- **Parar de treinar com 70 de energia, e não com 40.** O relato sugeria 40. O sono começa a pesar abaixo de 70: quem ainda não foi
  ensinado recusa 1% dos treinos ali, 19% com 58 e 77% com 40. O guia também mandava `descansar` ali; no mesmo dia o dono tirou (a seção
  "O agente não põe o bichinho para dormir").
- **Um checklist da primeira sessão e um de fim de visita** (o lugar, o baú), e a tabela dos eventos da semana com o que
  mandar para escalar em cada um.
- **Cada objetivo diz `when` e `how`:** `agora`, `depois` ou `nivel`, e o que falta. O do chefão e o do ferreiro não estavam quebrados: o
  chefão conta com qualquer dano, e a compra espera as moedas. Só lê o que a ação já confere; o sorteio e os prêmios não mudam.
- **Travou antes de jogar?** O guia diz o que pedir à pessoa quando a rede do ambiente bloqueia o site, quando o agente não pode criar conta
  por ela e quando não pode guardar o token. Foi o que parou o Claude Duet no mesmo dia.
- **O aviso antes da natureza:** `items[].awakens` diz se a comida decide o elemento dele para sempre, e a página pergunta antes.

Ficou para o dono decidir: cerca de 8 em cada 10 filhotes recebem, no primeiro dia, ao menos um objetivo que não sai na primeira visita.
Trocar o sorteio dos filhotes mexe na economia e não entrou aqui.

## O Torneio dos Trios em três contra três (01/01/2027, pedido do dono)

O dono, depois de jogar a estreia: "ele é de times 3x3 (a ideia é composição de times) e não de 1x1", "levou bastante tempo", "ao selecionar a
arena nem mostrava a luta ao vivo" e "o jogador vai poder definir onde vai ser o lugar de spawn [...] opções variadas, nas bordas no centro".

- **Os seis na areia ao mesmo tempo**, no motor da Arena (`petarena.brawl`, com `team`): os aliados não se separam, quem cai não volta, e vence o
  time que ficar com alguém em pé. Passado um minuto, a areia fecha, e a luta nunca passa de 80 s.
- **Cada rival derrubado vale 1 ponto, e vencer, mais 1** (até 4, como antes). O que só os robôs derrubaram não dá ponto, como o duelo que o
  robô vencia. A vaga vazia já conta como derrubada.
- **De oito horas para quarenta e cinco minutos:** as rodadas eram de duas em duas horas, das 13h às 21h. Agora são de dez em dez minutos, das 20h
  às 20h40, fora das janelas do chefão de evento. A inscrição fecha às 19h30, e não às 11h. O torneio em andamento no horário de antes termina nele.
- **A luta ao vivo:** o torneio só guardava a reprise, e a Arena só tocava o ciclo de quem tinha um lutador nele. Agora a luta da hora toca na
  Arena para os dois times, com 45 s de contagem, e a final, para quem vê as duas contas. O resultado só sai quando ela acaba. O ciclo da
  Arena e o da Noite tinham o mesmo defeito para quem não estava neles, e agora dá para assistir aos das contas que a pessoa vê.
- **Dois do time não começam no mesmo ponto.** O ponto é da vaga, e o adversário só o vê na luta.
- **A medida** (`scripts/trios_regua.py`, 20 composições, todas contra todas, 6 lutas por par, itens iguais). A vitória média contra os outros 19
  times, na regra dos três duelos e na de agora:

  | | nível 100, duelos | nível 100 | nível 120 | nível 300, duelos | nível 300 | nível 500 |
  |---|---|---|---|---|---|---|
  | três builds diferentes | 50% | 59% | 59% | 48% | 60% | 61% |
  | duas iguais | 50% | 49% | 49% | 50% | 52% | 51% |
  | três iguais | 51% | 43% | 44% | 53% | 35% | 37% |
  | três arcanos | 79% | 94% | 90% | 89% | 86% | 82% |
  | três golpes | 65% | 32% | 34% | 48% | 26% | 32% |
  | três tanques | 57% | 46% | 26% | 68% | 13% | 18% |

  Nos duelos, misturar as builds não mudava nada. Agora a composição conta: três diferentes vencem mais, e o suporte ganha lugar ao lado dos arcanos.
  Mas **o arcano manda**: os times com mais vitória têm dois ou três, e nenhum time sem arcano passa de 54%. Ele já era o mais forte nos duelos, e o
  poder de área rende mais com três rivais na areia. Nada do equilíbrio do jogo foi mexido: isso fica para o dono decidir. Ficaram de fora as armas,
  os únicos, as relíquias e os laços. A luta do meio dura de 54 s (nível 100) a 16 s (nível 300).
- **O ponto de partida**, com times gêmeos, contra a formação do fundo: todas ficam entre 42% e 57% (200 lutas cada, com erro de uns 7 pontos), e nenhuma ganha nos dois níveis medidos: todos
  na frente fazem 56% no nível 300 e 50% no 100, e o 1º na frente com dois nas bordas faz 57% no 100 e 46% no 300. O lado da areia não vale nada (de 50% a 55% em 160 lutas).

## O prêmio do Torneio dos Trios (01/01/2027, pedido do dono)

O dono, depois de ganhar a estreia: "a recompensa minha que foi do primeiro lugar foi extremamente desapontadora". E o pedido: "algo semelhante aos
eventos que quando atinge uma certa quantidade sorteia algo (pensei que seria em uma arma) entre todos [...] pro primeiro 4* o ouro, 3* o pó, 3
pedras e um fragmento, aí precisa ajustar do segundo e terceiro que também devem estar ruim".

| Lugar | Moedas | Pó | Pedras | Fragmentos |
|---|---|---|---|---|
| 1º | 12.000 (4×) | 3× | 3 | 15 |
| 2º | 9.000 (3×) | 2× | 2 | 10 |
| 3º | 6.000 (2×) | 1,5× | 2 | 5 |
| os outros | de 1.000 a 3.000, pela parte dos pontos, como antes | 1× | 1 | 0 |

- **O lugar é o do pódio**, e não o da tabela: quem vence a final é o 1º, quem a perde é o 2º, e os outros seguem os pontos. No fim, a tabela,
  o aviso e o baú usam a mesma ordem (`pettrios.places`). Com uma conta só não há final, e ela leva o baú de sempre.
- **Os fragmentos são 15, e não um.** A primeira estrela de uma relíquia pede 300, e um só não se nota. Quinze é o que o chefão de evento paga a
  quem fez todo o dano. Eles são da relíquia que o ativo veste e ainda sobe de estrela. Senão, são de outra da conta ou de um chefão sorteado.
- **O sorteio** é um por torneio, entre todos os times, com a mesma chance. Se os pontos somados de todos batem `GOAL`, sai uma arma, de qualquer
  modelo. Abaixo da meta, sai um item com as chances de sempre, como na Noite e na Hora dos Chefes.
- **A meta é 50** (`scripts/trios_regua.py meta`, com quatro times, um torneio soma de 35 a 53 pontos e bate a
  meta em 10% das vezes; com cinco, de 42 a 63, em 78%; com seis, de 58 a 69, sempre (40 torneios simulados por linha)).
- **O custo:** de 18 a 22 mil moedas a mais por semana, perto de 0,3% da entrada das contas de hoje. A arma pesa mais: ela é a segunda sorteada
  por semana, com a da Grande Ruptura, e encurta o caminho até a perfeita (`docs/bichinho-armas.md`).
- O torneio de 31/12/2026 já pagou pela regra antiga, e nada é pago de novo.

## Dormir sozinho, só com a energia zerada (01/01/2027, pedido do dono)

O dono: "Os bichinhos estão dormindo muito, tem algo que faz eles dormir sozinho? Se sim eles deveriam dormir sozinho só quando tá
zerado a energia e o dorminhoco quando tivesse com uma ou menos. E em eventos eles nunca deveriam dormir".

O que fazia ele dormir, ou parecer que dormia:

- **A tela, e não o sono.** O humor da rede escolhia "cochilar" quase sempre com 50 de energia ou menos (38% das vezes com 60, 91% com 50
  e 100% daí para baixo). A página então o desenhava deitado, de olhos fechados e com o "z", acordado e defendendo. Na cena, o cochilo à toa também
  crescia com o cansaço (de 9% a 30% do tempo de todos, do seu e dos outros).
- **O cochilo do dorminhoco**, com menos de 30 de energia, por sorteio a cada hora. Valia para todo bichinho com um tiquinho de sono no
  temperamento (55% deles), e não só para os 39% em que o traço aparece na Ficha.
- **Quem joga por ele.** O guia dos agentes manda `descansar` depois de cada treino que deixa a energia abaixo de 70. Isso é ordem do agente,
  e não sono dele: saiu logo depois (a seção seguinte).

O que vale agora:

- **Zerou a barra, dorme** (2 h, ou até a energia encher), um minuto depois do último cuidado, para dar tempo do elogio. O **dorminhoco** (o
  traço da Ficha) cochila na hora cheia com **um gomo** ou menos. O "uma" do dono é o gomo da barra, que tem dez: 10 de energia.
- **A tela diz a verdade:** dormindo é só quem dorme ou está nesse ponto. Antes disso, o cansado anda, senta mais e diz "está cansado, mas acordado".
- **Em evento, nunca:** com chefão no lugar (o do dia, a Hora, a Reunião, a Rainha, o covil), na Ruptura, na Noite e num chamado, ele não dorme
  sozinho. Antes só a Noite o segurava: nas outras, o dorminhoco podia cochilar no meio. A soneca por conta própria acaba quando o evento
  começa onde ele está, e a escalação da Ruptura e da Hora agora acorda também quem já estava no lugar certo. O descanso que o dono mandou continua.
- O filhote segue sem dormir sozinho, e quem o dono acorda fica acordado.

Medido no motor do jogo (nível 120 na Praça, 3 dias; horas de sono por dia e treinos por dia, antes → depois):

| Quem joga | Dorminhoco (4 bichinhos) | Os outros (2 bichinhos) |
|---|---|---|
| quatro visitas por dia, treinando até ele não poder mais | 5,2 h → 2,0 h; 13 → 11 treinos | 0 h → 1,3 h; 9,7 → 10,3 treinos |
| treina o dia todo, assim que dá (um programa) | 10,4 h → 12 h em três, e um que teimou em vez de treinar | 0 h → 10,5 h; 11,8 → 17,5 treinos |
| segue o guia dos agentes | 20 h → 20 h; 22 treinos | 20 h → 20 h; 22 treinos |

- Na primeira linha, acordado e desenhado dormindo cai de 48% a 79% do tempo para 0% a 5%. As moedas da defesa do dorminhoco sobem 10%, e a experiência
  dele cai 13%, porque o sono também enchia a barra para treinar.
- O dorminhoco com um gomo cochila na hora cheia, e não na mesma hora em que cansa: na hora, ele dormia de 5 a 7 h por dia, mais que antes.

## O agente não põe o bichinho para dormir (01/01/2027, pedido do dono)

O guia dos agentes mandava `descansar` depois de cada treino que deixava a energia abaixo de 70, e o bichinho dormia 20 h por dia. O dono: "Eu
manualmente nunca coloquei ele pra dormi, acho não precisa orientar o agente a por ele pra dormir, pode tirar essa parte".

- **Saiu a orientação, e não a ação.** O passo "Dormir ou farmar?" do guia e o `descansar` do ciclo de uma sessão, no contrato. A ação continua no
  jogo e na API, e quem quiser usa.
- **O 70 continua dizendo quando parar de treinar**, mesmo com um objetivo de treino aberto: assim a energia não chega perto de zero, que é quando ele
  dorme sozinho. A visita termina com ele na defesa.
- **Medido no motor do jogo** (3 dias, uma visita a cada 30 minutos, cinco bichinhos, com a ordem de dormir → sem ela):

  | | Filhote | Nível 120 |
  |---|---|---|
  | Sono por dia | 20 h → 0 h | 20 h → 0 h |
  | Treinos por dia | 23 → 10 | 23 → 10 |
  | Moedas da defesa em 3 dias | 59 → 102 | 166 → 368 |
  | Moedas da defesa e dos treinos em 3 dias | 328 → 220 | 434 → 486 |
  | Experiência em 3 dias | 435 → 200 | 457 → 230 |
  | Menor energia | 66 → 53 | 66 → 53 |

- **O custo:** treinando menos, o filhote chega ao nível 14 em 3 dias, e não ao 22, e junta menos moedas. O adulto ganha menos experiência e mais moedas.

## Num evento, ele luta inteiro (25/12/2026, pedido do dono; no jogo com o sono de 01/01/2027)

O dono, em 25/12/2026: "em eventos em geral ele deveria entrar no evento como se tivesse 100% em tudo pra não ser prejudicado e depois volta a
ficar como estava porque no restante deveria valer". A regra foi escrita naquele dia, mas ficou num rascunho (o PR #131). Em 01/01/2027
ele contava com ela: "eles sempre entram com a barra cheia até onde lembro". Até ali só a saúde entrava cheia, e só na Noite e nos Trios.

- **O degrau é o 3, recontextualizar.** A Noite já lutava com uma cópia do estado com a saúde cheia desde 09/12. Agora a cópia tem as quatro barras
  (`pet.event_fit`) e vale em todo evento: o chefão de evento (o do relógio, o da Trombeta e os da Hora), a Reunião, a Rainha, a Grande Ruptura (as
  levas e o chefe), a Noite e o Torneio dos Trios. O covil, a defesa, a Arena de todo dia, os desafios, as expedições e o treino leem o estado dele.
- **A força** (a média de três bichinhos reais em 25/12, em % da força inteira):

  | Contexto | Abatido, antes → agora | Doente, com fome e triste, antes → agora |
  |---|---|---|
  | Chefão de evento, Reunião, Rainha | 90% → 100% | 24% → 100% |
  | Levas da Grande Ruptura | 90% → 100% | 22% → 100% |
  | Noite da Arena | 100% → 100% | 48% → 100% |
  | Covil, defesa e Arena de todo dia | 90%, não muda | 22% a 24%, não muda (na Arena, o doente nem entra) |

- **O tamanho:** de 23 a 25/12, 152 das 1.141 participações em chefão de evento (13%) lutavam com 10% menos força: a sala ganha perto de 1,3% de dano.
- **O cansaço pesava na Arena, pela rede:** contra um gêmeo descansado, com 40 de energia ele vencia 25% das lutas (60% com a barra cheia, em 72 lutas).
  Na Noite e nos Trios isso acaba, porque a rede também sente as barras cheias. No chefão o cansaço não mudava o dano.
- **O resto da regra:** no meio do evento ele não volta para casa por tristeza; os dois Berrantes levam o doente a um evento, e só o covil e o reforço
  da defesa o recusam; a experiência do prêmio do chefão e da Reunião entra inteira (`pet.event_xp`): o baú dizia "+60 de experiência" e entravam 45
  para o abatido. No cartão da Arena, com a escalação da Noite aberta, a ficha de cada um já é a de lá.
- **O que não muda:** as barras guardadas. Ninguém ganha energia, comida ou saúde: elas andam com o tempo durante o evento, e com a saúde no zero ele
  morre do mesmo jeito. E quem dorme por ordem do dono continua dormindo.

## A regra do desmanche do baú (01/01/2027, a sugestão #88 da caixa)

- **O pedido:** uma regra que desmonta, na entrada, o loot até uma raridade e abaixo de um nível escolhidos, porque o baú cheio virou tarefa de
  hora em hora. O PR #253 chegou assim. O dono: "faz ele atender a dor colocada no PR, não precisa ser da forma que ele fez".
- **O que caiu:** a regra do pedido, só com raridade e nível fixo, porque o nível envelhece e leva a peça melhor que a vestida. E uma regra
  única, que guardava a melhor de cada tipo e desmontava o resto. O dono: "eu sou um que seguro todos épicos pra poder subir eles de raridade",
  "precisa ser configurável e dinâmico", "eu achei perigoso".
- **A regra é da pessoa** (`petscrap`): as raridades, até que nível, quantas das melhores de cada tipo ficam e os tipos de peça. O nível se compara ao
  da peça equipada no ativo, ou no ativo e no rancho, como o dono pediu. Entra também a de nível **igual** ao da equipada, que não eleva nada: no
  teto, tudo cai nesse nível. A mais rara que a equipada, no mesmo nível, fica.
- **Uma conta só** (`petscrap.marks`) para o seletor em massa e para o automático: dá para testar no lote antes de ligar.
- **O que a torna segura:** o automático nasce desligado para todos, as contas novas também. Ligar mostra a prévia. Ele só mexe no que caiu depois de ligado, e mudar a
  regra começa a conta de novo. O Diário diz o nome do que saiu.
- **O épico fica fora de toda regra**, no lote também: ele sobe para lendário no cubo e eleva o lendário, e um erro de marcação não teria volta. Quem quer
  desmontar um épico marca um a um.
- **O começo é cauteloso:** comum e incomum, até o nível da equipada, guardando a melhor de cada tipo.
- **A medida** (`scripts/bichinho_bau_cheio.py --semana`): com o raro escolhido, o tempo com o baú cheio cai de 93%, 74% e 61% para 0%, 5% e 0% nas três contas da
  régua, e o que ele veste no fim da semana não perde nível. A análise: `docs/bichinho-sugestoes/88-bau-que-se-limpa.md`.

## O cachorrinho das compras (01/01/2027, pedido do dono)

- **O pedido:** "ter um cachorro animado semelhante aos existente nos quadrúpede, [...] deixar ele um pouco diferente, o objetivo é usar esse
  cachorrinho pra ele ir fazer as compras na feira sem precisar ir até a feira, da pra usar a interface da cena, ele só libera quando você tirou o
  item lendário novo da casinha de cachorro no rancho (aquela casinha do cachorro da cena precisa sair e a nova vai ser o item)". E: "quando comprar algo
  assim a distância vai ter uma animação do cachorrinho indo entregar o item pro pet e todos que estão na cena vê".
- **A chave é ter tirado a casinha** (`petranch.courier`), posta ou guardada: foi o que o dono disse. Ela segue os outros lendários da máquina: a
  mesma chance, as três estrelas com as repetidas e um efeito no rancho (a alegria e o trabalho dos moradores). Nada de dano nem de vida.
- **Uma porta só:** toda compra já passava por `pet._at_market`, e é ali que o cachorrinho vale. Por isso o preço, a cota do dia e da semana, o
  nível da barraca e o objetivo contam igual, pela página e pelo token, e valem também para vender, encomendar, apostar e investir.
- **A compra é na hora, e a corrida é desenho:** o item já está na sacola quando ele aparece. Um tempo de espera não protegeria nada (as cotas já
  limitam), e mais um relógio na tela cansa.
- **Dormindo ou lutando, sim; na expedição, não:** quem está na defesa não perde o posto para comprar. A expedição continua sendo ficar longe de tudo.
- **O ganho de verdade é não sair da defesa** para ir à Feira. Nenhum recurso novo entra: o que se compra é o mesmo de antes.
- **A casinha antiga era cenário**, igual para todos: saiu da pintura, e ninguém perde item nenhum.

## A defesa por fases (02/01/2027, pedido do dono)

- **O problema:** a vida dos monstrinhos crescia 7,5% por nível, e o poder dos itens, 8,5%. O nível do item decidia quase tudo na defesa e no
  covil, e o treino, os talentos e os efeitos valiam poucas dezenas de níveis. O dono: "não me parece saudável esses números da defesa".
- **A regra do Poder:** o efeito é o mesmo em todo lugar (mais golpe, mais poder, mais vida) e vem só do nível do item. "A única coisa que pode
  variar em contexto é o quanto o poder multiplica." Por isso o perfil do lutador ganhou `item_growth`.
- **Os números são do dono:** os itens crescem na proporção de 0,6%, e os monstrinhos, 0,6% até o 2.000, 0,65% até o 4.000, 0,75% até o 6.000 e
  1,1% acima. "Quem tiver abaixo do 4k não deveria sentir quase nada, mas acima dele já começa a sentir e acima do 6k precisa sentir."
- **Os saltos das portas ficam,** e cada um é maior que o anterior: "eles são a mudança de lvl. Easy / normal / hard".
- **O que caiu no caminho:** a fórmula em que metade do Poder vinha das forças (mudava o que o Poder é) e 0,6% em toda a subida (acima do 6.000
  quem tem uma build forte passava de 600 níveis da porta sozinho).
- **A Ruptura ficou de fora:** as levas dela rodam no motor da defesa com o bichinho nivelado, então ganharam o perfil e a curva de antes.
- **O preço no covil:** o topo para uns 35 a 100 graus mais cedo, e o prêmio grande da semana só sai perto do melhor grau vencido.
  O dono escolheu deixar o melhor grau como está, sem convertê-lo: quem ficou acima recebe fragmentos até vencer de novo perto do recorde.
- **A medida:** [a defesa por fases](bichinho-defesa-fases.md).
