from datetime import date

import numpy as np
import pandas as pd

from pipeline.plata import normalizar_y_discretizar, reducir, tratar_atipicos, tratar_faltantes


def _catalogo(n=30):
    rng = np.random.default_rng(1)
    precios = rng.integers(300, 900, n).astype(float)
    return pd.DataFrame(
        {
            "fecha_captura": date(2026, 11, 18),
            "tienda": ["Oggi"] * (n // 2) + ["C&A"] * (n - n // 2),
            "producto_id": [str(i // 3) for i in range(n)],
            "variante_id": [str(i) for i in range(n)],
            "nombre": "Prenda",
            "categoria": "Jeans",
            "grupo": "Parte de abajo",
            "color": ["Negro"] * n,
            "familia_color": ["Negro"] * n,
            "talla": ["32"] * (n // 2) + [""] * (n - n // 2),
            "disponible": [True] * (n // 2) + [pd.NA] * (n - n // 2),
            "fecha_alta": date(2026, 11, 1),
            "precio_actual": precios,
            "precio_anterior_original": [np.nan] * (n // 2) + list(precios[n // 2 :] / 0.7),
            "_tipo_vacio": False,
        }
    )


def test_precio_anterior_vacio_se_imputa_con_el_actual():
    df, rep = tratar_faltantes(_catalogo())
    oggi = df[df.tienda == "Oggi"]
    assert (oggi["precio_lista"] == oggi["precio_actual"]).all()
    assert (df[df.tienda == "C&A"]["precio_lista"] > df[df.tienda == "C&A"]["precio_actual"]).all()
    assert set(rep["mecanismo"].str.split().str[0]) >= {"MNAR", "MAR"}


def test_atipicos_se_marcan_y_no_se_borran():
    df, _ = tratar_faltantes(_catalogo())
    df.loc[0, ["precio_actual", "precio_lista"]] = [9000.0, 9000.0]
    df2, rep = tratar_atipicos(df)
    assert len(df2) == len(df)
    assert bool(df2.loc[0, "atipico_precio_iqr"])
    assert {"decision", "registros"} <= set(rep.columns)


def test_normalizacion_y_reduccion():
    df, _ = tratar_faltantes(_catalogo())
    df, _ = tratar_atipicos(df)
    df, comp = normalizar_y_discretizar(df)
    assert df["precio_minmax"].between(0, 1).all()
    assert abs(df["precio_z"].mean()) < 1e-3
    assert set(df["rango_precio"]) <= {"Económico", "Medio", "Alto"}
    prod, info = reducir(df)
    assert info["filas_despues"] < info["filas_antes"] and 0 < info["reduccion_pct"] < 100
