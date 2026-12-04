from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()


@register.filter
def brl(valor):
    """Formata numero como moeda brasileira: R$ 1.234,50."""
    if valor is None or valor == "":
        return "R$ 0,00"
    try:
        numero = Decimal(str(valor))
    except InvalidOperation:
        return valor
    texto = f"{numero:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"
