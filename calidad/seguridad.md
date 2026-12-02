# Seguridad del sistema de información · Percha (E1)

Revisión del 18 de noviembre de 2026. Se repite en cada push con la integración continua (`.github/workflows/ci.yml`).

| Control | Herramienta | Resultado del 18 nov 2026 | Cómo se repite |
|---|---|---|---|
| Secretos en archivos | gitleaks 8.21.2 (`gitleaks dir .`) | Sin hallazgos ("no leaks found") | Paso "Secretos en el historial" de `ci.yml` (revisa todo el historial de git) |
| Vulnerabilidades de dependencias | pip-audit (`pip-audit -r requirements.txt`) | Sin vulnerabilidades conocidas | Paso "Vulnerabilidades de dependencias" de `ci.yml` |
| Tokens con el mínimo permiso | Permisos del workflow | Captura: `contents: write` (solo para subir datos y bitácora). Integración continua: `contents: read` | Encabezado `permissions` de cada workflow |
| Token del INEGI fuera del código | GitHub Secrets | `INEGI_TOKEN` e `INEGI_ID_4632` solo se leen como variables de entorno | `extractores/inegi.py`, función `api_bie_reciente` |
| Respaldo de la capa bronce | `python -m calidad.respaldo` | 16 archivos, 0.8 MB, 0 diferencias al restaurar (SHA-256) | Cada captura sube `respaldos/bronce_<fecha>.zip` como artefacto (90 días) |
| Datos personales | `extractores/inegi.py` | Del DENUE se eliminan teléfono, correo, página web y razón social antes de guardar | `tests/test_bronce_e_inegi.py` |

## Confidencialidad, integridad y disponibilidad

- **Confidencialidad:** el repositorio no guarda contraseñas ni tokens; los catálogos son públicos y el DENUE se guarda sin
  datos de contacto. El archivo de ventas de una tienda cliente nunca se sube al repositorio (`.gitignore` excluye `privado/`).
- **Integridad:** cada fila trae su linaje (`_fuente`, `_url`, `_capturado_utc`, `_ejecucion_id`) y la puerta de calidad
  rechaza lo que no cumple el esquema. Bronce no se edita: solo se agregan capturas nuevas.
- **Disponibilidad:** la captura programada corre todos los días y su disponibilidad se mide en `calidad/fiabilidad.md`;
  el respaldo permite reconstruir bronce si se pierde.
