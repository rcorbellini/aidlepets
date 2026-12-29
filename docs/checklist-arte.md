# Checklist de arte do AIdlePets

**Dentro** indica que há prova do mínimo. **Fora** indica uma lacuna conhecida. **Conferir** reserva o item sem prova suficiente ou sem régua própria. Só marque a caixa depois da revisão. A caixa mede a régua mínima, não a aprovação final de estilo.

Em cenários, “Dentro” mede interação e profundidade. O acabamento segue o tom dos cenários e tem avaliação própria na [revisão dos cenários](revisao-cenarios/README.md): o Bosque foi o piloto, e o dono juntou os 17 em 25/12/2026. Para cada rodada registre o material, a lacuna, a prova e a revisão. Atualize a avaliação em `scripts/arte_checklist.py` e rode `uv run python scripts/arte_checklist.py`. O teste confere a lista contra os catálogos.

| Grupo | Dentro | Fora | Conferir | Total |
| --- | ---: | ---: | ---: | ---: |
| Cenários | 16 | 1 | 0 | 17 |
| Pets | 63 | 0 | 0 | 63 |
| Monstrinhos | 74 | 0 | 0 | 74 |
| Chefões | 13 | 0 | 0 | 13 |
| Itens | 16 | 0 | 0 | 16 |
| Personagens de apoio | 0 | 0 | 5 | 5 |

## Cenários

[Régua](cenarios-producao.md) · marco, duas passagens, três ritmos e dois tipos de interação. Duas margens do mesmo banho contam uma vez.

- [x] **Rancho** · `rancho` · Dentro — [Quintal do Rancho](cenas-modulares.md#rancho). Poço, casinha, feno e banco com máscara. Folhagem, laguinho, fumaça e borboletas. Beber, explorar, cheirar a horta e cochilar.
- [x] **Praça** · `praca` · Dentro — [Fonte, laranjas e borboletas](cenarios-producao.md). Copa, fonte e muros com máscara.
- [x] **Campo de treino** · `campo` · Dentro — [Aparelhos do Campo](cenas-modulares.md#campo-de-treino). Poste, lenha, alvos e barreiras com máscara. Copa, bandeirolas e quedinha d'água. Treinar nos seis aparelhos, beber e colher.
- [x] **Feira** · `feira` · Dentro — [Bancas da Feira](cenas-modulares.md#feira). As quatro bancas encobrem quem passa atrás, com dez visuais e a obra. Panos, forja, fumaça e pombos. Comprar, cheirar as flores e vasculhar os caixotes.
- [x] **Pântano** · `pantano` · Dentro — [Brejo do Pântano](cenas-modulares.md#pântano). Tronco e juncos com máscara. Sapo, vagalumes, névoa e barco. Beber, explorar, subir e se esconder.
- [x] **Geleira** · `geleira` · Dentro — [Arco da Geleira](cenas-modulares.md#geleira). Rocha e cristais com máscara. Placas, cascatas, neve e pinguim. Beber, explorar, subir e se esconder.
- [x] **Dunas** · `dunas` · Dentro — [Oásis das Dunas](cenas-modulares.md#dunas). Obelisco, coluna e palmeira com máscara. Queda, folhas e escaravelho. Beber, explorar, cochilar e escalar.
- [x] **Cidadela do céu** · `cidadela` · Dentro — [Terraço da Cidadela](cenas-modulares.md#cidadela-do-céu). Os dois vasos floridos com máscara. Glicínias, quedas, pétalas e pombas. Explorar e cheirar.
- [ ] **Abismo** · `abismo` · Fora — [Costelas do Abismo](cenas-modulares.md#abismo). Brilho, chama fria e névoa. Explorar, cheirar e escalar. Só o lampião tem frente e fundo: falta uma segunda passagem no campo.
- [x] **Vulcão** · `vulcao` · Dentro — [Mina, basalto, obsidiana e moita](cenas-modulares.md#vulcão). Lava, fogo, folhagem e mariposa. Aquecer, explorar, escalar e cheirar.
- [x] **Praia** · `praia` · Dentro — [Enseada do Kraken](cenas-modulares.md#praia). Barco e palmeira encobrem o ator. Maré, folhas e gaivota. Banho nas duas margens e exploração do barco, concha e estrela.
- [x] **Bosque** · `bosque` · Dentro — [Poço do Bosque](cenas-modulares.md#bosque). Bosque na névoa: carvalho, queda, lampiões, libélula e vagalumes. Bebida pela margem seca e coleta no arbusto.
- [x] **Pico** · `pico` · Dentro — [Lago do Pico](cenas-modulares.md#pico). Ponte, pinheiro e granito. Neve, fumaça, riacho e pássaro. Aquecer, beber, explorar, escalar e se esconder.
- [x] **Gruta** · `gruta` · Dentro — [Cascata da Gruta](cenas-modulares.md#gruta). Ametista e água-marinha com máscara. Quedas, reflexos e morcego. Beber, explorar, cheirar e se aquecer.
- [x] **Pedreira** · `pedreira` · Dentro — [Grua da Pedreira](cenas-modulares.md#pedreira). Bloco e carga com máscara. Pó, grua, picareta e lagartixa. Explorar, escalar e vasculhar.
- [x] **Arena** · `arena` · Dentro — [Roda da Arena](cenas-modulares.md#arena). Corda em 13 trechos, com frente e fundo. Toldos, tendas e bandeiras. Treinar nos bonecos e explorar as armas.
- [x] **Forte** · `forte` · Dentro — [Pátio do Forte](cenas-modulares.md#forte). Árvores, armas e alvos com máscara. Copas, estandartes e lampiões. Treinar, explorar e descansar no banco.

## Pets

[Régua](pets-producao.md) · quatro idades, o esqueleto com as peças que se mexem, as 35 ações, tudo o que a ficha diz à vista e nenhum pedaço solto em nenhum quadro (`tests/test_pet_rig_art.py`). Pintados em 28/12/2026: o dono gostou do laço e pediu um pouco maiores. O Rabo de Cuia usa o corpo `anfibio-mare`.

- [x] **Pavio · Bolota de Brasa** · `bolota-brasa` · Dentro — A brasa redonda que não apaga: orelhas em labareda e um pavio aceso no alto. 4 idades, 12 ossos.
- [x] **Bibi · Bolota de Maré** · `bolota-mare` · Dentro — O dragãozinho d'água das barbatanas em leque. 4 idades, 14 ossos.
- [x] **Brotinho · Bolota de Folha** · `bolota-folha` · Dentro — A pera verde com duas folhas na cabeça. 4 idades, 9 ossos.
- [x] **Taku · Bolota de Raio** · `bolota-raio` · Dentro — A crista em V torto que sente a tempestade. 4 idades, 9 ossos.
- [x] **Jupará · Bolota de Sombra** · `bolota-sombra` · Dentro — O jupará da noite: a bola de pelo escuro com a lua na testa. 4 idades, 11 ossos.
- [x] **Mino · Bolota de Rocha** · `bolota-rocha` · Dentro — A pedra de orelhas compridas e coroa de cristal. 4 idades, 10 ossos.
- [x] **Tapiti · Bolota de Sem elemento** · `bolota-neutro` · Dentro — O tapiti de algodão: o coelho do mato que virou floco. 4 idades, 12 ossos.
- [x] **Dante · Bípede de Brasa** · `bipede-brasa` · Dentro — O saltador de capa e crista em brasa. 4 idades, 11 ossos.
- [x] **Lontrinha · Bípede de Maré** · `bipede-mare` · Dentro — A lontra do rio, com a onda no topete e a cauda de remo. 4 idades, 12 ossos.
- [x] **Mico-leão · Bípede de Folha** · `bipede-folha` · Dentro — O mico-leão da juba de folhas. 4 idades, 14 ossos.
- [x] **Quati · Bípede de Raio** · `bipede-raio` · Dentro — O quati do rabo aceso: um anel de cada vez. 4 idades, 13 ossos.
- [x] **Saruê · Bípede de Sombra** · `bipede-sombra` · Dentro — O gambá da noite, de cara branca em coração. 4 idades, 13 ossos.
- [x] **Dragão de Rocha · Bípede de Rocha** · `bipede-rocha` · Dentro — O dragão de placas que se equilibra na cauda. 4 idades, 13 ossos.
- [x] **Preguicinha · Bípede de Sem elemento** · `bipede-neutro` · Dentro — A preguiça que ri de tudo e abraça devagar. 4 idades, 9 ossos.
- [x] **Guará · Quadrúpede de Brasa** · `quadrupede-brasa` · Dentro — O lobo-guará de patas compridas e cauda de brasa. 4 idades, 13 ossos.
- [x] **Capivara · Quadrúpede de Maré** · `quadrupede-mare` · Dentro — A capivara que anda sempre de poça na cabeça. 4 idades, 11 ossos.
- [x] **Samambaia · Quadrúpede de Folha** · `quadrupede-folha` · Dentro — A raposa de cauda de samambaia. 4 idades, 13 ossos.
- [x] **Oncinha · Quadrúpede de Raio** · `quadrupede-raio` · Dentro — A onça-pintada de rosetas que acendem. 4 idades, 13 ossos.
- [x] **Tamanduá · Quadrúpede de Sombra** · `quadrupede-sombra` · Dentro — O tamanduá-bandeira que leva a noite na cauda. 4 idades, 13 ossos.
- [x] **Boizinho · Quadrúpede de Rocha** · `quadrupede-rocha` · Dentro — O boizinho de pedra da festa, com a estrela na testa. 4 idades, 14 ossos.
- [x] **Caramelo · Quadrúpede de Sem elemento** · `quadrupede-neutro` · Dentro — O vira-lata caramelo, que já era da casa. 4 idades, 13 ossos.
- [x] **Arara · Ave de Brasa** · `ave-brasa` · Dentro — A arara-vermelha de cauda em chama. 4 idades, 11 ossos.
- [x] **Martim · Ave de Maré** · `ave-mare` · Dentro — O martim-pescador que mergulha antes de pensar. 4 idades, 10 ossos.
- [x] **Beija-flor · Ave de Folha** · `ave-folha` · Dentro — O beija-flor de asas de folha. 4 idades, 11 ossos.
- [x] **Bem-te-vi · Ave de Raio** · `ave-raio` · Dentro — O bem-te-vi que canta antes do trovão. 4 idades, 12 ossos.
- [x] **Urutau · Ave de Sombra** · `ave-sombra` · Dentro — O urutau, a mãe-da-lua, que vê a noite inteira. 4 idades, 13 ossos.
- [x] **Tucano · Ave de Rocha** · `ave-rocha` · Dentro — O tucano de bico de pedra com veio de cristal. 4 idades, 11 ossos.
- [x] **João-de-barro · Ave de Sem elemento** · `ave-neutro` · Dentro — O joão-de-barro que leva a casa nas costas. 4 idades, 11 ossos.
- [x] **Boitatá · Serpente de Brasa** · `serpente-brasa` · Dentro — O boitatá, a cobra de fogo que cuida do mato. 4 idades, 12 ossos.
- [x] **Sucuri · Serpente de Maré** · `serpente-mare` · Dentro — A sucuri das águas, com barbatana de aguapé. 4 idades, 13 ossos.
- [x] **Jiboia · Serpente de Folha** · `serpente-folha` · Dentro — A jiboia do capuz de folhas. 4 idades, 11 ossos.
- [x] **Cascavel · Serpente de Raio** · `serpente-raio` · Dentro — A cascavel do guizo que faísca. 4 idades, 12 ossos.
- [x] **Silvão · Serpente de Sombra** · `serpente-sombra` · Dentro — O olhar claro na máscara escura. 4 idades, 12 ossos.
- [x] **Calçada · Serpente de Rocha** · `serpente-rocha` · Dentro — A cobra-calçada, de pedrinhas em onda. 4 idades, 10 ossos.
- [x] **Retalho · Serpente de Sem elemento** · `serpente-neutro` · Dentro — A cobrinha de retalho, costurada com sobra de chita. 4 idades, 12 ossos.
- [x] **Lamparina · Fantasma de Brasa** · `fantasma-brasa` · Dentro — A chama que mora numa lamparina. 4 idades, 12 ossos.
- [x] **Pingo · Fantasma de Maré** · `fantasma-mare` · Dentro — O pingo que caiu da onda e resolveu ficar. 4 idades, 11 ossos.
- [x] **Redemoinho · Fantasma de Folha** · `fantasma-folha` · Dentro — O redemoinho de folhas com gorro vermelho. 4 idades, 10 ossos.
- [x] **Corisco · Fantasma de Raio** · `fantasma-raio` · Dentro — O corisco, a bola de raio que anda pela cerca. 4 idades, 9 ossos.
- [x] **Luar · Fantasma de Sombra** · `fantasma-sombra` · Dentro — O pedaço de noite com antenas de estrela. 4 idades, 12 ossos.
- [x] **Carranca · Fantasma de Rocha** · `fantasma-rocha` · Dentro — A carranquinha de proa, que espanta o mal. 4 idades, 11 ossos.
- [x] **Dente-de-leão · Fantasma de Sem elemento** · `fantasma-neutro` · Dentro — O dente-de-leão que ninguém soprou. 4 idades, 10 ossos.
- [x] **Saúva · Inseto de Brasa** · `inseto-brasa` · Dentro — A saúva que carrega a própria brasa. 4 idades, 12 ossos.
- [x] **Libélula · Inseto de Maré** · `inseto-mare` · Dentro — A libélula que ouve a água. 4 idades, 14 ossos.
- [x] **Jougofix · Inseto de Folha** · `inseto-folha` · Dentro — O besouro da gema acesa e da viseira dourada. 4 idades, 9 ossos.
- [x] **Jataí · Inseto de Raio** · `inseto-raio` · Dentro — A abelhinha jataí, de listra que dá choque. 4 idades, 12 ossos.
- [x] **Grilo · Inseto de Sombra** · `inseto-sombra` · Dentro — O grilo da noite, que toca a asa como viola. 4 idades, 12 ossos.
- [x] **Tatuzinho · Inseto de Rocha** · `inseto-rocha` · Dentro — O tatuzinho-de-jardim que vira pedra quando se assusta. 4 idades, 11 ossos.
- [x] **Bicho-da-seda · Inseto de Sem elemento** · `inseto-neutro` · Dentro — O bicho-da-seda que fia o próprio laço. 4 idades, 13 ossos.
- [x] **Leiteiro · Golem de Brasa** · `golem-brasa` · Dentro — A pedra quente de ombros de quartzo. 4 idades, 10 ossos.
- [x] **Concha · Golem de Maré** · `golem-mare` · Dentro — O golem de concha que guarda a maré. 4 idades, 8 ossos.
- [x] **Jequitibá · Golem de Folha** · `golem-folha` · Dentro — O toco de jequitibá que brotou de novo. 4 idades, 8 ossos.
- [x] **Âmbar · Golem de Raio** · `golem-raio` · Dentro — O golem de âmbar com o raio preso dentro. 4 idades, 9 ossos.
- [x] **Breu · Golem de Sombra** · `golem-sombra` · Dentro — A ametista lapidada que só abraça de noite. 4 idades, 9 ossos.
- [x] **Morro · Golem de Rocha** · `golem-rocha` · Dentro — O morro de granito com o mato no topo. 4 idades, 9 ossos.
- [x] **Moringa · Golem de Sem elemento** · `golem-neutro` · Dentro — A moringa de barro que ganhou braços. 4 idades, 9 ossos.
- [x] **Sapo-flecha · Anfíbio de Brasa** · `anfibio-brasa` · Dentro — O sapinho-flecha que avisa pela cor. 4 idades, 10 ossos.
- [x] **Rabo-de-Cuia · Anfíbio de Maré** · `anfibio-mare` · Dentro — O que leva água na ponta da cauda. 4 idades, 10 ossos.
- [x] **Perereca · Anfíbio de Folha** · `anfibio-folha` · Dentro — A perereca que dorme fingindo de folha. 4 idades, 9 ossos.
- [x] **Pingo-de-ouro · Anfíbio de Raio** · `anfibio-raio` · Dentro — O pingo-de-ouro, o menor trovão da serra. 4 idades, 7 ossos.
- [x] **Salamandra · Anfíbio de Sombra** · `anfibio-sombra` · Dentro — A salamandra da noite, de guelras em estrela. 4 idades, 11 ossos.
- [x] **Muiraquitã · Anfíbio de Rocha** · `anfibio-rocha` · Dentro — O muiraquitã, o sapinho de pedra verde que dá sorte. 4 idades, 7 ossos.
- [x] **Rã-manteiga · Anfíbio de Sem elemento** · `anfibio-neutro` · Dentro — A rã-manteiga da beira do brejo. 4 idades, 7 ossos.

## Monstrinhos

[Régua](monstrinhos-producao.md) · cinco poses, o gigante com o pixel do mesmo tamanho, a cor em cada elemento e o ataque à vista no segundo do dano. O Forte usa os da Praça. Pintados de novo em 25/12/2026: o estilo espera o aval do dono.

- [x] **Praça · Gosma** · `gosma` · Dentro — Anda aos pulos, ataca de bote, com o respingo no alvo.
- [x] **Praça · Morcego** · `morcego` · Dentro — Anda voando, ataca de mergulho, com a mordida no alvo.
- [x] **Praça · Besouro** · `besouro` · Dentro — Anda nas patas, ataca de carga, com a mordida no alvo.
- [x] **Praça · Assombração** · `fantasma` · Dentro — Anda flutuando, agarra, com o som no alvo.
- [x] **Praça · Cogumelo** · `cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com os esporos no alvo.
- [x] **Praça · Lesma de cristal** · `lesma` · Dentro — Anda rastejando, cospe de longe, com o respingo no alvo.
- [x] **Praça · Curandeira** · `curandeira` · Dentro — Anda em pé, solta a magia de longe, com a luz no alvo.
- [x] **Praça · Tatu-escudo** · `tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Praça · Cogumelinho** · `cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com os esporos no alvo.
- [x] **Vulcão · Magmazinho** · `vulcao.gosma` · Dentro — Anda aos pulos, ataca de bote, com o fogo no alvo.
- [x] **Vulcão · Morcego-de-cinza** · `vulcao.morcego` · Dentro — Anda voando, ataca de mergulho, com a mordida no alvo.
- [x] **Vulcão · Besouro-de-obsidiana** · `vulcao.besouro` · Dentro — Anda nas patas, ataca de carga, com a pancada no alvo.
- [x] **Vulcão · Fumarola** · `vulcao.fantasma` · Dentro — Anda flutuando, agarra, com o fogo no alvo.
- [x] **Vulcão · Cogumelo-de-cinza** · `vulcao.cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com o fogo no alvo.
- [x] **Vulcão · Lesma-de-magma** · `vulcao.lesma` · Dentro — Anda rastejando, cospe de longe, com o fogo no alvo.
- [x] **Vulcão · Salamandra** · `vulcao.curandeira` · Dentro — Anda em pé, solta a magia de longe, com o fogo no alvo.
- [x] **Vulcão · Tatu-de-basalto** · `vulcao.tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Vulcão · Cinzinha** · `vulcao.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com o fogo no alvo.
- [x] **Praia · Água-viva** · `praia.gosma` · Dentro — Anda flutuando, agarra, com o choque no alvo.
- [x] **Praia · Gaivota-brava** · `praia.morcego` · Dentro — Anda voando, ataca de mergulho, com a pancada no alvo.
- [x] **Praia · Caranguejo** · `praia.besouro` · Dentro — Anda nas patas, ataca de garra, com a pancada no alvo.
- [x] **Praia · Espuma** · `praia.fantasma` · Dentro — Anda flutuando, agarra, com a água no alvo.
- [x] **Praia · Anêmona** · `praia.cogumelo` · Dentro — Anda em pé, ataca de garra, com a garra no alvo.
- [x] **Praia · Caramujo-do-mar** · `praia.lesma` · Dentro — Anda rastejando, cospe de longe, com a água no alvo.
- [x] **Praia · Sereinha** · `praia.curandeira` · Dentro — Anda aos pulos, solta a magia de longe, com o som no alvo.
- [x] **Praia · Tartaruga** · `praia.tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Praia · Anemoninha** · `praia.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com a pancada no alvo.
- [x] **Bosque · Musguinho** · `bosque.gosma` · Dentro — Anda aos pulos, ataca de bote, com a mordida no alvo.
- [x] **Bosque · Mariposa** · `bosque.morcego` · Dentro — Anda voando, ataca de mergulho, com os esporos no alvo.
- [x] **Bosque · Joaninha** · `bosque.besouro` · Dentro — Anda nas patas, ataca de carga, com a pancada no alvo.
- [x] **Bosque · Vagalume** · `bosque.fantasma` · Dentro — Anda voando, agarra, com a luz no alvo.
- [x] **Bosque · Cogumelo-pintado** · `bosque.cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com os esporos no alvo.
- [x] **Bosque · Lesma-de-folha** · `bosque.lesma` · Dentro — Anda rastejando, cospe de longe, com as folhas no alvo.
- [x] **Bosque · Dríade** · `bosque.curandeira` · Dentro — Anda em pé, solta a magia de longe, com as folhas no alvo.
- [x] **Bosque · Ouriço** · `bosque.tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Bosque · Pintadinho** · `bosque.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com os esporos no alvo.
- [x] **Pico · Floco** · `pico.gosma` · Dentro — Anda aos pulos, ataca de bote, com o choque no alvo.
- [x] **Pico · Coruja-das-neves** · `pico.morcego` · Dentro — Anda voando, ataca de mergulho, com a garra no alvo.
- [x] **Pico · Besouro-de-gelo** · `pico.besouro` · Dentro — Anda nas patas, ataca de carga, com o choque no alvo.
- [x] **Pico · Nevasca** · `pico.fantasma` · Dentro — Anda flutuando, ataca de garra, com o gelo no alvo.
- [x] **Pico · Cogumelo-de-gelo** · `pico.cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com o gelo no alvo.
- [x] **Pico · Lesma-de-geada** · `pico.lesma` · Dentro — Anda rastejando, cospe de longe, com o choque no alvo.
- [x] **Pico · Fada-do-gelo** · `pico.curandeira` · Dentro — Anda voando, solta a magia de longe, com o choque no alvo.
- [x] **Pico · Iéti-mirim** · `pico.tatu` · Dentro — Anda em pé, ataca de carga, com a pancada no alvo.
- [x] **Pico · Geadinha** · `pico.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com o gelo no alvo.
- [x] **Gruta · Gosma-de-cristal** · `gruta.gosma` · Dentro — Anda aos pulos, ataca de bote, com a mordida no alvo.
- [x] **Gruta · Morcego-cego** · `gruta.morcego` · Dentro — Anda voando, ataca de mergulho, com o som no alvo.
- [x] **Gruta · Besouro-ametista** · `gruta.besouro` · Dentro — Anda nas patas, ataca de carga, com a pancada no alvo.
- [x] **Gruta · Eco** · `gruta.fantasma` · Dentro — Anda flutuando, agarra, com o som no alvo.
- [x] **Gruta · Cogumelo-brilhante** · `gruta.cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com os esporos no alvo.
- [x] **Gruta · Lesma-de-cristal** · `gruta.lesma` · Dentro — Anda rastejando, cospe de longe, com o gelo no alvo.
- [x] **Gruta · Fada-luz** · `gruta.curandeira` · Dentro — Anda voando, solta a magia de longe, com a luz no alvo.
- [x] **Gruta · Tatu-de-quartzo** · `gruta.tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Gruta · Brilhinho** · `gruta.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com os esporos no alvo.
- [x] **Pedreira · Gosma-de-barro** · `pedreira.gosma` · Dentro — Anda aos pulos, ataca de bote, com o respingo no alvo.
- [x] **Pedreira · Morcego-mineiro** · `pedreira.morcego` · Dentro — Anda voando, ataca de mergulho, com a pancada no alvo.
- [x] **Pedreira · Besouro-escavador** · `pedreira.besouro` · Dentro — Anda nas patas, ataca de carga, com a pancada no alvo.
- [x] **Pedreira · Poeirinha** · `pedreira.fantasma` · Dentro — Anda flutuando, agarra, com a poeira no alvo.
- [x] **Pedreira · Cogumelo-de-pedra** · `pedreira.cogumelo` · Dentro — Anda em pé, ataca de cabeçada, com a pancada no alvo.
- [x] **Pedreira · Lesma-de-areia** · `pedreira.lesma` · Dentro — Anda rastejando, cospe de longe, com a poeira no alvo.
- [x] **Pedreira · Toupeira-curandeira** · `pedreira.curandeira` · Dentro — Anda em pé, solta a magia de longe, com o respingo no alvo.
- [x] **Pedreira · Tatu-mineiro** · `pedreira.tatu` · Dentro — Anda nas patas, ataca rolando, com a pancada no alvo.
- [x] **Pedreira · Pedrinha** · `pedreira.cogumelinho` · Dentro — Anda aos pulos, ataca de cabeçada, com a pancada no alvo.
- [x] **Pântano · Sapo-saltador** · `sapo` · Dentro — Anda aos pulos, ataca de bote, com a pancada no alvo.
- [x] **Pântano · Vagalume** · `vagalume` · Dentro — Anda voando, agarra, com a luz no alvo.
- [x] **Geleira · Pinguim** · `pinguim` · Dentro — Anda em pé, ataca de carga, com a pancada no alvo.
- [x] **Geleira · Iéti** · `yeti` · Dentro — Anda nas patas, ataca de garra, com a pancada no alvo.
- [x] **Dunas · Escaravelho** · `escaravelho` · Dentro — Anda nas patas, ataca de carga, com a pancada no alvo.
- [x] **Dunas · Múmia** · `mumia` · Dentro — Anda nas patas, ataca de bote, com a mordida no alvo.
- [x] **Dunas · Mumiazinha** · `mumiazinha` · Dentro — Anda aos pulos, ataca de cabeçada, com a poeira no alvo.
- [x] **Cidadela do céu · Harpia** · `harpia` · Dentro — Anda voando, ataca de mergulho, com a garra no alvo.
- [x] **Cidadela do céu · Nuvenzinha** · `nuvenzinha` · Dentro — Anda flutuando, solta a magia de longe, com o choque no alvo.
- [x] **Abismo · Sombra-viva** · `sombraviva` · Dentro — Anda rastejando, ataca de garra, com a garra no alvo.
- [x] **Abismo · Devorador** · `devorador` · Dentro — Anda em pé, ataca de bote, com a mordida no alvo.

## Chefões

Controle à parte. A Reunião reúne os mesmos chefões e precisa de uma prova em conjunto.

- [x] **Praça · Gosmatriz** · `reigosma` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Vulcão · Dragão de Brasa** · `dragao` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Praia · Kraken** · `kraken` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Bosque · Ent Ancião** · `ent` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Pico · Ave-trovão Gigante** · `avetrovao` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Gruta · Sombra Faminta** · `sombra` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Pedreira · Golem Colossal** · `golem` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Pântano · Sapo-rei** · `saporei` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Geleira · Mamute de gelo** · `mamute` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Dunas · Escorpião-rei** · `escorpiao` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Cidadela do céu · Grifo da tempestade** · `grifo` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Abismo · Devorador do abismo** · `devoradorrei` · Dentro — [Pintado](chefoes-producao.md) em 28/12/2026: corpo, fases, aviso, golpe, impacto e baú próprios.
- [x] **Rainha das Doze** · `rainha` · Dentro — [Pintada](chefoes-producao.md) em 28/12/2026: o corpo, as doze cabeças, as fases e a queda.

## Itens

[Régua](itens-producao.md) · um desenho por item nos dois tamanhos, a matéria da raridade, a pedra que troca com o elemento e a silhueta que se lê a 24 pixels. Pintados em 28/12/2026: o estilo espera o aval do dono.

- [x] **Equipamento comum** · `comum` · Dentro — 54 desenhos, em 48 e 24 pixels.
- [x] **Equipamento incomum** · `incomum` · Dentro — 36 desenhos, em 48 e 24 pixels.
- [x] **Equipamento raro** · `raro` · Dentro — 36 desenhos, em 48 e 24 pixels.
- [x] **Equipamento épico** · `epico` · Dentro — 36 desenhos, em 48 e 24 pixels.
- [x] **Equipamento lendário** · `lendario` · Dentro — 36 desenhos, em 48 e 24 pixels.
- [x] **Únicos e emblemas** · `unicos` · Dentro — 36 desenhos, em 48 e 24 pixels.
- [x] **Relíquias** · `reliquias` · Dentro — 15 desenhos, em 48 e 24 pixels.
- [x] **Armas** · `armas` · Dentro — 13 desenhos, em 48 e 24 pixels.
- [x] **Comidas, remédios e elixires** · `comidas` · Dentro — 25 desenhos, em 48 e 24 pixels.
- [x] **Berrantes, trombetas e baús do ateliê** · `conta` · Dentro — 12 desenhos, em 48 e 24 pixels.
- [x] **O que se acha** · `achados` · Dentro — 9 desenhos, em 48 e 24 pixels.
- [x] **Caixotes, taça e medalha** · `premios` · Dentro — 6 desenhos, em 48 e 24 pixels.
- [x] **Coisas do rancho** · `rancho` · Dentro — 24 desenhos, em 64 e 32 pixels.
- [x] **O bilhete da encomenda** · `bilhete` · Dentro — 1 desenho, em 64 e 32 pixels.
- [x] **O baú do Ladrão de Presentes** · `ladrao` · Dentro — 2 desenhos, em 64 e 32 pixels.
- [x] **O ovo** · `ovo` · Dentro — 1 desenho, em 48 e 24 pixels.

## Personagens de apoio

Controle à parte. A equipe da Feira e o treinador têm funções próprias.

- [ ] **Dona Couve** · `quitanda` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Seu Alambique** · `boticario` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Mestra Agulha** · `atelie` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Mestre Bigorna** · `ferreiro` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Professor Apito** · `treinador` · Conferir — Conferir treino, sinal e reprise.
