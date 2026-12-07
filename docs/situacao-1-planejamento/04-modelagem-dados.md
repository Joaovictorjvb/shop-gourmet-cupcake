# 4. Modelagem de dados

Derivada do diagrama de classes de persistência (seção 2.2). `Carrinho` **não é persistido** (vive na sessão do navegador), por isso não vira tabela.

## 4.1 Projeto conceitual (Modelo Entidade-Relacionamento)

```mermaid
erDiagram
    USUARIO ||--o{ ENDERECO : possui
    USUARIO ||--o{ PEDIDO : faz
    ENDERECO ||--o{ PEDIDO : "é destino de"
    CATEGORIA ||--o{ PRODUTO : agrupa
    PEDIDO ||--|{ ITEM_PEDIDO : contem
    PRODUTO ||--o{ ITEM_PEDIDO : "aparece em"
    PEDIDO ||--|| PAGAMENTO : "é pago por"
    PEDIDO ||--|{ HISTORICO_STATUS : registra
    FEEDBACK {
        string tipo
        string tela
        string descricao
    }
```

Entidades e cardinalidades:
- Um **Usuário** possui 0..N **Endereços** e faz 0..N **Pedidos**.
- Uma **Categoria** agrupa 0..N **Produtos**.
- **Pedido** e **Produto** têm relação N:N, resolvida pela entidade associativa **Item do Pedido** (guarda quantidade e preço do momento).
- Cada **Pedido** tem exatamente 1 **Pagamento** e 1..N registros de **Histórico de Status**.
- **Feedback** é independente (o testador pode não ter conta).

## 4.2 Projeto lógico (relacional)

```mermaid
erDiagram
    usuario {
        INTEGER id PK
        VARCHAR nome
        VARCHAR email UK
        VARCHAR senha_hash
        VARCHAR telefone
        VARCHAR perfil
        DATETIME criado_em
    }
    endereco {
        INTEGER id PK
        INTEGER usuario_id FK
        VARCHAR logradouro
        VARCHAR numero
        VARCHAR complemento
        VARCHAR bairro
        VARCHAR cidade
        CHAR uf
        CHAR cep
    }
    categoria {
        INTEGER id PK
        VARCHAR nome UK
    }
    produto {
        INTEGER id PK
        INTEGER categoria_id FK
        VARCHAR nome
        VARCHAR descricao
        DECIMAL preco
        INTEGER estoque
        VARCHAR imagem
        BOOLEAN ativo
        DATETIME criado_em
    }
    pedido {
        INTEGER id PK
        INTEGER usuario_id FK
        INTEGER endereco_id FK
        VARCHAR status
        DECIMAL subtotal
        DECIMAL taxa_entrega
        DECIMAL total
        VARCHAR observacao
        DATETIME criado_em
        DATETIME atualizado_em
    }
    item_pedido {
        INTEGER id PK
        INTEGER pedido_id FK
        INTEGER produto_id FK
        INTEGER quantidade
        DECIMAL preco_unitario
    }
    pagamento {
        INTEGER id PK
        INTEGER pedido_id FK,UK
        VARCHAR metodo
        VARCHAR status
        DECIMAL valor
        VARCHAR codigo_transacao
        CHAR cartao_final
        DATETIME criado_em
    }
    historico_status {
        INTEGER id PK
        INTEGER pedido_id FK
        VARCHAR status
        DATETIME registrado_em
    }
    feedback {
        INTEGER id PK
        VARCHAR nome_testador
        VARCHAR email_testador
        VARCHAR tipo
        VARCHAR tela
        VARCHAR descricao
        VARCHAR passos
        VARCHAR severidade
        VARCHAR dispositivo
        VARCHAR screenshot
        VARCHAR status
        DATETIME criado_em
    }
    usuario ||--o{ endereco : ""
    usuario ||--o{ pedido : ""
    endereco ||--o{ pedido : ""
    categoria ||--o{ produto : ""
    pedido ||--|{ item_pedido : ""
    produto ||--o{ item_pedido : ""
    pedido ||--|| pagamento : ""
    pedido ||--|{ historico_status : ""
```

Notação textual:
- usuario(**id**, nome, email, senha_hash, telefone, perfil, criado_em)
- endereco(**id**, *usuario_id*→usuario, logradouro, numero, complemento, bairro, cidade, uf, cep)
- categoria(**id**, nome)
- produto(**id**, *categoria_id*→categoria, nome, descricao, preco, estoque, imagem, ativo, criado_em)
- pedido(**id**, *usuario_id*→usuario, *endereco_id*→endereco, status, subtotal, taxa_entrega, total, observacao, criado_em, atualizado_em)
- item_pedido(**id**, *pedido_id*→pedido, *produto_id*→produto, quantidade, preco_unitario) — único (pedido_id, produto_id)
- pagamento(**id**, *pedido_id*→pedido [único], metodo, status, valor, codigo_transacao, cartao_final, criado_em)
- historico_status(**id**, *pedido_id*→pedido, status, registrado_em)
- feedback(**id**, nome_testador, email_testador, tipo, tela, descricao, passos, severidade, dispositivo, screenshot, status, criado_em)

## 4.3 Normalização

| Forma normal | Verificação |
|---|---|
| **1FN** | Todos os atributos são atômicos. O endereço, que no PIT I era um texto único no cliente, foi decomposto (logradouro, número, bairro, cidade, UF, CEP) e separado em tabela própria, pois um cliente pode ter vários endereços (grupo repetitivo). Os itens do pedido saíram do pedido para `item_pedido`. |
| **2FN** | Todas as tabelas têm chave primária simples (`id`), então não há dependência parcial. Em `item_pedido`, quantidade e preço dependem do par (pedido, produto) inteiro, garantido por `UNIQUE(pedido_id, produto_id)`. |
| **3FN** | Não há dependência transitiva: o nome da categoria está em `categoria`, e não repetido em `produto`; dados do cliente não são copiados no pedido. |

**Desnormalizações conscientes** (justificadas por regra de negócio):
- `item_pedido.preco_unitario` guarda o preço **do momento da compra**. Se o preço do produto mudar, o pedido antigo continua correto.
- `pedido.subtotal`, `taxa_entrega` e `total` são gravados para ter valor histórico e auditável (a regra de frete pode mudar).
