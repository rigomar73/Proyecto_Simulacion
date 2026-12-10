import pytest

from matematicas.series_taylor import calcular_taylor


def test_taylor_construye_polinomio_alrededor_de_un_centro():

    resultado = calcular_taylor(
        "x^2",
        orden=2,
        centro="1",
        punto="2"
    )

    assert resultado["tipo"] == "Taylor"
    assert resultado["polinomio"] == "x**2"
    assert resultado["aproximacion"] == "4"
    assert resultado["valor_real"] == "4"
    assert resultado["error_real"] == "0"
    assert len(resultado["pasos"]) == 3
    assert resultado["pasos"][1]["Coeficiente f⁽ᵏ⁾(a)/k!"] == "2"


def test_maclaurin_calcula_aproximacion_y_error_real_en_el_punto():

    resultado = calcular_taylor(
        "sin(x)",
        orden=5,
        centro=0,
        punto=1
    )

    assert resultado["tipo"] == "Maclaurin"
    assert resultado["polinomio"] == "x**5/120 - x**3/6 + x"
    assert resultado["error_real_disponible"]
    assert resultado["error_real"] == "101/120 - sin(1)"
    assert "no es una cota global" in resultado["aclaracion_error"]


def test_orden_cero_produce_el_valor_de_la_funcion_en_el_centro():

    resultado = calcular_taylor(
        "exp(x)",
        orden=0,
        centro="1",
        punto="2"
    )

    assert resultado["polinomio"] == "E"
    assert resultado["aproximacion"] == "E"
    assert len(resultado["pasos"]) == 1


def test_acepta_el_orden_maximo_de_veinte():

    resultado = calcular_taylor("exp(x)", 20, "0", "1")

    assert resultado["orden"] == 20
    assert len(resultado["pasos"]) == 21
    assert "x**20/2432902008176640000" in resultado["polinomio"]


def test_no_calcula_error_real_si_la_funcion_no_es_finita_en_el_punto():

    resultado = calcular_taylor(
        "1/(x - 1)",
        orden=2,
        centro="0",
        punto="1"
    )

    assert resultado["aproximacion"] == "-3"
    assert resultado["valor_real"] is None
    assert resultado["error_real"] is None
    assert not resultado["error_real_disponible"]


def test_rechaza_funcion_no_diferenciable_en_el_centro():

    with pytest.raises(ValueError, match="suficientemente diferenciable"):
        calcular_taylor("abs(x)", 1, "0", "1")


def test_rechaza_funcion_no_definida_en_el_centro():

    with pytest.raises(ValueError, match="valor real finito en el centro"):
        calcular_taylor("1/x", 2, "0", "1")


@pytest.mark.parametrize("orden", [-1, 21, 1.5, True])
def test_valida_orden_entre_cero_y_veinte(orden):

    with pytest.raises(ValueError, match="orden debe ser un entero"):
        calcular_taylor("x", orden, "0", "1")


@pytest.mark.parametrize(
    "expresion",
    ["", "x + * 2", "__import__('os').system('echo no')"]
)
def test_rechaza_expresiones_invalidas_o_no_permitidas(expresion):

    with pytest.raises(ValueError):
        calcular_taylor(expresion, 2, "0", "1")


@pytest.mark.parametrize(
    "centro, punto",
    [
        ("x", "1"),
        ("sqrt(-1)", "1"),
        ("0", "x"),
        ("0", "1/0")
    ]
)
def test_rechaza_centros_y_puntos_no_validos(centro, punto):

    with pytest.raises(ValueError):
        calcular_taylor("x^2", 2, centro, punto)
