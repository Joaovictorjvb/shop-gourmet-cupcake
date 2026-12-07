import io

from tests.conftest import ENDERECO


def test_vitrine_lista_produtos(client):
    r = client.get("/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "Chocolate Belga" in html and "Red Velvet" in html


def test_busca_sem_resultado_mostra_mensagem(client):
    assert "Nenhum cupcake encontrado" in client.get("/?q=jiló").get_data(as_text=True)


def test_produto_inexistente_retorna_404_amigavel(client):
    r = client.get("/produto/999")
    assert r.status_code == 404 and "Voltar à vitrine" in r.get_data(as_text=True)


def test_post_sem_csrf_e_rejeitado(client):
    r = client.post("/carrinho/adicionar/1", data={"quantidade": 1})
    assert r.status_code == 400


def test_cadastro_e_login(nav):
    r = nav.cadastrar()
    assert r.status_code == 302
    nav.post("/conta/sair", origem="/")
    r = nav.post("/conta/entrar", {"email": "ana@teste.com", "senha": "Senha123"}, follow_redirects=True)
    assert "Olá, Ana" in r.get_data(as_text=True)


def test_cadastro_com_senhas_diferentes(nav):
    r = nav.post("/conta/cadastro", {"nome": "Ana Souza", "email": "a@b.com", "senha": "Senha123",
                                     "confirmar_senha": "Outra123"}, origem="/conta/cadastro")
    assert r.status_code == 422 and "não são iguais" in r.get_data(as_text=True)


def test_login_invalido_mostra_erro(nav):
    r = nav.post("/conta/entrar", {"email": "x@y.com", "senha": "errada"})
    assert r.status_code == 401 and "E-mail ou senha incorretos" in r.get_data(as_text=True)


def test_redirect_externo_e_bloqueado(nav):
    nav.cadastrar()
    nav.post("/conta/sair", origem="/")
    r = nav.post("/conta/entrar?proximo=//site-malicioso.com", {"email": "ana@teste.com", "senha": "Senha123"})
    assert r.headers["Location"] == "/"


def test_checkout_exige_login(nav):
    nav.post("/carrinho/adicionar/1", {"quantidade": 1}, origem="/")
    r = nav.client.get("/pedidos/checkout")
    assert r.status_code == 302 and "/conta/entrar" in r.headers["Location"]


def test_fluxo_de_compra_completo(nav):
    nav.cadastrar()
    nav.post("/carrinho/adicionar/2", {"quantidade": 2}, origem="/")
    assert nav.client.get("/carrinho/resumo.json").get_json()["itens"] == 2
    r = nav.post("/pedidos/checkout", {**ENDERECO, "metodo": "pix"}, origem="/pedidos/checkout")
    assert r.status_code == 302
    pagina = nav.client.get(r.headers["Location"]).get_data(as_text=True)
    assert "Pedido confirmado" in pagina and "PIX-" in pagina
    assert nav.client.get("/carrinho/resumo.json").get_json()["itens"] == 0


def test_checkout_com_cep_invalido_mantem_dados(nav):
    nav.cadastrar()
    nav.post("/carrinho/adicionar/2", {"quantidade": 1}, origem="/")
    r = nav.post("/pedidos/checkout", {**ENDERECO, "cep": "123", "metodo": "pix"}, origem="/pedidos/checkout")
    html = r.get_data(as_text=True)
    assert r.status_code == 422 and "CEP inválido" in html and "Av. Paulista" in html


def test_cliente_nao_ve_pedido_de_outro(nav, app):
    nav.cadastrar()
    nav.post("/carrinho/adicionar/2", {"quantidade": 1}, origem="/")
    loc = nav.post("/pedidos/checkout", {**ENDERECO, "metodo": "pix"}, origem="/pedidos/checkout").headers["Location"]
    outro = app.test_client()
    from tests.conftest import Navegador
    nav2 = Navegador(outro)
    nav2.cadastrar(email="bruno@teste.com")
    assert outro.get(loc).status_code == 403


def test_area_admin_bloqueada_para_cliente(nav):
    nav.cadastrar()
    assert nav.client.get("/admin/").status_code == 403


def test_admin_altera_status_e_cadastra_produto(nav):
    nav.cadastrar()
    nav.post("/carrinho/adicionar/1", {"quantidade": 1}, origem="/")
    nav.post("/pedidos/checkout", {**ENDERECO, "metodo": "dinheiro"}, origem="/pedidos/checkout")
    nav.post("/conta/sair", origem="/")
    nav.entrar_admin()
    r = nav.post("/admin/pedidos/1/status", {"status": "em_preparo"}, origem="/admin/pedidos",
                 follow_redirects=True)
    assert "Em preparo" in r.get_data(as_text=True)
    r = nav.post("/admin/produtos/novo", {"nome": "Coco Queimado", "descricao": "Cupcake de coco queimado",
                                          "preco": "13,00", "estoque": "8", "categoria_id": "2", "ativo": "1"},
                 origem="/admin/produtos/novo", follow_redirects=True)
    assert "Coco Queimado" in r.get_data(as_text=True)


def test_formulario_de_feedback_com_snapshot(nav, app):
    dados = {"nome_testador": "Carla Dias", "tipo": "bug", "tela": "Carrinho", "severidade": "media",
             "descricao": "Botão de remover não responde no iPhone", "passos": "1. Abrir carrinho",
             "screenshot": (io.BytesIO(b"\x89PNG fake"), "tela.png")}
    r = nav.post("/feedback/", dados, origem="/feedback/", content_type="multipart/form-data",
                 follow_redirects=True)
    assert "Obrigado" in r.get_data(as_text=True)
    nav.entrar_admin()
    html = nav.client.get("/admin/feedbacks").get_data(as_text=True)
    assert "Botão de remover" in html and "Ver snapshot" in html


def test_feedback_rejeita_arquivo_que_nao_e_imagem(nav):
    dados = {"nome_testador": "Carla Dias", "tipo": "bug", "tela": "Carrinho", "descricao": "descrição longa ok",
             "screenshot": (io.BytesIO(b"x"), "virus.exe")}
    r = nav.post("/feedback/", dados, origem="/feedback/", content_type="multipart/form-data")
    assert r.status_code == 422 and "imagem" in r.get_data(as_text=True)


def test_criar_conta_no_checkout_mantem_carrinho(nav):
    """Regressão do defeito D-02: o carrinho era perdido ao criar conta durante o checkout."""
    nav.post("/carrinho/adicionar/9", {"quantidade": 2}, origem="/")
    r = nav.post("/conta/cadastro?proximo=/pedidos/checkout",
                 {"nome": "Ana Souza", "email": "ana@teste.com", "senha": "Senha123", "confirmar_senha": "Senha123"},
                 origem="/conta/cadastro")
    assert r.headers["Location"] == "/pedidos/checkout"
    assert nav.client.get("/carrinho/resumo.json").get_json()["itens"] == 2


def test_carrinho_atualizar_remover_e_limite(nav):
    nav.post("/carrinho/adicionar/1", {"quantidade": 1}, origem="/")
    nav.post("/carrinho/atualizar/1", {"quantidade": 5}, origem="/carrinho/")
    assert nav.client.get("/carrinho/resumo.json").get_json()["itens"] == 5
    r = nav.post("/carrinho/atualizar/1", {"quantidade": 25}, origem="/carrinho/", follow_redirects=True)
    assert "Limite de 20" in r.get_data(as_text=True)
    nav.post("/carrinho/remover/1", origem="/carrinho/")
    assert "Seu carrinho está vazio" in nav.client.get("/carrinho/").get_data(as_text=True)


def test_cliente_cancela_pedido_pelo_app(nav):
    nav.cadastrar()
    nav.post("/carrinho/adicionar/3", {"quantidade": 1}, origem="/")
    loc = nav.post("/pedidos/checkout", {**ENDERECO, "metodo": "pix"}, origem="/pedidos/checkout").headers["Location"]
    r = nav.post(loc + "/cancelar", origem=loc, follow_redirects=True)
    assert "Pedido cancelado" in r.get_data(as_text=True)
    assert "Pedido #1" in nav.client.get("/pedidos/").get_data(as_text=True)


def test_historico_do_pedido_mostra_data_brasileira(nav):
    """Regressão do feedback F-03: datas apareciam no formato do banco (UTC)."""
    import re
    nav.cadastrar()
    nav.post("/carrinho/adicionar/2", {"quantidade": 1}, origem="/")
    loc = nav.post("/pedidos/checkout", {**ENDERECO, "metodo": "pix"}, origem="/pedidos/checkout").headers["Location"]
    html = nav.client.get(loc).get_data(as_text=True)
    assert re.search(r"\d{2}/\d{2}/\d{4} às \d{2}:\d{2}", html)
