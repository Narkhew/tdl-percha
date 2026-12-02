# Entrega E2 · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1> · <Integrante 2> · <Integrante 3> · Etiqueta: `e2` · Tablero: `streamlit run tablero/app.py`

## Resumen en tres líneas
1. **Fuente especializada:** 1,367 tiendas de ropa del DENUE de Colima unidas a las AGEB urbanas del Marco Geoestadístico (98.9% con AGEB); mapa de competencia en el tablero.
2. **Experimento:** para Excel, leer con DuckDB y validar con reglas propias es 82% más rápido que pandas + pandera (0.24 s contra 1.33 s con 2 años de ventas), sin perder ningún error; confirmado con 5 corridas nuevas.
3. **Calidad:** 19 métricas de ISO/IEC 25010 (17 cumplen) y las 15 características de ISO/IEC 25012 medidas sobre la capa oro.

## Ingeniería de Datos
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Fuente especializada (45) | `extractores/inegi.py` (`capturar_denue`, `capturar_marco_geo`), unión espacial en `pipeline/oro.py` (`union_espacial`), [`laboratorio/mapa_competencia.py`](../../laboratorio/mapa_competencia.py), página "Competencia en Colima" del tablero | Geoespacial: GeoPandas `sjoin` punto en polígono; 1,016 tiendas de ropa (SCIAN 463211); 96.5% con 0 a 5 personas; Plaza San Fernando con 18 |
| Declaración de ética y legalidad (30) | [`docs/etica-datos.md`](../etica-datos.md) | Base de uso, términos, privacidad, sesgos y mitigación por fuente. Pendiente: leer los términos de Oggi, Generra y C&A |
| Linaje de datos (15) | [`docs/linaje.md`](../linaje.md), `python -m pipeline.linaje` | 100% de las filas de oro con linaje completo |

## Análisis Estadístico
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Diseño y principios (25) | [`laboratorio/experimento_carga.md`](../../laboratorio/experimento_carga.md), parte A | 2³ con 3 réplicas como bloques y orden aleatorio por bloque; el bloque resultó significativo (p = 0.006) |
| Dos factores con interacción (20) | Parte B | Años (1, 2, 3) × validación; interacción significativa e interpretada |
| Completo vs. fraccionado (20) | Parte C, `laboratorio/salidas/e2/c_matriz_2a4.csv` y `c_matriz_2a4-1.csv` | M = FAV, I = FAVM, resolución IV, alias y 50% de ahorro |
| Análisis y confirmación (25) | Parte D, `laboratorio/salidas/e2/d_confirmacion.csv` | Supuestos revisados (Shapiro, Levene); óptimo confirmado |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Evaluación ISO/IEC 25010 (30) | [`calidad/iso25010.md`](../../calidad/iso25010.md) | Una métrica medida por subcaracterística; el experimento es la evidencia de eficiencia |
| Evaluación ISO/IEC 25012 (25) | [`calidad/iso25012.md`](../../calidad/iso25012.md), `python -m calidad.iso25012` | 15 características medidas sobre `data/oro/` |
| Antecedentes normativos (10) | [`calidad/normas.md`](../../calidad/normas.md) | ISO/IEC 9126 → SQuaRE (25000) e ISO 9001 |
| Auditoría cruzada (25) | [`docs/auditorias/plantilla_reporte.md`](../auditorias/plantilla_reporte.md) | <Equipo asignado y enlace al reporte que entreguen> |

## Relatoría de etapa
[`docs/relatoria-E2.md`](../relatoria-E2.md)

## Issues de la entrega anterior
<Lista de issues de E1 atendidos, con el commit que cierra cada uno>
