# Como receber um monstrinho da defesa

Leia o [guia artístico e a ficha do piloto](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/arte-monstrinhos.md). A direção de dezembro de 2026 ainda é uma proposta. Os estudos da Praça continuam sendo referências de identidade. O primeiro padrão aprovado da nova família precisa de uma prancha no tamanho de jogo e de uma leva em movimento.

## Siga uma espécie de ponta a ponta

1. Em [petdefense.py](../cardline/petdefense.py), procure o par lugar e tipo em `SPECIES`. Passe por `species(place, kind)`. Para o Caranguejo, `praia.besouro` seleciona o desenho e `besouro` preserva a regra. Compare com o Besouro da Praça e a Joaninha do Bosque. Trocar a chave genérica afeta os três. Confira o nome no catálogo e os dados de `tracks`.
2. Em [app.js](../cardline/web/app.js), siga `petMonster`, `petMonHD`, `PET_MON`, `petSkin` e `petMonsterWhite`. O enquadramento lógico é 28 × 28 com pé em (14, 26). Converta a escala da arte uma vez, conserve o apoio e confira a sombra. O caminho simples reduz o quadro a dois estados. Para uma marcha mais longa, preserve o índice antes dessa redução, inclusive no clarão de dano. Evite aplicar o adereço antigo duas vezes.
3. Confira a chave do cache com espécie, elemento, modificador, quadro e densidade. Se dois clipes tiverem um quadro zero diferente, inclua também a ação. Desenhe gigante a 1,3× com o mesmo apoio. Prenda a placa do blindado e as chamas do furioso à altura do corpo em cada pose. Reproduza somente as combinações que a defesa envia. Mantenha o desenho anterior durante carga ou falha.
4. Rode `node scripts/qa_actor.mjs PASTA_DO_LOTE` e examine a prancha e a animação. O ensaio testa o formato modular. A página tem desenhista próprio. Ligue as ações aos eventos existentes, com avanço e queda no relógio da defesa. Preserve as barras e o alvo em ambas as direções. O caranguejo de demonstração da fábrica serve apenas ao teste do formato.

## Evidência para o PR

Registre a espécie, referência, revisão da receita, partes e clipes usados, clipes sem evento e substituições provisórias. Mostre a mesma pose recortada, na areia, na espuma e atrás de uma peça. Compare uma leva com vários indivíduos sobrepostos, um golpe interrompendo a marcha e a retirada do derrotado. Cheque se a silhueta branca acompanha a pose. Teste movimento reduzido, temas claro e escuro e larguras de 320, 390 e 1200 px. Compare o tempo de quadro e o número de texturas antes e depois da mesma leva.

Rode `uv run -q pytest -q tests/test_petdefense_specials.py` para conferir a defesa e faça a conferência visual em separado. Registre a referência aprovada em `docs/bichinho-lore/monstrinhos/` com a decisão, data e limites. Uma mudança em dano, defesa ou recompensa exige revisão de design.
