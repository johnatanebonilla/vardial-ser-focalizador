"""VarDial, tabla 3: categoría por mayoría de los tres modelos, y qué parte de esos errores corrige el modelo completo.

Like 06e_evaluacion_final.py §5, but on the new sample of 150 (etiquetas_tipologia.csv). n = tweets of the sample
with a prediction of the full model, that is, tweets held out from training (validation, test and test_geo).
corregido = the full model does not predict SF. The table by category uses the released run (seed 42).

The share of corrected errors is computed over the tweets whose majority category is an error type. Tweets that
the majority codes as SF (SF_REAL) and tweets without a majority (SIN_MAYORIA) are reported apart, because for
them "corrected" does not mean that an error was removed. The same shares are given for the other two runs
(seeds 1337 and 2024, if their prediction files are in the folder) and for test and test_geo without validation.

The predictions (id, split, pais, label, p_*, pred; no text) are written by 06_train.py to $VH/out/train_hisp/ and
are not part of the release. The script runs unchanged from scripts/coding/ of the repository (it then reads and
writes results/coding/) and from a folder that holds etiquetas_tipologia.csv next to it.
Uso:   python 03_tabla3.py [--preds CARPETA_CON_pred_robertuito_seed42.parquet]
Salida: tabla3.md
"""
import argparse
import os

import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
RES = H if os.path.exists(os.path.join(H, "etiquetas_tipologia.csv")) \
    else os.path.join(os.path.dirname(os.path.dirname(H)), "results", "coding")
VH = os.environ.get("VH", "/path/to/vardial_hisp")
NO_ERROR = ["SF_REAL", "SIN_MAYORIA"]   # everything else is an error type by majority
SEMILLAS = [42, 1337, 2024]             # 42 is the released run

ap = argparse.ArgumentParser()
ap.add_argument("--preds", default=os.path.join(VH, "out", "train_hisp"), help="carpeta con pred_robertuito_seed42.parquet")
a = ap.parse_args()
e = pd.read_csv(os.path.join(RES, "etiquetas_tipologia.csv"))
full = pd.read_parquet(os.path.join(a.preds, "pred_robertuito_seed42.parquet")).set_index("id")
print("columnas pred:", list(full.columns)[:8])
e["en_test"] = e.id.isin(full.index)
e["pred_full"] = e.id.map(full["pred"])
e["split"] = e.id.map(full["split"])

# 1. Table by majority category (released run), as before
t = e.groupby("mayoria").agg(tuits=("id", "size"), n=("en_test", "sum"),
                             corregidos=("pred_full", lambda s: (s.dropna() != "SF").mean() if s.notna().any() else float("nan")))
t["%"] = (100 * t.tuits / len(e)).round(0)
t.loc["total"] = [len(e), int(e.en_test.sum()), (e.pred_full.dropna() != "SF").mean(), 100]
md = ["# Tabla 3 con la mayoría de tres modelos", "", t.sort_values("tuits", ascending=False).round(2).to_markdown()]

# 2. Corrected share by group: error types by majority, SF by majority, no majority
grupos = {"errores por mayoría (sin SF_REAL ni SIN_MAYORIA)": ~e.mayoria.isin(NO_ERROR),
          "SF_REAL (SF según la mayoría)": e.mayoria == "SF_REAL",
          "SIN_MAYORIA": e.mayoria == "SIN_MAYORIA",
          "total": pd.Series(True, index=e.index)}


def fila(pred, mascara):
    """n with a prediction, how many of them are not SF for the model, and the share."""
    p = pred[mascara].dropna()
    k = int((p != "SF").sum())
    return len(p), k, (k / len(p) if len(p) else float("nan"))


preds = {42: e.pred_full}
for s in SEMILLAS[1:]:
    f = os.path.join(a.preds, f"pred_robertuito_seed{s}.parquet")
    if os.path.exists(f):
        preds[s] = e.id.map(pd.read_parquet(f).set_index("id")["pred"])
filas = []
for g, m in grupos.items():
    n, k, r = fila(preds[42], m)
    d = {"grupo": g, "tuits": int(m.sum()), "n": n, "corregidos": k, "proporción": round(r, 3)}
    otras = []
    for s in SEMILLAS[1:]:
        if s in preds:
            _, ks, rs = fila(preds[s], m)
            d[f"semilla {s}"] = f"{ks}/{n} = {rs:.3f}"
            otras.append(rs)
    if otras:
        d["media de las tres"] = round((r + sum(otras)) / (1 + len(otras)), 3)
    filas.append(d)
g2 = pd.DataFrame(filas).set_index("grupo")
md += ["", "## Proporción corregida por grupo", "",
       "n: tuits con predicción del modelo completo (validación, test y test_geo). corregidos: el modelo completo no "
       "predice SF. Las columnas tuits, n, corregidos y proporción son de la corrida publicada (semilla 42).", "",
       g2.to_markdown()]

# 3. The same without the validation tweets
prueba = e.split.isin(["test", "test_geo"])
filas = []
for g, m in grupos.items():
    n, k, r = fila(preds[42], m & prueba)
    filas.append({"grupo": g, "n": n, "corregidos": k, "proporción": round(r, 3)})
md += ["", "## Solo test y test_geo (semilla 42)", "",
       f"De los {int(e.en_test.sum())} tuits con predicción, {int((e.split == 'val').sum())} son de validación.", "",
       pd.DataFrame(filas).set_index("grupo").to_markdown()]

# 4. Corrected counts by category, for the table of the paper
c = e[e.en_test].groupby("mayoria").pred_full.agg(n="size", corregidos=lambda s: int((s != "SF").sum()))
md += ["", "## Recuentos por categoría (semilla 42)", "", c.sort_values("n", ascending=False).to_markdown()]

open(os.path.join(RES, "tabla3.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
print("\n".join(md))
