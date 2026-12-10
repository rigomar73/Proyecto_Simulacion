import math

import numpy as np


def validar_control(tolerancia, max_iteraciones):

    if isinstance(tolerancia, bool):
        raise ValueError("La tolerancia debe ser numérica.")

    try:
        tolerancia = float(tolerancia)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("La tolerancia debe ser numérica.") from error

    if not math.isfinite(tolerancia) or tolerancia <= 0:
        raise ValueError("La tolerancia debe ser positiva y finita.")

    if (
        isinstance(max_iteraciones, bool)
        or not isinstance(max_iteraciones, int)
        or max_iteraciones < 1
    ):
        raise ValueError(
            "El máximo de iteraciones debe ser un entero positivo."
        )

    return tolerancia, max_iteraciones


def validar_numero(valor, nombre):

    if isinstance(valor, bool):
        raise ValueError(f"{nombre} debe ser numérico.")

    try:
        valor = float(valor)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"{nombre} debe ser numérico.") from error

    if not math.isfinite(valor):
        raise ValueError(f"{nombre} debe ser finito.")

    return valor


def validar_expresion(expresion):

    if not isinstance(expresion, str):
        raise ValueError("La función debe ser una expresión de texto.")

    if not expresion.strip():
        raise ValueError("La expresión está vacía.")

    return expresion


def evaluar_funcion(funcion, valor, nombre="La función"):

    try:
        with np.errstate(all="ignore"):
            resultado = float(funcion(valor))
    except (TypeError, ValueError, OverflowError, ZeroDivisionError) as error:
        raise ValueError(
            f"{nombre} no se pudo evaluar en x = {valor}."
        ) from error

    if not math.isfinite(resultado):
        raise ValueError(
            f"{nombre} no tiene un valor real finito en x = {valor}."
        )

    return resultado
