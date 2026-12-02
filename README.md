# Percha · observatorio de ventas de ropa para tiendas de Colima

Proyecto integrador del Trusted Data Lab (TecNM Campus Colima): Ingeniería de Datos, Análisis Estadístico para
Ciencia de Datos y Calidad en los Sistemas de Información.

**Qué observa:** las ventas de ropa en México (INEGI) y el catálogo de ropa de hombre de Oggi, Generra y C&A, más las
tiendas de ropa de Colima (DENUE). **Para quién:** el dueño de una tienda de ropa de hombre en Colima que quiere saber
qué reponer, qué preparar para cada temporada y hasta dónde rematar sin perder.

Equipo: <Integrante 1 (Data Engineer)> · <Integrante 2 (Data Statistician)> · <Integrante 3 (Quality Lead)>
Tablero: `streamlit run tablero/app.py` (URL pública: <pendiente>)

## Cómo se ejecuta

```bash
pip install -r requirements.txt
python -m extractores.captura            # captura todas las fuentes a data/bronce/ y anota la bitácora
python -m pipeline.correr                # bronce -> plata -> puerta de calidad -> oro
python -m laboratorio.pronostico_emec    # E1: pronóstico
python -m laboratorio.experimento.experimento   # E2: experimento factorial
python -m laboratorio.mapa_competencia   # E2: mapa de competencia
streamlit run tablero/app.py
```

Calidad: `pytest`, `ruff check .`, `python -m calidad.fiabilidad`, `python -m calidad.verificar_puerta`,
`python -m calidad.iso25012`, `python -m calidad.respaldo`.

## Fuentes

| Fuente | Acceso | Frecuencia |
|---|---|---|
| Oggi (`/products.json`, hombre) | API pública de Shopify | Diaria |
| Generra (`/collections/caballero/products.json`) | API pública de Shopify | Diaria |
| C&A (categorías de hombre) | Scraping de páginas permitidas por robots.txt | Diaria |
| INEGI EMEC, rama 4632 y comercio de Colima | Datos abiertos (CSV) y API del BIE con token | Lunes |
| INEGI DENUE de Colima (SCIAN 4632xx) | Datos abiertos (CSV) | Lunes |
| INEGI Marco Geoestadístico (AGEB urbanas) | Datos abiertos (Shapefile) | Una vez |

Ética y legalidad por fuente: `docs/etica-datos.md`. Linaje: `docs/linaje.md`.

## Estructura

```
docs/          propuesta y fichas de entrega (E0, E1, E2), relatorías, ética, linaje, auditorías
calidad/       PSP, bitácora, objetivos, requerimientos, plan SQA, seguridad, fiabilidad, ISO 25010 y 25012
extractores/   un módulo por fuente y la captura con bitácora
pipeline/      plata (limpieza e integración), puerta de calidad (pandera), oro y linaje
data/          bronce, plata, oro (+ diccionario.md) y cuarentena
laboratorio/   pronóstico (E1), experimento y mapa de competencia (E2), con sus salidas
tablero/       Streamlit
tests/         pytest
.github/workflows/   captura programada e integración continua
```

## Secretos de GitHub (opcionales)

`INEGI_TOKEN` (token gratuito del INEGI) e `INEGI_ID_4632` (identificador del indicador de la rama 4632 en el BIE)
para agregar los meses que todavía no están en datos abiertos.
