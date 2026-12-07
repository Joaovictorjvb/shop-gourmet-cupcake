"""Conexão com o banco SQLite e comandos de inicialização."""
import os
import sqlite3

import click
from flask import current_app, g

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"], detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db(com_dados: bool = True) -> None:
    from app.models.usuario import Usuario

    conn = get_db()
    with open(os.path.join(RAIZ, "database", "schema.sql"), encoding="utf-8") as f:
        conn.executescript(f.read())
    if com_dados:
        with open(os.path.join(RAIZ, "database", "seed.sql"), encoding="utf-8") as f:
            conn.executescript(f.read())
        Usuario.criar(
            nome="Administrador da Loja",
            email=current_app.config["ADMIN_EMAIL"],
            senha=current_app.config["ADMIN_SENHA"],
            perfil="admin",
        )
    conn.commit()


@click.command("init-db")
@click.option("--vazio", is_flag=True, help="Cria apenas as tabelas, sem dados iniciais.")
def init_db_command(vazio: bool) -> None:
    """Recria o banco de dados (APAGA os dados existentes)."""
    init_db(com_dados=not vazio)
    click.echo("Banco de dados inicializado.")


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
