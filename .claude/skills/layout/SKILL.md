---
name: layout
description: Use ao mexer no visual da página do aidlepets (cardline/web: app.css, campo.css, index.html ou o HTML que o app.js monta), seja tela nova, botão, formulário, lista, detalhe, gráfico, tabela ou imagem. Traz as regras do estilo caderno de campo, as armadilhas que já quebraram o layout e a conferência no navegador.
---

# Mexer no layout do aidlepets sem quebrar o caderno de campo

1. **Leia `docs/design.md` antes de escrever CSS ou HTML:** os princípios e a seção do componente que vai mudar. Ele
   registra o que o dono já decidiu e o porquê, por exemplo:
   - a cor do destaque só na ação principal;
   - opção marcada sem cor (vira tinta);
   - o contorno grosso é sombra, nunca borda (a cena do bichinho mede o pai);
   - a letra pixel só em título, nome e rótulo curto;
   - a raridade é a carta cheia (`.prar`: o desenho grande na janela com a cor dela, a placa de papel embaixo e o contorno
     de pixel inteiro), nunca uma faixa ou linha de cor numa borda só, o degradê transparente ou o brilho borrado;
   - chip é etiqueta (canto de 4 a 5 px, contorno de tinta), nunca pílula redonda; cartão dentro de painel é folha
     colada (contorno inteiro, sombra dura); o bloqueado é hachurado, nunca tracejado;
   - nada de seletor solto (`h1`, `button`): a página de entrada não usa o caderno e não pode mudar;
   - legenda curta;
   - tabelas que viram lista no celular;
   - fotos sem moldura branca.
2. **Reaproveite os padrões que já existem** antes de criar um novo:
   - `.btn`, `.btn.ghost`, `.linkbtn`;
   - `kv()` e `kvHead()` nos detalhes;
   - `timeChart()` e `areaUnder()` nos gráficos;
   - `class="stack"` nas tabelas largas;
   - `sealedImg()` nas fotos de selado;
   - os tokens do `campo.css` (`--ink`, `--sheet`, `--press`, `--fill`) em superfície e botão novos.

   As convenções do código estão em `cardline/web/CLAUDE.md`.
3. **Confira no navegador** (o servidor de teste está em `docs/qa.md`):

   ```bash
   uv run python scripts/qa_server.py "$SCRATCH/qa" --cartas 10,pkm-sv03.5 > "$SCRATCH/qa.log" 2>&1 &
   uv run -q --with playwright python scripts/qa_shots.py "$SCRATCH/qa" "#/inicio/bichinho" --nome bichinho
   ```

   - O padrão são 390 e 320 px e 1200 px, nos temas escuro e claro; a aba do bichinho também em 1600 ou 1920 px (as
     três colunas). "ROLA DE LADO" na saída é defeito. Olhe as
     capturas com a ferramenta de leitura.
   - Listas, Estatísticas, redes e negociações precisam de volume real. Use a cópia local (`scripts/qa_copia.py`),
     só para olhar, e apague a pasta no fim.
   - Se a tela também aparece no perfil de outra pessoa, confira com `--conta friend` e a rota `/@dono#/...`.
4. **Faça o checklist do fim do `docs/design.md`.** Se a mudança cria um padrão novo, corrige uma armadilha ou vem de
   uma pesquisa nova (cite a fonte), atualize o `docs/design.md` no mesmo commit. É isso que impede a próxima sessão
   de desfazer o trabalho.
5. **Na resposta, diga o que a captura não mostra** (o toque no celular, o `hover`) e peça ao dono para conferir no
   aparelho.
