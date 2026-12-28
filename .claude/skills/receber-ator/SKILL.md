---
name: receber-ator
description: Use ao criar, redesenhar, receber ou revisar sprites, anatomias, idades, afinidades e animações de pets do AIdlePets, inclusive monstrinhos das fases, chefes e efeitos.
---

## Monstrinhos das fases

Leia [Monstrinhos: da ideia ao jogo](../../../docs/monstrinhos-producao.md). São pinturas, e a Asset Factory não entra. Confira as cinco poses, a cor em cada elemento, os jeitos da leva e a briga com `scripts/qa_briga.py`.

## Chefões, a Rainha das Doze e os baús

Leia [Chefões: da ideia ao jogo](../../../docs/chefoes-producao.md). São pinturas, e a Asset Factory não entra. Confira as cinco poses calmas e as cinco feridas (a mesma cor e as mesmas marcas em todas), a fúria, os pontos da receita, a queda, o baú fechado a 24 px e a luta com `scripts/qa_chefao.py`. O resto desta skill é dos pets.

## Pets do AIdlePets

Leia [o guia local de produção](../../../docs/pets-producao.md) e a tabela da fábrica indicada ali. Compare a silhueta em 24 e 48 px antes de detalhar. Planeje as peças por anatomia. Para uma família completa, confira quatro idades, seis aparências por idade e vinte ações. Registre precisamente qualquer fase provisória. Confira a variação de silhueta, o emblema e as âncoras pelo compositor real. Troque o modelo pela espécie e fase, nunca pelo nome do jogador.

## Atores modulares

Rode node scripts/qa_actor.mjs ../asset-factory/runs/ID. Abra sheet.png e preview.gif. Compare ao desenho aprovado e confira transparência, junções e pés nas duas direções. Use o guia de ator-modular na fábrica para corrigir a receita.

Mapeie as poses reais antes da troca. Consulte petart.POSES para cuidados e defesa (hurt corresponde a hit). Acrescente clipes específicos de sono, comida, guarda e fases quando se aplicarem. Mantenha o desenho anterior para poses ausentes. Nunca publique o caranguejo de teste como espécie do jogo.

Use sampleActor de scripts/actor.mjs para conferir a posição e o tempo por plano. Desenhe sem interpolação, com os pés na posição da simulação. Para uma magia, use launch no release, faça o projétil seguir o alvo até o impacto confirmado e separe os planos far, floor, ground e air. Com movimento reduzido, mantenha os avisos de área legíveis. O código de QA não é carregado pela página. Ao integrar um ator real, adapte a chamada no desenhista dele e confira no navegador em 320, 390 e 1200 px, dia e noite. O agente bichinho-arte revisa o visual. Qualquer regra nova passa antes por bichinho-design.

Para produzir um modelo compatível com petLayers, passe uma pasta nova como segundo argumento de qa_actor.mjs. O adaptador mantém as peças individuais e traduz a posição de cada uma para uma âncora por quadro. Ele expande ticks em quadros de 125 ms. O quadro release vira releaseFrame, usado para disparo. O impacto é um sinal separado. Antes de cadastrar o modelo, com o servidor de QA no ar, rode `uv run --with playwright python scripts/qa_actor.py PASTA_DO_QA ../asset-factory/runs/ID`. O navegador recebe o modelo temporário por interceptação local e confere os pontos de saída. O ensaio cobre o compositor dos bichinhos.
