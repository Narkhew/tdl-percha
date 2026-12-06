# Reporte de calidad de datos · 2026-12-06

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 16,374 | 11,022 |
| Celdas vacias (promedio por columna) | 12.4% | 5.8% |
| Precio de lista vacio | 8,288 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 1,450 |
| Tallas reescritas a la forma normalizada | 0 | 7,796 |
| Registros en cuarentena | 0 | 5,352 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 11,022 | 5,352 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 5352 |

## Reduccion

De 11,022 filas por talla a 6,491 por prenda y color (41.1% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
