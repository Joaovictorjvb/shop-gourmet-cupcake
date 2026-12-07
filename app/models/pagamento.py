"""Model Pagamento - gateway SIMULADO (ambiente acadêmico, nenhum dado real é cobrado).

Regras da simulação:
- Pix: aprovado na hora, gera um código de transação.
- Cartão: número validado pelo algoritmo de Luhn; cartões terminados em 0000
  são recusados (permite testar o fluxo de recusa).
- Dinheiro: fica pendente e é pago na entrega.
"""
import re
import secrets
from datetime import date

from app.utils import ErroValidacao

METODOS = {"pix": "Pix", "cartao": "Cartão de crédito", "dinheiro": "Dinheiro na entrega"}


def luhn_valido(numero: str) -> bool:
    digitos = [int(d) for d in numero][::-1]
    soma = 0
    for i, d in enumerate(digitos):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        soma += d
    return soma % 10 == 0


def validar_cartao(numero: str, validade: str, cvv: str, hoje: date | None = None) -> str:
    """Valida os dados do cartão e devolve somente os dígitos do número."""
    numero = re.sub(r"\D", "", numero or "")
    if not 13 <= len(numero) <= 19 or not luhn_valido(numero):
        raise ErroValidacao("Número do cartão inválido. Confira os dígitos.", "cartao_numero")
    m = re.fullmatch(r"(\d{2})/(\d{2})", (validade or "").strip())
    if not m or not 1 <= int(m.group(1)) <= 12:
        raise ErroValidacao("Validade inválida. Use o formato MM/AA.", "cartao_validade")
    hoje = hoje or date.today()
    mes, ano = int(m.group(1)), 2000 + int(m.group(2))
    if (ano, mes) < (hoje.year, hoje.month):
        raise ErroValidacao("Cartão vencido. Use outro cartão ou forma de pagamento.", "cartao_validade")
    if not re.fullmatch(r"\d{3,4}", (cvv or "").strip()):
        raise ErroValidacao("CVV inválido: são 3 ou 4 dígitos no verso do cartão.", "cartao_cvv")
    return numero


def processar(metodo: str, valor: float, dados: dict) -> dict:
    """Simula a resposta de um gateway de pagamento."""
    if metodo not in METODOS:
        raise ErroValidacao("Escolha uma forma de pagamento.", "metodo")
    if metodo == "pix":
        return {"status": "aprovado", "codigo": "PIX-" + secrets.token_hex(6).upper(), "final": None}
    if metodo == "dinheiro":
        return {"status": "pendente", "codigo": None, "final": None}
    numero = validar_cartao(dados.get("cartao_numero"), dados.get("cartao_validade"), dados.get("cartao_cvv"))
    if numero.endswith("0000"):
        return {"status": "recusado", "codigo": None, "final": numero[-4:]}
    return {"status": "aprovado", "codigo": "CARD-" + secrets.token_hex(6).upper(), "final": numero[-4:]}
