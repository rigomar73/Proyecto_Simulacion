import numpy as np
import pytest

from modelado.graficas_3d import (
    compilar_superficie,
    graficar_superficie_3d
)


def test_compilar_superficie_evalua_variables_y_funciones():

    funcion = compilar_superficie("x^2 + sin(y)")
    valores_x = np.array([[1.0, 2.0]])
    valores_y = np.array([[0.0, np.pi / 2]])

    resultado = funcion(valores_x, valores_y)

    np.testing.assert_allclose(resultado, [[1.0, 5.0]])


@pytest.mark.parametrize(
    "expresion",
    [
        "z + x",
        "__import__('os')",
        "x.__class__",
        "sin(x, y)",
        "x if y > 0 else 0",
        "1e309"
    ]
)
def test_compilar_superficie_rechaza_expresiones_no_permitidas(
    expresion
):

    with pytest.raises(ValueError):
        compilar_superficie(expresion)


def test_graficar_superficie_crea_malla_interactiva():

    figura = graficar_superficie_3d(
        "x^2 + y^2",
        -1,
        1,
        -2,
        2,
        resolucion=12
    )

    assert len(figura.data) == 1
    assert figura.data[0].type == "surface"
    assert np.asarray(figura.data[0].z).shape == (12, 12)


@pytest.mark.parametrize(
    "argumentos",
    [
        {"x_min": 2, "x_max": 1},
        {"y_min": 3, "y_max": 3},
        {"resolucion": 9},
        {"resolucion": 201}
    ]
)
def test_graficar_superficie_valida_dominio_y_resolucion(
    argumentos
):

    with pytest.raises(ValueError):
        graficar_superficie_3d("x + y", **argumentos)


def test_graficar_superficie_rechaza_dominio_sin_valores_finitos():

    with pytest.raises(ValueError, match="valores reales finitos"):
        graficar_superficie_3d("sqrt(-1)", resolucion=10)
