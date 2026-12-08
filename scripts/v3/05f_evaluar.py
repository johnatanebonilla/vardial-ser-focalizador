"""VarDial: evaluation of Claude Fable 5.2 as a further annotator (exploratory, 8 Dec. 2026).

1. Revised guideline (frozen v3 prompt): five-class Cohen's kappa against the human labels on the sealed and on the
   tuning part of the audit, next to the three families and their consensus, and SF precision and recall.
2. Coding of the 150 false positives and of the 61 Spanish SF: agreement with the hand coding by one of the authors,
   next to the three families.
If the private outputs of 04f_fable.py are at hand ($PRIV/f_out/<tarea>_fable.csv), it first writes the label files
without notes (id, etiqueta, bloque), because the notes can quote tweets. It then reads those label files and writes
resultados_fable.md and claves_fable.csv, without tweet text. It runs from scripts/v3/ of the repository and from the
working folder.
Uso: python scripts/v3/05f_evaluar.py
"""
import os

import pandas as pd
from sklearn.metrics import cohen_kappa_score

H = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(os.path.dirname(H))
if os.path.isdir(os.path.join(B, "data", "v3_labels")):                    # repository: scripts/v3/
    REPO, PRIV = B, os.environ.get("PRIV", "")
    MAN = COD = os.path.join(REPO, "results", "coding")
    ET_V3, ET_COD, SALIDA = os.path.join(REPO, "data", "v3_labels"), COD, os.path.join(REPO, "results", "v3_prereg")
else:                                                                     # working folder
    REPO, PRIV = os.path.join(B, "vardial_latex", "release"), os.environ.get("PRIV", os.path.join(B, "private_b"))
    MAN = os.path.join(B, "work_b", "f_codificacion_manual")
    COD = os.path.join(B, "work_b", "c_codificacion")
    ET_V3 = ET_COD = os.path.join(H, "etiquetas")
    SALIDA = H
ARCHIVO = {"v3_sellado": (ET_V3, "sellado_POST_fable.csv"), "v3_ajuste": (ET_V3, "ajuste_POST_fable.csv"),
           "tipologia": (ET_COD, "etiquetas_fable_tipologia.csv"), "espana": (ET_COD, "etiquetas_fable_espana.csv")}
for tarea, (carpeta, nombre) in ARCHIVO.items():
    crudo = os.path.join(PRIV, "f_out", f"{tarea}_fable.csv")
    if PRIV and os.path.exists(crudo):
        os.makedirs(carpeta, exist_ok=True)
        pd.read_csv(crudo)[["id", "etiqueta", "bloque"]].to_csv(os.path.join(carpeta, nombre), index=False, lineterminator="\n")
CLASES = ["EC", "SH", "SF", "COP", "NINGUNA"]
claves = {}


def cinco(x):
    x = str(x).strip().upper()
    return x if x in {"EC", "SH", "SF", "COP"} else "NINGUNA"


def consenso(fila):
    v = pd.Series(fila).value_counts()
    return v.index[0] if v.iloc[0] >= 2 else "NINGUNA"


def fable(tarea):
    d = pd.read_csv(os.path.join(*ARCHIVO[tarea]))
    assert d.id.is_unique
    return d.set_index("id").etiqueta


md = ["# Claude Fable 5.2 como anotador adicional (exploratorio, 8 dic. 2026)", "",
      "Mismos prompts de sistema y mismos bloques de 10 tuits que las tres familias. Una sola pasada, esfuerzo `high`, "
      "sin modelo de respaldo. No estaba en el prerregistro: es una comprobación posterior.", ""]

# ---------------------------------------------------------------- 1. revised guideline against the human labels
hum = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv"))
todo = []
for parte, ronda in (("sellado", "FINAL"), ("ajuste", "R1")):
    ids = open(os.path.join(REPO, "data", "preregistration", f"ids_{parte}.txt"), encoding="utf-8").read().split()
    a = hum[hum.id.isin(ids)].set_index("id").copy()
    a["humano"] = a.human.map(cinco)
    for f, n in (("claude", "claude_opus"), ("gemma_v3", "gemma"), ("mistral_v3", "mistral")):
        d = pd.read_csv(os.path.join(REPO, "data", "v3_labels", f"{parte}_{ronda}_{f}.csv")).set_index("id")
        a[n] = d.etiqueta.reindex(a.index).map(cinco)
    fb = fable(f"v3_{parte}")
    assert set(fb.index) == set(a.index)
    a["fable_cruda"] = fb.reindex(a.index)
    a["fable"] = a.fable_cruda.map(cinco)
    a["consenso_v3"] = a[["claude_opus", "gemma", "mistral"]].apply(lambda r: consenso(list(r)), axis=1)
    a["consenso_con_fable"] = a[["fable", "gemma", "mistral"]].apply(lambda r: consenso(list(r)), axis=1)
    a["parte"] = parte
    todo.append(a)
    claves[f"kappa_{parte}_fable"] = cohen_kappa_score(a.humano, a.fable, labels=CLASES)
    claves[f"kappa_{parte}_opus"] = cohen_kappa_score(a.humano, a.claude_opus, labels=CLASES)
    claves[f"kappa_{parte}_fable_opus"] = cohen_kappa_score(a.fable, a.claude_opus, labels=CLASES)
    md += [f"## 1. Guía revisada, parte {parte} (n = {len(a)}; ronda de las familias: {ronda})", "",
           "κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a las etiquetas humanas.", "",
           "| anotador | κ | acuerdo | SF: precisión | SF: exhaustividad |", "|---|---|---|---|---|"]
    for col in ("fable", "claude_opus", "gemma", "mistral", "consenso_v3", "consenso_con_fable"):
        pred, gold = a[col] == "SF", a.humano == "SF"
        tp = int((pred & gold).sum())
        md.append(f"| {col} | {cohen_kappa_score(a.humano, a[col], labels=CLASES):.3f} | {int((a[col] == a.humano).sum())}/{len(a)} "
                  f"| {tp}/{int(pred.sum())} | {tp}/{int(gold.sum())} |")
    md += ["", f"Etiquetas de Fable: {a.fable_cruda.value_counts().to_dict()}", "",
           "Fable (filas) por humano (columnas):", "", pd.crosstab(a.fable, a.humano).to_markdown(), "",
           f"Fable frente a Claude Opus: coinciden {int((a.fable == a.claude_opus).sum())}/{len(a)}, "
           f"κ = {cohen_kappa_score(a.fable, a.claude_opus, labels=CLASES):.3f}.", ""]
a = pd.concat(todo)
md += [f"## 1b. Las dos partes juntas (n = {len(a)})", "", "| anotador | κ | acuerdo | SF: precisión | SF: exhaustividad |", "|---|---|---|---|---|"]
for col in ("fable", "claude_opus", "gemma", "mistral", "consenso_v3", "consenso_con_fable"):
    pred, gold = a[col] == "SF", a.humano == "SF"
    tp = int((pred & gold).sum())
    md.append(f"| {col} | {cohen_kappa_score(a.humano, a[col], labels=CLASES):.3f} | {int((a[col] == a.humano).sum())}/{len(a)} "
              f"| {tp}/{int(pred.sum())} | {tp}/{int(gold.sum())} |")
claves["kappa_200_fable"] = cohen_kappa_score(a.humano, a.fable, labels=CLASES)
claves["kappa_200_opus"] = cohen_kappa_score(a.humano, a.claude_opus, labels=CLASES)
claves["sf_pred_200_fable"] = int((a.fable == "SF").sum())
claves["sf_tp_200_fable"] = int(((a.fable == "SF") & (a.humano == "SF")).sum())
un = a[(a.claude == "SF") & (a.gemma_nothink == "SF") & (a.mistral_nothink == "SF")]
md += ["", f"SF unánimes de la primera anotación: {len(un)}; humanas los rechazan en {int((un.humano != 'SF').sum())}. "
           f"Fable da SF en {int((un.fable == 'SF').sum())}, de ellos {int(((un.fable == 'SF') & (un.humano == 'SF')).sum())} SF humanos; "
           f"de los {int((un.humano != 'SF').sum())} rechazados, Fable rechaza {int(((un.fable != 'SF') & (un.humano != 'SF')).sum())}.", ""]
esp = a[a.pais == "spain"]
md += ["España en la auditoría (id_aud, humano, Fable): " + "; ".join(f"{r.id_aud} {r.human} {r.fable_cruda}" for r in esp.itertuples()), ""]

# ---------------------------------------------------------------- 2. codings against the hand coding
for tarea, de in (("tipologia", 150), ("espana", 61)):
    m = pd.read_csv(os.path.join(MAN, f"etiquetas_manual_{tarea}.csv")).set_index("id")
    l = pd.read_csv(os.path.join(COD, f"etiquetas_{tarea}.csv")).set_index("id")
    m = m.join(l)
    fb = fable(tarea)
    assert set(fb.index) == set(m.index) and len(m) == de
    m["fable"] = fb.reindex(m.index)
    md += [f"## 2. Codificación: {tarea} (n = {de}), acuerdo con la codificación a mano", "",
           "| fuente | coinciden | κ de Cohen |", "|---|---|---|"]
    for col in ("fable", "claude", "gemma", "mistral", "mayoria"):
        md.append(f"| {col} | {int((m[col] == m.manual).sum())}/{de} | {cohen_kappa_score(m.manual, m[col]):.3f} |")
    md += ["", "Mano (filas) por Fable (columnas):", "", pd.crosstab(m.manual, m.fable).to_markdown(), ""]
    if tarea == "espana":
        sf = lambda s: s.str.startswith("SF_")
        md += ["SF frente al resto (binario), acuerdo con la mano: " + "; ".join(
            f"{col} {int((sf(m[col]) == sf(m.manual)).sum())}/{de} (da SF en {int(sf(m[col]).sum())})"
            for col in ("fable", "claude", "gemma", "mistral", "mayoria")) + f". La mano da SF en {int(sf(m.manual).sum())}.", ""]
    else:
        md += [f"Distribución de Fable: {m.fable.value_counts().to_dict()}", ""]

open(os.path.join(SALIDA, "resultados_fable.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
pd.Series(claves, name="valor").rename_axis("clave").to_csv(os.path.join(SALIDA, "claves_fable.csv"), lineterminator="\n")
print("\n".join(md))
