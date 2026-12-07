"""Funções auxiliares: proteção CSRF, formatação e controle de acesso."""
import secrets
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for


class ErroValidacao(Exception):
    """Erro de regra de negócio com mensagem amigável ao usuário."""

    def __init__(self, mensagem: str, campo: str | None = None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.campo = campo


def moeda(valor) -> str:
    texto = f"{float(valor or 0):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


FUSO_BRASILIA = timezone(timedelta(hours=-3))


def data_br(valor) -> str:
    """Converte o horário UTC do banco para dd/mm/aaaa às HH:MM de Brasília (feedback F-03)."""
    if not valor:
        return ""
    if isinstance(valor, str):
        valor = datetime.fromisoformat(valor)
    return valor.replace(tzinfo=timezone.utc).astimezone(FUSO_BRASILIA).strftime("%d/%m/%Y às %H:%M")


STATUS_ROTULO = {
    "aguardando_pagamento": "Aguardando pagamento",
    "confirmado": "Pedido confirmado",
    "em_preparo": "Em preparo",
    "saiu_para_entrega": "Saiu para entrega",
    "entregue": "Entregue",
    "cancelado": "Cancelado",
}


def csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def login_obrigatorio(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.usuario is None:
            flash("Entre na sua conta para continuar.", "aviso")
            return redirect(url_for("auth.login", proximo=request.path))
        return view(*args, **kwargs)

    return wrapper


def admin_obrigatorio(view):
    @wraps(view)
    @login_obrigatorio
    def wrapper(*args, **kwargs):
        if g.usuario["perfil"] != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapper


def init_app(app) -> None:
    from app.models.usuario import Usuario

    @app.before_request
    def carregar_usuario_e_validar_csrf():
        uid = session.get("usuario_id")
        g.usuario = Usuario.buscar_por_id(uid) if uid else None
        if request.method == "POST" and app.config.get("WTF_CSRF_ENABLED", True):
            token = session.get("_csrf")
            if not token or request.form.get("_csrf") != token:
                abort(400, description="Sua sessão expirou. Recarregue a página e tente novamente.")

    @app.context_processor
    def injetar():
        carrinho = session.get("carrinho", {})
        return {
            "csrf_token": csrf_token,
            "moeda": moeda,
            "status_rotulo": STATUS_ROTULO,
            "itens_no_carrinho": sum(carrinho.values()),
        }

    app.jinja_env.filters["moeda"] = moeda
    app.jinja_env.filters["data_br"] = data_br
