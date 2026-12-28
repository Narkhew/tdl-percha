# Reporte de calidad de datos · 2026-12-28

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 92,927 | 75,382 |
| Celdas vacias (promedio por columna) | 11.8% | 6.8% |
| Precio de lista vacio | 30,269 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 6,002 |
| Tallas reescritas a la forma normalizada | 0 | 51,891 |
| Registros en cuarentena | 0 | 17,545 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 75,382 | 17,545 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 17545 |

## Reduccion

De 75,382 filas por talla a 52,226 por prenda y color (30.7% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
