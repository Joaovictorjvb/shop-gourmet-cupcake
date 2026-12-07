"""Model Produto e Categoria."""
import unicodedata

from app.models.db import get_db
from app.utils import ErroValidacao

FOTOS = ["baunilha-morango.jpg", "chocolate-belga.jpg", "red-velvet.jpg", "doce-de-leite.jpg",
         "limao-siciliano.jpg", "nutella-avela.jpg", "cenoura-vegana.jpg", "frutas-vermelhas-vegano.jpg",
         "pistache-gourmet.jpg", "caixa-degustacao.jpg"]
IMAGENS = FOTOS + ["cupcake-rosa.svg", "cupcake-chocolate.svg", "cupcake-vermelho.svg", "cupcake-caramelo.svg",
           "cupcake-amarelo.svg", "cupcake-roxo.svg", "cupcake-verde.svg"]


def normalizar(texto: str) -> str:
    """Remove acentos e caixa: "LIMÃO" -> "limao" (busca tolerante, feedback F-01)."""
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().split())


class Categoria:
    @staticmethod
    def listar():
        return get_db().execute("SELECT * FROM categoria ORDER BY id").fetchall()


class Produto:
    @staticmethod
    def listar(categoria_id: int | None = None, busca: str = "", somente_ativos: bool = True):
        sql = ("SELECT p.*, c.nome AS categoria FROM produto p "
               "JOIN categoria c ON c.id = p.categoria_id WHERE 1=1")
        params: list = []
        if somente_ativos:
            sql += " AND p.ativo = 1"
        if categoria_id:
            sql += " AND p.categoria_id = ?"
            params.append(categoria_id)
        produtos = get_db().execute(sql + " ORDER BY p.categoria_id, p.nome", params).fetchall()
        termo = normalizar(busca)
        if termo:
            produtos = [p for p in produtos if termo in normalizar(f"{p['nome']} {p['descricao']}")]
        return produtos

    @staticmethod
    def buscar(produto_id: int):
        return get_db().execute(
            "SELECT p.*, c.nome AS categoria FROM produto p JOIN categoria c ON c.id = p.categoria_id "
            "WHERE p.id = ?", (produto_id,)
        ).fetchone()

    @staticmethod
    def _validar(dados: dict) -> tuple:
        nome = (dados.get("nome") or "").strip()
        descricao = (dados.get("descricao") or "").strip()
        if len(nome) < 3:
            raise ErroValidacao("O nome do produto deve ter ao menos 3 caracteres.", "nome")
        if len(descricao) < 10:
            raise ErroValidacao("Descreva o produto com ao menos 10 caracteres.", "descricao")
        try:
            preco = round(float(str(dados.get("preco", "")).replace(",", ".")), 2)
        except ValueError:
            raise ErroValidacao("Preço inválido. Use números, ex.: 12,90.", "preco") from None
        if preco <= 0:
            raise ErroValidacao("O preço deve ser maior que zero.", "preco")
        try:
            estoque = int(dados.get("estoque", 0))
        except ValueError:
            raise ErroValidacao("Estoque deve ser um número inteiro.", "estoque") from None
        if estoque < 0:
            raise ErroValidacao("O estoque não pode ser negativo.", "estoque")
        try:
            categoria_id = int(dados.get("categoria_id") or 0)
        except ValueError:
            categoria_id = 0
        if not get_db().execute("SELECT 1 FROM categoria WHERE id = ?", (categoria_id,)).fetchone():
            raise ErroValidacao("Selecione uma categoria válida.", "categoria_id")
        imagem = dados.get("imagem") if dados.get("imagem") in IMAGENS else IMAGENS[0]
        ativo = 1 if dados.get("ativo") in ("1", "on", True, 1) else 0
        return categoria_id, nome, descricao, preco, estoque, imagem, ativo

    @classmethod
    def criar(cls, dados: dict) -> int:
        valores = cls._validar(dados)
        db = get_db()
        cur = db.execute(
            "INSERT INTO produto (categoria_id, nome, descricao, preco, estoque, imagem, ativo)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)", valores)
        db.commit()
        return cur.lastrowid

    @classmethod
    def atualizar(cls, produto_id: int, dados: dict) -> None:
        valores = cls._validar(dados)
        db = get_db()
        db.execute(
            "UPDATE produto SET categoria_id=?, nome=?, descricao=?, preco=?, estoque=?, imagem=?, ativo=?"
            " WHERE id = ?", (*valores, produto_id))
        db.commit()
