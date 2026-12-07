"""Model Feedback - formulário de validação por pares (bugs, sugestões, snapshots)."""
import os
import secrets

from werkzeug.utils import secure_filename

from app.models.db import get_db
from app.utils import ErroValidacao

EXTENSOES = {"png", "jpg", "jpeg", "gif", "webp"}
TIPOS = {"bug": "Bug / erro", "sugestao": "Sugestão de melhoria", "elogio": "Elogio"}
SEVERIDADES = {"baixa": "Baixa", "media": "Média", "alta": "Alta", "critica": "Crítica"}
STATUS = {"aberto": "Aberto", "em_analise": "Em análise", "corrigido": "Corrigido", "descartado": "Descartado"}


class Feedback:
    @staticmethod
    def criar(dados: dict, arquivo=None, pasta_upload: str = "") -> int:
        nome = (dados.get("nome_testador") or "").strip()
        descricao = (dados.get("descricao") or "").strip()
        if len(nome) < 3:
            raise ErroValidacao("Informe seu nome para sabermos quem testou.", "nome_testador")
        if dados.get("tipo") not in TIPOS:
            raise ErroValidacao("Escolha o tipo: bug, sugestão ou elogio.", "tipo")
        if not (dados.get("tela") or "").strip():
            raise ErroValidacao("Informe em qual tela aconteceu.", "tela")
        if len(descricao) < 10:
            raise ErroValidacao("Descreva o que aconteceu com pelo menos 10 caracteres.", "descricao")
        severidade = dados.get("severidade") if dados.get("severidade") in SEVERIDADES else "baixa"
        screenshot = None
        if arquivo is not None and getattr(arquivo, "filename", ""):
            ext = arquivo.filename.rsplit(".", 1)[-1].lower() if "." in arquivo.filename else ""
            if ext not in EXTENSOES:
                raise ErroValidacao("O snapshot deve ser uma imagem PNG, JPG, GIF ou WEBP.", "screenshot")
            screenshot = f"{secrets.token_hex(8)}_{secure_filename(arquivo.filename)}"
            arquivo.save(os.path.join(pasta_upload, screenshot))
        db = get_db()
        cur = db.execute(
            "INSERT INTO feedback (nome_testador, email_testador, tipo, tela, descricao, passos, severidade,"
            " dispositivo, screenshot) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (nome, (dados.get("email_testador") or "").strip() or None, dados["tipo"], dados["tela"].strip(),
             descricao, (dados.get("passos") or "").strip() or None, severidade,
             (dados.get("dispositivo") or "").strip() or None, screenshot))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def listar():
        return get_db().execute("SELECT * FROM feedback ORDER BY id DESC").fetchall()

    @staticmethod
    def alterar_status(feedback_id: int, status: str) -> None:
        if status not in STATUS:
            raise ErroValidacao("Status inválido.")
        db = get_db()
        db.execute("UPDATE feedback SET status = ? WHERE id = ?", (status, feedback_id))
        db.commit()
