import ast

import sympy as sp

from utilidades.expresiones import (
    interpretar_expresion,
    normalizar_expresion,
    x
)


ORDEN_MAXIMO = 20
MENSAJE_ERROR_REAL = (
    "El error real corresponde únicamente al punto evaluado; "
    "no es una cota global del error."
)


def _leer_expresion_funcion(expresion):

    if not isinstance(expresion, str):
        raise ValueError("La función debe ser una expresión de texto.")

    expresion_original = expresion.strip()
    expresion_normalizada = normalizar_expresion(expresion_original)

    if not expresion_normalizada:
        raise ValueError("La expresión está vacía.")

    if len(expresion_normalizada) > 300:
        raise ValueError("La expresión es demasiado extensa.")

    try:
        arbol = ast.parse(expresion_normalizada, mode="eval")
    except SyntaxError as error:
        raise ValueError("La expresión matemática no es válida.") from error

    if len(list(ast.walk(arbol))) > 150:
        raise ValueError("La expresión es demasiado compleja.")

    try:
        funcion = interpretar_expresion(
            expresion_normalizada,
            exactos=True
        )
    except ValueError as error:
        raise ValueError(f"Función no válida: {error}") from error

    if funcion.free_symbols - {x}:
        raise ValueError("La función solo puede depender de x.")

    return expresion_original, funcion


def _interpretar_numero(valor, etiqueta):

    if isinstance(valor, bool):
        raise ValueError(f"{etiqueta} debe ser un número real finito.")

    if isinstance(valor, str):
        expresion = valor
    elif isinstance(valor, (int, float)):
        expresion = str(valor)
    elif isinstance(valor, sp.Basic) and not valor.free_symbols:
        expresion = sp.sstr(valor)
    else:
        raise ValueError(f"{etiqueta} debe ser un número real finito.")

    try:
        numero = interpretar_expresion(expresion, exactos=True)
    except ValueError as error:
        raise ValueError(f"{etiqueta} no es válido: {error}") from error

    return _validar_real_finito(numero, etiqueta)


def _validar_real_finito(valor, etiqueta):

    if valor.free_symbols:
        raise ValueError(f"{etiqueta} no puede contener variables.")

    if valor.is_real is not True:
        raise ValueError(f"{etiqueta} debe ser un número real.")

    if valor.is_finite is not True:
        raise ValueError(f"{etiqueta} debe ser finito.")

    return sp.simplify(valor)


def _es_real_finito(valor):

    return (
        isinstance(valor, sp.Basic)
        and not valor.free_symbols
        and valor.is_real is True
        and valor.is_finite is True
    )


def _validar_derivada_en_centro(derivada, centro, orden):

    etiqueta = f"La derivada de orden {orden} en el centro"

    try:
        valor = sp.simplify(derivada.subs(x, centro))
    except (TypeError, ValueError, NotImplementedError, RecursionError) as error:
        raise ValueError(
            f"No se pudo evaluar {etiqueta.lower()}."
        ) from error

    valor = _validar_real_finito(valor, etiqueta)
    limites = []

    for direccion in ("-", "+"):
        try:
            limite = sp.limit(
                derivada,
                x,
                centro,
                dir=direccion
            )
        except (
            TypeError,
            ValueError,
            NotImplementedError,
            RecursionError
        ) as error:
            raise ValueError(
                "No se pudo comprobar que la función sea diferenciable "
                "en el centro."
            ) from error

        if not _es_real_finito(limite):
            raise ValueError(
                "La función o una de sus derivadas no tiene un límite "
                "real finito en el centro."
            )

        limites.append(sp.simplify(limite))

    if (
        sp.simplify(limites[0] - limites[1]) != 0
        or sp.simplify(limites[0] - valor) != 0
    ):
        raise ValueError(
            "La función no es suficientemente diferenciable en el centro "
            "para el orden solicitado."
        )

    return valor


def calcular_taylor(expresion, orden, centro, punto):

    if (
        isinstance(orden, bool)
        or not isinstance(orden, int)
        or not 0 <= orden <= ORDEN_MAXIMO
    ):
        raise ValueError(
            f"El orden debe ser un entero entre 0 y {ORDEN_MAXIMO}."
        )

    expresion_original, funcion = _leer_expresion_funcion(expresion)
    centro = _interpretar_numero(centro, "El centro")
    punto = _interpretar_numero(punto, "El punto de evaluación")

    valor_en_centro = sp.simplify(funcion.subs(x, centro))

    if not _es_real_finito(valor_en_centro):
        raise ValueError(
            "La función debe estar definida con un valor real finito "
            "en el centro."
        )

    pasos = []
    terminos = []
    derivada = funcion

    for indice in range(orden + 1):
        derivada_en_centro = _validar_derivada_en_centro(
            derivada,
            centro,
            indice
        )
        coeficiente = sp.simplify(
            derivada_en_centro / sp.factorial(indice)
        )
        termino = (
            coeficiente
            if indice == 0
            else coeficiente * (x - centro) ** indice
        )
        termino = sp.expand(termino)
        terminos.append(termino)
        pasos.append({
            "Orden k": indice,
            "Derivada evaluada f⁽ᵏ⁾(a)": sp.sstr(derivada_en_centro),
            "Coeficiente f⁽ᵏ⁾(a)/k!": sp.sstr(coeficiente),
            "Término": sp.sstr(termino)
        })

        if indice < orden:
            try:
                derivada = sp.diff(derivada, x)
            except (
                TypeError,
                ValueError,
                NotImplementedError,
                RecursionError
            ) as error:
                raise ValueError(
                    "No se pudieron calcular las derivadas necesarias "
                    "para el orden solicitado."
                ) from error

    polinomio = sp.expand(sp.Add(*terminos))
    aproximacion = sp.simplify(polinomio.subs(x, punto))
    aproximacion = _validar_real_finito(
        aproximacion,
        "La aproximación en el punto"
    )

    try:
        valor_real = sp.simplify(funcion.subs(x, punto))
    except (TypeError, ValueError, NotImplementedError, RecursionError):
        valor_real = None

    error_real = None
    razon_error_no_disponible = None

    if valor_real is None:
        razon_error_no_disponible = (
            "No se pudo verificar que la función tenga un valor real "
            "finito en el punto indicado."
        )
    elif not _es_real_finito(valor_real):
        razon_error_no_disponible = (
            "La función no tiene un valor real finito en el punto indicado."
        )
    else:
        try:
            diferencia = sp.simplify(sp.Abs(valor_real - aproximacion))
        except (TypeError, ValueError, NotImplementedError, RecursionError):
            diferencia = None

        if _es_real_finito(diferencia):
            error_real = diferencia
        else:
            razon_error_no_disponible = (
                "No se pudo verificar que el error sea real y finito."
            )

    es_maclaurin = sp.simplify(centro) == 0

    return {
        "expresion": expresion_original,
        "tipo": "Maclaurin" if es_maclaurin else "Taylor",
        "orden": orden,
        "centro": sp.sstr(centro),
        "punto": sp.sstr(punto),
        "polinomio": sp.sstr(polinomio),
        "polinomio_latex": sp.latex(polinomio),
        "aproximacion": sp.sstr(aproximacion),
        "aproximacion_decimal": sp.sstr(sp.N(aproximacion, 15)),
        "valor_real": (
            sp.sstr(valor_real)
            if valor_real is not None and _es_real_finito(valor_real)
            else None
        ),
        "error_real": (
            sp.sstr(error_real)
            if error_real is not None
            else None
        ),
        "error_real_decimal": (
            sp.sstr(sp.N(error_real, 15))
            if error_real is not None
            else None
        ),
        "error_real_disponible": error_real is not None,
        "error_real_razon": razon_error_no_disponible,
        "aclaracion_error": MENSAJE_ERROR_REAL,
        "pasos": pasos
    }
