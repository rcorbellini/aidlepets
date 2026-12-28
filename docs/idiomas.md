# Idiomas da página

A primeira visita abre em inglês, mesmo com o navegador em português. Para mudar, use **Português** no topo da
entrada, no rodapé do jogo ou na foto do perfil em **Preferences → Language**. Para voltar, escolha **English**.
A preferência vale para esse navegador e endereço, inclusive ao visitar outro rancho. Ela fica no armazenamento local
em `cardline:language` e aceita `en` ou `pt-BR`. Se faltar, estiver inválida ou o navegador impedir a leitura, a página
usa inglês. Se a gravação falhar, a troca ainda vale na página aberta.

A escolha é local. O servidor pode entregar o mesmo HTML para os dois idiomas. O idioma da conta visitada, a chave de
cada ação, as rotas, o token do agente e o relógio de Brasília dos eventos continuam iguais.

## Onde escrever cada texto

- **Texto da interface.** Em `cardline/web/messages.js`, adicione uma chave de `UI_MESSAGES` com a frase inteira em
  inglês e depois em português. Reuse a mesma chave quando o sentido for o mesmo. Use campos nomeados, como
  `{name}`, para poder mudar sua posição na frase. Para singular e plural, escolha a frase com a quantidade original,
  antes de formatar o número.
- **HTML estático.** Escreva a versão inglesa no próprio HTML. Use `data-i18n` no elemento que contém só o texto.
  Para preservar um ícone ou um link dentro do botão, marque apenas um `span`. Atributos usam
  `data-i18n-aria-label`, `data-i18n-title`, `data-i18n-placeholder` ou `data-i18n-content`. A política tem os dois
  artigos completos, com `lang` e `data-language-page`, para preservar os parágrafos e links.
- **Texto montado em JavaScript.** Use `ui(chave, valores)` na renderização. A função devolve texto puro. Use
  `textContent` ou escape a frase com `esc()` ao inserir valores externos em HTML. Use `localizedText` para atualizar
  uma mensagem com campos sem reconstruir o formulário. Para datas, números e listas, use `Intl` com `uiLocale`.
- **Dados do jogo.** Prefira a chave que já vem na resposta, como em `goal.*`. Para os catálogos fechados que o
  servidor ainda envia em português, `gameText` procura o rótulo em `GAME_LABELS` e conserva o original quando
  desconhecido. Os testes comparam esses catálogos com as constantes de Python. Nunca passe por essa função nomes de
  pessoas ou bichinhos, conversas, sugestões ou outras mensagens de jogadores. Um bichinho chamado Rancho continua
  Rancho quando o lugar vira Ranch.
- **Troca na página aberta.** `i18n.js` atualiza o idioma do documento e os elementos marcados, depois emite
  `languagechange`. A entrada e as telas dinâmicas redesenham os dados já recebidos. Preserve rascunhos e o foco,
  principalmente ao criar um token ou assumir um rancho. Recarregar nessa hora perderia o segredo removido do endereço.

## Cobertura e próximas etapas

A primeira etapa cobre entrada, vitrine, acesso e retomada do rancho, preferências, privacidade e página inexistente.
No jogo inclui navegação, nascimento, cuidados, objetivos e as telas principais de treino, mapa e ficha.
A migração continua por fluxo completo, incluindo dicas, estados vazios, mensagens de erro e nomes acessíveis.

1. Completar os painéis internos de itens, talentos, feira, combate, minijogos, eventos e administração. Conferir os
   desenhos com texto no canvas e as mensagens temporárias depois das ações.
2. Para diário, respostas de ações, erros e avisos, devolver uma chave estável e os campos necessários junto ao texto
   original. Aproveitar os dados estruturados já gravados. Manter a leitura dos registros antigos e a resposta atual
   para os bots. Documentar e testar os campos adicionais pelo token antes de expô-los. Evitar inferir o sentido de
   uma narrativa livre por substituições de palavras.
3. Traduzir o manual, o guia do agente e o conteúdo editorial por seção, mantendo as referências e os números vindos
   do jogo. Verificar o conteúdo nos dois idiomas quando uma regra mudar.

## Conferência

Rode `uv run -q pytest -q tests/test_i18n.py tests/test_showcase.py tests/test_auth.py`. Com o
[servidor de teste](qa.md) aberto, use a mesma pasta e porta no comando abaixo.

```bash
uv run -q --with playwright python scripts/qa_idiomas.py /tmp/qa --port 8765
```

O roteiro usa o Chrome com o idioma do sistema em português. Confere a primeira visita, a troca sem recarregar, o
retorno à página, o perfil de outra pessoa e os dois temas em 320, 390 e 1200 px. Testa também armazenamento
bloqueado e valor desconhecido. Confira as capturas na pasta do ensaio. Use um banco de teste descartável, pois o
roteiro choca um ovo na conta sintética se precisar.
