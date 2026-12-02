# Propuesta del observatorio · Percha: análisis de ventas para tiendas de ropa

Equipo: <Integrante 1 (Data Engineer)> · <Integrante 2 (Data Statistician)> · <Integrante 3 (Quality Lead)>
Fecha: 18/11/2026 · Repositorio: <URL> · Etiqueta: `e0`

---

## 1. Ficha del observatorio

| Campo | Respuesta |
|---|---|
| Sector | Comercio al por menor de ropa |
| Región | Colima, con referencia nacional para las ventas |
| Pregunta detonadora | ¿Qué prendas, tallas y colores debe reponer una tienda de ropa de hombre en Colima, qué debe preparar para cada temporada y hasta dónde puede rematar sin vender por debajo del costo? |
| Cliente potencial | Dueño de una tienda de ropa de hombre en Colima (entrevistado). Hoy gasta de $1,500 a $2,000 al mes en publicidad y contador; cuánto pagaría por Percha queda por confirmar |
| Unidad de análisis | Ventas de mercado: índice mensual de ingresos del comercio de ropa (INEGI). Catálogo: prenda × color × talla × tienda × día |

**Por qué importa.** El dueño entrevistado repone por experiencia, sin registro: sabe que lo que más vende es el
color negro y la talla mediana, pero en noviembre y diciembre se le agota la mercancía (calcula una pérdida de unos
$2,000) y tiene un modelo que lleva mucho tiempo sin venderse porque no sabe cómo rematarlo. Percha le dice cuánto pesa
cada temporada con datos reales, qué tallas se agotan primero en la competencia y hasta dónde puede bajar el precio.

## 2. Entrevista de campo

- **Entrevistado:** dueño de una tienda de ropa de hombre en Colima. No se registra su nombre.
- **Fecha, duración y medio:** noviembre de 2026 (día por completar) · unos 15 minutos · en persona.
- **Las 5 preguntas y lo que respondió:**
  1. ¿Cómo decide hoy qué prendas, tallas y colores volver a pedir? ¿Su punto de venta exporta las ventas? —
     No lleva un registro de pedidos; repone por experiencia. Lo que más se vende es el color negro y la talla mediana.
     También vende a todo el país.
  2. En el último año, ¿qué se le agotó en temporada fuerte y qué se quedó sin vender? ¿Cuánto le costó? —
     En noviembre y diciembre se le agota la mercancía. Calcula una pérdida de unos $2,000.
  3. ¿Cómo decide cuánto descontar en un remate? — No remata. Tiene un modelo que lleva mucho tiempo sin venderse.
  4. ¿Qué fechas le mueven más la venta y cada cuándo surte? — Noviembre y diciembre. Surte cada 15 días.
  5. ¿Paga hoy por algún sistema o servicio? ¿Cuánto vende? — Él mismo hizo su punto de venta. Paga de $1,500 a $2,000
     al mes en publicidad y contador. Gana unos $110,000 al año; varía de mes a mes, con meses buenos de $10,000 a $15,000.
     (Pendiente: cuánto pagaría al mes por Percha.)
- **Lo que aprendimos:**
  - Decide sin datos: las ventas por talla y color de Percha resuelven eso.
  - Su temporada coincide con los datos reales: noviembre y diciembre son los meses más fuertes en la serie del INEGI.
    Surte cada 15 días, igual que la alerta de stock bajo de 2 semanas de Percha.
  - **Qué cambió:** su tienda vende solo ropa de hombre. Shasa, que era una de nuestras fuentes, no tiene ropa de hombre;
    la cambiamos por Oggi y Generra, que sí tienen catálogo de hombre en una API pública.

## 3. Las tres preguntas analíticas

| # | Técnica (entrega) | Pregunta medible | Variable(s) |
|---|---|---|---|
| 1 | Pronóstico de series de tiempo (E1) | ¿Cuánto venderá el comercio de ropa en México en los 6 meses siguientes al último dato publicado? | Índice de ingresos de la rama 4632 (INEGI EMEC), mensual, 207 periodos (ene 2008 a mar 2025) |
| 2 | Experimento factorial (E2) | ¿Qué combinación de formato del archivo, tamaño, validación y motor carga las ventas más rápido sin dejar pasar errores? | Ruta ingeniería. Factores: CSV o Excel; 1, 2 o 3 años; pandera o reglas propias; pandas o DuckDB. Respuestas: segundos y % de errores detectados |
| 3 | Análisis multivariado (E3) | ¿Oggi, Generra y C&A manejan distinto su surtido y sus rebajas de ropa de hombre? | 3 cadenas; por prenda: precio de lista, descuento, número de colores, días en catálogo, semanas en rebaja y cambios de precio |

## 4. Plan de recopilación de datos

| Fuente | Qué ofrece | Estructura y formato | Frecuencia | Método de acceso | Captura |
|---|---|---|---|---|---|
| Oggi | Catálogo de hombre con color, talla, precio, precio anterior y disponibilidad | JSON (Shopify `/products.json`) | Diaria | API pública | Programada (GitHub Actions, 17:31 de Colima) |
| Generra | Colección de caballero con lo mismo | JSON (Shopify) | Diaria | API pública | Programada |
| C&A | Categorías de hombre: nombre, colores, precio de lista y de venta | HTML | Diaria | Scraping | Programada |
| INEGI EMEC | Ventas de ropa (rama 4632) y comercio de Colima | CSV en ZIP (datos abiertos); API del BIE con token | Mensual (se revisa cada lunes) | Descarga y API | Programada |
| INEGI DENUE (E2) | Tiendas de ropa de Colima con ubicación | CSV en ZIP | Semestral (se revisa cada lunes) | Descarga | Programada |

Fuentes descartadas: Liverpool (responde 403 desde la nube), Shasa (sin ropa de hombre), Aeropostale (no respondió).

### Análisis ético y legal por fuente

Resumen; el detalle está en `docs/etica-datos.md`.
- **robots.txt:** Oggi y Generra permiten `/products.json`; C&A prohíbe `/on/demandware.store/`, `/search/` y `/update/`,
  así que solo se leen las páginas de categoría. El INEGI publica sus datos como datos abiertos.
- **Términos de uso:** INEGI, términos de libre uso con atribución. Oggi, Generra y C&A: pendiente leerlos en el navegador.
- **Datos personales:** los catálogos no traen. Del DENUE se borran teléfono, correo, página y razón social.
- **Carga al sitio:** User-Agent con correo de contacto, pausa de 1.5 s entre peticiones, una captura al día.

### Serie histórica

INEGI EMEC, rama 4632, nacional: 207 meses (enero de 2008 a marzo de 2025), en `data/bronce/emec_nacional/`.

## 5. Máquina de captura (capa bronce)

- Workflow: `.github/workflows/captura.yml` (diario a las 23:31 UTC; INEGI y DENUE los lunes; también manual).
- Dónde caen los datos: `data/bronce/<fuente>/<fecha>.csv` con `_fuente`, `_url`, `_capturado_utc` y `_ejecucion_id`.
- Bitácora de ejecuciones: `calidad/bitacora_captura.csv`.

## 6. Sistema de calidad inicial

- Registros PSP por integrante: `calidad/tiempo-<integrante>.csv` y `calidad/defectos-<integrante>.csv`.
- Objetivos de calidad medibles: `calidad/objetivos.md`.

## 7. Riesgos y plan B

| Riesgo | Probabilidad | Plan B |
|---|---|---|
| Una tienda cambia su página o su API | Media | La bitácora registra la falla; pruebas con páginas guardadas para aislar el problema |
| Los términos de uso de una tienda prohíben la extracción | Media | Esa fuente sale y se documenta |
| Los datos abiertos del INEGI siguen atrasados | Alta | API del BIE con token gratuito |
| No hay archivo de ventas real de la tienda | Media | Percha funciona con fuentes públicas; los datos simulados solo se usan para probar la carga |
