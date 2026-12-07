"""Ateliê do Cupcake - aplicação web (mobile-first) no padrão MVC.

Model      -> app/models       (regras de negócio e acesso a dados)
View       -> app/views        (templates Jinja2 + HTML/CSS/JS)
Controller -> app/controllers  (rotas Flask / Blueprints)
"""
import os

from flask import Flask

from app import utils
from app.models import db


def create_app(config: dict | None = None) -> Flask:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "views", "templates"),
        static_folder=os.path.join(base_dir, "static"),
    )
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-troque-esta-chave"),
        DATABASE=os.environ.get(
            "DATABASE", os.path.join(os.path.dirname(base_dir), "instance", "cupcake.db")
        ),
        UPLOAD_FOLDER=os.path.join(base_dir, "static", "uploads"),
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,  # snapshots de até 3 MB
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@cupcakegourmet.com"),
        ADMIN_SENHA=os.environ.get("ADMIN_SENHA", "Admin@123"),
        WTF_CSRF_ENABLED=True,
    )
    if config:
        app.config.update(config)

    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    utils.init_app(app)

    from app.controllers import admin, auth, carrinho, catalogo, erros, feedback, pedido

    for bp in (catalogo.bp, auth.bp, carrinho.bp, pedido.bp, admin.bp, feedback.bp):
        app.register_blueprint(bp)
    erros.registrar(app)
    return app
