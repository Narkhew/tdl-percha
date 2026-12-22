# Reporte de calidad de datos · 2026-12-22

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 72,291 | 58,490 |
| Celdas vacias (promedio por columna) | 11.8% | 6.9% |
| Precio de lista vacio | 23,693 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 4,629 |
| Tallas reescritas a la forma normalizada | 0 | 41,035 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 58,490 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 58,490 filas por talla a 40,680 por prenda y color (30.4% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
