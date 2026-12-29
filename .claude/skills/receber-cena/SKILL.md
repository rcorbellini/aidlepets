---
name: receber-cena
description: Use ao pintar, importar, atualizar, animar ou validar cenários do AIdlePets (os lugares, o mapa, as bancas da Feira e as salas da expedição) e conferir interações como as da Praça, inclusive copas, água, frutos, rotas, nascimentos e colisão visual.
---

# Receber um cenário

A pintura sai da [fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) (`~/asset-factory`). O corte, as camadas e a montagem são daqui.

1. Leia [Cenários: da pintura ao jogo](../../../docs/cenas-modulares.md), o tom dos cenários no começo da [bíblia](../../../docs/bichinho-arte.md) e a lore do lugar em `docs/bichinho-lore/lugares/`. A planta manda: cada marco, contato e saída fica onde está.
2. Mostre ao dono a base de 376 × 600 sem interface, vazia e com os quatro bichinhos adultos (`scripts/qa_identidade.py PASTA --base pintura.png`), antes de recortar. Decisão de gosto é dele, com o antes e o depois.
3. Escreva as camadas e a receita em `docs/cenas/<lugar>/`. O lugar mantém os objetos, os contatos, as rotas dos monstrinhos e os nascimentos: ele nunca vira só uma imagem de fundo. Registre a origem da pintura em `docs/cenas/README.md`.
4. Monte e importe:
   - um lugar: `scripts/cena_pintada.py`, depois `scripts/import_scene.py`. Refaça a miniatura e o mapa do relógio (`scripts/pacotes_pintados.py miniaturas` e `scripts/relogio_arte.py`);
   - as bancas, o mapa, as miniaturas e as salas: `scripts/pacotes_pintados.py`.
5. Olhe as camadas invisíveis por cima da pintura (`scripts/cena_camadas.py`) e rode `uv run -q pytest -q tests/test_scene_bundle.py`.
6. Confira no navegador com `scripts/qa_scene.py`, em 320, 390 e 1200 px. Teste carga lenta, movimento reduzido, noite, chuva, a neve do Natal, a entrada, a ação à toa, a defesa, a transparência e a troca de lugar. O bichinho, o alvo, os golpes e as barras precisam continuar legíveis. O [ensaio da Praça](../../../docs/cenarios-producao.md) diz o que olhar em cada interação.
7. Uma animação segue o resultado já calculado pelo jogo. Antes de alterar recompensa, probabilidade, regra de combate ou interação com efeito no banco, consulte o `bichinho-design`. A arte passa pelo `bichinho-arte`.

Na Praia, preserve o centro da sobrevivência e confira o banho nos dois pontos de espuma. Na Feira, confira os quatro balcões num nível baixo e num alto. No Rancho, o baú e a chocadeira. No Campo, os seis aparelhos. A espera, o ciclo e a reprise da Arena mostram a mesma pintura. Na expedição, cada sala se confere andando: a peça é pulada, contornada ou atravessada, e o que passa na frente dele o cobre.
