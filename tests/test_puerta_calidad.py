from datetime import date

import pandas as pd

from pipeline.puerta_calidad import CATALOGO, aplicar


def _fila(**cambios):
    base = {
        "fecha_captura": date(2026, 11, 18),
        "tienda": "Oggi",
        "producto_id": "1",
        "variante_id": "10",
        "nombre": "Jean Slim",
        "categoria": "Jeans",
        "talla_tipo": "cintura",
        "color": "Negro",
        "precio_lista": 999.0,
        "precio_actual": 799.0,
        "descuento_pct": 20.0,
        "_fuente": "oggi",
        "_url": "https://www.oggi.mx/products.json",
        "_capturado_utc": "2026-11-18T23:31:00+00:00",
        "_ejecucion_id": "x",
    }
    base.update(cambios)
    return base


def test_filas_validas_pasan():
    df = pd.DataFrame([_fila(), _fila(variante_id="11")])
    ok, q = aplicar(df, CATALOGO, "prueba")
    assert len(ok) == 2 and len(q) == 0


def test_precio_actual_mayor_al_de_lista_va_a_cuarentena_con_motivo():
    df = pd.DataFrame([_fila(), _fila(variante_id="11", precio_actual=1200.0, descuento_pct=0.0)])
    ok, q = aplicar(df, CATALOGO, "prueba")
    assert len(ok) == 1 and len(q) == 1
    assert "precio_actual<=precio_lista" in q.loc[0, "motivo"]


def test_precio_cero_y_talla_desconocida_tienen_motivo():
    df = pd.DataFrame([_fila(precio_actual=0.0), _fila(variante_id="12", talla_tipo="desconocida")])
    ok, q = aplicar(df, CATALOGO, "prueba")
    assert len(ok) == 0 and len(q) == 2
    assert q["motivo"].str.len().gt(0).all()


def test_duplicado_va_a_cuarentena_y_nada_se_borra():
    df = pd.DataFrame([_fila(), _fila()])
    ok, q = aplicar(df, CATALOGO, "prueba")
    assert len(ok) + len(q) == 2 and len(q) == 1
