"""E7b. Análisis geográficos del Plan D (4-nov-2026), todos sobre tablas existentes.

  1. Niveles por país: tasa del clasificador, tasa por diseño con IC, preferencia SF/(SF+SH) y razón SH/SF.
  2. Transectos fronterizos: pares de ciudades fiables a ambos lados de una frontera, con la distancia.
  3. Sobredispersión dentro de cada país: varianza observada de la tasa entre unidades fiables frente a la
     esperada por los IC bootstrap por hablante, para SF, SH y EC. Sustituye al control interno por CV, que
     favorece al SF por tener muchos menos casos.
  4. Círculos solapados: proporción de tuits de una ciudad que se repiten (texto + fecha) en la ciudad vecina.

Uso:  python scripts/07b_geo_analisis.py
Salida: results/tables/geo_analisis.md (+ niveles_pais.csv, transectos.csv, sobredispersion.csv)
"""
import os

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(BASE, "results", "tables")
GEO = os.path.join(BASE, "data", "geo", "ciudad_adm1.csv")
LAB = os.path.join(BASE, "data", "labeled", "hisp", "hisp")
MIN_USOS = 20_000
NOMBRES = {"colombia": "Colombia", "venezuela": "Venezuela", "panama": "Panama", "ecuador": "Ecuador",
           "republica_dominicana": "Dominican Rep.", "usa": "USA", "puerto_rico": "Puerto Rico", "cuba": "Cuba",
           "honduras": "Honduras", "argentina": "Argentina", "uruguay": "Uruguay", "guatemala": "Guatemala",
           "el_salvador": "El Salvador", "costa_rica": "Costa Rica", "nicaragua": "Nicaragua", "bolivia": "Bolivia",
           "chile": "Chile", "mexico": "Mexico", "peru": "Peru", "paraguay": "Paraguay", "spain": "Spain"}
TRANSECTOS = [  # (ciudad, país) a cada lado; solo pares con ambas ciudades fiables se usan en el cuerpo
    (("Riohacha", "Colombia"), ("Maracaibo", "Venezuela")), (("Barranquilla", "Colombia"), ("Maracaibo", "Venezuela")),
    (("Cucuta", "Colombia"), ("San Cristobal", "Venezuela")), (("Pasto", "Colombia"), ("Quito", "Ecuador")),
    (("Quibdo", "Colombia"), ("Esmeraldas", "Ecuador")), (("David", "Panama"), ("San Jose", "Costa Rica")),
    (("Arauca", "Colombia"), ("Barinas", "Venezuela"))]
PARES_SOLAPADOS = [("venezuela", "Carora", "Barquisimeto"), ("republica_dominicana", "San Pedro de Macoris", "Santo Domingo")]


def haversine(a, b):
    la1, lo1, la2, lo2 = map(np.radians, (a[0], a[1], b[0], b[1]))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(h))


def main():
    md = ["# Análisis geográficos (E7b)\n"]
    # ---- 1. niveles
    tp = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
    tp = tp[tp.fuente == "hisp"].copy()
    tp["country"] = tp.pais.map(NOMBRES)
    tp["SF_pref_%"] = 100 * tp.SF_A / (tp.SF_A + tp.SH_A)
    tp["SH_por_SF"] = tp.SH_A / tp.SF_A
    def nivel(r):
        if r.pais == "colombia" or (r.diseno_lo == r.diseno_lo and r.diseno_lo >= 4):
            return "core"
        if r.diseno_lo == r.diseno_lo and r.diseno_lo >= 1.0:
            return "secondary"
        return "floor"
    tp["tier"] = tp.apply(nivel, axis=1)
    niv = tp.sort_values("tasa_A", ascending=False)[["country", "tier", "hablantes", "tasa_A", "boot_lo", "boot_hi",
                                                     "tasa_diseno", "diseno_lo", "diseno_hi", "tasa_SH_A", "SF_pref_%", "SH_por_SF"]]
    niv.round(2).to_csv(os.path.join(TAB, "niveles_pais.csv"), index=False)
    md += ["## 1. Niveles por país\n",
           "`tasa_A`: clasificador hisp, SF por 1.000 tuits con *ser* (IC bootstrap de hablantes). `tasa_diseno`: solo anotación "
           "(Horvitz-Thompson por estrato). Nivel: *core* si el límite inferior del diseño ≥ 4 ‰ (Colombia, sin diseño, por el "
           "clasificador); *secondary* si ≥ 1 ‰; *floor* en el resto. `SF_pref_%` = SF/(SF+SH) × 100.\n",
           niv.round(2).to_markdown(index=False), "",
           f"ρ de Spearman entre la tasa del clasificador y la de diseño (20 países): "
           f"{tp.dropna(subset=['tasa_diseno'])[['tasa_A', 'tasa_diseno']].corr(method='spearman').iloc[0, 1]:.2f}; "
           f"entre SF y SH: {tp[['tasa_A', 'tasa_SH_A']].corr(method='spearman').iloc[0, 1]:.2f}.\n"]

    # ---- 2. transectos
    tc = pd.read_csv(os.path.join(TAB, "tasas_ciudad.csv")); tc = tc[tc.fuente == "hisp"]
    geo = pd.read_csv(GEO); geo = geo[geo.fuente == "hisp"]
    tc = tc.merge(geo[["country", "city", "lat", "lon"]], on=["country", "city"], how="left")
    def busca(nombre, pais):
        m = tc[(tc.country == pais) & (tc.city.str.lower() == nombre.lower())]
        return m.iloc[0] if len(m) else None
    filas = []
    for (a, pa), (b, pb) in TRANSECTOS:
        ra, rb = busca(a, pa), busca(b, pb)
        if ra is None or rb is None:
            continue
        d = haversine((ra.lat, ra.lon), (rb.lat, rb.lon)) if ra.lat == ra.lat and rb.lat == rb.lat else np.nan
        filas.append({"city_A": ra.city, "country_A": ra.country, "rate_A": ra.tasa_A, "n_A": int(ra.usos_ser),
                      "fiable_A": ra.tweets_A >= MIN_USOS, "city_B": rb.city, "country_B": rb.country, "rate_B": rb.tasa_A,
                      "n_B": int(rb.usos_ser), "fiable_B": rb.tweets_A >= MIN_USOS, "km": d,
                      "ratio": ra.tasa_A / max(rb.tasa_A, 1e-9)})
    tr = pd.DataFrame(filas)
    tr.round(2).to_csv(os.path.join(TAB, "transectos.csv"), index=False)
    md += ["## 2. Transectos fronterizos (ciudades; `fiable` = ≥ 10.000 tuits con *ser* tras el tope)\n", tr.round(2).to_markdown(index=False), ""]

    # ---- 3. sobredispersión
    ta = pd.read_csv(os.path.join(TAB, "tasas_adm1.csv")); ta = ta[(ta.fuente == "hisp") & ta.fiable]   # fiable: ≥ 10.000 tuits tras el tope y ≤ 20 % inciertos
    filas = []
    for pais, g in ta.groupby("pais"):
        if len(g) < 3:
            continue
        r = {"country": NOMBRES[pais], "units": len(g)}
        for c, lab in (("tasa_A", "SF"), ("tasa_SH_A", "SH"), ("tasa_EC_A", "EC")):
            x = g[c].to_numpy()
            if c == "tasa_A":
                se = ((g.boot_hi - g.boot_lo) / 3.92).to_numpy()
            else:   # sin IC bootstrap para SH/EC: error binomial por tuit, escalado por el efecto de diseño del SF
                p = x / 1000; n = g.tweets_A.to_numpy()
                deff = np.mean(((g.boot_hi - g.boot_lo) / 3.92) ** 2 / np.maximum(1000 ** 2 * (g.tasa_A / 1000) * (1 - g.tasa_A / 1000) / n, 1e-12))
                se = 1000 * np.sqrt(p * (1 - p) / n * max(deff, 1))
            var_obs = x.var(ddof=1); var_esp = np.mean(se ** 2)
            chi2 = np.sum((x - x.mean()) ** 2 / np.maximum(se ** 2, 1e-12)); df = len(x) - 1
            r[f"{lab}_CV"] = x.std(ddof=1) / x.mean()
            r[f"{lab}_overdisp"] = var_obs / max(var_esp, 1e-12)
            r[f"{lab}_chi2_df"] = chi2 / df
        filas.append(r)
    so = pd.DataFrame(filas).sort_values("SF_overdisp", ascending=False)
    so.round(2).to_csv(os.path.join(TAB, "sobredispersion.csv"), index=False)
    md += ["## 3. Sobredispersión dentro de cada país (unidades fiables)\n",
           "`overdisp` = varianza observada entre unidades / varianza esperada por el error de muestreo (IC bootstrap por hablante "
           "para SF; binomial por tuit con el mismo efecto de diseño para SH y EC). `chi2_df` ≈ 1 si no hay variación real; "
           "> 2 indica variación por encima del ruido.\n", so.round(2).to_markdown(index=False), ""]

    # ---- 4. círculos solapados
    filas = []
    for pais, a, b in PARES_SOLAPADOS:
        f = os.path.join(LAB, f"{pais}.parquet")
        if not os.path.exists(f):
            continue
        t = pq.read_table(f, columns=["city", "YYYY-MM-DD", "tweet"])
        ta_ = t.filter(pc.equal(t["city"], a)).to_pandas(); tb_ = t.filter(pc.equal(t["city"], b)).to_pandas()
        ka = set(zip(ta_["YYYY-MM-DD"], ta_.tweet)); kb = set(zip(tb_["YYYY-MM-DD"], tb_.tweet))
        inter = len(ka & kb)
        filas.append({"country": NOMBRES[pais], "city_A": a, "n_A": len(ta_), "city_B": b, "n_B": len(tb_),
                      "shared_tweets": inter, "share_of_A_%": 100 * inter / max(len(ta_), 1), "share_of_B_%": 100 * inter / max(len(tb_), 1)})
    sol = pd.DataFrame(filas)
    md += ["## 4. Círculos de geolocalización solapados (tuits idénticos en texto y fecha)\n", sol.round(2).to_markdown(index=False), ""]
    with open(os.path.join(TAB, "geo_analisis.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
