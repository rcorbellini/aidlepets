---
name: receber-cena
description: Use ao importar, atualizar, animar ou validar cenários e peças vindos do Asset Factory para o AIdlePets e conferir interações como as da Praça, inclusive copas, água, gomos, frutos e colisão visual.
---

# Receber uma cena modular

Comece pelo [ensaio da Praça](../../../docs/cenarios-producao.md) e pelo guia da fábrica indicado nele. Confira a passagem atrás das peças e os contatos fixos, presos a um ramo e móveis.

1. Leia docs/cenas-modulares.md e a identidade do lugar em docs/bichinho-arte.md. O acabamento de todos os biomas segue as Dunas, Estudo 2. Consulte a [revisão dos 17 lugares](../../../docs/revisao-cenarios/README.md). A Praça orienta as interações. Antes dos recortes, valide com o dono a base de 376 × 600 sem interface e com Mino, Jougofix, Dante e Leiteiro. Use layout só para conferir a página. Nunca envie a interface, o CSS ou as cores dos controles ao ComfyUI.
2. Identifique o lugar, o lote e a grade. Confira a prancha da fábrica, o terreno vazio e as partes. Se faltar uma peça ou se ela estiver pintada também no chão, volte à receita da fábrica antes de publicar.
3. Use scripts/import_scene.py com o bundle local. Revise o diff, o tamanho do atlas e os nomes com hash. A fábrica não entra no servidor. Mantenha a Praça em seu render próprio.
4. Confira o lugar importado no navegador de QA em 320, 390 e 1200 px, nos temas claro e escuro. Teste carga lenta, movimento reduzido, noite, chuva, entrada, ação à toa, defesa, transparência e troca de lugar. O bichinho, o alvo, os golpes e as barras precisam continuar legíveis.
5. Valide o fluxo de publicação do repositório. Uma animação segue o resultado já calculado pelo jogo. Antes de alterar recompensas, probabilidades, regras de combate ou interações com efeito no banco, consulte bichinho-design. A arte passa por bichinho-arte.

Na Praia, preserve o centro da sobrevivência. Confira a transparência da palmeira, a aproximação e o banho nos dois pontos de espuma. A maré do pacote já inclui a arrebentação.

Nas pinturas de 1024 × 1536, use scripts/mapas_fabrica.py com as guias locais. Confira os contatos e a máscara de passeio na grade de 188 × 300. Teste os quatro balcões da Feira, o baú e a chocadeira do Rancho e os seis aparelhos do Campo. A espera, o ciclo e a reprise da Arena devem mostrar a mesma pintura.
