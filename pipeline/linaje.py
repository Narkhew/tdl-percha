"""Rastrea un registro de la capa oro hasta su origen (E2, linaje de datos).

Uso:
    python -m pipeline.linaje catalogo_diario <variante_id>
    python -m pipeline.linaje tiendas_ropa_colima <id_denue>
    python -m pipeline.linaje ventas_mercado 2024-12 4632 Nacional
Muestra: fila de oro -> URL y hora de captura -> ejecucion en la bitacora -> archivo de bronce.
"""

from __future__ import annotations

import sys

import pandas as pd

from pipeline.comun import ORO, RAIZ


def rastrear(tabla: str, *llave: str) -> dict:
    df = pd.read_parquet(ORO / f"{tabla}.parquet")
    if tabla == "catalogo_diario":
        fila = df[df["variante_id"].astype(str) == llave[0]]
    elif tabla == "tiendas_ropa_colima":
        fila = df[df["id"].astype(str) == llave[0]]
    else:
        mes, actividad, region = llave
        fila = df[(df["mes"].astype(str).str[:7] == mes) & (df["actividad"] == actividad) & (df["region"] == region)]
    if fila.empty:
        raise KeyError(f"No hay registro {llave} en {tabla}")
    fila = fila.sort_values("_capturado_utc").iloc[-1]
    bit = pd.read_csv(RAIZ / "calidad" / "bitacora_captura.csv", dtype=str)
    ejec = bit[(bit["ejecucion_id"] == fila["_ejecucion_id"]) & (bit["fuente"] == fila["_fuente"])]
    return {
        "tabla_oro": tabla,
        "fuente": fila["_fuente"],
        "url": fila["_url"],
        "capturado_utc": fila["_capturado_utc"],
        "ejecucion_id": fila["_ejecucion_id"],
        "archivo_bronce": ejec["archivo"].iloc[0] if len(ejec) else "(no encontrado en la bitacora)",
        "estado_ejecucion": ejec["estado"].iloc[0] if len(ejec) else "",
    }


if __name__ == "__main__":
    for k, v in rastrear(sys.argv[1], *sys.argv[2:]).items():
        print(f"{k:16} {v}")
