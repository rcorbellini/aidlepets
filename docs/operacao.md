# Operação

Como publicar uma mudança no servidor de verdade e cuidar dele. O aidlepets é um serviço de usuário do systemd
(`deploy/aidlepets.service`, porta 8001) no mesmo PC do Cardline, atrás do túnel do Cloudflare de lá (veja "O aidlepets
na produção"). O que é específico deste PC (endereços, contas) fica em `CLAUDE.local.md`.

## Publicar uma mudança

1. **Escreva o changelog no PR**, no campo "Para o changelog" (23/12/2026, pedido do dono): as mudanças que quem usa vai
   perceber, uma por linha, com `Novo:`, `Mudou:` ou `Consertado:`; ou `nada`. O check "Changelog" confere, e a publicação
   junta os campos. O [bichinho-changelog.json](../cardline/web/bichinho-changelog.json) do git é o histórico até
   23/12/2026: não o edite mais.
2. **Testes passando e o código no git:** os do que mudou aqui, depois o commit no branch, o `git push` e o PR, que roda a suíte inteira. A
   publicação é sempre de um commit que já está na `origin/main` (o merge do PR): confira com
   `git merge-base --is-ancestor <commit> origin/main` antes de preparar a cópia. Branch, commit local e `main` local à
   frente da do GitHub não se publicam (21/12/2026, o dono: o projeto caminha para inner source). Na instalação com
   versão isolada, prepare a cópia do commit conforme `CLAUDE.local.md`.
   **Teste pelo token e revise o contrato das automações.** Toda função nova ou alterada do Bichinho que a página oferece
   ao jogador também precisa estar disponível pelo token do escopo `bichinho`. Use rotas `/api/pet/…` para funções
   novas. Exercite as operações com `Authorization: Bearer`, sem cookie de sessão. Documente as rotas, entradas e
   respostas no OpenAPI servido em `GET /api/pet/openapi`:

   ```bash
   uv run python scripts/openapi_bichinho.py --conferir
   ```

   Mudou alguma rota do bichinho ou do sino, um corpo, uma ação do `/api/pet/act`, um número do boletim ou o jeito de
   jogar? Mesmo com o `--conferir` em dia, leia o texto de `cardline/petopenapi.py` (`INTRO`, `GUIDE`, `ACTIONS`,
   `REPORT_FIELDS`) e corrija o que ficou falso (um limite, um preço, um formato de `arg`). Depois rode
   `scripts/openapi_bichinho.py` e commite o `docs/openapi-bichinho.json` junto. A versão, por onde o programa sabe que
   precisa reler o contrato, sai na publicação. Os testes já barram rota sem texto, ação fora do catálogo e o arquivo velho; o texto
   certo, só a revisão garante.
   **Revise o manual do jogador** (Mais → Manual na página, `GET /api/pet/manual` para os programas):

   ```bash
   uv run python scripts/manual_bichinho.py --conferir
   ```

   Ele lista, por seção, os commits deste branch nos módulos do bichinho. Leia cada seção apontada: os números vêm das constantes e se acertam sozinhos, mas a regra
   descrita em palavras não (um limite novo, um sistema que mudou de jeito, uma ação nova). Corrija o que ficou falso,
   rode `scripts/manual_bichinho.py` e commite o `docs/manual-bichinho.md` junto. Mecânica nova que um jogador precisa saber ganha texto na seção dela.
3. **Mudou o `SCHEMA_VERSION`?** Faça o backup antes de reiniciar, pela API de backup do SQLite (copiar o arquivo
   com o servidor no ar pode pegar o banco pela metade):

   ```bash
   uv run python -c "
   import sqlite3
   src = sqlite3.connect('data/cardline.db'); dst = sqlite3.connect('data/cardline-antes-v16.db')  # a versão nova
   src.backup(dst); dst.close()
   chk = sqlite3.connect('file:data/cardline-antes-v16.db?mode=ro', uri=True)
   print(chk.execute('PRAGMA user_version').fetchone()[0], chk.execute('PRAGMA integrity_check').fetchone()[0])"
   ```

4. **Reinicie e confira:**

   ```bash
   systemctl --user restart aidlepets && sleep 5 && systemctl --user is-active aidlepets
   curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8001/
   ```

   A migração roda na subida. Para conferir: `PRAGMA user_version` igual ao novo `SCHEMA_VERSION`.
5. **Confira o que mudou, ao vivo** (abaixo). Abra **Bichinho → Mais → Changelog** e confira a entrada da publicação.
   Se der errado, veja o `data/servidor.log`.

Se o serviço lê a pasta de trabalho, uma mudança só em `app.js`, `app.css` ou `index.html` aparece sem reiniciar.
O HTML é `no-cache` e pede o CSS e o JS por um endereço com a versão do arquivo. Na instalação isolada, reinicie
depois de apontar para a cópia nova do commit. Logos e ícones (`/brand/`, `icon-*.png`) ficam um dia em cache.

## Publicar pela issue

Na instalação isolada, os passos 3 e 4 acima (a cópia do commit, a validação dos testes e do contrato, a fila, o backup do esquema
e o reinício) estão em `deploy/publicar.sh`. A esteira "Publicar" (`.github/workflows/publicar.yml`) roda esse script
com o último commit da main quando o rcorbellini abre uma issue com o título começando por `[publicar]` (ou com a
etiqueta `publicar`). Depois ela comenta o resultado na issue e a fecha. O corpo da issue não é lido.

- **Quem pode:** só o rcorbellini. Uma issue de publicação aberta por outra conta falha no primeiro job, que roda numa
  máquina do GitHub, e o runner da produção nem é acionado.
- **O runner:** `~/actions-runner-cardline`, com o label `cardline-deploy`, como serviço de usuário
  (`deploy/github-runner.service`; `systemctl --user status github-runner`). Só essa esteira roda nele, e quem garante
  é a trava `deploy/runner-guard.sh` (pedido do dono, 21/12/2026): antes de cada job, o runner a roda, e ela só deixa
  passar a esteira `publicar.yml` da main, pelo evento da issue. Qualquer outra (um branch de sessão ou um PR de fork com
  `runs-on: self-hosted`) falha antes do primeiro passo. Instale a trava fora da pasta do runner e do repositório
  (`install -D -m 0555 deploy/runner-guard.sh ~/.config/cardline/runner-guard.sh`), copie o serviço de novo e reinicie o
  runner; confira com `deploy/runner-guard.sh --conferir` e uma publicação. Cada publicação confere a trava instalada
  contra a da main e avisa na issue quando ela falta ou ficou para trás. O teste `tests/test_ci_seguranca.py` confere que nenhuma outra esteira pede o runner,
  e a pasta `deploy/` é área do dono no CODEOWNERS (o check "Aprovação do dono" pede a etiqueta).
- **Testes da publicação:** no PR, a bateria de evento e chefões roda em quatro partes. O check Testes reúne todas
  as partes e as demais baterias. Na publicação pela issue, antes da troca, a esteira procura o check Testes do push
  na main para o SHA exato do checkout. Espera até dez minutos se estiver rodando. Se passou, confere as dependências
  da casa pelo lock e o OpenAPI na cópia; se falhou, interrompe a publicação. Sem confirmação (por exemplo, um push
  cancelado), roda a suíte inteira na cópia. A publicação manual e o ensaio também rodam a suíte inteira.
- **Na mão:** `deploy/publicar.sh <commit> --ensaio` faz a cópia, os testes, a fila e o esquema numa pasta temporária,
  sem trocar nada. Sem `--ensaio`, publica.
- **Se falhar depois da troca,** o script volta para a cópia anterior e a issue diz em que versão a produção ficou.
- **A versão** (pedido do dono, 22/12/2026): todo PR para a main e toda issue entram na milestone aberta (`v1`, `v2`…,
  pela esteira "Versão aberta", `.github/workflows/milestone.yml`). Quando a publicação troca o que está no ar, o job
  "Fechar a versão" monta a release com o nome da milestone, apontada para o commit publicado, com os PRs juntados que
  estão nele e as issues feitas; passa o que ficou aberto (e o PR juntado depois do commit publicado) para a próxima
  milestone, que ele abre, e fecha a atual (`scripts/ci/versao.py`). "Nada a publicar" e publicação que falhou não fecham
  a versão. Se o job falhar, a publicação vale do mesmo jeito, a issue avisa e a milestone segue aberta; dá para rodar na
  mão com `scripts/ci/versao.py <commit>` (`--ensaio` mostra antes o que faria).
- **O changelog e as versões** (pedido do dono, 23/12/2026): a esteira lê o campo "Para o changelog" de cada PR juntado
  (`scripts/ci/changelog.py`), e o `deploy/publicar.sh` grava na cópia, depois da suíte, o changelog com os PRs que nenhuma
  publicação levou ainda e as versões do manual, do contrato e do equilíbrio (`scripts/ci/carimbar.py`, em
  `cardline/versoes.json`). Cada versão só muda se o texto ou a fotografia dos números mudou contra a cópia no ar. A main não
  muda, e lá a versão é `main`. O PR sem o campo, ou editado depois do merge por quem não é o dono, fica de fora, e a issue
  avisa. Publicar na mão, sem o `AIDLEPETS_MUDANCAS`, deixa os PRs para o changelog da próxima.
- **As dependências:** a cópia usa o `.venv` de `~/aidlepets`. Se o `uv.lock` mudou, rode `git pull --ff-only` e `uv sync`
  em `~/aidlepets` antes de pedir a publicação. A conferência das dependências ou a suíte da cópia acusa um pacote faltando.

## O aidlepets na produção

O aidlepets roda no mesmo PC do Cardline, com casa, banco, versão e publicação próprios. Onde o resto deste documento fala
do cardline (o serviço, a porta 8000, `~/cardline-releases`), no aidlepets vale:

| O quê | No aidlepets |
|---|---|
| A casa (o `data/`, o banco, a `.venv`) | `~/aidlepets` (um clone deste repositório: a `main`, só com `git pull --ff-only`) |
| O serviço | `deploy/aidlepets.service` (`systemctl --user … aidlepets`), porta 8001, log em `~/aidlepets/data/servidor.log` |
| As versões | `~/aidlepets-releases/<commit>`, apontadas pelo drop-in `~/.config/systemd/user/aidlepets.service.d/isolated-release.conf` |
| Publicar | a issue `[publicar]` deste repositório (`.github/workflows/publicar.yml`), no runner `aidlepets-deploy` (`deploy/publicar.sh`) |
| O runner | `~/actions-runner-aidlepets`, serviço `github-runner-aidlepets` (`deploy/github-runner.service`), trava em `~/.config/aidlepets/runner-guard.sh` |
| O túnel | o mesmo do Cardline (o `~/.cloudflared/config.yml` e o modelo `deploy/cloudflared.yml` de lá): o aidlepets.com e as rotas do bichinho no endereço do Cardline vão para a 8001 |

### Instalar (uma vez, antes da virada)

```
git clone https://github.com/rcorbellini/aidlepets ~/aidlepets && cd ~/aidlepets && uv sync
mkdir -p data ~/.config/systemd/user/aidlepets.service.d
cp deploy/aidlepets.service ~/.config/systemd/user/
printf '[Service]\nEnvironment=PYTHONPATH=%s\n' "$HOME/aidlepets" > ~/.config/systemd/user/aidlepets.service.d/isolated-release.conf
```

O runner: registre um runner self-hosted em rcorbellini/aidlepets na pasta `~/actions-runner-aidlepets` com
`./config.sh --labels aidlepets-deploy`, instale a trava (`install -D -m 0555 deploy/runner-guard.sh
~/.config/aidlepets/runner-guard.sh`), copie `deploy/github-runner.service` para
`~/.config/systemd/user/github-runner-aidlepets.service` e ligue com `systemctl --user enable --now github-runner-aidlepets`.
Confira com `deploy/runner-guard.sh --conferir`.

O `~/aidlepets/data/config.toml`: `aidlepets_url = "https://aidlepets.com"`, o `admin_email` e o `allowed_emails` do Cardline.

### O ensaio (numa cópia, sem tocar na produção)

O `--ensaio` sobe o aidlepets sem a agenda (a Ruptura, a Reunião, a varredura e a arena não andam) e sem mandar avisos para
os celulares, porque a cópia leva as inscrições de verdade. Numa pasta de ensaio com a cópia do banco:

```
mkdir -p /tmp/ensaio-aidlepets/data
cd ~/aidlepets && uv run python -c "import sqlite3,sys; sqlite3.connect(sys.argv[1]).backup(sqlite3.connect(sys.argv[2]))" \
  ~/cardline/data/cardline.db /tmp/ensaio-aidlepets/data/cardline.db
mkdir -p /tmp/ensaio-aidlepets/data/cache && cp -al ~/cardline/data/cache/images /tmp/ensaio-aidlepets/data/cache/
cd ~/aidlepets && CARDLINE_HOME=/tmp/ensaio-aidlepets uv run cardline serve --site aidlepets --ensaio --port 8011
```

Confira em `http://127.0.0.1:8011`: a página do bichinho, um token de bot (`curl -H "Authorization: Bearer …"
http://127.0.0.1:8011/api/pet`) e o esquema do banco subindo uma vez. Apague a pasta no fim.

### A virada (uma vez, com a fila do Cardline vazia)

A ordem importa: nenhuma ação no bichinho pode chegar ao banco do Cardline depois da cópia, senão ela se perde.

1. **Pausar os bots** do PC (as contas tanque, arcano e golpe), que chamam `http://127.0.0.1:8000` direto, sem passar pelo
   túnel: pause o agendamento deles até o passo 7.
2. **Parar o bichinho no Cardline:** no `~/cardline/data/config.toml`, `pets_on_aidlepets = true` e
   `systemctl --user restart cardline`. A agenda do bichinho para lá, e a aba some da página. As rotas `/api/pet…` do
   Cardline ainda aceitam ações (até o PR que tira o bichinho de lá), então o passo seguinte vem antes da cópia.
3. **O túnel:** no `~/.cloudflared/config.yml`, as regras do modelo `deploy/cloudflared.yml` do Cardline (o aidlepets.com
   e as rotas do bichinho no endereço do Cardline vão para a 8001), e `systemctl --user restart cloudflared`. Até o passo 5,
   essas rotas respondem erro: é a janela da virada.
4. **A cópia definitiva**, com nada mais gravando no bichinho do Cardline:
   ```
   cd ~/aidlepets && uv run python -c "import sqlite3,sys; sqlite3.connect(sys.argv[1]).backup(sqlite3.connect(sys.argv[2]))" \
     ~/cardline/data/cardline.db ~/aidlepets/data/cardline.db   # o backup do sqlite, sem o comando sqlite3 (não está no PC)
   cp -r ~/cardline/data/google ~/cardline/data/push ~/aidlepets/data/   # o login do Google e a chave dos avisos (se existirem)
   mkdir -p ~/aidlepets/data/cache && cp -al ~/cardline/data/cache/images ~/aidlepets/data/cache/   # as imagens das cartas (a cor dos bichinhos), por hardlink
   cp -r ~/cardline/data/fotos ~/aidlepets/data/                 # as fotos de perfil enviadas (se existir)
   ```
5. **Subir o aidlepets:** `systemctl --user daemon-reload && systemctl --user enable --now aidlepets`. Confira
   `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8001/` (200), o esquema, `https://aidlepets.com/` e um bot pelo
   `https://cardline.com.br/api/pet`.
6. **Publicar daqui:** abra a issue `[publicar]` neste repositório; ela troca o drop-in para `~/aidlepets-releases/<commit>`.
7. **Os bots de volta**, apontando para o aidlepets: `http://127.0.0.1:8001` no PC, ou `https://aidlepets.com` (o sino
   `/api/notifications` com os avisos do bichinho só existe aqui; no cardline.com.br ele é o do Cardline). Os programas de
   fora (8 contas com token) leem o contrato novo em `https://aidlepets.com/api/pet/openapi`, que já aponta para cá.

O que fica valendo depois da cópia: as contas e os tokens são os do aidlepets. Um token do bichinho se cria e se revoga no
aidlepets. **Até o PR que tira o bichinho do Cardline entrar, o menu de tokens do Cardline continua na página dele, e
revogar um token lá não revoga aqui**: revogue no aidlepets. Conta nova entra pelo Google no aidlepets e é a mesma pessoa pelo
e-mail. Excluir a conta num site não apaga no outro (a política de privacidade diz isso). As tabelas do bichinho no banco do
Cardline ficam paradas até o dono decidir apagá-las, com backup antes.

## Conferir ao vivo com uma sessão temporária

Para chamar a API como uma conta sem passar pelo Google, crie uma sessão, use e **apague no fim**:

```python
import json, urllib.request
from cardline import auth, db
from cardline.config import load_settings

s = load_settings()
con = db.connect(s.db_path)
token = auth.new_session(con, auth.admin(con, s, create=False).id)
try:
    req = urllib.request.Request("http://127.0.0.1:8001/api/auth/me", headers={"Cookie": f"{auth.COOKIE}={token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print(json.load(r)["user"]["handle"])
finally:
    auth.end_session(con, token)
```

- Fale com `127.0.0.1:8001`, não com o domínio: o Cloudflare responde 403 ao user agent do `urllib`. Para o
  domínio, use `curl`.
- Para ver um redirecionamento sem segui-lo, use um `HTTPRedirectHandler` que devolve `None`.
- Não imprima e-mails nem tokens na saída.

## Restaurar um backup

1. Pare o serviço: `systemctl --user stop aidlepets`.
2. Guarde o banco atual com outro nome, junto com o `cardline.db-wal` e o `cardline.db-shm`, se existirem: eles
   fazem parte do banco.
3. Copie o backup para `data/cardline.db`, sem `-wal` nem `-shm` ao lado.
4. Suba o serviço de novo.

Código mais novo que o backup migra o banco de novo na subida. Código mais velho que o banco recusa abrir ("é de
uma versão mais nova do cardline").

## O dia a dia

- **Logs:** os do servidor em `data/servidor.log`.
- **A fila do `deploy/publicar.sh`:** ele ainda confere as tabelas `runs` e `jobs` antes de trocar a versão, como no
  cardline. No aidlepets nada as escreve, então a espera passa na hora.

## Problemas comuns

| Sintoma | Causa e saída |
|---|---|
| A publicação parou: "o commit não abre com a configuração da produção" | O servidor lê o `cardline.toml` e o `data/config.toml` da casa (`~/aidlepets`), não os da cópia, e recusa chave que o código não conhece. Atualize a casa (`git -C ~/aidlepets pull --ff-only`), tire do `data/config.toml` as chaves que saíram e abra outra issue `[publicar]`. Nada foi trocado |
| A luta do chefão ou da Reunião não acompanha quem chega | A página escuta `GET /api/pet/ao-vivo` (SSE). Pelo túnel, a conexão fica aberta: o servidor manda um comentário a cada 25 s (o Cloudflare corta a conexão parada em 100 s) e fecha em 10 min, e o navegador volta sozinho. Confira com `curl -N` numa sessão temporária: chega `event: luta` na hora. Sem SSE, a página ainda busca a luta no fim de cada rodada. A versão de cada lugar fica na memória do servidor: depois de reiniciar, ela volta do zero e a página só busca de novo. |

### Saúde do SQLite

Em produção, procure `sqlite_health` em `data/servidor.log` a cada dez voltas da agenda
(cerca de cinco minutos). O resumo traz o tamanho lógico do banco, as páginas livres em bytes,
o tamanho do arquivo WAL e a quantidade, média, máximo e aberturas de pelo menos 100 ms
desde o resumo anterior. O tamanho do WAL sozinho não mede a fila de gravações.
`sqlite_error` mostra horário, etapa e código do SQLite, sem parâmetros ou texto SQL.
Uma falha de abertura na agenda pode aparecer nas duas etapas. Não some as duas como incidentes distintos.

Para medir as tabelas e seus índices, rode `uv run python scripts/saude_banco.py`.
Use `--integridade` fora do pico para conferir também as árvores e chaves estrangeiras.
O relatório usa SQLite com dbstat e abre só para leitura. Uma leitura demorada pode reter páginas no WAL.
Para tabelas ou índices novos, suba a versão do esquema. Uma conexão na versão atual já não repassa o DDL.

#### Quem segura a escrita

O resumo de cinco minutos inclui as transações encerradas (`transactions`), as de pelo menos
100 ms (`held_100ms`), a maior duração (`max_held_ms`), as falhas de disputa (`busy`) e a origem
da transação em curso (`writer`, `held_ms`). Use os eventos com horário para cruzar uma ocorrência.

- `sqlite_wait` indica onde a operação falhou (`site`) e a transação observada no processo no instante
  do erro (`writer`). `wait_ms` inclui a execução do comando. Um escritor externo não aparece aqui.
- `sqlite_slow` indica uma operação de escrita que levou pelo menos 100 ms, incluindo espera.
- `sqlite_transaction` registra as transações longas e as que chegaram ao fechamento da conexão
  sem commit ou rollback explícito. O tempo começa ao retornar a primeira escrita ou BEGIN IMMEDIATE.
  O endereço no código é o módulo, a função e a linha. Não se registra o texto SQL nem seus valores.

O diagnóstico cobre execute, executemany e executescript da conexão do jogo. Não mede comandos de
cursores avulsos, nem outras aplicações. Os contadores são do processo. Uma falha pode aparecer
também em sqlite_error e no traceback. Conte uma vez por sqlite_wait.

### Observação da API por 72 horas

A primeira inicialização fora de `--ensaio` cria `data/observacao-72h.inicio`. A data desse arquivo
fixa a janela, inclusive entre publicações. Não o remova. O evento `trial_window` informa o fim em
segundos Unix. O servidor descarta o arquivo de amostras sete dias após o início, na próxima
verificação (a cada cinco segundos enquanto estiver no ar). O marcador fica para não reiniciar a coleta.

Rode `uv run python scripts/observacao_api.py --detalhar` antes do descarte. O arquivo local
`data/observacao-72h.jsonl` traz horário de entrada, método, molde da rota (ou ? antes do roteamento),
origem, código temporário da conta, tempo até os cabeçalhos em ms, status e motivos simulados.
Os picos usam segundos e minutos de relógio. Erros incluem 4xx e 5xx. O SSE entra ao fechar.
O código da conta e os saldos mudam a cada reinício. A sessão e os tokens da mesma pessoa compartilham
o saldo. A conta visitada não paga pelo visitante. Rotas públicas e recusas sem identidade entram
como anônimas pelo endereço informado pelo servidor ASGI, que pode agrupar usuários atrás de proxy.
O endereço não sai no log. A fila comporta 8.192 amostras e o arquivo tem teto de 128 MiB.
Confira os eventos `trial_overflow`, `trial_full`, `trial_unavailable` e `trial_write_error` antes de interpretar picos.

Não há bloqueio novo. A simulação usa reposição contínua por minuto e capacidade de rajada de
120/30 para leituras, 60/20 para escritas, 30/10 para cada consulta de bichinho, defesa ou covil,
15/5 para o treinador e 60/20 para anônimos. A quarta conexão simultânea ao vivo também é marcada.
O chat conserva seu limite real. Na análise, separe a página dos tokens para dimensionar a reserva da
página e confira os 429 reais à parte. Não há ativação automática ao final.
