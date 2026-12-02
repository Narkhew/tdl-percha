"""Corre el pipeline completo sin intervencion: bronce -> plata -> puerta de calidad -> oro.

Uso:  python -m pipeline.correr
Deja el reporte de calidad (antes y despues) en calidad/reportes/reporte_calidad_<fecha>.md
"""

from __future__ import annotations

import sys
import warnings
from datetime import date

import pandas as pd

from pipeline import oro, plata, puerta_calidad
from pipeline.comun import REPORTES

warnings.filterwarnings("ignore", category=FutureWarning)


def _resumen_antes_despues(antes: pd.DataFrame, despues: pd.DataFrame, cuarentena: pd.DataFrame) -> list[str]:
    nulos_antes = antes.replace("", pd.NA).isna().mean().mean() * 100
    nulos_despues = despues.replace("", pd.NA).isna().mean().mean() * 100
    tallas_corr = (
        antes["talla_original"].astype(str).str.strip().str.upper() != despues.reindex(antes.index)["talla"].astype(str)
    ).sum()
    return [
        "| Medida | Antes (plata sin tratar) | Despues (oro) |",
        "|---|---|---|",
        f"| Filas | {len(antes):,} | {len(despues):,} |",
        f"| Celdas vacias (promedio por columna) | {nulos_antes:.1f}% | {nulos_despues:.1f}% |",
        f"| Precio de lista vacio | {antes['precio_anterior_original'].isna().sum():,} | {despues['precio_lista'].isna().sum():,} |",
        f"| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | {int(despues[['atipico_precio_iqr', 'atipico_descuento_z', 'atipico_if']].any(axis=1).sum()):,} |",
        f"| Tallas reescritas a la forma normalizada | 0 | {int(tallas_corr):,} |",
        f"| Registros en cuarentena | 0 | {len(cuarentena):,} |",
    ]


def main() -> int:
    hoy = date.today().isoformat()
    r = plata.construir()
    cat_ok, cat_q = puerta_calidad.aplicar(r["catalogo"], puerta_calidad.CATALOGO, "catalogo", hoy)
    mer_ok, mer_q = puerta_calidad.aplicar(r["mercado"], puerta_calidad.MERCADO, "ventas_mercado", hoy)
    den_ok, den_q = (
        puerta_calidad.aplicar(r["denue"], puerta_calidad.DENUE, "tiendas_ropa_colima", hoy)
        if not r["denue"].empty
        else (r["denue"], r["denue"])
    )
    producto, info_red = plata.reducir(cat_ok)
    oro.escribir(cat_ok, producto, mer_ok, den_ok)

    lineas = [
        f"# Reporte de calidad de datos · {hoy}",
        "",
        "Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.",
        "",
        "## Catalogo de las tiendas",
        "",
    ]
    lineas += _resumen_antes_despues(r["antes"], cat_ok, cat_q)
    lineas += [
        "",
        "## Puerta de calidad",
        "",
        "| Tabla | Pasan | Cuarentena |",
        "|---|---|---|",
        f"| catalogo | {len(cat_ok):,} | {len(cat_q):,} |",
        f"| ventas_mercado | {len(mer_ok):,} | {len(mer_q):,} |",
        f"| tiendas_ropa_colima | {len(den_ok):,} | {len(den_q):,} |",
        "",
    ]
    for nombre, q in [("catalogo", cat_q), ("ventas_mercado", mer_q), ("tiendas_ropa_colima", den_q)]:
        if len(q):
            lineas += [f"### Motivos en {nombre}", "", "| Motivo | Registros |", "|---|---|"]
            lineas += [f"| {m} | {n} |" for m, n in q["motivo"].value_counts().items()]
            lineas.append("")
    lineas += [
        "## Reduccion",
        "",
        f"De {info_red['filas_antes']:,} filas por talla a {info_red['filas_despues']:,} por prenda y color "
        f"({info_red['reduccion_pct']}% menos). Se pierde: {info_red['que_se_pierde']}.",
        "",
    ]
    REPORTES.mkdir(parents=True, exist_ok=True)
    (REPORTES / f"reporte_calidad_{hoy}.md").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
