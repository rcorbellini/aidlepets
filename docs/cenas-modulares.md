# Cenários modulares no Bichinho

Antes de recortar, aprove a base pelo [Estudo 2](revisao-cenarios/README.md) e planeje o [ensaio de interação da Praça](cenarios-producao.md).

## Importar

Rode na raiz do AIdlePets. Para conferir a entrega aprovada sem ligar a GPU, use o primeiro comando. Para outro lote, pule a exportação e passe a pasta runs/ID/bundle gerada pelo Asset Factory ao segundo comando.

```bash
uv run python scripts/cena_bosque.py /tmp/bosque
uv run python scripts/import_scene.py /tmp/bosque --place bosque
uv run -q pytest -q tests/test_scene_bundle.py
node --check cardline/web/petscenery.js
node --check cardline/web/app.js
```

O exportador vive no outro projeto. A receita, o recorte das partes e os parâmetros para regenerar uma única peça estão no guia docs/cenas.md de lá. A entrada para o AIdlePets é um pacote local de produção, com bundle.json no formato 1 e as imagens PNG que ele lista. O importador valida nomes, limites, hashes e pivôs antes de atualizar cardline/web/petbundles.js e cardline/web/scenes/LUGAR. Revise e versione esses arquivos juntos. O nome de cada atlas WebP e do respectivo manifesto inclui um hash do conteúdo. A troca de lote remove apenas a versão anteriormente registrada para o lugar. O servidor não precisa de pesos, ComfyUI, Python da fábrica ou pastas compartilhadas.

## Desenhar

O formato atual serve aos campos em pé de 188 × 300 unidades. No Bosque, na Praia e nas Dunas, cada unidade corresponde a dois pixels da pintura. Nos outros pacotes, a tela inteira de 1024 × 1536 ocupa a mesma grade lógica. A Praça tem um desenhista próprio com pontos de intenção e continua reservada. Para outro bioma, reveja o papel dos pontos de interesse e os efeitos específicos antes de cadastrá-lo. O cadastro no registro é automático ao importar.

petscenery.js carrega por demanda. Até o atlas decodificar, ou se faltar um arquivo, o lugar usa o desenho anterior. A conclusão solicita um quadro inclusive com movimento reduzido. O terreno e as sombras ficam em memória. Os quadros de água, os grupos de flores e os gomos se movem pelo relógio de oito quadros por segundo. O pivô prende a base de cada parte. A posição da instância menos a âncora define a origem da peça. A profundidade é o y dos pés. Os recortes da máscara usam a grade lógica.

O passeio consulta o mapa de piso e as elipses dos obstáculos. As ações que pousam na pedra, os pares, a chegada, o voo e a luta continuam usando seus destinos. A defesa mantém todas as rotas, inclusive quando um monstro atravessa a margem. A máscara da copa protege a leitura dos personagens. O arbusto reage ao sucesso de forragear, sem dar um item novo. Os contatos virtuais mantêm o poço disponível para beber.

## Conferência

Verifique o conjunto sobre fundos claros e escuros. Compare uma peça parada com a união de seus gomos. Observe o pé de uma árvore durante o vento, o rio durante o loop, a sombra sob a pedra, o acesso à fruta e o cruzamento atrás da copa. No navegador de QA, siga docs/qa.md. Teste as seis combinações de tema e largura, movimento reduzido, mudança de lugar durante o carregamento, falha de atlas, clima, levas ativas e intervalo. Confira o console e a largura da página. Ao trocar o formato, atualize a skill receber-cena, os testes dos dois lados e a documentação da fábrica antes da importação.

Com o bichinho de teste do dono no lugar e o servidor de QA no ar, rode `uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place bosque`. O script confere que os quadros com vento mudam, que os estáticos coincidem e que existe percurso, além de gravar seis capturas em scenes/bosque dentro do QA. Para outra porta defina CARDLINE_QA_PORT.

## Virada da Semana do Natal

Antes de publicar uma cena ou trocar os efeitos sazonais, simule a entrada e o fim do evento sem recarregar a página. Use o servidor de QA com um pet do dono em um lugar comum, fora de expedição. O ensaio troca o cenário e o horário de fim somente na resposta em memória da página. Use Chrome e rode na raiz do AIdlePets.

```bash
for width in 320 390 1200; do
  for theme in light dark; do
    uv run --with playwright python scripts/qa_natal_cenas.py PASTA_DO_QA "/tmp/natal/$width-$theme" --width "$width" --theme "$theme" || exit 1
  done
done
```

O ensaio guarda os quadros parados antes, durante e depois da neve. Compara a volta pixel a pixel, as posições, os contatos e, nos pacotes, as máscaras de cobertura e uma rota de passeio. Exercita as visitas disponíveis nos mapas vivos e verifica os alvos da Praça. A largura de 320 usa movimento reduzido. Confira também os PNGs para encontrar um riacho ou sinal de perigo coberto de branco.

Quando a Praça troca a folha de arte, a sombra interna de cada copa acompanha o identificador da peça. Isso mantém os alvos já escolhidos pelo pet. Nas Dunas, as cores verdes da queda e do lago ficam protegidas na região do oásis do terreno. Se a água mudar de posição, atualize o recorte em `petnatal.js` e os pontos de prova no ensaio.

## Dunas

A [receita do oásis](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/dunas.yaml) separa a coluna, o obelisco e a palmeira de cinco gomos da base de 376 × 600. As sombras já estão no chão. A fábrica recompõe só a área oculta e testa a união dos PNGs contra a imagem aprovada. A montagem em repouso com os quatro pets também deve coincidir com a prova da base.

Na página, o pet explora o obelisco e a estátua, cheira flores, cochila sob a palmeira e bebe na margem seca. Ao chegar, afasta o escaravelho. Ao beber, cria uma onda. O pet sobe pela frente da coluna, esconde-se atrás dela e treina ao lado. O movimento reduzido conserva o repouso. O ensaio de visitas roda nas larguras com movimento normal.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/dunas.yaml /tmp/oasis)
uv run python scripts/import_scene.py /tmp/oasis/bundle --place dunas
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place dunas
```

## Reproduzir a Praia

A [receita aprovada](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/praia-estudo-2.yaml) usa uma guia própria de 376 × 600 com 64 cores. A sombra encurtada do coqueiro fica na areia. O casco e a corda formam uma peça. O tronco, os cinco leques, a concha, a estrela e a pedra têm recortes próprios. A maré dura dois segundos, com 16 quadros a 8 Hz. O quadro inicial conserva o desenho da água em repouso.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/praia-estudo-2.yaml /tmp/enseada)
uv run python scripts/import_scene.py /tmp/enseada/bundle --place praia
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place praia
```

O pacote anterior de seed 813 serve somente para reproduzir a pintura histórica. O barco, a concha e a estrela servem à exploração, a palmeira ao cochilo e a pedra à escalada. Os dois contatos de banho ficam em (140, 120) e (242, 126) na grade da arte. Deixe-os sem apoio fixo para o pet dar o último passo na água. O ensaio de Natal verifica os dois pontos e a faixa turquesa. O bichinho atravessa a última faixa de espuma só no banho. O desenho de reserva conserva a espuma antiga. Não aplique essa segunda faixa sobre a maré do pacote.

## Pinturas do vale e da fronteira

Os 17 lugares usam a tela em pé. A Praça continua em `petSquare`. Bosque e Praia mantêm as peças
de 376 × 600, as copas, as frutas e a água. As Dunas também usam essa grade. Os outros 13 lugares têm pinturas próprias de 1024 × 1536,
com o mesmo enquadramento em pé no celular e no computador. O ciclo da Arena, a espera e a reprise
do ciclo usam a pintura da Arena. Os minijogos, o desafio e a expedição têm telas independentes.

Para montar os pacotes de novo, coloque em GUIAS uma pintura PNG por chave de lugar e a folha
transparente `bancas.png` de 1254 × 1254. Na primeira linha ficam quitanda e boticário, na segunda,
ferreiro e ateliê. As guias são locais. Com o Asset Factory ao lado do projeto (revisão de referência
`5b141b2`), rode na raiz do aidlepets

```bash
../asset-factory/.venv/bin/python scripts/mapas_fabrica.py ../asset-factory GUIAS /tmp/mapas
```

A receita define cada polígono de passeio, os pontos de luz e os contatos em 188 × 300. O exportador
`bundle.export` da fábrica recebe as coordenadas na escala da pintura. O formato continua sendo o 1.
Os novos atlas usam WebP com qualidade 91. A máscara em preto e branco usa o limiar de 128. O importador
mantém a compressão sem perdas para os pacotes de 376 × 600.

As construções e a vegetação distantes estão na pintura. As luzes pulsam separadamente. Os contatos
indicam aonde ir, sem redesenhar por cima da guia. As quatro bancas da Feira e os objetos do Rancho
ficam na ordem de profundidade dos atores. A defesa segue a trajetória do servidor mesmo fora do
polígono de passeio. A página conserva até quatro pacotes em memória e usa o desenho anterior durante
a carga ou em caso de falha. Confira também uma troca de lugar antes de a imagem chegar.

## Vulcão

A [receita da fábrica](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/vulcao.yaml) mantém a pintura da mina e da ponte. Acrescenta uma coluna de basalto à esquerda, agulhas de obsidiana à direita e uma moita de cinco gomos. Cada instância tem apoio, sombra, máscara visual e elipse de passeio. O chão sob as três fica livre. A fila de profundidade usa o apoio transformado em 188 × 300, inclusive em pinturas de 1024 × 1536.

O compositor lê as frestas luminosas uma vez, faz a lava descer pelas quedas e anima as cinco chamas e as fagulhas. A mariposa voa da moita à encosta e levanta quando o pet cheira a planta. A observação do carrinho parte da escada. O aquecimento usa a margem interna da lava ou um dos braseiros. O pet pode explorar a obsidiana e subir no basalto. São hábitos espontâneos. Nenhum altera o resultado de uma luta ou dá um item.

Para reproduzir, rode a partir do AIdlePets com os repositórios lado a lado.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/vulcao.yaml runs/vulcao)
uv run python scripts/import_scene.py ../asset-factory/runs/vulcao/bundle --place vulcao
uv run -q pytest -q tests/test_scene_bundle.py
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place vulcao
```

O ensaio do navegador verifica as três máscaras, o passeio até os alvos, os gestos e a interrupção, o voo e a imobilidade com movimento reduzido. Compare também com a [lista de materiais](checklist-arte.md) e com a [prévia do Vulcão](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/vulcao.mp4).

## Bosque

O Bosque na névoa entrou em 25/12/2026 como piloto do [tom de Eastward](bichinho-arte.md#cenários-no-tom-de-eastward-piloto-de-25122026). Ele não usa a fábrica. A pintura aprovada está em [bosque-nevoa.png](revisao-cenarios/bosque-nevoa.png), em 376 × 600, e o recorte é código deste repositório, sem GPU:

```bash
uv run python scripts/cena_bosque.py /tmp/bosque
uv run python scripts/import_scene.py /tmp/bosque --place bosque
```

O recorte separa o chão, a água e o que é firme pela cor. Cada copa se divide em cachos pelas frestas escuras da folhagem, para a emenda não aparecer quando ela balança. Embaixo dos cachos fica a mesma folhagem, mais escura. Parada, a cena é igual à pintura, fora as quatro frutas e o brilho da água (`test_bosque_rest_matches_the_approved_painting`). A queda desce em fios de luz, cada coluna no seu tempo, num laço de 16 quadros. Rolar a queda inteira mostrava uma faixa escura na emenda.

O ponto de água ocupa (280, 206). A aproximação em (254, 226) tem piso seco. Os passeios param em pontos ímpares da cena, então a coordenada do apoio na pintura é 2 mais um múltiplo de 4. Cada peça pode levar o próprio `approach`, que o importador exige em terra firme, e `climb`, a altura da subida.

A libélula alterna entre a pedra e o poço. Quando o pet chega, ela levanta se estiver perto da água. Dois goles acionam os anéis nos passos 4 e 20 do gesto. Se o passeio for interrompido antes da chegada ou a rota terminar longe da margem, o pet não bebe. A névoa passa na mata do fundo e os vagalumes rondam os lampiões e a beira. Em movimento reduzido tudo isso para. A defesa continua usando os caminhos da simulação.

Com a conta de QA no Bosque, rode `uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place bosque`. A prova confere três origens de passeio, dois goles, interrupção, ondulação, voo, máscaras de copa e retirada dos frutos.

### A pintura

A base saiu do FLUX.2 klein 4B (licença Apache 2.0) no PC do dono, em 1120 × 1792, 6 passos, semente 52, só com texto. Ela foi reduzida para 376 × 600 pelo ponto do meio de cada célula (mediana de 3 × 3) e para 240 cores. O pedido:

> Hand-pixeled 16-bit era pixel art game environment, crisp visible square pixels, limited palette, no blur. High three-quarter top-down RPG camera, orthographic, vertical composition, the painting bleeds past all four edges with no border. Very wide establishing shot from high above: the oak is only one quarter of the image width, rocks and bushes are tiny, and the open walkable ground covers about two thirds of the whole image, reaching close to the left and right edges. A thin border of small bushes, ferns and stones only at the margins. A quiet old-growth forest clearing. An ancient oak with exposed roots at the upper left, a small waterfall over mossy rocks into a dark still pool at the upper right, a mossy fallen log at the right edge. Hazy muted sage-green and mustard palette, soft olive ground with faint dappled leaf shadows and large soft patches with ragged clustered edges, purple-blue shadows inside the bushes, pale misty light between distant trunks, two tiny warm glowing paper lanterns, nostalgic mood. Low dark blue bushes along the bottom edge only. Foliage is chunky clusters of leaves in three tones, yellow-green in light to deep teal blue in shadow. Rocks are natural weathered boulders. No characters, no people, no animals, no text, no user interface.

## Pico

A [receita do Pico](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/pico.yaml) separa o pinheiro de cinco gomos, o granito e a frente da ponte. O parapeito tem vãos transparentes. O chão contém a neve acumulada e o degelo. As peças de papel `ground` ficam sob os atores e dispensam colisão. O lago conserva o centro livre.

A lanterna, o boneco, a cabana e a abertura no gelo usam `approach` para os pés e `point` para o contato. O pássaro alterna entre a lanterna e o braço do boneco. A neve e a fumaça acompanham uma rajada comum. O riacho corre sob a ponte e os dois goles agitam a água do degelo. O modo de movimento reduzido mantém o pássaro pousado.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pico.yaml runs/pico)
uv run python scripts/import_scene.py ../asset-factory/runs/pico/bundle --place pico
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place pico
```

O ensaio verifica passagem, repouso, voo, reação, aproximação e interrupção. Compare com a [prévia do Pico](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/pico.mp4).

## Gruta

A [receita da cascata](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/gruta.yaml) põe a água-marinha à esquerda e a ametista à direita. As duas têm máscara de oclusão, sombra e colisão só no apoio. Preserve o corredor central. Os cristais da parede continuam na pintura.

A margem seca recebe os pés em (151, 754). Os anéis de cada gole surgem junto ao contato (99, 737). O morcego sai da estalactite, passa pelas quedas e volta. Com movimento reduzido fica pendurado. O ensaio verifica as duas passagens, os cinco destinos, o voo, o repouso e a interrupção dos gestos. Use uma conta de teste já na Gruta e compare com a [prévia](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/gruta.mp4).

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/gruta.yaml runs/gruta)
uv run python scripts/import_scene.py ../asset-factory/runs/gruta/bundle --place gruta
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place gruta
```

## Pedreira

A [receita da encosta](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/pedreira.yaml) separa o bloco com ferramentas e o palete amarrado. Os dois ficam nas laterais. A máscara cobre quem passa atrás, e a colisão deixa a frente livre para subir ou vasculhar. Os pés param sete pixels lógicos à frente do apoio e sobem 24 até a face superior.

O pivô da carga suspensa fica no alto da corda. A picareta gira pelo cabo em dois golpes quando o bichinho chega para explorar. As lascas são visuais. A lagartixa sai do bloco na aproximação e volta depois da escalada. No modo de movimento reduzido ela fica tomando sol e a grua para. Compare com a [prévia](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/pedreira.mp4).

Com a conta de QA já na Pedreira, confira os dois volumes, a aproximação ao vagonete, a picareta, a escalada e a busca na carga.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pedreira.yaml runs/pedreira)
uv run python scripts/import_scene.py ../asset-factory/runs/pedreira/bundle --place pedreira
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place pedreira
```

## Pântano

A [receita do brejo](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/pantano.yaml) conserva o caminho entre as pontes. O tronco e os juncos encobrem quem passa atrás. As quatro pontas dos juncos oscilam com períodos diferentes e a base fica fixa. O papel `float` mantém o barco fora da colisão do passeio. Ele balança na água e responde à chegada do pet.

Na margem esquerda os pés param em (166, 365) e a água responde em (111, 359). O sapo salta para a folha acima do baú quando o pet se aproxima. Sem movimento, fica na margem. A [prévia](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/pantano.mp4) mostra a bebida e a visita ao barco.

Com a conta de QA no Pântano, confira também o tronco, o abrigo nos juncos, a árvore, os cogumelos e a samambaia.

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/pantano.yaml runs/pantano)
uv run python scripts/import_scene.py ../asset-factory/runs/pantano/bundle --place pantano
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place pantano
```

## Geleira

A [receita do arco](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/scenes/geleira.yaml) preserva a pista central. Cristais e granito entram na fila de profundidade. As duas placas flutuam em ritmos diferentes. A placa sul recebe a onda do mergulho do pinguim. As cascatas ficam atrás do arco e a neve atravessa a pista em rajadas.

Na margem direita, os pés ficam em (851, 799) e os goles formam anéis em (908, 800). O pinguim desliza, mergulha e volta ao gelo. Com movimento reduzido, permanece em pé. A rocha tem um ponto para subir pela frente. O campo opcional `approachByAct` indica onde se esconder atrás dela e onde treinar de lado.

Com a conta de QA na Geleira, confira a bebida, o mergulho, os cristais, as três aproximações da rocha e o descanso junto ao pinheiro. Compare com a [prévia](https://github.com/rcorbellini/asset-factory-aidlepets/blob/main/examples/geleira.mp4).

```bash
(cd ../asset-factory && PYTHONPATH=. uv run --frozen python scripts/painted_scene.py scenes/geleira.yaml runs/geleira)
uv run python scripts/import_scene.py ../asset-factory/runs/geleira/bundle --place geleira
uv run --with playwright python scripts/qa_scene.py PASTA_DO_QA --place geleira
```
