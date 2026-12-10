# Reporte de calidad de datos · 2026-12-10

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 31,930 | 22,564 |
| Celdas vacias (promedio por columna) | 12.5% | 6.3% |
| Precio de lista vacio | 14,146 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 897 |
| Tallas reescritas a la forma normalizada | 0 | 17,514 |
| Registros en cuarentena | 0 | 9,366 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 22,564 | 9,366 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 9366 |

## Reduccion

De 22,564 filas por talla a 14,508 por prenda y color (35.7% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
