import math

import streamlit as st

from modelado.graficas_2d import graficar_funcion
from modelado.graficas_3d import graficar_superficie_3d


CLAVE_GRAFICA_2D = "resultado_visualizador_2d"
CLAVE_GRAFICA_3D = "resultado_visualizador_3d"


def _mostrar_visualizador_2d():

    with st.form("visualizador_2d_form"):

        expresion = st.text_input(
            "Función f(x)",
            value="x^2 - 4",
            help="Usa x, números, operadores y funciones matemáticas permitidas.",
            key="visualizador_2d_funcion"
        )

        col1, col2 = st.columns(2)

        with col1:
            limite_inferior = st.number_input(
                "Mínimo de x",
                value=-5.0,
                key="visualizador_2d_x_min"
            )

        with col2:
            limite_superior = st.number_input(
                "Máximo de x",
                value=5.0,
                key="visualizador_2d_x_max"
            )

        graficar = st.form_submit_button(
            "Generar gráfica 2D",
            type="primary",
            key="generar_grafica_2d"
        )

    if graficar:

        st.session_state.pop(CLAVE_GRAFICA_2D, None)

        if not all(
            map(math.isfinite, (limite_inferior, limite_superior))
        ):
            st.error("Los límites del dominio deben ser finitos.")
        elif limite_inferior >= limite_superior:
            st.error("El mínimo de x debe ser menor que el máximo.")
        else:
            try:
                figura = graficar_funcion(
                    expresion,
                    limite_inferior,
                    limite_superior,
                    titulo=f"f(x) = {expresion}"
                )
            except (ValueError, TypeError, OverflowError) as error:
                st.error(f"No fue posible generar la gráfica: {error}")
            else:
                st.session_state[CLAVE_GRAFICA_2D] = figura

    figura = st.session_state.get(CLAVE_GRAFICA_2D)

    if figura is not None:
        st.plotly_chart(
            figura,
            use_container_width=True,
            key="visualizador_grafica_2d"
        )


def _mostrar_visualizador_3d():

    st.caption(
        "Representa superficies reales de la forma z = f(x, y). "
        "La expresión se evalúa con un AST seguro y funciones permitidas."
    )

    with st.form("visualizador_3d_form"):

        expresion = st.text_input(
            "Superficie z = f(x, y)",
            value="sin(x) * cos(y)",
            help="Variables permitidas: x, y. Ejemplo: x^2 + y^2.",
            key="visualizador_3d_funcion"
        )

        col1, col2 = st.columns(2)

        with col1:
            x_min = st.number_input(
                "Mínimo de x",
                value=-2.0,
                key="visualizador_3d_x_min"
            )
            y_min = st.number_input(
                "Mínimo de y",
                value=-2.0,
                key="visualizador_3d_y_min"
            )

        with col2:
            x_max = st.number_input(
                "Máximo de x",
                value=2.0,
                key="visualizador_3d_x_max"
            )
            y_max = st.number_input(
                "Máximo de y",
                value=2.0,
                key="visualizador_3d_y_max"
            )

        resolucion = st.slider(
            "Resolución de la malla",
            min_value=10,
            max_value=100,
            value=50,
            step=5,
            help="A mayor resolución, mayor detalle y tiempo de cálculo."
        )

        graficar = st.form_submit_button(
            "Generar superficie 3D",
            type="primary",
            key="generar_superficie_3d"
        )

    if graficar:

        st.session_state.pop(CLAVE_GRAFICA_3D, None)

        try:
            figura = graficar_superficie_3d(
                expresion,
                x_min,
                x_max,
                y_min,
                y_max,
                resolucion
            )
        except (ValueError, TypeError, OverflowError) as error:
            st.error(f"No fue posible generar la superficie: {error}")
        else:
            st.session_state[CLAVE_GRAFICA_3D] = figura

    figura = st.session_state.get(CLAVE_GRAFICA_3D)

    if figura is not None:
        st.plotly_chart(
            figura,
            use_container_width=True,
            key="visualizador_grafica_3d"
        )


def mostrar_visualizador():

    st.title("📊 Visualizador matemático")
    st.write(
        "Explora funciones de una variable y superficies de dos variables."
    )

    tipo = st.radio(
        "Tipo de visualización:",
        ["Gráfica 2D", "Superficie 3D"],
        horizontal=True,
        key="tipo_visualizacion"
    )

    if tipo == "Gráfica 2D":
        _mostrar_visualizador_2d()
    else:
        _mostrar_visualizador_3d()
