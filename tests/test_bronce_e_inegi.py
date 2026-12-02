import csv

from extractores import bronce
from extractores.inegi import CAMPOS_PRIVADOS


def test_bronce_agrega_linaje(tmp_path, monkeypatch):
    monkeypatch.setattr(bronce, "BRONCE", tmp_path)
    ruta = bronce.guardar_bronce("prueba", [{"x": 1}], "https://ejemplo.mx", "ejec-1", "dia")
    with ruta.open(encoding="utf-8") as fh:
        fila = next(csv.DictReader(fh))
    for campo in ["_fuente", "_url", "_capturado_utc", "_ejecucion_id"]:
        assert fila[campo]


def test_denue_descarta_datos_de_contacto():
    assert {"telefono", "correoelec", "www", "raz_social"} <= CAMPOS_PRIVADOS
