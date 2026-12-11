# Reporte de calidad de datos · 2026-12-11

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 35,906 | 25,873 |
| Celdas vacias (promedio por columna) | 12.4% | 6.4% |
| Precio de lista vacio | 15,277 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 965 |
| Tallas reescritas a la forma normalizada | 0 | 20,365 |
| Registros en cuarentena | 0 | 10,033 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 25,873 | 10,033 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 10033 |

## Reduccion

De 25,873 filas por talla a 16,933 por prenda y color (34.6% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
