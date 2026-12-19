import argparse
import glob
import os

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(BASE, "data", "labeled", "hisp")
AN = os.path.join(BASE, "annotation")
TAB = os.path.join(BASE, "results", "tables")
CACHE = os.path.join(BASE, "data", "agregado", "hablantes.parquet")
GEO = os.path.join(BASE, "data", "geo", "ciudad_adm1.csv")
K = 10
MAX_TWEETS_PERSONA = 500
SEED = 42
NBOOT = 1000
MIN_HABLANTES = 100
MAX_AMB = 20
KM_SOLAPE = 60
MIN_USOS = 5_000
NIVELES = [20_000, 10_000, 5_000]

RT = r"^RT\s"
REPLY = r"^Replying to @"
FUSION = r"[\r\n]+\s*\d+\t\d{4}-\d{2}-\d{2}"
RETWEETED = r"\bRetweeted\b"
SUFIJO_COL = r"\t0\t0\t0$"


def wilson(x, n, z=1.96):
    x, n = np.asarray(x, float), np.asarray(n, float)
    p = np.where(n > 0, x / np.maximum(n, 1), np.nan)
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def _hav(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(h))


def deduplicar(d, country, fuente):
    geo = pd.read_csv(GEO)
    geo = geo[(geo.fuente == fuente) & (geo.country == country)].set_index("city")[["lat", "lon", "adm1"]]
    fuera, amb = np.zeros(len(d), bool), np.zeros(len(d), bool)
    dup = d.duplicated(["fecha", "tweet"], keep=False).to_numpy()
    if not dup.any():
        return fuera, amb, {"dup_sobrantes": 0, "dup_lejos_conservados": 0}
    c = d.loc[dup, ["city", "fecha", "tweet"]].copy()
    c["gid"] = c.groupby(["fecha", "tweet"], sort=False).ngroup()
    tam = d.city.value_counts()
    c["tam"] = c.city.map(tam).to_numpy()
    c["lat"] = c.city.map(geo.lat).to_numpy()
    c["lon"] = c.city.map(geo.lon).to_numpy()
    mayor = c.sort_values("tam", ascending=False).drop_duplicates("gid").set_index("gid")[["city", "lat", "lon"]]
    c["city_mayor"] = c.gid.map(mayor.city).to_numpy()
    dist = _hav(c.lat.to_numpy(), c.lon.to_numpy(), c.gid.map(mayor.lat).to_numpy(), c.gid.map(mayor.lon).to_numpy())
    c["dist"] = np.where(np.isnan(dist), KM_SOLAPE + 1, dist)
    c["adm1"] = c.city.map(geo.adm1).to_numpy()
    varias_unidades = c.groupby("gid").adm1.transform("nunique") > 1
    c["lejos"] = (c.groupby("gid").dist.transform("max") > KM_SOLAPE) & varias_unidades
    conservar = pd.Series(False, index=c.index)
    conservar.loc[c[c.city == c.city_mayor].groupby("gid").head(1).index] = True
    fuera[c.index[~conservar.to_numpy()]] = True
    amb[c.index[(conservar & c.lejos).to_numpy()]] = True
    return fuera, amb, {"dup_sobrantes": int((~conservar).sum()), "dup_lejos_conservados": int((conservar & c.lejos).sum())}


def resumir(path, fuente):
    pais = os.path.basename(path)[:-len(".parquet")]
    t = pq.read_table(path, columns=["user_id", "tweet", "city", "label", "YYYY-MM-DD", "country"])
    tw = t.column("tweet")
    if fuente == "col":
        tw = pc.replace_substring_regex(tw, SUFIJO_COL, "")
    m = lambda rx: pc.match_substring_regex(tw, rx).to_numpy(zero_copy_only=False)
    rt, rep = m(RT), m(REPLY)
    otros = {"Retweeted": m(RETWEETED), "fusion": m(FUSION),
             "otro_tab": pc.match_substring(tw, "\t").to_numpy(zero_copy_only=False)}
    fuera = rt.copy()
    excl = {"RT": int(rt.sum())}
    for k, v in otros.items():
        excl[k] = int((v & ~fuera).sum())
        fuera |= v
    excl["Replying"] = int((rep & ~fuera).sum())
    lab = t.column("label").to_numpy(zero_copy_only=False)
    sf = lab == "SF"
    pob = ~(rt | rep)
    d = pd.DataFrame({"city": t.column("city").to_pandas(), "user_id": t.column("user_id").to_numpy(),
                      "n": 1, "sf": sf, "sh": lab == "SH", "ec": lab == "EC", "rep": rep,
                      "fecha": t.column("YYYY-MM-DD").to_pandas(), "tweet": tw.to_pandas()})
    country = t.column("country")[0].as_py()
    dup_fuera, amb, dup_n = deduplicar(d, country, fuente)
    excl.update({"dup_sobrantes": int((dup_fuera & ~fuera).sum()), "dup_lejos_conservados": dup_n["dup_lejos_conservados"]})
    fuera |= dup_fuera
    pob = pob & ~dup_fuera
    d["amb"] = amb
    d = d.drop(columns=["fecha", "tweet"])[~fuera]
    h = d.groupby(["city", "user_id", "rep"])[["n", "sf", "sh", "ec", "amb"]].sum().unstack("rep", fill_value=0)
    h.columns = [f"{c}_{'rep' if r else 'norep'}" for c, r in h.columns]
    for c in [f"{a}_{b}" for a in ("n", "sf", "sh", "ec", "amb") for b in ("norep", "rep")]:
        if c not in h:
            h[c] = 0
    h = h.reset_index().assign(fuente=fuente, pais=pais)
    resumen = {"fuente": fuente, "pais": pais, "tweets_ser": len(t), **{f"fuera_{k}": v for k, v in excl.items()},
               "bruta_tweet": 1000 * sf[pob].sum() / max(pob.sum(), 1), "pob_diseno": int(pob.sum())}
    return h, resumen


def paso1():
    hs, res = [], []
    for fuente in ("hisp", "col"):
        for path in sorted(glob.glob(os.path.join(LAB, fuente, "*.parquet"))):
            h, r = resumir(path, fuente)
            print(f"{fuente} {r['pais']}: {len(h):,} hablantes", flush=True)
            hs.append(h)
            res.append(r)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    pd.concat(hs, ignore_index=True).to_parquet(CACHE, index=False)
    pd.DataFrame(res).to_csv(CACHE.replace(".parquet", "_resumen.csv"), index=False)


def esquema_a(h, con_respuestas, rng):
    suma = lambda c: h[f"{c}_norep"] + (h[f"{c}_rep"] if con_respuestas else 0)
    total = h.n_norep + h.n_rep
    h = h.assign(n=suma("n"), sf=suma("sf"), sh=suma("sh"), ec=suma("ec"), amb=suma("amb"))
    h = h[(total <= MAX_TWEETS_PERSONA) & (h.n > 0)].copy()
    k = np.minimum(h.n.values, K)
    h["n_A"] = k

    resto_n, resto_k = h.n.values.copy(), k.copy()
    for c in ("sf", "sh", "ec"):
        x = h[c].values
        h[f"{c}_A"] = rng.hypergeometric(x, resto_n - x, resto_k) if len(x) else x
        resto_n, resto_k = resto_n - x, resto_k - h[f"{c}_A"].values
    return h


def agregar(h, claves, rng):
    g = h.groupby(claves)
    t = g.agg(hablantes=("n_A", "size"), usos_ser=("n", "sum"), tweets_A=("n_A", "sum"), SF_A=("sf_A", "sum"),
              SH_A=("sh_A", "sum"), EC_A=("ec_A", "sum"), amb_lejos=("amb", "sum"),
              hablantes_con_SF=("sf_A", lambda s: (s > 0).sum())).reset_index()
    t["tasa_A"] = 1000 * t.SF_A / t.tweets_A
    t["tasa_SH_A"] = 1000 * t.SH_A / t.tweets_A
    t["tasa_EC_A"] = 1000 * t.EC_A / t.tweets_A
    lo, hi = wilson(t.SF_A, t.tweets_A)
    t["wilson_lo"], t["wilson_hi"] = 1000 * lo, 1000 * hi
    t["hablantes_con_SF_%"] = 100 * t.hablantes_con_SF / t.hablantes
    blo, bhi = [], []
    for _, gg in g:
        n, x = gg.n_A.values, gg.sf_A.values
        est = np.empty(NBOOT)
        for b in range(NBOOT):
            w = rng.poisson(1.0, len(n))
            est[b] = (w * x).sum() / max((w * n).sum(), 1)
        blo.append(1000 * np.percentile(est, 2.5))
        bhi.append(1000 * np.percentile(est, 97.5))
    t["boot_lo"], t["boot_hi"] = blo, bhi
    t["pocos_hablantes"] = t.hablantes < MIN_HABLANTES
    t["amb_lejos_%"] = 100 * t.amb_lejos / t.usos_ser
    t["fiable"] = (t.tweets_A >= MIN_USOS) & (t["amb_lejos_%"] <= MAX_AMB)
    t["evidencia"] = np.select([t.tweets_A >= NIVELES[0], t.tweets_A >= NIVELES[1], t.tweets_A >= NIVELES[2]], ["A", "B", "C"], default="")
    return t


def diseno(rng):
    pob = pd.read_csv(os.path.join(AN, "muestra", "poblacion.csv"))
    clave = pd.read_csv(os.path.join(AN, "muestra", "clave.csv")).set_index("id")
    final = pd.read_csv(os.path.join(AN, "consenso", "final.csv")).set_index("id")
    m = clave.join(final)

    m = m[m.etiqueta.isin(["COP", "EC", "SF", "SH", "SIN_SER", "OTRA_LENGUA"]) & ~m.errata & ~m.fusion & ~m.retweeted]
    m["sf"] = m.etiqueta == "SF"
    m["noser"] = m.etiqueta.isin(["SIN_SER", "OTRA_LENGUA"])
    filas = []
    for pais, gp in m.groupby("pais"):
        N = pob[pob.pais == pais].set_index("estrato").N
        grupos = {e: ge for e, ge in gp.groupby("estrato")}

        def est(muestras):
            num = sum(N[e] * s.sf.mean() for e, s in muestras.items())
            den = sum(N[e] * (1 - s.noser.mean()) for e, s in muestras.items())
            den += sum(N[e] for e in N.index if e not in muestras)
            return 1000 * num / den
        boot = [est({e: s.sample(len(s), replace=True, random_state=int(rng.integers(1e9)))
                     for e, s in grupos.items()}) for _ in range(NBOOT)]
        filas.append({"pais": pais, "tasa_diseno": est(grupos), "diseno_lo": np.percentile(boot, 2.5),
                      "diseno_hi": np.percentile(boot, 97.5), "n_anotados": len(gp)})
    return pd.DataFrame(filas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehacer", action="store_true", help="repite el paso 1 (lectura del corpus)")
    ap.add_argument("--con-respuestas", action="store_true", help="robustez: incluye los Replying")
    a = ap.parse_args()
    if a.rehacer or not os.path.exists(CACHE):
        paso1()
    suf = "_resp" if a.con_respuestas else ""
    rng = np.random.default_rng(SEED)
    geo = pd.read_csv(GEO)[["fuente", "country", "city", "adm1"]]
    res = pd.read_csv(CACHE.replace(".parquet", "_resumen.csv"))
    h = pd.read_parquet(CACHE)
    pais_country = {}
    for f in glob.glob(os.path.join(LAB, "*", "*.parquet")):
        pais_country[os.path.basename(f)[:-8]] = pq.read_table(f, columns=["country"]).slice(0, 1).column(0)[0].as_py()
    h["country"] = h.pais.map(pais_country)
    h = h.merge(geo, on=["fuente", "country", "city"], how="left")
    capped = esquema_a(h, a.con_respuestas, rng)
    international = esquema_a(h[h.fuente == "hisp"], a.con_respuestas, np.random.default_rng(SEED))
    assert capped.loc[international.index, "sf_A"].equals(international.sf_A)
    capped.loc[international.index, ["sh_A", "ec_A"]] = international[["sh_A", "ec_A"]]
    h = capped

    tp = agregar(h, ["fuente", "pais", "country"], rng).merge(res, on=["fuente", "pais"])
    if not a.con_respuestas:
        tp = tp.merge(diseno(rng), on="pais", how="left")
        tp.loc[tp.fuente == "col", ["tasa_diseno", "diseno_lo", "diseno_hi", "n_anotados"]] = np.nan
        tp["factor_cal"] = tp.tasa_diseno / tp.bruta_tweet
    ta = agregar(h.dropna(subset=["adm1"]), ["fuente", "pais", "country", "adm1"], rng)
    ta["ciudades"] = ta.apply(lambda r: "; ".join(sorted(geo[(geo.fuente == r.fuente) & (geo.country == r.country)
                                                             & (geo.adm1 == r.adm1)].city)), axis=1)
    if not a.con_respuestas:
        ta = ta.merge(tp[["fuente", "pais", "factor_cal"]], on=["fuente", "pais"], how="left")
        ta["tasa_A_cal"] = ta.tasa_A * ta.factor_cal
    tc = agregar(h, ["fuente", "pais", "country", "adm1", "city"], rng)

    os.makedirs(TAB, exist_ok=True)
    tp.sort_values(["fuente", "tasa_A"], ascending=[False, False]).to_csv(os.path.join(TAB, f"tasas_pais{suf}.csv"), index=False)
    ta.sort_values(["fuente", "pais", "tasa_A"], ascending=[False, True, False]).to_csv(os.path.join(TAB, f"tasas_adm1{suf}.csv"), index=False)
    tc.sort_values(["fuente", "pais", "tasa_A"], ascending=[False, True, False]).to_csv(os.path.join(TAB, f"tasas_ciudad{suf}.csv"), index=False)

    cp = ["fuente", "country", "hablantes", "tweets_A", "tasa_A", "boot_lo", "boot_hi", "hablantes_con_SF_%", "bruta_tweet"]
    cp += [] if suf else ["tasa_diseno", "diseno_lo", "diseno_hi", "factor_cal"]
    ca = ["country", "adm1", "hablantes", "tasa_A", "boot_lo", "boot_hi"] + ([] if suf else ["tasa_A_cal"]) + ["pocos_hablantes", "fiable", "evidencia"]
    excl = [c for c in tp.columns if c.startswith("fuera_")]
    md = [f"# Tasas de SF (E7{', con respuestas' if suf else ''})\n",
          "SF por cada 1.000 tuits con *ser*; esquema A (tope de 10 tweets por hablante), IC bootstrap de hablantes. "
          "`bruta_tweet`: modelo sobre todos los tweets sin RT/Replying (población del diseño). `tasa_diseno`: solo "
          "anotación, estimador estratificado. `tasa_A_cal` = tasa_A × factor_cal del país (sensibilidad).\n",
          "## País\n", tp.sort_values(["fuente", "tasa_A"], ascending=[False, False])[cp].round(2).to_markdown(index=False),
          "\n## Provincia / estado / departamento (tweet_hisp)\n",
          ta[ta.fuente == "hisp"].sort_values(["country", "tasa_A"], ascending=[True, False])[ca].round(2).to_markdown(index=False),
          "\n## Departamentos de Colombia (tweet_col_new, 234 ciudades)\n",
          ta[ta.fuente == "col"].sort_values("tasa_A", ascending=False)[ca].round(2).to_markdown(index=False),
          "\n## Exclusiones por limpieza\n", tp[["fuente", "country", "tweets_ser"] + excl].to_markdown(index=False)]
    with open(os.path.join(TAB, f"informe_tasas{suf}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md[:4]))


if __name__ == "__main__":
    main()
