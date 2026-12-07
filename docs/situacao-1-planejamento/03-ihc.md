# 3. IHC — Interface Humano-Computador

## 3.1 Princípios aplicados
| Princípio (Nielsen / Shneiderman) | Como aparece no app |
|---|---|
| Visibilidade do estado do sistema | Contador de itens no ícone do carrinho; linha do tempo do pedido; botão "Processando pagamento..." enquanto envia |
| Correspondência com o mundo real | Linguagem de loja ("Vitrine", "Finalizar pedido", "Saiu para entrega"); preços em R$ 0,00 |
| Controle e liberdade | "Continuar comprando", "Voltar à vitrine", remover item, cancelar pedido com confirmação |
| Consistência | Mesmo botão primário rosa, mesmos chips de filtro e cartões em todas as telas |
| Prevenção de erros | Máscaras (CEP, telefone, cartão, validade), limite de quantidade, confirmação antes de cancelar, botão desabilitado após o envio (evita pedido duplicado) |
| Reconhecer em vez de lembrar | Endereços salvos aparecem para escolha; carrinho mantido ao entrar ou criar conta |
| Ajuda a reconhecer e corrigir erros | Mensagem junto ao campo, campo em vermelho com foco automático, dados digitados preservados |
| Design minimalista | Uma ação principal por tela; barra inferior com 4 destinos |
| Acessibilidade | Rótulos em todos os campos, `aria-invalid`, "pular para o conteúdo", alvos ≥ 44 px, contraste AA |

## 3.2 Mapa conceitual / mapa de navegação

```mermaid
mindmap
  root((Ateliê do Cupcake))
    Vitrine
      Categorias
      Busca
      Detalhe do produto
        Quantidade
        Adicionar ao carrinho
    Carrinho
      Alterar quantidade
      Remover
      Frete e total
      Finalizar pedido
        Login / Cadastro
        Endereço
        Pagamento
          Pix
          Cartão
          Dinheiro
    Pedidos
      Lista
      Acompanhamento por etapas
      Cancelar
    Feedback
      Bug
      Sugestão
      Snapshot
    Painel do lojista
      Indicadores
      Pedidos e status
      Produtos e estoque
      Feedbacks
```

## 3.3 Telas (protótipo funcional incrementado)
O protótipo de baixa fidelidade do PIT I foi substituído pelo **protótipo funcional** (o próprio sistema). As capturas abaixo estão em `prototipo/` (celular 390 px e desktop 1280 px).

| Tela | Arquivo | Objetivo |
|---|---|---|
| Vitrine | `prototipo/tela-01-vitrine.png` | Navegar, filtrar e adicionar rápido |
| Detalhe do produto | `prototipo/tela-02-detalhe-produto.png` | Ver descrição, estoque e escolher quantidade |
| Login com erro | `prototipo/tela-03-login-erro.png` | Exemplo de mensagem de erro |
| Carrinho | `prototipo/tela-04-carrinho.png` | Ajustar itens, ver frete e quanto falta para frete grátis |
| Checkout | `prototipo/tela-05-checkout.png` | Endereço, pagamento e resumo em uma tela |
| Checkout com CEP inválido | `prototipo/tela-06-checkout-erro-cep.png` | Erro junto ao campo, dados preservados |
| Acompanhamento do pedido | `prototipo/tela-07-pedido-acompanhamento.png` | Etapas da entrega e pagamento |
| Meus pedidos | `prototipo/tela-08-meus-pedidos.png` | Histórico do cliente |
| Formulário de feedback | `prototipo/tela-09-feedback.png` | Validação por pares |
| Painel (desktop) | `prototipo/tela-10-admin-painel-desktop.png` | Indicadores e pedidos recentes |
| Produtos (desktop) | `prototipo/tela-11-admin-produtos-desktop.png` | CRUD e estoque baixo destacado |
| Vitrine (desktop) | `prototipo/tela-12-vitrine-desktop.png` | Layout responsivo em 4 colunas |

## 3.4 Catálogo de mensagens

| Código | Situação | Mensagem exibida | Tipo |
|---|---|---|---|
| M01 | Campo obrigatório vazio (navegador) | "Este campo é obrigatório." | Erro no campo |
| M02 | Formato inválido (navegador) | "Formato inválido. Confira o que foi digitado." | Erro no campo |
| M03 | Nome curto | "Informe seu nome completo (mínimo 3 letras)." | Erro |
| M04 | E-mail inválido | "Informe um e-mail válido, por exemplo nome@dominio.com." | Erro |
| M05 | Senha fraca | "A senha deve ter pelo menos 8 caracteres, com letras e números." | Erro |
| M06 | Senhas diferentes | "As senhas digitadas não são iguais." | Erro |
| M07 | E-mail já usado | "Este e-mail já está cadastrado. Use a opção Entrar." | Erro |
| M08 | Login inválido | "E-mail ou senha incorretos." (não revela qual dos dois) | Erro |
| M09 | Acesso sem login | "Entre na sua conta para continuar." | Aviso |
| M10 | Estoque insuficiente | "Só temos N unidade(s) de "X" no momento." | Erro |
| M11 | Limite por sabor | "Limite de 20 unidades por sabor em cada pedido." | Erro |
| M12 | Carrinho vazio no checkout | "Seu carrinho está vazio. Escolha seus cupcakes primeiro." | Aviso |
| M13 | CEP inválido | "CEP inválido: informe os 8 dígitos (ex.: 01310-100)." | Erro |
| M14 | UF inválida | "UF inválida: use a sigla do estado (ex.: SP)." | Erro |
| M15 | Cartão inválido | "Número do cartão inválido. Confira os dígitos." | Erro |
| M16 | Cartão vencido | "Cartão vencido. Use outro cartão ou forma de pagamento." | Erro |
| M17 | Cartão recusado | "Pagamento recusado pela operadora do cartão. Tente outro cartão ou use Pix." | Erro |
| M18 | Estoque acabou durante a compra | "O estoque de "X" acabou enquanto você comprava. Ajuste o carrinho." | Erro |
| M19 | Pedido criado | "Pedido #N realizado com sucesso!" | Sucesso |
| M20 | Cancelamento bloqueado | "O pedido já está em preparo e não pode mais ser cancelado pelo app. Fale com a loja pelo WhatsApp." | Erro |
| M21 | Transição de status inválida | "Não é possível mudar o pedido de "A" para "B"." | Erro (admin) |
| M22 | Snapshot inválido | "O snapshot deve ser uma imagem PNG, JPG, GIF ou WEBP." | Erro |
| M23 | Sessão expirada (CSRF) | "Sua sessão expirou. Recarregue a página e tente novamente." | Página 400 |
| M24 | Página inexistente | "O cupcake que você procura não está mais na vitrine." | Página 404 |
| M25 | Sem permissão | "Você não tem permissão para acessar esta página." | Página 403 |
| M26 | Erro interno | "Algo deu errado do nosso lado. Tente novamente em instantes." | Página 500 |

## 3.5 Guia visual
- **Cores**: primária `#c2185b` (rosa framboesa), escura `#8e0f42`, fundo `#fff8fb`, sucesso `#1b7a3d`, erro `#b3261e`.
- **Tipografia**: fonte do sistema (carrega instantaneamente no celular).
- **Layout**: 2 colunas no celular, 3 no tablet, 4 no desktop; barra de navegação fixa no rodapé.
