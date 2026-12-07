import pytest

from app.models.produto import Produto
from app.utils import ErroValidacao, moeda

VALIDO = {"nome": "Cupcake Teste", "descricao": "Descrição de teste longa", "preco": "12,50",
          "estoque": "5", "categoria_id": "1", "ativo": "1"}


def test_catalogo_inicial_tem_dez_produtos(ctx):
    assert len(Produto.listar()) == 10


def test_filtra_por_categoria_e_busca(ctx):
    assert all(p["categoria_id"] == 3 for p in Produto.listar(categoria_id=3))
    nomes = [p["nome"] for p in Produto.listar(busca="chocolate")]
    assert "Chocolate Belga" in nomes


def test_cria_produto_aceita_virgula_no_preco(ctx):
    pid = Produto.criar(VALIDO)
    assert Produto.buscar(pid)["preco"] == 12.5


@pytest.mark.parametrize("campo,valor", [("preco", "0"), ("preco", "abc"), ("estoque", "-1"),
                                         ("nome", "x"), ("categoria_id", "99")])
def test_rejeita_produto_invalido(ctx, campo, valor):
    with pytest.raises(ErroValidacao):
        Produto.criar({**VALIDO, campo: valor})


def test_produto_inativo_some_da_vitrine(ctx):
    pid = Produto.criar({**VALIDO, "ativo": None})
    assert pid not in [p["id"] for p in Produto.listar()]
    assert pid in [p["id"] for p in Produto.listar(somente_ativos=False)]


def test_formata_moeda_brasileira():
    assert moeda(1234.5) == "R$ 1.234,50"
    assert moeda(0) == "R$ 0,00"


def test_busca_ignora_acentos_e_maiusculas(ctx):
    """Regressão do feedback F-01: "limao" e "LIMÃO" não encontravam "Limão Siciliano"."""
    for termo in ("limao", "LIMÃO", "  Limão  ", "avela"):
        assert len(Produto.listar(busca=termo)) == 1, termo


def test_data_br_converte_utc_para_brasilia():
    from app.utils import data_br
    assert data_br("2026-12-02 01:30:00") == "01/12/2026 às 22:30"
    assert data_br(None) == ""
