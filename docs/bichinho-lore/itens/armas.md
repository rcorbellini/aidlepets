# As armas, o que cada chefão deixa

A lore e a identidade das armas, para quem for mexer no desenho, no texto ou na regra. O modelo destes arquivos está em
`docs/bichinho-lore/README.md`, e a regra, na bíblia (`docs/bichinho-arte.md`, seção 1). Chave no código: `petarms.ARMS` (o
chefão, o nome, a habilidade, a build, as cores, a frase e os números). A pintura de cada uma está em
`docs/cenas/itens/armas.png` (`docs/itens-producao.md`), e a do golpe em uso, em `docs/cenas/magias/armas.png` (`docs/magias-producao.md`). O desenho é do `bichinho-arte`; a regra, do `bichinho-design`.

## O ponto inicial

Os doze chefões, com o golpe que cada um já tem (`docs/bichinho-chefoes-identidade.md`). A arma não inventa poder: ela é um
pedaço do chefão que ainda faz o que ele faz, em ponto pequeno.

## A identidade

A arma não deixa ninguém mais forte. Ela **empresta um golpe** de quem a deixou, e esse golpe tem hora: o céu de onde ela veio
ajuda, e outros céus atrapalham. Por isso cada uma nasce com um tempo bom e alguns ruins. Quem a carrega não vira o chefão: o
raio do Cetro sai no elemento do bichinho, não no da Ave-trovão.

## As armas

| Arma | De quem | A habilidade | A frase |
|---|---|---|---|
| Cetro do Trovão | Ave-trovão Gigante | Raio do céu | O topo do poleiro da Ave-trovão, onde caíram todos os raios que ela não quis. |
| Adaga do Breu | Sombra Faminta | Sumiço | Cortada do escuro da Gruta; de dia, quase não se acha a lâmina. |
| Tridente da Maré | Kraken | Onda | O Kraken tinha oito. Este é o que ele deixou cair. |
| Sopro Engarrafado | Dragão de Brasa | Baforada | Um suspiro do Dragão, bem arrolhado. Ainda está quente. |
| Cajado de Raízes | Ent Ancião | Raízes | O Ent Ancião o deu de bom grado. Os outros, não. |
| Lança de Gelo | Mamute de gelo | Chão gelado | Uma ponta da presa do Mamute. Nunca derreteu, nem nas Dunas. |
| Chicote-Língua | Sapo-rei | Puxão | O Sapo-rei tem outra. Esta é a de ir à feira. |
| Catavento do Grifo | Grifo da tempestade | Desvio | Gira sozinho, e o que vem na direção dele muda de ideia. |
| Agulha das Dunas | Escorpião-rei | Ferroada | Fina como um fio de areia. O Escorpião-rei tem muitas. |
| Garfo do Abismo | Devorador do abismo | Mordida | O Devorador come com ele em dia de visita. |
| Frasco de Gosma | Gosmatriz | Gosminhas | Três filhotes da Gosmatriz, que ela não contou. |
| Marreta do Colosso | Golem Colossal | Pisão | O dedo mindinho do Golem Colossal, com cabo. |
| Sinete do Colosso | Golem Colossal | Selo de pedra | O Golem deixa a impressão do núcleo em cada pedra que aperta. |

**O Sumiço (24/12/2026):** a Sombra some para comer; a lâmina dela some para bater. No breu, nenhum chefão acha quem a carrega, e o
golpe que sai de lá pega de surpresa: é sempre crítico.

### O Sinete do Colosso

Na Pedreira, dá para saber quais blocos passaram pela pata do Golem. Cada aperto deixa um losango de luz,
da cor do núcleo. O Sinete guarda esse pedaço da pata num aro de bronze. A face larga e inclinada
mostra a pedra inteira. Na luta, a marca toma a mesma forma e aparece uma vez por selo.
Quem leva o Sinete concentra os selos e os golpes no alvo marcado. O próximo ataque contra ele gasta todos os selos
do portador, até três, mesmo se errar.

## As âncoras do desenho

- Treze silhuetas que se separam no desenho pequeno (24 pixels), cada uma com a peça do chefão à vista (o tentáculo no Tridente, a língua no
  Chicote, a presa na Lança).
- As quatro cores de `ARMS[...]["colors"]`: o contorno, o corpo, a luz e o brilho. O brilho é o do golpe em cena.
- O golpe em cena é o do chefão em ponto pequeno, com a cor do elemento do bichinho onde há dano.
- As peças no ícone: o raio preso na forquilha (Cetro), a lâmina de fumaça (Adaga), os três braços com ventosas no cabo
  (Tridente), a brasa atrás do vidro (Sopro), o gancho com broto e as raízes no pé (Cajado), a ponta de gelo (Lança), a língua com
  a ponta grossa no cabo verde (Chicote), as quatro pás com o miolo dourado (Catavento), o espinho com a gota de veneno (Agulha), os
  dentes do Devorador (Garfo), a gosminha que espia pela boca do vidro (Frasco) e o núcleo aceso na pedra (Marreta) e a impressão do núcleo no bronze (Sinete).

## O que mudou

- **28/12/2026** (o dono: "Nossa próxima prioridade, refactory visual dos itens"): as doze viraram pintura, com as mesmas peças. O
  lugar vazio é o suporte de couro onde a arma vai.
- **29/12/2026** (o refactory das magias): o golpe de cada arma em uso também virou pintura, com o mesmo jeito. O ícone que sobe em cima dele ficou no
  tamanho simples: em dobro, tapava o golpe.
