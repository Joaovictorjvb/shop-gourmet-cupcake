# Roteiro — Apresentação do Ateliê do Cupcake (vídeo de 5 minutos)

**Formato:** gravação de tela com narração, alternando os slides (`Apresentacao_Cupcake_Gourmet.pptx`) e o app funcionando.
**Público:** tutores e professores do Projeto Integrador Transdisciplinar II.
**Dica de gravação:** deixe o app aberto no navegador em modo celular (F12 → ícone de celular), já com o banco recém-criado (`flask --app run init-db`), e um terminal pronto na pasta do projeto.

---

## Abertura (0:00 – 0:25) · Slide 1

[Cena] Slide de capa.

[Narração]
Olá! Sou João Victor Barbosa Nery, RGM 34383051. Este é o Ateliê do Cupcake, o resultado do meu Projeto Integrador Transdisciplinar II: um aplicativo web para uma loja virtual de cupcakes, com vitrine, carrinho, pagamento e acompanhamento da entrega.

## Do PIT I ao PIT II (0:25 – 0:55) · Slide 2

[Narração]
No PIT I, o desafio era entender o cliente: um projeto anterior da loja tinha falhado por falta de entendimento do negócio. Lá eu produzi a especificação ágil, com histórias de usuário e backlog priorizado. Agora, no PIT II, essa especificação virou um sistema funcionando, testado e validado.

## O que melhorou na revisão (0:55 – 1:20) · Slide 3

[Narração]
Antes de programar, revisei o planejamento com a ideia de melhoria contínua, o Kaizen. Foram seis ajustes. Os principais: o "app mobile" virou um site responsivo, que funciona no celular como um aplicativo; o pagamento ganhou um gateway simulado com as regras reais; e incluí o painel do lojista e o controle de estoque, que não estavam no PIT I.

## Como foi construído (1:20 – 1:45) · Slide 4

[Narração]
O back-end é em Python com Flask, no padrão MVC. Os Models guardam as regras de negócio, os Controllers recebem as requisições e as Views são o HTML, o CSS e o JavaScript. Os dados ficam em SQLite, num modelo normalizado até a terceira forma normal, com nove tabelas e dicionário de dados.

## Demonstração da compra (1:45 – 3:05) · Slide 5 → app

[Cena] Mostrar o slide por alguns segundos e trocar para o app.

[Narração]
Vamos ver na prática. Na vitrine, filtro por categoria e busco "limao", mesmo sem acento. Adiciono dois sabores e, no carrinho, ajusto as quantidades: aqui ele avisa quanto falta para o frete grátis.

Ao finalizar, crio a conta. Se eu erro o CEP, a mensagem aparece junto do campo e o que eu digitei continua lá. Primeiro pago com o cartão de teste que é recusado, e nada é gravado. Depois uso o cartão aprovado, e o pedido é confirmado.

## Visão do lojista (3:05 – 3:40) · Slide 6 → app

[Narração]
Agora entro como lojista. O painel mostra pedidos, faturamento e estoque baixo. Mudo o pedido para "Em preparo" e depois para "Saiu para entrega". Voltando como cliente, a linha do tempo já mostra as etapas atualizadas, com a data no horário de Brasília.

## Qualidade e testes (3:40 – 4:15) · Slide 7

[Cena] Opcional: rodar `pytest --cov=app` no terminal.

[Narração]
A qualidade foi verificada com 65 testes automatizados: de unidade, de integração, de interface com Playwright e de JavaScript. Todos passam, com 91% de cobertura do código. Esses testes encontraram dois defeitos sérios antes de qualquer usuário: uma falha na proteção CSRF e o carrinho que se perdia ao criar a conta. Os dois foram corrigidos.

## Validação por pares e refinamento (4:15 – 4:40) · Slide 8

[Narração]
Para a validação por pares, o app tem um formulário próprio, onde quem testa relata bugs e anexa um print da tela. Nesta rodada, que foi simulada, surgiram quatro defeitos — como a busca que não aceitava palavras sem acento — e duas sugestões. Os quatro foram corrigidos com testes de regressão, e as sugestões foram para o backlog.

## Encerramento (4:40 – 5:00) · Slide 9

[Narração]
O Ateliê do Cupcake entrega as dez histórias de usuário priorizadas, com qualidade medida e documentação completa no GitHub. Os próximos passos são integrar um gateway de pagamento real, preencher o endereço pelo CEP e transformar o site em um aplicativo instalável. Obrigado!

---

> **Observação sobre a duração:** as instruções da atividade pedem vídeo **de até 5 minutos**, e o modelo de entrega fala em **no mínimo 5 minutos**. Este roteiro tem exatamente 5 minutos, o que atende às duas indicações.
>
> **Vídeo 2 (após os feedbacks):** para cada correção F-01 a F-04, mostre o relato no painel de feedbacks e, em seguida, o comportamento corrigido no app.
