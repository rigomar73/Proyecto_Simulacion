import ast
import math

import numpy as np
import plotly.graph_objects as go

from utilidades.expresiones import normalizar_expresion


FUNCIONES = {
    "sin": np.sin,
    "sen": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "asin": np.arcsin,
    "acos": np.arccos,
    "atan": np.arctan,
    "sqrt": np.sqrt,
    "exp": np.exp,
    "ln": np.log,
    "log": np.log,
    "abs": np.abs,
    "sinh": np.sinh,
    "cosh": np.cosh
}

OPERADORES = {
    ast.Add: np.add,
    ast.Sub: np.subtract,
    ast.Mult: np.multiply,
    ast.Div: np.divide,
    ast.Pow: np.power
}

CONSTANTES = {
    "pi": math.pi,
    "e": math.e,
    "E": math.e
}


def compilar_superficie(expresion):

    if not isinstance(expresion, str):
        raise ValueError("La expresión debe ser texto.")

    expresion = normalizar_expresion(expresion)

    if not expresion:
        raise ValueError("La expresión de la superficie está vacía.")

    if len(expresion) > 300:
        raise ValueError("La expresión es demasiado extensa.")

    try:
        arbol = ast.parse(expresion, mode="eval")
    except SyntaxError as error:
        raise ValueError("La expresión matemática no es válida.") from error

    if sum(1 for _ in ast.walk(arbol)) > 150:
        raise ValueError("La expresión es demasiado compleja.")

    def compilar_nodo(nodo):

        if isinstance(nodo, ast.Constant):

            if type(nodo.value) not in (int, float):
                raise ValueError("Solo se permiten constantes numéricas reales.")

            try:
                valor = float(nodo.value)
            except OverflowError as error:
                raise ValueError("Las constantes deben ser finitas.") from error

            if not math.isfinite(valor):
                raise ValueError("Las constantes deben ser finitas.")

            return lambda x_valores, y_valores: valor

        if isinstance(nodo, ast.Name):

            if nodo.id == "x":
                return lambda x_valores, y_valores: x_valores

            if nodo.id == "y":
                return lambda x_valores, y_valores: y_valores

            if nodo.id in CONSTANTES:
                valor = CONSTANTES[nodo.id]
                return lambda x_valores, y_valores: valor

            raise ValueError(f"El símbolo {nodo.id} no está permitido.")

        if isinstance(nodo, ast.BinOp):

            operador = OPERADORES.get(type(nodo.op))

            if operador is None:
                raise ValueError("El operador no está permitido.")

            izquierda = compilar_nodo(nodo.left)
            derecha = compilar_nodo(nodo.right)

            return lambda x_valores, y_valores: operador(
                izquierda(x_valores, y_valores),
                derecha(x_valores, y_valores)
            )

        if isinstance(nodo, ast.UnaryOp):

            valor = compilar_nodo(nodo.operand)

            if isinstance(nodo.op, ast.UAdd):
                return valor

            if isinstance(nodo.op, ast.USub):
                return lambda x_valores, y_valores: np.negative(
                    valor(x_valores, y_valores)
                )

            raise ValueError("El operador unario no está permitido.")

        if isinstance(nodo, ast.Call):

            if not isinstance(nodo.func, ast.Name):
                raise ValueError("Solo se permiten funciones matemáticas.")

            funcion = FUNCIONES.get(nodo.func.id)

            if funcion is None:
                raise ValueError(
                    f"La función {nodo.func.id} no está permitida."
                )

            if len(nodo.args) != 1 or nodo.keywords:
                raise ValueError(
                    "Las funciones deben recibir exactamente un argumento."
                )

            argumento = compilar_nodo(nodo.args[0])

            return lambda x_valores, y_valores: funcion(
                argumento(x_valores, y_valores)
            )

        raise ValueError("La expresión contiene elementos no permitidos.")

    return compilar_nodo(arbol.body)


def graficar_superficie_3d(
    expresion,
    x_min=-2,
    x_max=2,
    y_min=-2,
    y_max=2,
    resolucion=50
):

    try:
        x_min, x_max, y_min, y_max = map(
            float,
            (x_min, x_max, y_min, y_max)
        )
    except (TypeError, ValueError) as error:
        raise ValueError("Los límites deben ser numéricos.") from error

    limites = (x_min, x_max, y_min, y_max)

    if not all(map(math.isfinite, limites)):
        raise ValueError("Los límites deben ser valores finitos.")

    if x_min >= x_max or y_min >= y_max:
        raise ValueError("Cada límite mínimo debe ser menor que el máximo.")

    if (
        isinstance(resolucion, bool)
        or not isinstance(resolucion, int)
        or not 10 <= resolucion <= 200
    ):
        raise ValueError("La resolución debe ser un entero entre 10 y 200.")

    funcion = compilar_superficie(expresion)
    valores_x = np.linspace(x_min, x_max, resolucion)
    valores_y = np.linspace(y_min, y_max, resolucion)
    malla_x, malla_y = np.meshgrid(valores_x, valores_y)

    with np.errstate(all="ignore"):
        valores_z = funcion(malla_x, malla_y)

    try:
        malla_z = np.asarray(valores_z, dtype=float)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(
            "La expresión no produjo valores reales graficables."
        ) from error

    if malla_z.ndim == 0:
        malla_z = np.full(malla_x.shape, float(malla_z))
    else:
        try:
            malla_z = np.broadcast_to(malla_z, malla_x.shape)
        except ValueError as error:
            raise ValueError(
                "La expresión no produjo una superficie compatible."
            ) from error

    malla_z = np.where(np.isfinite(malla_z), malla_z, np.nan)

    if np.isnan(malla_z).all():
        raise ValueError(
            "La expresión no tiene valores reales finitos en este dominio."
        )

    figura = go.Figure(
        data=[
            go.Surface(
                x=malla_x,
                y=malla_y,
                z=malla_z,
                colorscale="Viridis",
                connectgaps=False,
                colorbar={"title": "z"}
            )
        ]
    )

    figura.update_layout(
        title=f"Superficie z = {expresion}",
        scene={
            "xaxis_title": "x",
            "yaxis_title": "y",
            "zaxis_title": "z",
            "aspectmode": "auto"
        },
        template="plotly_dark",
        paper_bgcolor="#0F172A",
        font={"color": "#F1F5F9"},
        height=600
    )

    return figura
