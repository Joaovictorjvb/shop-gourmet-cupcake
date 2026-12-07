# 2. Modelagem UML revisada

> Os diagramas estão em **Mermaid**, que o GitHub desenha automaticamente ao abrir este arquivo. Para editar, use https://mermaid.live.
> Revisões em relação ao PIT I: inclusão do ator **Lojista (Admin)**, do **Gateway de Pagamento** como ator externo, das classes `Pagamento`, `HistoricoStatus` e `Feedback`, e da máquina de estados do pedido.

## 2.1 Diagrama de casos de uso

```mermaid
flowchart LR
    C([👤 Cliente])
    V([👤 Visitante])
    A([👤 Lojista / Admin])
    T([👤 Testador])
    G([🏦 Gateway de Pagamento])

    subgraph Sistema Ateliê do Cupcake
        UC1((Navegar na vitrine))
        UC2((Buscar / filtrar sabores))
        UC3((Gerenciar carrinho))
        UC4((Criar conta))
        UC5((Entrar / sair))
        UC6((Finalizar pedido))
        UC7((Pagar pedido))
        UC8((Acompanhar pedido))
        UC9((Cancelar pedido))
        UC10((Gerenciar produtos e estoque))
        UC11((Atualizar status do pedido))
        UC12((Ver indicadores))
        UC13((Relatar bug / sugestão))
        UC14((Triar feedbacks))
    end

    V --- UC1 & UC2 & UC3 & UC4
    C --- UC1 & UC3 & UC5 & UC6 & UC8 & UC9
    UC6 -. include .-> UC7
    UC7 --- G
    A --- UC5 & UC10 & UC11 & UC12 & UC14
    T --- UC13
```

**Especificação resumida — UC06 Finalizar pedido**
- **Ator**: Cliente autenticado. **Pré-condição**: carrinho com ao menos 1 item.
- **Fluxo principal**: 1) cliente escolhe/cadastra endereço; 2) escolhe forma de pagamento; 3) confirma; 4) sistema valida endereço e pagamento (UC07); 5) baixa estoque, grava pedido, itens, pagamento e histórico em uma transação; 6) esvazia o carrinho e exibe o pedido.
- **Fluxos alternativos**: A1 CEP/UF inválidos → mensagem junto ao campo, dados preservados. A2 cartão inválido/recusado → nada é gravado. A3 estoque acabou durante a compra → rollback e aviso. A4 cliente não logado → redireciona ao login e retorna ao checkout com o carrinho.

## 2.2 Diagrama de classes (domínio / persistência)

```mermaid
classDiagram
    direction LR
    class Usuario {
        +int id
        +str nome
        +str email
        -str senha_hash
        +str telefone
        +str perfil  // cliente | admin
        +criar(nome, email, senha, telefone, perfil) int
        +autenticar(email, senha) Usuario
    }
    class Endereco {
        +int id
        +str logradouro
        +str numero
        +str complemento
        +str bairro
        +str cidade
        +str uf
        +str cep
        +criar(usuario_id, dados) int
    }
    class Categoria {
        +int id
        +str nome
    }
    class Produto {
        +int id
        +str nome
        +str descricao
        +decimal preco
        +int estoque
        +str imagem
        +bool ativo
        +listar(categoria, busca) list
        +criar(dados) int
        +atualizar(id, dados)
    }
    class Carrinho {
        +dict dados
        +adicionar(produto_id, qtd)
        +atualizar(produto_id, qtd)
        +remover(produto_id)
        +resumo() dict
    }
    class Pedido {
        +int id
        +str status
        +decimal subtotal
        +decimal taxa_entrega
        +decimal total
        +str observacao
        +criar(usuario, endereco, carrinho, metodo) int
        +alterar_status(novo)
        +cancelar_pelo_cliente()
    }
    class ItemPedido {
        +int quantidade
        +decimal preco_unitario
    }
    class Pagamento {
        +str metodo  // pix | cartao | dinheiro
        +str status  // pendente | aprovado | recusado
        +decimal valor
        +str codigo_transacao
        +str cartao_final
        +processar(metodo, valor, dados) dict
    }
    class HistoricoStatus {
        +str status
        +datetime registrado_em
    }
    class Feedback {
        +str nome_testador
        +str tipo
        +str tela
        +str descricao
        +str severidade
        +str screenshot
        +str status
    }
    Usuario "1" --> "0..*" Endereco : possui
    Usuario "1" --> "0..*" Pedido : faz
    Endereco "1" --> "0..*" Pedido : recebe
    Categoria "1" --> "0..*" Produto : agrupa
    Pedido "1" *-- "1..*" ItemPedido : contém
    Produto "1" --> "0..*" ItemPedido : vendido em
    Pedido "1" *-- "1" Pagamento : é pago por
    Pedido "1" *-- "1..*" HistoricoStatus : registra
    Carrinho ..> Produto : consulta
    Carrinho ..> Pedido : origina
```

## 2.3 Diagrama de sequência — Finalizar pedido com cartão

```mermaid
sequenceDiagram
    actor Cliente
    participant V as View (checkout.html + app.js)
    participant C as Controller (pedido.checkout)
    participant P as Model Pedido
    participant G as Model Pagamento (gateway simulado)
    participant DB as SQLite

    Cliente->>V: preenche endereço e cartão, toca "Confirmar e pagar"
    V->>V: valida campos obrigatórios e máscaras (JS)
    V->>C: POST /pedidos/checkout (+ token CSRF)
    C->>C: confere CSRF e login
    C->>P: criar(usuario, endereco, carrinho, "cartao", dados)
    P->>DB: confere se endereço pertence ao cliente
    P->>G: processar("cartao", total, dados)
    G-->>P: aprovado (código, final 1111)
    P->>DB: BEGIN, baixa estoque (estoque >= qtd)
    P->>DB: INSERT pedido, itens, pagamento, histórico
    P->>DB: COMMIT
    P-->>C: pedido_id
    C-->>V: redirect /pedidos/{id} + "Pedido realizado com sucesso!"
    alt cartão recusado ou dado inválido
        G-->>P: recusado / ErroValidacao
        P-->>C: ErroValidacao (nada gravado)
        C-->>V: 422 + mensagem junto ao campo
    end
```

## 2.4 Diagrama de atividades — Jornada de compra

```mermaid
flowchart TD
    I([Início]) --> A[Abrir vitrine]
    A --> B{Encontrou o sabor?}
    B -- Não --> B1[Buscar / filtrar categoria] --> B
    B -- Sim --> C[Adicionar ao carrinho]
    C --> D{Continuar comprando?}
    D -- Sim --> A
    D -- Não --> E[Finalizar pedido]
    E --> F{Está logado?}
    F -- Não --> F1[Entrar ou criar conta<br/>carrinho preservado] --> G
    F -- Sim --> G[Informar endereço e pagamento]
    G --> H{Dados válidos e pagamento aprovado?}
    H -- Não --> H1[Exibir mensagem de erro no campo] --> G
    H -- Sim --> J[Gravar pedido e baixar estoque]
    J --> K[Acompanhar etapas da entrega]
    K --> Z([Fim])
```

## 2.5 Diagrama de estados — Pedido

```mermaid
stateDiagram-v2
    [*] --> aguardando_pagamento : pagamento pendente
    [*] --> confirmado : Pix/cartão aprovado ou dinheiro
    aguardando_pagamento --> confirmado
    aguardando_pagamento --> cancelado
    confirmado --> em_preparo
    confirmado --> cancelado : cliente ou loja (estoque devolvido)
    em_preparo --> saiu_para_entrega
    saiu_para_entrega --> entregue : dinheiro passa a "aprovado"
    entregue --> [*]
    cancelado --> [*]
```

## 2.6 Diagrama de componentes (MVC)

```mermaid
flowchart LR
    subgraph Navegador
      H[HTML Jinja2] --- CSS[estilo.css] --- JS[app.js]
    end
    subgraph Flask
      CT[Controllers / Blueprints<br/>catalogo, auth, carrinho,<br/>pedido, admin, feedback, erros]
      M[Models<br/>Usuario, Endereco, Produto, Categoria,<br/>Carrinho, Pedido, Pagamento, Feedback]
      U[utils: CSRF, login, moeda]
    end
    DB[(SQLite<br/>cupcake.db)]
    Navegador -- HTTP --> CT
    CT --> M --> DB
    CT -- render_template --> H
    U -.-> CT
```
