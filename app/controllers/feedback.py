"""Controller do formulário de validação por pares."""
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for

from app.models.feedback import SEVERIDADES, TIPOS, Feedback
from app.utils import ErroValidacao

bp = Blueprint("feedback", __name__, url_prefix="/feedback")

TELAS = ["Vitrine / catálogo", "Detalhe do produto", "Carrinho", "Cadastro", "Login", "Checkout / pagamento",
         "Meus pedidos / rastreamento", "Painel administrativo", "Outra"]


@bp.route("/", methods=["GET", "POST"])
def formulario():
    campo_erro = None
    if request.method == "POST":
        try:
            Feedback.criar(request.form, request.files.get("screenshot"), current_app.config["UPLOAD_FOLDER"])
            flash("Obrigado! Seu relato foi registrado e será analisado.", "sucesso")
            return redirect(url_for("feedback.formulario"))
        except ErroValidacao as e:
            flash(e.mensagem, "erro")
            campo_erro = e.campo
    return render_template("feedback/formulario.html", tipos=TIPOS, severidades=SEVERIDADES, telas=TELAS,
                           form=request.form, campo_erro=campo_erro), (422 if campo_erro else 200)
