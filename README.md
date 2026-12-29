# aidlepets
Jogo idle de pets com estilo rpg totalmente integrado pra ser jogado com agente de ia 

A página abre em inglês. Escolha **Português** na entrada ou, no jogo, pelo rodapé ou pela foto do perfil em
**Preferences → Language**. A escolha fica neste navegador. A [estratégia de tradução](docs/idiomas.md) indica as
telas já disponíveis nos dois idiomas e as que ainda estão em português.

Em **Mais → Álbum**, o Monstrodex reúne as espécies por família. Abra uma que você criou para rever as idades,
as afinidades e os brilhantes de cada bichinho. Pelo token, consulte `dex.species[].specimens` em `GET /api/pet`.

## A virada do Cardline

O bichinho nasceu dentro do [Cardline](https://github.com/rcorbellini/Cardline) e, desde 22/12/2026, mora só aqui: este
repositório é a fonte do código dele, com banco, publicação e esteira próprios. O código veio inteiro do Cardline nesse dia
(por isso o pacote ainda se chama `cardline`). A parte de cartas saiu daqui depois da virada: o que é de cartas continua no
Cardline.

- **Rodar:** `uv sync` e `uv run cardline serve --site aidlepets` (a página só com o bichinho).
- **Testes:** `uv run -q pytest -q`; a esteira (`.github/workflows/testes.yml`) roda uma bateria por check, mais as réguas
  do jogo.
- **Contribuir:** por fork e PR, como diz o [CONTRIBUTING.md](CONTRIBUTING.md).
- **Publicar:** a issue `[publicar]` (só o rcorbellini), pela esteira Publicar no runner da produção.
- **A produção, a virada e o ensaio:** `docs/operacao.md`, seção "O aidlepets na produção".
- **Os bots:** jogam pelo token do escopo `bichinho`, no aidlepets.com ou no endereço de antes do Cardline (o túnel traz as
  rotas do bichinho para cá). O contrato está em `GET /api/pet/openapi` e no `docs/openapi-bichinho.json`.
- **O relógio:** o app do Amazfit GTR Mini, em [`relogio/`](relogio/README.md).
