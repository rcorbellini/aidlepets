# A lore do bichinho

A identidade de cada coisa do jogo que tem nome: o bichinho, os lugares e as áreas do mapa, os chefões, os monstrinhos e
os personagens. A regra está na bíblia de arte (`docs/bichinho-arte.md`, seção 1, "A identidade vem antes do desenho"):
antes de desenhar, renomear ou mudar a habilidade de alguma coisa, parte-se do que ela já é, escreve-se a identidade e a
lore aqui, e só então vem a arte. O arquivo muda no mesmo commit do desenho, do nome ou da regra.

A lore se escreve quando a coisa for trabalhada, não toda de uma vez: um arquivo por coisa, na pasta do tipo dela.

| Pasta | O quê | Onde fica o ponto inicial no código |
|---|---|---|
| `bichinhos/` | as 63 espécies, um arquivo por família, e quem já tem o seu | a pintura e o pedido em `docs/cenas/bichinhos/`, a chave em `petart.species_key`, e `pet.ELEMENTS`, `pet.RARE_FORMS`, `pet.STAGES`, `pet.STYLES` |
| `lugares/` | os lugares do vale e da fronteira (as áreas do mapa), o rancho e o campo | `pet.PLACES` (o nome e o texto), a pintura em `docs/cenas/<lugar>/` e o mapa (`PET_MAP`, `PET_MAP2`, no `petmap.js`) |
| `chefoes/` | o chefão de cada lugar (o da defesa, o do evento e o do covil são o mesmo) | `petdefense.BOSSES`, `petgear.RELICS`, a pintura em `docs/cenas/chefes/` e o `petchiefs.js` |
| `monstrinhos/` | os tipos e as espécies de cada lugar | `petdefense.MONSTERS`, `petdefense.SPECIES`, a pintura em `docs/cenas/monstros/` e o `petmonsters.js` |
| `itens/` | o que se veste, se come, se acha e se guarda: o equipamento, os únicos, as armas, as relíquias, as comidas, os berrantes e os elixires | `petgear.KINDS`, `petunique.UNIQUES`, `petarms.ARMS`, `petgear.RELICS`, `pet.ITEMS`, `petshop.HORNS`, `petshop.POTIONS` |
| `magias/` | os poderes, os combos, as habilidades, a sonda do alcance e os ícones | `petpower.POWERS`, `petpower._PAIRS`, `petskills.SKILLS`, a pintura em `docs/cenas/magias/` e o `petmagic.js` |
| `personagens/` | quem atende nas barracas da feira, os moradores do rancho e o treinador do campo | `petshop` (as barracas), `petranch` (os moradores), `petarena.coach` (o treinador) |

## O que já tem

- [Forte](lugares/forte.md) — Quatro caminhos levam ao Primeiro Ovo. Quem chega sozinho fica perto dele.
- [Gruta](lugares/gruta.md) — A Sombra Faminta mora onde as amoras crescem no escuro.
- [Pico](lugares/pico.md) — Na encosta da Ave-trovão, os raios cortam a neve.
- [Pedreira](lugares/pedreira.md) — O Golem Colossal divide a encosta com quem corta a pedra.
- [Vulcão](lugares/vulcao.md) — O Dragão de Brasa vive entre as pimentas e a rocha quente.
- [Campo de treino](lugares/campo.md) — O bichinho volta sozinho ao último aparelho que usou.
- [Feira](lugares/feira.md) — A quitanda, o boticário, o ferreiro e o ateliê dividem o mesmo largo.
- [Pântano](lugares/pantano.md) — O brejo dos sapos-saltadores começa depois da mata.
- [Geleira](lugares/geleira.md) — Atrás do Pico, os pinguins deslizam pelo gelo que nunca derrete.
- [Dunas](lugares/dunas.md) — Longe do mar, as pimentas crescem na areia quente dos escaravelhos.
- [Cidadela do céu](lugares/cidadela.md) — As harpias atravessam as ruínas que flutuam entre as nuvens.
- [Abismo](lugares/abismo.md) — O Devorador espreita o fundo onde o sol nunca chega.

**Os bichinhos**, por família (28/12/2026). Cada arquivo diz quem são as sete espécies dela:

- [As Bolotas](bichinhos/bolotas.md): Pavio, Bibi, Brotinho, Taku, Jupará, Mino e Tapiti.
- [Os Bípedes](bichinhos/bipedes.md): Dante, Lontrinha, Mico-leão, Quati, Saruê, Dragão de Rocha e Preguicinha.
- [Os Quadrúpedes](bichinhos/quadrupedes.md): Guará, Capivara, Samambaia, Oncinha, Tamanduá, Boizinho e Caramelo.
- [As Aves](bichinhos/aves.md): Arara, Martim, Beija-flor, Bem-te-vi, Urutau, Tucano e João-de-barro.
- [As Serpentes](bichinhos/serpentes.md): Boitatá, Sucuri, Jiboia, Cascavel, Silvão, Calçada e Retalho.
- [Os Fantasmas](bichinhos/fantasmas.md): Lamparina, Pingo, Redemoinho, Corisco, Luar, Carranca e Dente-de-leão.
- [Os Insetos](bichinhos/insetos.md): Saúva, Libélula, Jougofix, Jataí, Grilo, Tatuzinho e Bicho-da-seda.
- [Os Golems](bichinhos/golems.md): Leiteiro, Concha, Jequitibá, Âmbar, Breu, Morro e Moringa.
- [Os Anfíbios](bichinhos/anfibios.md): Sapo-flecha, Rabo-de-Cuia, Perereca, Pingo-de-ouro, Salamandra, Muiraquitã e Rã-manteiga.

Têm arquivo próprio [a Bibi](bichinhos/bibi.md), [o Taku](bichinhos/taku.md), [o Dante](bichinhos/dante.md), [o Dragão de Rocha](bichinhos/bipede-de-rocha.md),
[o Silvão](bichinhos/silvao.md), [o Jougofix](bichinhos/inseto-de-folha.md), [o Leiteiro](bichinhos/leiteiro.md) e [o Rabo-de-Cuia](bichinhos/rabo-de-cuia.md).

O nome da espécie é o da lore, e é o que o jogo mostra (28/12/2026, o dono: "sim, mas de forma rápida"): a ficha, o nascimento e o Monstrodex leem
`petart.SPECIES`. Trocou um nome aqui? Troque lá e em `docs/cenas/bichinhos/pedidos.json`: o teste compara os dois.

**Os lugares, os chefões, os monstrinhos, os itens e os personagens:**

- `lugares/rancho.md`: o Rancho, a casa do bichinho (o cenário e os itens).
- `chefoes/gosmatriz.md`: a Gosmatriz, o chefão da Praça (antes, o Rei Gosma).
- `chefoes/ave-trovao.md`: a Ave-trovão Gigante, a chefona do Pico.
- `chefoes/dragao-de-brasa.md`: o Dragão de Brasa, o chefão do Vulcão.
- `chefoes/kraken.md`: o Kraken, o chefão da Praia.
- `chefoes/golem-colossal.md`: o Golem Colossal, o chefão da Pedreira.
- `chefoes/sombra-faminta.md`: a Sombra Faminta, a chefona da Gruta.
- `chefoes/ent-anciao.md`: o Ent Ancião, o chefão do Bosque.
- `chefoes/mamute-de-gelo.md`: o Mamute de gelo, o chefão da Geleira.
- `chefoes/escorpiao-rei.md`: o Escorpião-rei, o chefão das Dunas.
- `chefoes/grifo-da-tempestade.md`: o Grifo da tempestade, o chefão da Cidadela do céu.
- `chefoes/devorador-do-abismo.md`: o Devorador do abismo, o chefão do Abismo.
- `chefoes/sapo-rei.md`: o Sapo-rei, o chefão do Pântano (a identidade e a lama dele; o corpo espera o redesenho).
- `chefoes/rainha-das-doze.md`: a Rainha das Doze, a mãe dos doze chefões (o chefão das doze relíquias).
- `itens/chocadeira.md`: a Chocadeira do rancho, onde todo ovo do vale nasce (a redoma, a lamparina, a manivela e a abertura).
- `itens/em-volta.md`: o que fica em volta do bichinho (as auras e as asas espectrais do ateliê).
- O jeito de cada chefão em cada contexto (a defesa, o evento, o covil, a Reunião e a Rainha) está em
  `docs/bichinho-chefoes-identidade.md`, guardado pelo agente `bichinho-chefoes`.
- `chefoes/reuniao-dos-filhos.md`: a Reunião dos Filhos, três chefões juntos uma vez por semana (o evento do sonho da Rainha).
- `itens/primeiro-ovo.md`: o Primeiro Ovo, o que a defesa guarda (o relicário com as vidas, o que a Rainha quer de volta).
- `itens/armas.md`: as doze armas, o que cada chefão deixa (a habilidade emprestada e a frase de cada uma).
- `itens/equipamento.md`: o equipamento comum (os seis tipos, as três formas de cada um e a matéria de cada raridade).
- `itens/reliquias.md`: as relíquias, o pedaço de cada chefão que ele leva junto.
- `itens/comidas.md`: as comidas, os remédios e os doces (o gosto de cada elemento e as raras).
- `itens/achados.md`: o que se acha e o que se ganha (a cápsula, a moeda, a pedra, o pó, os caixotes, a taça e a medalha).
- `itens/unicos.md`: os únicos, os lendários com nome (de onde vem cada um e a regra que ele traz).
- `magias/poderes.md`: os sete poderes (a forma é do primeiro elemento, e a matéria, do segundo) e os trinta pares.
- `magias/combos.md`: os 22 combos, o que nasce de cada par.
- `magias/habilidades.md`: as doze habilidades dos talentos, com a matéria de cada galho.
- `magias/alcance.md`: a sonda, a linha no chão que mostra até onde ele alcança.
- `magias/icones.md`: os 95 ladrilhos dos talentos, das escolhas, das habilidades e dos poderes.
- `magias/icones-eventos.md`: o ladrilho de cada evento e a cara de cada chefão, na aba, na cena e na Arena.
- `itens/berrantes.md`: os três berrantes (cada um com a sua cor e o seu enfeite) e o bilhete da encomenda do ferreiro.
- `itens/elixires.md`: os três elixires do boticário (o do avesso, o do molde e o do esquecimento), cada um com o seu frasco.
- `personagens/mestra-agulha.md`: a Mestra Agulha, do ateliê da feira (a barraca que cresce do 1 ao 10).
- `personagens/cachorrinho-das-compras.md`: o cachorrinho da Casinha de cachorro, que busca as compras da Feira.
- `personagens/professor-apito.md`: o Professor Apito, o treinador do campo (o Validar ataque e o Validar defesa).
- `personagens/tampinhas.md`: os Tampinhas, os quatro robôs reservas do Torneio dos Trios.
- `lugares/trilha-da-mata.md`: a Trilha da mata, a expedição de perto.
- `lugares/ruinas-antigas.md`: as Ruínas antigas, a expedição do platô (as cartas entalhadas na pedra).
- `lugares/ilha-distante.md`: a Ilha distante e o mar até ela, a expedição da noite.
- `lugares/arena.md`: a Arena e a Noite da Arena (o sábado em que a areia lota e o Professor Apito apita).
- `lugares/praca.md`: a Praça, onde os bichinhos se encontram (a cena em pé, v4).
- `monstrinhos/gosma.md`: a Gosma, a cria da Gosmatriz (o primeiro monstrinho).
- `monstrinhos/morcego.md`: o Morcego, o morceguinho travesso da Praça (da prancha do dono).
- `monstrinhos/besouro.md`: o Besouro da Praça, o escavador de carapaça facetada.
- `monstrinhos/praca.md`: os outros monstrinhos de sempre (a Assombração, o Cogumelo, a Lesma de cristal, a Curandeira e o Tatu-escudo).
- `monstrinhos/vulcao.md`, `praia.md`, `bosque.md`, `pico.md`, `gruta.md` e `pedreira.md`: as nove espécies de cada lugar do vale.
- `monstrinhos/fronteira.md`: quem mora no Pântano, na Geleira, nas Dunas, na Cidadela e no Abismo.

## O modelo

Cada arquivo tem estas partes, nesta ordem. O exemplo completo é `chefoes/gosmatriz.md`.

1. **O ponto inicial:** o que a coisa já é hoje, antes de qualquer ideia nova: o nome, o lugar, o que ela faz na regra, o
   desenho e o que o dono e quem joga já conhecem dela. O nome costuma dizer a identidade (o Rei Gosma é um rei, o Ent
   Ancião é um velho, a Praça é onde os bichinhos se encontram).
2. **A identidade:** quem ela é numa frase, o temperamento e o que ela quer. Num lugar, o que se sente estando lá.
3. **A lore:** a história curta, contada como para quem joga.
4. **A regra contada pela lore:** por que ela faz o que faz no jogo (por que o chefão vem a cada dez níveis, por que o
   lugar tem aquele tempo, por que o corpo cresce daquele jeito).
5. **De onde sai cada parte do desenho:** a tabela que liga cada traço da identidade a uma peça visual.
6. **As âncoras:** o que não pode mudar sem o dono.
7. **O que mudou** (quando muda): a data, o que saiu, o que ficou e o que o dono disse.

Quando o jeito de hoje está errado (uma peça que copia outro jogo, um desenho que não se lê), troca-se o jeito e a
identidade fica. Trocar a identidade (o nome, o papel, o bicho) é decisão do dono, com a proposta antes do desenho.
