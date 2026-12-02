"""Archivos de ventas simulados de una tienda de ropa de hombre, con errores sembrados (E2, ruta ingenieria).

Solo sirven para medir la carga y la validacion de Percha (apartados 3 y 4): no se usan como datos de mercado.
El formato es el estandar de Percha: id_ticket, fecha_hora, sku, producto, categoria, talla, color,
coleccion, cantidad, precio_unitario, costo_unitario, existencias.
Cada archivo trae exactamente 2% de filas con un error conocido de uno de seis tipos.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PRENDAS = [  # (producto, categoria, precio, costo, tallas)
    ("Jean slim", "Jeans", 899, 420, ["28", "30", "32", "34", "36", "38"]),
    ("Jean recto", "Jeans", 849, 400, ["30", "32", "34", "36", "38", "40"]),
    ("Playera basica", "Playeras y polos", 249, 95, ["S", "M", "L", "XL"]),
    ("Polo pique", "Playeras y polos", 399, 170, ["S", "M", "L", "XL"]),
    ("Camisa oxford", "Camisas", 599, 260, ["S", "M", "L", "XL"]),
    ("Chamarra mezclilla", "Chamarras y chalecos", 1299, 620, ["M", "L", "XL"]),
    ("Sudadera", "Sueteres y sudaderas", 699, 300, ["S", "M", "L", "XL"]),
    ("Bermuda cargo", "Shorts y bermudas", 499, 210, ["30", "32", "34", "36"]),
]
COLORES = ["Negro", "Azul marino", "Gris", "Blanco", "Caqui", "Olivo"]
PESO_TALLA = {"S": 0.2, "M": 0.35, "L": 0.3, "XL": 0.15}  # la mediana es la que mas se vende (entrevista)
TIPOS_ERROR = ["fecha_invalida", "precio_cero", "cantidad_negativa", "talla_inexistente", "duplicado", "bajo_costo"]
FILAS_POR_ANIO = 12_000  # ~33 tickets diarios, tienda pequena


def generar(anios: int, semilla: int = 7) -> tuple[pd.DataFrame, pd.Series]:
    """Regresa (ventas, tipo_de_error_por_fila) con 2% de filas erroneas."""
    rng = np.random.default_rng(semilla + anios)
    n = FILAS_POR_ANIO * anios
    idx = rng.integers(0, len(PRENDAS), n)
    fechas = pd.Timestamp("2026-11-17") - pd.to_timedelta(rng.integers(0, 365 * anios, n), unit="D")
    fechas += pd.to_timedelta(rng.integers(10 * 60, 21 * 60, n), unit="min")
    filas = []
    for i, k in enumerate(idx):
        producto, categoria, precio, costo, tallas = PRENDAS[k]
        pesos = np.array([PESO_TALLA.get(t, 1.0) for t in tallas])
        talla = tallas[rng.choice(len(tallas), p=pesos / pesos.sum())]
        color = COLORES[rng.integers(0, len(COLORES))]
        filas.append(
            (
                f"T-{i // 2:06d}",
                fechas[i],
                f"{k:02d}-{talla}-{color[:3].upper()}",
                producto,
                categoria,
                talla,
                color,
                "Otono-invierno" if fechas[i].month in (9, 10, 11, 12, 1) else "Primavera-verano",
                int(rng.integers(1, 3)),
                float(precio),
                float(costo),
                int(rng.integers(0, 25)),
            )
        )
    df = pd.DataFrame(
        filas,
        columns=[
            "id_ticket",
            "fecha_hora",
            "sku",
            "producto",
            "categoria",
            "talla",
            "color",
            "coleccion",
            "cantidad",
            "precio_unitario",
            "costo_unitario",
            "existencias",
        ],
    )
    df["fecha_hora"] = df["fecha_hora"].dt.strftime("%Y-%m-%d %H:%M")
    error = pd.Series("", index=df.index)
    malas = rng.choice(n, size=int(n * 0.02), replace=False)
    for j, fila in enumerate(malas):
        tipo = TIPOS_ERROR[j % len(TIPOS_ERROR)]
        error[fila] = tipo
        if tipo == "fecha_invalida":
            df.loc[fila, "fecha_hora"] = "2026-13-40 25:00"
        elif tipo == "precio_cero":
            df.loc[fila, "precio_unitario"] = 0.0
        elif tipo == "cantidad_negativa":
            df.loc[fila, "cantidad"] = -1
        elif tipo == "talla_inexistente":
            df.loc[fila, "talla"] = "XXXL-2"
        elif tipo == "bajo_costo":
            df.loc[fila, "precio_unitario"] = df.loc[fila, "costo_unitario"] * 0.5
    # duplicados: la fila marcada se reemplaza por una copia exacta de la fila anterior (mismo ticket, mismo sku)
    for fila in error[error == "duplicado"].index:
        if fila > 0:
            df.loc[fila] = df.loc[fila - 1]
    return df, error


def escribir(df: pd.DataFrame, carpeta: Path, nombre: str) -> dict[str, Path]:
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = {"csv": carpeta / f"{nombre}.csv", "xlsx": carpeta / f"{nombre}.xlsx"}
    df.to_csv(rutas["csv"], index=False)
    df.to_excel(rutas["xlsx"], index=False)
    return rutas
