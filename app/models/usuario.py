"""Model Usuario e Endereco."""
import re

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.db import get_db
from app.utils import ErroValidacao

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
UFS = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB",
       "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"}


class Usuario:
    @staticmethod
    def validar_senha(senha: str) -> None:
        if len(senha or "") < 8 or not re.search(r"\d", senha) or not re.search(r"[A-Za-z]", senha):
            raise ErroValidacao("A senha deve ter pelo menos 8 caracteres, com letras e números.", "senha")

    @classmethod
    def criar(cls, nome: str, email: str, senha: str, telefone: str = "", perfil: str = "cliente") -> int:
        nome, email = (nome or "").strip(), (email or "").strip().lower()
        if len(nome) < 3:
            raise ErroValidacao("Informe seu nome completo (mínimo 3 letras).", "nome")
        if not EMAIL_RE.match(email):
            raise ErroValidacao("Informe um e-mail válido, por exemplo nome@dominio.com.", "email")
        cls.validar_senha(senha)
        telefone = re.sub(r"\D", "", telefone or "")
        if telefone and len(telefone) not in (10, 11):
            raise ErroValidacao("O telefone deve ter DDD + número (10 ou 11 dígitos).", "telefone")
        db = get_db()
        if db.execute("SELECT 1 FROM usuario WHERE email = ?", (email,)).fetchone():
            raise ErroValidacao("Este e-mail já está cadastrado. Use a opção Entrar.", "email")
        cur = db.execute(
            "INSERT INTO usuario (nome, email, senha_hash, telefone, perfil) VALUES (?, ?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), telefone or None, perfil),
        )
        db.commit()
        return cur.lastrowid

    @staticmethod
    def autenticar(email: str, senha: str):
        row = get_db().execute(
            "SELECT * FROM usuario WHERE email = ?", ((email or "").strip().lower(),)
        ).fetchone()
        if row is None or not check_password_hash(row["senha_hash"], senha or ""):
            raise ErroValidacao("E-mail ou senha incorretos.")
        return row

    @staticmethod
    def buscar_por_id(uid: int):
        return get_db().execute(
            "SELECT id, nome, email, telefone, perfil FROM usuario WHERE id = ?", (uid,)
        ).fetchone()


class Endereco:
    @staticmethod
    def criar(usuario_id: int, dados: dict) -> int:
        d = {k: (dados.get(k) or "").strip() for k in
             ("logradouro", "numero", "complemento", "bairro", "cidade", "uf", "cep")}
        d["cep"] = re.sub(r"\D", "", d["cep"])
        d["uf"] = d["uf"].upper()
        obrigatorios = {"logradouro": "rua", "numero": "número", "bairro": "bairro", "cidade": "cidade"}
        for campo, rotulo in obrigatorios.items():
            if not d[campo]:
                raise ErroValidacao(f"Informe o campo {rotulo} do endereço de entrega.", campo)
        if len(d["cep"]) != 8:
            raise ErroValidacao("CEP inválido: informe os 8 dígitos (ex.: 01310-100).", "cep")
        if d["uf"] not in UFS:
            raise ErroValidacao("UF inválida: use a sigla do estado (ex.: SP).", "uf")
        db = get_db()
        cur = db.execute(
            "INSERT INTO endereco (usuario_id, logradouro, numero, complemento, bairro, cidade, uf, cep)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (usuario_id, d["logradouro"], d["numero"], d["complemento"] or None, d["bairro"],
             d["cidade"], d["uf"], d["cep"]),
        )
        db.commit()
        return cur.lastrowid

    @staticmethod
    def listar(usuario_id: int):
        return get_db().execute(
            "SELECT * FROM endereco WHERE usuario_id = ? ORDER BY id DESC", (usuario_id,)
        ).fetchall()

    @staticmethod
    def pertence(endereco_id: int, usuario_id: int) -> bool:
        return get_db().execute(
            "SELECT 1 FROM endereco WHERE id = ? AND usuario_id = ?", (endereco_id, usuario_id)
        ).fetchone() is not None
