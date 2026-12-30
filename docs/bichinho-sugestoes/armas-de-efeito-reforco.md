# As armas de efeito precisam de reforço?

Medida pedida pelo dono (30/12/2026), junto com a arma que sai ao zerar a recarga e o dano no elemento da arma: as de dano
tiveram um reforço em 29/12 (sem garra e o dano pelo poder de verdade), e esta mudança seria o segundo seguido. **Nada aqui muda
o jogo**; a proposta espera o sim dele.

## Como foi medido

`scripts/bichinho_armas.py`, nível 400, lendário com o conjunto do tipo, as três builds. O antes é a main de 29/12 (87b9a7d); o
depois, este branch. A arma nova é +0 e qualidade 0; a perfeita, +50, qualidade 100 e o tempo bom no céu.

- **Chefões:** o chefão de evento, os doze, um bichinho sozinho, 3 sementes; em % do dano tirado, contra sem arma.
- **Arena:** o um contra um, 324 pares, 2 lutas cada; em pontos de vitória a mais.
- **Muro:** o Forte, a Praça e o Pico, 2 bichinhos por célula; em % do nível que ele segura.

## As de dano: o antes e o depois (perfeita)

| | Chefões, média (tanque) | Arena, média | Muro, média (tanque) |
|---|---|---|---|
| Cetro do Trovão | +70,3% → +70,5% (+181% → +181%) | +6,3 → +6,2 | +29,1% → +31,3% (+87% → +94%) |
| Agulha das Dunas | +62,3% → +63,3% (+159% → +162%) | +6,3 → +6,0 | +31,6% → +35,1% (+95% → +101%) |
| Garfo do Abismo | +34,3% → +32,6% (+84% → +82%) | +4,8 → +4,5 | +19,1% → +34,0% (+57% → +98%) |

- **O elemento da arma, na média, não reforça:** ganha de quem o elemento dela vence e perde de quem a vence, e no conjunto dos
  chefões e da Arena empata. Para um bichinho só, depende do elemento dele: o da maré com o Garfo (sombra) passa a bater mais na
  folha e menos na rocha.
- **Sair ao zerar a recarga reforça no muro:** a arma não espera mais o golpe nem a garra. O Garfo é o que mais ganha (+19% → +34%).
- **Quem mais ganha com arma de dano é o tanque:** +80% a +180% nos chefões e perto do dobro no muro. Isso já vinha do reforço de 29/12.

## As de efeito, hoje e com a regra nova (perfeita)

| | Chefões, média | Arena, média | Muro, média |
|---|---|---|---|
| Adaga do Breu | +11,4% → +11,4% | +7,9 → +6,6 | +0,5% → +2,4% |
| Sopro Engarrafado | -0,9% → -0,7% | +6,0 → +6,0 | +0,9% → +1,3% |
| Frasco de Gosma | +2,7% → +2,8% | +5,2 → +4,6 | +2,3% → +2,6% |
| Marreta do Colosso | +4,0% → +4,1% | +2,9 → +2,9 | +6,9% → +0,6% |
| Tridente da Maré | +1,8% → +1,6% | não medido | +15,5% → +16,7% |
| Catavento do Grifo | +2,1% → +1,5% | +4,6 → +5,4 | não medido |
| Raízes, Gelo e Língua | perto de 0% antes e depois | não medido | não medido |

- **Na Arena elas já empatam com as de dano** (+3 a +7 contra +4,5 a +6,2). Ali não falta nada.
- **Nos chefões e no muro a distância é grande**, mas o número de dano não conta o que elas fazem: o controle segura o chefão e as
  quedas caem (o Frasco perfeito leva as quedas de 1,36 para 1,18 por luta; a Adaga, para 1,24).
- **A Marreta perdeu no muro com a regra nova** (+6,9% → +0,6%): antes ela esperava dois ou mais monstrinhos juntos, e agora sai
  no primeiro que aparece.

## Dois reforços testados nas de efeito (chefões, perfeita, só a mudança)

| | Hoje | Força ×1,5 | Recarga 30% menor |
|---|---|---|---|
| Adaga do Breu | +11,4% | +16,0% | +16,8% |
| Frasco de Gosma | +2,8% | +4,9% | +3,8% |
| Marreta do Colosso | +4,1% | +6,3% | +6,1% |
| Catavento do Grifo | +1,5% | +2,0% | +2,8% |
| Tridente da Maré | +1,6% | +2,3% | +1,7% |
| Sopro, Raízes, Gelo, Língua | -0,7% a 0% | -0,2% a +0,7% | -0,3% a +0,8% |

Na Arena, a recarga 30% menor não muda nada: o duelo acaba antes da segunda vez.

## A proposta

1. **Não reforçar as de efeito em geral.** Nem a força ×1,5 nem a recarga 30% menor as aproximam das de dano nos chefões, e na
   Arena elas já estão no lugar. O desnível não é delas: é a arma de dano no tanque.
2. **Medir um freio na arma de dano do tanque** nos chefões e no muro (por exemplo, o `HIT` de 2,5 para perto de 1,5 só ali),
   porque é ali que ela passa do dobro.
3. **A Marreta:** ou aceitar a perda no muro (é a regra "zerou, solta"), ou deixar só ela esperar dois ou mais monstrinhos na
   defesa. Depende do dono.

## O que não foi medido

O covil, a Reunião, a Rainha, o time de cinco nos chefões com as de efeito, o suporte e níveis abaixo de 400.
