# Reporte de calidad de datos · 2026-11-18

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 5,048 | 5,020 |
| Celdas vacias (promedio por columna) | 8.9% | 6.4% |
| Precio de lista vacio | 1,556 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 219 |
| Tallas reescritas a la forma normalizada | 0 | 1,023 |
| Registros en cuarentena | 0 | 28 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 5,020 | 28 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| talla_obligatoria_en_shopify | 28 |

## Reduccion

De 5,020 filas por talla a 3,139 por prenda y color (37.5% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
