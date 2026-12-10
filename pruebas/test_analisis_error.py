from decimal import Decimal

import pytest

from matematicas.analisis_error import analizar_error


def test_calcula_errores_absoluto_relativo_y_porcentual():

    resultado = analizar_error("1/3", "0.333")

    assert abs(
        Decimal(resultado["error_absoluto"])
        - Decimal(1) / Decimal(3000)
    ) < Decimal("1e-20")
    assert Decimal(resultado["error_relativo"]) == Decimal("0.001")
    assert Decimal(resultado["error_porcentual"]) == Decimal("0.1")
    assert resultado["error_relativo_definido"]


def test_error_cero_si_aproximacion_coincide_con_valor_exacto():

    resultado = analizar_error("sqrt(2)", "sqrt(2)")

    assert Decimal(resultado["error_absoluto"]) == 0
    assert Decimal(resultado["error_relativo"]) == 0
    assert Decimal(resultado["error_porcentual"]) == 0


def test_error_relativo_es_indefinido_si_valor_exacto_es_cero():

    resultado = analizar_error("0", "0.25")

    assert Decimal(resultado["error_absoluto"]) == Decimal("0.25")
    assert resultado["error_relativo"] is None
    assert resultado["error_porcentual"] is None
    assert not resultado["error_relativo_definido"]


def test_error_relativo_usa_magnitud_del_valor_exacto_negativo():

    resultado = analizar_error("-2", "-1.5")

    assert Decimal(resultado["error_absoluto"]) == Decimal("0.5")
    assert Decimal(resultado["error_relativo"]) == Decimal("0.25")
    assert Decimal(resultado["error_porcentual"]) == Decimal("25")


@pytest.mark.parametrize(
    "valor_exacto, aproximacion",
    [
        ("", "1"),
        ("x", "1"),
        ("1", "y"),
        ("sqrt(-1)", "0"),
        ("1/0", "0"),
        ("exp(10000)", "1")
    ]
)
def test_rechaza_valores_no_numericos_o_no_finitos(
    valor_exacto,
    aproximacion
):

    with pytest.raises(ValueError):
        analizar_error(valor_exacto, aproximacion)
