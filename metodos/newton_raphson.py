import math

import sympy as sp

from metodos.comunes import (
    evaluar_funcion,
    validar_control,
    validar_expresion,
    validar_numero
)
from utilidades.expresiones import crear_funcion, x


def newton_raphson(
    expresion,
    x0,
    tolerancia=0.00001,
    max_iteraciones=1000
):

    x_actual = validar_numero(x0, "El valor inicial x0")
    tolerancia, max_iteraciones = validar_control(
        tolerancia,
        max_iteraciones
    )

    expresion_simbolica, funcion = crear_funcion(
        validar_expresion(expresion)
    )
    derivada_simbolica = sp.diff(expresion_simbolica, x)
    funcion_derivada = sp.lambdify(
        x,
        derivada_simbolica,
        modules=["numpy"]
    )
    valor_funcion = evaluar_funcion(funcion, x_actual)

    resultado = {
        "metodo": "Newton-Raphson",
        "funcion": str(expresion_simbolica),
        "valor_inicial": x_actual,
        "tolerancia": tolerancia,
        "max_iteraciones": max_iteraciones,
        "iteraciones": 0,
        "tabla": [],
        "raiz": x_actual,
        "residuo": abs(valor_funcion),
        "error_aproximado": None,
        "convergencia": False,
        "criterio_parada": "Máximo de iteraciones alcanzado."
    }

    if abs(valor_funcion) <= tolerancia:
        resultado["convergencia"] = True
        resultado["criterio_parada"] = (
            "El residuo inicial es menor o igual que la tolerancia."
        )
        return resultado

    for iteracion in range(1, max_iteraciones + 1):

        valor_derivada = evaluar_funcion(
            funcion_derivada,
            x_actual,
            "La derivada"
        )

        if valor_derivada == 0:
            resultado["criterio_parada"] = (
                "La derivada es cero; no se puede continuar."
            )
            break

        try:
            siguiente = x_actual - valor_funcion / valor_derivada
        except (OverflowError, ZeroDivisionError) as error:
            raise ValueError(
                "El siguiente valor de Newton-Raphson no es finito."
            ) from error

        siguiente = validar_numero(
            siguiente,
            "El siguiente valor de Newton-Raphson"
        )
        error_aproximado = abs(siguiente - x_actual)

        if not math.isfinite(error_aproximado):
            raise ValueError("El cambio entre iteraciones no es finito.")

        siguiente_funcion = evaluar_funcion(funcion, siguiente)

        resultado["tabla"].append({
            "n": iteracion,
            "x_n": x_actual,
            "f(x_n)": valor_funcion,
            "f'(x_n)": valor_derivada,
            "x_siguiente": siguiente,
            "f(x_siguiente)": siguiente_funcion,
            "error_aproximado": error_aproximado
        })
        resultado["iteraciones"] = iteracion
        resultado["raiz"] = siguiente
        resultado["residuo"] = abs(siguiente_funcion)
        resultado["error_aproximado"] = error_aproximado

        if abs(siguiente_funcion) <= tolerancia:
            resultado["convergencia"] = True
            resultado["criterio_parada"] = (
                "El residuo es menor o igual que la tolerancia."
            )
            break

        if siguiente == x_actual:
            resultado["criterio_parada"] = (
                "La iteración se estancó antes de alcanzar la tolerancia."
            )
            break

        x_actual = siguiente
        valor_funcion = siguiente_funcion

    return resultado
