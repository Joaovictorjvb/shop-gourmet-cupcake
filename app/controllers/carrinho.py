"""Controller do carrinho de compras."""
from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from app.models.pedido import Carrinho
from app.utils import ErroValidacao

bp = Blueprint("carrinho", __name__, url_prefix="/carrinho")


def _salvar(carrinho: Carrinho) -> None:
    session["carrinho"] = carrinho.dados
    session.modified = True


@bp.route("/")
def ver():
    return render_template("carrinho/ver.html", resumo=Carrinho(session.get("carrinho")).resumo())


@bp.route("/adicionar/<int:produto_id>", methods=["POST"])
def adicionar(produto_id: int):
    carrinho = Carrinho(session.get("carrinho"))
    try:
        carrinho.adicionar(produto_id, request.form.get("quantidade", 1, type=int) or 1)
        _salvar(carrinho)
        flash("Cupcake adicionado ao carrinho!", "sucesso")
    except ErroValidacao as e:
        flash(e.mensagem, "erro")
    return redirect(request.form.get("voltar") or url_for("carrinho.ver"))


@bp.route("/atualizar/<int:produto_id>", methods=["POST"])
def atualizar(produto_id: int):
    carrinho = Carrinho(session.get("carrinho"))
    try:
        carrinho.atualizar(produto_id, request.form.get("quantidade", 0, type=int))
        _salvar(carrinho)
    except ErroValidacao as e:
        flash(e.mensagem, "erro")
    return redirect(url_for("carrinho.ver"))


@bp.route("/remover/<int:produto_id>", methods=["POST"])
def remover(produto_id: int):
    carrinho = Carrinho(session.get("carrinho"))
    carrinho.remover(produto_id)
    _salvar(carrinho)
    flash("Item removido do carrinho.", "info")
    return redirect(url_for("carrinho.ver"))


@bp.route("/resumo.json")
def resumo_json():
    """Endpoint usado pelo front-end para atualizar o contador do carrinho."""
    r = Carrinho(session.get("carrinho")).resumo()
    return jsonify(itens=sum(i["quantidade"] for i in r["itens"]), subtotal=r["subtotal"],
                   frete=r["frete"], total=r["total"])
