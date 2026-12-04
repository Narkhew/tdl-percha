# Reporte de calidad de datos · 2026-12-04

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 12,609 | 8,965 |
| Celdas vacias (promedio por columna) | 12.0% | 5.9% |
| Precio de lista vacio | 6,120 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 1,933 |
| Tallas reescritas a la forma normalizada | 0 | 5,074 |
| Registros en cuarentena | 0 | 3,644 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 8,965 | 3,644 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 3644 |

## Reduccion

De 8,965 filas por talla a 5,313 por prenda y color (40.7% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
