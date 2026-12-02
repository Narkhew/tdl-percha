# Relatoría E2 · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1> · <Integrante 2> · <Integrante 3> · Periodo: 18 al 23 de noviembre de 2026

## 1. Qué nos propusimos
Saber con evidencia qué combinación de formato, tamaño, validación y motor carga las ventas de una tienda más rápido sin
dejar pasar errores; integrar una fuente geoespacial al tablero, y medir el producto y sus datos con ISO/IEC 25010 y 25012.

## 2. Qué hicimos (cronología con fechas, responsable y horas)

| Fecha | Qué se hizo | Responsable | Horas |
|---|---|---|---|
| 18 nov | DENUE y Marco Geoestadístico en bronce; unión espacial en oro; mapa de competencia | <integrante> | <h> |
| 18 nov | Experimento: 100 corridas (2³, dos factores, 2⁴ y 2⁴⁻¹, confirmación) | <integrante> | <h> |
| 18 nov | Ética de datos, linaje, ISO/IEC 25010 y 25012, antecedentes normativos | <integrante> | <h> |
| 19 a 23 nov | Auditoría cruzada al equipo <equipo> | <equipo> | <h> |

## 3. Qué decidimos y por qué (alternativas descartadas)
1. **Ruta ingeniería y no ruta negocio.** La ruta negocio necesitaba que el dueño entrevistado aceptara correr una
   campaña esta semana; no estaba confirmado. La carga de ventas es el primer paso que el dueño vive en Percha.
2. **Responder en log₁₀ de segundos.** Los efectos son multiplicativos (Excel tarda unas 18 veces lo que CSV), así que en
   logaritmo cada efecto se lee como una proporción. Con logaritmo los residuos pasaron Shapiro-Wilk (p = 0.24) y Levene
   (p = 0.53).
3. **Bloquear por réplica.** Las réplicas corridas en distinto momento no tardan igual (bloque p = 0.006); sin bloque, esa
   variación se habría sumado al error.
4. **DENUE y no OpenStreetMap** como fuente geoespacial: el DENUE clasifica por SCIAN (463211 = ropa) y trae la AGEB.

## 4. Qué salió mal y cómo lo corregimos (con número de defecto)
- **D-006:** el primer mapa se veía casi vacío porque unas tiendas en localidades rurales estiraban el encuadre. Se fijó el
  encuadre a la mancha urbana de Colima y Villa de Álvarez.
- **D-007:** la gráfica de tallas del tablero ordenaba las tallas alfabéticamente y mostraba XS al 100% con una sola
  variante. Ahora va de XS a XXL y solo muestra tallas con 20 variantes o más.

## 5. Qué aprendimos
### Ingeniería de Datos
Una unión espacial necesita revisar lo que no cruza: 1.1% de las tiendas no cae en una AGEB urbana porque está en
localidades rurales; se conservan con la AGEB vacía en lugar de borrarlas.
### Análisis Estadístico
La interacción importa más que los efectos principales: DuckDB es 2 veces más lento con CSV pero 5 veces más rápido con
Excel. Con solo efectos principales habríamos concluido "DuckDB siempre".
### Calidad en los Sistemas de Información
ISO/IEC 25010 obliga a convertir "el sistema es rápido" en una métrica con meta: 2.6 s para todo el pipeline y 0.24 s
para cargar 2 años de ventas en Excel.

## 6. Evidencias (enlaces a commits, notebooks y capturas)
- `laboratorio/experimento_carga.md` y `laboratorio/salidas/e2/`
- `laboratorio/salidas/e2/mapa_competencia_colima.png` y `laboratorio/salidas/tablero/4_competencia.png`
- `calidad/iso25010.md`, `calidad/iso25012.md`, `calidad/normas.md`, `docs/etica-datos.md`, `docs/linaje.md`
- Commits: <enlaces>

## Uso de IA generativa (herramienta y para qué)
Claude (Anthropic) escribió el código del experimento, la unión espacial y los documentos de calidad, y corrió el
experimento. <Anotar qué revisó o cambió cada integrante>.
