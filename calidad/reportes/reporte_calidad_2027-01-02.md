# Reporte de calidad de datos · 2027-01-02

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 110,026 | 86,063 |
| Celdas vacias (promedio por columna) | 11.9% | 6.7% |
| Precio de lista vacio | 39,047 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 7,064 |
| Tallas reescritas a la forma normalizada | 0 | 65,414 |
| Registros en cuarentena | 0 | 23,963 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 86,063 | 23,963 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 23963 |

## Reduccion

De 86,063 filas por talla a 58,472 por prenda y color (32.1% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
