# aidlepets: como trabalhar neste repositório

O aidlepets é o jogo do bichinho saindo do Cardline (rcorbellini/Cardline). Responda em português do Brasil.

- **Durante a virada, a fonte é a main do Cardline.** Os arquivos que casam com `.github/sincronia/caminhos.txt` chegam pela
  sincronia (`.github/workflows/sincronizar-cardline.yml`, de hora em hora, num PR do ramo `sincronia/cardline`). Mudança no
  bichinho se faz no Cardline, seguindo o `CLAUDE.md` de lá; aqui ela seria desfeita pelo próximo PR da sincronia.
- **A esteira é a do Cardline** (`.github/workflows/testes.yml`), sobre a montagem: o núcleo do Cardline no commit de
  `.github/sincronia/cardline.ref` com os pets daqui por cima (`.github/actions/montar`, `.github/sincronia/montar.py`). Para
  rodar na máquina: `python3 .github/sincronia/montar.py --nucleo CLONE_DO_CARDLINE --pets . --saida /tmp/montagem`, e na
  montagem `uv sync` e `uv run python scripts/ci/bateria.py contrato`.
- **Só daqui:** o README, a licença, este arquivo e o `.github/` (a esteira, as actions e a sincronia). A sincronia não toca neles.
  Quando a esteira do Cardline muda, o PR da sincronia avisa: leve a mudança para os workflows daqui e o `esteira-cardline.tree`
  sobe junto no PR.
- Módulo novo do bichinho no Cardline que não casa com as regras? Acrescente a regra em `caminhos.txt`.
