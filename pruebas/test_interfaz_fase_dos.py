from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from interfaz.calculadora import CLAVE_RESULTADO
from interfaz.visualizador import (
    CLAVE_GRAFICA_2D,
    CLAVE_GRAFICA_3D
)


def abrir_pagina(nombre):

    aplicacion = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py",
        default_timeout=30
    ).run()

    aplicacion.button(
        key=f"menu_{nombre}"
    ).click().run()

    return aplicacion


def test_calculadora_ejecuta_biseccion():

    aplicacion = abrir_pagina("Calculadora numérica")

    aplicacion.button(
        key="calcular_metodo"
    ).click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["convergencia"]
    assert abs(resultado["raiz"] - 5 ** 0.5) <= 0.0001
    assert aplicacion.get("plotly_chart")


def test_calculadora_muestra_error_si_no_hay_cambio_de_signo():

    aplicacion = abrir_pagina("Calculadora numérica")

    aplicacion.button(key="calcular_metodo").click().run()
    assert CLAVE_RESULTADO in aplicacion.session_state

    aplicacion.text_input(key="calculadora_funcion").set_value(
        "x^2 + 1"
    )
    aplicacion.number_input(
        key="calculadora_a"
    ).set_value(0.0)
    aplicacion.number_input(
        key="calculadora_b"
    ).set_value(1.0)
    aplicacion.button(key="calcular_metodo").click().run()

    assert CLAVE_RESULTADO not in aplicacion.session_state
    assert "No existe un cambio de signo" in aplicacion.error[0].value


@pytest.mark.parametrize(
    "metodo",
    ["Newton-Raphson", "Secante", "Falsa posición"]
)
def test_calculadora_ejecuta_metodos_de_fase_tres(metodo):

    aplicacion = abrir_pagina("Calculadora numérica")
    aplicacion.selectbox(key="metodo_calculadora").set_value(
        metodo
    ).run()
    aplicacion.button(key="calcular_metodo").click().run()

    datos = aplicacion.session_state[CLAVE_RESULTADO]

    assert datos["metodo"] == metodo
    assert datos["resultado"]["convergencia"]
    assert datos["resultado"]["tabla"]
    assert aplicacion.get("plotly_chart")


def test_visualizador_2d_genera_grafica():

    aplicacion = abrir_pagina("Visualizador 2D y 3D")

    aplicacion.text_input(key="visualizador_2d_funcion").set_value("x^2")
    aplicacion.button(key="generar_grafica_2d").click().run()

    assert CLAVE_GRAFICA_2D in aplicacion.session_state
    assert len(aplicacion.session_state[CLAVE_GRAFICA_2D].data) == 1


def test_visualizador_3d_rechaza_funciones_no_permitidas():

    aplicacion = abrir_pagina("Visualizador 2D y 3D")
    aplicacion.radio(key="tipo_visualizacion").set_value(
        "Superficie 3D"
    ).run()
    aplicacion.text_input(key="visualizador_3d_funcion").set_value(
        "__import__('os')"
    )
    aplicacion.button(key="generar_superficie_3d").click().run()

    assert CLAVE_GRAFICA_3D not in aplicacion.session_state
    assert "No fue posible generar la superficie" in aplicacion.error[0].value


def test_visualizador_3d_genera_superficie():

    aplicacion = abrir_pagina("Visualizador 2D y 3D")
    aplicacion.radio(key="tipo_visualizacion").set_value(
        "Superficie 3D"
    ).run()
    aplicacion.text_input(key="visualizador_3d_funcion").set_value(
        "x^2 + y^2"
    )
    aplicacion.button(key="generar_superficie_3d").click().run()

    assert CLAVE_GRAFICA_3D in aplicacion.session_state
    assert aplicacion.session_state[CLAVE_GRAFICA_3D].data[0].type == "surface"
