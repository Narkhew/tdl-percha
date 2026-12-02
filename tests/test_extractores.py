from extractores.cya import parsear_categoria
from extractores.shopify import filas_de_productos

HTML_CYA = """
<div class="product" data-pid="999"><div class="tile-body">
  <div class="pdp-link"><a class="link" href="/playera-negra/999.html">Playera Negra</a></div>
  <div class="color-swatches"><span data-color="NEGRO"></span><span data-color="BLANCO"></span></div>
  <div class="tile-body__prices"><div class="price">
    <del><span class="strike-through list"><span class="value" content="299.00">$299.00</span></span></del>
    <span class="sales"><span class="value" content="209.30">$209.30</span></span></div>
    <div class="tile-body__prices__discount">-30%</div></div>
</div></div>
<div class="product" data-pid="1000"><div class="tile-body">
  <div class="pdp-link"><a class="link" href="/camisa/1000.html">Camisa</a></div>
  <div class="tile-body__prices"><span class="sales"><span class="value" content="399.00">$399.00</span></span></div>
</div></div>
"""


def test_cya_lee_precio_de_lista_venta_y_colores():
    filas = parsear_categoria(HTML_CYA, "Playeras")
    assert filas[0]["precio_lista"] == "299.00" and filas[0]["precio_venta"] == "209.30"
    assert filas[0]["colores"] == "NEGRO|BLANCO" and filas[0]["etiqueta_descuento"] == "-30%"


def test_cya_sin_rebaja_usa_el_precio_de_venta_como_lista():
    filas = parsear_categoria(HTML_CYA, "Camisas")
    assert filas[1]["precio_lista"] == filas[1]["precio_venta"] == "399.00"


def test_shopify_reconoce_talla_aunque_se_llame_tamano():
    producto = {
        "id": 1,
        "title": "Camisa",
        "product_type": "Camisa",
        "tags": [],
        "options": [{"name": "COLOR"}, {"name": "TAMAÑO"}],
        "variants": [
            {
                "id": 11,
                "sku": "A",
                "option1": "Azul",
                "option2": "M",
                "price": "499.00",
                "compare_at_price": "0.00",
                "available": True,
            }
        ],
    }
    fila = filas_de_productos("Generra", [producto])[0]
    assert fila["talla"] == "M" and fila["color"] == "Azul"


def test_shopify_filtra_solo_hombre_si_se_pide():
    productos = [
        {"id": 1, "title": "x", "tags": ["mujer"], "options": [], "variants": [{"id": 1}]},
        {"id": 2, "title": "y", "tags": ["hombre"], "options": [], "variants": [{"id": 2}]},
    ]
    filas = filas_de_productos("Oggi", productos, lambda p, t: "hombre" in t)
    assert [f["producto_id"] for f in filas] == [2]
