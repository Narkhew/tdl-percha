"""E2 · Experimento factorial (ruta ingenieria) sobre la carga de ventas de Percha.

Uso:  python -m laboratorio.experimento.experimento
Pregunta: que combinacion de formato, tamano, validacion y motor carga las ventas mas rapido sin dejar pasar errores.
Respuestas: segundos de carga + validacion (log10 para el ANOVA) y % de errores sembrados detectados.
Partes:
  A. Factorial 2^3 (formato x tamano x validacion; motor pandas) con 3 replicas como bloques y orden aleatorio.
  B. Dos factores con interaccion: tamano (1, 2, 3 anios) x validacion, 3 replicas, ANOVA de dos vias.
  C. 2^4 completo (se agrega motor) contra 2^(4-1) con D = ABC: matrices, alias, ahorro y efectos estimados.
  D. Corrida de confirmacion de la combinacion optima.
Todo corre contra archivos locales: nunca se toca un sitio ajeno.
"""

from __future__ import annotations

import itertools
import json
import platform
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.stats.anova import anova_lm  # noqa: E402

from laboratorio.experimento.carga import cargar  # noqa: E402
from laboratorio.experimento.ventas_simuladas import escribir, generar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SALIDAS = RAIZ / "laboratorio" / "salidas" / "e2"
ARCHIVOS = RAIZ / "laboratorio" / "experimento" / "archivos"  # se regeneran; no se suben al repositorio
SEMILLA = 2026
NIVELES = {
    "formato": ["csv", "xlsx"],
    "anios": [1, 2],
    "validacion": ["pandera", "reglas"],
    "motor": ["pandas", "duckdb"],
}


def preparar() -> tuple[dict, dict]:
    rutas, esperadas = {}, {}
    for anios in [1, 2, 3]:
        df, err = generar(anios)
        rutas[anios] = escribir(df, ARCHIVOS, f"ventas_{anios}_anios")
        esperadas[anios] = set(err.index[err != ""])
    return rutas, esperadas


def correr(plan: pd.DataFrame, rutas: dict, esperadas: dict) -> pd.DataFrame:
    filas = []
    for orden, r in enumerate(plan.itertuples(index=False), start=1):
        seg, malas = cargar(rutas[r.anios][r.formato], r.motor, r.validacion)
        esp = esperadas[r.anios]
        filas.append(
            {
                **r._asdict(),
                "orden": orden,
                "segundos": seg,
                "log_seg": np.log10(seg),
                "detectados_pct": 100 * len(malas & esp) / len(esp),
                "falsos_positivos": len(malas - esp),
            }
        )
    return pd.DataFrame(filas)


def plan_aleatorio(tratamientos: pd.DataFrame, replicas: int, rng) -> pd.DataFrame:
    """Cada replica es un bloque; dentro del bloque, el orden de los tratamientos se sortea."""
    bloques = []
    for b in range(1, replicas + 1):
        t = tratamientos.sample(frac=1, random_state=int(rng.integers(0, 1_000_000))).assign(bloque=b)
        bloques.append(t)
    return pd.concat(bloques, ignore_index=True)


def codificar(df: pd.DataFrame, factores: list[str]) -> pd.DataFrame:
    """-1 / +1 para cada factor (el primer nivel de NIVELES es -1)."""
    out = df.copy()
    for f in factores:
        out[f[0].upper()] = np.where(out[f] == NIVELES[f][0], -1, 1)
    return out


def efectos(df: pd.DataFrame, columnas: list[str]) -> dict:
    """Efecto = promedio en +1 menos promedio en -1, sobre log10(segundos)."""
    res = {}
    for k in range(1, len(columnas) + 1):
        for combo in itertools.combinations(columnas, k):
            signo = np.prod([df[c] for c in combo], axis=0)
            res["".join(combo)] = round(
                float(df.loc[signo == 1, "log_seg"].mean() - df.loc[signo == -1, "log_seg"].mean()), 4
            )
    return res


def grafica_interaccion(df, x, traza, titulo, archivo):
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    for nivel, g in df.groupby(traza):
        m = g.groupby(x)["segundos"].mean()
        ax.plot([str(v) for v in m.index], m.values, marker="o", label=f"{traza} = {nivel}")
    ax.set_ylabel("segundos (promedio)")
    ax.set_xlabel(x)
    ax.set_title(titulo, fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(SALIDAS / archivo, dpi=130)
    plt.close(fig)


def main() -> dict:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEMILLA)
    rutas, esperadas = preparar()
    for motor in ["pandas", "duckdb"]:  # calentamiento: importaciones y extension excel de DuckDB
        cargar(rutas[1]["xlsx"], motor, "pandera")
    out = {"maquina": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}"}

    # ---------------- A. 2^3 con bloques
    trat = pd.DataFrame(
        list(itertools.product(NIVELES["formato"], NIVELES["anios"], NIVELES["validacion"])),
        columns=["formato", "anios", "validacion"],
    ).assign(motor="pandas")
    a = correr(plan_aleatorio(trat, 3, rng), rutas, esperadas)
    a.to_csv(SALIDAS / "a_factorial_2x2x2.csv", index=False)
    mod_a = smf.ols("log_seg ~ C(bloque) + C(formato) * C(anios) * C(validacion)", data=a).fit()
    tabla_a = anova_lm(mod_a, typ=2)
    tabla_a.round(5).to_csv(SALIDAS / "a_anova.csv")
    res_a = mod_a.resid
    out["A"] = {
        "corridas": len(a),
        "anova": tabla_a.round(5).reset_index().to_dict("records"),
        "shapiro_residuos_p": round(float(stats.shapiro(res_a).pvalue), 4),
        "levene_por_tratamiento_p": round(
            float(stats.levene(*[g["log_seg"] for _, g in a.groupby(["formato", "anios", "validacion"])]).pvalue), 4
        ),
        "promedios": a.groupby(["formato", "anios", "validacion"])["segundos"]
        .mean()
        .round(4)
        .reset_index()
        .to_dict("records"),
        "deteccion_min_pct": round(float(a["detectados_pct"].min()), 2),
        "falsos_positivos_max": int(a["falsos_positivos"].max()),
        "efectos_log10": efectos(codificar(a, ["formato", "anios", "validacion"]), ["F", "A", "V"]),
    }
    grafica_interaccion(
        a, "formato", "validacion", "Formato x validación (2^3)", "a_interaccion_formato_validacion.png"
    )
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for i, f in enumerate(["formato", "anios", "validacion"]):
        m = a.groupby(f)["segundos"].mean()
        ax[i].plot([str(v) for v in m.index], m.values, marker="o", color="#1f5fbf")
        ax[i].set_title(f"Efecto principal: {f}", fontsize=10)
        ax[i].spines[["top", "right"]].set_visible(False)
    ax[0].set_ylabel("segundos (promedio)")
    fig.tight_layout()
    fig.savefig(SALIDAS / "a_efectos_principales.png", dpi=130)
    plt.close(fig)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    ax[0].scatter(mod_a.fittedvalues, res_a, color="#8a8a8a")
    ax[0].axhline(0, color="k", lw=0.7)
    ax[0].set_title("Residuos vs ajustados", fontsize=10)
    stats.probplot(res_a, dist="norm", plot=ax[1])
    ax[1].set_title("Q-Q normal de residuos", fontsize=10)
    fig.tight_layout()
    fig.savefig(SALIDAS / "a_residuos.png", dpi=130)
    plt.close(fig)

    # ---------------- B. tamano (3 niveles) x validacion
    trat_b = pd.DataFrame(list(itertools.product([1, 2, 3], NIVELES["validacion"])), columns=["anios", "validacion"])
    trat_b = trat_b.assign(formato="csv", motor="pandas")
    b = correr(plan_aleatorio(trat_b, 3, rng), rutas, esperadas)
    b.to_csv(SALIDAS / "b_dos_factores.csv", index=False)
    mod_b = smf.ols("log_seg ~ C(anios) * C(validacion)", data=b).fit()
    tabla_b = anova_lm(mod_b, typ=2)
    tabla_b.round(5).to_csv(SALIDAS / "b_anova.csv")
    out["B"] = {
        "corridas": len(b),
        "anova": tabla_b.round(5).reset_index().to_dict("records"),
        "promedios": b.groupby(["anios", "validacion"])["segundos"].mean().round(4).reset_index().to_dict("records"),
        "shapiro_residuos_p": round(float(stats.shapiro(mod_b.resid).pvalue), 4),
    }
    grafica_interaccion(b, "anios", "validacion", "Tamaño (años) x validación", "b_interaccion.png")

    # ---------------- C. 2^4 completo vs 2^(4-1) con D = ABC
    trat_c = pd.DataFrame(
        list(itertools.product(*[NIVELES[f] for f in ["formato", "anios", "validacion", "motor"]])),
        columns=["formato", "anios", "validacion", "motor"],
    )
    completo = codificar(
        correr(plan_aleatorio(trat_c, 2, rng), rutas, esperadas), ["formato", "anios", "validacion", "motor"]
    )
    completo.to_csv(SALIDAS / "c_completo_2a4.csv", index=False)
    matriz = codificar(trat_c, ["formato", "anios", "validacion", "motor"])[["F", "A", "V", "M"]]
    matriz.to_csv(SALIDAS / "c_matriz_2a4.csv", index=False)
    fraccion = matriz[matriz["M"] == matriz["F"] * matriz["A"] * matriz["V"]]
    fraccion.to_csv(SALIDAS / "c_matriz_2a4-1.csv", index=False)
    trat_f = trat_c.loc[fraccion.index]
    frac = codificar(
        correr(plan_aleatorio(trat_f, 2, rng), rutas, esperadas), ["formato", "anios", "validacion", "motor"]
    )
    frac.to_csv(SALIDAS / "c_fraccionado_2a4-1.csv", index=False)
    ef_comp = efectos(completo, ["F", "A", "V", "M"])
    ef_frac = efectos(frac, ["F", "A", "V", "M"])
    alias = {"F": "AVM", "A": "FVM", "V": "FAM", "M": "FAV", "FA": "VM", "FV": "AM", "FM": "AV", "I": "FAVM"}
    out["C"] = {
        "generador": "M = F·A·V (relacion de definicion I = FAVM, resolucion IV)",
        "corridas_completo": len(completo),
        "corridas_fraccionado": len(frac),
        "ahorro_pct": round(100 * (1 - len(frac) / len(completo)), 1),
        "alias": alias,
        "efectos_completo": {k: ef_comp[k] for k in ["F", "A", "V", "M", "FA", "FV", "FM", "AV", "AM", "VM"]},
        "efectos_fraccionado": {k: ef_frac[k] for k in ["F", "A", "V", "M", "FA", "FV", "FM"]},
    }
    mod_c = smf.ols("log_seg ~ C(formato) * C(anios) * C(validacion) * C(motor)", data=completo).fit()
    anova_lm(mod_c, typ=2).round(5).to_csv(SALIDAS / "c_anova_completo.csv")

    # ---------------- D. optimo y corrida de confirmacion
    prom = completo.groupby(["formato", "anios", "validacion", "motor"])["segundos"].mean()
    optimo_xlsx = prom.xs(2, level="anios").xs("xlsx", level="formato").idxmin()
    optimo_csv = prom.xs(2, level="anios").xs("csv", level="formato").idxmin()
    conf = []
    for formato, (validacion, motor) in [("csv", optimo_csv), ("xlsx", optimo_xlsx)]:
        for _ in range(5):
            s, m = cargar(rutas[2][formato], motor, validacion)
            conf.append(
                {
                    "formato": formato,
                    "validacion": validacion,
                    "motor": motor,
                    "segundos": s,
                    "detectados_pct": 100 * len(m & esperadas[2]) / len(esperadas[2]),
                }
            )
    conf = pd.DataFrame(conf)
    conf.to_csv(SALIDAS / "d_confirmacion.csv", index=False)
    base = completo[(completo.anios == 2) & (completo.motor == "pandas") & (completo.validacion == "pandera")]
    out["D"] = {
        "optimo_csv": {
            "validacion": optimo_csv[0],
            "motor": optimo_csv[1],
            "pred_seg": round(float(prom[("csv", 2, *optimo_csv)]), 4),
        },
        "optimo_xlsx": {
            "validacion": optimo_xlsx[0],
            "motor": optimo_xlsx[1],
            "pred_seg": round(float(prom[("xlsx", 2, *optimo_xlsx)]), 4),
        },
        "confirmacion": conf.groupby(["formato", "validacion", "motor"])
        .agg(media=("segundos", "mean"), desv=("segundos", "std"), deteccion=("detectados_pct", "min"))
        .round(4)
        .reset_index()
        .to_dict("records"),
        "linea_base_pandas_pandera_2anios": base.groupby("formato")["segundos"].mean().round(4).to_dict(),
    }
    (SALIDAS / "resultados_e2.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
    )
    return out


if __name__ == "__main__":
    r = main()
    print(json.dumps(r, indent=1, ensure_ascii=False, default=str)[:6000])
