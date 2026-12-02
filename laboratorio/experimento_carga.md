# E2 · Experimento factorial: cargar ventas más rápido sin dejar pasar errores

Script reproducible: `python -m laboratorio.experimento.experimento`. Corrida del 18 de noviembre de 2026 en
Linux x86_64 con Python 3.13. Datos crudos de cada corrida y tablas ANOVA en `laboratorio/salidas/e2/`.

**Ruta:** ingeniería. El experimento se hace sobre la carga de ventas de Percha (apartados 3 y 4): el dueño sube el
archivo de su punto de venta y el sitio lo lee y lo valida. Se corre contra archivos locales, nunca contra un sitio ajeno.

**Pregunta:** ¿qué combinación de formato, tamaño, validación y motor carga las ventas más rápido sin dejar pasar errores?

| Factor | Nivel −1 | Nivel +1 | Por qué importa |
|---|---|---|---|
| F · formato del archivo | CSV | Excel (xlsx) | Es lo que exporta el punto de venta |
| A · años de ventas | 1 (12,000 filas) | 2 (24,000 filas) | Una tienda sube su historial completo |
| V · validación | pandera (esquema) | reglas propias con pandas | Las dos detectan lo mismo; cambia el costo |
| M · motor de lectura | pandas | DuckDB | Alternativa más rápida para leer archivos |

**Respuestas:** segundos de carga más validación (se analiza log₁₀ para estabilizar la varianza) y porcentaje de
errores sembrados detectados. Cada archivo simulado trae 2% de filas con un error conocido de seis tipos (fecha
inválida, precio en cero, cantidad negativa, talla inexistente, duplicado y venta por debajo del costo).

**Resultado sobre errores:** en las 100 corridas de las cuatro partes se detectó el 100% de los errores sembrados, y en
las 90 de las partes A a C se revisaron también los falsos positivos: cero. Ninguna combinación sacrifica la detección,
así que se compara solo el tiempo.

## A. Factorial 2³ con réplicas, aleatorización y bloqueo

Formato × años × validación, con motor pandas. 3 réplicas = 24 corridas. Cada réplica es un **bloque** (se corre
completa antes de la siguiente) y dentro del bloque el orden de los 8 tratamientos se sortea con semilla 2026.

| Fuente de variación | Suma de cuadrados | gl | F | p |
|---|---|---|---|---|
| Bloque | 0.0120 | 2 | 7.45 | 0.006 |
| Formato | 9.6831 | 1 | 12,014.26 | < 0.001 |
| Años | 0.3559 | 1 | 441.54 | < 0.001 |
| Validación | 0.1763 | 1 | 218.74 | < 0.001 |
| Formato × años | 0.0169 | 1 | 20.95 | < 0.001 |
| Formato × validación | 0.1752 | 1 | 217.42 | < 0.001 |
| Años × validación | 0.0001 | 1 | 0.09 | 0.774 |
| Formato × años × validación | 0.0123 | 1 | 15.22 | 0.002 |
| Residual | 0.0113 | 14 | | |

![Efectos principales](salidas/e2/a_efectos_principales.png)
![Interacción formato x validación](salidas/e2/a_interaccion_formato_validacion.png)

- **El formato domina:** Excel tarda unas 18 veces lo que tarda CSV (1.09 s contra 0.06 s en promedio; efecto de 1.27 en log₁₀).
- **La validación interactúa con el formato:** con CSV, las reglas propias tardan la mitad que pandera (0.028 s contra
  0.070 s con 1 año); con Excel la diferencia casi desaparece, porque leer el archivo se lleva casi todo el tiempo.
- **El bloque es significativo** (p = 0.006): las réplicas corridas en distinto momento no tardan igual. Bloquear
  sacó esa variación del error en lugar de mezclarla con los efectos.
- **Supuestos:** residuos normales (Shapiro-Wilk p = 0.24) y varianza homogénea entre tratamientos (Levene p = 0.53).

![Residuos](salidas/e2/a_residuos.png)

## B. Dos factores con interacción (un factor con tres niveles)

Años (1, 2 y 3) × validación, con CSV y pandas. 3 réplicas en orden aleatorio = 18 corridas.

| Fuente | Suma de cuadrados | gl | F | p |
|---|---|---|---|---|
| Años | 0.4173 | 2 | 3,436.50 | < 0.001 |
| Validación | 0.4611 | 1 | 7,594.27 | < 0.001 |
| Años × validación | 0.0310 | 2 | 255.47 | < 0.001 |
| Residual | 0.0007 | 12 | | |

| Años | pandera (s) | reglas (s) |
|---|---|---|
| 1 | 0.064 | 0.024 |
| 2 | 0.092 | 0.047 |
| 3 | 0.119 | 0.070 |

![Interacción años x validación](salidas/e2/b_interaccion.png)

La interacción es significativa: pandera suma un costo fijo que pesa más en archivos chicos (2.7 veces más lento con
1 año) que en grandes (1.7 veces con 3 años). Residuos normales (Shapiro-Wilk p = 0.14).

## C. Diseño completo 2⁴ contra fraccionado 2⁴⁻¹

Se agrega el motor (M). Las matrices están en `salidas/e2/c_matriz_2a4.csv` (16 tratamientos) y
`salidas/e2/c_matriz_2a4-1.csv` (8 tratamientos). Cada diseño se corrió con 2 réplicas.

- **Generador:** M = F·A·V, relación de definición I = FAVM (resolución IV).
- **Alias:** cada efecto principal queda confundido con una interacción triple (F = AVM, A = FVM, V = FAM, M = FAV) y las
  interacciones dobles quedan en pares (FA = VM, FV = AM, FM = AV).
- **Ahorro:** 16 corridas en lugar de 32 (50%).

| Efecto (log₁₀ s) | Completo 2⁴ | Fraccionado 2⁴⁻¹ |
|---|---|---|
| F formato | 0.708 | 0.673 |
| A años | 0.194 | 0.112 |
| V validación | −0.163 | −0.182 |
| M motor | −0.172 | −0.220 |
| FM (= AV en el fraccionado) | −0.519 | −0.478 |
| FV (= AM) | 0.107 | 0.054 |
| FA (= VM) | −0.006 | 0.068 |

El fraccionado llega a las mismas conclusiones con la mitad de corridas: el formato es el efecto mayor y el motor
depende del formato (FM grande y negativo). Donde más se separan es en el efecto de los años y en FA, que en el
fraccionado está confundido con VM.

En el completo (ANOVA en `salidas/e2/c_anova_completo.csv`), la interacción formato × motor es la más fuerte después
del formato (F = 661.96): **DuckDB es 2 veces más lento con CSV (0.140 s contra 0.068 s), pero 5 veces más rápido con
Excel (0.213 s contra 1.050 s).**

## D. Combinación óptima y corrida de confirmación

Con 2 años de ventas:

| Formato | Combinación óptima | Predicción (promedio del 2⁴) | Confirmación (5 corridas nuevas) | Línea base pandas + pandera | Mejora |
|---|---|---|---|---|---|
| CSV | reglas propias + pandas | 0.055 s | 0.063 s (desv. 0.007) | 0.109 s | 42% más rápido |
| Excel | reglas propias + DuckDB | 0.241 s | 0.237 s (desv. 0.013) | 1.329 s | 82% más rápido |

Las corridas de confirmación cayeron cerca de la predicción y detectaron el 100% de los errores.

**Decisión para Percha:** en la carga de ventas (apartado 3), si el archivo es Excel se lee con DuckDB; si es CSV, con
pandas; en los dos casos se validan con las reglas propias. Pandera se queda como la puerta de calidad formal
entre plata y oro, donde importa más tener el esquema documentado que ganar décimas de segundo.
