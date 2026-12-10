import pytest

from matematicas.sistemas_numericos import convertir_base


def test_convertir_valor_hexadecimal_negativo_a_decimal():

    resultado = convertir_base("-A.F", 16, 10, precision=4)

    assert resultado["resultado"] == "-10.9375"
    assert resultado["exacto"]
    assert not resultado["redondeo_aplicado"]


def test_convertir_fraccion_decimal_a_binario_con_redondeo():

    resultado = convertir_base("0.1", 10, 2, precision=3)

    assert resultado["resultado"] == "0.001"
    assert resultado["redondeo_aplicado"]
    assert "half-up" in resultado["redondeo"]


def test_redondeo_en_empate_se_aleja_de_cero():

    positivo = convertir_base("0.125", 10, 2, precision=2)
    negativo = convertir_base("-0.125", 10, 2, precision=2)

    assert positivo["resultado"] == "0.01"
    assert negativo["resultado"] == "-0.01"
    assert positivo["redondeo_aplicado"]
    assert negativo["redondeo_aplicado"]


def test_redondeo_decimal_produce_acarreo_a_parte_entera():

    resultado = convertir_base("1.999", 10, 10, precision=2)

    assert resultado["resultado"] == "2"
    assert resultado["redondeo_aplicado"]


def test_permite_configurar_truncamiento_hacia_cero():

    resultado = convertir_base(
        "0.75",
        10,
        2,
        precision=1,
        modo_redondeo="truncate"
    )

    assert resultado["resultado"] == "0.1"
    assert resultado["modo_redondeo"] == "truncate"
    assert resultado["redondeo_aplicado"]


def test_conserva_ceros_iniciales_de_la_parte_fraccionaria():

    resultado = convertir_base("0.0625", 10, 2, precision=4)

    assert resultado["resultado"] == "0.0001"
    assert resultado["exacto"]


def test_conversion_de_base_36_y_signo_positivo():

    resultado = convertir_base("+Z", 36, 10)

    assert resultado["resultado"] == "35"
    assert resultado["base_origen"] == 36
    assert resultado["base_destino"] == 10


@pytest.mark.parametrize(
    "valor, base",
    [
        ("2", 2),
        ("G", 16),
        ("1.2", 2),
        ("1..0", 10),
        (".", 10),
        ("", 10)
    ]
)
def test_rechaza_digitos_y_formatos_invalidos(valor, base):

    with pytest.raises(ValueError):
        convertir_base(valor, base, 10)


@pytest.mark.parametrize(
    "base",
    [1, 37, 2.5, True]
)
def test_rechaza_bases_fuera_de_rango_o_no_enteras(base):

    with pytest.raises(ValueError):
        convertir_base("1", base, 10)


@pytest.mark.parametrize(
    "precision",
    [-1, 101, 2.5, True]
)
def test_rechaza_precision_invalida(precision):

    with pytest.raises(ValueError):
        convertir_base("1.1", 2, 10, precision=precision)


def test_rechaza_valores_demasiado_extensos():

    with pytest.raises(ValueError, match="256 caracteres"):
        convertir_base("1" * 257, 10, 2)


def test_rechaza_modo_de_redondeo_desconocido():

    with pytest.raises(ValueError, match="modo de redondeo"):
        convertir_base("0.1", 10, 2, modo_redondeo="up")
