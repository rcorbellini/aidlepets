# aidlepets
Jogo idle de pets com estilo rpg totalmente integrado pra ser jogado com agente de ia 

## A virada do Cardline

O bichinho nasceu dentro do [Cardline](https://github.com/rcorbellini/Cardline) e está mudando para cá. Enquanto a virada não
termina, **a fonte é a main do Cardline**: este repositório guarda o módulo de pets, nos mesmos caminhos de lá, e se mantém em
dia sozinho.

- **O que é do módulo de pets:** as regras de [`.github/sincronia/caminhos.txt`](.github/sincronia/caminhos.txt): o código
  (`cardline/pet*.py` e as artes), a página do bichinho (`cardline/web/pet*.js`, os sprites, a praça e os cenários), os
  scripts do jogo e da esteira, os testes das baterias do bichinho, a documentação e os agentes.
- **A sincronia:** a action [Sincronizar com o Cardline](.github/workflows/sincronizar-cardline.yml) roda de hora em hora
  (e à mão, em Actions). Se algo do bichinho mudou na main de lá, ela abre ou atualiza o PR `sincronia/cardline`, com a lista
  do que entrou, mudou e saiu, e dispara a esteira nele.
- **A esteira:** a [mesma do Cardline](.github/workflows/testes.yml): uma bateria por check, as réguas do jogo e o check
  "Testes". O código do bichinho ainda depende do núcleo do Cardline (o servidor, o banco, as contas e a página), então cada
  check monta antes o núcleo no commit de [`cardline.ref`](.github/sincronia/cardline.ref) com os pets daqui por cima
  (`.github/actions/montar`).

Mudar um arquivo do bichinho aqui, durante a virada, não adianta: o próximo PR da sincronia traz de volta o do Cardline.

## No ar, durante a virada

O aidlepets.com roda no mesmo PC do Cardline e no mesmo banco, então a conta é uma só nos dois. Por enquanto ele é o
código do Cardline aberto como o site do bichinho (`cardline serve --site aidlepets --port 8001`): a página só com o
bichinho, o login do Google voltando para o aidlepets.com e a agenda do bichinho rodando nele. O túnel do Cloudflare leva o
aidlepets.com para a porta 8001 e, no endereço do Cardline, também as rotas do bichinho (`/api/pet…`), para os bots que já
jogam por lá continuarem iguais. A instalação está no `docs/operacao.md` do Cardline ("O aidlepets: o bichinho no domínio
próprio").
