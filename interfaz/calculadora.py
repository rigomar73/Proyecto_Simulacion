import math

import streamlit as st

from metodos.biseccion import biseccion
from metodos.falsa_posicion import falsa_posicion
from metodos.newton_raphson import newton_raphson
from metodos.secante import secante
from matematicas.analisis_error import analizar_error
from matematicas.sistemas_numericos import convertir_base
from matematicas.series_taylor import calcular_taylor, ORDEN_MAXIMO
from matematicas.interpolacion_lagrange import interpolar_lagrange, MAX_NODOS
from modelado.graficas_2d import graficar_biseccion, graficar_funcion


CLAVE_RESULTADO = "resultado_calculadora"

METODOS_DISPONIBLES = [
    "Bisección",
    "Newton-Raphson",
    "Secante",
    "Falsa posición"
]

METODOS = {
    "Bisección": biseccion,
    "Newton-Raphson": newton_raphson,
    "Secante": secante,
    "Falsa posición": falsa_posicion
}

HERRAMIENTAS_DISPONIBLES = [
    *METODOS_DISPONIBLES,
    "Conversión entre bases",
    "Análisis del error",
    "Taylor y Maclaurin",
    "Interpolación de Lagrange"
]


def _obtener_criterio(metodo, resultado):

    if "criterio_parada" in resultado:
        return resultado["criterio_parada"]

    if resultado["convergencia"]:
        return "La cota del error es menor o igual que la tolerancia."

    return "Se alcanzó el máximo de iteraciones."


def _mostrar_resultado(datos):

    metodo = datos["metodo"]
    expresion = datos["expresion"]
    parametros = datos["parametros"]
    resultado = datos["resultado"]
    criterio = _obtener_criterio(metodo, resultado)

    if resultado["convergencia"]:
        st.success(f"{metodo} convergió. {criterio}")
    else:
        st.warning(f"{metodo} no convergió. {criterio}")

    residuo = resultado.get("residuo")

    if residuo is None and resultado["tabla"]:
        residuo = abs(resultado["tabla"][-1].get("f(p)", 0))

    if residuo is None:
        residuo = 0.0

    error = resultado.get(
        "cota_error",
        resultado.get("error_aproximado")
    )
    etiqueta_error = (
        "Cota del error"
        if metodo in ("Bisección", "Falsa posición")
        else "Cambio aproximado |Δx|"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Raíz aproximada", f"{resultado['raiz']:.10g}")

    with col2:
        st.metric("Iteraciones", resultado["iteraciones"])

    with col3:
        st.metric("Residuo |f(x)|", f"{residuo:.5e}")

    with col4:
        valor_error = "N/D" if error is None else f"{error:.5e}"
        st.metric(etiqueta_error, valor_error)

    st.caption(f"Criterio de parada: {criterio}")

    if resultado["tabla"]:
        st.subheader("Iteraciones")
        st.dataframe(
            resultado["tabla"],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No se necesitaron iteraciones adicionales.")

    try:
        if metodo == "Bisección":
            figura = graficar_biseccion(
                expresion,
                resultado,
                mostrar_raiz=resultado["convergencia"]
            )
        else:
            puntos = [
                *parametros.values(),
                resultado["raiz"]
            ]
            minimo = min(puntos)
            maximo = max(puntos)
            amplitud = max(maximo - minimo, 1.0)
            margen = amplitud * 0.15
            dominio = (minimo - margen, maximo + margen)

            if not all(map(math.isfinite, dominio)):
                raise ValueError(
                    "No se pudo construir un dominio finito para la gráfica."
                )

            figura = graficar_funcion(
                expresion,
                dominio[0],
                dominio[1],
                raiz=resultado["raiz"],
                titulo=f"{metodo}: f(x) = {expresion}"
            )
    except (ValueError, TypeError, OverflowError) as error:
        st.warning(f"No fue posible generar la gráfica: {error}")
    else:
        st.plotly_chart(
            figura,
            use_container_width=True,
            key="grafica_calculadora_metodo"
        )


def _mostrar_metodo(metodo):

    with st.form("calculadora_form"):

        expresion = st.text_input(
            "Función f(x)",
            value="x^2 - 5",
            help="Usa x, números, operadores y funciones matemáticas permitidas.",
            key="calculadora_funcion"
        )

        parametros = {}

        if metodo == "Newton-Raphson":
            parametros["x0"] = st.number_input(
                "Valor inicial x0",
                value=2.0,
                key="calculadora_x0"
            )

        elif metodo == "Secante":
            col1, col2 = st.columns(2)

            with col1:
                parametros["x0"] = st.number_input(
                    "Valor inicial x0",
                    value=2.0,
                    key="calculadora_x0"
                )

            with col2:
                parametros["x1"] = st.number_input(
                    "Valor inicial x1",
                    value=3.0,
                    key="calculadora_x1"
                )

        else:
            col1, col2 = st.columns(2)

            with col1:
                parametros["a"] = st.number_input(
                    "Límite inferior a",
                    value=2.0,
                    key="calculadora_a"
                )

            with col2:
                parametros["b"] = st.number_input(
                    "Límite superior b",
                    value=3.0,
                    key="calculadora_b"
                )

        col1, col2 = st.columns(2)

        with col1:
            tolerancia = st.number_input(
                "Tolerancia",
                min_value=0.0,
                value=0.0001,
                step=0.0001,
                format="%.8g",
                key="calculadora_tolerancia"
            )

        with col2:
            max_iteraciones = st.number_input(
                "Máximo de iteraciones",
                min_value=1,
                max_value=10000,
                value=1000,
                step=1,
                key="calculadora_max_iteraciones"
            )

        calcular = st.form_submit_button(
            "Calcular",
            type="primary",
            key="calcular_metodo"
        )

    if calcular:

        st.session_state.pop(CLAVE_RESULTADO, None)

        try:
            resultado = METODOS[metodo](
                expresion,
                **parametros,
                tolerancia=tolerancia,
                max_iteraciones=max_iteraciones
            )
        except (ValueError, TypeError, OverflowError) as error:
            st.error(f"No fue posible calcular con {metodo}: {error}")
        else:
            st.session_state[CLAVE_RESULTADO] = {
                "metodo": metodo,
                "expresion": expresion,
                "parametros": parametros,
                "resultado": resultado
            }

    datos = st.session_state.get(CLAVE_RESULTADO)

    if datos is None or datos["metodo"] != metodo:
        return

    _mostrar_resultado(datos)


def _mostrar_conversion():

    st.caption(
        "Bases enteras de 2 a 36; letras A–Z representan los dígitos 10–35. "
        "La precisión limita la cantidad máxima de dígitos fraccionarios."
    )

    with st.form("calculadora_conversion_form"):

        valor = st.text_input(
            "Valor a convertir",
            value="10.625",
            key="conversion_valor"
        )

        col1, col2 = st.columns(2)

        with col1:
            base_origen = st.number_input(
                "Base de origen",
                min_value=2,
                max_value=36,
                value=10,
                step=1,
                key="conversion_base_origen"
            )

        with col2:
            base_destino = st.number_input(
                "Base de destino",
                min_value=2,
                max_value=36,
                value=2,
                step=1,
                key="conversion_base_destino"
            )

        precision = st.slider(
            "Máximo de dígitos fraccionarios",
            min_value=0,
            max_value=30,
            value=10,
            step=1,
            key="conversion_precision"
        )

        modo_redondeo = st.selectbox(
            "Modo de redondeo",
            [
                "Al más cercano; empates alejándose de cero",
                "Truncar hacia cero"
            ],
            key="conversion_modo_redondeo"
        )

        convertir = st.form_submit_button(
            "Convertir",
            type="primary",
            key="convertir_sistema_numerico"
        )

    if convertir:

        st.session_state.pop(CLAVE_RESULTADO, None)

        try:
            resultado = convertir_base(
                valor,
                base_origen,
                base_destino,
                precision,
                (
                    "half_up"
                    if modo_redondeo.startswith("Al más cercano")
                    else "truncate"
                )
            )
        except ValueError as error:
            st.error(f"No fue posible convertir el valor: {error}")
        else:
            st.session_state[CLAVE_RESULTADO] = {
                "metodo": "Conversión entre bases",
                "resultado": resultado
            }

    datos = st.session_state.get(CLAVE_RESULTADO)

    if datos is None or datos["metodo"] != "Conversión entre bases":
        return

    resultado = datos["resultado"]
    st.subheader("Resultado de la conversión")
    st.code(resultado["resultado"])
    st.caption(
        f"Base {resultado['base_origen']} → base "
        f"{resultado['base_destino']}; máximo "
        f"{resultado['precision']} dígitos fraccionarios."
    )
    st.caption(f"Redondeo: {resultado['redondeo']}.")

    if resultado["redondeo_aplicado"]:
        st.warning(
            "El valor fue aproximado según el modo y la precisión seleccionados."
        )
    else:
        st.success("La representación resultante es exacta.")


def _mostrar_analisis_error():

    st.caption(
        "Introduce expresiones numéricas exactas y permitidas. "
        "El error absoluto es |exacto − aproximación|."
    )

    with st.form("calculadora_analisis_error_form"):

        valor_exacto = st.text_input(
            "Valor exacto",
            value="1/3",
            key="analisis_valor_exacto"
        )

        aproximacion = st.text_input(
            "Aproximación",
            value="0.333",
            key="analisis_aproximacion"
        )

        analizar = st.form_submit_button(
            "Analizar error",
            type="primary",
            key="analizar_error_numerico"
        )

    if analizar:

        st.session_state.pop(CLAVE_RESULTADO, None)

        try:
            resultado = analizar_error(
                valor_exacto,
                aproximacion
            )
        except ValueError as error:
            st.error(f"No fue posible analizar los valores: {error}")
        else:
            st.session_state[CLAVE_RESULTADO] = {
                "metodo": "Análisis del error",
                "resultado": resultado
            }

    datos = st.session_state.get(CLAVE_RESULTADO)

    if datos is None or datos["metodo"] != "Análisis del error":
        return

    resultado = datos["resultado"]

    st.markdown(
        f"Valor exacto: `{resultado['valor_exacto']}`  \n"
        f"Aproximación: `{resultado['aproximacion']}`"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Error absoluto", resultado["error_absoluto"])

    with col2:
        error_relativo = resultado["error_relativo"]
        st.metric(
            "Error relativo",
            "Indefinido" if error_relativo is None else error_relativo
        )

    with col3:
        error_porcentual = resultado["error_porcentual"]
        valor_porcentual = (
            "Indefinido"
            if error_porcentual is None
            else f"{error_porcentual}%"
        )
        st.metric("Error porcentual", valor_porcentual)

    if not resultado["error_relativo_definido"]:
        st.info(
            "El error relativo y porcentual no están definidos cuando "
            "el valor exacto es cero."
        )


def _mostrar_taylor():

    st.caption(
        f"Construye Taylor o Maclaurin hasta orden {ORDEN_MAXIMO}. "
        "El error real, si existe, solo corresponde al punto evaluado; "
        "no es una cota global del error."
    )

    with st.form("calculadora_taylor_form"):

        modo = st.selectbox(
            "Tipo de desarrollo",
            ["Taylor", "Maclaurin"],
            key="taylor_modo"
        )

        expresion = st.text_input(
            "Función f(x)",
            value="sin(x)",
            help="Usa x, números, operadores y funciones matemáticas permitidas.",
            key="taylor_funcion"
        )

        orden = st.number_input(
            "Orden n",
            min_value=0,
            max_value=ORDEN_MAXIMO,
            value=5,
            step=1,
            key="taylor_orden"
        )

        if modo == "Taylor":
            centro = st.text_input(
                "Centro a",
                value="0",
                key="taylor_centro"
            )
        else:
            centro = "0"
            st.caption("Maclaurin usa el centro a = 0.")

        punto = st.text_input(
            "Punto x para evaluar",
            value="1",
            key="taylor_punto"
        )

        calcular = st.form_submit_button(
            "Calcular polinomio",
            type="primary",
            key="calcular_taylor"
        )

    if calcular:

        st.session_state.pop(CLAVE_RESULTADO, None)

        try:
            resultado = calcular_taylor(
                expresion,
                orden,
                centro,
                punto
            )
        except ValueError as error:
            st.error(f"No fue posible calcular el desarrollo: {error}")
        else:
            st.session_state[CLAVE_RESULTADO] = {
                "metodo": "Taylor y Maclaurin",
                "resultado": resultado
            }

    datos = st.session_state.get(CLAVE_RESULTADO)

    if datos is None or datos["metodo"] != "Taylor y Maclaurin":
        return

    resultado = datos["resultado"]
    st.success(
        f"Polinomio de {resultado['tipo']} de orden "
        f"{resultado['orden']} alrededor de a = {resultado['centro']}."
    )
    st.latex(
        rf"P_{{{resultado['orden']}}}(x) = "
        rf"{resultado['polinomio_latex']}"
    )
    st.metric(
        f"Aproximación en x = {resultado['punto']}",
        resultado["aproximacion_decimal"]
    )
    st.subheader("Desarrollo término a término")
    st.dataframe(
        resultado["pasos"],
        use_container_width=True,
        hide_index=True
    )
    st.caption(resultado["aclaracion_error"])

    if resultado["error_real_disponible"]:
        col1, col2 = st.columns(2)

        with col1:
            st.metric("Valor real f(x)", resultado["valor_real"])

        with col2:
            st.metric(
                "Error real absoluto en x",
                resultado["error_real_decimal"]
            )
    else:
        st.info(f"No se muestra el error real: {resultado['error_real_razon']}")


def _mostrar_lagrange():

    st.caption(
        "Ingresa x_i e y_i como listas de expresiones numéricas separadas "
        f"por comas; se admiten entre 2 y {MAX_NODOS} pares. "
        "Las x_i deben ser distintas."
    )

    with st.form("calculadora_lagrange_form"):

        nodos_x = st.text_input(
            "Nodos x_i",
            value="0, 1, 2",
            key="lagrange_nodos_x"
        )

        nodos_y = st.text_input(
            "Valores y_i",
            value="1, 2, 5",
            key="lagrange_nodos_y"
        )

        punto = st.text_input(
            "Punto de evaluación x",
            value="3",
            key="lagrange_punto"
        )

        interpolar = st.form_submit_button(
            "Interpolar",
            type="primary",
            key="calcular_lagrange"
        )

    if interpolar:

        st.session_state.pop(CLAVE_RESULTADO, None)

        try:
            resultado = interpolar_lagrange(
                nodos_x,
                nodos_y,
                punto
            )
        except ValueError as error:
            st.error(f"No fue posible interpolar los nodos: {error}")
        else:
            st.session_state[CLAVE_RESULTADO] = {
                "metodo": "Interpolación de Lagrange",
                "resultado": resultado
            }

    datos = st.session_state.get(CLAVE_RESULTADO)

    if datos is None or datos["metodo"] != "Interpolación de Lagrange":
        return

    resultado = datos["resultado"]
    st.success(f"Polinomio interpolante con {resultado['nodos']} nodos.")
    st.latex(rf"P(x) = {resultado['polinomio_latex']}")
    st.metric(
        f"P({resultado['punto']})",
        resultado["valor_en_punto_decimal"]
    )
    st.subheader("Bases y procedimiento de Lagrange")
    st.dataframe(
        resultado["pasos"],
        use_container_width=True,
        hide_index=True
    )
    st.info(resultado["aclaracion"])


def mostrar_calculadora():

    st.title("🧮 Calculadora numérica")
    st.write(
        "Aplica los métodos numéricos implementados y herramientas "
        "de análisis disponibles."
    )
    st.caption(
        "Métodos disponibles: bisección, Newton-Raphson, secante y falsa "
        "posición. También puedes convertir bases y analizar errores. "
        "Otras herramientas siguen pendientes."
    )

    herramienta = st.selectbox(
        "Método o herramienta:",
        HERRAMIENTAS_DISPONIBLES,
        key="metodo_calculadora"
    )

    if herramienta in METODOS:
        _mostrar_metodo(herramienta)
    elif herramienta == "Conversión entre bases":
        _mostrar_conversion()
    elif herramienta == "Análisis del error":
        _mostrar_analisis_error()
    elif herramienta == "Taylor y Maclaurin":
        _mostrar_taylor()
    else:
        _mostrar_lagrange()
