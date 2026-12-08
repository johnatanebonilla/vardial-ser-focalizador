"""VarDial: resume las dos codificaciones (tipología de 150 errores y 61 SF de España) con los tres modelos.

Majority label of 3 (no majority = SIN_MAYORIA), Fleiss κ and pairwise Cohen κ, counts per category.
Entradas: las etiquetas de cada modelo. Si existe $PRIV/c_out/<tarea>_<modelo>.csv (salida completa de
04c_codificador.py y de los agentes de Claude, con notas; no se distribuye), se leen de ahí; si no, de las columnas
claude, gemma y mistral de results/coding/etiquetas_<tarea>.csv, que es lo que se distribuye.
Uso:   [PRIV=/path/to/private] python scripts/coding/02_resumir.py
Salida: results/coding/resumen.md y etiquetas_{tarea}.csv (id + etiqueta de cada modelo + mayoría, sin texto)
"""
import os

import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.inter_rater import aggregate_raters, fleiss_kappa
from statsmodels.stats.proportion import proportion_confint

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDS = os.path.join(REPO, "data", "coding")
RES = os.path.join(REPO, "results", "coding")
PRIV = os.environ.get("PRIV", "/path/to/private")
M = ["claude", "gemma", "mistral"]
md = ["# Codificaciones con tres modelos (19 nov. 2026)", "",
      "Misma entrada para los tres: guía + protocolo v3 + tarea (`sistema_<tarea>.txt`), bloques de 10 tuits barajados.",
      "Claude: claude-opus-5-5 como agente ciego de Claude Code. Gemma: gemma-4-31B-it. Mistral: Mistral-Medium-3.5-128B",
      "(los dos con vLLM, sin razonamiento, temperatura 0, semilla 42).", ""]


def etiquetas_modelo(t, k):
    f = os.path.join(PRIV, "c_out", f"{t}_{k}.csv")
    if os.path.exists(f):
        return pd.read_csv(f)[["id", "etiqueta"]]
    e = pd.read_csv(os.path.join(RES, f"etiquetas_{t}.csv"))
    return e[["id", k]].rename(columns={k: "etiqueta"})


for t in ("tipologia", "espana"):
    ids = open(os.path.join(IDS, f"ids_{t}.txt"), encoding="utf-8").read().split()
    d = pd.DataFrame({"id": ids})
    for k in M:
        x = etiquetas_modelo(t, k)
        d = d.merge(x.rename(columns={"etiqueta": k}), on="id", how="left")
    assert d[M].notna().all().all(), t

    def may(r):
        v = r[M].value_counts()
        return v.index[0] if v.iloc[0] >= 2 else "SIN_MAYORIA"

    d["mayoria"] = d.apply(may, axis=1)
    d.to_csv(os.path.join(RES, f"etiquetas_{t}.csv"), index=False)
    fk = fleiss_kappa(aggregate_raters(d[M].values)[0])
    n = len(d)
    tab = pd.DataFrame({k: d[k].value_counts() for k in M + ["mayoria"]}).fillna(0).astype(int)
    tab["% mayoría"] = (100 * tab.mayoria / n).round(0).astype(int)
    pares = "; ".join(f"{a}–{b} {cohen_kappa_score(d[a], d[b]):.2f}"
                      for a, b in (("claude", "gemma"), ("claude", "mistral"), ("gemma", "mistral")))
    unan = int(((d.claude == d.gemma) & (d.gemma == d.mistral)).sum())
    md += [f"## {t} (n = {n})", "", tab.sort_values("mayoria", ascending=False).to_markdown(), "",
           f"κ de Fleiss (3 modelos) = {fk:.2f}. Pares (Cohen): {pares}. Unánimes: {unan} de {n}.", ""]
    if t == "espana":
        sf = d.mayoria.str.startswith("SF_")
        lo, hi = proportion_confint(int(sf.sum()), n, method="wilson")
        md += [f"SF por mayoría: {int(sf.sum())} de {n} ({100 * sf.mean():.0f} %, Wilson [{100 * lo:.0f}, {100 * hi:.0f}]).", ""]
open(os.path.join(RES, "resumen.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md))
print("\n".join(md))
