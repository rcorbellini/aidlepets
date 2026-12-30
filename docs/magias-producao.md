# Magias: da ideia ao jogo

O caminho para fazer ou refazer um poder, um combo, um golpe, uma habilidade, a arma em uso, a sonda ou um ícone. A regra visual está na
[bíblia](bichinho-arte.md#as-magias-pintadas-29122026). Quem é cada coisa está na [lore](bichinho-lore/magias/poderes.md). As pinturas saem da
[fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) (`~/asset-factory`). Os scripts estão em `oficina/magia`.

O desenho nunca mexe na regra. O dano, a hora, o alcance e o nome são do servidor.

## O que existe

| O quê | A regra | A pintura |
|---|---|---|
| Os sete poderes, cada um com a matéria do segundo elemento (37 no total) | `petpower.POWERS` | `poder-<elemento>` |
| Os 22 combos | `petpower._PAIRS` | `combo-<a>-<b>` |
| O golpe de todo dia e o acerto | o elemento de quem bate | `golpes` |
| As doze habilidades | `petskills.SKILLS` | `habilidades` |
| As treze armas em uso | `petarms.ARMS` | `armas` |
| O que voa: a brasa, a gota, a folha, a faísca, o fiapo, a pedra, a fumaça, a poeira | | `miudezas` |
| O que fica em quem levou: o fogo, a ferida, o atordoado, o corta-cura | a lista `fx` da reprise (`marks`, para o chefão da luta solta) | os sinais, em `habilidades`, e as miudezas |
| Os 96 ícones | `pettalents`, `petskills`, `petpower` | `icones`, e `glifos` para subir na cena |
| A sonda do alcance | `petfighter.areas` | não tem: é desenhada na hora |

As folhas ficam em `docs/cenas/magias/`. A [receita](cenas/magias/receita.json) diz onde está cada quadro, e [pedidos.json](cenas/magias/pedidos.json), o
pedido e a semente de cada pintura.

| O quê | Onde |
|---|---|
| O montador | `uv run python scripts/pacotes_pintados.py magias` |
| O que a página lê | `cardline/web/petpacks.js` e `cardline/web/scenes/magias/`, os dois gerados |
| O desenho de tudo | [petmagic.js](../cardline/web/petmagic.js) (`petMagic`) |
| Quem chama | o `app.js` (`petPowerFx`, `petComboFx`, `PET_SHOT_FX`, `PET_HIT_FX`, `petAbilityLayer`, `petReach`) |

## A forma e a matéria

O dono (28/12/2026): "as skill do elemento primário ditam a forma mas a secundária ainda deveria mudar visualmente em algo, exemplo fogo + pedra diferente
de fogo + agua".

- **O primeiro elemento é a forma.** É o que se lê em preto: a coluna, a onda, os cipós, o raio, o olho, as lajes, a estrela.
- **O segundo é a matéria.** É do que ela é feita: lava, vapor, chama roxa.
- **Dois terços e um terço.** A cor de quem manda ocupa dois terços do desenho.
- **O par aparece em tudo:** no poder, no rastro e nas lascas do golpe, na carga, no resto que fica no chão e no canto do ícone.
- **O tempero do arcano é outra coisa.** É efeito de verdade, e continua na beira do estouro, na medida do que entrou.

## As camadas de um poder

O poder dura 1,3 s. Uma pintura parada não é magia. O que dá vida é o que anda em volta dela:

| Tempo | A pintura | Em volta |
|---|---|---|
| 0,35 s antes | | a carga: a matéria corre em espiral para ele, e o chão acende |
| até 10% | nasce | o clarão, um quadro só |
| até 56% | cheia, e balança | a luz atrás, as miudezas do primeiro e as do segundo |
| até 80% | quebra | os pedaços voam |
| até o fim | o resto no chão | a fumaça, e a luz apaga |

- **A luz e a sombra ficam atrás, e o que voa fica na frente** (`layers`). Luz por cima da pintura a deixa lavada.
- **A pintura balança por linhas** (`WAYS`, `stamp`): a coluna ondula, o cipó cede, a laje treme. O pixel continua inteiro.
- **As miudezas são pintadas em quatro tons** e tomam a cor da matéria na hora (`bit`). Uma gota serve para a água, o veneno e a lama.
- **O caminho é conta, e não sorteio** (`petParts`). A reprise dá sempre o mesmo desenho.
- **O branco é do impacto.** Um quadro. Depois, a cor.

## Os tamanhos

Três folhas por poder e por combo: a cheia, a `-m` (80%) e a `-p` (62 a 65%). `petMagic.sized` escolhe a mais perto. Nenhuma se estica. Na cena, dois pixels da
pintura fazem uma unidade. O golpe comum nunca chega perto do tamanho do poder, e só o combo passa dele.

As folhas chegam na primeira vez que alguém solta aquilo. `petMagic.warm` as pede antes, quando a luta abre.

## A sonda

A linha no chão com o alcance do bichinho de quem está vendo. A [lore](bichinho-lore/magias/alcance.md) diz o jeito dela.

- **O tamanho vem do servidor**, em `areas`: por encaixe da barra (`poder`, `habilidade` e `arma`), o alcance em volta dele e o raio do estouro em volta do
  alvo. Nunca um número da página. A API mostra o mesmo a quem joga por programa.
- **Na defesa, o campo é dobrado pelas rotas da pintura.** `petMagic.outline` recebe o fim do alcance em cada direção e devolve a volta. Um círculo solto
  mentiria nas curvas.
- **O contorno passa sempre por fora de quem ele está mordendo** (`petMobs.room`), porque a briga é desenhada ao lado dele.
- **Na Arena ela encolhe com a areia** (`petarena.sand_zoom`) e é cortada na beira.
- Habilidade nova com alcance ou área: some em `petfighter.areas`. O `tests/test_pet_alcance.py` compara a linha com quem levou de verdade.

## O que fica em quem levou

A reprise manda uma lista: `[de, até, qual]`, e na Arena e na luta solta também `em quem`. `petMagic.wear` lê a lista e desenha cada marca aberta uma vez só.

- **Miúdo e no lugar dele.** A marca fica no pé, escorre pelo corpo ou vai em cima da cabeça. Cada uma tem o seu canto, para caber com as outras.
- **A que soma mostra quantas são.** A ferida das Pinças (`cut`) chega várias vezes ao mesmo tempo: `wear` conta e desenha uma gota por ferida, até seis. A da Sangria
  (`bleed`) também chega repetida, mas é a mesma ferida renovada, e por isso é sempre uma. A regra diz qual das duas manda.
- **O Sinete do Colosso** (`sinete`) deixa até três losangos turquesa ao lado do corpo. A marca da cria da Gosmatriz usa o mesmo número da cria
  na lista de alvos, `10 + j`. Quando o golpe gasta os selos, o tempo deles termina junto na reprise.
- **No chefão, a conta das feridas sobe.** O pé dele fica coberto por quem luta colado. Acima de 44 unidades de altura, a fila vai para baixo da barra de vida.
- **O sinal que contradiz outro parte dele.** O corta-cura (`scar`) é a cruz verde da cura, partida por um rasgo roxo.
- **Marca que a página não conhece é ignorada.** O servidor pode mandar uma nova antes do desenho.

## Os ícones

- Um ladrilho por talento, escolha, habilidade e poder, nas medidas 48, 38 e 24. `petMagic.icon(chave, medida)`. Nenhuma outra medida.
- Uma ideia só, num objeto. O fundo tem a cor do galho.
- Na cena, `petMagic.glyph` põe o mesmo desenho sem o ladrilho e com contorno.
- Na barra, o estado muda o ladrilho: em cor com o aro âmbar, pronta; escuro com o relógio, recarregando; sem cor com o lilás subindo, sem garra.
- Os sinais de uma cor (`PET_SKILL_ICONS`) ficaram só ao lado de texto: são letra, e não coisa.

## Passo a passo

1. **A identidade antes do desenho.** Escreva na lore a forma em preto e o que ela conta da regra.
2. **Pinte os quatro quadros lado a lado**, numa imagem só, no fundo liso de outra cor: nasce, cheia, quebra e resto. Peça três sementes.
3. **O segundo elemento parte da pintura pura.** Ela entra como imagem, com o pedido "a mesma folha, com a mesma silhueta, mas agora feita de…". Sem isso a forma
   muda.
4. **Escolha quadro a quadro.** Um par pode ter o quadro cheio de uma semente e o resto de outra.
5. **Recorte, feche a linha de fora em um pixel e reduza** para os três tamanhos.
6. Escreva a receita, rode o montador e registre em `pedidos.json`.
7. **Diga como ele se mexe:** a ginga em `WAYS` (ou `TURNS`, no combo) e o que voa em `FLY` (ou `SPARKLE`).
8. Confira nos três tempos, nos três tamanhos e na luta (abaixo).
9. Rode `uv run -q pytest -q tests/test_scene_bundle.py`. Ele cobra um desenho para cada par, combo, golpe, habilidade, arma e ícone, e a origem de cada um.

## O que aprendemos pintando

- **O segundo elemento toma conta.** Fogo com planta virava uma árvore. Diga no pedido o que continua: "a onda ainda é água azul na maior parte".
- **O raio se pinta em pé e sozinho.** Junto com o chão, o gerador fazia uma árvore de luz. O clarão do pé é outra peça.
- **Poça não é elipse chapada.** Peça a beira irregular, a espessura e o que sai dela.
- **Dois iguais não é um maior.** A Ressonância ficou boa quando cada elemento ganhou uma cena só dele: a flor, as ondas que se olham.
- **O ícone sofre com detalhe.** O desenho que funciona a 24 pixels tem uma coisa e duas cores fortes.
- **O efeito pequeno some na areia clara.** Confira na Praia, de dia, e no Abismo.
- **A conta da linha ímpar.** A pintura que balança é desenhada em faixas. Um erro no fim cortava o pé dela quando a altura era ímpar. Olhe sempre a prancha
  com todos.

## Conferir

Com o servidor de teste no ar ([qa.md](qa.md)):

```bash
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --poder todos --saida poderes.png       # cada poder com cada segundo elemento, no tempo
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --poder brasa,brasa+rocha --saida fogo.gif   # os escolhidos, andando
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" abismo --combo todos --noite --saida combos.png
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --golpe todos --saida golpes.png         # também: --habilidade, --arma e --marca
uv run -q --with playwright python scripts/qa_magia.py "$SCRATCH/qa" praia --marca 'cut*4,scar,sinete*3' --saida ferida.png   # `*4`: quatro da mesma marca abertas juntas
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte talentos                       # os 96 ícones nas três medidas
```

O que olhar:

- A forma se reconhece em preto, em qualquer par.
- Dois pares do mesmo elemento lado a lado são diferentes de longe.
- O pé encosta no chão, e nada sai cortado.
- O bichinho continua à vista dentro da habilidade.
- Com cinco lutando, ainda se acha o seu.
- Com "reduzir movimento", fica a marca parada, sem tremor e sem partícula.
- A sonda some na atenção quando ninguém está perto.

O custo se mede com `scripts/bichinho_medicao_web.py`. Um poder custa menos de um milésimo de segundo por quadro.

## A origem da pintura

Está em [docs/cenas/README.md](cenas/README.md#as-magias): o modelo, a licença e o que foi retocado. Nenhum desenho de outro jogo entra no gerador nem no
repositório.

## O relógio

O app do Amazfit tem os golpes dele, tirados da página. Mexeu num poder ou num golpe de chefão? Rode `scripts/relogio_golpes.py`.
