"""Controller da vitrine virtual."""
from flask import Blueprint, abort, render_template, request

from app.models.produto import Categoria, Produto

bp = Blueprint("catalogo", __name__)


@bp.route("/")
def index():
    categoria_id = request.args.get("categoria", type=int)
    busca = request.args.get("q", "").strip()
    produtos = Produto.listar(categoria_id=categoria_id, busca=busca)
    return render_template("catalogo/index.html", produtos=produtos, categorias=Categoria.listar(),
                           categoria_id=categoria_id, busca=busca)


@bp.route("/produto/<int:produto_id>")
def detalhe(produto_id: int):
    produto = Produto.buscar(produto_id)
    if produto is None or not produto["ativo"]:
        abort(404)
    return render_template("catalogo/detalhe.html", produto=produto)
