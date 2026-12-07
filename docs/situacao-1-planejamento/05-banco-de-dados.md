# 5. Banco de dados — projeto físico e dicionário de dados

## 5.1 Projeto físico

- **SGBD**: SQLite 3 (arquivo `instance/cupcake.db`). Escolhido por não exigir servidor, facilitando a correção pelos tutores e a hospedagem gratuita. O script é ANSI e migra para MySQL/PostgreSQL trocando `INTEGER PRIMARY KEY AUTOINCREMENT` por `AUTO_INCREMENT`/`SERIAL`.
- **Script de criação**: [`database/schema.sql`](../../database/schema.sql) (tabelas, chaves, `CHECK`, `UNIQUE` e índices).
- **Carga inicial**: [`database/seed.sql`](../../database/seed.sql) (4 categorias e 10 produtos). O administrador é criado pelo comando `flask --app run init-db`, que gera o hash da senha.
- **Integridade referencial**: `PRAGMA foreign_keys = ON` em toda conexão; `ON DELETE CASCADE` em endereço, itens, pagamento e histórico.
- **Índices**: `idx_endereco_usuario`, `idx_produto_categoria`, `idx_pedido_usuario`, `idx_pedido_status`, `idx_historico_pedido` (cobrem as consultas de "meus pedidos", filtro por status e vitrine por categoria).
- **Transação**: a criação do pedido (baixa de estoque + pedido + itens + pagamento + histórico) é atômica; qualquer falha faz `ROLLBACK`.
- **Concorrência de estoque**: `UPDATE produto SET estoque = estoque - ? WHERE id = ? AND estoque >= ?` impede estoque negativo mesmo com duas compras simultâneas.
- **Segurança**: todas as consultas usam parâmetros (`?`), o que evita SQL Injection; senhas só como hash; dados de cartão não são gravados (apenas os 4 últimos dígitos).

### Como criar o banco

```bash
pip install -r requirements.txt
flask --app run init-db      # cria tabelas + dados iniciais + admin
sqlite3 instance/cupcake.db ".tables"
```

## 5.2 Dicionário de dados

### Tabela `usuario`

Pessoas que acessam o sistema (clientes e lojista).

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK, autoincremento | Identificador do usuário |
| `nome` | VARCHAR(100) | NOT NULL | Nome completo (mín. 3 caracteres) |
| `email` | VARCHAR(120) | NOT NULL, UNIQUE | E-mail de login, guardado em minúsculas |
| `senha_hash` | VARCHAR(255) | NOT NULL | Hash PBKDF2/scrypt da senha (nunca a senha pura) |
| `telefone` | VARCHAR(20) | NULL | Celular só com dígitos (10 ou 11) |
| `perfil` | VARCHAR(10) | NOT NULL, DEFAULT 'cliente', CHECK (cliente, admin) | Define o acesso ao painel |
| `criado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data do cadastro |

### Tabela `endereco`

Endereços de entrega do cliente.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `usuario_id` | INTEGER | FK → usuario.id, NOT NULL, ON DELETE CASCADE | Dono do endereço |
| `logradouro` | VARCHAR(150) | NOT NULL | Rua/avenida |
| `numero` | VARCHAR(10) | NOT NULL | Número (texto, aceita 's/n') |
| `complemento` | VARCHAR(60) | NULL | Apto, bloco etc. |
| `bairro` | VARCHAR(80) | NOT NULL | Bairro |
| `cidade` | VARCHAR(80) | NOT NULL | Cidade |
| `uf` | CHAR(2) | NOT NULL (validada contra as 27 UFs) | Sigla do estado |
| `cep` | CHAR(8) | NOT NULL, CHECK length = 8 | CEP só com dígitos |

### Tabela `categoria`

Agrupamento da vitrine.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `nome` | VARCHAR(50) | NOT NULL, UNIQUE | Ex.: Clássicos, Veganos |

### Tabela `produto`

Cupcakes vendidos.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `categoria_id` | INTEGER | FK → categoria.id, NOT NULL | Categoria |
| `nome` | VARCHAR(80) | NOT NULL | Nome do sabor |
| `descricao` | VARCHAR(500) | NOT NULL | Descrição (mín. 10 caracteres) |
| `preco` | DECIMAL(8,2) | NOT NULL, CHECK > 0 | Preço unitário em R$ |
| `estoque` | INTEGER | NOT NULL, DEFAULT 0, CHECK >= 0 | Unidades disponíveis |
| `imagem` | VARCHAR(120) | NOT NULL | Arquivo da imagem em static/img |
| `ativo` | BOOLEAN | NOT NULL, DEFAULT 1 | Se aparece na vitrine |
| `criado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data do cadastro |

### Tabela `pedido`

Cabeçalho do pedido.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Número do pedido |
| `usuario_id` | INTEGER | FK → usuario.id, NOT NULL | Cliente |
| `endereco_id` | INTEGER | FK → endereco.id, NOT NULL | Endereço de entrega |
| `status` | VARCHAR(25) | NOT NULL, CHECK (aguardando_pagamento, confirmado, em_preparo, saiu_para_entrega, entregue, cancelado) | Etapa atual |
| `subtotal` | DECIMAL(10,2) | NOT NULL, CHECK >= 0 | Soma dos itens |
| `taxa_entrega` | DECIMAL(8,2) | NOT NULL, DEFAULT 0 | R$ 7,00 ou 0 (≥ R$ 80) |
| `total` | DECIMAL(10,2) | NOT NULL, CHECK >= 0 | subtotal + taxa_entrega |
| `observacao` | VARCHAR(250) | NULL | Instruções do cliente |
| `criado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data/hora do pedido |
| `atualizado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Última mudança de status |

### Tabela `item_pedido`

Itens de cada pedido (associativa Pedido × Produto).

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `pedido_id` | INTEGER | FK → pedido.id, NOT NULL, ON DELETE CASCADE | Pedido |
| `produto_id` | INTEGER | FK → produto.id, NOT NULL | Produto |
| `quantidade` | INTEGER | NOT NULL, CHECK > 0 | Unidades (máx. 20 pela regra de negócio) |
| `preco_unitario` | DECIMAL(8,2) | NOT NULL, CHECK > 0 | Preço no momento da compra |
| `(pedido_id, produto_id)` | — | UNIQUE | Um produto aparece uma vez por pedido |

### Tabela `pagamento`

Pagamento do pedido (1:1).

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `pedido_id` | INTEGER | FK → pedido.id, NOT NULL, UNIQUE | Pedido pago |
| `metodo` | VARCHAR(10) | NOT NULL, CHECK (pix, cartao, dinheiro) | Forma de pagamento |
| `status` | VARCHAR(10) | NOT NULL, DEFAULT 'pendente', CHECK (pendente, aprovado, recusado) | Situação |
| `valor` | DECIMAL(10,2) | NOT NULL, CHECK >= 0 | Valor cobrado |
| `codigo_transacao` | VARCHAR(40) | NULL | Código devolvido pelo gateway (simulado) |
| `cartao_final` | CHAR(4) | NULL | Só os 4 últimos dígitos (o número completo e o CVV nunca são gravados) |
| `criado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data/hora |

### Tabela `historico_status`

Linha do tempo do pedido.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `pedido_id` | INTEGER | FK → pedido.id, NOT NULL, ON DELETE CASCADE | Pedido |
| `status` | VARCHAR(25) | NOT NULL | Status registrado |
| `registrado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Quando mudou |

### Tabela `feedback`

Relatos da validação por pares.

| Coluna | Tipo | Restrições | Descrição |
|---|---|---|---|
| `id` | INTEGER | PK | Identificador |
| `nome_testador` | VARCHAR(100) | NOT NULL | Quem testou |
| `email_testador` | VARCHAR(120) | NULL | Contato |
| `tipo` | VARCHAR(10) | NOT NULL, CHECK (bug, sugestao, elogio) | Tipo do relato |
| `tela` | VARCHAR(60) | NOT NULL | Tela onde ocorreu |
| `descricao` | VARCHAR(1000) | NOT NULL | O que aconteceu |
| `passos` | VARCHAR(1000) | NULL | Passos para reproduzir |
| `severidade` | VARCHAR(10) | NOT NULL, DEFAULT 'baixa', CHECK (baixa, media, alta, critica) | Gravidade |
| `dispositivo` | VARCHAR(80) | NULL | Aparelho/navegador |
| `screenshot` | VARCHAR(120) | NULL | Arquivo do snapshot em static/uploads |
| `status` | VARCHAR(12) | NOT NULL, DEFAULT 'aberto', CHECK (aberto, em_analise, corrigido, descartado) | Triagem |
| `criado_em` | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Data do relato |
