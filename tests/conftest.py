import os
import re

import pytest

from app import create_app
from app.models.db import init_db


@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "teste.db"),
                      "UPLOAD_FOLDER": str(tmp_path / "uploads"), "SECRET_KEY": "teste"})
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    with app.app_context():
        init_db()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ctx(app):
    with app.test_request_context():
        yield


class Navegador:
    """Ajuda os testes de integração a enviar formulários com o token CSRF."""

    def __init__(self, client):
        self.client = client

    def csrf(self, url="/"):
        html = self.client.get(url).get_data(as_text=True)
        m = re.search(r'name="_csrf" value="([0-9a-f]+)"', html)
        return m.group(1) if m else ""

    def post(self, url, dados=None, origem="/conta/entrar", **kw):
        dados = dict(dados or {})
        dados["_csrf"] = self.csrf(origem)
        return self.client.post(url, data=dados, **kw)

    def cadastrar(self, email="ana@teste.com", senha="Senha123"):
        return self.post("/conta/cadastro", {"nome": "Ana Souza", "email": email, "telefone": "11912345678",
                                             "senha": senha, "confirmar_senha": senha})

    def entrar_admin(self):
        return self.post("/conta/entrar", {"email": "admin@cupcakegourmet.com", "senha": "Admin@123"})


@pytest.fixture
def nav(client):
    return Navegador(client)


ENDERECO = {"endereco_id": "novo", "cep": "01310-100", "logradouro": "Av. Paulista", "numero": "1000",
            "bairro": "Bela Vista", "cidade": "São Paulo", "uf": "SP"}
