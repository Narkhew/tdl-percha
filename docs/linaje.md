# Linaje de datos · Percha (E2)

Cada registro de la capa oro se puede rastrear hasta su fuente y su fecha de captura.

```
fuente (URL)  ->  extractores/<fuente>.py  ->  data/bronce/<fuente>/<fecha>.csv  ->  pipeline/plata.py
              ->  pipeline/puerta_calidad.py  ->  data/oro/<tabla>.parquet  (o data/cuarentena/ con motivo)
```

| Campo de linaje | Qué guarda | Dónde se escribe |
|---|---|---|
| `_fuente` | Nombre de la fuente (oggi, generra, cya, emec_nacional, emec_colima, denue) | `extractores/bronce.py` |
| `_url` | URL exacta que se consultó | `extractores/bronce.py` |
| `_capturado_utc` | Fecha y hora de la captura en UTC | `extractores/bronce.py` |
| `_ejecucion_id` | Identificador de la ejecución; liga la fila con su renglón en `calidad/bitacora_captura.csv` | `extractores/captura.py` |

Las cuatro columnas viajan sin cambios de bronce a oro y la puerta de datos de la integración continua
(`calidad/verificar_puerta.py`) falla si una fila de oro no las tiene. Medición actual: 100% de las filas de oro
tienen linaje completo (`calidad/iso25012.md`, trazabilidad).

## Cómo rastrear un registro

```
python -m pipeline.linaje catalogo_diario <variante_id>
python -m pipeline.linaje tiendas_ropa_colima <id_denue>
python -m pipeline.linaje ventas_mercado 2024-12 4632 Nacional
```

Ejemplo real (18 de noviembre de 2026):

```
tabla_oro        ventas_mercado
fuente           emec_nacional
url              https://www.inegi.org.mx/contenidos/programas/emec/2018/datosabiertos/emec_mensual_nacional_csv.zip
capturado_utc    2026-11-18T22:42:00+00:00
ejecucion_id     20261118T224137-a7bca8
archivo_bronce   data/bronce/emec_nacional/2026-11-18.csv
estado_ejecucion ok
```

Las transformaciones entre capas (normalización de tallas y colores, imputación del precio de lista, marcas de
atípicos) dejan la columna original junto a la nueva (`talla_original` y `talla`, `color_original` y `color`,
`precio_anterior_original` y `precio_lista`), así que también se puede ver qué cambió en cada fila.
