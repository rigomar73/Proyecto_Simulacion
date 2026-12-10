import math

import streamlit as st

from metodos.biseccion import biseccion
from metodos.falsa_posicion import falsa_posicion
from metodos.newton_raphson import newton_raphson
from metodos.secante import secante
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


def mostrar_calculadora():

    st.title("🧮 Calculadora numérica")
    st.write(
        "Aplica los métodos numéricos que ya están implementados "
        "en el motor local."
    )
    st.caption(
        "Métodos disponibles: bisección, Newton-Raphson, secante y falsa "
        "posición. Los demás métodos numéricos permanecen pendientes."
    )

    metodo = st.selectbox(
        "Método numérico:",
        METODOS_DISPONIBLES,
        key="metodo_calculadora"
    )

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
