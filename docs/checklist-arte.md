# Checklist de arte do AIdlePets

**Dentro** indica que há prova do mínimo. **Fora** indica uma lacuna conhecida. **Conferir** reserva o item sem prova suficiente ou sem régua própria. Só marque a caixa depois da revisão. A caixa mede a régua mínima, não a aprovação final de estilo.

Em cenários, “Dentro” mede interação e profundidade. O acabamento segue o tom de Eastward e tem avaliação própria na [revisão dos cenários](revisao-cenarios/README.md): o Bosque foi o piloto, e o dono juntou os 17 em 25/12/2026. Para cada rodada registre o material, a lacuna, a prova e a revisão. Atualize a avaliação em `scripts/arte_checklist.py` e rode `uv run python scripts/arte_checklist.py`. O teste confere a lista contra os catálogos.

| Grupo | Dentro | Fora | Conferir | Total |
| --- | ---: | ---: | ---: | ---: |
| Cenários | 16 | 1 | 0 | 17 |
| Pets | 1 | 62 | 1 | 64 |
| Monstrinhos | 74 | 0 | 0 | 74 |
| Chefões | 0 | 0 | 13 | 13 |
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

[Régua](pets-producao.md) · anatomia separada, quatro idades próprias, seis aparências por idade onde aplicáveis, vinte ações e prova nos dois sentidos. Manifestos medem arquivos, não anatomias. A versão antiga de Dante não é uma segunda espécie.

- [ ] **Bolota de Brasa** · `bolota.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bolota de Maré (bibi)** · `bolota.mare` · Fora — 3 manifestos, mínimo de 18 ações e 141 quadros. Completar ações e conferir idades e afinidades.
- [ ] **Bolota de Folha (brotinho)** · `bolota.folha` · Fora — 3 manifestos, mínimo de 20 ações e 157 quadros. Seis aparências. Desenhar idades próprias em vez de repetir a escala.
- [ ] **Bolota de Raio (taku)** · `bolota.raio` · Fora — 3 manifestos, mínimo de 18 ações e 143 quadros. Completar ações e conferir idades e afinidades.
- [ ] **Bolota de Sombra** · `bolota.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bolota de Rocha (mino)** · `bolota.rocha` · Fora — 3 manifestos, mínimo de 20 ações e 157 quadros. Seis aparências. Desenhar idades próprias em vez de repetir a escala.
- [ ] **Bolota de Sem elemento** · `bolota.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bípede de Brasa (dante-veterano)** · `bipede.brasa` · Fora — 3 manifestos, mínimo de 20 ações e 101 quadros. Completar poses e conferir as 24 aparências.
- [ ] **Bípede de Maré** · `bipede.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bípede de Folha** · `bipede.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bípede de Raio** · `bipede.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bípede de Sombra** · `bipede.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Bípede de Rocha (dragao-rocha)** · `bipede.rocha` · Fora — 3 manifestos, mínimo de 18 ações e 141 quadros. Completar ações e conferir idades e afinidades.
- [ ] **Bípede de Sem elemento** · `bipede.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Brasa** · `quadrupede.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Maré** · `quadrupede.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Folha (samambaia)** · `quadrupede.folha` · Fora — 1 manifestos, mínimo de 20 ações e 157 quadros. Só filhote. Produzir jovem, adulto e veterano.
- [ ] **Quadrúpede de Raio** · `quadrupede.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Sombra** · `quadrupede.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Rocha** · `quadrupede.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Quadrúpede de Sem elemento** · `quadrupede.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Brasa** · `ave.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Maré** · `ave.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Folha** · `ave.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Raio** · `ave.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Sombra** · `ave.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Rocha** · `ave.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Ave de Sem elemento** · `ave.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Brasa** · `serpente.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Maré** · `serpente.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Folha** · `serpente.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Raio** · `serpente.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Sombra (silvao)** · `serpente.sombra` · Fora — 3 manifestos, mínimo de 18 ações e 141 quadros. Completar ações e conferir idades e afinidades.
- [ ] **Serpente de Rocha** · `serpente.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Serpente de Sem elemento** · `serpente.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Brasa** · `fantasma.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Maré** · `fantasma.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Folha** · `fantasma.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Raio** · `fantasma.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Sombra (luar)** · `fantasma.sombra` · Fora — 1 manifestos, mínimo de 20 ações e 157 quadros. Só filhote. Produzir jovem, adulto e veterano.
- [ ] **Fantasma de Rocha** · `fantasma.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Fantasma de Sem elemento** · `fantasma.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Inseto de Brasa** · `inseto.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Inseto de Maré** · `inseto.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [x] **Inseto de Folha (jougofix)** · `inseto.folha` · Dentro — 4 manifestos, mínimo de 20 ações e 157 quadros. [O viajante](pets-producao.md#jougofix), seis aparências por idade e apoios nos dois sentidos.
- [ ] **Inseto de Raio** · `inseto.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Inseto de Sombra** · `inseto.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Inseto de Rocha** · `inseto.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Inseto de Sem elemento** · `inseto.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Golem de Brasa (leiteiro)** · `golem.brasa` · Fora — 3 manifestos, mínimo de 18 ações e 141 quadros. Completar ações e conferir idades e afinidades.
- [ ] **Golem de Maré** · `golem.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Golem de Folha** · `golem.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Golem de Raio** · `golem.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Golem de Sombra (breu)** · `golem.sombra` · Fora — 3 manifestos, mínimo de 20 ações e 157 quadros. Seis aparências. Desenhar idades próprias em vez de repetir a escala.
- [ ] **Golem de Rocha** · `golem.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Golem de Sem elemento** · `golem.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Brasa** · `anfibio.brasa` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Maré** · `anfibio.mare` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Folha** · `anfibio.folha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Raio** · `anfibio.raio` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Sombra** · `anfibio.sombra` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Rocha** · `anfibio.rocha` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Anfíbio de Sem elemento** · `anfibio.neutro` · Fora — Arte procedural. Definir silhueta e separar as quatro idades.
- [ ] **Rabo de Cuia** · `rabo_de_cuia` · Conferir — Forma especial fora das 63. Conferir anatomia, afinidades e ações nativas.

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

- [ ] **Praça · Gosmatriz** · `reigosma` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Vulcão · Dragão de Brasa** · `dragao` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Praia · Kraken** · `kraken` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Bosque · Ent Ancião** · `ent` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Pico · Ave-trovão Gigante** · `avetrovao` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Gruta · Sombra Faminta** · `sombra` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Pedreira · Golem Colossal** · `golem` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Pântano · Sapo-rei** · `saporei` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Geleira · Mamute de gelo** · `mamute` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Dunas · Escorpião-rei** · `escorpiao` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Cidadela do céu · Grifo da tempestade** · `grifo` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Abismo · Devorador do abismo** · `devoradorrei` · Conferir — Auditar corpo, fases, aviso, golpe e impacto.
- [ ] **Rainha das Doze** · `rainha` · Conferir — Revisar a entrada, as fases e a queda.

## Personagens de apoio

Controle à parte. A equipe da Feira e o treinador têm funções próprias.

- [ ] **Dona Couve** · `quitanda` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Seu Alambique** · `boticario` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Mestra Agulha** · `atelie` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Mestre Bigorna** · `ferreiro` · Conferir — Conferir gesto, atendimento e oclusão do balcão.
- [ ] **Professor Apito** · `treinador` · Conferir — Conferir treino, sinal e reprise.
