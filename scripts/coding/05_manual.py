"""VarDial: tables of the hand coding by one of the authors (8 Dec. 2026) of the 150 false positives of the
Colombian model and of the 61 Spanish consensus SF.

Reads the hand labels (etiquetas_manual_tipologia.csv, etiquetas_manual_espana.csv; ids and labels, no text), the
labels of the three LLM families for the same tweets (etiquetas_tipologia.csv, etiquetas_espana.csv), the city
rates (results/tables/tasas_ciudad.csv) and the predictions of the full model (pred_robertuito_seed*.parquet, written
by 06_train.py and not part of the release). Writes
  resumen_manual.md            counts, share of the errors that the full model no longer labels SF (three runs),
                               agreement with the three LLM families, Spanish SF by region
  tipologia_manual_tabla.csv   Table 4 of the paper
  acuerdo_manual.csv           agreement of the hand coding with each family and with their majority
  claves_manual.csv            every other figure that the paper quotes from this coding
It runs unchanged from scripts/coding/ of the repository (it then reads and writes results/coding/) and from a
folder that holds the label files next to it.
Uso: python 05_manual.py [--preds CARPETA_CON_pred_robertuito_seed42.parquet]
"""
import argparse
import os

import pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import cohen_kappa_score

H = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(H))
if os.path.exists(os.path.join(H, "etiquetas_manual_tipologia.csv")):       # working folder
    RES, COD = H, os.path.join(RAIZ, "work_b", "c_codificacion")
    CIUDADES = os.path.join(RAIZ, "vardial_latex", "release", "results", "tables", "tasas_ciudad.csv")
else:                                                                       # repository
    RES = COD = os.path.join(RAIZ, "results", "coding")
    CIUDADES = os.path.join(RAIZ, "results", "tables", "tasas_ciudad.csv")
VH = os.environ.get("VH", "/path/to/vardial_hisp")
SEMILLAS = [42, 1337, 2024]             # 42 is the released run
# Spanish cities of the corpus in Andalusia and in the Canary Islands; every other city is "Rest of Spain"
REGION = {"Malaga": "Andalusia", "Cordoba": "Andalusia", "Cadiz": "Andalusia", "Granada": "Andalusia",
          "Almeria": "Andalusia", "Sevilla": "Andalusia", "Huelva": "Andalusia", "Jaen": "Andalusia",
          "Jerez de la Frontera": "Andalusia", "Marbella": "Andalusia", "Algeciras": "Andalusia",
          "Dos Hermanas": "Andalusia",
          "Santa Cruz de Tenerife": "Canary Islands", "Las Palmas de la Gran Canaria": "Canary Islands",
          "San Cristobal de la Laguna": "Canary Islands", "Telde": "Canary Islands"}

ap = argparse.ArgumentParser()
ap.add_argument("--preds", default=os.path.join(VH, "out", "train_hisp"), help="carpeta con pred_robertuito_seed*.parquet")
PREDS = ap.parse_args().preds
H = RES

md = ["# Codificación a mano de uno de los autores (8 dic. 2026)", ""]

# ---------------------------------------------------------------- 1. typology of the 150 false positives
t = pd.read_csv(os.path.join(RES, "etiquetas_manual_tipologia.csv"))
assert len(t) == 150 and t.manual.notna().all()
llm = pd.read_csv(os.path.join(COD, "etiquetas_tipologia.csv"))
assert list(llm.id) == list(t.id)
t = t.merge(llm, on="id")
for s in SEMILLAS:
    p = pd.read_parquet(os.path.join(PREDS, f"pred_robertuito_seed{s}.parquet")).set_index("id")
    t[f"pred{s}"] = t.id.map(p["pred"])
    if s == 42:
        t["split"] = t.id.map(p["split"])
t["fuera"] = t.pred42.notna()            # outside the training set (validation, test, test_geo)
orden = t.manual.value_counts().index.tolist()
filas = []
for c in orden:
    g = t[t.manual == c]
    f = g[g.fuera]
    d = {"categoría": c, "tuits": len(g), "%": round(100 * len(g) / 150, 1), "n fuera de train": len(f)}
    for s in SEMILLAS:
        d[f"no SF, semilla {s}"] = int((f[f"pred{s}"] != "SF").sum())
    filas.append(d)
tab = pd.DataFrame(filas)
md += ["## 1. Tipología de los 150 falsos positivos del modelo colombiano", "",
       "tuits: los 150. n fuera de train: con predicción del modelo completo (validación, test, test_geo). "
       "no SF: el modelo completo no los etiqueta SF (semilla 42 = modelo publicado).", "", tab.to_markdown(index=False), ""]

NO_ERR = ["SF_REAL", "DUDOSO"]
grupos = {"tipos de error (sin SF_REAL ni DUDOSO)": ~t.manual.isin(NO_ERR), "SF_REAL": t.manual == "SF_REAL",
          "DUDOSO": t.manual == "DUDOSO", "total": pd.Series(True, index=t.index)}
filas = []
for g, m in grupos.items():
    f = t[m & t.fuera]
    d = {"grupo": g, "tuits": int(m.sum()), "n": len(f)}
    r = []
    for s in SEMILLAS:
        k = int((f[f"pred{s}"] != "SF").sum())
        d[f"semilla {s}"] = f"{k}/{len(f)} = {k / len(f):.3f}" if len(f) else "-"
        r.append(k / len(f) if len(f) else float("nan"))
    d["media"] = round(sum(r) / 3, 3)
    filas.append(d)
md += ["### Proporción que el modelo completo deja de etiquetar SF, por grupo", "", pd.DataFrame(filas).to_markdown(index=False), ""]

# agreement with the LLM coding of 19 Nov. (same tweets)
md += ["### Acuerdo con la codificación de los tres modelos (19 nov.)", ""]
ac = []
for col in ["claude", "gemma", "mistral", "mayoria"]:
    ac.append({"fuente": col, "coinciden": int((t[col] == t.manual).sum()), "de": 150,
               "kappa de Cohen": round(cohen_kappa_score(t.manual, t[col]), 3)})
md += [pd.DataFrame(ac).to_markdown(index=False), "",
       "Mayoría: SIN_MAYORIA cuenta como categoría propia (nunca coincide).", "",
       "Cruce manual (filas) por mayoría de los modelos (columnas):", "",
       pd.crosstab(t.manual, t.mayoria).to_markdown(), ""]
cm = t[t.mayoria != "SIN_MAYORIA"]
md += [f"Entre los {len(cm)} tuits con mayoría: coinciden {int((cm.mayoria == cm.manual).sum())}, "
       f"kappa = {cohen_kappa_score(cm.manual, cm.mayoria):.3f}.", ""]

# ---------------------------------------------------------------- 2. the 61 Spanish SF
e = pd.read_csv(os.path.join(RES, "etiquetas_manual_espana.csv"))
assert len(e) == 61 and e.manual.notna().all()
le = pd.read_csv(os.path.join(COD, "etiquetas_espana.csv"))
assert list(le.id) == list(e.id)
e = e.merge(le, on="id")
e["sf"] = e.manual.str.startswith("SF_")
md += ["## 2. Los 61 SF de consenso de España", "", e.manual.value_counts().rename("tuits").to_frame().to_markdown(), "",
       f"SF según el autor: {int(e.sf.sum())} de 61. Sin marca latinoamericana: "
       f"{int((e.sf & (e.manual != 'SF_MARCA_AMERICANA')).sum())}. No SF: {int((e.manual == 'NO_SF').sum())}. "
       f"Dudoso: {int((e.manual == 'DUDOSO').sum())}.", ""]
ac = []
for col in ["claude", "gemma", "mistral", "mayoria"]:
    ac.append({"fuente": col, "coinciden": int((e[col] == e.manual).sum()), "de": 61,
               "kappa de Cohen": round(cohen_kappa_score(e.manual, e[col]), 3)})
md += ["### Acuerdo con los tres modelos", "", pd.DataFrame(ac).to_markdown(index=False), ""]
sfm = e.mayoria.str.startswith("SF_")
md += [f"SF o no SF (binario) frente a la mayoría de los modelos: los modelos dan SF en {int(sfm.sum())}, el autor en "
       f"{int(e.sf.sum())}, coinciden en {int((sfm == e.sf).sum())} de 61.", ""]

# by region: hand-confirmed SF against the share of Spanish tweets with ser (capped corpus) and classifier rate
c = pd.read_csv(CIUDADES)
c = c[(c.fuente == "hisp") & (c.pais == "spain")].copy()
c["region"] = c.city.map(REGION).fillna("Rest of Spain")
assert all(REGION.get(k, "Rest of Spain") == v for k, v in zip(e.city, e.region))
sin_region = sorted(set(e.city) - set(c.city))
r = c.groupby("region").agg(cities=("city", "size"), tweets=("tweets_A", "sum"), SF_clasif=("SF_A", "sum"))
r["share of tweets %"] = (100 * r.tweets / r.tweets.sum()).round(1)
r["classifier rate (per 1,000)"] = (1000 * r.SF_clasif / r.tweets).round(2)
r["consensus SF"] = e.groupby("region").size()
r["SF by hand"] = e[e.sf].groupby("region").size()
r["of them without Latin American mark"] = e[e.sf & (e.manual != "SF_MARCA_AMERICANA")].groupby("region").size()
r = r.fillna(0)
r["share of hand SF %"] = (100 * r["SF by hand"] / r["SF by hand"].sum()).round(1)
md += ["### Por región", "", "tweets: tuits con *ser* de España tras el tope de 10 por hablante (tasas_ciudad.csv). "
       "classifier rate: modelo completo.", "", r.to_markdown(), ""]
if sin_region:
    md += [f"Ciudades de la hoja sin fila en tasas_ciudad.csv: {sin_region}", ""]
n = int(e.sf.sum())
for reg in ["Andalusia", "Canary Islands"]:
    k = int(r.loc[reg, "SF by hand"])
    p0 = r.loc[reg, "tweets"] / r.tweets.sum()
    b = binomtest(k, n, p0)
    md += [f"{reg}: {k} de {n} SF a mano ({100 * k / n:.0f} %), frente a {100 * p0:.1f} % de los tuits; binomial exacta p = {b.pvalue:.3f}."]
k = int(r.loc[["Andalusia", "Canary Islands"], "SF by hand"].sum())
p0 = r.loc[["Andalusia", "Canary Islands"], "tweets"].sum() / r.tweets.sum()
md += [f"Andalucía y Canarias juntas: {k} de {n} ({100 * k / n:.0f} %), frente a {100 * p0:.1f} % de los tuits; p = {binomtest(k, n, p0).pvalue:.3f}.", ""]
md += ["Por ciudad (SF a mano / SF de consenso):", "",
       e.groupby(["region", "city"]).agg(consenso=("id", "size"), a_mano=("sf", "sum")).to_markdown(), ""]

# ---------------------------------------------------------------- 3. flat files for the number check of the paper
tab.to_csv(os.path.join(H, "tipologia_manual_tabla.csv"), index=False, lineterminator="\n")
ac_t = [{"tarea": "tipologia", "fuente": col, "coinciden": int((t[col] == t.manual).sum()), "de": 150,
         "kappa": cohen_kappa_score(t.manual, t[col])} for col in ["claude", "gemma", "mistral", "mayoria"]]
ac_t.append({"tarea": "tipologia", "fuente": "mayoria_con_mayoria", "coinciden": int((cm.mayoria == cm.manual).sum()),
             "de": len(cm), "kappa": cohen_kappa_score(cm.manual, cm.mayoria)})
ac_e = [{"tarea": "espana", "fuente": col, "coinciden": int((e[col] == e.manual).sum()), "de": 61,
         "kappa": cohen_kappa_score(e.manual, e[col])} for col in ["claude", "gemma", "mistral", "mayoria"]]
pd.DataFrame(ac_t + ac_e).to_csv(os.path.join(H, "acuerdo_manual.csv"), index=False, lineterminator="\n")
fe = t[~t.manual.isin(NO_ERR) & t.fuera]
ten = c[c.city == "Santa Cruz de Tenerife"].iloc[0]
lpa = c[c.city == "Las Palmas de la Gran Canaria"].iloc[0]
resto = r.loc["Rest of Spain"]
claves = {
    "tipologia_tuits": 150, "tipologia_errores": int((~t.manual.isin(NO_ERR)).sum()), "tipologia_errores_fuera": len(fe),
    **{f"tipologia_errores_noSF_{s_}": int((fe[f"pred{s_}"] != "SF").sum()) for s_ in SEMILLAS},
    "tipologia_erratas": int((t.manual == "ERRATA").sum()),
    "tipologia_erratas_duplicacion": int(t.repeated_ser.sum()),
    "espana_tuits": 61, "espana_sf": int(e.sf.sum()), "espana_no_sf": int((e.manual == "NO_SF").sum()),
    "espana_no_sf_erratas": int(e.typo.sum()),
    "espana_dudoso": int((e.manual == "DUDOSO").sum()), "espana_sin_marca": int((e.manual == "SF_SIN_MARCA").sum()),
    "espana_peninsular": int((e.manual == "SF_MARCA_PENINSULAR").sum()),
    "espana_americana": int((e.manual == "SF_MARCA_AMERICANA").sum()),
    "espana_sf_modelos": int(sfm.sum()), "espana_binario_coinciden": int((sfm == e.sf).sum()),
    "espana_ciudades_con_sf": int(e[e.sf].city.nunique()), "espana_ciudades": int(len(c)),
    "ciudades_americana": ", ".join(sorted(e[e.manual == "SF_MARCA_AMERICANA"].city)),
    "andalucia_sf": int(r.loc["Andalusia", "SF by hand"]), "andalucia_pct_sf": 100 * r.loc["Andalusia", "SF by hand"] / n,
    "andalucia_pct_tuits": 100 * r.loc["Andalusia", "tweets"] / r.tweets.sum(),
    "andalucia_tasa": 1000 * r.loc["Andalusia", "SF_clasif"] / r.loc["Andalusia", "tweets"],
    "resto_tasa": 1000 * resto.SF_clasif / resto.tweets,
    "tenerife_sf": int(e[e.sf & (e.city == "Santa Cruz de Tenerife")].shape[0]),
    "tenerife_pct_tuits": 100 * ten.tweets_A / c.tweets_A.sum(), "tenerife_tasa": ten.tasa_A,
    "tenerife_tasa_es_maxima": bool(ten.tasa_A == c.tasa_A.max()),
    "laspalmas_tasa": lpa.tasa_A, "laspalmas_sf": int(lpa.SF_A), "laspalmas_tuits": int(lpa.tweets_A),
    "espana_tasa_media": 1000 * c.SF_A.sum() / c.tweets_A.sum(),
}
pd.Series(claves, name="valor").rename_axis("clave").to_csv(os.path.join(H, "claves_manual.csv"), lineterminator="\n")
md += ["## 3. Claves para la comprobación de cifras", "", pd.Series(claves, name="valor").to_markdown(), ""]

open(os.path.join(H, "resumen_manual.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
print("\n".join(md))
