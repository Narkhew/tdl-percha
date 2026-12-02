"""E2 · Fuente especializada (geoespacial): tiendas de ropa del DENUE unidas a las AGEB urbanas de Colima.

Uso:  python -m laboratorio.mapa_competencia
Lee data/oro/tiendas_ropa_colima.parquet y el Marco Geoestadistico (06a.shp) y deja en laboratorio/salidas/e2/
el mapa de la zona conurbada Colima - Villa de Alvarez y un resumen en JSON.
Competencia directa del cliente = clase SCIAN 463211 (ropa, excepto de bebe y lenceria).
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
SALIDAS = RAIZ / "laboratorio" / "salidas" / "e2"
ROPA = "463211"


def main() -> dict:
    SALIDAS.mkdir(parents=True, exist_ok=True)
    d = pd.read_parquet(RAIZ / "data" / "oro" / "tiendas_ropa_colima.parquet")
    agebs = gpd.read_file(RAIZ / "data" / "bronce" / "inegi_marco_geo" / "06a.shp").to_crs(4326)
    directa = d[d["codigo_act"] == ROPA]
    conteo = directa.groupby("cvegeo_ageb").size().rename("tiendas")
    zona = agebs[agebs["CVE_MUN"].isin(["002", "010"])].merge(conteo, left_on="CVEGEO", right_index=True, how="left")
    zona["tiendas"] = zona["tiendas"].fillna(0)

    fig, ax = plt.subplots(figsize=(8, 8))
    zona.plot(
        column="tiendas",
        cmap="Blues",
        linewidth=0.2,
        edgecolor="#bbbbbb",
        ax=ax,
        legend=True,
        legend_kwds={"label": "Tiendas de ropa por AGEB (SCIAN 463211)", "shrink": 0.6},
    )
    pts = directa[directa["cve_mun"].isin(["002", "010"])]
    ax.scatter(pts["longitud"], pts["latitud"], s=4, color="#c0392b", alpha=0.6, label="Tienda de ropa (DENUE)")
    x0, y0, x1, y1 = zona.total_bounds  # se encuadra la mancha urbana; las localidades rurales quedan fuera del cuadro
    ax.set_xlim(x0 - 0.005, x1 + 0.005)
    ax.set_ylim(y0 - 0.005, y1 + 0.005)
    ax.set_title("Competencia de ropa en Colima y Villa de Álvarez", fontsize=12)
    ax.set_axis_off()
    ax.legend(loc="lower left", frameon=False)
    fig.tight_layout()
    fig.savefig(SALIDAS / "mapa_competencia_colima.png", dpi=140)
    plt.close(fig)

    top = (
        directa.groupby("cvegeo_ageb")
        .agg(
            tiendas=("id", "count"), colonia=("nomb_asent", lambda s: s.mode().iat[0]), municipio=("municipio", "first")
        )
        .sort_values("tiendas", ascending=False)
        .head(10)
        .reset_index()
    )
    resumen = {
        "establecimientos_4632": int(len(d)),
        "con_ageb_urbana_pct": round(100 * d["cvegeo_ageb"].notna().mean(), 1),
        "competencia_directa_463211": int(len(directa)),
        "por_municipio": directa["municipio"].value_counts().to_dict(),
        "micro_0_a_5_personas_pct": round(100 * (directa["per_ocu"] == "0 a 5 personas").mean(), 1),
        "en_plaza_o_mercado": int(directa["en_plaza"].sum()),
        "plazas_top": directa.loc[directa["en_plaza"], "nom_CenCom"].value_counts().head(8).to_dict(),
        "agebs_con_mas_tiendas": top.to_dict("records"),
    }
    (SALIDAS / "competencia_resumen.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return resumen


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, ensure_ascii=False))
