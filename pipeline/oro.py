"""Capa oro: tablas listas para el laboratorio y el tablero, con su diccionario de datos.

Tablas:
  catalogo_diario      una fila por tienda, dia y variante (prenda x color x talla)
  catalogo_producto    una fila por tienda, dia, prenda y color (reduccion de catalogo_diario)
  ventas_mercado       indice mensual de ingresos del INEGI (rama 4632, 463 y 46 nacional; 46 Colima)
  tiendas_ropa_colima  establecimientos de ropa del DENUE con su AGEB urbana (E2, union espacial)
"""

from __future__ import annotations

import geopandas as gpd
import pandas as pd

from pipeline.comun import BRONCE, ORO, guardar

DICCIONARIO = {
    "catalogo_diario": [
        ("fecha_captura", "fecha", "Dia de la captura (hora de Ciudad de Mexico)"),
        ("tienda", "texto", "Oggi, Generra o C&A"),
        ("producto_id", "texto", "Identificador de la prenda en la tienda"),
        ("variante_id", "texto", "Identificador de la variante (color y talla); en C&A, producto + color"),
        ("sku", "texto", "SKU de la tienda"),
        ("nombre", "texto", "Nombre de la prenda tal como lo publica la tienda"),
        ("tipo_tienda", "texto", "Tipo o seccion de la tienda (antes de integrar)"),
        ("categoria", "texto", "Categoria de Percha (jerarquia: prenda -> tipo -> categoria -> grupo -> genero)"),
        ("grupo", "texto", "Parte de arriba, Parte de abajo, Abrigo o Accesorio"),
        ("genero", "texto", "Hombre (cliente: tienda de ropa de hombre)"),
        ("talla_original", "texto", "Talla como la escribe la tienda"),
        ("talla", "texto", "Talla normalizada (CH -> S, G -> L, EG -> XL; cintura 28 a 40)"),
        ("talla_tipo", "texto", "letra, cintura o sin_dato (C&A no publica tallas en la categoria)"),
        ("color_original", "texto", "Color como lo escribe la tienda"),
        ("color", "texto", "Color normalizado ('NEGRO P1' -> 'Negro')"),
        ("familia_color", "texto", "Familia de color (10 familias)"),
        ("precio_lista", "MXN", "Precio sin rebaja; si la tienda no publica precio anterior, igual al actual"),
        ("precio_actual", "MXN", "Precio de venta del dia"),
        ("precio_anterior_original", "MXN", "Precio anterior tal como lo publica la tienda (vacio = sin rebaja)"),
        ("descuento_pct", "%", "1 - precio_actual / precio_lista"),
        ("en_rebaja", "booleano", "descuento_pct > 0"),
        ("disponible", "booleano", "La variante se puede comprar en linea (vacio en C&A)"),
        ("fecha_alta", "fecha", "Alta de la prenda en la tienda (vacio en C&A)"),
        ("precio_minmax", "0 a 1", "Precio normalizado min-max dentro de su categoria"),
        ("precio_z", "z", "Precio estandarizado (z-score) dentro de su categoria"),
        ("rango_precio", "texto", "Tercil de precio por frecuencia dentro de la categoria"),
        ("rango_precio_ancho", "texto", "Tercil de precio por ancho igual (se compara con rango_precio)"),
        ("banda_descuento", "texto", "Sin rebaja, Hasta 30%, 31 a 50%, Mas de 50%"),
        ("atipico_precio_iqr / atipico_descuento_z / atipico_if", "booleano", "Marcas de atipico (se conservan)"),
        ("url", "texto", "Pagina de la prenda"),
        ("_fuente, _url, _capturado_utc, _ejecucion_id", "texto", "Linaje: de donde y cuando llego la fila"),
    ],
    "catalogo_producto": [
        ("n_tallas / n_tallas_disponibles", "entero", "Tallas publicadas y tallas que se pueden comprar"),
        ("pct_tallas_agotadas", "%", "1 - disponibles / publicadas (vacio en C&A)"),
        ("demas columnas", "", "Igual que catalogo_diario, agregadas por prenda y color"),
    ],
    "ventas_mercado": [
        ("mes", "fecha", "Primer dia del mes"),
        (
            "actividad",
            "texto",
            "SCIAN: 4632 ropa, bisuteria y accesorios de vestir; 463 textiles y calzado; 46 comercio al por menor",
        ),
        ("region", "texto", "Nacional o Colima"),
        ("indice_ingresos", "indice", "Ingresos por suministro de bienes y servicios, base 2018 = 100"),
        ("estatus", "texto", "Cifras definitivas, revisadas o preliminares (INEGI)"),
    ],
    "tiendas_ropa_colima": [
        ("id / nom_estab", "texto", "Identificador y nombre del establecimiento en el DENUE"),
        ("codigo_act / nombre_act", "texto", "Clase SCIAN 4632xx"),
        ("per_ocu", "texto", "Personal ocupado (rango)"),
        ("municipio / localidad / nomb_asent", "texto", "Ubicacion administrativa"),
        ("en_plaza / nom_CenCom", "booleano / texto", "Si esta en una plaza o mercado y cual"),
        ("latitud / longitud", "grados", "Coordenadas WGS84"),
        ("cvegeo_ageb", "texto", "AGEB urbana donde cae el punto (union espacial con el Marco Geoestadistico)"),
        ("tiendas_en_ageb", "entero", "Tiendas de ropa en la misma AGEB (competencia cercana)"),
    ],
}


def union_espacial(denue: pd.DataFrame) -> pd.DataFrame:
    """Asigna a cada tienda de ropa del DENUE su AGEB urbana (poligonos del Marco Geoestadistico)."""
    ruta = BRONCE / "inegi_marco_geo" / "06a.shp"
    if denue.empty or not ruta.exists():
        return denue
    agebs = gpd.read_file(ruta).to_crs(4326)[["CVEGEO", "geometry"]]
    puntos = gpd.GeoDataFrame(denue, geometry=gpd.points_from_xy(denue["longitud"], denue["latitud"]), crs=4326)
    unidos = gpd.sjoin(puntos, agebs, how="left", predicate="within").drop(columns=["index_right"])
    unidos = unidos.rename(columns={"CVEGEO": "cvegeo_ageb"})
    unidos["tiendas_en_ageb"] = unidos.groupby("cvegeo_ageb")["id"].transform("count")
    return pd.DataFrame(unidos.drop(columns="geometry"))


def escribir(catalogo: pd.DataFrame, producto: pd.DataFrame, mercado: pd.DataFrame, denue: pd.DataFrame) -> dict:
    tablas = {
        "catalogo_diario": catalogo.drop(
            columns=[c for c in catalogo.columns if c.startswith("_texto") or c == "_tipo_vacio"]
        ),
        "catalogo_producto": producto,
        "ventas_mercado": mercado,
        "tiendas_ropa_colima": union_espacial(denue),
    }
    for nombre, df in tablas.items():
        guardar(df, ORO / f"{nombre}.parquet")
    escribir_diccionario(tablas)
    return tablas


def escribir_diccionario(tablas: dict) -> None:
    lineas = [
        "# Diccionario de datos · capa oro de Percha",
        "",
        "Generado por `python -m pipeline.correr`. Formato: Parquet en `data/oro/`.",
        "",
    ]
    for nombre, campos in DICCIONARIO.items():
        df = tablas.get(nombre)
        filas = len(df) if df is not None else 0
        lineas += [f"## {nombre} ({filas:,} filas)", "", "| Campo | Tipo | Descripcion |", "|---|---|---|"]
        lineas += [f"| {c} | {t} | {d} |" for c, t, d in campos]
        lineas.append("")
    (ORO / "diccionario.md").write_text("\n".join(lineas), encoding="utf-8")
