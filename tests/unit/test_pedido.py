from datetime import date

import pytest

from app.models import pagamento
from app.models.db import get_db
from app.models.pedido import Carrinho, Pedido, calcular_frete
from app.models.usuario import Endereco, Usuario
from app.utils import ErroValidacao


@pytest.fixture
def cliente(ctx):
    uid = Usuario.criar("Ana Souza", "ana@teste.com", "Senha123")
    eid = Endereco.criar(uid, {"logradouro": "Rua A", "numero": "1", "bairro": "B", "cidade": "C",
                               "uf": "SP", "cep": "01001000"})
    return uid, eid


def estoque(pid):
    return get_db().execute("SELECT estoque FROM produto WHERE id = ?", (pid,)).fetchone()[0]


def test_frete_gratis_a_partir_de_80():
    assert calcular_frete(79.99) == 7.0
    assert calcular_frete(80.0) == 0.0
    assert calcular_frete(0) == 0.0


def test_carrinho_soma_itens_e_frete(ctx):
    c = Carrinho({})
    c.adicionar(1, 2)      # 2 x 9,90
    c.adicionar(2)         # 1 x 10,90
    r = c.resumo()
    assert r["subtotal"] == 30.70 and r["frete"] == 7.0 and r["total"] == 37.70


def test_carrinho_respeita_estoque_e_limite(ctx):
    c = Carrinho({})
    with pytest.raises(ErroValidacao, match="Só temos"):
        c.adicionar(10, 11)   # caixa degustação tem 10 em estoque
    with pytest.raises(ErroValidacao, match="Limite"):
        c.adicionar(1, 21)


def test_atualizar_para_zero_remove_item(ctx):
    c = Carrinho({"1": 2})
    c.atualizar(1, 0)
    assert c.dados == {}


def test_pedido_pix_confirma_e_baixa_estoque(cliente):
    uid, eid = cliente
    antes = estoque(1)
    pid, pg = Pedido.criar(uid, eid, Carrinho({"1": 3}), "pix", {})
    assert pg["status"] == "aprovado"
    assert Pedido.buscar(pid)["status"] == "confirmado"
    assert estoque(1) == antes - 3
    assert len(Pedido.itens(pid)) == 1


def test_cartao_recusado_nao_grava_pedido(cliente):
    uid, eid = cliente
    with pytest.raises(ErroValidacao, match="recusado"):
        Pedido.criar(uid, eid, Carrinho({"1": 1}), "cartao",
                     {"cartao_numero": "4000000000020000", "cartao_validade": "12/39", "cartao_cvv": "123"})
    assert Pedido.listar(usuario_id=uid) == []


def test_pedido_rejeita_endereco_de_outro_cliente(cliente):
    uid, _ = cliente
    outro = Usuario.criar("Bruno Lima", "bruno@teste.com", "Senha123")
    eid_outro = Endereco.criar(outro, {"logradouro": "Rua B", "numero": "2", "bairro": "B", "cidade": "C",
                                       "uf": "RJ", "cep": "20000000"})
    with pytest.raises(ErroValidacao, match="endereço"):
        Pedido.criar(uid, eid_outro, Carrinho({"1": 1}), "pix", {})


def test_maquina_de_estados_e_cancelamento_devolve_estoque(cliente):
    uid, eid = cliente
    antes = estoque(2)
    pid, _ = Pedido.criar(uid, eid, Carrinho({"2": 4}), "dinheiro", {})
    with pytest.raises(ErroValidacao):
        Pedido.alterar_status(pid, "entregue")      # pulo de etapa não é permitido
    Pedido.cancelar_pelo_cliente(pid, uid)
    assert Pedido.buscar(pid)["status"] == "cancelado"
    assert estoque(2) == antes


def test_fluxo_completo_ate_entrega_aprova_dinheiro(cliente):
    uid, eid = cliente
    pid, _ = Pedido.criar(uid, eid, Carrinho({"3": 1}), "dinheiro", {})
    for s in ("em_preparo", "saiu_para_entrega", "entregue"):
        Pedido.alterar_status(pid, s)
    p = Pedido.buscar(pid)
    assert p["status"] == "entregue" and p["status_pagamento"] == "aprovado"
    assert [h["status"] for h in Pedido.historico(pid)] == ["confirmado", "em_preparo", "saiu_para_entrega",
                                                            "entregue"]
    with pytest.raises(ErroValidacao, match="não pode mais"):
        Pedido.cancelar_pelo_cliente(pid, uid)


@pytest.mark.parametrize("numero,validade,cvv,msg", [
    ("4111111111111112", "12/39", "123", "Número"),
    ("4111111111111111", "13/39", "123", "Validade"),
    ("4111111111111111", "01/20", "123", "vencido"),
    ("4111111111111111", "12/39", "1a", "CVV"),
])
def test_validacao_de_cartao(numero, validade, cvv, msg):
    with pytest.raises(ErroValidacao, match=msg):
        pagamento.validar_cartao(numero, validade, cvv, hoje=date(2026, 12, 1))


def test_luhn():
    assert pagamento.luhn_valido("4111111111111111")
    assert not pagamento.luhn_valido("4111111111111112")
