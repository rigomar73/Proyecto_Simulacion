import math

import pytest

from metodos.falsa_posicion import falsa_posicion
from metodos.newton_raphson import newton_raphson
from metodos.secante import secante


def test_newton_raphson_converge_y_registra_iteraciones():

    resultado = newton_raphson(
        "x^2 - 2",
        1,
        tolerancia=1e-10
    )

    assert resultado["convergencia"]
    assert abs(resultado["raiz"] - math.sqrt(2)) <= 1e-10
    assert resultado["residuo"] <= resultado["tolerancia"]
    assert resultado["tabla"]
    assert resultado["criterio_parada"]


def test_newton_raphson_informa_derivada_cero():

    resultado = newton_raphson("x^2 + 1", 0)

    assert not resultado["convergencia"]
    assert resultado["iteraciones"] == 0
    assert "derivada es cero" in resultado["criterio_parada"]


@pytest.mark.parametrize(
    "argumentos",
    [
        {"x0": float("nan")},
        {"x0": True},
        {"tolerancia": 0},
        {"tolerancia": True},
        {"max_iteraciones": 1.5},
        {"max_iteraciones": True}
    ]
)
def test_newton_raphson_valida_entradas(argumentos):

    parametros = {"x0": 1}
    parametros.update(argumentos)

    with pytest.raises(ValueError):
        newton_raphson("x^2 - 2", **parametros)


def test_secante_converge_y_registra_iteraciones():

    resultado = secante(
        "x^2 - 2",
        1,
        2,
        tolerancia=1e-10
    )

    assert resultado["convergencia"]
    assert abs(resultado["raiz"] - math.sqrt(2)) <= 1e-10
    assert resultado["residuo"] <= resultado["tolerancia"]
    assert resultado["tabla"]
    assert resultado["criterio_parada"]


def test_secante_requiere_puntos_iniciales_distintos():

    with pytest.raises(ValueError, match="deben ser distintos"):
        secante("x^2 - 2", 1, 1)


def test_secante_informa_pendiente_inicial_nula():

    resultado = secante("x^2 + 1", -1, 1)

    assert not resultado["convergencia"]
    assert resultado["iteraciones"] == 0
    assert "evaluaciones iniciales son iguales" in resultado["criterio_parada"]


def test_secante_reporta_limite_de_iteraciones():

    resultado = secante(
        "x^2 - 2",
        1,
        2,
        tolerancia=1e-14,
        max_iteraciones=1
    )

    assert not resultado["convergencia"]
    assert resultado["iteraciones"] == 1
    assert resultado["criterio_parada"] == "Máximo de iteraciones alcanzado."


def test_falsa_posicion_converge_con_cota_de_intervalo():

    resultado = falsa_posicion(
        "x^2 - 2",
        1,
        2,
        tolerancia=1e-8
    )

    assert resultado["convergencia"]
    assert abs(resultado["raiz"] - math.sqrt(2)) <= 1e-8
    assert resultado["cota_error"] <= resultado["tolerancia"]
    assert resultado["tabla"]
    assert resultado["criterio_parada"]


def test_falsa_posicion_reconoce_raiz_en_extremo():

    resultado = falsa_posicion("x - 2", 2, 4)

    assert resultado["convergencia"]
    assert resultado["raiz"] == 2
    assert resultado["iteraciones"] == 0
    assert resultado["cota_error"] == 0


def test_falsa_posicion_requiere_cambio_de_signo():

    with pytest.raises(ValueError, match="cambio de signo"):
        falsa_posicion("x^2 + 1", -1, 1)


def test_falsa_posicion_reporta_limite_de_iteraciones():

    resultado = falsa_posicion(
        "x^2 - 2",
        1,
        2,
        tolerancia=1e-12,
        max_iteraciones=1
    )

    assert not resultado["convergencia"]
    assert resultado["iteraciones"] == 1
    assert resultado["cota_error"] > resultado["tolerancia"]


@pytest.mark.parametrize(
    "resolver, puntos",
    [
        (newton_raphson, (1,)),
        (secante, (1, 2)),
        (falsa_posicion, (1, 2))
    ]
)
def test_metodos_rechazan_expresiones_vacias(resolver, puntos):

    with pytest.raises(ValueError, match="expresión está vacía"):
        resolver(" ", *puntos)
