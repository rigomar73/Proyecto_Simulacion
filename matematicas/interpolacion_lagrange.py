import ast

import sympy as sp

from utilidades.expresiones import (
    interpretar_expresion,
    interpretar_nodo,
    normalizar_expresion,
    x
)


MAX_NODOS = 20
MAX_LONGITUD_EXPRESION = 300
MAX_NODOS_AST = 150
MAX_EXPONENTE = 1000


def _interpretar_valor(texto, etiqueta):

    if not isinstance(texto, str) or not texto.strip():
        raise ValueError(f"{etiqueta} debe ser una expresión no vacía.")

    expresion = normalizar_expresion(texto)

    if len(expresion) > MAX_LONGITUD_EXPRESION:
        raise ValueError(
            f"{etiqueta} no puede superar "
            f"{MAX_LONGITUD_EXPRESION} caracteres."
        )

    try:
        arbol = ast.parse(expresion, mode="eval")
    except SyntaxError as error:
        raise ValueError(f"{etiqueta} no es una expresión válida.") from error

    if len(list(ast.walk(arbol))) > MAX_NODOS_AST:
        raise ValueError(f"{etiqueta} es demasiado complejo.")

    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, ast.Pow):
            try:
                exponente = interpretar_nodo(
                    nodo.right,
                    exactos=True,
                    expresion=expresion
                )
            except (TypeError, ValueError, NotImplementedError) as error:
                raise ValueError(
                    f"El exponente de {etiqueta.lower()} no es válido."
                ) from error

            if (
                exponente.free_symbols
                or exponente.is_real is not True
                or exponente.is_finite is not True
                or sp.Abs(exponente) > MAX_EXPONENTE
            ):
                raise ValueError(
                    f"Los exponentes de {etiqueta.lower()} deben ser "
                    f"reales, finitos y no superar {MAX_EXPONENTE}."
                )

    try:
        valor = interpretar_expresion(expresion, exactos=True)
    except ValueError as error:
        raise ValueError(f"{etiqueta} no es válida: {error}") from error

    if valor.free_symbols:
        raise ValueError(f"{etiqueta} no puede contener variables.")

    if valor.is_real is not True:
        raise ValueError(f"{etiqueta} debe ser un valor real.")

    if valor.is_finite is not True:
        raise ValueError(f"{etiqueta} debe ser finito.")

    return sp.simplify(valor)


def _parsear_lista_valores(texto, etiqueta):

    if not isinstance(texto, str) or not texto.strip():
        raise ValueError(f"Ingresa la lista de {etiqueta}.")

    if len(texto) > MAX_NODOS * (MAX_LONGITUD_EXPRESION + 2):
        raise ValueError(
            f"La lista de {etiqueta} supera el límite de "
            f"{MAX_NODOS} nodos."
        )

    partes = [parte.strip() for parte in texto.split(",")]

    if len(partes) > MAX_NODOS:
        raise ValueError(f"Se permite un máximo de {MAX_NODOS} nodos.")

    if any(not parte for parte in partes):
        raise ValueError(
            f"La lista de {etiqueta} contiene una entrada vacía."
        )

    return [
        _interpretar_valor(parte, f"{etiqueta}, posición {indice}")
        for indice, parte in enumerate(partes, start=1)
    ]


def interpolar_lagrange(nodos_x, nodos_y, punto):

    valores_x = _parsear_lista_valores(nodos_x, "x_i")
    valores_y = _parsear_lista_valores(nodos_y, "y_i")

    if len(valores_x) != len(valores_y):
        raise ValueError(
            "Las listas x_i e y_i deben tener la misma cantidad de valores."
        )

    if len(valores_x) < 2:
        raise ValueError(
            "Se requieren al menos dos pares de nodos para interpolar."
        )

    punto = _interpretar_valor(punto, "El punto de evaluación")

    for indice, xi in enumerate(valores_x):
        for otro_indice in range(indice + 1, len(valores_x)):
            if sp.simplify(xi - valores_x[otro_indice]) == 0:
                raise ValueError(
                    "Los valores x_i deben ser únicos; "
                    f"se repite {sp.sstr(xi)}."
                )

    pasos = []
    terminos = []

    for indice, (xi, yi) in enumerate(zip(valores_x, valores_y)):
        numerador = sp.prod(
            x - otro_x
            for otro_indice, otro_x in enumerate(valores_x)
            if otro_indice != indice
        )
        denominador = sp.prod(
            xi - otro_x
            for otro_indice, otro_x in enumerate(valores_x)
            if otro_indice != indice
        )
        base = sp.factor(numerador / denominador)
        termino = sp.expand(yi * base)
        terminos.append(termino)
        pasos.append({
            "i": indice + 1,
            "x_i": sp.sstr(xi),
            "y_i": sp.sstr(yi),
            "Base L_i(x)": sp.sstr(base),
            "Término y_i·L_i(x)": sp.sstr(termino)
        })

    polinomio = sp.expand(sp.Add(*terminos))
    valor_en_punto = sp.simplify(polinomio.subs(x, punto))

    if (
        valor_en_punto.free_symbols
        or valor_en_punto.is_real is not True
        or valor_en_punto.is_finite is not True
    ):
        raise ValueError(
            "La interpolación no produjo un valor real finito "
            "en el punto indicado."
        )

    return {
        "nodos": len(valores_x),
        "punto": sp.sstr(punto),
        "polinomio": sp.sstr(polinomio),
        "polinomio_latex": sp.latex(polinomio),
        "valor_en_punto": sp.sstr(valor_en_punto),
        "valor_en_punto_decimal": sp.sstr(sp.N(valor_en_punto, 15)),
        "pasos": pasos,
        "aclaracion": (
            "El polinomio interpola exactamente los nodos proporcionados; "
            "no implica que represente una función desconocida fuera de ellos."
        )
    }
