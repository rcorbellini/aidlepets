# A garantia da troca de pedra (a sugestão #83 da caixa, 24/12/2026)

**Decidido pelo dono em 24/12/2026: a opção 2.** A pedra encaixa 40% das vezes, o item conta as tentativas e a 19ª é certa,
com a pedra escolhida. O gasto médio é o de antes.

## O pedido e o problema

"Teto de azar na troca da pedra do lendário único, como na forja. [...] cada tentativa soma 1 de lapidação no item, e na 8ª
eu escolho o elemento." O problema de verdade é o azar sem limite. O teto na 8ª resolve, mas é sobretudo um desconto de 43%,
com escolha em quase metade das buscas.

## As contas

Chegar a uma pedra escolhida, sempre com a proteção (`scripts/bichinho_pedra.py --tabela`, conta exata). Cada tentativa gasta
2 cristais, 10 pedras de proteção, 20 comidas raras e 1.736 moedas:

| | Cristais, média | Pedras | Comidas | Mediana | 1 em 10 gasta | Pior caso | Acaba escolhendo |
|---|---|---|---|---|---|---|---|
| Antes: 50%, sem garantia | 20,0 | 100 | 200 | 14 | 44 ou mais | sem fim | 0% |
| O pedido: 50%, a 8ª certa | 11,4 | 57 | 114 | 14 | 16 | 16 | 48% |
| 50%, a 10ª certa | 13,0 | 65 | 130 | 14 | 20 | 20 | 39% |
| 50%, a 15ª certa | 15,9 | 79 | 159 | 14 | 30 | 30 | 23% |
| 50%, a 20ª certa | 17,6 | 88 | 176 | 14 | 40 | 40 | 14% |
| **40%, a 19ª certa (a escolhida)** | **19,9** | **99** | **199** | **18** | **38** | **38** | **22%** |
| 40%, a 20ª certa | 20,3 | 101 | 203 | 18 | 40 | 40 | 21% |
| 35%, a 16ª certa | 19,6 | 98 | 196 | 20 | 32 | 32 | 34% |
| 30%, a 15ª certa | 20,2 | 101 | 202 | 24 | 30 | 30 | 42% |

Os números do pedido estão certos (a média de 20; 12% passam de 40). Três frases da primeira análise da issue, não:
- "5 tentativas sem acertar é 1 em cada 3": são 59%. Oito sem acertar, 43%.
- "a 10ª certa mantém a média de hoje": a média cai 35%; o pior caso é que iguala a média de antes.
- "cristal não se farma": a Ilha e a Reunião dão um pouco toda semana (abaixo).

## O uso (banco de produção, só leitura, 24/12/2026)

- A troca de pedra existe desde 05/12: **11 tentativas, de 2 das 10 contas com bichinho vivo** (3 e 8). Nenhum item partiu.
- O cristal no jogo todo, desde 05/12: entraram 127 (a despedida 44, a Reunião 28, a expedição 26, o Monstrodex 10, a Rainha
  10, a Rainha na Reunião 9) e saíram 79 (trocar o efeito 33, o cubo 24, **a pedra 22**).
- A renda que se repete (a expedição e a Reunião), em 29 dias: 21 cristais na conta de quem pediu (0,7 por dia) e 14 na conta com 14
  guardados (0,5). Uma pedra escolhida custa de 4 a 6 semanas dela.
- Quem pediu gastou 24 cristais em trocar o efeito e 16 na pedra (8 tentativas).
- O estoque de cristal: 19, 14, 6, 6, 4, 3, 3, 2, 1, 1 e 0. O de pedra de proteção vai até 412.
- Há 109 lendários únicos; 33 vestidos, **9 com a pedra do bichinho** e 24 sem.

## Quanto a pedra certa vale

O mesmo bichinho com a pedra certa contra a errada, nos 20 únicos (`--valor`; nível 60, itens 280 épicos, 100 lutas por
único, margem perto de 10 pontos; fora os chefões, os conjuntos e o fim do jogo):

- **O muro:** mediana de 0%, de −1,9% (Óculos do Grifo) a +2,2% (Gorro da Geleira).
- **A arena, contra o espelho:** mediana de 51,5%. Fogem da margem o Coração da Raiz Antiga (99%), a Capa do Kraken (65%) e a
  Coroa das Cinzas (61%).
- **Contra os outros estilos** (200 lutas, pedra errada → certa; medida avulsa): a Raiz Antiga, 68% → 85% contra o arcano; a
  Capa do Kraken, 26% → 36%; as duas já vencem 100% contra o golpe. A Coroa das Cinzas, 90% → 94% contra o golpe.

É ajuste fino para quase todos. O desconto pedido ajudaria mais o tanque. Os 99% da Raiz Antiga já valem hoje e pedem uma
análise própria.

## A escada e as opções

Parou no degrau 4, estender: a troca usa o contador que o item já tem para a garantia da forja (`pet_gear.fails`). Nenhum
recurso nem coluna nova.

1. **Não mexer:** defensável pelo uso.
2. **A garantia com a média de antes (escolhida):** tira a cauda sem baratear, o critério da garantia da forja ("desde que a
   expectativa de gasto [...] fique de acordo com a expectativa atual").
3. **A 8ª certa, como pedido:** baratearia 43%, tiraria 43% do ralo da pedra de proteção e da comida rara, e faria da escolha o
   caminho comum, contra a decisão de 05/12 ("não era pra ser assim, de selecionar o que quer, é aleatório").

## O preço da escolhida

- A mediana sobe de 14 para 18 cristais.
- Quem aceita duas pedras passa de 10 para 12 na média.
- Sem a proteção, a chance de chegar à pedra antes de o item partir cai de 29% para 21%.
- A conta soma também quando encaixa (o jogo não sabe qual pedra a pessoa quer), e só zera na escolha: o que sobra adianta a
  próxima troca do mesmo item.
- As tentativas de antes da mudança não contam: elas não ficavam gravadas por item.

## Os outros pontos

- **A energia, a experiência, a defesa e os chefões:** nada muda.
- **A arena:** o acesso à pedra certa custa o mesmo; nada muda.
- **Quem já joga:** não há conversão; todo item começa na 1ª tentativa.
- **A personalidade e o social:** não se aplicam (é a forja).

## Conferir

Uma semana depois de ir ao ar: as tentativas e os cristais em `trocar_pedra` (`pet_flow`) e se alguém chegou à 19ª.
