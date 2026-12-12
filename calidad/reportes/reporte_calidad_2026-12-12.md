# Reporte de calidad de datos · 2026-12-12

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 39,872 | 29,173 |
| Celdas vacias (promedio por columna) | 12.4% | 6.5% |
| Precio de lista vacio | 16,407 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 1,047 |
| Tallas reescritas a la forma normalizada | 0 | 23,219 |
| Registros en cuarentena | 0 | 10,699 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 29,173 | 10,699 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 10699 |

## Reduccion

De 29,173 filas por talla a 19,349 por prenda y color (33.7% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
