# Como receber uma família de pets

Antes da arte, leia o [guia de produção da Asset Factory](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/arte-pets.md). Ele contém a tabela por anatomia, o desenho das afinidades e o tempo das vinte ações. A [prancha da versão inicial](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/afinidades/pacote-idle.png) compara seis famílias no compositor do AIdlePets.

## Direção para a próxima sessão

Pixel art naturalista de fantasia em 16 bits. Câmera ortográfica em três quartos, luz quente do alto à esquerda, oclusão fria sob as junções. Na escala da cena, o olho e a silhueta precisam sobreviver antes das texturas. Construa planos em grupos de pixels, contorno escuro em sombra e trechos de borda colorida na luz. Use uma anatomia que explique a locomoção e a saída do poder.

## Jougofix

O [adulto de Folha](cenas/jougofix/adulto.png) é o estudo do viajante aprovado em 26/12/2026. A pintura nasceu no FLUX.2 Klein 4B local (Apache 2.0) com a referência do Bosque do jogo. Os olhos, os brotos das antenas e as patas tiveram acabamento à mão na grade. Preserve os pixels do primeiro quadro. O lenço de cobre cobre a boca. A expressão vem dos olhos âmbar, das pálpebras e da inclinação da cabeça.

Rode `uv run python -m scripts.bichinho_jougofix` na raiz. O gerador [recorta e articula](../scripts/bichinho_jougofix_pixel.py) cauda, três juntas e três pés visíveis, dois braços, duas antenas, elmo e rosto, gema, folhas e corpo. A pata do meio se alterna com as outras duas. Os pés ficam no chão enquanto a junta absorve o peso. A cabeça, a gema, as folhas e as antenas mudam de proporção com a idade. O veterano ganha mechas claras. O leque da afinidade fica atrás da gema e não muda a saída do poder. A tinta atua nas placas turquesa e o lendário guarda o emblema de Folha.

Cada uma das quatro pastas tem 20 ações de 157 quadros no total, nas seis aparências. A origem é [192, 365]. Um pixel do desenho ocupa 3 × 3 pixels na célula de 384. A cena em dobro mostra o adulto com 52 px de largura. A opção `smoothReduction` protege a leitura das antenas e das patas. Compare a [prancha das 24 aparências](cenas/jougofix/familia.png) e [os movimentos](cenas/jougofix/acoes.gif) com a pintura. O relógio usa os dois sentidos de repouso e o sono, como as outras espécies.

## Mínimos para uma família nova

- Planeje no mínimo sete peças móveis e três controles independentes de olhar, pálpebras e boca ou equivalente. Use 14 peças móveis e os três controles para um inseto com três pares de patas. Os recortes de origem podem ser funções, máscaras ou PNGs. Mantenha planos lógicos para anatomia distante, corpo, membros próximos e luz.
- Para cada corpo e elemento principal, monte filhote, jovem, adulto e veterano. Mostre uma forma pura e cinco afinidades secundárias por idade. Uma afinidade muda a silhueta e o material ou gesto. A tinta e os raros continuam independentes. Aplique o emblema do elemento principal ao lendário.
- Confira as 24 aparências nas 20 ações e nos dois sentidos. O padrão da fábrica usa 157 quadros por conjunto. Verifique repouso, andar, correr, ataque, crítico, poder, dano, esquiva, comer, beber, colher, dormir, piscar, vitória, derrota, guarda, observar, alegria, raiva e tristeza.
- Separe no relatório as fases com anatomia própria, as que compartilham escala e as que ainda usam o desenho antigo. Mino, Breu e Brotinho compartilham atlas. Samambaia e Luar têm kit de filhote. Leia o manifesto antes de assumir que um modelo legado segue o relógio novo.

## Integração e conferência

1. Em `cardline/petart.py`, confira o corpo, a fase e os dois elementos. Consulte `MODULAR_SPECIES` e `NURSERY`. Preserve a arte anterior quando faltar uma fase. O nome do pet não seleciona o modelo.
2. Copie só a pasta da família para `cardline/web/pets`. Confira os caminhos relativos, incluindo os emblemas, o atlas de cada ação e as variantes de `elementSources` ou camadas com `when.element2`. Teste `affinityColors` com tinta, brilho e efeitos desativados. Uma textura em falta pode impedir a pose inteira de aparecer.
3. Confira a grade de 48 px, o atlas de 384 px por célula em quatro colunas, o apoio em [192, 365] e o espelho. Em `petlayers.js`, valide a mão ou boca em `contactFrame` e a origem da magia em `releaseFrame`. Use 4 e 6 respectivamente no padrão novo. O Jougofix usa a pata distante na colheita, o punho próximo no ataque e no crítico e a gema no poder. A animação não determina o dano.
4. Rode `uv run -q pytest -q tests/test_petlayers.py`. Confira o retrato e o movimento no rancho e no combate em 320, 390 e 1200 px, temas claro e escuro. Teste o toque em aparelho real quando disponível. Guarde pranchas, clipes e limites no PR. Siga a pipeline do AIdlePets para a publicação.
