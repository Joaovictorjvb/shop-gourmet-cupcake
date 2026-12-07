-- =====================================================================
-- Ateliê do Cupcake - Projeto Físico do Banco de Dados
-- SGBD: SQLite 3 (compatível com MySQL/PostgreSQL com ajustes mínimos
-- de tipos: INTEGER PRIMARY KEY AUTOINCREMENT -> SERIAL / AUTO_INCREMENT)
-- Modelo lógico normalizado até a 3ª Forma Normal (3FN).
-- =====================================================================
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS feedback;
DROP TABLE IF EXISTS historico_status;
DROP TABLE IF EXISTS pagamento;
DROP TABLE IF EXISTS item_pedido;
DROP TABLE IF EXISTS pedido;
DROP TABLE IF EXISTS produto;
DROP TABLE IF EXISTS categoria;
DROP TABLE IF EXISTS endereco;
DROP TABLE IF EXISTS usuario;

-- Pessoas que acessam o sistema (clientes e administradores da loja)
CREATE TABLE usuario (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        VARCHAR(100) NOT NULL,
    email       VARCHAR(120) NOT NULL UNIQUE,
    senha_hash  VARCHAR(255) NOT NULL,
    telefone    VARCHAR(20),
    perfil      VARCHAR(10)  NOT NULL DEFAULT 'cliente'
                CHECK (perfil IN ('cliente', 'admin')),
    criado_em   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Endereços de entrega (um cliente pode ter vários)
CREATE TABLE endereco (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER      NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    logradouro  VARCHAR(150) NOT NULL,
    numero      VARCHAR(10)  NOT NULL,
    complemento VARCHAR(60),
    bairro      VARCHAR(80)  NOT NULL,
    cidade      VARCHAR(80)  NOT NULL,
    uf          CHAR(2)      NOT NULL,
    cep         CHAR(8)      NOT NULL CHECK (length(cep) = 8)
);
CREATE INDEX idx_endereco_usuario ON endereco(usuario_id);

-- Categorias da vitrine (Clássicos, Recheados, Veganos...)
CREATE TABLE categoria (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  VARCHAR(50) NOT NULL UNIQUE
);

-- Cupcakes vendidos pela loja
CREATE TABLE produto (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id  INTEGER       NOT NULL REFERENCES categoria(id),
    nome          VARCHAR(80)   NOT NULL,
    descricao     VARCHAR(500)  NOT NULL,
    preco         DECIMAL(8,2)  NOT NULL CHECK (preco > 0),
    estoque       INTEGER       NOT NULL DEFAULT 0 CHECK (estoque >= 0),
    imagem        VARCHAR(120)  NOT NULL DEFAULT 'cupcake-rosa.svg',
    ativo         BOOLEAN       NOT NULL DEFAULT 1,
    criado_em     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_produto_categoria ON produto(categoria_id);

-- Pedido (cabeçalho). Os valores são gravados no momento da compra.
CREATE TABLE pedido (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id     INTEGER      NOT NULL REFERENCES usuario(id),
    endereco_id    INTEGER      NOT NULL REFERENCES endereco(id),
    status         VARCHAR(25)  NOT NULL DEFAULT 'aguardando_pagamento'
                   CHECK (status IN ('aguardando_pagamento', 'confirmado',
                                     'em_preparo', 'saiu_para_entrega',
                                     'entregue', 'cancelado')),
    subtotal       DECIMAL(10,2) NOT NULL CHECK (subtotal >= 0),
    taxa_entrega   DECIMAL(8,2)  NOT NULL DEFAULT 0 CHECK (taxa_entrega >= 0),
    total          DECIMAL(10,2) NOT NULL CHECK (total >= 0),
    observacao     VARCHAR(250),
    criado_em      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_pedido_usuario ON pedido(usuario_id);
CREATE INDEX idx_pedido_status ON pedido(status);

-- Itens do pedido (entidade associativa Pedido x Produto)
CREATE TABLE item_pedido (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id       INTEGER      NOT NULL REFERENCES pedido(id) ON DELETE CASCADE,
    produto_id      INTEGER      NOT NULL REFERENCES produto(id),
    quantidade      INTEGER      NOT NULL CHECK (quantidade > 0),
    preco_unitario  DECIMAL(8,2) NOT NULL CHECK (preco_unitario > 0),
    UNIQUE (pedido_id, produto_id)
);

-- Pagamento (1:1 com pedido)
CREATE TABLE pagamento (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id         INTEGER      NOT NULL UNIQUE REFERENCES pedido(id) ON DELETE CASCADE,
    metodo            VARCHAR(10)  NOT NULL CHECK (metodo IN ('pix', 'cartao', 'dinheiro')),
    status            VARCHAR(10)  NOT NULL DEFAULT 'pendente'
                      CHECK (status IN ('pendente', 'aprovado', 'recusado')),
    valor             DECIMAL(10,2) NOT NULL CHECK (valor >= 0),
    codigo_transacao  VARCHAR(40),
    cartao_final      CHAR(4),
    criado_em         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Linha do tempo do pedido (rastreamento da entrega)
CREATE TABLE historico_status (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id      INTEGER     NOT NULL REFERENCES pedido(id) ON DELETE CASCADE,
    status         VARCHAR(25) NOT NULL,
    registrado_em  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_historico_pedido ON historico_status(pedido_id);

-- Formulário de validação por pares (bugs, sugestões e snapshots)
CREATE TABLE feedback (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_testador    VARCHAR(100) NOT NULL,
    email_testador   VARCHAR(120),
    tipo             VARCHAR(10)  NOT NULL CHECK (tipo IN ('bug', 'sugestao', 'elogio')),
    tela             VARCHAR(60)  NOT NULL,
    descricao        VARCHAR(1000) NOT NULL,
    passos           VARCHAR(1000),
    severidade       VARCHAR(10)  NOT NULL DEFAULT 'baixa'
                     CHECK (severidade IN ('baixa', 'media', 'alta', 'critica')),
    dispositivo      VARCHAR(80),
    screenshot       VARCHAR(120),
    status           VARCHAR(12)  NOT NULL DEFAULT 'aberto'
                     CHECK (status IN ('aberto', 'em_analise', 'corrigido', 'descartado')),
    criado_em        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
