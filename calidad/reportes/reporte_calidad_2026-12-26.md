# Reporte de calidad de datos · 2026-12-26

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 86,100 | 71,052 |
| Celdas vacias (promedio por columna) | 11.7% | 6.9% |
| Precio de lista vacio | 26,828 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 5,497 |
| Tallas reescritas a la forma normalizada | 0 | 46,263 |
| Registros en cuarentena | 0 | 15,048 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 71,052 | 15,048 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 15048 |

## Reduccion

De 71,052 filas por talla a 49,670 por prenda y color (30.1% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
