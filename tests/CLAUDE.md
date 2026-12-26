# Testes

`uv run -q pytest -q` roda tudo (~780 testes, ~6 min). Aqui, rode os testes do que mudou e a
bateria `numeros`; a suíte inteira roda no PR, que só junta com ela verde. As partes se cruzam (as contas, os perfis, o
bichinho e o contrato dos bots), então leia o check que falhar mesmo quando ele parece de outra área.

## Como os testes entram

- **Por padrão, toda requisição entra como o administrador.** O `conftest.py` troca `auth.request_user` e o que foi
  criado sem dono fica com ele.
- **Testes de contas** (entrar, perfis, exclusão, redirecionamento para o `@nome`) marcam o arquivo com
  `pytestmark = pytest.mark.contas` e usam sessões de verdade. Para entrar como uma conta:
  `client.cookies.set(auth.COOKIE, auth.new_session(con, user.id))`.
- Para ter administrador, use `Settings(root=tmp_path, admin_email="dono@teste.dev")` e crie as contas com
  `auth.upsert_user(con, email, nome)`. O endereço sai do primeiro nome (`"Dono Silva"` vira `@dono`).

## Nada de rede

Nos testes, nada sai do PC. O bichinho não chama a rede; o que chamaria (o login do Google, os avisos no celular) se
troca por monkeypatch no próprio teste, como em `test_auth.py` e `test_push.py`.

## Aberturas de teste

O bichinho nasce de uma abertura que já está no banco (as que vieram na cópia do cardline). Nos testes, `tests/runs.py`
grava uma direto: `add_run(con, user_id, status="done")` e `add_cards(con, run_id, user_id, [(card_id, preço)])`, sem
pipeline. Para a cor da arte das cartas, aponte `pet.ART_DIR` para uma pasta com um PNG por carta (`<set>/<id>.png`), como
em `test_pet.py`.

## Estilo

- O nome do teste descreve o comportamento em inglês, como frase:
  `test_the_lair_pays_the_food_of_its_grade`.
- Comentários e mensagens em PT-BR, explicando o porquê da conferência
  (`# o carinho vale uma vez por dia: o segundo não conta`).
- Um teste conta uma história (criar, mudar, conferir o efeito) em vez de dez testes de uma linha.
- Sprites: compare com `numpy`, sem imagem de referência guardada. Para conferir que uma refatoração não mudou o
  desenho, use a comparação pixel a pixel de `docs/qa.md`.
- **Mudou o esquema do banco?** Escreva o teste de migração: crie à mão a tabela antiga com
  `PRAGMA user_version = N-1`, abra com `db.connect` e confira a coluna nova.
- **Teste que falha de vez em quando** é bug de corrida no código (status antes de o resultado ser gravado), não
  motivo para `sleep` maior. Rode o arquivo várias vezes (`for i in 1 2 3 4; do uv run -q pytest -q tests/; done`)
  antes de dar por resolvido.

## As baterias e a fotografia dos números

- **Cada teste cai em uma bateria** (`tests/baterias.py`), pelo arquivo e pelo nome: a esteira do GitHub roda cada uma num check.
  `--bateria NOME` roda uma; `--bateria todas` mostra quantos caem em cada. Teste novo do bichinho com nome claro
  (`test_the_lair_...`, `test_..._arena_...`) cai sozinho na bateria certa; confira com `--bateria todas` que ele não foi
  para "Bichinho: o resto".
- **A fotografia dos números** (`tests/numeros/`): as constantes do balanceamento e da economia, a ficha do lutador das
  builds da régua e o que cada prêmio paga em pontos fixos (`premios.json`, de `scripts/ci/premios.py`). Prêmio novo, ou
  prêmio que passa a depender de algo novo (a parte do dano, o grau, o recorde), ganha o ponto dele no `premios.py`. A lista
  de cada recurso e de cada evento (`recursos.json` e `eventos.json`, de `scripts/ci/catalogo.py`) e o que cada item faz
  no bichinho e o tempo nas barras (`efeitos.json`, de `scripts/ci/efeitos.py`) também ficam lá: recurso ou evento novo só
  entra com a autorização do dono. Recurso guardado num lugar novo (fora dos catálogos e de `petgear.give`/`take`/`flow`)
  ganha a leitura dele no `catalogo.py`. Não edite os JSON à mão: grave com `uv run python scripts/ci/numeros.py --gravar`. A mudança neles pede
  a aprovação do dono.
