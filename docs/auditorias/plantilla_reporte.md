# Reporte de auditoría cruzada · <observatorio auditado>

Equipo auditor: <integrantes de Percha> · Equipo auditado: <equipo> · Repositorio y etiqueta auditados: <URL> · `e1`
Periodo: 19 al 23 de noviembre de 2026 · Normas: ISO/IEC 25010 (producto) e ISO/IEC 25012 (datos)

## Resumen

| Severidad | Hallazgos |
|---|---|
| Crítico | |
| Mayor | |
| Menor | |

**Crítico:** el observatorio da un resultado falso o expone datos personales o secretos.
**Mayor:** una característica de la norma no se cumple o no tiene evidencia medida.
**Menor:** se cumple, pero la evidencia está incompleta o es difícil de verificar.

## Hallazgos

| ID | Norma y característica | Severidad | Hallazgo (qué se encontró) | Evidencia (enlace, comando o captura) | Recomendación |
|---|---|---|---|---|---|
| H-01 | | | | | |

## Cómo se revisó

| Revisión | Comando o archivo |
|---|---|
| ¿Corre de punta a punta? | `pip install -r requirements.txt` y el comando de su pipeline |
| Secretos | `gitleaks detect` sobre su repositorio |
| Dependencias | `pip-audit -r requirements.txt` |
| Disponibilidad medida | Su bitácora de captura (7 días o más) |
| Calidad de datos | Completitud, exactitud y linaje de una muestra de 30 filas de su capa oro |
| Puerta de calidad | ¿Hay cuarentena con motivo? ¿Algo se borra en silencio? |
