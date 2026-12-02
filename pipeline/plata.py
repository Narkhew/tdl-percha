"""Capa plata: limpieza, integracion y preparacion de los datos de bronce (E1, Ingenieria de Datos).

Cada paso deja su propio reporte en calidad/reportes/ para que la decision quede documentada:
  1. integracion de fuentes (esquema comun, conflictos de nombres, unidades, fechas y duplicados)
  2. valores faltantes (mecanismo y tratamiento por columna y tienda)
  3. atipicos y ruido (IQR, z robusto e Isolation Forest, con la decision por tipo)
  4. normalizacion (min-max y z-score) y discretizacion (rangos de precio y bandas de descuento)
  5. jerarquia conceptual prenda -> tipo -> categoria -> grupo -> genero
  6. reduccion (de variante a producto-color) con el porcentaje logrado y lo que se pierde
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from pipeline.comun import LINAJE, PLATA, REPORTES, a_numero, guardar, leer_bronce
from pipeline.equivalencias import (
    CATEGORIA_CYA,
    GRUPOS,
    categoria_desde_texto,
    normalizar_color,
    normalizar_talla,
)

TIENDAS_SHOPIFY = {"oggi": "Oggi", "generra": "Generra"}
COLUMNAS_CATALOGO = [
    "fecha_captura",
    "tienda",
    "producto_id",
    "variante_id",
    "sku",
    "nombre",
    "tipo_tienda",
    "categoria",
    "grupo",
    "genero",
    "talla_original",
    "talla",
    "talla_tipo",
    "color_original",
    "color",
    "familia_color",
    "precio_lista",
    "precio_actual",
    "precio_anterior_original",
    "disponible",
    "fecha_alta",
    "url",
]


# ------------------------------------------------------------------ 1. integracion
def _categoria_oggi(etiquetas: str) -> str:
    tags = [t for t in str(etiquetas).split("|") if t.startswith("hombre-categoria-")]
    return tags[0].replace("hombre-categoria-", "") if tags else ""


def unificar_shopify(fuente: str) -> pd.DataFrame:
    b = leer_bronce(fuente)
    if b.empty:
        return b
    tienda = TIENDAS_SHOPIFY[fuente]
    out = pd.DataFrame(
        {
            "fecha_captura": pd.to_datetime(b["_capturado_utc"], utc=True).dt.tz_convert("America/Mexico_City").dt.date,
            "tienda": tienda,
            "producto_id": b["producto_id"],
            "variante_id": b["variante_id"],
            "sku": b["sku"],
            "nombre": b["nombre"].str.strip(),
            "tipo_tienda": b["tipo"].where(b["tipo"] != "", b["etiquetas"].map(_categoria_oggi)),
            "talla_original": b["talla"],
            "color_original": b["color"],
            "precio_actual": a_numero(b["precio"]),
            "precio_anterior_original": a_numero(b["precio_anterior"]),
            "disponible": b["disponible"].str.lower().map({"true": True, "false": False}),
            "fecha_alta": pd.to_datetime(b["creado"], utc=True, errors="coerce").dt.date,
            "url": "https://" + b["_url"].str.extract(r"https?://([^/]+)")[0] + "/products/" + b["handle"],
            "_texto_categoria": b["tipo"] + " " + b["etiquetas"].map(_categoria_oggi),
            "_tipo_vacio": b["tipo"].str.strip() == "",
        }
    )
    for c in LINAJE + ["_archivo_bronce"]:
        out[c] = b[c]
    return out


def unificar_cya() -> pd.DataFrame:
    b = leer_bronce("cya")
    if b.empty:
        return b
    b = b.assign(color_original=b["colores"].str.split("|")).explode("color_original")
    out = pd.DataFrame(
        {
            "fecha_captura": pd.to_datetime(b["_capturado_utc"], utc=True).dt.tz_convert("America/Mexico_City").dt.date,
            "tienda": "C&A",
            "producto_id": b["producto_id"],
            "variante_id": b["producto_id"] + "-" + b["color_original"].fillna(""),
            "sku": b["producto_id"],
            "nombre": b["nombre"].str.strip(),
            "tipo_tienda": b["categoria_tienda"],
            "talla_original": "",
            "color_original": b["color_original"].fillna(""),
            "precio_actual": a_numero(b["precio_venta"]),
            "precio_anterior_original": a_numero(b["precio_lista"]),
            "disponible": pd.NA,
            "fecha_alta": pd.NaT,
            "url": b["url_producto"],
            "_texto_categoria": b["categoria_tienda"].map(CATEGORIA_CYA).fillna(""),
            "_tipo_vacio": False,
        }
    )
    for c in LINAJE + ["_archivo_bronce"]:
        out[c] = b[c]
    return out.reset_index(drop=True)


def integrar() -> tuple[pd.DataFrame, list[dict]]:
    """Une las tres tiendas en un esquema comun y resuelve conflictos y duplicados."""
    partes = [unificar_shopify("oggi"), unificar_shopify("generra"), unificar_cya()]
    df = pd.concat([p for p in partes if not p.empty], ignore_index=True)
    reporte = [{"paso": "filas de bronce unidas", "valor": len(df)}]

    # conflictos de valores: tallas, colores y categorias escritos distinto en cada tienda
    tallas = df["talla_original"].map(normalizar_talla)
    df["talla"], df["talla_tipo"] = tallas.str[0], tallas.str[1]
    colores = df["color_original"].map(normalizar_color)
    df["color"], df["familia_color"] = colores.str[0], colores.str[1]
    df["categoria"] = [categoria_desde_texto(t, n) for t, n in zip(df["_texto_categoria"], df["nombre"], strict=True)]
    # conflicto de categoria: la tienda lista la prenda en una seccion de otro grupo
    # (p. ej. un abrigo dentro de "Shorts y bermudas"). Gana el nombre de la prenda.
    por_nombre = df["nombre"].map(categoria_desde_texto)
    choque = (por_nombre != "") & (por_nombre.map(GRUPOS) != df["categoria"].map(GRUPOS))
    df.loc[choque, "categoria"] = por_nombre[choque]
    df["grupo"] = df["categoria"].map(GRUPOS).fillna("")
    df["genero"] = "Hombre"
    reporte.append({"paso": "conflictos de categoria resueltos por el nombre de la prenda", "valor": int(choque.sum())})
    # accesorios de talla unica (gorras ajustables): la tienda no publica talla porque no tiene
    unitalla = (df["categoria"] == "Accesorios") & (df["talla_tipo"] == "sin_dato") & (df["tienda"] != "C&A")
    df.loc[unitalla, ["talla", "talla_tipo"]] = ["UNI", "letra"]
    reporte.append({"paso": "accesorios sin talla marcados como talla unica (UNI)", "valor": int(unitalla.sum())})
    reporte += [
        {
            "paso": "variantes de talla distintas antes / despues",
            "valor": f"{df.talla_original.nunique()} / {df.talla.nunique()}",
        },
        {
            "paso": "nombres de color distintos antes / despues",
            "valor": f"{df.color_original.nunique()} / {df.color.nunique()}",
        },
        {"paso": "familias de color", "valor": df.familia_color.replace("", np.nan).nunique()},
    ]

    # entity resolution: la misma variante capturada dos veces el mismo dia (dos corridas) o una
    # prenda de C&A que aparece en dos categorias se queda una sola vez (la captura mas reciente)
    llave = ["tienda", "fecha_captura", "variante_id"]
    antes = len(df)
    df = df.sort_values("_capturado_utc").drop_duplicates(llave, keep="last")
    reporte.append({"paso": "duplicados eliminados (misma tienda, dia y variante)", "valor": antes - len(df)})
    return df.reset_index(drop=True), reporte


# ------------------------------------------------------------------ 2. faltantes
def tratar_faltantes(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Diagnostica el mecanismo de cada faltante y aplica el tratamiento justificado."""
    filas = []

    def registrar(columna, tienda, n, mecanismo, tratamiento):
        total = (df["tienda"] == tienda).sum() if tienda != "Todas" else len(df)
        filas.append(
            {
                "columna": columna,
                "tienda": tienda,
                "faltantes": int(n),
                "pct": round(100 * n / max(total, 1), 1),
                "mecanismo": mecanismo,
                "tratamiento": tratamiento,
            }
        )

    # precio anterior: Shopify lo deja vacio (o en 0.00) cuando la prenda NO esta en rebaja.
    # Falta por el propio valor que falta (MNAR, por diseno): se imputa con el precio actual.
    sin_ant = df["precio_anterior_original"].isna() | (df["precio_anterior_original"] <= 0)
    for tienda in df["tienda"].unique():
        registrar(
            "precio_anterior",
            tienda,
            (sin_ant & (df.tienda == tienda)).sum(),
            "MNAR (por diseno: vacio = sin rebaja)",
            "imputar con el precio actual",
        )
    ant = df["precio_anterior_original"].where(~sin_ant)
    df["precio_lista"] = np.fmax(ant.fillna(df["precio_actual"]), df["precio_actual"])

    # talla, disponibilidad y fecha de alta de C&A: la pagina de categoria no los publica.
    # Depende de la fuente, que si se observa (MAR): no se imputan; los analisis de tallas usan Oggi y Generra.
    cya = df["tienda"] == "C&A"
    registrar("talla", "C&A", cya.sum(), "MAR (depende de la fuente)", "no se imputa; talla_tipo = sin_dato")
    registrar("disponible", "C&A", cya.sum(), "MAR (depende de la fuente)", "no se imputa")
    registrar("fecha_alta", "C&A", cya.sum(), "MAR (depende de la fuente)", "no se imputa")

    # tipo de prenda vacio en Oggi: se deduce de la etiqueta hombre-categoria-* (imputacion por regla)
    for tienda in ["Oggi", "Generra"]:
        sin_tipo = (df["tienda"] == tienda) & df["_tipo_vacio"].astype(bool)
        registrar(
            "tipo_tienda",
            tienda,
            sin_tipo.sum(),
            "MAR (la tienda no llena product_type)",
            "se deduce de la etiqueta hombre-categoria-*; si no hay, del nombre",
        )

    # color vacio en tiendas que si lo publican: pocos casos sin patron (MCAR) -> 'Sin color'
    sin_color = (~cya) & (df["color"] == "")
    for tienda in ["Oggi", "Generra"]:
        registrar(
            "color", tienda, (sin_color & (df.tienda == tienda)).sum(), "MCAR (casos aislados)", "se marca 'Sin color'"
        )
    df.loc[sin_color, ["color", "familia_color"]] = ["Sin color", "Otro"]
    return df, pd.DataFrame(filas)


# ------------------------------------------------------------------ 3. atipicos
def tratar_atipicos(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df["descuento_pct"] = ((1 - df["precio_actual"] / df["precio_lista"]) * 100).round(1)
    df["en_rebaja"] = df["descuento_pct"] > 0

    # IQR del precio por tienda y categoria
    def fuera_iqr(s: pd.Series) -> pd.Series:
        q1, q3 = s.quantile([0.25, 0.75])
        rango = q3 - q1
        return (s < q1 - 1.5 * rango) | (s > q3 + 1.5 * rango)

    df["atipico_precio_iqr"] = df.groupby(["tienda", "categoria"])["precio_actual"].transform(fuera_iqr).fillna(False)

    # z robusto (mediana y MAD) del descuento entre las prendas en rebaja
    reb = df["en_rebaja"]
    med = df.loc[reb, "descuento_pct"].median()
    mad = (df.loc[reb, "descuento_pct"] - med).abs().median()
    z = 0.6745 * (df["descuento_pct"] - med) / mad if mad and mad > 0 else pd.Series(0.0, index=df.index)
    df["atipico_descuento_z"] = reb & (z.abs() > 3.5)

    # Isolation Forest sobre precio de lista y descuento (1% mas aislado)
    X = df[["precio_lista", "descuento_pct"]].fillna(0).to_numpy()
    df["atipico_if"] = IsolationForest(contamination=0.01, random_state=42).fit_predict(X) == -1

    # errores (no atipicos): precio imposible -> los manda la puerta de calidad a cuarentena
    errores = (df["precio_actual"] <= 0) | (df["precio_lista"] >= 20000) | df["precio_actual"].isna()
    reporte = pd.DataFrame(
        [
            {
                "tipo": "precio fuera del rango IQR de su tienda y categoria",
                "registros": int(df.atipico_precio_iqr.sum()),
                "decision": (
                    "marcar y conservar: al revisarlos son prendas caras reales "
                    "(p. ej. pantalones cargo de Oggi a $1,149-1,179), no errores"
                ),
            },
            {
                "tipo": "descuento con z robusto > 3.5",
                "registros": int(df.atipico_descuento_z.sum()),
                "decision": "marcar y conservar: rebaja real publicada por la tienda; se revisa en el tablero",
            },
            {
                "tipo": "Isolation Forest (precio de lista y descuento)",
                "registros": int(df.atipico_if.sum()),
                "decision": "marcar; se usa para explicar los extremos en E3",
            },
            {
                "tipo": "precio en cero, negativo, vacio o >= $20,000 (error)",
                "registros": int(errores.sum()),
                "decision": "corregir no es posible: la puerta de calidad lo manda a cuarentena con su motivo",
            },
            {
                "tipo": "duplicados (ruido de captura)",
                "registros": 0,
                "decision": "eliminar: ver reporte de integracion (entity resolution)",
            },
        ]
    )
    return df, reporte


# ------------------------------------------------------------------ 4. normalizacion y discretizacion
def normalizar_y_discretizar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    g = df.groupby("categoria")["precio_actual"]
    mn, mx, media, de = g.transform("min"), g.transform("max"), g.transform("mean"), g.transform("std")
    df["precio_minmax"] = ((df["precio_actual"] - mn) / (mx - mn)).where(mx > mn, 0.0).round(4)
    df["precio_z"] = ((df["precio_actual"] - media) / de).where(de > 0, 0.0).round(4)

    def tercil(s: pd.Series) -> pd.Series:
        if s.nunique() < 3:
            return pd.Series("Medio", index=s.index)
        return pd.qcut(s.rank(method="first"), 3, labels=["Económico", "Medio", "Alto"]).astype(str)

    df["rango_precio"] = g.transform(tercil)
    df["rango_precio_ancho"] = g.transform(
        lambda s: pd.cut(s, 3, labels=["Económico", "Medio", "Alto"]).astype(str) if s.nunique() >= 3 else "Medio"
    )
    df["banda_descuento"] = pd.cut(
        df["descuento_pct"], [-0.1, 0, 30, 50, 100], labels=["Sin rebaja", "Hasta 30%", "31 a 50%", "Más de 50%"]
    ).astype(str)

    comparativo = []
    for cat, s in df.groupby("categoria"):
        p = s["precio_actual"]
        comparativo.append(
            {
                "categoria": cat,
                "n": len(p),
                "min": p.min(),
                "max": p.max(),
                "media": round(p.mean(), 2),
                "desv": round(p.std(), 2),
                "pct_minmax_bajo_0.25": round(100 * (s["precio_minmax"] < 0.25).mean(), 1),
                "pct_z_entre_-1_y_1": round(100 * (s["precio_z"].abs() <= 1).mean(), 1),
                "terciles_por_frecuencia": s["rango_precio"].value_counts().to_dict(),
                "terciles_por_ancho": s["rango_precio_ancho"].value_counts().to_dict(),
            }
        )
    return df, pd.DataFrame(comparativo)


# ------------------------------------------------------------------ 6. reduccion
def reducir(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """De una fila por talla a una por producto y color (lo que usa el analisis de surtido)."""
    llave = ["fecha_captura", "tienda", "producto_id", "color"]
    prod = (
        df.groupby(llave, dropna=False)
        .agg(
            nombre=("nombre", "first"),
            categoria=("categoria", "first"),
            grupo=("grupo", "first"),
            familia_color=("familia_color", "first"),
            n_tallas=("talla", lambda s: (s != "").sum()),
            n_tallas_disponibles=("disponible", lambda s: int(s.fillna(False).astype(bool).sum())),
            precio_lista=("precio_lista", "max"),
            precio_actual=("precio_actual", "min"),
            descuento_pct=("descuento_pct", "max"),
            rango_precio=("rango_precio", "first"),
            fecha_alta=("fecha_alta", "first"),
        )
        .reset_index()
    )
    prod["pct_tallas_agotadas"] = np.where(
        prod["n_tallas"] > 0, (100 * (1 - prod["n_tallas_disponibles"] / prod["n_tallas"])).round(1), np.nan
    )
    info = {
        "filas_antes": len(df),
        "filas_despues": len(prod),
        "reduccion_pct": round(100 * (1 - len(prod) / max(len(df), 1)), 1),
        "que_se_pierde": (
            "la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas)"
        ),
    }
    return prod, info


# ------------------------------------------------------------------ mercado y DENUE
def mercado() -> pd.DataFrame:
    nac = leer_bronce("emec_nacional", solo_ultimo=True)
    col = leer_bronce("emec_colima", solo_ultimo=True)
    partes = []
    if not nac.empty:
        partes.append(
            pd.DataFrame(
                {
                    "actividad": nac["CODIGO_ACTIVIDAD"],
                    "anio": nac["ANIO"],
                    "mes_num": nac["MES"],
                    "indice_ingresos": a_numero(nac["M000A"]),
                    "estatus": nac["ESTATUS"],
                    "region": "Nacional",
                    **{c: nac[c] for c in LINAJE},
                }
            )
        )
    if not col.empty:
        partes.append(
            pd.DataFrame(
                {
                    "actividad": col["CODIGO_ACTIVIDAD"],
                    "anio": col["ANIO"],
                    "mes_num": col["MES"],
                    "indice_ingresos": a_numero(col["M000W"]),
                    "estatus": col["ESTATUS"],
                    "region": "Colima",
                    **{c: col[c] for c in LINAJE},
                }
            )
        )
    m = pd.concat(partes, ignore_index=True)
    m["mes"] = pd.to_datetime(
        m["anio"].str.strip() + "-" + m["mes_num"].str.strip().str.zfill(2) + "-01", errors="coerce"
    )
    m["estatus"] = m["estatus"].str.strip().str.capitalize()
    m = m.drop(columns=["anio", "mes_num"]).sort_values(["region", "actividad", "mes"])
    # si la API agrego un mes que ya estaba en datos abiertos, gana datos abiertos (cifra oficial publicada)
    m = m.drop_duplicates(["mes", "actividad", "region"], keep="first")
    return m.reset_index(drop=True)


def denue() -> pd.DataFrame:
    d = leer_bronce("denue", solo_ultimo=True)
    if d.empty:
        return d
    out = d[
        [
            "id",
            "nom_estab",
            "codigo_act",
            "nombre_act",
            "per_ocu",
            "tipo_asent",
            "nomb_asent",
            "tipoCenCom",
            "nom_CenCom",
            "cod_postal",
            "cve_mun",
            "municipio",
            "cve_loc",
            "localidad",
            "ageb",
            "fecha_alta",
        ]
    ].copy()
    out["latitud"] = a_numero(d["latitud"])
    out["longitud"] = a_numero(d["longitud"])
    out["en_plaza"] = out["nom_CenCom"].str.strip() != ""
    for c in LINAJE:
        out[c] = d[c]
    return out


# ------------------------------------------------------------------ orquestacion
def construir() -> dict:
    REPORTES.mkdir(parents=True, exist_ok=True)
    cat, rep_integracion = integrar()
    antes = cat.copy()
    cat, rep_faltantes = tratar_faltantes(cat)
    cat, rep_atipicos = tratar_atipicos(cat)
    cat, rep_normalizacion = normalizar_y_discretizar(cat)
    prod, info_reduccion = reducir(cat)
    merc, den = mercado(), denue()

    guardar(cat, PLATA / "catalogo.parquet")
    guardar(prod, PLATA / "catalogo_producto.parquet")
    guardar(merc, PLATA / "ventas_mercado.parquet")
    if not den.empty:
        guardar(den, PLATA / "tiendas_ropa_colima.parquet")

    pd.DataFrame(rep_integracion).to_csv(REPORTES / "integracion.csv", index=False)
    rep_faltantes.to_csv(REPORTES / "faltantes.csv", index=False)
    rep_atipicos.to_csv(REPORTES / "atipicos.csv", index=False)
    rep_normalizacion.to_csv(REPORTES / "normalizacion_discretizacion.csv", index=False)
    pd.DataFrame([info_reduccion]).to_csv(REPORTES / "reduccion.csv", index=False)
    return {
        "antes": antes,
        "catalogo": cat,
        "producto": prod,
        "mercado": merc,
        "denue": den,
        "integracion": rep_integracion,
        "reduccion": info_reduccion,
    }
