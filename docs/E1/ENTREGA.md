# Entrega E1 · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1> · <Integrante 2> · <Integrante 3> · Etiqueta: `e1` · Tablero: `streamlit run tablero/app.py` (<URL pública si se publica en Streamlit Community Cloud>)

## Resumen en tres líneas
1. Los datos viajan solos de bronce a oro: `python -m pipeline.correr` limpia, integra y valida 5,048 variantes de 3 tiendas, 828 registros mensuales del INEGI (4 series de 207 meses) y 1,367 tiendas del DENUE.
2. La puerta de calidad (pandera) mandó 28 registros a cuarentena con su motivo en la primera corrida; eran un defecto del extractor y una regla faltante, y se corrigieron (D-001 y D-002).
3. El pronóstico de ventas de ropa lo gana SARIMA(0,1,1)(1,1,1)₁₂ con 5.79% de error en 12 meses de prueba y se publica en el tablero con intervalo de 95%.

> E1 vencía el 13 de noviembre: <confirmar con los profesores si se acepta tarde>.

## Ingeniería de Datos
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Valores faltantes (15) | [`calidad/reportes/faltantes.csv`](../../calidad/reportes/faltantes.csv), función `tratar_faltantes` en [`pipeline/plata.py`](../../pipeline/plata.py) | Precio anterior vacío = sin rebaja (MNAR por diseño) → se imputa con el precio actual; tallas de C&A (MAR, depende de la fuente) no se imputan |
| Atípicos y ruido (15) | [`calidad/reportes/atipicos.csv`](../../calidad/reportes/atipicos.csv), `tratar_atipicos` | IQR por tienda y categoría, z robusto e Isolation Forest; se marcan y se conservan (prendas caras reales); los errores van a cuarentena; los duplicados se eliminan |
| Normalización, discretización y reducción (15) | [`calidad/reportes/normalizacion_discretizacion.csv`](../../calidad/reportes/normalizacion_discretizacion.csv), [`calidad/reportes/reduccion.csv`](../../calidad/reportes/reduccion.csv) | Min-max y z-score por categoría, terciles por frecuencia contra ancho, jerarquía prenda → tipo → categoría → grupo → género; reducción de 37.6% (de talla a prenda-color) |
| Integración de fuentes (20) | [`calidad/reportes/integracion.csv`](../../calidad/reportes/integracion.csv), [`pipeline/equivalencias.py`](../../pipeline/equivalencias.py) | 19 → 16 formas de talla; 115 → 80 nombres de color; 166 duplicados eliminados; conflictos de categoría resueltos por el nombre |
| Puerta de calidad con cuarentena (25) | [`pipeline/puerta_calidad.py`](../../pipeline/puerta_calidad.py), [`data/cuarentena/`](../../data/cuarentena/), [`calidad/reportes/reporte_calidad_2026-11-18.md`](../../calidad/reportes/reporte_calidad_2026-11-18.md) | Primera corrida: 28 registros con motivo (`catalogo_2026-11-18_corrida1.csv`); nada se borra en silencio |
| Plata y oro automáticas + diccionario | [`data/oro/diccionario.md`](../../data/oro/diccionario.md) | |

## Análisis Estadístico
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Caracterización y descomposición (15) | [`laboratorio/pronostico_emec.md`](../../laboratorio/pronostico_emec.md), secciones 1 y 2 | Multiplicativa: la amplitud crece con el nivel (r = 0.91) |
| Estacionariedad y autocorrelación (15) | Sección 3 | ADF: d = 1, D = 1; ACF/PACF interpretadas; correlación cruzada con el comercio de Colima (r = 0.56 en el mismo mes) |
| Cuatro modelos (25) | Sección 4, [`sarima_aic_top10.csv`](../../laboratorio/salidas/e1/sarima_aic_top10.csv) | Simple, Holt, Holt-Winters y SARIMA con parámetros por AIC |
| Selección por error (20) | Sección 4 | 12 meses de prueba; MAE, RMSE y MAPE |
| Residuos y comunicación (15) | Secciones 5 y 6; página "Pronóstico" del tablero | Ljung-Box p = 0.78; varianza estable fuera de 2020–2021; frase para el cliente |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Fiabilidad y disponibilidad (25) | [`calidad/fiabilidad.md`](../../calidad/fiabilidad.md), `python -m calidad.fiabilidad` | **Pendiente:** la bitácora tiene 1 día; volver a correr con 7 días de captura programada |
| Seguridad (15) | [`calidad/seguridad.md`](../../calidad/seguridad.md) | gitleaks y pip-audit sin hallazgos; respaldo probado (0 diferencias) |
| Requerimientos verificables (10) | [`calidad/requerimientos.md`](../../calidad/requerimientos.md) | 10 requerimientos, cada uno con su comprobación |
| Plan SQA (25) | [`calidad/plan_sqa.md`](../../calidad/plan_sqa.md) | Estructura IEEE 730 adaptada a Percha |
| Integración continua (15) | [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) | ruff, pytest con cobertura, pipeline, puerta de datos, pip-audit y gitleaks en cada push |

## Relatoría de etapa
[`docs/relatoria-E1.md`](../relatoria-E1.md)

## Issues de la entrega anterior
<Lista de issues de E0 atendidos, con el commit que cierra cada uno>
