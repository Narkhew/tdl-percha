# Reporte de calidad de datos · 2026-12-31

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 103,207 | 81,811 |
| Celdas vacias (promedio por columna) | 11.9% | 6.7% |
| Precio de lista vacio | 35,536 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 6,620 |
| Tallas reescritas a la forma normalizada | 0 | 59,786 |
| Registros en cuarentena | 0 | 21,396 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 81,811 | 21,396 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 21396 |

## Reduccion

De 81,811 filas por talla a 55,994 por prenda y color (31.6% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
