"""VarDial, opción b: evaluación prerregistrada de una ronda (ajuste o sellado) contra la anotadora.

Uso:  python scripts/v3/02_evaluar.py ajuste R0      (o: ajuste R1, sellado FINAL)
Entradas: data/v3_labels/<parte>_<ronda>_{claude,gemma_v3,mistral_v3}.csv, data/human_audit_labels.csv,
          data/preregistration/ids_<parte>.txt
Salida:   results/v3_prereg/eval_<parte>_<ronda>.md (sin textos de tuits)
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.proportion import proportion_confint

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PREREG = os.path.join(REPO, "data", "preregistration")
SALIDA = os.path.join(REPO, "results", "v3_prereg")
parte, ronda = sys.argv[1], sys.argv[2]
CLASES = ["EC", "SH", "SF", "COP", "NINGUNA"]
ANOT = {"claude": "claude", "gemma_v3": "gemma", "mistral_v3": "mistral"}


def cinco(x):
    x = str(x).strip().upper()
    return x if x in {"EC", "SH", "SF", "COP"} else "NINGUNA"


def consenso(fila):
    v = pd.Series(fila).value_counts()
    return v.index[0] if v.iloc[0] >= 2 else "NINGUNA"


a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv"))
ids = open(os.path.join(PREREG, f"ids_{parte}.txt"), encoding="utf-8").read().split()
a = a[a.id.isin(ids)].set_index("id")
for c in ("claude", "gemma_nothink", "mistral_nothink"):
    a[c + "_viejo"] = a[c].map(cinco)          # antes de sobrescribir la columna claude con v3
for f, n in ANOT.items():
    d = pd.read_csv(os.path.join(REPO, "data", "v3_labels", f"{parte}_{ronda}_{f}.csv")).set_index("id")
    assert set(d.index) == set(a.index), f"{f}: ids distintos"
    a[n] = d.etiqueta.reindex(a.index).map(cinco)
a["humano"] = a.human.map(cinco)
a["cons_v3"] = a[list(ANOT.values())].apply(lambda r: consenso(list(r)), axis=1)
a["cons_viejo"] = a.consensus.map(cinco)

k = lambda col, d=a: cohen_kappa_score(d.humano, d[col], labels=CLASES)
rng = np.random.default_rng(1)
dif = []
idx = np.arange(len(a))
for _ in range(10_000):
    s = a.iloc[rng.choice(idx, len(idx))]
    if s.humano.nunique() > 1:
        dif.append(k("cons_v3", s) - k("cons_viejo", s))
lo, hi = np.percentile(dif, [2.5, 97.5])


def sf_pr(col):
    pred, gold = a[col] == "SF", a.humano == "SF"
    tp = int((pred & gold).sum())
    p = (tp, int(pred.sum())); r = (tp, int(gold.sum()))
    w = lambda x, n: proportion_confint(x, n, method="wilson") if n else (np.nan, np.nan)
    return p, w(*p), r, w(*r)


md = [f"# Evaluación {parte} {ronda} (n = {len(a)})", "",
      "κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a la anotadora.", "",
      "| anotador | κ v3 | κ anterior |", "|---|---|---|"]
for n, viejo in (("claude", "claude_viejo"), ("gemma", "gemma_nothink_viejo"), ("mistral", "mistral_nothink_viejo")):
    md.append(f"| {n} | {k(n):.3f} | {k(viejo):.3f} |")
md.append(f"| **consenso** | **{k('cons_v3'):.3f}** | {k('cons_viejo'):.3f} |")
md += ["", f"Diferencia pareada consenso v3 − anterior: {k('cons_v3') - k('cons_viejo'):+.3f} "
           f"[IC 95 % {lo:+.3f}, {hi:+.3f}] (bootstrap pareado, 10.000 réplicas).", "",
       "| SF del consenso | precisión | IC | exhaustividad | IC |", "|---|---|---|---|---|"]
for col in ("cons_v3", "cons_viejo"):
    p, pci, r, rci = sf_pr(col)
    md.append(f"| {col} | {p[0]}/{p[1]} | [{pci[0]:.2f}, {pci[1]:.2f}] | {r[0]}/{r[1]} | [{rci[0]:.2f}, {rci[1]:.2f}] |")
un = a[(a.claude == "SF") & (a.gemma == "SF") & (a.mistral == "SF")]
unv = a[(a.claude_viejo == "SF") & (a.gemma_nothink_viejo == "SF") & (a.mistral_nothink_viejo == "SF")]
md += ["", f"SF unánime confirmado por la anotadora: v3 {int((un.humano == 'SF').sum())}/{len(un)}; "
           f"anterior {int((unv.humano == 'SF').sum())}/{len(unv)}.", "",
       "## Matriz del consenso v3 (filas: anotadora; columnas: consenso v3)", "",
       pd.crosstab(a.humano, a.cons_v3).reindex(index=CLASES, columns=CLASES, fill_value=0).to_markdown()]
for n in ANOT.values():
    md += ["", f"## Matriz de {n} v3", "",
           pd.crosstab(a.humano, a[n]).reindex(index=CLASES, columns=CLASES, fill_value=0).to_markdown()]
open(os.path.join(SALIDA, f"eval_{parte}_{ronda}.md"), "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md[:14]))
