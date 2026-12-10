from pathlib import Path

from streamlit.testing.v1 import AppTest

from interfaz.calculadora import CLAVE_RESULTADO


def abrir_calculadora():

    aplicacion = AppTest.from_file(
        Path(__file__).resolve().parents[1] / "app.py",
        default_timeout=30
    ).run()

    aplicacion.button(
        key="menu_Calculadora numérica"
    ).click().run()

    return aplicacion


def seleccionar_herramienta(aplicacion, herramienta):

    aplicacion.selectbox(
        key="metodo_calculadora"
    ).set_value(herramienta).run()


def test_conversion_de_bases_en_calculadora():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Conversión entre bases")
    aplicacion.text_input(key="conversion_valor").set_value("0.75")
    aplicacion.number_input(
        key="conversion_base_origen"
    ).set_value(10)
    aplicacion.number_input(
        key="conversion_base_destino"
    ).set_value(2)
    aplicacion.slider(key="conversion_precision").set_value(1)
    aplicacion.selectbox(
        key="conversion_modo_redondeo"
    ).set_value("Truncar hacia cero")
    aplicacion.button(key="convertir_sistema_numerico").click().run()

    datos = aplicacion.session_state[CLAVE_RESULTADO]

    assert datos["resultado"]["resultado"] == "0.1"
    assert datos["resultado"]["modo_redondeo"] == "truncate"
    assert datos["resultado"]["redondeo_aplicado"]
    assert aplicacion.warning


def test_conversion_muestra_error_para_digito_fuera_de_base():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Conversión entre bases")
    aplicacion.text_input(key="conversion_valor").set_value("2")
    aplicacion.number_input(
        key="conversion_base_origen"
    ).set_value(2)
    aplicacion.button(key="convertir_sistema_numerico").click().run()

    assert CLAVE_RESULTADO not in aplicacion.session_state
    assert "no es válido en base 2" in aplicacion.error[0].value


def test_analisis_de_error_muestra_las_tres_medidas():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Análisis del error")
    aplicacion.text_input(
        key="analisis_valor_exacto"
    ).set_value("1/3")
    aplicacion.text_input(
        key="analisis_aproximacion"
    ).set_value("0.333")
    aplicacion.button(key="analizar_error_numerico").click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["error_absoluto"].startswith("0.000333333")
    assert resultado["error_relativo"] == "0.0010000000000000000000"
    assert resultado["error_porcentual"] == "0.10000000000000000000"
    assert resultado["error_relativo_definido"]


def test_analisis_no_define_error_relativo_para_valor_exacto_cero():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Análisis del error")
    aplicacion.text_input(
        key="analisis_valor_exacto"
    ).set_value("0")
    aplicacion.text_input(
        key="analisis_aproximacion"
    ).set_value("0.25")
    aplicacion.button(key="analizar_error_numerico").click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["error_absoluto"] == "0.25000000000000000000"
    assert resultado["error_relativo"] is None
    assert resultado["error_porcentual"] is None
    assert "valor exacto es cero" in aplicacion.info[0].value


def test_calculadora_muestra_taylor_y_error_en_el_punto():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Taylor y Maclaurin")
    aplicacion.selectbox(key="taylor_modo").set_value("Taylor")
    aplicacion.text_input(key="taylor_funcion").set_value("x^2")
    aplicacion.number_input(key="taylor_orden").set_value(2)
    aplicacion.text_input(key="taylor_centro").set_value("1")
    aplicacion.text_input(key="taylor_punto").set_value("2")
    aplicacion.button(key="calcular_taylor").click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["tipo"] == "Taylor"
    assert resultado["polinomio"] == "x**2"
    assert resultado["error_real"] == "0"
    assert "no es una cota global" in resultado["aclaracion_error"]
    assert len(resultado["pasos"]) == 3


def test_calculadora_maclaurin_no_muestra_error_en_polo():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Taylor y Maclaurin")
    aplicacion.selectbox(key="taylor_modo").set_value("Maclaurin")
    aplicacion.text_input(
        key="taylor_funcion"
    ).set_value("1/(x - 1)")
    aplicacion.number_input(key="taylor_orden").set_value(2)
    aplicacion.text_input(key="taylor_punto").set_value("1")
    aplicacion.button(key="calcular_taylor").click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["tipo"] == "Maclaurin"
    assert not resultado["error_real_disponible"]
    assert "No se muestra el error real" in aplicacion.info[0].value


def test_calculadora_taylor_informa_expresion_no_permitida():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Taylor y Maclaurin")
    aplicacion.text_input(
        key="taylor_funcion"
    ).set_value("__import__('os').system('echo no')")
    aplicacion.button(key="calcular_taylor").click().run()

    assert CLAVE_RESULTADO not in aplicacion.session_state
    assert aplicacion.error


def test_calculadora_muestra_interpolante_y_bases_de_lagrange():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Interpolación de Lagrange")
    aplicacion.button(key="calcular_lagrange").click().run()

    resultado = aplicacion.session_state[CLAVE_RESULTADO]["resultado"]

    assert resultado["polinomio"] == "x**2 + 1"
    assert resultado["valor_en_punto"] == "10"
    assert len(resultado["pasos"]) == 3


def test_calculadora_lagrange_informa_si_las_listas_tienen_distinto_tamano():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Interpolación de Lagrange")
    aplicacion.text_input(key="lagrange_nodos_x").set_value("0, 1")
    aplicacion.text_input(key="lagrange_nodos_y").set_value("1")
    aplicacion.button(key="calcular_lagrange").click().run()

    assert CLAVE_RESULTADO not in aplicacion.session_state
    assert "misma cantidad" in aplicacion.error[0].value


def test_calculadora_lagrange_informa_abscisas_repetidas():

    aplicacion = abrir_calculadora()
    seleccionar_herramienta(aplicacion, "Interpolación de Lagrange")
    aplicacion.text_input(
        key="lagrange_nodos_x"
    ).set_value("0, 1, 1")
    aplicacion.button(key="calcular_lagrange").click().run()

    assert CLAVE_RESULTADO not in aplicacion.session_state
    assert "x_i deben ser únicos" in aplicacion.error[0].value
