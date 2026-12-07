"""Controller de checkout, pagamento e acompanhamento de pedidos."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for

from app.models.pagamento import METODOS
from app.models.pedido import Carrinho, Pedido
from app.models.usuario import Endereco
from app.utils import ErroValidacao, login_obrigatorio

bp = Blueprint("pedido", __name__, url_prefix="/pedidos")


@bp.route("/checkout", methods=["GET", "POST"])
@login_obrigatorio
def checkout():
    carrinho = Carrinho(session.get("carrinho"))
    resumo = carrinho.resumo()
    if not resumo["itens"]:
        flash("Seu carrinho está vazio. Escolha seus cupcakes primeiro.", "aviso")
        return redirect(url_for("catalogo.index"))
    form = request.form if request.method == "POST" else {}
    campo_erro = None
    if request.method == "POST":
        try:
            endereco_id = request.form.get("endereco_id", type=int)
            if request.form.get("endereco_id") == "novo" or not endereco_id:
                endereco_id = Endereco.criar(g.usuario["id"], request.form)
            pedido_id, pagamento = Pedido.criar(
                g.usuario["id"], endereco_id, carrinho, request.form.get("metodo", ""),
                request.form, request.form.get("observacao", ""))
        except ErroValidacao as e:
            flash(e.mensagem, "erro")
            campo_erro = e.campo
        else:
            session.pop("carrinho", None)
            flash(f"Pedido #{pedido_id} realizado com sucesso!", "sucesso")
            return redirect(url_for("pedido.detalhe", pedido_id=pedido_id))
    return render_template("pedido/checkout.html", resumo=resumo, enderecos=Endereco.listar(g.usuario["id"]),
                           metodos=METODOS, form=form, campo_erro=campo_erro), (422 if campo_erro or
                                                                                  request.method == "POST" else 200)


@bp.route("/")
@login_obrigatorio
def meus_pedidos():
    return render_template("pedido/lista.html", pedidos=Pedido.listar(usuario_id=g.usuario["id"]))


@bp.route("/<int:pedido_id>")
@login_obrigatorio
def detalhe(pedido_id: int):
    pedido = Pedido.buscar(pedido_id)
    if pedido is None:
        abort(404)
    if pedido["usuario_id"] != g.usuario["id"] and g.usuario["perfil"] != "admin":
        abort(403)
    etapas = ["confirmado", "em_preparo", "saiu_para_entrega", "entregue"]
    return render_template("pedido/detalhe.html", pedido=pedido, itens=Pedido.itens(pedido_id),
                           historico=Pedido.historico(pedido_id), etapas=etapas, metodos=METODOS)


@bp.route("/<int:pedido_id>/cancelar", methods=["POST"])
@login_obrigatorio
def cancelar(pedido_id: int):
    try:
        Pedido.cancelar_pelo_cliente(pedido_id, g.usuario["id"])
        flash("Pedido cancelado. Os itens voltaram ao estoque.", "info")
    except ErroValidacao as e:
        flash(e.mensagem, "erro")
    return redirect(url_for("pedido.detalhe", pedido_id=pedido_id))
