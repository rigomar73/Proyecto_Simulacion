from fractions import Fraction


DIGITOS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE_MINIMA = 2
BASE_MAXIMA = len(DIGITOS)
PRECISION_MAXIMA = 100
LONGITUD_MAXIMA = 256


def _validar_base(base, nombre):

    if (
        isinstance(base, bool)
        or not isinstance(base, int)
        or not BASE_MINIMA <= base <= BASE_MAXIMA
    ):
        raise ValueError(
            f"{nombre} debe ser un entero entre "
            f"{BASE_MINIMA} y {BASE_MAXIMA}."
        )


def _validar_precision(precision):

    if (
        isinstance(precision, bool)
        or not isinstance(precision, int)
        or not 0 <= precision <= PRECISION_MAXIMA
    ):
        raise ValueError(
            f"La precisión debe ser un entero entre 0 y {PRECISION_MAXIMA}."
        )


def _parsear_digitos(texto, base):

    valor = 0

    for digito in texto:
        indice = DIGITOS.find(digito)

        if indice < 0 or indice >= base:
            raise ValueError(
                f"El dígito {digito} no es válido en base {base}."
            )

        valor = valor * base + indice

    return valor


def _parsear_valor(texto, base):

    if not isinstance(texto, str):
        raise ValueError("El valor debe ingresarse como texto.")

    texto = texto.strip().upper().replace("−", "-")

    if not texto:
        raise ValueError("El valor está vacío.")

    if len(texto) > LONGITUD_MAXIMA:
        raise ValueError(
            f"El valor no puede superar {LONGITUD_MAXIMA} caracteres."
        )

    signo = 1

    if texto[0] in ("+", "-"):
        if texto[0] == "-":
            signo = -1

        texto = texto[1:]

    if texto.count(".") > 1:
        raise ValueError("El valor solo puede contener un separador decimal.")

    parte_entera, separador, parte_fraccionaria = texto.partition(".")

    if not parte_entera and not parte_fraccionaria:
        raise ValueError("El valor debe contener al menos un dígito.")

    entero = _parsear_digitos(parte_entera, base) if parte_entera else 0

    if separador and parte_fraccionaria:
        fraccion = Fraction(
            _parsear_digitos(parte_fraccionaria, base),
            base ** len(parte_fraccionaria)
        )
    else:
        fraccion = Fraction(0)

    return signo * (Fraction(entero) + fraccion)


def _formatear_entero(valor, base):

    if valor == 0:
        return "0"

    digitos = []

    while valor:
        valor, resto = divmod(valor, base)
        digitos.append(DIGITOS[resto])

    return "".join(reversed(digitos))


def _formatear_fraccion(valor, base, precision):

    if precision == 0 or valor == 0:
        return ""

    digitos = ["0"] * precision

    for indice in range(precision - 1, -1, -1):
        valor, resto = divmod(valor, base)
        digitos[indice] = DIGITOS[resto]

    return "".join(digitos).rstrip("0")


def convertir_base(
    valor,
    base_origen,
    base_destino,
    precision=12,
    modo_redondeo="half_up"
):

    _validar_base(base_origen, "La base de origen")
    _validar_base(base_destino, "La base de destino")
    _validar_precision(precision)

    modos_redondeo = {
        "half_up": "al más cercano; los empates se alejan de cero (half-up)",
        "truncate": "truncar hacia cero"
    }

    if not isinstance(modo_redondeo, str) or modo_redondeo not in modos_redondeo:
        raise ValueError(
            "El modo de redondeo debe ser 'half_up' o 'truncate'."
        )

    valor_exacto = _parsear_valor(valor, base_origen)
    magnitud = abs(valor_exacto)
    escala = base_destino ** precision
    numerador_escalado = magnitud.numerator * escala
    parte_escalada, resto = divmod(
        numerador_escalado,
        magnitud.denominator
    )

    redondeo_aplicado = resto != 0

    if modo_redondeo == "half_up" and resto * 2 >= magnitud.denominator:
        parte_escalada += 1

    if precision:
        parte_entera, parte_fraccionaria = divmod(
            parte_escalada,
            escala
        )
    else:
        parte_entera = parte_escalada
        parte_fraccionaria = 0

    resultado = _formatear_entero(parte_entera, base_destino)
    fraccion_formateada = _formatear_fraccion(
        parte_fraccionaria,
        base_destino,
        precision
    )

    if fraccion_formateada:
        resultado = f"{resultado}.{fraccion_formateada}"

    if valor_exacto < 0 and parte_escalada:
        resultado = f"-{resultado}"

    return {
        "resultado": resultado,
        "base_origen": base_origen,
        "base_destino": base_destino,
        "precision": precision,
        "redondeo": modos_redondeo[modo_redondeo],
        "modo_redondeo": modo_redondeo,
        "redondeo_aplicado": redondeo_aplicado,
        "exacto": not redondeo_aplicado
    }
