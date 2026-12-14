# Reporte de calidad de datos · 2026-12-14

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 46,788 | 35,131 |
| Celdas vacias (promedio por columna) | 12.2% | 6.6% |
| Precio de lista vacio | 18,293 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 2,506 |
| Tallas reescritas a la forma normalizada | 0 | 26,855 |
| Registros en cuarentena | 0 | 11,657 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 35,131 | 11,657 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 11657 |

## Reduccion

De 35,131 filas por talla a 23,541 por prenda y color (33.0% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
