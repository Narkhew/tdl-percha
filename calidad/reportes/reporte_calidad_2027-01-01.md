# Reporte de calidad de datos · 2027-01-01

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 106,622 | 83,941 |
| Celdas vacias (promedio por columna) | 11.9% | 6.7% |
| Precio de lista vacio | 37,293 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 6,874 |
| Tallas reescritas a la forma normalizada | 0 | 63,030 |
| Registros en cuarentena | 0 | 22,681 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 83,941 | 22,681 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 22681 |

## Reduccion

De 83,941 filas por talla a 57,237 por prenda y color (31.8% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
