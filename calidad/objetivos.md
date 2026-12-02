# Objetivos de calidad medibles · Percha

Se fijaron en E0 y se miden en E1 con la bitácora (`calidad/bitacora_captura.csv`), la puerta de calidad
(`data/cuarentena/`) y el registro de defectos (`calidad/defectos-*.csv`).

| # | Objetivo | Métrica y fórmula | Meta | Cómo se mide | Primera medición |
|---|---|---|---|---|---|
| 1 | Disponibilidad de la captura | Días con al menos una ejecución `ok` / días programados, por fuente (Oggi, Generra, C&A), en 14 días | ≥ 95% | `python -m calidad.fiabilidad` | E1 |
| 2 | Completitud de cada captura | Prendas capturadas / promedio de prendas de los 7 días anteriores, por tienda | ≥ 90% | Conteo en `data/bronce/<tienda>/` | E1 (desde el día 8 de captura) |
| 3 | Registros en cuarentena | Filas en `data/cuarentena/<tabla>_<fecha>.csv` / filas de la tabla | ≤ 5% | `python -m calidad.verificar_puerta` (falla la integración continua si se rebasa) | E1 |
| 4 | Defectos que llegan a datos | Defectos de tipo `datos` encontrados después de las pruebas / total de defectos de tipo `datos` | ≤ 20% | `calidad/defectos-*.csv` | E1 y E3 (retrospectiva PSP) |

Metas del Sello TDL (E3): secretos expuestos = 0 (gitleaks), cobertura de pruebas ≥ 60% (pytest-cov),
completitud de la capa oro ≥ 95%, cero hallazgos críticos abiertos.
