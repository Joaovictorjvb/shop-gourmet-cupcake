"""Testes de ponta a ponta do front-end (HTML/CSS/JS) com Playwright em viewport de celular.

Execução: pytest tests/e2e  (requer `pip install playwright && playwright install chromium`)
Defina EVIDENCIAS=docs/situacao-3-testes-validacao/evidencias para salvar capturas de tela.
"""
import os
import threading

import pytest

pw = pytest.importorskip("playwright.sync_api")
from werkzeug.serving import make_server  # noqa: E402

from app import create_app  # noqa: E402
from app.models.db import init_db  # noqa: E402

EVIDENCIAS = os.environ.get("EVIDENCIAS")


@pytest.fixture(scope="module")
def servidor(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("e2e")
    app = create_app({"DATABASE": str(tmp / "e2e.db"), "UPLOAD_FOLDER": str(tmp / "up"), "SECRET_KEY": "e2e"})
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    with app.app_context():
        init_db()
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


@pytest.fixture(scope="module")
def navegador():
    with pw.sync_playwright() as p:
        caminho = os.environ.get("CHROMIUM_PATH")  # opcional: navegador já instalado no sistema
        b = p.chromium.launch(executable_path=caminho) if caminho else p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def pagina(navegador):
    ctx = navegador.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="pt-BR")
    pg = ctx.new_page()
    erros_js = []
    pg.on("pageerror", lambda e: erros_js.append(str(e)))
    yield pg
    ctx.close()
    assert erros_js == [], f"Erros de JavaScript no console: {erros_js}"


def foto(pg, nome):
    if EVIDENCIAS:
        os.makedirs(EVIDENCIAS, exist_ok=True)
        pg.screenshot(path=os.path.join(EVIDENCIAS, nome), full_page=True)


def test_vitrine_responsiva_sem_rolagem_horizontal(servidor, pagina):
    pagina.goto(servidor)
    assert pagina.locator(".card").count() == 10
    largura = pagina.evaluate("document.documentElement.scrollWidth")
    assert largura <= 390
    foto(pagina, "01-vitrine.png")
    pagina.get_by_role("link", name="Veganos", exact=True).click()
    assert pagina.locator(".card").count() == 2


def test_validacao_no_navegador_e_mascaras(servidor, pagina):
    pagina.goto(f"{servidor}/conta/cadastro")
    pagina.get_by_role("button", name="Criar minha conta").click()
    assert pagina.locator(".msg-campo").first.inner_text() == "Este campo é obrigatório."
    assert pagina.url.endswith("/conta/cadastro")  # não enviou ao servidor
    pagina.fill("#telefone", "11912345678")
    assert pagina.input_value("#telefone") == "(11) 91234-5678"
    foto(pagina, "02-cadastro-validacao.png")


def test_compra_completa_com_cartao(servidor, pagina):
    pagina.goto(f"{servidor}/produto/9")
    pagina.get_by_role("button", name="Aumentar").click()
    pagina.get_by_role("button", name="Adicionar ao carrinho").click()
    assert pagina.locator("#contador-carrinho").inner_text() == "2"
    pagina.goto(f"{servidor}/carrinho/")
    foto(pagina, "03-carrinho.png")
    pagina.get_by_role("link", name="Finalizar pedido").click()
    pagina.locator("#conteudo").get_by_role("link", name="Criar conta").click()
    pagina.fill("#nome", "Teste E2E")
    pagina.fill("#email", "e2e@teste.com")
    pagina.fill("#senha", "Senha123")
    pagina.fill("#confirmar_senha", "Senha123")
    pagina.get_by_role("button", name="Criar minha conta").click()
    assert "/pedidos/checkout" in pagina.url
    pagina.fill("#cep", "01310100")
    assert pagina.input_value("#cep") == "01310-100"
    pagina.fill("#logradouro", "Av. Paulista")
    pagina.fill("#numero", "1000")
    pagina.fill("#bairro", "Bela Vista")
    pagina.fill("#cidade", "São Paulo")
    pagina.fill("#uf", "SP")
    assert pagina.locator("[data-cartao]").is_hidden()
    pagina.get_by_label("Cartão de crédito").check()
    assert pagina.locator("[data-cartao]").is_visible()
    # cartão recusado -> mensagem amigável, nada é cobrado
    pagina.fill("#cartao_numero", "4000000000020000")
    pagina.fill("#cartao_validade", "1239")
    pagina.fill("#cartao_cvv", "123")
    pagina.get_by_role("button", name="Confirmar e pagar").click()
    assert "Pagamento recusado" in pagina.locator(".alerta-erro").inner_text()
    foto(pagina, "04-checkout-cartao-recusado.png")
    # cartão aprovado
    pagina.get_by_label("Cartão de crédito").check()
    pagina.fill("#cartao_numero", "4111111111111111")
    pagina.fill("#cartao_validade", "12/39")
    pagina.fill("#cartao_cvv", "123")
    pagina.get_by_role("button", name="Confirmar e pagar").click()
    assert pagina.get_by_test_id("status").inner_text() == "Pedido confirmado"
    assert "final 1111" in pagina.content()
    foto(pagina, "05-pedido-confirmado.png")


def test_admin_atualiza_status_e_cliente_acompanha(servidor, pagina):
    pagina.goto(f"{servidor}/conta/entrar")
    pagina.fill("#email", "admin@cupcakegourmet.com")
    pagina.fill("#senha", "Admin@123")
    pagina.get_by_role("button", name="Entrar").click()
    assert "/admin" in pagina.url
    foto(pagina, "06-painel-admin.png")
    pagina.goto(f"{servidor}/admin/pedidos")
    pagina.select_option("table select[name=status]", "em_preparo")
    pagina.get_by_role("button", name="Aplicar").first.click()
    assert "atualizado" in pagina.locator(".alerta-sucesso").inner_text()
    pagina.goto(f"{servidor}/pedidos/1")
    assert pagina.locator(".linha-tempo li.feito").count() == 2
    foto(pagina, "07-rastreamento.png")


def test_formulario_de_feedback(servidor, pagina):
    pagina.goto(f"{servidor}/feedback/")
    pagina.fill("#nome_testador", "Colega Teste")
    pagina.select_option("#tipo", "sugestao")
    pagina.select_option("#tela", "Carrinho")
    pagina.fill("#descricao", "Seria bom ter cupom de desconto no carrinho.")
    foto(pagina, "08-formulario-feedback.png")
    pagina.get_by_role("button", name="Enviar relato").click()
    assert "Obrigado" in pagina.locator(".alerta-sucesso").inner_text()


def test_stepper_do_carrinho_agrupa_toques(servidor, pagina):
    """Regressão do feedback F-02: cada toque no + recarregava a página."""
    pagina.goto(f"{servidor}/produto/1")
    pagina.get_by_role("button", name="Adicionar ao carrinho").click()
    pagina.wait_for_url("**/carrinho/")
    mais = pagina.get_by_role("button", name="Aumentar Baunilha com Frosting de Morango")
    with pagina.expect_navigation():
        mais.click(); mais.click(); mais.click()
    assert pagina.input_value("input[name=quantidade]") == "4"


def test_pagina_404_amigavel(servidor, pagina):
    resp = pagina.goto(f"{servidor}/produto/999")
    assert resp.status == 404
    assert pagina.get_by_role("link", name="Voltar à vitrine").is_visible()
    foto(pagina, "09-erro-404.png")
