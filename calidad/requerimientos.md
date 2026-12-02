# Requerimientos verificables · Percha (E1)

Cada requerimiento se revisó contra las cuatro características de un buen requerimiento: **necesario** (si se quita,
el cliente o la rúbrica pierden algo), **no ambiguo** (una sola lectura, con números), **verificable** (hay una prueba o
un comando que lo comprueba) y **rastreable** (se liga a su origen: entrevista, rúbrica u objetivo de calidad).

| ID | Requerimiento | Origen (rastreo) | Cómo se comprueba |
|---|---|---|---|
| R1 | La captura de Oggi, Generra y C&A corre sola todos los días a las 17:31 hora de Colima (23:31 UTC) y anota cada ejecución en `calidad/bitacora_captura.csv`. | Rúbrica E0 y E1 (captura programada); objetivo 1 | `.github/workflows/captura.yml`; `python -m calidad.fiabilidad` muestra una ejecución por día |
| R2 | Cada fila de bronce trae sus 4 campos de linaje: `_fuente`, `_url`, `_capturado_utc` y `_ejecucion_id`. | Rúbrica E2 (linaje) | `tests/test_bronce.py`; `calidad/verificar_puerta.py` revisa el linaje en oro |
| R3 | Ninguna fila con precio actual mayor al precio de lista, precio ≤ 0 o precio ≥ $20,000 llega a la capa oro; va a cuarentena con su motivo. | Rúbrica E1 (puerta de calidad); entrevista (rematar sin perder) | `tests/test_puerta_calidad.py` |
| R4 | Cada registro en `data/cuarentena/` tiene la columna `motivo` no vacía; ningún registro se borra en silencio. | Rúbrica E1 | `tests/test_puerta_calidad.py` |
| R5 | La integración continua falla si la cuarentena de un día supera el 5% de su tabla. | Objetivo 3 | `python -m calidad.verificar_puerta` en `ci.yml` |
| R6 | Las tallas se normalizan a un solo catálogo (XS, S, M, L, XL, XXL, UNI o cintura 26 a 46); una talla que no está en el catálogo va a cuarentena. | Entrevista (lo que más vende es la talla mediana) | `tests/test_equivalencias.py` |
| R7 | El pronóstico se recalcula con el mismo script cuando el INEGI publica un mes nuevo y el tablero muestra el intervalo de 95% y una frase para el cliente. | Rúbrica E1 (pronóstico publicado) | `python -m laboratorio.pronostico_emec`; página "Pronóstico" del tablero |
| R8 | El repositorio no contiene secretos y las dependencias no tienen vulnerabilidades conocidas. | Rúbrica E1 (seguridad); Sello TDL | `gitleaks` y `pip-audit` en `ci.yml` |
| R9 | Existe un respaldo de la capa bronce de cada captura y su restauración se prueba comparando el SHA-256 de cada archivo. | Rúbrica E1 (respaldo probado) | `python -m calidad.respaldo`; `tests/test_respaldo.py` |
| R10 | Ningún dato personal se guarda: del DENUE se eliminan teléfono, correo, página web y razón social. | Reglas del TDL; rúbrica E2 (ética) | `tests/test_inegi.py` |

Requerimientos descartados en la revisión: "el sistema debe ser rápido" (ambiguo, sin número) y "los datos deben ser
confiables" (no verificable tal cual). Se reescribieron como R3, R4 y R5.
