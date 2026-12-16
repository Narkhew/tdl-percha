# Reporte de calidad de datos · 2026-12-16

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 54,503 | 40,702 |
| Celdas vacias (promedio por columna) | 12.3% | 6.6% |
| Precio de lista vacio | 21,365 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 2,901 |
| Tallas reescritas a la forma normalizada | 0 | 32,731 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 40,702 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 40,702 filas por talla a 27,344 por prenda y color (32.8% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
