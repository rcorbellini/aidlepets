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
A página também traduz o Álbum (Monstrodex, marcos e formas raras), as quatro barracas da Feira, o equipamento
na ficha, a agenda, a Reunião dos Filhos, o Covil, a liga e o índice do manual. Os nomes próprios das espécies, das
pessoas e dos bichinhos continuam iguais nos dois idiomas. Os cartões de comida da Feira e do Cuidar compartilham
os rótulos dos alimentos e das preferências.

No Rancho, a página traduz os painéis Bichinhos, Itens e Sugestões, a chocadeira e a máquina de cápsulas.
As descrições dos itens, os efeitos e os ofícios usam as frases geradas por `petranch` com os valores de cada
nível. O botão Guardar usa uma tradução própria para não confundir guardar um item com a ação de defesa.
A caixa de sugestões preserva o texto de quem escreveu e a resposta da equipe.

As dicas dos seis atributos e de Poder, os próximos níveis e a escalação da Grande Ruptura acompanham o idioma.
Na biografia, a página confere os traços que o registro de nascimento menciona. Um traço descoberto depois
continua oculto no relato daquele dia. Se o registro antigo não confere, a página conserva o texto original.

Na Defesa, a página traduz cada desafio pelas chaves de `special.keys` e `next_special.keys`, na ordem em que
aparecem na rodada. Cada chave tem um título e uma explicação. Isso cobre tanto o desafio único quanto os quatro
desafios juntos no grau III. O idioma também vale para as dicas da sala, a lista de monstros, os motivos de derrota
e a prévia dos reforços. A resposta de `/api/pet/defense` para os agentes permanece igual.

Em Treinar → Com o treinador, os atributos da ficha e a rodada têm termos diferentes. A função Golpe
é “Striker”, enquanto o golpe na luta é “Strike”. A vida do placar é “HP” e o atributo é “Vitality”.
Use as chaves `spar.*` para a narração, as medidas e o resultado. Preserve os nomes e os modos da API.

Em Ficha → Talentos, use `petTalentName` para o nome do talento. Foco é “Focus” na árvore e “Focused” na
Mente. A ficha de outro bichinho e a lembrança usam o texto de `petpower.TALENTS`, que pode ser diferente da
descrição da árvore em `pettalents.description`. Confira as duas fontes. As opções de grau V, os efeitos de
cada grau, os atributos, as habilidades e as escolhas únicas vêm dos catálogos do servidor. `petCatalogText`
reconhece frases inteiras com campos numéricos, inclusive na barra de habilidades, nos itens únicos e nas
armas. A resposta imediata de um gasto usa a ação e a ficha atualizada. O diário conserva o texto original.

Em Treinar → Cabeça, use os campos de `mind_day` para os Hábitos, as mudanças depois do sono e o ensino pela
reprise. A confirmação usa a jogada e a situação de `result.teach`. Em Ver atividade, as explicações sobre cada
lugar correspondem às entradas de `petbehavior.INFLUENCE`. Os testes conferem os textos quando essa lista muda.

No Diário, a página reconhece as mensagens de nascimento no rancho, primeiro equipamento e marcos do Monstrodex
pelo tipo do evento e pela frase completa, com os dados do bichinho. Quando a frase ou o nome já mudou, mostra o
registro original. Não traduz trechos soltos nem reescreve os registros no banco.

1. Completar os painéis internos do baú, da forja, da Arena, dos minijogos e da administração. Conferir os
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
bloqueado e valor desconhecido. No jogo, abre os detalhes do Álbum e do Vulcão e confere a Reunião quando há
um aviso no mapa. Simula os cartões com a cota diária esgotada e o Covil do Vulcão na resposta do navegador,
sem comprar comida nem chamar o chefão.

Para a Defesa, o roteiro monta uma sala com quatro contas na Praça, no nível 5.094, em um banco temporário.
Confere os três desafios do nível 5.100, a troca de idioma com a lista de monstros aberta, a última derrota e
a prévia sem gastar o berrante. Um bichinho se chama Corrente, como o poder, para detectar tradução de nomes.
Em Treinar, abre a ficha, acompanha o ataque e a defesa contra o professor, pula até o placar e revê a
rodada. Verifica que os nomes dos poderes cabem em 320 px. Também simula 26 lições e três reprises de chefão.
Confere a troca com uma reprise aberta, o elogio e a atividade da rede. A resposta ao elogio vem do ensaio, sem gastar um ensino da conta.
Em Talentos, o roteiro usa uma ficha de nível 557 com 80 pontos gastos. Abre Foco com nove passos completos,
compara a tabela de poder nos dois idiomas, percorre os quatro galhos, as habilidades, o histórico e o
diálogo de refazer. Uma segunda ficha testa a lembrança, a escolha única, o rascunho, a confirmação de gasto
e as variantes do grau V. O roteiro cancela esses diálogos sem alterar a conta.

No Rancho, abre os três painéis nos dois idiomas, digita uma sugestão sem enviar e verifica se o rascunho
continua intacto depois de duas trocas de idioma.

Confira as capturas na pasta do ensaio. Use um banco de teste descartável, pois o roteiro choca um ovo na
conta sintética se precisar.
