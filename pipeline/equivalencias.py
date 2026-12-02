"""Tablas de equivalencias de Percha: tallas, colores y categorias.

Son la base de la integracion (cada tienda escribe distinto) y de la jerarquia conceptual
prenda -> tipo -> categoria -> grupo -> genero. Lo que no esta aqui no se adivina: se manda a cuarentena.
"""

from __future__ import annotations

import re
import unicodedata

# ---------------------------------------------------------------- tallas
TALLAS_LETRA = {
    "EXCH": "XS",
    "XCH": "XS",
    "XS": "XS",
    "CH": "S",
    "S": "S",
    "CHICA": "S",
    "M": "M",
    "MED": "M",
    "MEDIANA": "M",
    "G": "L",
    "L": "L",
    "GDE": "L",
    "GRANDE": "L",
    "EG": "XL",
    "XL": "XL",
    "EXTRA GRANDE": "XL",
    "EEG": "XXL",
    "XXL": "XXL",
    "2XL": "XXL",
    "UNITALLA": "UNI",
    "UNICA": "UNI",
}
ORDEN_TALLAS = ["XS", "S", "M", "L", "XL", "XXL", "UNI"]
CINTURA_MIN, CINTURA_MAX = 26, 46


def normalizar_talla(valor) -> tuple[str, str]:
    """Regresa (talla_normalizada, tipo) con tipo en {'letra', 'cintura', 'sin_dato', 'desconocida'}."""
    if valor is None or (isinstance(valor, float) and valor != valor):
        return "", "sin_dato"
    t = quitar_acentos(str(valor)).strip().upper()
    if t == "":
        return "", "sin_dato"
    if t in TALLAS_LETRA:
        return TALLAS_LETRA[t], "letra"
    if re.fullmatch(r"\d{2}(\.0)?", t) and CINTURA_MIN <= int(float(t)) <= CINTURA_MAX:
        return str(int(float(t))), "cintura"
    return t, "desconocida"


# ---------------------------------------------------------------- colores
def quitar_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


SINONIMOS_COLOR = {
    "obscuro": "oscuro",
    "kakhi": "caqui",
    "khaki": "caqui",
    "marron": "cafe",
    "marino": "azul marino",
    "azul azul marino": "azul marino",
    "purpura": "morado",
}
FAMILIAS = [
    ("negro", "Negro"),
    ("blanco", "Blanco"),
    ("hueso", "Blanco"),
    ("crudo", "Blanco"),
    ("crema", "Blanco"),
    ("natural", "Blanco"),
    ("gris", "Gris"),
    ("oxford", "Gris"),
    ("plateado", "Gris"),
    ("piedra", "Gris"),
    ("azul", "Azul"),
    ("celeste", "Azul"),
    ("aqua", "Azul"),
    ("indigo", "Azul"),
    ("verde", "Verde"),
    ("olivo", "Verde"),
    ("menta", "Verde"),
    ("cafe", "Café y beige"),
    ("chocolate", "Café y beige"),
    ("camel", "Café y beige"),
    ("caramelo", "Café y beige"),
    ("beige", "Café y beige"),
    ("arena", "Café y beige"),
    ("caqui", "Café y beige"),
    ("rojo", "Rojo y vino"),
    ("vino", "Rojo y vino"),
    ("ladrillo", "Rojo y vino"),
    ("coral", "Rojo y vino"),
    ("berenjena", "Rojo y vino"),
    ("rosa", "Rosa y morado"),
    ("lila", "Rosa y morado"),
    ("malva", "Rosa y morado"),
    ("morado", "Rosa y morado"),
    ("amarillo", "Amarillo y naranja"),
    ("naranja", "Amarillo y naranja"),
    ("mostaza", "Amarillo y naranja"),
    ("multicolor", "Multicolor"),
]


def normalizar_color(valor) -> tuple[str, str]:
    """Regresa (color, familia). 'NEGRO P1', 'negro' y 'Negro' quedan como ('Negro', 'Negro')."""
    if valor is None or (isinstance(valor, float) and valor != valor) or str(valor).strip() == "":
        return "", ""
    t = quitar_acentos(str(valor)).lower().strip()
    t = re.sub(r"\s+p\d+$", "", t)  # codigos de tono del proveedor: 'azul p3'
    t = re.sub(r"\s+", " ", t)
    for viejo, nuevo in SINONIMOS_COLOR.items():
        t = re.sub(rf"\b{viejo}\b", nuevo, t)
    t = t.replace("azul azul", "azul")
    familia = next((f for clave, f in FAMILIAS if clave in t), "Otro")
    return t.capitalize(), familia


# ---------------------------------------------------------------- categorias
# categoria de Percha -> grupo
GRUPOS = {
    "Playeras y polos": "Parte de arriba",
    "Camisas": "Parte de arriba",
    "Suéteres y sudaderas": "Parte de arriba",
    "Chamarras y chalecos": "Abrigo",
    "Jeans": "Parte de abajo",
    "Pantalones": "Parte de abajo",
    "Shorts y bermudas": "Parte de abajo",
    "Accesorios": "Accesorio",
}
REGLAS_CATEGORIA = [  # (patron sobre tipo/etiquetas/nombre, categoria) en orden de prioridad
    (r"jean", "Jeans"),
    (r"jogger|pants|pantal", "Pantalones"),
    (r"bermuda|short", "Shorts y bermudas"),
    (r"chamarra|chaleco|abrigo|chaqueta", "Chamarras y chalecos"),
    (r"sueter|su[eé]ter|sudadera", "Suéteres y sudaderas"),
    (r"camisa", "Camisas"),
    (r"playera|polo|t-shirt|camiseta", "Playeras y polos"),
    (r"gorra|cinturon|sombrero", "Accesorios"),
]
CATEGORIA_CYA = {
    "Playeras": "Playeras y polos",
    "Camisas": "Camisas",
    "Jeans": "Jeans",
    "Pantalones": "Pantalones",
    "Chamarras": "Chamarras y chalecos",
    "Shorts y bermudas": "Shorts y bermudas",
}


def categoria_desde_texto(*textos: str) -> str:
    """Asigna la categoria de Percha buscando en tipo, etiquetas y nombre (en ese orden)."""
    for texto in textos:
        t = quitar_acentos(str(texto or "")).lower()
        if not t:
            continue
        for patron, categoria in REGLAS_CATEGORIA:
            if re.search(patron, t):
                return categoria
    return ""
