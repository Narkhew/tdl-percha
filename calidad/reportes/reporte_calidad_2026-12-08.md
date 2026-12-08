# Reporte de calidad de datos · 2026-12-08

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 24,056 | 16,160 |
| Celdas vacias (promedio por columna) | 12.6% | 6.0% |
| Precio de lista vacio | 11,752 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 601 |
| Tallas reescritas a la forma normalizada | 0 | 12,956 |
| Registros en cuarentena | 0 | 7,896 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 16,160 | 7,896 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 7896 |

## Reduccion

De 16,160 filas por talla a 9,871 por prenda y color (38.9% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
