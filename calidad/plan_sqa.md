# Plan de aseguramiento de calidad (SQA) · Percha

Estructura basada en IEEE 730. Versión 1.0, E1 (noviembre de 2026). Responsable: Quality Lead de la entrega.

## 1. Propósito y alcance

Asegurar que Percha entrega datos y análisis en los que una tienda de ropa de hombre de Colima pueda confiar para decidir
qué reponer y hasta dónde rematar. Cubre la captura (extractores y workflow), el pipeline bronce → plata → oro, la puerta de
calidad, el laboratorio estadístico y el tablero. No cubre el punto de venta del cliente ni los sitios de las tiendas.

## 2. Documentos de referencia

PDF del Trusted Data Lab (rúbricas E0 a E4) · `calidad/objetivos.md` · `calidad/requerimientos.md` ·
`data/oro/diccionario.md` · `docs/etica-datos.md` · IEEE 730, ISO/IEC 25010 y 25012.

## 3. Roles y responsabilidades

| Rol | Responsabilidad en calidad |
|---|---|
| Data Engineer | Pruebas de extractores y pipeline; corrige los defectos de tipo `datos` y `codigo` de la captura |
| Data Statistician | Revisa supuestos (estacionariedad, residuos, normalidad) antes de publicar un resultado |
| Quality Lead | Dueño de este plan, de la bitácora y de los registros PSP; aprueba la entrega con la ficha ENTREGA.md |

**Independencia del revisor:** quien escribe un cambio no aprueba su propio pull request. El Quality Lead no revisa
el código que él mismo escribió; ese cambio lo revisa otro integrante.

## 4. Estándares, prácticas y métricas

- Código: Python 3.11, `ruff` con línea de 120 caracteres; nombres en español; ningún secreto en el código.
- Datos: el esquema y las reglas de `pipeline/puerta_calidad.py` son el estándar de la capa oro.
- Métricas: las cuatro de `calidad/objetivos.md` (disponibilidad, completitud, cuarentena, defectos que llegan a datos)
  más cobertura de pruebas (meta del Sello: 60%) y MTBF/MTTR de `calidad/fiabilidad.md`.

## 5. Revisiones y auditorías

| Revisión | Cuándo | Quién | Evidencia |
|---|---|---|---|
| Revisión de código | Cada pull request | Un integrante distinto al autor | Comentarios en GitHub |
| Revisión de la puerta de calidad | Cada lunes | Quality Lead | `calidad/reportes/reporte_calidad_<fecha>.md` |
| Revisión de supuestos estadísticos | Antes de publicar en el tablero | Data Statistician | `laboratorio/*.md` |
| Auditoría cruzada | 19 al 23 de noviembre | Otro equipo, con ISO/IEC 25010 y 25012 | `docs/auditorias/` |

## 6. Pruebas

Pruebas unitarias con `pytest` en `tests/` (extractores sin red con páginas guardadas, equivalencias, puerta de calidad,
fiabilidad y respaldo). La integración continua (`.github/workflows/ci.yml`) corre en cada push: `ruff`, `pytest` con
cobertura, el pipeline completo, la puerta de datos (`calidad/verificar_puerta.py`), `gitleaks` y `pip-audit`.
Un cambio que rompe algo no entra a `main`.

## 7. Reporte de problemas y acciones correctivas

Todo defecto se anota en `calidad/defectos-<integrante>.csv` (formato PSP: número, fecha, tipo, fase en que se introdujo,
fase en que se eliminó, minutos de corrección, descripción). Los defectos detectados por la puerta o por las pruebas
durante la construcción están en `calidad/defectos-equipo.csv`. Acción correctiva: se corrige, se agrega una prueba que
lo habría detectado y se cierra con el commit que lo resuelve. Los issues de los docentes se cierran igual.

## 8. Herramientas

GitHub (control de versiones, issues, Actions), pytest y pytest-cov, ruff, pandera, gitleaks, pip-audit,
`calidad/fiabilidad.py` y `calidad/respaldo.py`.

## 9. Control de versiones y configuración

Rama `main` protegida; trabajo en ramas con pull request. Cada entrega se marca con una etiqueta (`e0` a `e4`).
Los datos de bronce se versionan en el repositorio; el respaldo zip se guarda como artefacto de cada captura.
Los tokens (`INEGI_TOKEN`) viven en los Secrets de GitHub y el workflow usa el permiso mínimo (`contents: write`
solo en la captura, `contents: read` en la integración continua).

## 10. Riesgos

| Riesgo | Plan |
|---|---|
| Una tienda cambia su página o bloquea la captura | La bitácora marca la falla; la prueba con página guardada aísla si es el sitio o el código |
| Liverpool bloquea servidores en la nube (403) | Fuera de la captura; documentado en `extractores/liverpool.py` |
| Los datos abiertos del INEGI se actualizan tarde | Captura semanal y API con token para los meses nuevos |
| Un integrante no registra su PSP | Revisión semanal del Quality Lead; sin registros no se aprueba la entrega |

## 11. Registros

Se conservan en el repositorio durante todo el semestre: bitácora, reportes de calidad, cuarentenas, registros PSP,
este plan y las fichas de entrega.
