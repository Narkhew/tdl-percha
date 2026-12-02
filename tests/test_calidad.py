import pandas as pd

from calidad.fiabilidad import medir
from calidad.respaldo import probar_restauracion, respaldar


def _bitacora(estados_por_dia):
    filas = []
    for i, estado in enumerate(estados_por_dia):
        if estado is None:
            continue
        filas.append(
            {
                "fuente": "oggi",
                "inicio_utc": f"2026-11-{10 + i:02d}T23:31:00+00:00",
                "estado": estado,
                "duracion_s": "2.0",
            }
        )
    return pd.DataFrame(filas)


def test_sin_fallas_disponibilidad_100():
    r = medir(_bitacora(["ok"] * 7), "oggi", pd.Timestamp("2026-11-10", tz="UTC"), pd.Timestamp("2026-11-16", tz="UTC"))
    assert r["fallas"] == 0 and r["disponibilidad_pct"] == 100.0 and r["tasa_exito_pct"] == 100.0


def test_falla_y_dia_sin_ejecucion_cuentan():
    r = medir(
        _bitacora(["ok", "falla", "ok", None, "ok", "ok", "ok"]),
        "oggi",
        pd.Timestamp("2026-11-10", tz="UTC"),
        pd.Timestamp("2026-11-16", tz="UTC"),
    )
    assert r["fallas"] == 2
    assert r["mtbf_h"] == 84.0  # 7 dias x 24 h / 2 fallas
    assert r["mttr_h"] == 24.0  # cada falla se repara con la ejecucion ok del dia siguiente
    assert round(r["disponibilidad_pct"], 1) == 77.8
    assert r["tasa_exito_pct"] == round(100 * 5 / 7, 1)


def test_respaldo_se_restaura_identico(tmp_path):
    origen = tmp_path / "bronce"
    (origen / "oggi").mkdir(parents=True)
    (origen / "oggi" / "2026-11-18.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    zip_ruta = respaldar(origen, tmp_path / "respaldos")
    n, diferencias = probar_restauracion(zip_ruta, origen)
    assert n == 1 and diferencias == []
