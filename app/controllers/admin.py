"""Controller do painel administrativo da loja."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app.models.feedback import SEVERIDADES, STATUS as STATUS_FEEDBACK, TIPOS, Feedback
from app.models.pedido import TRANSICOES, Pedido
from app.models.produto import IMAGENS, Categoria, Produto
from app.utils import ErroValidacao, admin_obrigatorio

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_obrigatorio
def painel():
    return render_template("admin/painel.html", ind=Pedido.indicadores(),
                           recentes=Pedido.listar()[:5])


@bp.route("/produtos")
@admin_obrigatorio
def produtos():
    return render_template("admin/produtos.html", produtos=Produto.listar(somente_ativos=False))


@bp.route("/produtos/novo", methods=["GET", "POST"])
@bp.route("/produtos/<int:produto_id>/editar", methods=["GET", "POST"])
@admin_obrigatorio
def produto_form(produto_id: int | None = None):
    produto = Produto.buscar(produto_id) if produto_id else None
    if produto_id and produto is None:
        abort(404)
    campo_erro = None
    if request.method == "POST":
        try:
            if produto_id:
                Produto.atualizar(produto_id, request.form)
                flash("Produto atualizado.", "sucesso")
            else:
                Produto.criar(request.form)
                flash("Produto cadastrado.", "sucesso")
            return redirect(url_for("admin.produtos"))
        except ErroValidacao as e:
            flash(e.mensagem, "erro")
            campo_erro = e.campo
    dados = request.form if request.method == "POST" else (dict(produto) if produto else {"ativo": 1})
    return render_template("admin/produto_form.html", dados=dados, produto=produto, categorias=Categoria.listar(),
                           imagens=IMAGENS, campo_erro=campo_erro), (422 if campo_erro else 200)


@bp.route("/pedidos")
@admin_obrigatorio
def pedidos():
    status = request.args.get("status") or None
    return render_template("admin/pedidos.html", pedidos=Pedido.listar(status=status), filtro=status,
                           transicoes=TRANSICOES)


@bp.route("/pedidos/<int:pedido_id>/status", methods=["POST"])
@admin_obrigatorio
def pedido_status(pedido_id: int):
    try:
        Pedido.alterar_status(pedido_id, request.form.get("status", ""))
        flash(f"Status do pedido #{pedido_id} atualizado.", "sucesso")
    except ErroValidacao as e:
        flash(e.mensagem, "erro")
    return redirect(request.form.get("voltar") or url_for("admin.pedidos"))


@bp.route("/feedbacks")
@admin_obrigatorio
def feedbacks():
    return render_template("admin/feedbacks.html", feedbacks=Feedback.listar(), tipos=TIPOS,
                           severidades=SEVERIDADES, status=STATUS_FEEDBACK)


@bp.route("/feedbacks/<int:feedback_id>/status", methods=["POST"])
@admin_obrigatorio
def feedback_status(feedback_id: int):
    try:
        Feedback.alterar_status(feedback_id, request.form.get("status", ""))
    except ErroValidacao as e:
        flash(e.mensagem, "erro")
    return redirect(url_for("admin.feedbacks"))
