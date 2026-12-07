"""Controller de cadastro, login e logout."""
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.models.usuario import Usuario
from app.utils import ErroValidacao

bp = Blueprint("auth", __name__, url_prefix="/conta")


def _destino_seguro(proximo: str | None) -> str:
    # Evita "open redirect": só aceita caminhos internos
    if proximo and proximo.startswith("/") and not proximo.startswith("//"):
        return proximo
    return url_for("catalogo.index")


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        f = request.form
        if f.get("senha") != f.get("confirmar_senha"):
            flash("As senhas digitadas não são iguais.", "erro")
            return render_template("auth/cadastro.html", form=f, campo_erro="confirmar_senha"), 422
        try:
            uid = Usuario.criar(f.get("nome"), f.get("email"), f.get("senha"), f.get("telefone"))
        except ErroValidacao as e:
            flash(e.mensagem, "erro")
            return render_template("auth/cadastro.html", form=f, campo_erro=e.campo), 422
        carrinho = session.get("carrinho")
        session.clear()
        session["usuario_id"] = uid
        if carrinho:
            session["carrinho"] = carrinho  # não perde o carrinho ao criar conta no checkout
        flash("Conta criada com sucesso! Bem-vindo(a) ao Ateliê do Cupcake.", "sucesso")
        return redirect(_destino_seguro(request.args.get("proximo")))
    return render_template("auth/cadastro.html", form={}, campo_erro=None)


@bp.route("/entrar", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            usuario = Usuario.autenticar(request.form.get("email"), request.form.get("senha"))
        except ErroValidacao as e:
            flash(e.mensagem, "erro")
            return render_template("auth/login.html", email=request.form.get("email", "")), 401
        carrinho = session.get("carrinho")
        session.clear()
        session["usuario_id"] = usuario["id"]
        if carrinho:
            session["carrinho"] = carrinho  # mantém o carrinho montado antes do login
        flash(f"Olá, {usuario['nome'].split()[0]}!", "sucesso")
        if usuario["perfil"] == "admin" and not request.args.get("proximo"):
            return redirect(url_for("admin.painel"))
        return redirect(_destino_seguro(request.args.get("proximo")))
    if g.usuario:
        return redirect(url_for("catalogo.index"))
    return render_template("auth/login.html", email="")


@bp.route("/sair", methods=["POST"])
def logout():
    session.clear()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("catalogo.index"))
