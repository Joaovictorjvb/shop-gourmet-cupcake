"""Páginas de erro amigáveis (IHC: mensagens claras e caminho de volta)."""
from flask import render_template

MENSAGENS = {
    400: ("Requisição inválida", "Não conseguimos processar o envio."),
    403: ("Acesso negado", "Você não tem permissão para acessar esta página."),
    404: ("Página não encontrada", "O cupcake que você procura não está mais na vitrine."),
    413: ("Arquivo muito grande", "O snapshot deve ter no máximo 3 MB."),
    500: ("Erro inesperado", "Algo deu errado do nosso lado. Tente novamente em instantes."),
}


def registrar(app) -> None:
    def handler(erro):
        codigo = getattr(erro, "code", 500) or 500
        titulo, texto = MENSAGENS.get(codigo, MENSAGENS[500])
        detalhe = getattr(erro, "description", None) if codigo == 400 else None
        return render_template("erros/erro.html", codigo=codigo, titulo=titulo,
                               texto=detalhe or texto), codigo

    for codigo in MENSAGENS:
        app.register_error_handler(codigo, handler)
