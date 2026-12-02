"""Puerta de calidad automatica (pandera) entre plata y oro.

Valida esquema, rangos, unicidad y reglas de negocio. Lo que no pasa NO se borra: va a
data/cuarentena/<tabla>_<fecha>.csv con la columna `motivo`. Lo que pasa sigue a la capa oro.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import pandera.pandas as pa
from pandera import Check, Column, DataFrameSchema

from pipeline.comun import CUARENTENA, LINAJE
from pipeline.equivalencias import GRUPOS

TIENDAS = ["Oggi", "Generra", "C&A"]
NO_VACIO = Check(lambda s: s.astype(str).str.strip() != "", element_wise=False, name="no_vacio")
LINAJE_COLS = {c: Column(str, NO_VACIO, nullable=False) for c in LINAJE}

CATALOGO = DataFrameSchema(
    {
        "fecha_captura": Column(object, Check(lambda d: d <= date.today(), element_wise=True, name="no_futura")),
        "tienda": Column(str, Check.isin(TIENDAS)),
        "producto_id": Column(str, NO_VACIO),
        "variante_id": Column(str, NO_VACIO),
        "nombre": Column(str, NO_VACIO),
        "categoria": Column(str, Check.isin(list(GRUPOS)), name="categoria"),
        "talla_tipo": Column(str, Check.isin(["letra", "cintura", "sin_dato"], name="talla_en_catalogo")),
        "precio_lista": Column(float, [Check.gt(0), Check.lt(20000)], nullable=False),
        "precio_actual": Column(float, Check.gt(0), nullable=False),
        "descuento_pct": Column(float, Check.in_range(0, 90), nullable=False),
        **LINAJE_COLS,
    },
    checks=[
        Check(lambda d: d["precio_actual"] <= d["precio_lista"] + 0.01, name="precio_actual<=precio_lista"),
        Check(lambda d: (d["tienda"] == "C&A") | (d["talla_tipo"] != "sin_dato"), name="talla_obligatoria_en_shopify"),
        Check(
            lambda d: (d["tienda"] == "C&A") | (d["color"].astype(str).str.strip() != ""),
            name="color_obligatorio_en_shopify",
        ),
    ],
    unique=["tienda", "fecha_captura", "variante_id"],
    report_duplicates="exclude_first",
    strict=False,
    coerce=False,
)

MERCADO = DataFrameSchema(
    {
        "mes": Column("datetime64[ns]", nullable=False),
        "actividad": Column(str, Check.isin(["4632", "463", "46"])),
        "region": Column(str, Check.isin(["Nacional", "Colima"])),
        "indice_ingresos": Column(float, [Check.gt(0), Check.lt(1000)], nullable=False),
        "estatus": Column(
            str, Check.isin(["Cifras definitivas", "Cifras revisadas", "Cifras preliminares", "Api bie"])
        ),
        **LINAJE_COLS,
    },
    unique=["mes", "actividad", "region"],
    report_duplicates="exclude_first",
    strict=False,
)

# Colima continental (se excluyen las Islas Revillagigedo, a mas de 700 km de la costa)
DENUE = DataFrameSchema(
    {
        "id": Column(str, NO_VACIO, unique=True, report_duplicates="exclude_first"),
        "codigo_act": Column(str, Check.str_startswith("4632")),
        "latitud": Column(float, Check.in_range(18.6, 19.6), nullable=False),
        "longitud": Column(float, Check.in_range(-104.8, -103.4), nullable=False),
        "municipio": Column(str, NO_VACIO),
        **LINAJE_COLS,
    },
    strict=False,
)


def aplicar(
    df: pd.DataFrame, esquema: DataFrameSchema, tabla: str, fecha: str | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Regresa (validos, cuarentena). Cuarentena lleva todas las columnas mas `motivo`."""
    df = df.reset_index(drop=True)
    try:
        esquema.validate(df, lazy=True)
        malos = pd.DataFrame(columns=["index", "motivo"])
    except pa.errors.SchemaErrors as err:
        fc = err.failure_cases.copy()
        # una regla de columna se reporta como "columna: regla"; una regla de varias columnas, solo por su nombre
        de_tabla = fc["check"].astype(str).isin([c.name for c in esquema.checks]) | ~fc["column"].isin(
            list(esquema.columns)
        )
        fc["motivo"] = (
            fc["check"].astype(str).where(de_tabla, fc["column"].astype(str) + ": " + fc["check"].astype(str))
        )
        fc = fc.drop_duplicates(["index", "motivo"])
        # fallas a nivel tabla (index NaN), p. ej. una columna que no existe: rechazan todo el lote
        if fc["index"].isna().any():
            motivo_tabla = "; ".join(sorted(fc.loc[fc["index"].isna(), "motivo"].unique()))
            fc = pd.concat(
                [fc.dropna(subset=["index"]), pd.DataFrame({"index": df.index, "motivo": motivo_tabla})],
                ignore_index=True,
            )
        malos = (
            fc.dropna(subset=["index"])
            .astype({"index": int})
            .groupby("index")["motivo"]
            .apply(lambda m: "; ".join(sorted(set(m))))
            .reset_index()
        )
    cuarentena = (
        df.loc[malos["index"]].assign(motivo=malos["motivo"].to_numpy())
        if len(malos)
        else df.iloc[0:0].assign(motivo="")
    )
    validos = df.drop(index=malos["index"]) if len(malos) else df
    if fecha is not None:
        CUARENTENA.mkdir(parents=True, exist_ok=True)
        cuarentena.to_csv(CUARENTENA / f"{tabla}_{fecha}.csv", index=False)
    return validos.reset_index(drop=True), cuarentena.reset_index(drop=True)
