"""Model Carrinho e Pedido (inclui regras de frete, estoque e status)."""
from app.models import pagamento as gateway
from app.models.db import get_db
from app.models.produto import Produto
from app.utils import ErroValidacao

TAXA_ENTREGA = 7.00
FRETE_GRATIS_A_PARTIR = 80.00
QTD_MAXIMA_POR_ITEM = 20

# Transições permitidas (máquina de estados do pedido)
TRANSICOES = {
    "aguardando_pagamento": {"confirmado", "cancelado"},
    "confirmado": {"em_preparo", "cancelado"},
    "em_preparo": {"saiu_para_entrega"},
    "saiu_para_entrega": {"entregue"},
    "entregue": set(),
    "cancelado": set(),
}


def calcular_frete(subtotal: float) -> float:
    return 0.0 if subtotal >= FRETE_GRATIS_A_PARTIR or subtotal == 0 else TAXA_ENTREGA


class Carrinho:
    """O carrinho vive na sessão do usuário como {"id_produto": quantidade}."""

    def __init__(self, dados: dict | None):
        self.dados = {str(k): int(v) for k, v in (dados or {}).items()}

    def adicionar(self, produto_id: int, quantidade: int = 1) -> None:
        produto = Produto.buscar(produto_id)
        if produto is None or not produto["ativo"]:
            raise ErroValidacao("Produto indisponível.")
        if quantidade < 1:
            raise ErroValidacao("A quantidade deve ser pelo menos 1.")
        nova = self.dados.get(str(produto_id), 0) + quantidade
        self._checar_limites(produto, nova)
        self.dados[str(produto_id)] = nova

    def atualizar(self, produto_id: int, quantidade: int) -> None:
        if quantidade <= 0:
            self.dados.pop(str(produto_id), None)
            return
        produto = Produto.buscar(produto_id)
        if produto is None:
            raise ErroValidacao("Produto indisponível.")
        self._checar_limites(produto, quantidade)
        self.dados[str(produto_id)] = quantidade

    def remover(self, produto_id: int) -> None:
        self.dados.pop(str(produto_id), None)

    @staticmethod
    def _checar_limites(produto, quantidade: int) -> None:
        if quantidade > QTD_MAXIMA_POR_ITEM:
            raise ErroValidacao(f"Limite de {QTD_MAXIMA_POR_ITEM} unidades por sabor em cada pedido.")
        if quantidade > produto["estoque"]:
            raise ErroValidacao(f"Só temos {produto['estoque']} unidade(s) de \"{produto['nome']}\" no momento.")

    def itens(self) -> list[dict]:
        itens = []
        for pid, qtd in self.dados.items():
            p = Produto.buscar(int(pid))
            if p is not None:
                itens.append({"produto": p, "quantidade": qtd, "total": round(p["preco"] * qtd, 2)})
        return itens

    def resumo(self) -> dict:
        itens = self.itens()
        subtotal = round(sum(i["total"] for i in itens), 2)
        frete = calcular_frete(subtotal)
        return {"itens": itens, "subtotal": subtotal, "frete": frete, "total": round(subtotal + frete, 2),
                "falta_frete_gratis": max(0.0, round(FRETE_GRATIS_A_PARTIR - subtotal, 2))}


class Pedido:
    @staticmethod
    def criar(usuario_id: int, endereco_id: int, carrinho: Carrinho, metodo: str,
              dados_pagamento: dict, observacao: str = "") -> tuple[int, dict]:
        resumo = carrinho.resumo()
        if not resumo["itens"]:
            raise ErroValidacao("Seu carrinho está vazio.")
        db = get_db()
        if not db.execute("SELECT 1 FROM endereco WHERE id=? AND usuario_id=?",
                          (endereco_id, usuario_id)).fetchone():
            raise ErroValidacao("Selecione um endereço de entrega.", "endereco_id")
        # Valida o pagamento ANTES de gravar qualquer coisa
        resultado = gateway.processar(metodo, resumo["total"], dados_pagamento)
        if resultado["status"] == "recusado":
            raise ErroValidacao("Pagamento recusado pela operadora do cartão. Tente outro cartão ou use Pix.",
                                "cartao_numero")
        try:
            for item in resumo["itens"]:
                p = item["produto"]
                cur = db.execute("UPDATE produto SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
                                 (item["quantidade"], p["id"], item["quantidade"]))
                if cur.rowcount == 0:
                    raise ErroValidacao(f"O estoque de \"{p['nome']}\" acabou enquanto você comprava. "
                                        "Ajuste o carrinho.")
            status = "confirmado" if resultado["status"] == "aprovado" else "aguardando_pagamento"
            if metodo == "dinheiro":
                status = "confirmado"  # pagamento na entrega: loja já pode preparar
            cur = db.execute(
                "INSERT INTO pedido (usuario_id, endereco_id, status, subtotal, taxa_entrega, total, observacao)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (usuario_id, endereco_id, status, resumo["subtotal"], resumo["frete"], resumo["total"],
                 (observacao or "").strip()[:250] or None))
            pedido_id = cur.lastrowid
            db.executemany(
                "INSERT INTO item_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                [(pedido_id, i["produto"]["id"], i["quantidade"], i["produto"]["preco"]) for i in resumo["itens"]])
            db.execute(
                "INSERT INTO pagamento (pedido_id, metodo, status, valor, codigo_transacao, cartao_final)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (pedido_id, metodo, resultado["status"], resumo["total"], resultado["codigo"], resultado["final"]))
            db.execute("INSERT INTO historico_status (pedido_id, status) VALUES (?, ?)", (pedido_id, status))
            db.commit()
        except Exception:
            db.rollback()
            raise
        return pedido_id, resultado

    @staticmethod
    def buscar(pedido_id: int):
        return get_db().execute(
            "SELECT p.*, u.nome AS cliente, u.email, e.logradouro, e.numero, e.complemento, e.bairro,"
            " e.cidade, e.uf, e.cep, pg.metodo, pg.status AS status_pagamento, pg.codigo_transacao,"
            " pg.cartao_final FROM pedido p JOIN usuario u ON u.id = p.usuario_id"
            " JOIN endereco e ON e.id = p.endereco_id LEFT JOIN pagamento pg ON pg.pedido_id = p.id"
            " WHERE p.id = ?", (pedido_id,)).fetchone()

    @staticmethod
    def itens(pedido_id: int):
        return get_db().execute(
            "SELECT i.*, pr.nome, pr.imagem, (i.quantidade * i.preco_unitario) AS total FROM item_pedido i"
            " JOIN produto pr ON pr.id = i.produto_id WHERE i.pedido_id = ?", (pedido_id,)).fetchall()

    @staticmethod
    def historico(pedido_id: int):
        return get_db().execute(
            "SELECT * FROM historico_status WHERE pedido_id = ? ORDER BY id", (pedido_id,)).fetchall()

    @staticmethod
    def listar(usuario_id: int | None = None, status: str | None = None):
        sql = "SELECT p.*, u.nome AS cliente FROM pedido p JOIN usuario u ON u.id = p.usuario_id WHERE 1=1"
        params: list = []
        if usuario_id:
            sql += " AND p.usuario_id = ?"
            params.append(usuario_id)
        if status:
            sql += " AND p.status = ?"
            params.append(status)
        return get_db().execute(sql + " ORDER BY p.id DESC", params).fetchall()

    @staticmethod
    def alterar_status(pedido_id: int, novo: str) -> None:
        db = get_db()
        atual = db.execute("SELECT status FROM pedido WHERE id = ?", (pedido_id,)).fetchone()
        if atual is None:
            raise ErroValidacao("Pedido não encontrado.")
        if novo not in TRANSICOES.get(atual["status"], set()):
            raise ErroValidacao("Não é possível mudar o pedido de "
                                f"\"{atual['status']}\" para \"{novo}\".")
        db.execute("UPDATE pedido SET status = ?, atualizado_em = CURRENT_TIMESTAMP WHERE id = ?",
                   (novo, pedido_id))
        db.execute("INSERT INTO historico_status (pedido_id, status) VALUES (?, ?)", (pedido_id, novo))
        if novo == "cancelado":  # devolve os itens ao estoque
            db.execute("UPDATE produto SET estoque = estoque + (SELECT quantidade FROM item_pedido i"
                       " WHERE i.pedido_id = ? AND i.produto_id = produto.id)"
                       " WHERE id IN (SELECT produto_id FROM item_pedido WHERE pedido_id = ?)",
                       (pedido_id, pedido_id))
        if novo == "entregue":
            db.execute("UPDATE pagamento SET status = 'aprovado' WHERE pedido_id = ? AND metodo = 'dinheiro'",
                       (pedido_id,))
        db.commit()

    @staticmethod
    def cancelar_pelo_cliente(pedido_id: int, usuario_id: int) -> None:
        row = get_db().execute("SELECT status FROM pedido WHERE id = ? AND usuario_id = ?",
                               (pedido_id, usuario_id)).fetchone()
        if row is None:
            raise ErroValidacao("Pedido não encontrado.")
        if row["status"] not in ("aguardando_pagamento", "confirmado"):
            raise ErroValidacao("O pedido já está em preparo e não pode mais ser cancelado pelo app. "
                                "Fale com a loja pelo WhatsApp.")
        Pedido.alterar_status(pedido_id, "cancelado")

    @staticmethod
    def indicadores() -> dict:
        db = get_db()
        r = db.execute("SELECT COUNT(*) AS qtd, COALESCE(SUM(total),0) AS receita FROM pedido"
                       " WHERE status != 'cancelado'").fetchone()
        abertos = db.execute("SELECT COUNT(*) FROM pedido WHERE status IN"
                             " ('confirmado','em_preparo','saiu_para_entrega')").fetchone()[0]
        baixo = db.execute("SELECT COUNT(*) FROM produto WHERE ativo = 1 AND estoque < 5").fetchone()[0]
        return {"pedidos": r["qtd"], "receita": r["receita"], "abertos": abertos, "estoque_baixo": baixo}
