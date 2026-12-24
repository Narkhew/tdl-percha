# Reporte de calidad de datos · 2026-12-24

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 79,232 | 65,431 |
| Celdas vacias (promedio por columna) | 11.7% | 6.9% |
| Precio de lista vacio | 24,637 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 5,071 |
| Tallas reescritas a la forma normalizada | 0 | 43,124 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 65,431 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 65,431 filas por talla a 45,831 por prenda y color (30.0% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
