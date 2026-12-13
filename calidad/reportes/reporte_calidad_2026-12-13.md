# Reporte de calidad de datos · 2026-12-13

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 43,826 | 32,462 |
| Celdas vacias (promedio por columna) | 12.4% | 6.6% |
| Precio de lista vacio | 17,536 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 2,337 |
| Tallas reescritas a la forma normalizada | 0 | 25,510 |
| Registros en cuarentena | 0 | 11,364 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 32,462 | 11,364 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 11364 |

## Reduccion

De 32,462 filas por talla a 21,754 por prenda y color (33.0% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
