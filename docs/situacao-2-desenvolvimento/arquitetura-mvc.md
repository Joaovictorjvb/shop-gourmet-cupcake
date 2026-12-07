# Situação 2 — Desenvolvimento da solução

## Ficha técnica
| Item | Escolha |
|---|---|
| Linguagem do back-end | **Python 3.10+** com **Flask 3** |
| Padrão de projeto | **MVC** (Model-View-Controller) |
| Front-end | HTML5 (templates Jinja2), CSS3 (mobile-first, sem framework) e JavaScript puro |
| Banco de dados | SQLite 3 (script SQL portável para MySQL/PostgreSQL) |
| Testes | pytest (unidade e integração), Playwright (interface/E2E), node:test (JavaScript), pytest-cov (cobertura) |
| Modo de codificação | Tradicional |
| Plataforma | Web responsiva (celular, tablet e desktop) |

## Como o MVC foi aplicado

```
app/
├── __init__.py          # create_app(): configuração e registro dos blueprints
├── utils.py             # CSRF, login/admin obrigatório, formatação de moeda, ErroValidacao
├── models/              # M — regras de negócio + acesso ao banco
│   ├── db.py            #   conexão SQLite e comando init-db
│   ├── usuario.py       #   Usuario, Endereco
│   ├── produto.py       #   Produto, Categoria
│   ├── pedido.py        #   Carrinho, Pedido (frete, estoque, máquina de estados)
│   ├── pagamento.py     #   gateway simulado (Pix, cartão/Luhn, dinheiro)
│   └── feedback.py      #   validação por pares
├── controllers/         # C — rotas HTTP (Blueprints), sem SQL
│   ├── catalogo.py  auth.py  carrinho.py  pedido.py  admin.py  feedback.py  erros.py
├── views/templates/     # V — HTML (Jinja2)
└── static/              # V — css/estilo.css, js/app.js, img/ (fotos .jpg dos produtos e logo .svg)
```

- **Model** não conhece HTTP: recebe dados, valida e lança `ErroValidacao` com uma mensagem para o usuário.
- **Controller** só traduz a requisição, chama o Model e escolhe a View (ou redireciona).
- **View** só apresenta; o JavaScript melhora a experiência (máscaras, validação antecipada, passo de quantidade), mas o sistema funciona sem ele, porque o servidor valida tudo de novo.

## Tratamento de erros
- Erros de negócio → `ErroValidacao` → mensagem junto ao campo + status 422, preservando o que foi digitado.
- Erros HTTP 400/403/404/413/500 → página amigável com botão "Voltar à vitrine" (`controllers/erros.py`).
- Operações com várias tabelas → transação com `rollback` em caso de falha.

## Rotas principais
| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Vitrine (`?categoria=`, `?q=`) |
| GET | `/produto/<id>` | Detalhe |
| GET/POST | `/conta/cadastro`, `/conta/entrar` · POST `/conta/sair` | Autenticação |
| GET · POST | `/carrinho/` · `/carrinho/adicionar|atualizar|remover/<id>` | Carrinho |
| GET | `/carrinho/resumo.json` | Resumo em JSON (contador) |
| GET/POST | `/pedidos/checkout` | Finalizar pedido |
| GET | `/pedidos/`, `/pedidos/<id>` · POST `/pedidos/<id>/cancelar` | Pedidos do cliente |
| GET | `/admin/`, `/admin/pedidos`, `/admin/produtos`, `/admin/feedbacks` | Painel do lojista |
| GET/POST | `/feedback/` | Formulário de validação por pares |
