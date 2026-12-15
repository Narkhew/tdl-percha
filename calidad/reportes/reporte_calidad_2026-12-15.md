# Reporte de calidad de datos · 2026-12-15

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 50,755 | 36,954 |
| Celdas vacias (promedio por columna) | 12.4% | 6.5% |
| Precio de lista vacio | 20,901 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 2,777 |
| Tallas reescritas a la forma normalizada | 0 | 30,812 |
| Registros en cuarentena | 0 | 13,801 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 36,954 | 13,801 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 13801 |

## Reduccion

De 36,954 filas por talla a 24,482 por prenda y color (33.8% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
