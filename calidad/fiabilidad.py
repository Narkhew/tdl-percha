"""Fiabilidad y disponibilidad medidas con la bitacora de captura (E1, Calidad).

Uso:  python -m calidad.fiabilidad [--desde AAAA-MM-DD] [--hasta AAAA-MM-DD]
Escribe calidad/fiabilidad.md. Definiciones (por fuente):
  - ejecucion programada: un dia del periodo en que la captura debia correr (diarias: todos los dias)
  - falla: ejecucion con estado 'falla' o 'vacio', o dia programado sin ejecucion
  - MTBF = horas de operacion del periodo / numero de fallas
  - MTTR = horas promedio desde una falla hasta la siguiente ejecucion exitosa
  - Disponibilidad A = MTBF / (MTBF + MTTR); sin fallas, A = 100%
  - Tasa de exito = dias con al menos una ejecucion ok / dias programados (objetivo 1 de calidad/objetivos.md)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
BITACORA = RAIZ / "calidad" / "bitacora_captura.csv"
DIARIAS = ["oggi", "generra", "cya"]
META_DISPONIBILIDAD = 95.0
HORA_PROGRAMADA = pd.Timedelta(hours=23, minutes=31)  # cron "31 23 * * *" (17:31 en Colima)


def medir(bitacora: pd.DataFrame, fuente: str, desde: pd.Timestamp, hasta: pd.Timestamp) -> dict:
    b = bitacora[bitacora["fuente"] == fuente].copy()
    b["inicio"] = pd.to_datetime(b["inicio_utc"], utc=True)
    b = b[(b["inicio"] >= desde) & (b["inicio"] < hasta + pd.Timedelta(days=1))].sort_values("inicio")
    dias = pd.date_range(desde, hasta, freq="D", tz="UTC")
    ok_por_dia = b[b["estado"] == "ok"].groupby(b["inicio"].dt.floor("D")).size()
    dias_ok = sum(1 for d in dias if d in ok_por_dia.index)
    # eventos de falla: ejecuciones fallidas + dias programados sin ninguna ejecucion
    fallas = list(b.loc[b["estado"] != "ok", "inicio"])
    con_ejecucion = set(b["inicio"].dt.floor("D"))
    fallas += [d + HORA_PROGRAMADA for d in dias if d not in con_ejecucion]
    fallas = sorted(fallas)
    horas_periodo = len(dias) * 24.0
    reparaciones = []
    for f in fallas:
        siguiente_ok = b[(b["inicio"] > f) & (b["estado"] == "ok")]["inicio"]
        if len(siguiente_ok):
            reparaciones.append((siguiente_ok.iloc[0] - f).total_seconds() / 3600)
    mtbf = horas_periodo / len(fallas) if fallas else None
    mttr = sum(reparaciones) / len(reparaciones) if reparaciones else (0.0 if not fallas else None)
    disponibilidad = 100.0 if not fallas else (100 * mtbf / (mtbf + mttr) if mtbf and mttr is not None else None)
    return {
        "fuente": fuente,
        "dias": len(dias),
        "ejecuciones": len(b),
        "ejecuciones_ok": int((b["estado"] == "ok").sum()),
        "dias_con_ok": dias_ok,
        "tasa_exito_pct": round(100 * dias_ok / len(dias), 1) if len(dias) else None,
        "fallas": len(fallas),
        "mtbf_h": round(mtbf, 1) if mtbf else None,
        "mttr_h": round(mttr, 2) if mttr is not None else None,
        "disponibilidad_pct": round(disponibilidad, 1) if disponibilidad is not None else None,
        "duracion_media_s": round(float(pd.to_numeric(b["duracion_s"], errors="coerce").mean()), 2) if len(b) else None,
    }


def main(argv: list[str] | None = None) -> pd.DataFrame:
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde")
    ap.add_argument("--hasta")
    a = ap.parse_args(argv)
    bit = pd.read_csv(BITACORA, dtype=str)
    inicio = pd.to_datetime(bit["inicio_utc"], utc=True)
    desde = pd.Timestamp(a.desde, tz="UTC") if a.desde else inicio.min().floor("D")
    hasta = pd.Timestamp(a.hasta, tz="UTC") if a.hasta else inicio.max().floor("D")
    tabla = pd.DataFrame([medir(bit, f, desde, hasta) for f in DIARIAS])
    dias = int(tabla["dias"].max())
    aviso = (
        (
            f"**Atencion:** la bitacora cubre {dias} dia(s). La rubrica pide 7 dias o mas; vuelve a correr este script "
            "cuando la captura programada lleve una semana."
        )
        if dias < 7
        else "La bitacora cubre 7 dias o mas."
    )
    lineas = [
        "# Fiabilidad y disponibilidad de la captura",
        "",
        f"Periodo: {desde.date()} a {hasta.date()} · fuente: `calidad/bitacora_captura.csv` · "
        "generado con `python -m calidad.fiabilidad`.",
        "",
        aviso,
        "",
        "| Fuente | Dias | Ejecuciones | OK | Tasa de exito | Fallas | MTBF (h) | MTTR (h) | Disponibilidad | Meta |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in tabla.to_dict("records"):
        cumple = "cumple" if (r["disponibilidad_pct"] or 0) >= META_DISPONIBILIDAD else "no cumple"
        lineas.append(
            f"| {r['fuente']} | {r['dias']} | {r['ejecuciones']} | {r['ejecuciones_ok']} | {r['tasa_exito_pct']}% | "
            f"{r['fallas']} | {r['mtbf_h'] if r['mtbf_h'] else 'sin fallas'} | {r['mttr_h']} | "
            f"{r['disponibilidad_pct']}% | {META_DISPONIBILIDAD:.0f}% ({cumple}) |"
        )
    lineas += ["", "Formula: A = MTBF / (MTBF + MTTR). Un dia programado sin ejecucion cuenta como falla.", ""]
    (RAIZ / "calidad" / "fiabilidad.md").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    return tabla


if __name__ == "__main__":
    main()
