"""Catalogo de tiendas en linea hechas con Shopify (API JSON publica /products.json).

Fuentes de Percha que usan este extractor:
  - Oggi (oggi.mx): marca mexicana de jeans; se filtran los productos de hombre por etiqueta.
  - Generra (generra.com.mx): coleccion "caballero".

Una fila por variante (producto x color x talla) con precio, precio anterior y disponibilidad.
robots.txt de ambas tiendas permite /products.json y /collections/*/products.json (revisado el 18 nov 2026).
"""

from __future__ import annotations

import unicodedata

from extractores.base import ExtractorEtico


def quitar_acentos(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


LIMITE = 250  # maximo que permite Shopify por pagina
MAX_PAGINAS = 40


def _opcion(producto: dict, variante: dict, nombres: tuple[str, ...]) -> str:
    """Devuelve el valor de la opcion (Color, Talla) sin importar su posicion."""
    for i, opcion in enumerate(producto.get("options", []), start=1):
        if quitar_acentos(opcion.get("name", "")).strip().lower() in nombres:
            return (variante.get(f"option{i}") or "").strip()
    return ""


def _etiquetas(producto: dict) -> list[str]:
    tags = producto.get("tags", [])
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",")]
    return [t for t in tags if t]


def filas_de_productos(tienda: str, productos: list[dict], es_hombre=None) -> list[dict]:
    """Convierte la respuesta de Shopify en filas planas (una por variante)."""
    filas = []
    for p in productos:
        tags = _etiquetas(p)
        if es_hombre is not None and not es_hombre(p, tags):
            continue
        for v in p.get("variants", []):
            filas.append(
                {
                    "tienda": tienda,
                    "producto_id": p.get("id"),
                    "handle": p.get("handle"),
                    "nombre": (p.get("title") or "").strip(),
                    "tipo": (p.get("product_type") or "").strip(),
                    "etiquetas": "|".join(tags),
                    "variante_id": v.get("id"),
                    "sku": (v.get("sku") or "").strip(),
                    "color": _opcion(p, v, ("color", "colour")),
                    "talla": _opcion(p, v, ("talla", "size", "tallas", "tamano")),
                    "precio": v.get("price"),
                    "precio_anterior": v.get("compare_at_price"),
                    "disponible": v.get("available"),
                    "publicado": p.get("published_at"),
                    "creado": p.get("created_at"),
                    "actualizado": v.get("updated_at") or p.get("updated_at"),
                }
            )
    return filas


def descargar(ex: ExtractorEtico, base: str, ruta: str) -> list[dict]:
    """Recorre todas las paginas de un listado products.json."""
    productos: list[dict] = []
    for pagina in range(1, MAX_PAGINAS + 1):
        r = ex.get(f"{base}{ruta}", params={"limit": LIMITE, "page": pagina})
        lote = r.json().get("products", [])
        if not lote:
            break
        productos.extend(lote)
        if len(lote) < LIMITE:
            break
    return productos


def _oggi_hombre(producto: dict, tags: list[str]) -> bool:
    t = {x.lower() for x in tags}
    return "hombre" in t or any(x.startswith("hombre-categoria") for x in t)


def capturar_oggi(ex: ExtractorEtico, ejecucion_id: str):
    base = "https://www.oggi.mx"
    productos = descargar(ex, base, "/products.json")
    return filas_de_productos("Oggi", productos, _oggi_hombre), f"{base}/products.json"


def capturar_generra(ex: ExtractorEtico, ejecucion_id: str):
    base = "https://www.generra.com.mx"
    ruta = "/collections/caballero/products.json"
    productos = descargar(ex, base, ruta)
    return filas_de_productos("Generra", productos), f"{base}{ruta}"
