"""Liverpool (liverpool.com.mx): fuente evaluada y fuera de la captura diaria.

El 15 y el 18 de noviembre de 2026 el sitio respondio "Access Denied" (HTTP 403) a robots.txt y a la
busqueda desde servidores en la nube. Con robots.txt inaccesible el ExtractorEtico no captura nada,
asi que Liverpool no esta registrada en FUENTES. Este modulo deja la prueba reproducible:

    python -m extractores.liverpool
"""

from __future__ import annotations

from extractores.base import ExtractorEtico

URL_PRUEBA = "https://www.liverpool.com.mx/tienda?s=playera+hombre"


def probar() -> str:
    ex = ExtractorEtico()
    try:
        ex.get(URL_PRUEBA)
    except PermissionError as e:
        return f"bloqueada por robots.txt o sin acceso: {e}"
    except Exception as e:  # noqa: BLE001
        return f"falla: {type(e).__name__}: {e}"
    return "accesible"


if __name__ == "__main__":
    print(probar())
