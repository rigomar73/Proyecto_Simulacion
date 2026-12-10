import math

from metodos.comunes import (
    evaluar_funcion,
    validar_control,
    validar_expresion,
    validar_numero
)
from utilidades.expresiones import crear_funcion


def falsa_posicion(
    expresion,
    a,
    b,
    tolerancia=0.00001,
    max_iteraciones=1000
):

    a = validar_numero(a, "El límite a")
    b = validar_numero(b, "El límite b")
    tolerancia, max_iteraciones = validar_control(
        tolerancia,
        max_iteraciones
    )

    if a >= b:
        raise ValueError("El límite a debe ser menor que b.")

    if not math.isfinite(b - a):
        raise ValueError("El ancho del intervalo debe ser finito.")

    expresion_simbolica, funcion = crear_funcion(
        validar_expresion(expresion)
    )
    valor_a = evaluar_funcion(funcion, a)
    valor_b = evaluar_funcion(funcion, b)

    resultado = {
        "metodo": "Falsa posición",
        "funcion": str(expresion_simbolica),
        "a_inicial": a,
        "b_inicial": b,
        "fa_inicial": valor_a,
        "fb_inicial": valor_b,
        "tolerancia": tolerancia,
        "max_iteraciones": max_iteraciones,
        "iteraciones": 0,
        "tabla": [],
        "raiz": None,
        "residuo": None,
        "error_aproximado": None,
        "cota_error": None,
        "convergencia": False,
        "criterio_parada": "Máximo de iteraciones alcanzado."
    }

    if valor_a == 0 or valor_b == 0:
        raiz = a if valor_a == 0 else b
        resultado.update({
            "raiz": raiz,
            "residuo": 0.0,
            "error_aproximado": 0.0,
            "cota_error": 0.0,
            "convergencia": True,
            "criterio_parada": "Se encontró una raíz en un extremo."
        })
        return resultado

    if (valor_a > 0) == (valor_b > 0):
        raise ValueError(
            "No existe un cambio de signo entre los extremos del intervalo."
        )

    for iteracion in range(1, max_iteraciones + 1):

        denominador = valor_b - valor_a

        if not math.isfinite(denominador) or denominador == 0:
            raise ValueError(
                "No se puede calcular la interpolación de falsa posición."
            )

        try:
            punto = a - valor_a * (b - a) / denominador
        except (OverflowError, ZeroDivisionError) as error:
            raise ValueError(
                "El punto de falsa posición no es finito."
            ) from error

        punto = validar_numero(punto, "El punto de falsa posición")
        valor_punto = evaluar_funcion(funcion, punto)
        a_anterior = a
        b_anterior = b

        if valor_punto == 0:
            a_nuevo = punto
            b_nuevo = punto
        elif (valor_a > 0) != (valor_punto > 0):
            a_nuevo = a
            b_nuevo = punto
        else:
            a_nuevo = punto
            b_nuevo = b

        cota_error = b_nuevo - a_nuevo

        if not math.isfinite(cota_error):
            raise ValueError("La cota del error no es finita.")

        resultado["tabla"].append({
            "n": iteracion,
            "a": a_anterior,
            "b": b_anterior,
            "f(a)": valor_a,
            "f(b)": valor_b,
            "p": punto,
            "f(p)": valor_punto,
            "cota_error": cota_error
        })
        resultado["iteraciones"] = iteracion
        resultado["raiz"] = punto
        resultado["residuo"] = abs(valor_punto)
        resultado["error_aproximado"] = cota_error
        resultado["cota_error"] = cota_error

        if valor_punto == 0:
            resultado["convergencia"] = True
            resultado["criterio_parada"] = (
                "Se encontró una raíz exacta."
            )
            break

        if cota_error <= tolerancia:
            resultado["convergencia"] = True
            resultado["criterio_parada"] = (
                "El ancho del intervalo es menor o igual que la tolerancia."
            )
            break

        if punto == a or punto == b:
            resultado["criterio_parada"] = (
                "El intervalo se estancó por precisión numérica."
            )
            break

        a, b = a_nuevo, b_nuevo
        valor_a = evaluar_funcion(funcion, a)
        valor_b = evaluar_funcion(funcion, b)

    return resultado
