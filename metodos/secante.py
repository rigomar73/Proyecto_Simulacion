import math

from metodos.comunes import (
    evaluar_funcion,
    validar_control,
    validar_expresion,
    validar_numero
)
from utilidades.expresiones import crear_funcion


def secante(
    expresion,
    x0,
    x1,
    tolerancia=0.00001,
    max_iteraciones=1000
):

    x_anterior = validar_numero(x0, "El valor inicial x0")
    x_actual = validar_numero(x1, "El valor inicial x1")
    tolerancia, max_iteraciones = validar_control(
        tolerancia,
        max_iteraciones
    )

    if x_anterior == x_actual:
        raise ValueError("Los valores iniciales x0 y x1 deben ser distintos.")

    expresion_simbolica, funcion = crear_funcion(
        validar_expresion(expresion)
    )
    valor_anterior = evaluar_funcion(funcion, x_anterior)
    valor_actual = evaluar_funcion(funcion, x_actual)

    resultado = {
        "metodo": "Secante",
        "funcion": str(expresion_simbolica),
        "valores_iniciales": (x_anterior, x_actual),
        "tolerancia": tolerancia,
        "max_iteraciones": max_iteraciones,
        "iteraciones": 0,
        "tabla": [],
        "raiz": x_actual,
        "residuo": abs(valor_actual),
        "error_aproximado": None,
        "convergencia": False,
        "criterio_parada": "Máximo de iteraciones alcanzado."
    }

    if abs(valor_anterior) <= tolerancia:
        resultado["raiz"] = x_anterior
        resultado["residuo"] = abs(valor_anterior)
        resultado["convergencia"] = True
        resultado["criterio_parada"] = (
            "El residuo inicial es menor o igual que la tolerancia."
        )
        return resultado

    if abs(valor_actual) <= tolerancia:
        resultado["convergencia"] = True
        resultado["criterio_parada"] = (
            "El residuo inicial es menor o igual que la tolerancia."
        )
        return resultado

    for iteracion in range(1, max_iteraciones + 1):

        denominador = valor_actual - valor_anterior

        if not math.isfinite(denominador):
            raise ValueError("La pendiente de la secante no es finita.")

        if denominador == 0:
            resultado["criterio_parada"] = (
                "Las evaluaciones iniciales son iguales; "
                "no se puede calcular la pendiente de la secante."
            )
            break

        try:
            siguiente = x_actual - (
                valor_actual
                * (x_actual - x_anterior)
                / denominador
            )
        except (OverflowError, ZeroDivisionError) as error:
            raise ValueError(
                "El siguiente valor de la secante no es finito."
            ) from error

        siguiente = validar_numero(
            siguiente,
            "El siguiente valor de la secante"
        )
        error_aproximado = abs(siguiente - x_actual)

        if not math.isfinite(error_aproximado):
            raise ValueError("El cambio entre iteraciones no es finito.")

        siguiente_funcion = evaluar_funcion(funcion, siguiente)

        resultado["tabla"].append({
            "n": iteracion,
            "x_anterior": x_anterior,
            "x_actual": x_actual,
            "f(x_anterior)": valor_anterior,
            "f(x_actual)": valor_actual,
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

        if siguiente == x_actual or siguiente == x_anterior:
            resultado["criterio_parada"] = (
                "La iteración se estancó antes de alcanzar la tolerancia."
            )
            break

        x_anterior, x_actual = x_actual, siguiente
        valor_anterior, valor_actual = valor_actual, siguiente_funcion

    return resultado
