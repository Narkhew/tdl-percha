"""Tablero de Percha (Streamlit). Uso:  streamlit run tablero/app.py

Paginas: Pronostico (E1), Calidad de datos (E1), Catalogo y tallas, Competencia en Colima (E2), Experimento (E2).
Lee solo la capa oro y las salidas del laboratorio; no captura nada.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
ORO = RAIZ / "data" / "oro"
E1 = RAIZ / "laboratorio" / "salidas" / "e1"
E2 = RAIZ / "laboratorio" / "salidas" / "e2"
AZUL, GRIS = "#1f5fbf", "#8a8a8a"
MESES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def mes_texto(fecha) -> str:
    return f"{MESES[fecha.month - 1]} de {fecha.year}"


st.set_page_config(page_title="Percha · ventas de ropa", page_icon=":material/checkroom:", layout="wide")


@st.cache_data
def leer(nombre: str) -> pd.DataFrame:
    ruta = ORO / f"{nombre}.parquet"
    return pd.read_parquet(ruta) if ruta.exists() else pd.DataFrame()


def json_de(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def pagina_pronostico():
    st.title("¿Cuánto se va a vender de ropa?")
    merc = leer("ventas_mercado")
    pron = pd.read_csv(E1 / "pronostico.csv") if (E1 / "pronostico.csv").exists() else pd.DataFrame()
    res = json_de(E1 / "resultados_e1.json")
    if merc.empty or pron.empty:
        st.warning("Falta correr `python -m pipeline.correr` y `python -m laboratorio.pronostico_emec`.")
        return
    y = merc[(merc.actividad == "4632") & (merc.region == "Nacional")].set_index("mes")["indice_ingresos"].loc["2021":]
    mes = pd.to_datetime(pron["mes"])
    cambio = pron["cambio_anual_pct"]
    st.info(
        f"**Para su tienda:** en los próximos 6 meses se espera vender casi lo mismo que el año pasado "
        f"(entre {cambio.min():+.1f}% y {cambio.max():+.1f}%). El mes más fuerte del periodo es "
        f"**{mes_texto(mes[pron['pronostico'].idxmax()])}**. Pida parecido al año pasado y no compre de más."
    )
    fig = go.Figure()
    fig.add_scatter(x=y.index, y=y.values, name="Real", line={"color": "black", "width": 1.5})
    fig.add_scatter(
        x=list(mes) + list(mes[::-1]),
        y=list(pron["alto_95"]) + list(pron["bajo_95"][::-1]),
        fill="toself",
        mode="lines",
        fillcolor="rgba(31,95,191,0.18)",
        line={"width": 0},
        name="Intervalo de 95%",
    )
    fig.add_scatter(x=mes, y=pron["pronostico"], name="Pronóstico", line={"color": AZUL, "width": 3})
    fig.update_layout(
        height=420,
        yaxis_title="Índice de ventas de ropa (2018 = 100)",
        margin={"t": 20},
        legend={"orientation": "h", "y": 1.08},
    )
    st.plotly_chart(fig, use_container_width=True)
    ganador = res.get("prueba", {}).get("ganador", "")
    mape = res.get("prueba", {}).get("modelos", {}).get(ganador, {}).get("MAPE", "")
    st.caption(
        f"Modelo: {ganador} (error promedio de {mape}% en 12 meses de prueba). Fuente: INEGI, EMEC, rama 4632, "
        f"datos abiertos hasta {mes_texto(y.index.max())}. El intervalo dice que en 19 de cada 20 casos el valor "
        "real cae dentro de la franja."
    )
    est = res.get("descomposicion", {}).get("indice_estacional", {})
    if est:
        meses = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
        st.subheader("Cuánto pesa cada mes (1 = mes promedio)")
        st.bar_chart(pd.Series([est[str(i)] for i in range(1, 13)], index=meses), color=AZUL)
    st.dataframe(
        pron.rename(
            columns={
                "mes": "Mes",
                "pronostico": "Pronóstico",
                "bajo_95": "Mínimo (95%)",
                "alto_95": "Máximo (95%)",
                "mismo_mes_anio_anterior": "Mismo mes, año anterior",
                "cambio_anual_pct": "Cambio anual %",
            }
        ),
        hide_index=True,
    )


def pagina_calidad():
    st.title("Calidad de los datos")
    reportes = sorted((RAIZ / "calidad" / "reportes").glob("reporte_calidad_*.md"))
    reportes = [r for r in reportes if "corrida" not in r.name]
    if reportes:
        st.markdown(reportes[-1].read_text(encoding="utf-8"))
    st.subheader("Cuarentena")
    archivos = sorted((RAIZ / "data" / "cuarentena").glob("*.csv"))
    filas = [{"archivo": a.name, "registros": len(pd.read_csv(a))} for a in archivos]
    st.dataframe(pd.DataFrame(filas), hide_index=True)
    elegido = st.selectbox(
        "Ver registros en cuarentena", [a.name for a in archivos if len(pd.read_csv(a))] or ["(vacío)"]
    )
    if elegido != "(vacío)":
        q = pd.read_csv(RAIZ / "data" / "cuarentena" / elegido)
        st.dataframe(q[["tienda", "nombre", "talla_original", "color_original", "motivo"]] if "tienda" in q else q)
    fiab = RAIZ / "calidad" / "fiabilidad.md"
    if fiab.exists():
        st.subheader("Disponibilidad de la captura")
        st.markdown(fiab.read_text(encoding="utf-8").split("\n", 2)[2])


def pagina_catalogo():
    st.title("Catálogo de la competencia y tallas")
    cat = leer("catalogo_diario")
    if cat.empty:
        st.warning("Sin catálogo en oro.")
        return
    ultimo = cat["fecha_captura"].max()
    hoy = cat[cat["fecha_captura"] == ultimo]
    st.caption(
        f"Captura del {ultimo}. Tiendas: Oggi y Generra (API de su tienda en línea) y C&A (página de categoría)."
    )
    resumen = hoy.groupby("tienda").agg(
        prendas=("producto_id", "nunique"),
        en_rebaja_pct=("en_rebaja", "mean"),
        descuento_promedio=("descuento_pct", lambda s: s[s > 0].mean()),
    )
    resumen["en_rebaja_pct"] = (100 * resumen["en_rebaja_pct"]).round(1)
    st.dataframe(resumen.round(1).fillna("sin rebajas"))
    st.subheader("Qué tallas se agotan primero (Oggi y Generra)")
    tallas = hoy[(hoy["tienda"] != "C&A") & (hoy["talla"] != "UNI")]
    curva = tallas.groupby(["talla_tipo", "talla"])["disponible"].agg(["mean", "count"])
    curva = curva[curva["count"] >= 20]  # tallas con pocas variantes no dicen nada
    c1, c2 = st.columns(2)
    for col, tipo, titulo, orden in [
        (c1, "cintura", "Jeans y pantalones (cintura)", None),
        (c2, "letra", "Parte de arriba (letra)", ["XS", "S", "M", "L", "XL", "XXL"]),
    ]:
        datos = curva.loc[tipo]
        if orden:
            datos = datos.reindex([t for t in orden if t in datos.index])
        fig = go.Figure(go.Bar(x=list(datos.index), y=(100 * datos["mean"]).round(1), marker_color=AZUL))
        fig.update_layout(
            height=300, margin={"t": 30, "b": 10}, title=titulo, yaxis_title="% disponible", xaxis={"type": "category"}
        )
        col.plotly_chart(fig, use_container_width=True)
    st.caption("Porcentaje de variantes que todavía se pueden comprar. Una barra baja = talla que se agota más.")
    tienda = st.selectbox("Precios por categoría", sorted(hoy["tienda"].unique()))
    st.dataframe(
        hoy[hoy["tienda"] == tienda]
        .groupby("categoria")["precio_actual"]
        .describe()[["count", "min", "50%", "max"]]
        .rename(columns={"count": "variantes", "50%": "mediana"})
        .round(0)
    )


def pagina_competencia():
    st.title("Competencia en Colima (DENUE)")
    d = leer("tiendas_ropa_colima")
    if d.empty:
        st.warning("Sin datos del DENUE.")
        return
    directa = d[d["codigo_act"] == "463211"]
    mun = st.multiselect("Municipios", sorted(directa["municipio"].unique()), default=["Colima", "Villa de Álvarez"])
    vista = directa[directa["municipio"].isin(mun)]
    c1, c2, c3 = st.columns(3)
    c1.metric("Tiendas de ropa", f"{len(vista):,}")
    c2.metric("Con 0 a 5 personas", f"{(vista['per_ocu'] == '0 a 5 personas').mean():.0%}")
    c3.metric("En plaza o mercado", f"{int(vista['en_plaza'].sum()):,}")
    fig = go.Figure(
        go.Scattermap(
            lat=vista["latitud"],
            lon=vista["longitud"],
            mode="markers",
            marker={"size": 6, "color": "#c0392b"},
            text=vista["nom_estab"],
        )
    )
    fig.update_layout(
        map={
            "style": "open-street-map",
            "center": {"lat": vista["latitud"].mean(), "lon": vista["longitud"].mean()},
            "zoom": 12,
        },
        height=520,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
    )
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Colonias con más tiendas de ropa")
    st.dataframe(
        vista.groupby(["municipio", "nomb_asent"])
        .size()
        .sort_values(ascending=False)
        .head(15)
        .rename("tiendas")
        .reset_index(),
        hide_index=True,
    )
    st.caption(
        "Fuente: INEGI, DENUE (clase 463211) unido a las AGEB urbanas del Marco Geoestadístico. "
        "No se guardan teléfono, correo ni razón social."
    )


def pagina_experimento():
    st.title("Experimento: cargar ventas más rápido sin dejar pasar errores")
    r = json_de(E2 / "resultados_e2.json")
    if not r:
        st.warning("Falta correr `python -m laboratorio.experimento.experimento`.")
        return
    d = r["D"]
    base = d["linea_base_pandas_pandera_2anios"]
    for c in d["confirmacion"]:
        mejora = 100 * (1 - c["media"] / base[c["formato"]])
        st.metric(
            f"Archivo {c['formato'].upper()} de 2 años: {c['validacion']} + {c['motor']}",
            f"{c['media']:.2f} s",
            f"{mejora:.0f}% más rápido que pandas + pandera; detecta {c['deteccion']:.0f}%",
        )
    for img in ["a_efectos_principales.png", "a_interaccion_formato_validacion.png", "b_interaccion.png"]:
        if (E2 / img).exists():
            st.image(str(E2 / img))


PAGINAS = {
    "Pronóstico": pagina_pronostico,
    "Calidad de datos": pagina_calidad,
    "Catálogo y tallas": pagina_catalogo,
    "Competencia en Colima": pagina_competencia,
    "Experimento": pagina_experimento,
}
eleccion = st.sidebar.radio("Percha", list(PAGINAS))
st.sidebar.caption("Observatorio de ventas de ropa para tiendas de Colima · Trusted Data Lab, TecNM Colima")
PAGINAS[eleccion]()
