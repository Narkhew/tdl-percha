from pipeline.equivalencias import categoria_desde_texto, normalizar_color, normalizar_talla


def test_tallas_de_letra_se_normalizan():
    assert normalizar_talla("CH") == ("S", "letra")
    assert normalizar_talla("G") == ("L", "letra")
    assert normalizar_talla("EG") == ("XL", "letra")
    assert normalizar_talla("xl") == ("XL", "letra")


def test_tallas_de_cintura_y_desconocidas():
    assert normalizar_talla("32") == ("32", "cintura")
    assert normalizar_talla("99") == ("99", "desconocida")
    assert normalizar_talla("") == ("", "sin_dato")
    assert normalizar_talla(None) == ("", "sin_dato")


def test_colores_escritos_distinto_quedan_iguales():
    assert normalizar_color("NEGRO P1") == normalizar_color("negro") == ("Negro", "Negro")
    assert normalizar_color("Azul Obscuro") == normalizar_color("azul oscuro")
    assert normalizar_color("Marino")[0] == "Azul marino"
    assert normalizar_color("KAKHI")[1] == "Café y beige"


def test_categoria_por_texto():
    assert categoria_desde_texto("jeans") == "Jeans"
    assert categoria_desde_texto("", "Bermuda cargo") == "Shorts y bermudas"
    assert categoria_desde_texto("Suéter") == "Suéteres y sudaderas"
    assert categoria_desde_texto("") == ""
