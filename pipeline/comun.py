"""Rutas y utilidades compartidas por el pipeline bronce -> plata -> oro."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
DATA = RAIZ / "data"
BRONCE = DATA / "bronce"
PLATA = DATA / "plata"
ORO = DATA / "oro"
CUARENTENA = DATA / "cuarentena"
REPORTES = RAIZ / "calidad" / "reportes"
LINAJE = ["_fuente", "_url", "_capturado_utc", "_ejecucion_id"]


def leer_bronce(fuente: str, solo_ultimo: bool = False) -> pd.DataFrame:
    """Lee los CSV de data/bronce/<fuente>/ tal como llegaron (todo como texto)."""
    archivos = sorted((BRONCE / fuente).glob("*.csv"))
    if not archivos:
        return pd.DataFrame()
    if solo_ultimo:
        archivos = archivos[-1:]
    partes = []
    for a in archivos:
        df = pd.read_csv(a, dtype=str, keep_default_na=False)
        df["_archivo_bronce"] = str(a.relative_to(RAIZ))
        partes.append(df)
    return pd.concat(partes, ignore_index=True)


def a_numero(serie: pd.Series) -> pd.Series:
    """Convierte texto con '$', comas o vacio a numero (vacio -> NaN)."""
    limpio = serie.astype(str).str.replace(r"[$,\s]", "", regex=True).replace({"": None, "None": None, "nan": None})
    return pd.to_numeric(limpio, errors="coerce")


def guardar(df: pd.DataFrame, ruta: Path) -> Path:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(ruta, index=False)
    return ruta
