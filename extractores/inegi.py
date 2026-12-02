"""Fuentes del INEGI usadas por Percha.

1. EMEC (Encuesta Mensual sobre Empresas Comerciales), serie 2018, datos abiertos sin token:
   - nacional: indice de ingresos de la rama 4632 (ropa, bisuteria y accesorios de vestir), 463 y 46.
   - por entidad: indice de ingresos del comercio al por menor (46) en Colima.
   Los meses que todavia no estan en datos abiertos se pueden completar con la API del BIE
   (INEGI_TOKEN e INEGI_ID_4632 como secretos; ver docs/E1/ENTREGA.md).
2. DENUE de Colima (E2, fuente geoespacial): establecimientos de comercio al por menor de ropa
   (SCIAN 4632xx). Se descartan telefono, correo, pagina web y razon social.
3. Marco Geoestadistico de Colima (E2): poligonos de AGEB urbanas y municipios para la union espacial.
Licencia: Terminos de libre uso de la informacion del INEGI (https://www.inegi.org.mx/inegi/terminos.html).
"""

from __future__ import annotations

import csv
import io
import os
import zipfile
from pathlib import Path

from extractores.base import ExtractorEtico
from extractores.bronce import BRONCE

DATOS_ABIERTOS = "https://www.inegi.org.mx/contenidos/programas/emec/2018/datosabiertos/"
EMEC_NACIONAL = DATOS_ABIERTOS + "emec_mensual_nacional_csv.zip"
EMEC_ENTIDAD = DATOS_ABIERTOS + "emec_mensual_entidad_federativa_csv.zip"
DENUE_COLIMA = "https://www.inegi.org.mx/contenidos/masiva/denue/denue_06_csv.zip"
MARCO_COLIMA = (
    "https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/"
    "productos/geografia/marcogeo/889463807469/06_colima.zip"
)
ACTIVIDADES_NACIONALES = {"4632", "463", "46"}
CAMPOS_PRIVADOS = {"raz_social", "telefono", "correoelec", "www"}


def _zip(ex: ExtractorEtico, url: str) -> zipfile.ZipFile:
    return zipfile.ZipFile(io.BytesIO(ex.get(url).content))


def _csv_de_zip(z: zipfile.ZipFile, contiene: str, encoding: str = "utf-8-sig") -> list[dict]:
    nombre = next(n for n in z.namelist() if contiene in n and n.endswith(".csv"))
    texto = z.read(nombre).decode(encoding, errors="replace")
    return list(csv.DictReader(io.StringIO(texto)))


def _limpiar_mes(fila: dict) -> dict:
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in fila.items()}


def capturar_emec_nacional(ex: ExtractorEtico, ejecucion_id: str):
    filas = _csv_de_zip(_zip(ex, EMEC_NACIONAL), "conjunto_de_datos/tr_emec_nacional")
    filas = [_limpiar_mes(f) for f in filas if f["CODIGO_ACTIVIDAD"].strip() in ACTIVIDADES_NACIONALES]
    filas += api_bie_reciente()
    return filas, EMEC_NACIONAL


def capturar_emec_colima(ex: ExtractorEtico, ejecucion_id: str):
    filas = _csv_de_zip(_zip(ex, EMEC_ENTIDAD), "conjunto_de_datos/tr_emec_entidad")
    filas = [
        _limpiar_mes(f) for f in filas if f["ENTIDAD"].strip() == "Colima" and f["CODIGO_ACTIVIDAD"].strip() == "46"
    ]
    return filas, EMEC_ENTIDAD


def api_bie_reciente() -> list[dict]:
    """Meses recientes de la rama 4632 desde la API del BIE (solo si hay token e indicador)."""
    token, indicador = os.getenv("INEGI_TOKEN"), os.getenv("INEGI_ID_4632")
    if not token or not indicador:
        return []
    import requests

    url = (
        "https://www.inegi.org.mx/app/api/indicadores/desarrolladores/jsonxml/INDICATOR/"
        f"{indicador}/es/0700/false/BIE/2.0/{token}?type=json"
    )
    serie = requests.get(url, timeout=60).json()["Series"][0]["OBSERVATIONS"]
    filas = []
    for obs in serie:
        anio, mes = obs["TIME_PERIOD"].split("/")
        filas.append(
            {"CODIGO_ACTIVIDAD": "4632", "ANIO": anio, "MES": mes, "M000A": obs["OBS_VALUE"], "ESTATUS": "API BIE"}
        )
    return filas


def capturar_denue(ex: ExtractorEtico, ejecucion_id: str):
    filas = _csv_de_zip(_zip(ex, DENUE_COLIMA), "conjunto_de_datos/denue_inegi_06", encoding="latin-1")
    ropa = []
    for f in filas:
        if f.get("codigo_act", "").startswith("4632"):
            ropa.append({k: (v.strip() if isinstance(v, str) else v) for k, v in f.items() if k not in CAMPOS_PRIVADOS})
    return ropa, DENUE_COLIMA


def capturar_marco_geo(ex: ExtractorEtico, destino: Path | None = None) -> list[Path]:
    """Guarda solo las capas de AGEB urbanas (06a) y municipios (06mun) del Marco Geoestadistico."""
    destino = destino or BRONCE / "inegi_marco_geo"
    destino.mkdir(parents=True, exist_ok=True)
    z = _zip(ex, MARCO_COLIMA)
    guardados = []
    for n in z.namelist():
        base = Path(n).name
        if n.startswith("conjunto_de_datos/") and base.split(".")[0] in {"06a", "06mun"}:
            ruta = destino / base
            ruta.write_bytes(z.read(n))
            guardados.append(ruta)
    return guardados
