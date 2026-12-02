"""Respaldo de la capa bronce y prueba de restauracion (E1, Calidad: seguridad).

Uso:  python -m calidad.respaldo            # crea respaldos/bronce_<fecha>.zip y prueba restaurarlo
El workflow de captura sube el zip como artefacto de GitHub Actions (se conserva 90 dias).
La prueba de restauracion descomprime en una carpeta temporal y compara el SHA-256 de cada archivo.
"""

from __future__ import annotations

import hashlib
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRONCE = RAIZ / "data" / "bronce"
DESTINO = RAIZ / "respaldos"


def _sha(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def respaldar(origen: Path = BRONCE, destino: Path = DESTINO) -> Path:
    destino.mkdir(parents=True, exist_ok=True)
    zip_ruta = destino / f"bronce_{date.today().isoformat()}.zip"
    with zipfile.ZipFile(zip_ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(origen.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(origen))
    return zip_ruta


def probar_restauracion(zip_ruta: Path, origen: Path = BRONCE) -> tuple[int, list[str]]:
    """Restaura en una carpeta temporal; regresa (archivos verificados, archivos con diferencias)."""
    diferencias = []
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(zip_ruta) as z:
        z.extractall(tmp)
        archivos = [f for f in origen.rglob("*") if f.is_file()]
        for f in archivos:
            copia = Path(tmp) / f.relative_to(origen)
            if not copia.exists() or _sha(copia) != _sha(f):
                diferencias.append(str(f.relative_to(origen)))
    return len(archivos), diferencias


if __name__ == "__main__":
    ruta = respaldar()
    n, malos = probar_restauracion(ruta)
    print(
        f"Respaldo {ruta.name}: {n} archivos, {ruta.stat().st_size / 1e6:.1f} MB, "
        f"diferencias al restaurar: {len(malos)}"
    )
    sys.exit(1 if malos else 0)
