# Reporte de calidad de datos · 2026-12-18

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 58,368 | 44,567 |
| Celdas vacias (promedio por columna) | 12.2% | 6.7% |
| Precio de lista vacio | 21,829 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 3,131 |
| Tallas reescritas a la forma normalizada | 0 | 34,881 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 44,567 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 44,567 filas por talla a 30,316 por prenda y color (32.0% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
