# Chefões: da ideia ao jogo

O caminho para fazer ou refazer um chefão, o baú dele e a Rainha das Doze. A regra visual está na [bíblia](bichinho-arte.md) (seções
2, 6 e 8). Quem é cada um está na [lore](bichinho-lore/chefoes/). O jeito dele em cada contexto (a defesa, o evento, o covil, a
Reunião, a Rainha) está na [ficha dos chefões](bichinho-chefoes-identidade.md), guardada pelo agente `bichinho-chefoes`. O dono
(25/12/2026): "A fábrica é inútil não olhe pra ela". Nada aqui passa pela Asset Factory.

O desenho nunca mexe na regra. A vida, o golpe, o tempo do momento e a janela são do `petdefense.py` e do `petreunion.py`.

## O que existe

| O quê | Onde |
|---|---|
| A regra e o nome | `petdefense.BOSSES` e `petdefense.MOMENTS`, em [petdefense.py](../cardline/petdefense.py) |
| A pintura dos doze | `docs/cenas/chefes/<chave>.png` |
| O retrato das listas e dos pinos | `docs/cenas/chefes/retratos/<chave>.png` |
| A Rainha, em camadas | `docs/cenas/chefes/rainha/corpo.png` e um arquivo por filho |
| Os baús | `docs/cenas/chefes/baus.png` |
| As peças dos momentos | `docs/cenas/chefes/pecas/` |
| A receita (as células, os pontos, as cores da fúria) | [docs/cenas/chefes/receita.json](cenas/chefes/receita.json) |
| O pedido e a semente de cada pintura | [docs/cenas/chefes/pedidos.json](cenas/chefes/pedidos.json) |
| O montador | `uv run python scripts/pacotes_pintados.py chefes` |
| O que a página lê | `cardline/web/petpacks.js` e `cardline/web/scenes/chefes/`, os dois gerados |
| O que a página faz com ele | [petchiefs.js](../cardline/web/petchiefs.js) (`petChiefs`) |
| O golpe e o momento de cada um | `PET_BOSS_MOVES` e `PET_MOMENT_FX`, no [app.js](../cardline/web/app.js) |

As chaves são as da regra: `reigosma`, `avetrovao`, `dragao`, `kraken`, `golem`, `sombra`, `ent`, `mamute`, `escorpiao`, `grifo`,
`devoradorrei` e `saporei`.

## A folha

- Um arquivo por chefão, com seis colunas e duas linhas. Em cima, ele inteiro. Embaixo, ele ferido. A Gosmatriz tem mais duas: só a bolsa
  pequena aberta, e as duas abertas.
- São dois pixels por unidade da cena, a mesma grade do cenário. O fundo é transparente, e a sombra no chão é da página.
- A pintura olha para a direita. A página espelha.
- A célula e o pé mudam de um para outro. Estão na receita (`celula` e `pe`).

| Coluna | A pose | O que ela precisa mostrar |
|---|---|---|
| 1 | parado | a identidade inteira, com as âncoras da lore |
| 2 | no passo | o outro pé na frente, a asa do outro lado ou o corpo esticado |
| 3 | preparando | o corpo recuado, com a arma dele à vista: é o aviso |
| 4 | atacando | o golpe no maior alcance |
| 5 | cansado | no chão, de olho quase fechado: é a janela para bater |
| 6 | o que sobra dele, só na primeira linha | a relíquia no chão, com a matéria dele |

**A fúria não é outra pintura.** É a mesma, com as cores trocadas pela tabela `furia` da receita. Assim as cinco poses servem para as
duas fases, e a identidade não escapa.

**O ferido não sangra.** Ele mostra o estrago na matéria dele: a asa furada, a presa quebrada, a copa amarela, a rachadura com luz, a
lama. Vermelho perto da ferida vira sangue na leitura, mesmo quando a ideia era brasa.

## A Rainha das Doze

Ela é montada na hora, de trás para a frente:

| Camada | Arquivo | O que é |
|---|---|---|
| a roda | `corpo.png` | as doze pontas, cada uma com a joia de um filho. Tem a calma, a furiosa e a ferida |
| a cauda | `corpo.png` | termina na garra. Sobe parada e desce quando ela pisa ou ferroa |
| o corpo, atrás | `corpo.png` | a metade de trás da enroscada, em cinco humores |
| os dois pescoços de trás | `<filho>.png` | o de quem já lutou vem caído, de olho fechado |
| o pescoço da frente | `<filho>.png` | a cabeça da fase, calma ou no bote |
| o corpo, na frente | `corpo.png` | a frente da enroscada e ela mesma, com a coroa pequena e o terceiro olho |

- Cada filho tem quatro pescoços: calmo, no bote, de trás e caído. A `boca`, a `cabeca` e a `gola` de cada um estão na receita.
- **O pescoço vira a cabeça.** A pele do filho desce da cabeça e se desfaz em manchas até a escama vinho dela. O dono, em
  26/12/2026, deu a Tiamat como referência da passagem: "algo que vai adaptando a forma inicial a forma da cabeça".
- **Ela não tem braços.** O dono, no mesmo dia: "Tô achando estranho esses braços musculosos na rainha, não fica melhor sem eles? Ela
  já tem monte de cabeça". Quem ataca é a cabeça da frente e a garra da cauda.
- A joia do filho da fase fica acesa na roda. A que um pescoço cobre não brilha por cima dele.
- O que fica quando ela vai embora é o ninho: a pele que ela largou, enrolada, e o ovo de nácar no meio.

As cabeças são doze, uma por filho. Qualquer um dos três da Reunião pode ser cabeça dela, a Gosmatriz também: filho sem pescoço pintado
aparece com a cabeça de outro, e a cabeça diz qual é a resposta.

## Os baús

`baus.png` tem uma linha por dono e três colunas: fechado, abrindo e aberto. Os donos são os doze, a Rainha, a Reunião, a Hora dos
Chefes e a Grande Ruptura. A última linha é o tesouro (o monte, o transbordo).

- O baú é feito da matéria do dono, e se reconhece fechado, a 24 px: a gelatina com a pérola, o basalto em brasa, o cesto de penas com o raio.
- `fresta` é por onde a luz sai quando a tampa sobe: a altura e a metade da largura. `selo` é onde vai a cera do evento ou a medalha
  de ouro do covil.
- Chefão novo sem baú cai no da Gosmatriz. Faça a linha dele no mesmo PR.

## As peças dos momentos

O que anda em volta do chefão num momento é pintura também: a casca do Golem, a tinta do Kraken, o monte e o broto do Escorpião-rei, a
poça da Sombra, as raízes do Ent, a boca e as presas do Devorador. Cada uma é uma tira em `pecas/`, com os `quadros` na receita, e
entra na cena por `petChiefs.piece` e `petChiefs.put`. O que é partícula (a brasa, a poeira, a gota) continua sendo código.

## Passo a passo

1. **A identidade antes do desenho.** Leia a lore dele e escreva o que falta: quem é, as âncoras, a relíquia, o jeito de cair e o
   baú. A mudança passa pelo agente `bichinho-chefoes`.
2. **Desenhe o parado até ele se reconhecer** em preto, em um segundo. Ele é a referência das outras poses. Peça uma pose por imagem,
   sempre a partir dele, e a ferida a partir da pose inteira.
3. **Corte e reduza para a grade**, com uma paleta só para a folha inteira. Confira o tamanho ao lado do bichinho: o corpo tem de 64
   a 84 unidades de largura e de 55 a 76 de altura.
4. **Marque os pontos** na receita. É deles que saem o golpe, a luz e o que ele solta.
5. **Troque as cores da fúria** e olhe as duas fases lado a lado.
6. Rode `uv run python scripts/pacotes_pintados.py chefes` e olhe a vitrine e a luta (abaixo).
7. **Registre a pintura** em `pedidos.json`: o pedido, a semente e de onde ela partiu.
8. Rode `uv run -q pytest -q tests/test_petmonsters.py tests/test_scene_bundle.py tests/test_pet_relogio.py`. Eles cobram as poses, os
   pontos, um baú por chefão, um pescoço por filho e o tamanho do corpo.

## A receita de cada um

| Campo | O que diz |
|---|---|
| `celula`, `pe` | o tamanho da célula e onde fica o pé, em pixels da pintura |
| `anda` | como ele se mexe parado: `anda` (respira), `voa` (bate a asa e flutua) ou `ondula` (estica devagar) |
| `base` | a metade da largura da sombra no chão. Zero é de quem traz a própria poça |
| `pontos` | os lugares marcados em cada pose, a partir do pé: a boca, o ferrão, o núcleo, a relíquia. Um raio opcional no fim |
| `furia` | as cores que trocam quando ele se enfurece |
| `apaga` | as cores que trocam com a luz apagada (a lanterna do Devorador) |
| `veste` | as cores que tomam o elemento do lugar (só a Gosmatriz) |
| `bolsas` | as linhas a mais da folha: `m`, com a bolsa pequena aberta, e `v`, com as duas (só a Gosmatriz) |

O ponto novo vale para todas as poses. Quem desenha pede por nome: `petChiefs.at('kraken', 'sifao', { atk: 2 })`.

## No campo

- **O pixel é o da pintura.** O efeito por código anda em meia unidade. Use `petChiefs.dot` e `petChiefs.ball`. O bloco de uma
  unidade fica com o dobro do tamanho e destoa.
- **O golpe sai do ponto.** `petChiefs.muzzle` dá a boca, o ferrão ou o punho, na pose em que ele solta.
- **O acerto clareia, e não apaga.** O clarão vai a 45% por cima da pintura.
- **O corpo é grande, e o bichinho não pode sumir.** Quem está na frente aparece inteiro. Quem está atrás aparece em vulto, por cima,
  com a beira clara (dourada no seu): `petGhost`.
- **Na Reunião, os três se afastam só no desenho** (`petReuApart`). O lugar de cada um na regra não muda. As barrinhas se empilham.
- **Quem desce para o chão abre uma cova** (`petChiefs.sink`): o Kraken, o Escorpião-rei, o Devorador, o Sapo-rei e a Rainha.
- **Com "reduzir movimento"**, a pose muda e o corpo não balança.

## O que aprendemos pintando

- **O guia em cor chapada manda mais que o texto.** Quando a forma ou a contagem importa (doze pontas, três pescoços), desenhe o
  esboço por código e peça para terminar a pintura.
- **Uma referência só guarda a geometria.** "A mesma imagem. A única mudança: …" mantém o lugar e o tamanho de tudo. Com duas
  referências, o desenho escorrega.
- **O que some do desenho volta no pedido.** Se a pose perdeu a cicatriz ou a craca, escreva que ela continua ali.
- **A passagem entre duas peles precisa das manchas no guia.** Pedir com palavras deu uma emenda reta.
- **Às vezes o guia ganha da repintura.** O pescoço deformado por código, reduzido para a grade, ficou melhor em seis das doze
  cabeças caídas.
- **A cor pequena se perde na paleta.** As joias da roda ficam fora da conta de cores.
- **As poses de um chefão precisam da mesma cor.** Cada pintura sai um pouco mais fria ou mais escura que a outra, e andando isso pisca.
  Compare cada pose com a parada só onde as duas têm a mesma matéria, e puxe a que fugiu.
- **O estrago do ferido vale nas cinco poses.** Uma bolsa que só estoura na parada enche e esvazia andando.
- **Cortar um pedaço solto pode levar o contorno junto.** Tirar a chama da boca do Dragão deixou o focinho reto. Olhe a borda do corte
  de perto.
- **Pintura clara em fundo claro some no corte.** A pele da Gosmatriz é quase da cor do fundo, e o pescoço dela saiu furado. Feche a
  máscara pelo contorno e olhe a folha em cima de um fundo escuro.
- **Um sinal, um sentido.** A lanterna apagada do Devorador quer dizer que ninguém o acerta. Cansado, que é a hora de bater, ela só
  fraqueja. Antes de apagar, abrir ou acender alguma coisa, veja o que aquilo já quer dizer na luta.
- **As cores da fúria são só do que muda.** Retoque que usa uma delas noutro lugar do corpo acende ali quando ele se enfurece.

## Conferir

Com o servidor de teste no ar ([qa.md](qa.md)) e um bichinho nascido:

```bash
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte chefoes    # as poses, a fúria, o ferido e a relíquia
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte rainha     # cada cabeça na frente, os humores e o ninho
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte baus       # cada baú, com o selo e a medalha
uv run -q --with playwright python scripts/bichinho_vitrine.py "$SCRATCH/qa" --parte golpes     # o golpe, no covil e na Reunião
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" praia --golpe tinta        # a luta de verdade, do preparo ao estouro
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" bosque --momento           # o momento, do aviso à janela
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" cidadela --tipo rainha --cabecas grifo,kraken,ent --fase 2
uv run -q --with playwright python scripts/qa_chefao.py "$SCRATCH/qa" praca --tipo reuniao --segundos 3,8,14,20
```

O que olhar:

- Ele se acha no chão do lugar dele, de dia e de noite (`--noite`).
- O preparo, o golpe e o cansaço têm silhuetas diferentes em preto.
- O golpe sai da boca, do ferrão ou do punho que está à vista, nos dois lados.
- Dá para achar o seu bichinho com ele atrás do corpo.
- A cabeça da fase é a primeira coisa que se lê na Rainha.
- O baú se reconhece no pino do mapa e na ficha, no celular de 320 px.
- Com "reduzir movimento" (`--calmo`), a luta continua dizendo quem prepara, quem bate e quem cansou.

## A origem da pintura

Está em [docs/cenas/README.md](cenas/README.md#os-chefões): o modelo, a licença, as referências e o que foi retocado. Nenhum desenho
de outro jogo entra no gerador nem no repositório. A Tiamat foi só conversa.

## O relógio

O app do Amazfit tem a arte dele, tirada da página. Mexeu num chefão, num golpe ou num baú? Rode `scripts/relogio_arte.py` e
`scripts/relogio_golpes.py`. `tests/test_pet_relogio.py` cobra os dois.
