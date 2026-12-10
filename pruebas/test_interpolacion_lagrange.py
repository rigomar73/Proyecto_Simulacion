import pytest

from matematicas.interpolacion_lagrange import interpolar_lagrange


def test_interpolacion_recupera_polinomio_cuadratico():

    resultado = interpolar_lagrange(
        "0, 1, 2",
        "1, 2, 5",
        "3"
    )

    assert resultado["polinomio"] == "x**2 + 1"
    assert resultado["valor_en_punto"] == "10"
    assert resultado["nodos"] == 3
    assert len(resultado["pasos"]) == 3
    assert all(paso["Base L_i(x)"] for paso in resultado["pasos"])


def test_acepta_expresiones_exactas_y_nodos_negativos():

    resultado = interpolar_lagrange(
        "-1, 0, 1",
        "1, 0, 1",
        "1/2"
    )

    assert resultado["polinomio"] == "x**2"
    assert resultado["valor_en_punto"] == "1/4"


def test_requiere_al_menos_dos_pares():

    with pytest.raises(ValueError, match="al menos dos pares"):
        interpolar_lagrange("0", "1", "2")


def test_rechaza_listas_de_distinto_tamano():

    with pytest.raises(ValueError, match="misma cantidad"):
        interpolar_lagrange("0, 1", "1", "2")


def test_rechaza_abscisas_repetidas_tras_evaluar_expresiones():

    with pytest.raises(ValueError, match="x_i deben ser únicos"):
        interpolar_lagrange("1, 0.5*2", "2, 3", "0")


def test_rechaza_listas_con_entradas_vacias():

    with pytest.raises(ValueError, match="entrada vacía"):
        interpolar_lagrange("0, 1,", "1, 2, 3", "2")


@pytest.mark.parametrize(
    "nodos_x, nodos_y, punto",
    [
        ("0, x", "1, 2", "3"),
        ("0, 1", "1, sqrt(-1)", "3"),
        ("0, 1", "1, 2", "1/0"),
        ("0, 1", "1, __import__('os')", "2"),
        ("0, 1^1001", "1, 2", "2")
    ]
)
def test_rechaza_valores_no_reales_no_finitos_o_no_permitidos(
    nodos_x,
    nodos_y,
    punto
):

    with pytest.raises(ValueError):
        interpolar_lagrange(nodos_x, nodos_y, punto)


def test_limita_la_interpolacion_a_veinte_nodos():

    nodos = ", ".join(str(valor) for valor in range(21))
    valores = ", ".join(str(valor) for valor in range(21))

    with pytest.raises(ValueError, match="máximo de 20 nodos"):
        interpolar_lagrange(nodos, valores, "1")


@pytest.mark.parametrize(
    "nodos_x, nodos_y, punto",
    [
        ("", "1, 2", "0"),
        ("0, 1", "", "0"),
        ("0, 1", "1, 2", "")
    ]
)
def test_rechaza_entradas_vacias(nodos_x, nodos_y, punto):

    with pytest.raises(ValueError):
        interpolar_lagrange(nodos_x, nodos_y, punto)
