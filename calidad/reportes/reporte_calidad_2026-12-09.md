# Reporte de calidad de datos · 2026-12-09

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 28,019 | 19,273 |
| Celdas vacias (promedio por columna) | 12.6% | 6.1% |
| Precio de lista vacio | 13,062 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 710 |
| Tallas reescritas a la forma normalizada | 0 | 14,949 |
| Registros en cuarentena | 0 | 8,746 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 19,273 | 8,746 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 8746 |

## Reduccion

De 19,273 filas por talla a 12,101 por prenda y color (37.2% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
