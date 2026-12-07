# Reporte de calidad de datos · 2026-12-07

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 20,132 | 13,070 |
| Celdas vacias (promedio por columna) | 12.7% | 5.7% |
| Precio de lista vacio | 10,458 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 659 |
| Tallas reescritas a la forma normalizada | 0 | 11,057 |
| Registros en cuarentena | 0 | 7,062 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 13,070 | 7,062 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 7062 |

## Reduccion

De 13,070 filas por talla a 7,660 por prenda y color (41.4% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
