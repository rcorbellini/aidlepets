# Como testar um lugar vivo no AIdlePets

Use o [guia de direção e separação das peças](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/docs/arte-cenarios.md) antes de gerar. Para empacotar e importar, siga [Cenários modulares](cenas-modulares.md). A Praça fornece a referência de comportamento. O [Estudo 2 das Dunas](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/art/dunas/estudo-2.png) fornece o acabamento para todos os biomas.

## Aprovar a base antes dos recortes

Abra a [revisão por lugar e as seis pranchas](revisao-cenarios/README.md). Preserve a identidade do local e todos os usos existentes. Compare com o Estudo 2 a 1×, sem interface, primeiro vazio e depois com Mino, Jougofix, Dante e Leiteiro. Confira filhote, jovem, adulto e veterano. Olhos, patas e sombras precisam ser fáceis de localizar. Se a textura do chão chamar a atenção primeiro, agrupe tons. Se a folha virar um bloco quadrado, recupere a silhueta em 376 × 600. Evite textura minúscula ou ampliar uma pintura de 188 × 300.

Mostre a proposta e aguarde a aprovação da base. Depois separe os volumes e compare o repouso com o aprovado. Converta cada apoio da grade de arte para a lógica dividindo os eixos por dois. Nos cenários antigos, use a transformação própria de cada pintura até a troca. Faça a prova funcional abaixo antes de publicar.

## Ensaio de referência na Praça

Abra [petsquare.js](../cardline/web/petsquare.js) e acompanhe a composição em [app.js](../cardline/web/app.js). A pintura mede 1024 × 1536. A janela usa os 960 pixels centrais, com corte de 32 por lado. Converta posições com a mesma transformação do desenho. A altura de jogo é 300. Copiar coordenadas diretamente para um lugar de outra resolução desloca o contato.

| Ensaio | Onde olhar | O que precisa acontecer |
| --- | --- | --- |
| Cruzar a fonte | `layout`, `covers`, fila `things` | Ordene pelo y do apoio. Atrás, se a peça cobrir mais de 12% de um ator elegível, a opacidade da peça vai a 45%. À frente o ator fica inteiro. Uma fresta transparente respeita a máscara. |
| Beber | `targets`, `stream`, `drops` | A bacia oferece o contato fixo (356, 445) na pintura. O focinho chega pela direita. Coluna e pedra ficam firmes enquanto jatos e gotas se movem. |
| Pegar uma laranja | `fruitX`, `fruitVisible`, `tug`, `petHeldFruit` | Siga o ramo com vento até a transferência. Congele antes, durante e depois. Conte uma fruta entre galho, deslocamento e mão. Confira a interrupção e a volta prevista. |
| Observar uma borboleta | `insectAt`, `targets`, `touch`, `release` | Olhar e desenho usam a mesma posição. Observe o segundo pouso e a retomada depois da ação. |
| Esperar sob a copa | `shade`, `partShift`, `leafAt`, `air`, `lights` | A raiz fica presa. Entre os gomos aparece sombra interna. Folhas atravessam o ar e a iluminação muda à noite. Confira também com o movimento desligado. |

Esses valores de transparência pertencem ao compositor atual. Uma máscara visual, uma área que impede caminhar e um ponto alcançável têm funções diferentes. Teste os três separadamente.

## Levar a prova a outro lugar

A Praça usa `petSquare`. Os pacotes comuns usam [petscenery.js](../cardline/web/petscenery.js). Confira quais alvos o código já consome. Uma imagem de fruta ou uma entrada no manifesto, sozinha, não aciona o pet. Liste no PR cada verbo, o alvo, o evento real, a resposta e o cancelamento. Marque o que ainda depende de integração. Preserve as rotas da defesa mesmo quando o passeio evita a margem.

No Bosque, verifique a copa, o arbusto após forragear e o acesso à água. Na Praia, siga as duas aproximações à espuma e atravesse sob a palmeira. Compare o centro durante a sobrevivência. Rode `uv run -q pytest -q tests/test_scene_bundle.py` e o roteiro de `scripts/qa_scene.py` em [Cenários modulares](cenas-modulares.md). Anexe terreno, peças, máscara, vídeo do ciclo e sequência de contato. O roteiro automático precisa da revisão manual das ações acima, inclusive troca de lugar durante carga, chuva, noite, movimento reduzido e falha do atlas.
