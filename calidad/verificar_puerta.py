"""Puerta de datos para la integracion continua.

Corre despues de `python -m pipeline.correr`. Falla (codigo 1) si:
  - alguna tabla de oro falta o esta vacia
  - la cuarentena del dia supera el 5% de su tabla (objetivo 3 de calidad/objetivos.md)
  - alguna fila de oro no tiene linaje completo
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
TABLAS = ["catalogo_diario", "ventas_mercado", "tiendas_ropa_colima"]
CUARENTENA_TABLA = {
    "catalogo_diario": "catalogo",
    "ventas_mercado": "ventas_mercado",
    "tiendas_ropa_colima": "tiendas_ropa_colima",
}
LIMITE_CUARENTENA = 0.05
LINAJE = ["_fuente", "_url", "_capturado_utc", "_ejecucion_id"]


def revisar(hoy: str | None = None) -> list[str]:
    hoy = hoy or date.today().isoformat()
    problemas = []
    for t in TABLAS:
        ruta = RAIZ / "data" / "oro" / f"{t}.parquet"
        if not ruta.exists():
            problemas.append(f"{t}: no existe")
            continue
        df = pd.read_parquet(ruta)
        if df.empty:
            problemas.append(f"{t}: vacia")
            continue
        sin_linaje = df[LINAJE].isna().any(axis=1) | (df[LINAJE].astype(str).apply(lambda c: c.str.strip()) == "").any(
            axis=1
        )
        if sin_linaje.any():
            problemas.append(f"{t}: {int(sin_linaje.sum())} filas sin linaje")
        q = RAIZ / "data" / "cuarentena" / f"{CUARENTENA_TABLA[t]}_{hoy}.csv"
        if q.exists():
            n_q = len(pd.read_csv(q))
            if n_q / (n_q + len(df)) > LIMITE_CUARENTENA:
                problemas.append(f"{t}: cuarentena de {n_q} filas supera el {LIMITE_CUARENTENA:.0%}")
    return problemas


if __name__ == "__main__":
    p = revisar()
    print("Puerta de datos: OK" if not p else "Puerta de datos: FALLA\n- " + "\n- ".join(p))
    sys.exit(1 if p else 0)
