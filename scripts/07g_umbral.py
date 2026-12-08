"""E7g. ¿Qué umbral de fiabilidad hace falta? Estabilidad entre mitades de hablantes según el umbral.

Para cada umbral (tuits con ser tras el tope de 10 por hablante), se reparten los hablantes al azar en dos mitades,
se calcula la tasa de SF de cada unidad en cada mitad y se mide la correlación de Spearman entre las dos mitades en
las unidades que superan el umbral (en el total). Se repite 30 veces. También se da la anchura relativa mediana del
IC bootstrap de esas unidades (anchura / tasa). Fuentes: col (departamentos de Colombia) y hisp (unidades de 21 países).

Uso:  python scripts/07g_umbral.py
Salida: results/tables/umbral_fiabilidad.md (+ .csv)
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(BASE, "data", "agregado", "hablantes.parquet")
GEO = os.path.join(BASE, "data", "geo", "ciudad_adm1.csv")
TAB = os.path.join(BASE, "results", "tables")
UMBRALES = [5_000, 10_000, 15_000, 20_000, 30_000]
K, MAX_TW, REP = 10, 500, 30


def preparar():
    h = pd.read_parquet(H)
    geo = pd.read_csv(GEO)[["fuente", "country", "city", "adm1"]]
    import glob, pyarrow.parquet as pq
    pais_country = {os.path.basename(f)[:-8]: pq.read_table(f, columns=["country"]).slice(0, 1).column(0)[0].as_py()
                    for f in glob.glob(os.path.join(BASE, "data", "labeled", "hisp", "*", "*.parquet"))}
    h["country"] = h.pais.map(pais_country)
    h = h.merge(geo, on=["fuente", "country", "city"], how="left").dropna(subset=["adm1"])
    h = h[(h.n_norep + h.n_rep <= MAX_TW) & (h.n_norep > 0)].copy()
    h["unidad"] = h.fuente + "|" + h.country + "|" + h.adm1
    h["k"] = np.minimum(h.n_norep, K)
    rng = np.random.default_rng(42)
    h["sf_k"] = rng.hypergeometric(h.sf_norep, h.n_norep - h.sf_norep, h.k)
    return h


def main():
    h = preparar()
    rng = np.random.default_rng(7)
    filas = []
    for fuente, g in h.groupby("fuente"):
        tot = g.groupby("unidad").agg(tw=("k", "sum"), sf=("sf_k", "sum"))
        tot["tasa"] = 1000 * tot.sf / tot.tw
        rhos = {u: [] for u in UMBRALES}
        for _ in range(REP):
            m = rng.random(len(g)) < 0.5
            a = g[m].groupby("unidad").agg(tw=("k", "sum"), sf=("sf_k", "sum")); b = g[~m].groupby("unidad").agg(tw=("k", "sum"), sf=("sf_k", "sum"))
            ta, tb = 1000 * a.sf / a.tw, 1000 * b.sf / b.tw
            for u in UMBRALES:
                idx = tot.index[tot.tw >= u]
                idx = idx.intersection(ta.index).intersection(tb.index)
                if len(idx) >= 4:
                    rhos[u].append(spearmanr(ta[idx], tb[idx])[0])
        # anchura relativa del IC (aprox. bootstrap de hablantes, 300 réplicas) por unidad
        anch = {}
        for u_name, gg in g.groupby("unidad"):
            n, x = gg.k.values, gg.sf_k.values
            if n.sum() < min(UMBRALES):
                continue
            W = rng.poisson(1.0, (300, len(n))); est = 1000 * (W * x).sum(1) / np.maximum((W * n).sum(1), 1)
            lo, hi = np.percentile(est, [2.5, 97.5]); anch[u_name] = (hi - lo) / max(1000 * x.sum() / n.sum(), 1e-9)
        anch = pd.Series(anch)
        for u in UMBRALES:
            idx = tot.index[tot.tw >= u]
            filas.append({"fuente": fuente, "umbral": u, "unidades": len(idx), "rho_mitades_media": np.mean(rhos[u]) if rhos[u] else np.nan,
                          "rho_mitades_min": np.min(rhos[u]) if rhos[u] else np.nan,
                          "anchura_IC_relativa_mediana": anch.reindex(idx).median(),
                          "unidades_IC_mas_ancho_que_tasa": int((anch.reindex(idx) > 1).sum())})
    t = pd.DataFrame(filas)
    t.round(3).to_csv(os.path.join(TAB, "umbral_fiabilidad.csv"), index=False)
    md = ["# Umbral de fiabilidad: estabilidad entre mitades según el umbral\n",
          f"Tuits con *ser* tras el tope de {K} por hablante; {REP} repartos al azar de los hablantes en dos mitades; ρ de Spearman "
          "entre las tasas de las dos mitades en las unidades que superan el umbral. `anchura_IC_relativa` = anchura del IC 95 % "
          "dividida por la tasa (bootstrap de hablantes). `col` = departamentos de Colombia (234 ciudades); `hisp` = unidades de "
          "primer nivel de los 21 países. Con la deduplicación aplicada.\n", t.round(2).to_markdown(index=False)]
    open(os.path.join(TAB, "umbral_fiabilidad.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(t.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
