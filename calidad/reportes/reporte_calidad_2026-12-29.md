# Reporte de calidad de datos · 2026-12-29

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 96,357 | 77,538 |
| Celdas vacias (promedio por columna) | 11.8% | 6.8% |
| Precio de lista vacio | 32,015 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 6,386 |
| Tallas reescritas a la forma normalizada | 0 | 54,571 |
| Registros en cuarentena | 0 | 18,819 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 77,538 | 18,819 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 18819 |

## Reduccion

De 77,538 filas por talla a 53,495 por prenda y color (31.0% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
