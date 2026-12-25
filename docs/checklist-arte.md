# Checklist de arte do AIdlePets

**Dentro** indica que há prova do mínimo. **Fora** indica uma lacuna conhecida. **Conferir** reserva o item sem prova suficiente ou sem régua própria. Só marque a caixa depois da revisão. A caixa mede a régua mínima, não a aprovação final de estilo.

Em cenários, “Dentro” mede interação e profundidade. O acabamento segue o tom de Eastward e tem avaliação própria na [revisão dos cenários](revisao-cenarios/README.md): o Bosque está aprovado, e os outros 16 esperam o aval do dono. Para cada rodada registre o material, a lacuna, a prova e a revisão. Atualize a avaliação em `scripts/arte_checklist.py` e rode `uv run python scripts/arte_checklist.py`. O teste confere a lista contra os catálogos.

| Grupo | Dentro | Fora | Conferir | Total |
| --- | ---: | ---: | ---: | ---: |
| Cenários | 16 | 1 | 0 | 17 |
| Pets | 0 | 63 | 1 | 64 |
| Monstrinhos | 0 | 73 | 0 | 73 |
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
- [ ] **Inseto de Folha (jougofix)** · `inseto.folha` · Fora — 4 manifestos, mínimo de 20 ações e 80 quadros. Rever contornos e gema, separar anatomia e alongar clipes.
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

[Régua](monstrinhos-producao.md) · falta validar um kit de seis clipes, 25 poses e uma leva nos dois sentidos para cada espécie abaixo. O Forte reutiliza a base. As crias entram separadamente.

- [ ] **Praça · Gosma** · `gosma` · Fora — Preservar o estudo da Praça e comprimir e saltar.
- [ ] **Praça · Morcego** · `morcego` · Fora — Preservar o estudo da Praça e alternar asas e planeio.
- [ ] **Praça · Besouro** · `besouro` · Fora — Preservar o estudo da Praça e mostrar o peso da defesa.
- [ ] **Praça · Assombração** · `fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Praça · Cogumelo** · `cogumelo` · Fora — separar o corpo das crias.
- [ ] **Praça · Lesma de cristal** · `lesma` · Fora — alongar e recuperar.
- [ ] **Praça · Curandeira** · `curandeira` · Fora — separar emissão e cura.
- [ ] **Praça · Tatu-escudo** · `tatu` · Fora — separar proteção e carapaça.
- [ ] **Praça · Cogumelinho** · `cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Vulcão · Magmazinho** · `vulcao.gosma` · Fora — comprimir e saltar.
- [ ] **Vulcão · Morcego-de-cinza** · `vulcao.morcego` · Fora — alternar asas e planeio.
- [ ] **Vulcão · Besouro-de-obsidiana** · `vulcao.besouro` · Fora — mostrar o peso da defesa.
- [ ] **Vulcão · Fumarola** · `vulcao.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Vulcão · Cogumelo-de-cinza** · `vulcao.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Vulcão · Lesma-de-magma** · `vulcao.lesma` · Fora — alongar e recuperar.
- [ ] **Vulcão · Salamandra** · `vulcao.curandeira` · Fora — separar emissão e cura.
- [ ] **Vulcão · Tatu-de-basalto** · `vulcao.tatu` · Fora — separar proteção e carapaça.
- [ ] **Vulcão · Cinzinha** · `vulcao.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Praia · Água-viva** · `praia.gosma` · Fora — comprimir e saltar.
- [ ] **Praia · Gaivota-brava** · `praia.morcego` · Fora — alternar asas e planeio.
- [ ] **Praia · Caranguejo** · `praia.besouro` · Fora — [Piloto](monstrinhos-producao.md). Comparar duas silhuetas e montar o kit de pinças.
- [ ] **Praia · Espuma** · `praia.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Praia · Anêmona** · `praia.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Praia · Caramujo-do-mar** · `praia.lesma` · Fora — alongar e recuperar.
- [ ] **Praia · Sereinha** · `praia.curandeira` · Fora — separar emissão e cura.
- [ ] **Praia · Tartaruga** · `praia.tatu` · Fora — separar proteção e carapaça.
- [ ] **Praia · Anemoninha** · `praia.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Bosque · Musguinho** · `bosque.gosma` · Fora — comprimir e saltar.
- [ ] **Bosque · Mariposa** · `bosque.morcego` · Fora — alternar asas e planeio.
- [ ] **Bosque · Joaninha** · `bosque.besouro` · Fora — mostrar o peso da defesa.
- [ ] **Bosque · Vagalume** · `bosque.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Bosque · Cogumelo-pintado** · `bosque.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Bosque · Lesma-de-folha** · `bosque.lesma` · Fora — alongar e recuperar.
- [ ] **Bosque · Dríade** · `bosque.curandeira` · Fora — separar emissão e cura.
- [ ] **Bosque · Ouriço** · `bosque.tatu` · Fora — separar proteção e carapaça.
- [ ] **Bosque · Pintadinho** · `bosque.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Pico · Floco** · `pico.gosma` · Fora — comprimir e saltar.
- [ ] **Pico · Coruja-das-neves** · `pico.morcego` · Fora — alternar asas e planeio.
- [ ] **Pico · Besouro-de-gelo** · `pico.besouro` · Fora — mostrar o peso da defesa.
- [ ] **Pico · Nevasca** · `pico.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Pico · Cogumelo-de-gelo** · `pico.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Pico · Lesma-de-geada** · `pico.lesma` · Fora — alongar e recuperar.
- [ ] **Pico · Fada-do-gelo** · `pico.curandeira` · Fora — separar emissão e cura.
- [ ] **Pico · Iéti-mirim** · `pico.tatu` · Fora — separar proteção e carapaça.
- [ ] **Pico · Geadinha** · `pico.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Gruta · Gosma-de-cristal** · `gruta.gosma` · Fora — comprimir e saltar.
- [ ] **Gruta · Morcego-cego** · `gruta.morcego` · Fora — alternar asas e planeio.
- [ ] **Gruta · Besouro-ametista** · `gruta.besouro` · Fora — mostrar o peso da defesa.
- [ ] **Gruta · Eco** · `gruta.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Gruta · Cogumelo-brilhante** · `gruta.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Gruta · Lesma-de-cristal** · `gruta.lesma` · Fora — alongar e recuperar.
- [ ] **Gruta · Fada-luz** · `gruta.curandeira` · Fora — separar emissão e cura.
- [ ] **Gruta · Tatu-de-quartzo** · `gruta.tatu` · Fora — separar proteção e carapaça.
- [ ] **Gruta · Brilhinho** · `gruta.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Pedreira · Gosma-de-barro** · `pedreira.gosma` · Fora — comprimir e saltar.
- [ ] **Pedreira · Morcego-mineiro** · `pedreira.morcego` · Fora — alternar asas e planeio.
- [ ] **Pedreira · Besouro-escavador** · `pedreira.besouro` · Fora — mostrar o peso da defesa.
- [ ] **Pedreira · Poeirinha** · `pedreira.fantasma` · Fora — distinguir esquiva de dano.
- [ ] **Pedreira · Cogumelo-de-pedra** · `pedreira.cogumelo` · Fora — separar o corpo das crias.
- [ ] **Pedreira · Lesma-de-areia** · `pedreira.lesma` · Fora — alongar e recuperar.
- [ ] **Pedreira · Toupeira-curandeira** · `pedreira.curandeira` · Fora — separar emissão e cura.
- [ ] **Pedreira · Tatu-mineiro** · `pedreira.tatu` · Fora — separar proteção e carapaça.
- [ ] **Pedreira · Pedrinha** · `pedreira.cogumelinho` · Fora — mostrar a divisão e a primeira passada.
- [ ] **Pântano · Sapo-saltador** · `sapo` · Fora — mostrar Pula de um lado para o outro: desvia de um golpe em quatro.
- [ ] **Pântano · Vagalume** · `vagalume` · Fora — mostrar Voa (a lentidão não pega) e a luz dele cura de leve quem está perto.
- [ ] **Geleira · Pinguim** · `pinguim` · Fora — mostrar Desliza de barriga, rápido, e a pele grossa segura parte do golpe.
- [ ] **Geleira · Iéti** · `yeti` · Fora — mostrar Grande e lento, fecha as feridas com o tempo (menos queimando).
- [ ] **Dunas · Escaravelho** · `escaravelho` · Fora — mostrar A casca segura mais da metade do golpe e protege um pouco os vizinhos.
- [ ] **Dunas · Múmia** · `mumia` · Fora — mostrar Fecha as feridas (menos queimando) e, quando cai, as faixas viram dois pequenos.
- [ ] **Cidadela do céu · Harpia** · `harpia` · Fora — mostrar A mais rápida de todas: voa e às vezes desvia.
- [ ] **Cidadela do céu · Nuvenzinha** · `nuvenzinha` · Fora — mostrar Voa e chove cura em quem passa perto dela.
- [ ] **Abismo · Sombra-viva** · `sombraviva` · Fora — mostrar Some e aparece: desvia de um golpe em três; o poder não erra.
- [ ] **Abismo · Devorador** · `devorador` · Fora — mostrar Enorme, de casca dura, e fecha as feridas com o tempo.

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
