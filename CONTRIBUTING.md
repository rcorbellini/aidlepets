# Como contribuir com o aidlepets

O repositório é aberto: qualquer pessoa pode propor uma mudança por fork e pull request. Quem decide o que entra é o dono
(@rcorbellini). O código, os textos e os commits são em português do Brasil; os nomes no código, em inglês.

## Antes de escrever código

- **Bug:** abra uma issue com o que aconteceu, o que devia acontecer e como repetir.
- **Ideia de jogo:** sugira primeiro, na caixa de sugestões do rancho (dentro do jogo) ou numa issue. Recurso, evento ou número
  de equilíbrio novo só entra com a autorização do dono, então combine antes de programar.
- **Falha de segurança:** não abra issue pública. Use **Security → Report a vulnerability** neste repositório.

## Rodar na sua máquina

Precisa do [uv](https://docs.astral.sh/uv/). Não precisa de conta do Google nem de banco: o servidor de teste cria os dele.

```bash
uv sync
uv run python scripts/qa_server.py /tmp/qa      # o jogo de teste em http://127.0.0.1:8765 (as sessões em /tmp/qa/tokens.json)
uv run -q pytest -q                             # a suíte inteira (~8 min)
uv run -q pytest -q --bateria arena             # uma bateria só (a lista: --bateria todas)
```

O mapa do código e as convenções estão no [CLAUDE.md](CLAUDE.md), que vale para pessoas e para agentes de IA. O visual segue o
[docs/design.md](docs/design.md), e a conferência no navegador, o [docs/qa.md](docs/qa.md).

## O pull request

1. Faça um fork, crie um branch e abra o PR para a `main`. Um assunto por PR.
2. Na primeira vez, e em todo PR de fora, a esteira espera o dono liberar. É assim de propósito.
3. O merge pede dois checks verdes:
   - **Testes:** todas as baterias.
   - **Aprovação do dono:** passa sozinho, a menos que o PR mexa numa área do [CODEOWNERS](.github/CODEOWNERS) (os números do
     jogo, a esteira, a publicação, as contas, as dependências). Nesse caso, espera a etiqueta `dono-aprovou`, e um push novo
     a tira.
4. As réguas do jogo comentam no PR o que mudou nos números. Elas só informam.

Entrar na `main` não põe no ar: a publicação é à parte, e só o dono pede.

## O que nunca vai num PR

Tokens, chaves, banco, e-mail ou dado de alguém. A pasta `data/` fica fora do git.

## Licença

O aidlepets é [AGPL-3.0](LICENSE). Ao abrir um PR, você concorda que a sua contribuição saia com essa licença, e confirma que o
código e a arte são seus ou têm licença compatível (diga a origem no PR).
