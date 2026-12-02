"""Carga y validacion de un archivo de ventas (apartados 3 y 4 de Percha), con cuatro factores controlables.

  formato     csv | xlsx              (lo que exporta el punto de venta)
  motor       pandas | duckdb         (como se lee el archivo)
  validacion  pandera | reglas        (esquema declarativo o reglas propias escritas con pandas)
Regresa el tiempo en segundos y los indices de las filas que se mandarian a cuarentena.
"""

from __future__ import annotations

import time
from pathlib import Path

import duckdb
import pandas as pd
import pandera.pandas as pa
from pandera import Check, Column, DataFrameSchema

TALLAS_VALIDAS = ["S", "M", "L", "XL", "28", "30", "32", "34", "36", "38", "40"]

ESQUEMA = DataFrameSchema(
    {
        "id_ticket": Column(str),
        "fecha_hora": Column(
            object,
            Check(lambda s: pd.to_datetime(s, format="%Y-%m-%d %H:%M", errors="coerce").notna(), name="fecha_valida"),
        ),
        "talla": Column(str, Check.isin(TALLAS_VALIDAS)),
        "cantidad": Column(int, Check.gt(0)),
        "precio_unitario": Column(float, Check.gt(0)),
        "costo_unitario": Column(float, Check.gt(0)),
    },
    checks=[Check(lambda d: d["precio_unitario"] >= d["costo_unitario"], name="precio_no_bajo_costo")],
    strict=False,
)


def leer(ruta: Path, motor: str) -> pd.DataFrame:
    if motor == "duckdb":
        if ruta.suffix == ".csv":
            return (
                duckdb.sql(f"SELECT * FROM read_csv('{ruta}', all_varchar=true)")
                .df()
                .astype({"cantidad": int, "precio_unitario": float, "costo_unitario": float, "existencias": int})
            )
        con = duckdb.connect()
        con.sql("INSTALL excel; LOAD excel;")
        df = con.sql(f"SELECT * FROM read_xlsx('{ruta}', all_varchar=true)").df()
        con.close()
        return df.astype({"cantidad": int, "precio_unitario": float, "costo_unitario": float, "existencias": int})
    if ruta.suffix == ".csv":
        return pd.read_csv(ruta, dtype={"id_ticket": str, "sku": str, "talla": str})
    return pd.read_excel(ruta, dtype={"id_ticket": str, "sku": str, "talla": str})


def validar_pandera(df: pd.DataFrame) -> set[int]:
    malas: set[int] = set()
    try:
        ESQUEMA.validate(df, lazy=True)
    except pa.errors.SchemaErrors as err:
        malas |= set(err.failure_cases["index"].dropna().astype(int))
    malas |= set(df.index[df.duplicated(keep="first")])
    return malas


def validar_reglas(df: pd.DataFrame) -> set[int]:
    fecha = pd.to_datetime(df["fecha_hora"], format="%Y-%m-%d %H:%M", errors="coerce")
    mala = (
        fecha.isna()
        | ~df["talla"].astype(str).isin(TALLAS_VALIDAS)
        | (df["cantidad"] <= 0)
        | (df["precio_unitario"] <= 0)
        | (df["precio_unitario"] < df["costo_unitario"])
        | df.duplicated(keep="first")
    )
    return set(df.index[mala])


def cargar(ruta: Path, motor: str, validacion: str) -> tuple[float, set[int]]:
    t0 = time.perf_counter()
    df = leer(ruta, motor).reset_index(drop=True)
    malas = validar_pandera(df) if validacion == "pandera" else validar_reglas(df)
    return time.perf_counter() - t0, malas
