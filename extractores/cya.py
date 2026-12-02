"""Catalogo de ropa de hombre de C&A Mexico (cyamoda.com) por scraping de paginas de categoria.

robots.txt de C&A (revisado el 18 nov 2026) prohibe /on/demandware.store/, /search/, /update/ y
/*Search-UpdateGrid*. Por eso solo se leen las paginas de categoria (/hombre/<categoria>/) con los
parametros start y sz; la paginacion por /update/ que usa el sitio no se toca.
Una fila por producto: identificador, nombre, colores, precio de lista y precio de venta.
Las tallas solo estan en la pagina de cada prenda y no se capturan a diario.
"""

from __future__ import annotations

from bs4 import BeautifulSoup

from extractores.base import ExtractorEtico

BASE = "https://www.cyamoda.com"
CATEGORIAS = {
    "Playeras": "/hombre/playeras/",
    "Pantalones": "/hombre/pantalones/",
    "Camisas": "/hombre/ropa/camisas/",
    "Jeans": "/hombre/ropa/jeans/",
    "Chamarras": "/hombre/ropa/abrigos-y-chamarras/",
    "Shorts y bermudas": "/hombre/ropa/shorts-y-bermudas/",
}
TAMANO_PAGINA = 200
MAX_PAGINAS = 10


def _precio(nodo) -> str:
    valor = nodo.select_one(".value[content]") if nodo else None
    return valor.get("content", "") if valor else ""


def parsear_categoria(html: str, categoria: str) -> list[dict]:
    """Extrae las tarjetas de producto de una pagina de categoria."""
    s = BeautifulSoup(html, "lxml")
    filas = []
    for tile in s.select("div.product[data-pid]"):
        enlace = tile.select_one(".pdp-link a")
        precios = tile.select_one(".tile-body__prices")
        lista = _precio(precios.select_one(".strike-through")) if precios else ""
        venta = _precio(precios.select_one(".sales")) if precios else ""
        descuento = tile.select_one(".tile-body__prices__discount")
        colores = [c.get("data-color", "").strip() for c in tile.select(".color-swatches [data-color]")]
        filas.append(
            {
                "tienda": "C&A",
                "producto_id": tile.get("data-pid"),
                "nombre": enlace.get_text(strip=True) if enlace else "",
                "url_producto": BASE + enlace.get("href", "") if enlace else "",
                "categoria_tienda": categoria,
                "colores": "|".join(c for c in colores if c),
                "precio_lista": lista or venta,
                "precio_venta": venta,
                "etiqueta_descuento": descuento.get_text(strip=True) if descuento else "",
            }
        )
    return filas


def capturar(ex: ExtractorEtico, ejecucion_id: str):
    filas: list[dict] = []
    for categoria, ruta in CATEGORIAS.items():
        vistos: set[str] = set()
        for pagina in range(MAX_PAGINAS):
            html = ex.get(BASE + ruta, params={"start": pagina * TAMANO_PAGINA, "sz": TAMANO_PAGINA}).text
            nuevas = [f for f in parsear_categoria(html, categoria) if f["producto_id"] not in vistos]
            vistos.update(f["producto_id"] for f in nuevas)
            filas.extend(nuevas)
            if len(nuevas) < TAMANO_PAGINA:
                break
    return filas, BASE + "/hombre/"
