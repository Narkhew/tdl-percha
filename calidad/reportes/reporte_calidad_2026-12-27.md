# Reporte de calidad de datos · 2026-12-27

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 89,518 | 73,222 |
| Celdas vacias (promedio por columna) | 11.7% | 6.9% |
| Precio de lista vacio | 28,548 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 5,806 |
| Tallas reescritas a la forma normalizada | 0 | 49,544 |
| Registros en cuarentena | 0 | 16,296 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 73,222 | 16,296 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 16296 |

## Reduccion

De 73,222 filas por talla a 50,953 por prenda y color (30.4% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
