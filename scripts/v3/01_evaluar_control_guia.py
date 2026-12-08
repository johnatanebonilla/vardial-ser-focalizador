"""Control de la guía: la guía revisada frente a la misma guía sin la prueba de eliminación (plan_control_guia.md).

Same models, system-prompt structure, blocks of ten and three-vote majority in both conditions.
For each part (sellado = principal, ajuste, and the 200 together) it gives the five-class Cohen's κ against the
human labels for each family and for the consensus, with the paired bootstrap difference (10,000 replicates,
seed 1), SF precision and recall with Wilson intervals, and the unanimous SF confirmed by the linguists.

Uso:  python scripts/v3/01_evaluar_control_guia.py
Entradas: data/v3_labels/{ajuste_R1,sellado_FINAL}_* (guía revisada) y {ajuste,sellado}_CTRL_* (control),
          data/human_audit_labels.csv, data/preregistration/ids_{ajuste,sellado}.txt
Salidas: results/v3_prereg/resultados_control_guia.md y control_guia.csv (sin textos de tuits)
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.proportion import proportion_confint

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PREREG = os.path.join(REPO, "data", "preregistration")
OUT = os.path.join(REPO, "results", "v3_prereg")
os.makedirs(OUT, exist_ok=True)
V = os.path.join(REPO, "data", "v3_labels")
CLASES = ["EC", "SH", "SF", "COP", "NINGUNA"]
FAM = {"claude": "claude", "gemma": "gemma_v3", "mistral": "mistral_v3"}
REV = {"ajuste": "ajuste_R1", "sellado": "sellado_FINAL"}
CTRL = {"ajuste": "ajuste_CTRL", "sellado": "sellado_CTRL"}
NB = 10_000


def cinco(x):
    x = str(x).strip().upper()
    return x if x in {"EC", "SH", "SF", "COP"} else "NINGUNA"


def consenso(fila):
    v = pd.Series(fila).value_counts()
    return v.index[0] if v.iloc[0] >= 2 else "NINGUNA"


def cargar(parte):
    a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv"))
    ids = open(os.path.join(PREREG, f"ids_{parte}.txt"), encoding="utf-8").read().split()
    a = a[a.id.isin(ids)].set_index("id")
    d = pd.DataFrame({"humano": a.human.map(cinco)})
    for cond, pref in (("rev", REV[parte]), ("ctrl", CTRL[parte])):
        for fam, suf in FAM.items():
            x = pd.read_csv(os.path.join(V, f"{pref}_{suf}.csv")).drop_duplicates("id").set_index("id")
            assert set(x.index) == set(d.index), (pref, suf)
            d[f"{fam}_{cond}"] = x.etiqueta.reindex(d.index).map(cinco)
            d[f"{fam}_{cond}_crudo"] = x.etiqueta.reindex(d.index)
        d[f"consenso_{cond}"] = d[[f"{f}_{cond}" for f in FAM]].apply(lambda r: consenso(list(r)), axis=1)
    d["parte"] = parte
    return d


def kappa(d, col):
    return cohen_kappa_score(d.humano, d[col], labels=CLASES)


def evaluar(d, nombre, rng):
    filas, L = [], [f"## {nombre} (n = {len(d)}, SF humanos = {int((d.humano == 'SF').sum())})", "",
                    "| anotador | κ control | κ guía revisada | diferencia [IC 95 %] | SF control (P; R) | SF revisada (P; R) |",
                    "|---|---|---|---|---|---|"]
    idx = np.arange(len(d))
    reps = [rng.choice(idx, len(idx)) for _ in range(NB)]
    for a in list(FAM) + ["consenso"]:
        kc, kr = kappa(d, f"{a}_ctrl"), kappa(d, f"{a}_rev")
        dif = []
        for ii in reps:
            s = d.iloc[ii]
            if s.humano.nunique() > 1:
                dif.append(kappa(s, f"{a}_rev") - kappa(s, f"{a}_ctrl"))
        lo, hi = np.percentile(dif, [2.5, 97.5])

        def pr(col):
            pred, gold = d[col] == "SF", d.humano == "SF"
            tp = int((pred & gold).sum())
            return tp, int(pred.sum()), int(gold.sum())

        tc, pc, g = pr(f"{a}_ctrl")
        tr_, pr_, _ = pr(f"{a}_rev")
        filas.append({"parte": nombre, "anotador": a, "kappa_ctrl": kc, "kappa_rev": kr, "dif": kr - kc, "lo": lo, "hi": hi,
                      "SF_tp_ctrl": tc, "SF_pred_ctrl": pc, "SF_tp_rev": tr_, "SF_pred_rev": pr_, "SF_humanos": g})
        L.append(f"| {a} | {kc:.3f} | {kr:.3f} | {kr - kc:+.3f} [{lo:+.3f}, {hi:+.3f}] | "
                 f"{tc}/{pc}; {tc}/{g} | {tr_}/{pr_}; {tr_}/{g} |")
    un = lambda c: d[(d[f"claude_{c}"] == "SF") & (d[f"gemma_{c}"] == "SF") & (d[f"mistral_{c}"] == "SF")]
    uc, ur = un("ctrl"), un("rev")
    L += ["", f"SF unánimes confirmados por las lingüistas: control {int((uc.humano == 'SF').sum())}/{len(uc)}; "
              f"guía revisada {int((ur.humano == 'SF').sum())}/{len(ur)}.",
          "Etiquetas ERRATA: " + "; ".join(
              f"{f} control {int((d[f + '_ctrl_crudo'] == 'ERRATA').sum())}, revisada {int((d[f + '_rev_crudo'] == 'ERRATA').sum())}"
              for f in FAM) + ".",
          "Respuestas no válidas (ERROR): " + "; ".join(
              f"{f} control {int((d[f + '_ctrl_crudo'] == 'ERROR').sum())}, revisada {int((d[f + '_rev_crudo'] == 'ERROR').sum())}"
              for f in FAM) + ".", ""]
    return filas, L


def main():
    sys.stdout.reconfigure(encoding="utf-8")       # the report has κ and −; a cp1252 console cannot print them
    rng = np.random.default_rng(1)
    s, a = cargar("sellado"), cargar("ajuste")
    filas, L = [], ["# Control de la guía: con y sin la prueba de eliminación", "",
                    "Según `plan_control_guia.md` (21 nov. 2026). κ de Cohen de cinco clases frente a las etiquetas de las dos "
                    "lingüistas; diferencia = guía revisada − control, bootstrap pareado de 10.000 réplicas. "
                    "P y R de SF como aciertos/predichos y aciertos/SF humanos.", ""]
    for nombre, d in (("Sellados (principal)", s), ("Ajuste", a), ("Los 200", pd.concat([s, a]))):
        f, l = evaluar(d, nombre, rng)
        filas += f
        L += l
    pd.DataFrame(filas).to_csv(os.path.join(OUT, "control_guia.csv"), index=False)
    open(os.path.join(OUT, "resultados_control_guia.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
