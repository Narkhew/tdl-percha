# E1 · Pronóstico de las ventas de ropa

Script reproducible: `python -m laboratorio.pronostico_emec` (lee `data/oro/ventas_mercado.parquet`).
Resultados completos en `laboratorio/salidas/e1/resultados_e1.json`. Fecha de la corrida: 18 nov 2026.

**Serie:** índice de ingresos por suministro de bienes y servicios de la rama 4632 (comercio al por menor de ropa,
bisutería y accesorios de vestir), nacional, INEGI EMEC serie 2018, base 2018 = 100.
**Periodos:** 207 meses, de enero de 2008 a marzo de 2025 (último mes publicado en datos abiertos).
**Segunda variable:** el mismo índice para todo el comercio al por menor de Colima (actividad 46).

## 1. Caracterización

![Serie](salidas/e1/01_serie.png)

- **Tendencia:** casi plana de 2008 a 2012 (promedio anual de 65 a 74), crecimiento sostenido de 2013 a 2019
  (de 77.5 a 104.2) y un salto después de la pandemia: 109.8 en 2022, 132.9 en 2023 y 130.8 en 2024.
- **Estacionalidad:** cada diciembre es el pico del año (máximo de la serie: 236.4 en diciembre de 2024) y febrero
  es el mes más bajo.
- **Cambio estructural:** abril de 2020 es el mínimo de la serie (22.9) por el cierre de comercios no esenciales.
  Se trata como intervención (variable indicadora de abril a junio de 2020), no se borra.
- **Ciclos:** no se ve un ciclo distinto del estacional; la caída de 2011 y la de 2020 son choques, no un patrón.

## 2. Descomposición: multiplicativa

![Descomposición](salidas/e1/02_descomposicion.png)

Se eligió el modelo **multiplicativo** porque la amplitud estacional crece con el nivel: la correlación entre el
promedio anual y la diferencia entre el mes más alto y el más bajo es **r = 0.91** (p < 0.001, 2008–2024 sin 2020).
Además, la amplitud relativa (amplitud / nivel) varía la mitad que la absoluta: coeficiente de variación de
**0.18 contra 0.36**. En un modelo aditivo la amplitud sería constante.

Índice estacional (1 = mes promedio): enero 0.95, febrero 0.83, marzo 0.88, abril 0.86, mayo 0.91, junio 0.96,
julio 1.07, agosto 0.99, septiembre 0.88, octubre 0.93, **noviembre 1.09, diciembre 1.66**.

## 3. Estacionariedad y autocorrelación

| Serie | Estadístico ADF | p | ¿Estacionaria? |
|---|---|---|---|
| log(y) | −0.88 | 0.794 | No |
| log(y) con diferencia 1 | −5.77 | < 0.001 | Sí |
| log(y) con diferencia 12 | −3.71 | 0.004 | Sí |
| log(y) con diferencia 1 y 12 | −6.23 | < 0.001 | Sí |

Se usa d = 1 y D = 1: la diferencia regular quita la tendencia y la estacional quita el patrón de 12 meses.

![ACF y PACF](salidas/e1/03_acf_pacf.png)

En la serie diferenciada (límite de 95%: ±0.141), el pico más fuerte de la ACF está en el rezago 12 (−0.47), señal de un
término MA estacional, y el rezago 1 (0.33) apunta a un término regular. Los rezagos 3 y 4 (−0.35 y −0.30) coinciden con la
caída y la recuperación de abril a junio de 2020; con la variable de intervención, los residuos ya no tienen autocorrelación
(Ljung-Box, sección 5). El AIC confirmó un MA(1) regular con términos estacionales.

**Correlación cruzada** (cambio anual del logaritmo, 195 meses):

![Correlación cruzada](salidas/e1/04_correlacion_cruzada.png)

La correlación más alta entre la ropa nacional y el comercio de Colima es en el mismo mes (**r = 0.56**) y baja
a 0.48 con un mes de rezago en cualquier dirección. Las dos series se mueven juntas, pero ninguna adelanta a la
otra, así que el comercio de Colima no sirve como indicador adelantado.

## 4. Cuatro modelos y selección por error

Entrenamiento: enero de 2008 a marzo de 2024. Prueba: abril de 2024 a marzo de 2025 (12 meses que los modelos no vieron).

| Modelo | Parámetros | MAE | RMSE | MAPE |
|---|---|---|---|---|
| Suavizamiento exponencial simple | α = 0.159 | 20.17 | 34.99 | 13.45% |
| Holt | α = 0.141, β = 0.000 | 21.03 | 34.54 | 14.58% |
| Holt-Winters multiplicativo | α = 1.000, β = 0.000, γ = 0.000 | 9.43 | 11.63 | 6.71% |
| **SARIMA(0,1,1)(1,1,1)₁₂ + intervención COVID** | AIC = −371.27 | **8.23** | **10.51** | **5.79%** |

Los parámetros del SARIMA salieron de buscar p, q ∈ {0, 1, 2} y P, Q ∈ {0, 1} con d = D = 1 y quedarse con el menor AIC
(los 10 mejores están en `salidas/e1/sarima_aic_top10.csv`). El segundo lugar, (1,1,1)(1,1,1)₁₂, quedó a 0.1 de AIC.
El coeficiente de la intervención es −0.93 en logaritmos: de abril a junio de 2020 se vendió 61% menos de lo esperado.

![Prueba](salidas/e1/05_prueba_modelos.png)

**Gana SARIMA** por tener el menor error en los tres criterios. Suavizamiento simple y Holt no tienen componente
estacional y por eso fallan en diciembre.

## 5. Residuos del modelo ganador

![Residuos](salidas/e1/06_residuos.png)

- **Ljung-Box:** p = 0.78 a 12 rezagos y p = 0.94 a 24. No queda autocorrelación: **aprobado**.
- **Varianza:** con toda la serie, la prueba ARCH rechaza varianza constante (p < 0.001). La desviación de los residuos es
  0.053 en 2009–2019, 0.183 en 2020–2021 y 0.059 en 2022–2025. Sin los años de pandemia, ARCH da p = 0.89 y la prueba de
  Levene entre 2009–2019 y 2022–2025 da p = 0.80: la varianza es estable fuera de la pandemia.

## 6. Pronóstico a 6 meses

![Pronóstico](salidas/e1/07_pronostico.png)

| Mes | Pronóstico | Intervalo de 95% | Mismo mes del año anterior | Cambio anual |
|---|---|---|---|---|
| abr 2025 | 112.5 | 96.3 a 131.5 | 109.2 | +3.0% |
| may 2025 | 121.4 | 101.4 a 145.3 | 122.8 | −1.1% |
| jun 2025 | 130.2 | 107.2 a 158.1 | 129.9 | +0.2% |
| jul 2025 | 137.4 | 111.8 a 169.0 | 138.4 | −0.7% |
| ago 2025 | 127.9 | 102.8 a 159.1 | 129.7 | −1.4% |
| sep 2025 | 115.0 | 91.5 a 144.6 | 117.5 | −2.1% |

**Frase para el cliente:** "El mercado de ropa no está creciendo: para estos meses se espera vender casi lo mismo que el
año pasado (entre 2% menos y 3% más). Julio es el mes fuerte de este periodo. Pida parecido al año pasado y no
compre de más esperando un aumento."

El intervalo de 95% dice que, en 19 de cada 20 casos, el valor real cae dentro del rango.

**Limitación:** los datos abiertos del INEGI terminan en marzo de 2025, así que el pronóstico cubre abril a septiembre de 2025.
Con el token del INEGI (`INEGI_TOKEN` e `INEGI_ID_4632` en los Secrets de GitHub), la captura semanal agrega los
meses de 2025 y 2026, y el mismo script mueve el pronóstico a los siguientes 6 meses.
