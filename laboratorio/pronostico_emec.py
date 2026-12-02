"""E1 · Analisis Estadistico: pronostico de las ventas de ropa (INEGI EMEC, rama 4632).

Uso:  python -m laboratorio.pronostico_emec
Lee data/oro/ventas_mercado.parquet y deja graficas y resultados en laboratorio/salidas/e1/.
Pasos (rubrica E1): caracterizacion, descomposicion, Dickey-Fuller, ACF/PACF, correlacion cruzada,
cuatro modelos, seleccion por error en datos de prueba, residuos (Ljung-Box) y pronostico con intervalo.
"""

from __future__ import annotations

import itertools
import json
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf  # noqa: E402
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch  # noqa: E402
from statsmodels.tsa.holtwinters import ExponentialSmoothing, SimpleExpSmoothing  # noqa: E402
from statsmodels.tsa.seasonal import seasonal_decompose  # noqa: E402
from statsmodels.tsa.statespace.sarimax import SARIMAX  # noqa: E402
from statsmodels.tsa.stattools import adfuller, ccf  # noqa: E402

warnings.filterwarnings("ignore")
RAIZ = Path(__file__).resolve().parents[1]
SALIDAS = RAIZ / "laboratorio" / "salidas" / "e1"
PRUEBA = 12  # ultimos meses que el modelo no ve
HORIZONTE = 6
GRIS, AZUL = "#8a8a8a", "#1f5fbf"


def cargar() -> tuple[pd.Series, pd.Series]:
    m = pd.read_parquet(RAIZ / "data" / "oro" / "ventas_mercado.parquet")
    serie = lambda act, reg: (  # noqa: E731
        m[(m.actividad == act) & (m.region == reg)].set_index("mes")["indice_ingresos"].asfreq("MS")
    )
    return serie("4632", "Nacional"), serie("46", "Colima")


def covid(indice: pd.DatetimeIndex) -> pd.Series:
    """Variable de intervencion: cierre de comercios no esenciales (abril a junio de 2020)."""
    return pd.Series(((indice >= "2020-04-01") & (indice <= "2020-06-01")).astype(float), index=indice, name="covid")


def caracterizar(y: pd.Series) -> dict:
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(y.index, y, color=GRIS, lw=1, label="Índice mensual")
    ax.plot(y.index, y.rolling(12, center=True).mean(), color=AZUL, lw=2, label="Tendencia (media móvil de 12 meses)")
    ax.axvspan(
        pd.Timestamp("2020-04-01"), pd.Timestamp("2020-06-30"), color="#f2c4c4", alpha=0.6, label="Cierre por COVID"
    )
    ax.set_title("Ventas de ropa en México (INEGI EMEC, rama 4632), base 2018 = 100")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(SALIDAS / "01_serie.png", dpi=130)
    plt.close(fig)
    anual = y.groupby(y.index.year).agg(["mean", "min", "max"])
    anual["amplitud"] = anual["max"] - anual["min"]
    completos = anual.loc[2008:2024].drop(index=2020)
    r = stats.pearsonr(completos["mean"], completos["amplitud"])
    return {
        "periodos": int(len(y)),
        "inicio": str(y.index.min().date()),
        "fin": str(y.index.max().date()),
        "minimo": {"mes": str(y.idxmin().date()), "valor": round(float(y.min()), 1)},
        "maximo": {"mes": str(y.idxmax().date()), "valor": round(float(y.max()), 1)},
        "promedio_anual": {int(k): round(float(v), 1) for k, v in anual["mean"].items()},
        "corr_nivel_amplitud": {"r": round(float(r.statistic), 3), "p": round(float(r.pvalue), 4)},
        # si la estacionalidad es multiplicativa, la amplitud relativa (amplitud / nivel) es mas estable que la absoluta
        "cv_amplitud_absoluta": round(float(completos["amplitud"].std() / completos["amplitud"].mean()), 3),
        "cv_amplitud_relativa": round(
            float(
                (completos["amplitud"] / completos["mean"]).std() / (completos["amplitud"] / completos["mean"]).mean()
            ),
            3,
        ),
    }


def descomponer(y: pd.Series) -> dict:
    res = {}
    for modelo in ["multiplicative"]:
        d = seasonal_decompose(y, model=modelo, period=12)
        if modelo == "multiplicative":
            fig = d.plot()
            fig.set_size_inches(11, 7)
            fig.suptitle("Descomposición multiplicativa", y=1.0)
            fig.tight_layout()
            fig.savefig(SALIDAS / "02_descomposicion.png", dpi=130)
            plt.close(fig)
            estacional = d.seasonal.groupby(d.seasonal.index.month).mean()
            res["indice_estacional"] = {int(k): round(float(v), 3) for k, v in estacional.items()}
    return res


def estacionariedad(y: pd.Series) -> dict:
    ly = np.log(y)
    pruebas = {
        "log": ly,
        "diferencia_1": ly.diff(),
        "diferencia_12": ly.diff(12),
        "diferencia_1_y_12": ly.diff().diff(12),
    }
    out = {}
    for nombre, s in pruebas.items():
        estad, p, rezagos, *_ = adfuller(s.dropna(), autolag="AIC")
        out[nombre] = {"adf": round(float(estad), 3), "p": round(float(p), 4), "rezagos": int(rezagos)}
    z = ly.diff().diff(12).dropna()
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    plot_acf(z, lags=36, ax=ax[0], color=AZUL)
    plot_pacf(z, lags=36, ax=ax[1], color=AZUL, method="ywm")
    ax[0].set_title("ACF de log(y) con diferencia 1 y 12")
    ax[1].set_title("PACF de log(y) con diferencia 1 y 12")
    fig.tight_layout()
    fig.savefig(SALIDAS / "03_acf_pacf.png", dpi=130)
    plt.close(fig)
    limite = 1.96 / np.sqrt(len(z))
    acf_v = pd.Series([z.autocorr(k) for k in range(1, 37)], index=range(1, 37))
    out["acf_significativos"] = [int(k) for k, v in acf_v.items() if abs(v) > limite]
    out["limite_95"] = round(float(limite), 3)
    return out


def correlacion_cruzada(y: pd.Series, x: pd.Series) -> dict:
    """Ventas de ropa nacionales contra el comercio al por menor de Colima (cambio anual del logaritmo)."""
    a = np.log(y).diff(12).dropna()
    b = np.log(x).diff(12).dropna()
    a, b = a.align(b, join="inner")
    valores = {}
    for k in range(-6, 7):
        valores[k] = float(a.corr(b.shift(k)))
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.bar(list(valores), list(valores.values()), color=[AZUL if k == 0 else GRIS for k in valores])
    ax.axhline(1.96 / np.sqrt(len(a)), ls="--", color="k", lw=0.8)
    ax.axhline(-1.96 / np.sqrt(len(a)), ls="--", color="k", lw=0.8)
    ax.set_xlabel("Rezago k (Colima desplazada k meses)")
    ax.set_title("Correlación cruzada: ropa nacional vs. comercio de Colima")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(SALIDAS / "04_correlacion_cruzada.png", dpi=130)
    plt.close(fig)
    _ = ccf  # disponible para el notebook
    mejor = max(valores, key=lambda k: abs(valores[k]))
    return {
        "por_rezago": {k: round(v, 3) for k, v in valores.items()},
        "rezago_max": int(mejor),
        "corr_max": round(valores[mejor], 3),
        "n": int(len(a)),
    }


def errores(real: pd.Series, pred: pd.Series) -> dict:
    e = real - pred
    return {
        "MAE": round(float(e.abs().mean()), 2),
        "RMSE": round(float(np.sqrt((e**2).mean())), 2),
        "MAPE": round(float((e.abs() / real).mean() * 100), 2),
    }


def elegir_sarima(ly: pd.Series, exog: pd.Series) -> tuple[tuple, tuple, float, pd.DataFrame]:
    filas = []
    for p, q, P, Q in itertools.product(range(3), range(3), range(2), range(2)):
        try:
            r = SARIMAX(ly, exog=exog, order=(p, 1, q), seasonal_order=(P, 1, Q, 12)).fit(disp=False)
            filas.append({"p": p, "d": 1, "q": q, "P": P, "D": 1, "Q": Q, "AIC": round(float(r.aic), 2)})
        except Exception:  # noqa: BLE001 - combinaciones que no convergen se omiten
            continue
    tabla = pd.DataFrame(filas).sort_values("AIC").reset_index(drop=True)
    m = tabla.iloc[0]
    return (int(m.p), 1, int(m.q)), (int(m.P), 1, int(m.Q), 12), float(m.AIC), tabla


def ajustar(entrena: pd.Series, h: int) -> dict:
    """Ajusta los cuatro modelos y regresa sus pronosticos (en la escala del indice)."""
    ly = np.log(entrena)
    futuro = pd.date_range(entrena.index[-1] + pd.offsets.MonthBegin(), periods=h, freq="MS")
    ses = SimpleExpSmoothing(entrena, initialization_method="estimated").fit()
    holt = ExponentialSmoothing(entrena, trend="add", initialization_method="estimated").fit()
    hw = ExponentialSmoothing(
        entrena, trend="add", seasonal="mul", seasonal_periods=12, initialization_method="estimated"
    ).fit()
    orden, estacional, aic, tabla = elegir_sarima(ly, covid(ly.index))
    sar = SARIMAX(ly, exog=covid(ly.index), order=orden, seasonal_order=estacional).fit(disp=False)
    fc = sar.get_forecast(h, exog=covid(futuro))
    return {
        "Suavizamiento simple": (ses.forecast(h), {"alpha": round(float(ses.params["smoothing_level"]), 3)}),
        "Holt": (
            holt.forecast(h),
            {
                "alpha": round(float(holt.params["smoothing_level"]), 3),
                "beta": round(float(holt.params["smoothing_trend"]), 3),
            },
        ),
        "Holt-Winters multiplicativo": (
            hw.forecast(h),
            {
                "alpha": round(float(hw.params["smoothing_level"]), 3),
                "beta": round(float(hw.params["smoothing_trend"]), 3),
                "gamma": round(float(hw.params["smoothing_seasonal"]), 3),
            },
        ),
        "SARIMA": (np.exp(fc.predicted_mean), {"orden": orden, "estacional": estacional, "AIC": round(aic, 2)}),
        "_tabla_aic": tabla,
        "_sarima": sar,
        "_hw": hw,
    }


def residuos(modelo_nombre: str, res) -> dict:
    if modelo_nombre == "SARIMA":
        r = res["_sarima"].resid.iloc[13:]
    else:
        r = res["_hw"].resid if modelo_nombre == "Holt-Winters multiplicativo" else None
    if r is None:
        return {}
    lb = acorr_ljungbox(r, lags=[12, 24], return_df=True)
    arch = het_arch(r.dropna(), nlags=12)
    mitad = len(r) // 2
    lev = stats.levene(r.iloc[:mitad], r.iloc[mitad:])
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.4))
    ax[0].plot(r.index, r, color=GRIS, lw=0.9)
    ax[0].axhline(0, color="k", lw=0.7)
    ax[0].set_title(f"Residuos de {modelo_nombre}")
    stats.probplot(r.dropna(), dist="norm", plot=ax[1])
    ax[1].set_title("Q-Q normal de los residuos")
    fig.tight_layout()
    fig.savefig(SALIDAS / "06_residuos.png", dpi=130)
    plt.close(fig)
    sin_pandemia = r[(r.index < "2020-01-01") | (r.index >= "2022-01-01")]
    antes, despues = r[r.index < "2020-01-01"], r[r.index >= "2022-01-01"]
    return {
        "ljung_box": {int(k): round(float(v), 4) for k, v in lb["lb_pvalue"].items()},
        "arch_p": round(float(arch[1]), 4),
        "levene_mitades_p": round(float(lev.pvalue), 4),
        "arch_sin_2020_2021_p": round(float(het_arch(sin_pandemia, nlags=12)[1]), 4),
        "levene_2009_2019_vs_2022_2025_p": round(float(stats.levene(antes, despues).pvalue), 4),
        "desv_residuo": {
            "2009-2019": round(float(antes.std()), 4),
            "2020-2021": round(float(r[(r.index >= "2020-01-01") & (r.index < "2022-01-01")].std()), 4),
            "2022-2025": round(float(despues.std()), 4),
        },
    }


def main() -> dict:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    y, x = cargar()
    out = {"serie": "INEGI EMEC rama 4632, nacional, indice de ingresos base 2018 = 100"}
    out["caracterizacion"] = caracterizar(y)
    out["descomposicion"] = descomponer(y)
    out["estacionariedad"] = estacionariedad(y)
    out["correlacion_cruzada"] = correlacion_cruzada(y, x)

    entrena, prueba = y.iloc[:-PRUEBA], y.iloc[-PRUEBA:]
    res = ajustar(entrena, PRUEBA)
    comparacion = {
        n: {**errores(prueba, pd.Series(np.asarray(v[0]), index=prueba.index)), "parametros": v[1]}
        for n, v in res.items()
        if not n.startswith("_")
    }
    ganador = min(comparacion, key=lambda n: comparacion[n]["MAPE"])
    out["prueba"] = {
        "meses": f"{prueba.index[0].date()} a {prueba.index[-1].date()}",
        "modelos": comparacion,
        "ganador": ganador,
    }
    res["_tabla_aic"].head(10).to_csv(SALIDAS / "sarima_aic_top10.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(y.loc["2021":].index, y.loc["2021":], color="k", lw=1.4, label="Real")
    for (n, v), c in zip(
        [(n, v) for n, v in res.items() if not n.startswith("_")], ["#c9c9c9", "#a0a0a0", "#5b8bd6", AZUL], strict=True
    ):
        ax.plot(
            prueba.index,
            np.asarray(v[0]),
            lw=2 if n == ganador else 1.2,
            color=c,
            label=f"{n} (MAPE {comparacion[n]['MAPE']}%)",
        )
    ax.axvline(prueba.index[0], ls=":", color="k")
    ax.set_title("Los 12 meses de prueba: qué modelo se acercó más")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(SALIDAS / "05_prueba_modelos.png", dpi=130)
    plt.close(fig)

    # modelo ganador reentrenado con toda la serie
    total = ajustar(y, HORIZONTE)
    out["residuos"] = residuos(ganador, total)
    futuro = pd.date_range(y.index[-1] + pd.offsets.MonthBegin(), periods=HORIZONTE, freq="MS")
    if ganador == "SARIMA":
        fc = total["_sarima"].get_forecast(HORIZONTE, exog=covid(futuro))
        media = np.exp(fc.predicted_mean)
        ic = np.exp(fc.conf_int(alpha=0.05))
        bajo, alto = ic.iloc[:, 0], ic.iloc[:, 1]
    else:
        media = pd.Series(np.asarray(total[ganador][0]), index=futuro)
        sim = total["_hw"].simulate(HORIZONTE, repetitions=2000, error="mul", random_state=42)
        bajo, alto = sim.quantile(0.025, axis=1), sim.quantile(0.975, axis=1)
    tabla = pd.DataFrame(
        {
            "mes": futuro.strftime("%Y-%m"),
            "pronostico": np.round(np.asarray(media), 1),
            "bajo_95": np.round(np.asarray(bajo), 1),
            "alto_95": np.round(np.asarray(alto), 1),
        }
    )
    mismo_mes = [float(y.loc[f"{int(m[:4]) - 1}{m[4:]}-01"]) for m in tabla["mes"]]
    tabla["mismo_mes_anio_anterior"] = np.round(mismo_mes, 1)
    tabla["cambio_anual_pct"] = np.round((tabla["pronostico"] / tabla["mismo_mes_anio_anterior"] - 1) * 100, 1)
    tabla.to_csv(SALIDAS / "pronostico.csv", index=False)
    out["pronostico"] = tabla.to_dict("records")

    fig, ax = plt.subplots(figsize=(11, 4))
    hist = y.loc["2022":]
    ax.plot(hist.index, hist, color="k", lw=1.3, label="Real")
    ax.plot(futuro, np.asarray(media), color=AZUL, lw=2, label=f"Pronóstico ({ganador})")
    ax.fill_between(futuro, np.asarray(bajo), np.asarray(alto), color=AZUL, alpha=0.18, label="Intervalo de 95%")
    ax.set_title("Pronóstico a 6 meses de las ventas de ropa (índice base 2018 = 100)")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(SALIDAS / "07_pronostico.png", dpi=130)
    plt.close(fig)

    (SALIDAS / "resultados_e1.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, default=str), encoding="utf-8"
    )
    return out


if __name__ == "__main__":
    r = main()
    print(
        json.dumps({k: r[k] for k in ["prueba", "residuos", "pronostico"]}, indent=2, ensure_ascii=False, default=str)
    )
