# Relatoría E1 · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1> · <Integrante 2> · <Integrante 3> · Periodo: 13 al 18 de noviembre de 2026

## 1. Qué nos propusimos
Que los datos de 3 tiendas y del INEGI pasen solos de bronce a oro con una puerta de calidad que muestre cuántos registros
rechaza y por qué, y publicar en el tablero un pronóstico de ventas de ropa elegido por su error en datos de prueba.

## 2. Qué hicimos (cronología con fechas, responsable y horas)

| Fecha | Qué se hizo | Responsable | Horas (de `calidad/tiempo-*.csv`) |
|---|---|---|---|
| 13 a 15 nov | Propuesta de Percha (11 apartados) y definición de las fuentes reales | <equipo> | <h> |
| <fecha> | Entrevista en persona con el dueño de una tienda de ropa de hombre (unos 15 minutos) | <integrante> | <h> |
| 18 nov | Extractores de Oggi, Generra, C&A, INEGI EMEC y DENUE; primera captura real (bitácora) | <integrante> | <h> |
| 18 nov | Pipeline plata, puerta pandera, cuarentena y oro; reporte de calidad | <integrante> | <h> |
| 18 nov | Pronóstico: 4 modelos, selección por error, residuos y pronóstico | <integrante> | <h> |
| 18 nov | Requerimientos, plan SQA, seguridad, respaldo, workflows y pruebas | <integrante> | <h> |

## 3. Qué decidimos y por qué (alternativas descartadas)
1. **Cambiar Shasa por Oggi y Generra.** La entrevista reveló que el cliente vende solo ropa de hombre y Shasa no tiene
   sección de hombre (su colección "hombre" regresa 0 productos). Descartamos Liverpool porque responde 403 a robots.txt
   desde la nube: sin poder leer robots.txt, no capturamos.
2. **Pronosticar la rama 4632 nacional del INEGI y no las ventas de una tienda.** Era la única serie real con más de 36
   periodos (207). Descartamos ventas simuladas porque los profesores piden datos reales.
3. **Imputar el precio de lista con el precio actual** cuando la tienda no publica precio anterior. Descartamos borrar esas
   filas: el 99.4% de Oggi no lo publica porque no tiene rebajas, y borrarlas habría eliminado a la tienda completa.

## 4. Qué salió mal y cómo lo corregimos (con número de defecto)
- **D-001:** la puerta mandó a cuarentena 20 variantes de Generra sin talla. Causa: el extractor solo buscaba la opción
  "Talla" y 3 prendas la llaman "TAMAÑO". Se corrigió comparando sin acentos y se agregó una prueba
  (`tests/test_extractores.py`). Evidencia: `data/cuarentena/catalogo_2026-11-18_corrida1.csv`.
- **D-002:** 8 gorras de Oggi también fueron a cuarentena por no tener talla. No era un error de la tienda: son de talla
  única. Se agregó la regla UNI para accesorios.
- **D-003:** C&A lista un abrigo dentro de "Shorts y bermudas"; apareció como short de $1,099 al revisar los atípicos. Ahora,
  si el nombre de la prenda indica otro grupo, gana el nombre.
- **D-004:** la paginación de C&A usa una ruta que robots.txt prohíbe (`/update/`). Se detectó antes de capturar y se usa la
  página de categoría con `start` y `sz`.

## 5. Qué aprendimos
### Ingeniería de Datos
Un faltante no siempre es un error: en Oggi, el precio anterior vacío significa "sin rebaja" (MNAR por diseño). La puerta
de calidad sirvió para encontrar un defecto de nuestro propio extractor (D-001), no solo datos sucios de la tienda.
### Análisis Estadístico
La estacionalidad de la ropa es multiplicativa: el pico de diciembre crece con el nivel (r = 0.91 entre nivel y amplitud).
La pandemia rompe la varianza de los residuos; sin 2020–2021, la prueba ARCH da p = 0.89. Modelarla con una variable de
intervención fue mejor que borrarla.
### Calidad en los Sistemas de Información
Una métrica de disponibilidad necesita días de bitácora: con 1 día, cualquier fuente "cumple" al 100%, y eso no prueba
nada. Por eso la medición formal de MTBF y MTTR queda para cuando la captura programada lleve 7 días.

## 6. Evidencias (enlaces a commits, notebooks y capturas)
- Reporte de calidad: `calidad/reportes/reporte_calidad_2026-11-18.md` y la primera corrida (`..._corrida1.md`)
- Pronóstico: `laboratorio/pronostico_emec.md` y `laboratorio/salidas/e1/`
- Tablero: `laboratorio/salidas/tablero/1_pronostico.png` a `5_experimento.png`
- Bitácora: `calidad/bitacora_captura.csv`
- Commits: <enlaces>

## Uso de IA generativa (herramienta y para qué)
Claude (Anthropic) escribió el código de los extractores, el pipeline, el pronóstico y los documentos de calidad a partir
de las decisiones del equipo, y ejecutó la primera captura. El equipo debe revisar cada módulo y poder explicarlo en el
panel; <anotar aquí qué revisó o cambió cada integrante>.
