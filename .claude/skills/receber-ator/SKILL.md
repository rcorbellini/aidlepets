---
name: receber-ator
description: Use ao criar, redesenhar, receber ou revisar sprites, anatomias, idades, afinidades e animações de pets do AIdlePets, inclusive monstrinhos das fases, chefes, itens e efeitos.
---

## Monstrinhos das fases

Leia [Monstrinhos: da ideia ao jogo](../../../docs/monstrinhos-producao.md). São pinturas, e a Asset Factory não entra. Confira as cinco poses, a cor em cada elemento, os jeitos da leva e a briga com `scripts/qa_briga.py`.

## Chefões, a Rainha das Doze e os baús

Leia [Chefões: da ideia ao jogo](../../../docs/chefoes-producao.md). São pinturas, e a Asset Factory não entra. Confira as cinco poses calmas e as cinco feridas (a mesma cor e as mesmas marcas em todas), a fúria, os pontos da receita, a queda, o baú fechado a 24 px e a luta com `scripts/qa_chefao.py`.

## Bichinhos

Leia [Bichinhos: da ideia ao jogo](../../../docs/pets-producao.md) e a lore da família. São 63 espécies pintadas, cada uma com um esqueleto, e a Asset Factory não entra. Compare a silhueta em preto, a 24 pixels, antes de detalhar. Confira se mexendo, com `scripts/qa_bichinho.py`: o defeito de junta não aparece parado. Rode `scripts/qa_vida.py` para os cuidados e os encontros, e `tests/test_pet_rig_art.py` para todas as ações.

Uma ação nova é uma linha no `petmoves.js` e vale para os 63. Uma espécie nova pede a pintura do adulto, o mapa das peças, as outras idades e o registro em `docs/cenas/bichinhos/pedidos.json`. Tudo o que a ficha diz (`petart.rig`) aparece em todo corpo. A espécie e a idade escolhem o desenho, nunca o nome que a pessoa deu.

O corpo não muda a regra. Qualquer regra nova passa antes por `bichinho-design`, e o agente `bichinho-arte` revisa o visual.

## Itens, comidas, baús, coisas do rancho e ovos

Leia [Itens: da ideia ao jogo](../../../docs/itens-producao.md) e a lore em `docs/bichinho-lore/itens/`. São pinturas, e a Asset Factory não entra. A raridade é a matéria da peça, a pedra é o elemento, e tudo é feito para pata. Confira os dois tamanhos em cima da carta de cada raridade, a pedra nos seis elementos e, no rancho, o que se mexe. Na tela, só em uma ou duas vezes. Item novo no jogo sem pintura quebra o `tests/test_scene_bundle.py`.
