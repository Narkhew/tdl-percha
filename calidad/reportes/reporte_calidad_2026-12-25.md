# Reporte de calidad de datos · 2026-12-25

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 82,672 | 68,871 |
| Celdas vacias (promedio por columna) | 11.6% | 6.9% |
| Precio de lista vacio | 25,109 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 5,285 |
| Tallas reescritas a la forma normalizada | 0 | 44,052 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 68,871 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 68,871 filas por talla a 48,376 por prenda y color (29.8% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
