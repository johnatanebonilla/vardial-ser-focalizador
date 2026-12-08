"""Opción a, tarea 5. Auditoría como tasas de confirmación y de falsos negativos por grupo y nivel (Wilson 95 %),
y un único κ.

Definición fija del κ: cinco clases (COP, EC, SF, SH, NONE), donde NONE une SIN_SER, OTRA_LENGUA, los empates
(DUDOSO) y las erratas; sobre los 200 tuits, sin quitar ninguno. κ de Cohen de la anotadora frente a Claude ciego,
Gemma, Mistral (su SIN_SER cuenta como NONE) y el consenso final. IC por bootstrap (2.000) estratificado por grupo.

Uso: python 05_auditoria_tasas_kappa.py     Salidas: out/auditoria_tasas.csv, out/auditoria_kappa.csv, out/auditoria.md
"""
import os

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from comun import NBOOT, OUT, REPO, SEED, wilson

NIVEL = {"venezuela": "core", "panama": "core", "republica_dominicana": "secondary", "ecuador": "secondary", "usa": "secondary"}
CLASES = ["COP", "EC", "SF", "SH"]


def cinco(x):
    return x.where(x.isin(CLASES), "NONE")


def main():
    rng = np.random.default_rng(SEED)
    a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv"))
    a["nivel"] = a.pais.map(NIVEL).fillna("floor")
    a["h_sf"] = a.human == "SF"
    a["c_sf"] = a.consensus == "SF"
    filas = []
    defs = [("SF unánime: confirmación (PPV)", a.grupo == "sf_consenso"),
            ("Disputado, consenso SF: confirmación (PPV)", (a.grupo == "disputado") & a.c_sf),
            ("Disputado, consenso no SF: falsos negativos (1 − NPV)", (a.grupo == "disputado") & ~a.c_sf),
            ("Disputado, todos: SF humano", a.grupo == "disputado"),
            ("E0 no SF de consenso: falsos negativos (1 − NPV)", a.grupo == "no_sf_consenso_E0")]
    for nombre, m in defs:
        for nv in ["core", "secondary", "floor", "total"]:
            x = a[m & ((a.nivel == nv) | (nv == "total"))]
            k, n = int(x.h_sf.sum()), len(x)
            lo, hi = wilson(k, n)
            filas.append({"grupo": nombre, "nivel": nv, "k": k, "n": n, "tasa": k / n if n else np.nan, "lo": lo, "hi": hi})
    tas = pd.DataFrame(filas)
    tas.to_csv(os.path.join(OUT, "auditoria_tasas.csv"), index=False)

    h5 = cinco(a.human)
    grupos = a.grupo.to_numpy()
    idx = [np.concatenate([rng.choice(np.where(grupos == g)[0], (grupos == g).sum()) for g in np.unique(grupos)])
           for _ in range(NBOOT)]
    ks = []
    for nombre, col in [("Claude", "claude"), ("Gemma", "gemma_nothink"), ("Mistral", "mistral_nothink"), ("consenso", "consensus")]:
        o5 = cinco(a[col])
        k5 = cohen_kappa_score(h5, o5)
        kb = [cohen_kappa_score(h5.iloc[i], o5.iloc[i]) for i in idx]
        k2 = cohen_kappa_score(a.h_sf, a[col] == "SF")
        k2b = [cohen_kappa_score(a.h_sf.iloc[i], (a[col] == "SF").iloc[i]) for i in idx]
        ks.append({"anotador": nombre, "n": len(a), "kappa_5": k5, "lo": np.percentile(kb, 2.5), "hi": np.percentile(kb, 97.5),
                   "kappa_SF_binario": k2, "lo_bin": np.percentile(k2b, 2.5), "hi_bin": np.percentile(k2b, 97.5),
                   "acuerdo_5": (h5 == o5).mean()})
    ks = pd.DataFrame(ks)
    ks.to_csv(os.path.join(OUT, "auditoria_kappa.csv"), index=False)
    d = a[a.grupo == "disputado"]
    L = ["## Tarea 5. Auditoría: confirmación, falsos negativos y κ\n",
         "Tasa = tuits que la anotadora etiqueta SF / tuits del grupo; Wilson 95 %. Nivel del país como en main.tex:216.\n",
         "| grupo | nivel | k/n | tasa [Wilson 95 %] |", "|---|---|---|---|"]
    L += [f"| {r.grupo} | {r.nivel} | {r.k}/{r.n} | {r.tasa:.2f} [{r.lo:.2f}, {r.hi:.2f}] |" if r.n else
          f"| {r.grupo} | {r.nivel} | 0/0 | — |" for r in tas.itertuples()]
    L += ["", f"En los disputados la anotadora coincide con Claude en {(d.human == d.claude).mean():.0%} "
          f"({int((d.human == d.claude).sum())}/{len(d)}).", "",
          "κ de Cohen, cinco clases (COP, EC, SF, SH, NONE = SIN_SER, OTRA_LENGUA, empates y erratas), los 200 tuits; "
          "IC bootstrap estratificado por grupo:\n",
          "| anotador | κ 5 clases | κ SF binario | acuerdo |", "|---|---|---|---|"]
    L += [f"| {r.anotador} | {r.kappa_5:.2f} [{r.lo:.2f}, {r.hi:.2f}] | {r.kappa_SF_binario:.2f} [{r.lo_bin:.2f}, {r.hi_bin:.2f}] | "
          f"{r.acuerdo_5:.2f} |" for r in ks.itertuples()]
    L.append("")
    open(os.path.join(OUT, "auditoria.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
