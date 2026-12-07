import pytest

from app.models.usuario import Endereco, Usuario
from app.utils import ErroValidacao


def test_cria_usuario_com_senha_criptografada(ctx):
    uid = Usuario.criar("Ana Souza", "ANA@Teste.com ", "Senha123", "(11) 91234-5678")
    u = Usuario.autenticar("ana@teste.com", "Senha123")
    assert u["id"] == uid
    assert u["senha_hash"] != "Senha123"
    assert u["telefone"] == "11912345678"


@pytest.mark.parametrize("nome,email,senha,campo", [
    ("An", "a@b.com", "Senha123", "nome"),
    ("Ana Souza", "email-invalido", "Senha123", "email"),
    ("Ana Souza", "a@b.com", "curta1", "senha"),
    ("Ana Souza", "a@b.com", "somenteletras", "senha"),
])
def test_rejeita_dados_invalidos(ctx, nome, email, senha, campo):
    with pytest.raises(ErroValidacao) as e:
        Usuario.criar(nome, email, senha)
    assert e.value.campo == campo


def test_rejeita_email_duplicado(ctx):
    Usuario.criar("Ana Souza", "ana@teste.com", "Senha123")
    with pytest.raises(ErroValidacao, match="já está cadastrado"):
        Usuario.criar("Outra Ana", "ana@teste.com", "Senha456")


def test_login_com_senha_errada_falha(ctx):
    Usuario.criar("Ana Souza", "ana@teste.com", "Senha123")
    with pytest.raises(ErroValidacao, match="incorretos"):
        Usuario.autenticar("ana@teste.com", "errada123")


def test_endereco_valida_cep_e_uf(ctx):
    uid = Usuario.criar("Ana Souza", "ana@teste.com", "Senha123")
    base = {"logradouro": "Rua A", "numero": "10", "bairro": "Centro", "cidade": "Santos", "uf": "sp",
            "cep": "11010-000"}
    eid = Endereco.criar(uid, base)
    assert Endereco.pertence(eid, uid)
    with pytest.raises(ErroValidacao, match="CEP"):
        Endereco.criar(uid, {**base, "cep": "123"})
    with pytest.raises(ErroValidacao, match="UF"):
        Endereco.criar(uid, {**base, "uf": "XX"})
