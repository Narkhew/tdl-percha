# Reporte de calidad de datos · 2026-12-19

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 61,876 | 48,075 |
| Celdas vacias (promedio por columna) | 12.1% | 6.8% |
| Precio de lista vacio | 22,293 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 3,258 |
| Tallas reescritas a la forma normalizada | 0 | 37,067 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 48,075 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 48,075 filas por talla a 32,936 por prenda y color (31.5% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
