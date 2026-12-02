# Entrega E0 · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1> · <Integrante 2> · <Integrante 3> · Etiqueta: `e0` · Tablero: (desde E1, `streamlit run tablero/app.py`)
Repositorio: <URL> · Rol Quality Lead en esta entrega: <nombre>

## Resumen en tres líneas
1. **Qué observamos y para quién:** ventas de ropa en México (INEGI) y el catálogo de ropa de hombre de Oggi, Generra y C&A, para el dueño de una tienda de ropa de hombre en Colima.
2. **Qué vamos a demostrar:** cuánto pesa cada temporada, qué tallas se agotan primero en la competencia y hasta dónde rematar sin perder.
3. **Estado de la captura:** primera captura el 18 de noviembre de 2026; la captura programada corre todos los días a las 17:31 de Colima desde que se sube el repositorio. Serie histórica: 207 meses.

> Los profesores aceptaron que E0 llegara tarde. El equipo es de 3 integrantes con autorización.

## Ingeniería de Datos
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Plan de recopilación (20) | [`docs/E0/propuesta.md`, sección 4](propuesta.md#4-plan-de-recopilación-de-datos) y [`docs/etica-datos.md`](../etica-datos.md) | Liverpool y Shasa se descartaron con evidencia |
| Captura y serie histórica (25) | [`.github/workflows/captura.yml`](../../.github/workflows/captura.yml), `data/bronce/` | Última ejecución automática: <enlace a GitHub Actions> |

## Análisis Estadístico
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Pregunta y cliente (20) | [Ficha](propuesta.md#1-ficha-del-observatorio) y [entrevista](propuesta.md#2-entrevista-de-campo) | Entrevista en persona de unos 15 minutos |
| Preguntas analíticas (20) | [Las tres preguntas](propuesta.md#3-las-tres-preguntas-analíticas) | |
| Serie histórica identificada | `data/bronce/emec_nacional/2026-11-18.csv` (207 periodos de la rama 4632) | |

## Calidad en los Sistemas de Información
| Criterio de la rúbrica | Evidencia (enlace) | Nota del equipo |
|---|---|---|
| Arranque de calidad (15) | `calidad/defectos-*.csv`, `calidad/tiempo-*.csv`, [`calidad/bitacora_captura.csv`](../../calidad/bitacora_captura.csv), [`calidad/objetivos.md`](../../calidad/objetivos.md) | Cada integrante llena su registro PSP |

## Checklist de entrega
- [ ] Repositorio con commits de los 3 integrantes
- [ ] Los 3 docentes agregados como colaboradores
- [ ] Captura programada corriendo sola (al menos una ejecución automática exitosa)
- [x] Serie histórica de 36 periodos o más en `data/bronce` (207)
- [ ] Etiqueta `e0`
- [ ] Enlace registrado en el formulario oficial del proyecto integrador
- [ ] Tarea de Classroom (Ingeniería de Datos) marcada como entregada con el enlace al repo

## Uso de IA generativa
Claude (Anthropic) se usó para redactar la propuesta y escribir el código de los extractores a partir de las decisiones
del equipo. El equipo revisó las fuentes y la entrevista la hizo el equipo en persona.
