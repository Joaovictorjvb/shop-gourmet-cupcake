# 1. Escopo revisado (Kaizen sobre o PIT I)

## 1.1 Ponto de partida (PIT I)
No PIT I foi escolhida a **Situação-problema 1**: um aplicativo para uma loja virtual de **cupcakes gourmet**, com vendas online, pedidos eletrônicos, pagamentos e entregas. O projeto anterior da loja havia falhado por falta de entendimento do negócio e baixa participação do cliente. A entrega do PIT I foi uma **especificação ágil** (Scrum, histórias de usuário, mapa de afinidade e backlog priorizado), sem código.

## 1.2 O que foi revisado (melhoria contínua)

| # | Ponto do PIT I | Problema identificado | Ajuste no PIT II |
|---|---|---|---|
| K1 | "Aplicativo mobile" | As linguagens permitidas na disciplina (Java, PHP, C#, .NET, Python) e o requisito de front-end em HTML/CSS/JS apontam para uma aplicação web | **Aplicação web responsiva mobile-first** (funciona no navegador do celular, com barra de navegação inferior, como um app). Pode virar PWA numa versão futura. |
| K2 | "Pagamentos digitais" sem detalhar | Integrar um gateway real exige contrato, CNPJ e chaves de produção | **Gateway de pagamento simulado** com as mesmas regras de negócio (Pix aprovado na hora, cartão validado por Luhn com caso de recusa, dinheiro na entrega). A troca por um gateway real fica isolada em `app/models/pagamento.py`. |
| K3 | "Rastreamento de entrega" | Rastreamento por GPS está fora do alcance da 1ª versão | **Acompanhamento por etapas** (confirmado → em preparo → saiu para entrega → entregue) com histórico e máquina de estados. |
| K4 | Papel da loja pouco descrito | Sem a visão do lojista, o pedido não avança | Inclusão do **painel administrativo** (indicadores, pedidos, produtos, estoque). |
| K5 | Validação com o cliente só por reunião | Pouca evidência rastreável | **Formulário de validação por pares embutido no app** (bugs, sugestões e snapshot da tela), com triagem no painel. |
| K6 | Estoque não citado | Risco de vender o que não existe | Controle de **estoque** com baixa na compra e devolução no cancelamento. |

## 1.3 Escopo da versão 1.0 (MVP)

**Dentro do escopo**
1. Vitrine com categorias e busca.
2. Detalhe do produto com seletor de quantidade.
3. Carrinho (sessão) com frete (R$ 7,00; grátis a partir de R$ 80,00) e limite de 20 un. por sabor.
4. Cadastro e login de clientes (senha com hash, mensagens de erro claras).
5. Checkout com endereço (CEP/UF validados) e pagamento (Pix, cartão, dinheiro).
6. Meus pedidos, acompanhamento por etapas e cancelamento antes do preparo.
7. Painel do lojista: indicadores, pedidos (mudança de status), produtos (CRUD e estoque) e feedbacks.
8. Formulário de validação por pares com upload de snapshot.

**Fora do escopo (backlog futuro)**: preenchimento do endereço pelo CEP (F-05), cupons e avaliação de sabores (F-06), gateway real, rastreamento GPS, notificações push/WhatsApp, cupons de desconto, avaliação de produtos, recuperação de senha por e-mail, app nativo/PWA instalável.

## 1.4 Histórias de usuário priorizadas (revisadas)

| ID | História | Prioridade | Critérios de aceitação | Status |
|---|---|---|---|---|
| US01 | Como cliente, quero ver a vitrine por categoria para escolher sabores | Alta | Lista apenas produtos ativos; filtro por categoria e busca; aviso quando nada é encontrado | Implementada |
| US02 | Como cliente, quero adicionar cupcakes ao carrinho | Alta | Respeita estoque e limite de 20 un.; contador no menu | Implementada |
| US03 | Como cliente, quero criar conta e entrar | Alta | E-mail único; senha ≥ 8 com letras e números; carrinho preservado | Implementada |
| US04 | Como cliente, quero pagar por Pix, cartão ou dinheiro | Alta | Cartão inválido/recusado não gera pedido; mensagem clara | Implementada |
| US05 | Como cliente, quero acompanhar meu pedido | Alta | Linha do tempo com etapas e histórico | Implementada |
| US06 | Como lojista, quero atualizar o status dos pedidos | Alta | Só transições válidas; cancelamento devolve estoque | Implementada |
| US07 | Como lojista, quero cadastrar e editar produtos | Média | Validação de preço/estoque/categoria; ativar/desativar | Implementada |
| US08 | Como cliente, quero cancelar um pedido ainda não preparado | Média | Bloqueado após "em preparo" | Implementada |
| US09 | Como testador, quero relatar bugs com print | Média | Tipo, tela, descrição, gravidade e imagem | Implementada |
| US10 | Como lojista, quero ver indicadores de vendas | Baixa | Pedidos, faturamento, em andamento, estoque baixo | Implementada |

## 1.5 Requisitos não funcionais
- **RNF01 Usabilidade**: interface mobile-first; alvos de toque ≥ 44 px; mensagens de erro em linguagem simples, junto do campo.
- **RNF02 Segurança**: senhas com hash (Werkzeug/PBKDF2), proteção CSRF em todos os formulários, consultas SQL parametrizadas, bloqueio de redirecionamento externo, controle de acesso por perfil.
- **RNF03 Acessibilidade**: rótulos em todos os campos, `aria-invalid`, link "pular para o conteúdo", contraste AA.
- **RNF04 Portabilidade**: roda em qualquer SO com Python 3.10+; banco SQLite em arquivo.
- **RNF05 Qualidade**: testes automatizados de unidade, integração e interface; cobertura ≥ 80%.
