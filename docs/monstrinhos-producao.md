# Monstrinhos: da ideia ao jogo

O caminho para fazer ou refazer um monstrinho das fases. A regra visual está na [bíblia](bichinho-arte.md) (seções 2, 6 e 8). Quem é
cada um está na [lore](bichinho-lore/README.md). As pinturas saem da
[fábrica de arte](https://github.com/rcorbellini/asset-factory-aidlepets) (`~/asset-factory`). Os scripts estão em `oficina/mon`.

O desenho nunca mexe na regra. A vida, o passo, a defesa e o dano são do `petdefense.py`. Mudar um deles é assunto do agente
`bichinho-design`.

## O que existe

| O quê | Onde |
|---|---|
| A regra e o nome | `petdefense.MONSTERS` e `petdefense.SPECIES`, em [petdefense.py](../cardline/petdefense.py) |
| Quem ele é | [bichinho-lore/monstrinhos/](bichinho-lore/monstrinhos/praca.md), um arquivo por lugar |
| A pintura | `docs/cenas/monstros/<lugar>.png` e `<lugar>-gigante.png` |
| As peças do golpe | `docs/cenas/monstros/golpes.png` |
| A receita (o andar, o golpe, a cor) | [docs/cenas/monstros/receita.json](cenas/monstros/receita.json) |
| O montador | `uv run python scripts/pacotes_pintados.py monstros` |
| O que a página lê | `cardline/web/petpacks.js` e `cardline/web/scenes/monstros/`, os dois gerados |
| O que a página faz com ele | [petmonsters.js](../cardline/web/petmonsters.js) (`petMobs`) |

A chave é `<lugar>.<tipo>` no vale (`praia.besouro`) e só o tipo na Praça e na fronteira (`besouro`, `sapo`). Quem não tem desenho
próprio cai no do tipo. No Forte aparecem os da Praça.

## A folha

- Uma linha por espécie, na ordem de `folhas` na receita. Uma coluna por pose.
- Cada célula tem 128 × 88 px, com o pé em (64, 74). Na folha gigante, 168 × 116 px, com o pé em (84, 98).
- São dois pixels por unidade da cena, a mesma grade do cenário. O fundo é transparente, e a sombra no chão é da página.
- A pintura olha para a direita. A página espelha.
- O gigante sai da pintura grande, reduzida 1,3 vez maior. Ampliar a folha comum daria pixels de dois tamanhos.

| Coluna | A pose | O que ela precisa mostrar |
|---|---|---|
| 1 | parado | a identidade inteira, com a peça que só ele tem |
| 2 | no passo | o outro pé na frente, a asa do outro lado ou o corpo no ar |
| 3 | preparando | o corpo encolhido e recuado: é o aviso |
| 4 | atacando | o corpo esticado para a frente, no maior alcance |
| 5 | apanhando | torto e para trás, com os olhos fechados |

## Passo a passo

1. **A identidade antes do desenho.** Escreva a linha dele na lore: quem é, a lore, a regra contada e a peça que só ele tem.
2. **Desenhe o parado até ele se reconhecer** em preto, em um segundo, a 48 px. Ele é a referência das outras quatro poses. Peça ou
   pinte uma pose por imagem, sempre a partir dele: com várias juntas, o bicho muda de cara entre uma e outra.
3. **Reduza para a grade** e confira em cima do chão do lugar. O corpo escuro em chão escuro pede luz antes de entrar na folha.
4. **Preencha a receita** (a tabela abaixo) e rode `uv run python scripts/pacotes_pintados.py monstros`.
5. **Olhe a folha montada** nos seis elementos e nos jeitos da leva (as vitrines abaixo).
6. **Olhe a briga** (`scripts/qa_briga.py`). O ataque tem de se ler sem o número do dano.
7. Rode `uv run -q pytest -q tests/test_scene_bundle.py`. Ele cobra as cinco poses, a peça do golpe e um desenho para cada espécie
   do jogo.

## A receita de cada um

```json
"praia.besouro": {"el": "mare", "anda": "patas", "golpe": "garra", "peca": "pancada", "cor": ["131542", "171f49"]}
```

| Campo | O que diz |
|---|---|
| `el` | o elemento em que ele foi pintado. Nesse elemento, a pintura entra sem mudança. `null` é a cor de sempre |
| `anda` | como ele anda: `pulo`, `patas`, `pes`, `rasteja`, `flutua` ou `voa` |
| `golpe` | como o corpo ataca: `bote`, `cabecada`, `carga`, `mergulho`, `agarra`, `garra`, `rola`, `cuspe` ou `magia` |
| `peca` | o que estoura no alvo, um nome de `golpes` |
| `tiro` | a peça voa até o alvo (o cuspe e a magia) |
| `lingua` | a língua sai da boca e gruda no alvo (o Sapo) |
| `solta` | a partícula que cai dele de vez em quando: `brasa`, `fumaca`, `gota`, `folha`, `floco`, `brilho`, `poeira`, `bolha` ou `faisca` |
| `cor` | as cores da pintura que trocam com o elemento. Sem a lista, troca o corpo inteiro, menos o contorno |
| `tinge` | quanto o resto do corpo puxa para o elemento, de 0 a 1 |
| `sobe` | quanto de luz ele ganha ao trocar de cor |

A cor do elemento é só da região principal. Os olhos, os dentes e a peça de identidade ficam fora de `cor`: é por eles que o bicho
continua sendo ele no fogo e no gelo.

## O ataque à vista

O servidor já manda cada mordida na reprise: o segundo, quem mordeu, quem levou e quanto. Na página, quem vai morder sai do caminho,
ocupa um lugar ao lado do alvo, recua, bate no segundo exato e volta. O andar no caminho e a conta da defesa não mudam.

- **O jeito de bater** é uma lista de quadros-chave em `MOVES`: o segundo (o contato é o 0), a pose, quanto avançou, a altura e as
  voltas. O golpe novo entra ali.
- **A peça** toma a cor do elemento de quem ataca, quando tem elemento (`el`, em `golpes`). A mordida, a garra e a pancada não têm.
- **Uma peça nova** é uma linha de quatro quadros em `golpes.png`, com o nome em `golpes`. Prefira uma que já existe: o jeito vem do
  corpo e do salto.
- **Fora da leva** (a cria da Reunião, o monstrinho da expedição), quem desenha chama `petMobs.pace`, que dá a pose do andar e a do
  golpe pelo segundo desde a mordida.

## Conferir

Com o servidor de teste no ar ([qa.md](qa.md)) e um bichinho nascido:

```bash
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte monstros   # as cinco poses de cada um
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte especies   # cada um nos seis elementos
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte jeitos     # comum, gigante e blindado
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte pecas      # os golpes, em quatro quadros
uv run -q --with playwright python scripts/qa_briga.py "$SCRATCH/qa" praia praia.besouro,praia.gosma:brasa:gigante
```

O que olhar:

- Ele se acha no chão do lugar dele, de dia e de noite (`--noite`).
- O preparo e o golpe têm silhuetas diferentes em preto.
- A cor do elemento não apagou a peça de identidade.
- No blindado, a chapa está no corpo, e não no chifre nem na orelha.
- Com "reduzir movimento" (`--calmo`), ninguém salta, e dá para ver quem bateu.
- Numa leva cheia, a cena continua leve: `uv run -q --with playwright python scripts/bichinho_medicao_web.py "$SCRATCH/qa"`.

## A origem da pintura

Está em [docs/cenas/README.md](cenas/README.md#os-monstrinhos-das-fases): o modelo, a licença, as referências e o que foi retocado. Nenhum
desenho de outro jogo entra no gerador nem no repositório. O chefão tem o caminho dele, em
[Chefões: da ideia ao jogo](chefoes-producao.md).

## O relógio

O app do Amazfit tem a arte dele, tirada da página. Mexeu na Gosma ou no respingo? Rode `scripts/relogio_golpes.py`: a cria da
Gosmatriz é ela, na cor da pérola.
