# Fiabilidad y disponibilidad de la captura

Periodo: 2026-11-18 a 2026-11-18 · fuente: `calidad/bitacora_captura.csv` · generado con `python -m calidad.fiabilidad`.

**Atencion:** la bitacora cubre 1 dia(s). La rubrica pide 7 dias o mas; vuelve a correr este script cuando la captura programada lleve una semana.

| Fuente | Dias | Ejecuciones | OK | Tasa de exito | Fallas | MTBF (h) | MTTR (h) | Disponibilidad | Meta |
|---|---|---|---|---|---|---|---|---|---|
| oggi | 1 | 1 | 1 | 100.0% | 0 | sin fallas | 0.0 | 100.0% | 95% (cumple) |
| generra | 1 | 3 | 3 | 100.0% | 0 | sin fallas | 0.0 | 100.0% | 95% (cumple) |
| cya | 1 | 1 | 1 | 100.0% | 0 | sin fallas | 0.0 | 100.0% | 95% (cumple) |

Formula: A = MTBF / (MTBF + MTTR). Un dia programado sin ejecucion cuenta como falla.
