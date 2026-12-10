import sympy as sp

from matematicas.aritmetica import resolver_aritmetica
from utilidades.expresiones import interpretar_expresion


PRECISION_DECIMAL = 20


def _interpretar_valor(expresion, nombre):

    if not isinstance(expresion, str) or not expresion.strip():
        raise ValueError(f"{nombre} debe ser una expresión no vacía.")

    resolver_aritmetica(expresion)
    valor = interpretar_expresion(expresion, exactos=True)

    if valor.free_symbols:
        raise ValueError(f"{nombre} no puede contener variables.")

    if valor.is_real is not True:
        raise ValueError(f"{nombre} debe ser un valor real.")

    if valor.is_finite is not True:
        raise ValueError(f"{nombre} debe ser finito.")

    return valor


def _a_decimal(valor):

    valor_decimal = sp.N(valor, PRECISION_DECIMAL)

    if valor_decimal.is_finite is not True:
        raise ValueError("El error calculado no puede representarse.")

    return str(valor_decimal)


def analizar_error(valor_exacto, aproximacion):

    valor_exacto = _interpretar_valor(valor_exacto, "El valor exacto")
    aproximacion = _interpretar_valor(aproximacion, "La aproximación")
    error_absoluto_exacto = sp.simplify(sp.Abs(valor_exacto - aproximacion))

    if valor_exacto == 0:
        error_relativo_exacto = None
        error_porcentual_exacto = None
    else:
        error_relativo_exacto = sp.simplify(
            error_absoluto_exacto / sp.Abs(valor_exacto)
        )
        error_porcentual_exacto = sp.simplify(
            error_relativo_exacto * 100
        )

    return {
        "valor_exacto": str(valor_exacto),
        "aproximacion": str(aproximacion),
        "error_absoluto": _a_decimal(error_absoluto_exacto),
        "error_absoluto_exacto": str(error_absoluto_exacto),
        "error_relativo": (
            None
            if error_relativo_exacto is None
            else _a_decimal(error_relativo_exacto)
        ),
        "error_relativo_exacto": (
            None
            if error_relativo_exacto is None
            else str(error_relativo_exacto)
        ),
        "error_porcentual": (
            None
            if error_porcentual_exacto is None
            else _a_decimal(error_porcentual_exacto)
        ),
        "error_porcentual_exacto": (
            None
            if error_porcentual_exacto is None
            else str(error_porcentual_exacto)
        ),
        "error_relativo_definido": error_relativo_exacto is not None
    }
