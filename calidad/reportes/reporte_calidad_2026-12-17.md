# Reporte de calidad de datos · 2026-12-17

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 54,847 | 41,046 |
| Celdas vacias (promedio por columna) | 12.3% | 6.7% |
| Precio de lista vacio | 21,365 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 2,849 |
| Tallas reescritas a la forma normalizada | 0 | 33,046 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 41,046 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 41,046 filas por talla a 27,683 por prenda y color (32.6% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
