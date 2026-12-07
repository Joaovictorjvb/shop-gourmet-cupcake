# 🧁 Ateliê do Cupcake

Aplicação web **mobile-first** para a loja virtual de cupcakes gourmet: vitrine, carrinho, cadastro, pagamento (simulado), acompanhamento de pedidos, painel do lojista e formulário de validação por pares.

Projeto Integrador Transdisciplinar em Engenharia de Software II — **João Victor Barbosa Nery** (RGM 34383051).
Continuação da especificação ágil feita no PIT I (Situação-problema 1).

| | |
|---|---|
| Back-end | Python 3.10+ · Flask 3 · padrão **MVC** |
| Front-end | HTML5 (Jinja2) · CSS3 · JavaScript puro |
| Banco | SQLite 3 |
| Testes | pytest · Playwright · node:test · 65 testes · 91% de cobertura |

## Estrutura do repositório

```
├── app/                        # código (MVC)
│   ├── models/                 #   Model
│   ├── controllers/            #   Controller
│   ├── views/templates/        #   View (HTML)
│   └── static/                 #   CSS, JS, imagens
├── database/                   # schema.sql (projeto físico) e seed.sql
├── tests/                      # unit/ integration/ e2e/ frontend/
└── docs/
    ├── situacao-1-planejamento/        # escopo, UML, IHC, modelagem de dados, dicionário
    ├── situacao-2-desenvolvimento/     # arquitetura MVC e rotas
    └── situacao-3-testes-validacao/    # plano/relatório de testes, formulário, laudo, refinamento, vídeo
```

## Como executar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
flask --app run init-db          # cria o banco com 10 cupcakes e o usuário admin
flask --app run run              # abre em http://127.0.0.1:5000
```

**Acessos de demonstração**
- Lojista: `admin@cupcakegourmet.com` / `Admin@123` (troque com as variáveis `ADMIN_EMAIL` e `ADMIN_SENHA` antes do `init-db`).
- Cartão aprovado: `4111 1111 1111 1111`, validade futura, CVV `123`. Cartão recusado: `4000 0000 0002 0000`. Nenhuma cobrança é real.

## Como testar

```bash
pip install -r requirements-dev.txt
playwright install chromium
pytest --cov=app                                  # unidade + integração + interface
node --test tests/frontend/mascaras.test.js       # JavaScript
```

## Hospedagem gratuita (sugestão: PythonAnywhere)
1. Crie uma conta em pythonanywhere.com → **Consoles → Bash** → `git clone <link deste repositório>`.
2. `cd cupcake-gourmet && pip install --user -r requirements.txt && flask --app run init-db`.
3. **Web → Add a new web app → Manual configuration (Python 3.10+)**. No arquivo WSGI: 
   ```python
   import sys; sys.path.insert(0, "/home/<seu_usuario>/cupcake-gourmet")
   import os; os.environ["SECRET_KEY"] = "<uma-chave-longa-aleatoria>"
   from run import app as application
   ```
4. Em **Static files**, mapeie `/static/` para `/home/<seu_usuario>/cupcake-gourmet/app/static`. Clique em **Reload**.

## Documentação
Comece por [`docs/situacao-1-planejamento/01-escopo-revisado.md`](docs/situacao-1-planejamento/01-escopo-revisado.md). Os diagramas UML e de banco estão em Mermaid e aparecem desenhados no próprio GitHub.
