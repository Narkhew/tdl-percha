# Reporte de calidad de datos · 2026-12-30

Generado por `python -m pipeline.correr`. Compara los datos antes y despues de la limpieza.

## Catalogo de las tiendas

| Medida | Antes (plata sin tratar) | Despues (oro) |
|---|---|---|
| Filas | 99,786 | 79,678 |
| Celdas vacias (promedio por columna) | 11.8% | 6.8% |
| Precio de lista vacio | 33,776 | 0 |
| Atipicos marcados (IQR, z robusto, Isolation Forest) | 0 | 6,321 |
| Tallas reescritas a la forma normalizada | 0 | 57,408 |
| Registros en cuarentena | 0 | 20,108 |

## Puerta de calidad

| Tabla | Pasan | Cuarentena |
|---|---|---|
| catalogo | 79,678 | 20,108 |
| ventas_mercado | 828 | 0 |
| tiendas_ropa_colima | 1,367 | 0 |

### Motivos en catalogo

| Motivo | Registros |
|---|---|
| descuento_pct: not_nullable; precio_actual: not_nullable; precio_actual<=precio_lista; precio_lista: not_nullable | 20108 |

## Reduccion

De 79,678 filas por talla a 54,748 por prenda y color (31.3% menos). Se pierde: la disponibilidad de cada talla por separado (queda en catalogo_diario para la curva de tallas).
