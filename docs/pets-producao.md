# Como receber uma família de pets

Antes da arte, leia o [guia de produção da Asset Factory](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/arte-pets.md). Ele contém a tabela por anatomia, o desenho das afinidades e o tempo das vinte ações. A [prancha da versão inicial](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/afinidades/pacote-idle.png) compara seis famílias no compositor do AIdlePets.

## Direção para a próxima sessão

Pixel art naturalista de fantasia em 16 bits. Câmera ortográfica em três quartos, luz quente do alto à esquerda, oclusão fria sob as junções. Na escala da cena, o olho e a silhueta precisam sobreviver antes das texturas. Construa planos em grupos de pixels, contorno escuro em sombra e trechos de borda colorida na luz. Use uma anatomia que explique a locomoção e a saída do poder.

No Jougofix, mantenha casco turquesa, gema e antenas. Na próxima pintura, quebre as linhas de ouro contínuas, separe as patas distantes pela sombra, arredonde os élitros com dois planos iluminados e abra espaço em torno do olho. A gema recebe o contraste máximo durante a carga. Compare ao lado do Brotinho no rancho e sem efeitos. A revisão de movimentos do PR 74 ainda usa o desenho de placas e quatro quadros por ação.

## Mínimos para uma família nova

- Planeje no mínimo sete peças móveis e três controles independentes de olhar, pálpebras e boca ou equivalente. Use 14 peças móveis e os três controles para um inseto com três pares de patas. Os recortes de origem podem ser funções, máscaras ou PNGs. Mantenha planos lógicos para anatomia distante, corpo, membros próximos e luz.
- Para cada corpo e elemento principal, monte filhote, jovem, adulto e veterano. Mostre uma forma pura e cinco afinidades secundárias por idade. Uma afinidade muda a silhueta e o material ou gesto. A tinta e os raros continuam independentes. Aplique o emblema do elemento principal ao lendário.
- Confira as 24 aparências nas 20 ações e nos dois sentidos. O padrão da fábrica usa 157 quadros por conjunto. Verifique repouso, andar, correr, ataque, crítico, poder, dano, esquiva, comer, beber, colher, dormir, piscar, vitória, derrota, guarda, observar, alegria, raiva e tristeza.
- Separe no relatório as fases com anatomia própria, as que compartilham escala e as que ainda usam o desenho antigo. Mino, Breu e Brotinho compartilham atlas. Samambaia e Luar têm kit de filhote. Leia o manifesto antes de assumir que um modelo legado segue o relógio novo.

## Integração e conferência

1. Em `cardline/petart.py`, confira o corpo, a fase e os dois elementos. Consulte `MODULAR_SPECIES` e `NURSERY`. Preserve a arte anterior quando faltar uma fase. O nome do pet não seleciona o modelo.
2. Copie só a pasta da família para `cardline/web/pets`. Confira os caminhos relativos, incluindo os emblemas, o atlas de cada ação e as variantes de `elementSources` ou camadas com `when.element2`. Teste `affinityColors` com tinta, brilho e efeitos desativados. Uma textura em falta pode impedir a pose inteira de aparecer.
3. Confira a grade de 48 px, o atlas de 384 px por célula em quatro colunas, o apoio em [192, 365] e o espelho. Em `petlayers.js`, valide a mão ou boca em `contactFrame` e a origem da magia em `releaseFrame`. Use 4 e 6 respectivamente no padrão novo. No Jougofix atual, ambos são 2. A animação não determina o dano.
4. Rode `uv run -q pytest -q tests/test_petlayers.py`. Confira o retrato e o movimento no rancho e no combate em 320, 390 e 1200 px, temas claro e escuro. Teste o toque em aparelho real quando disponível. Guarde pranchas, clipes e limites no PR. Siga a pipeline do AIdlePets para a publicação.
