"""E4c. Acuerdo entre anotadores (Claude ciego, Gemma, Mistral) y propuesta de consenso.

Corre en local sobre results/abierto/ (salidas de 04_anotador_abierto.py, partes _t*):
  1. Calibración (600 tweets de Colombia): cada modelo frente a la anotadora humana.
  2. hisp (17.268): κ de Cohen por pares y de Fleiss por país; tabla de mayoría.
  3. Consenso por mayoría de 3 familias; marca las filas que van a R-CL / R-SOC.

El SIN_SER de Mistral se trata también como abstención (variante _abst) porque en las pruebas
lo da en tweets con es/fue.

Uso:  python scripts/04b_acuerdo.py
Salida: results/abierto/acuerdo.md, annotation/consenso/mayoria.csv
"""
import glob
import os

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AB = os.path.join(BASE, "results", "abierto")
REVISADA = os.path.join(os.path.dirname(BASE), "data_2026", "revisada_anotacion_claude.csv")
CLASES = ["COP", "EC", "SF", "SH"]
MODELOS = ["gemma_nothink", "mistral_nothink"]


def cargar(entrada, tag):
    partes = sorted(glob.glob(os.path.join(AB, f"{entrada}_{tag}_t*.csv")))
    if not partes:
        return None
    df = pd.concat([pd.read_csv(p, usecols=["id", "etiqueta", "tipo_sf", "nota"]) for p in partes])
    return df.drop_duplicates("id").set_index("id")


def fleiss(tabla):
    """tabla: filas = ítems, columnas = etiquetas de cada anotador (sin NaN)."""
    cats = sorted(set(tabla.values.ravel()))
    n = tabla.shape[1]
    cuenta = np.stack([(tabla.values == c).sum(1) for c in cats], 1)
    p_i = ((cuenta * (cuenta - 1)).sum(1)) / (n * (n - 1))
    p_j = cuenta.sum(0) / cuenta.sum()
    pe = (p_j ** 2).sum()
    return (p_i.mean() - pe) / (1 - pe) if pe < 1 else np.nan


def bloque_calib(md):
    rev = pd.read_csv(REVISADA).set_index("id")
    ids = pd.read_csv(os.path.join(BASE, "annotation", "abierto", "col_calib.csv")).id
    t = pd.DataFrame({"humana": rev.loc[ids, "etiqueta_revisada"], "claude": rev.loc[ids, "etiqueta_claude"]})
    for m in MODELOS:
        d = cargar("col_calib", m)
        if d is not None:
            t[m] = d.etiqueta.reindex(ids).values
    md.append("## 1. Calibración: 600 tweets de Colombia (150 por clase) frente a la anotadora humana\n")
    md.append("| anotador | n | acuerdo | κ | F1 SF | SIN_SER | ERROR |\n|---|---|---|---|---|---|---|")
    for c in t.columns[1:]:
        s = t[["humana", c]].dropna()
        p = s[c]
        tp = ((p == "SF") & (s.humana == "SF")).sum()
        f1 = 2 * tp / ((p == "SF").sum() + (s.humana == "SF").sum())
        md.append(f"| {c} | {len(s)} | {(p == s.humana).mean():.3f} | {cohen_kappa_score(s.humana, p):.3f} | "
                  f"{f1:.3f} | {(p == 'SIN_SER').sum()} | {(p == 'ERROR').sum()} |")
    for c in t.columns[1:]:
        s = t[["humana", c]].dropna()
        cats = CLASES + sorted(set(s[c]) - set(CLASES))
        cm = pd.DataFrame(confusion_matrix(s.humana, s[c], labels=cats), index=cats, columns=cats)
        md.append(f"\nConfusión humana (filas) × {c} (columnas):\n\n```\n{cm.loc[CLASES].to_string()}\n```")
    return t


def bloque_hisp(md):
    clave = pd.read_csv(os.path.join(BASE, "annotation", "muestra", "clave.csv")).set_index("id")
    cl = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(BASE, "annotation", "anotaciones", "*_anot.csv"))])
    t = clave[["pais", "estrato", "predicho"]].copy()
    t["claude"] = cl.set_index("id").etiqueta.reindex(t.index)
    for m in MODELOS:
        d = cargar("hisp", m)
        if d is not None:
            t[m] = d.etiqueta.reindex(t.index)
    t["mistral_abst"] = t.mistral_nothink.where(t.mistral_nothink != "SIN_SER")

    md.append("\n## 2. hisp (17.268 tweets de 20 países)\n")
    md.append("Distribución de etiquetas:\n\n```\n" +
              pd.concat({c: t[c].value_counts() for c in ["claude"] + [m for m in MODELOS if m in t]}, axis=1)
              .fillna(0).astype(int).to_string() + "\n```")
    pares = [("claude", "gemma_nothink"), ("claude", "mistral_nothink"), ("gemma_nothink", "mistral_nothink")]
    filas = []
    for pais, g in [("TOTAL", t)] + list(t.groupby("pais")):
        f = {"pais": pais, "n": len(g)}
        for a, b in pares:
            s = g[[a, b]].dropna()
            f[f"κ {a[:6]}–{b[:6]}"] = round(cohen_kappa_score(s[a], s[b]), 3)
        s = g[["claude", "gemma_nothink", "mistral_nothink"]].dropna()
        f["Fleiss 3"] = round(fleiss(s), 3)
        for c in ["claude", "gemma_nothink", "mistral_nothink"]:
            f[f"SF {c[:6]}"] = int((g[c] == "SF").sum())
        filas.append(f)
    md.append("\nκ de Cohen por pares, Fleiss de 3 familias y número de SF por anotador:\n\n" +
              pd.DataFrame(filas).to_markdown(index=False))
    return t


def consenso(t, md):
    """Mayoría de Claude, Gemma sin razonamiento y Mistral (SIN_SER de Mistral = abstención)."""
    votos = t[["claude", "gemma_nothink", "mistral_abst"]]
    def decide(r):
        v = r.dropna().tolist()
        cnt = pd.Series(v).value_counts()
        if len(v) == 3 and cnt.iloc[0] == 3:
            return cnt.index[0], "unanime"
        if cnt.iloc[0] >= 2:
            return cnt.index[0], "mayoria"
        return None, "sin_mayoria"
    res = votos.apply(decide, axis=1, result_type="expand")
    t["mayoria"], t["tipo"] = res[0], res[1]
    sf_votos = (votos == "SF").sum(1)
    # SF discutido: al menos un voto SF y no unánime
    t["sf_discutido"] = (sf_votos >= 1) & (t.tipo != "unanime")
    t["a_revisores"] = (t.tipo == "sin_mayoria") | t.sf_discutido
    md.append("\n## 3. Consenso por mayoría (Claude, Gemma sin razonamiento, Mistral; SIN_SER de Mistral = abstención)\n")
    md.append("```\n" + t.tipo.value_counts().to_string() + "\n```")
    md.append(f"\nFilas para R-CL / R-SOC (sin mayoría o SF discutido): **{int(t.a_revisores.sum())}**"
              f" (sin mayoría {int((t.tipo == 'sin_mayoria').sum())}, SF discutido {int(t.sf_discutido.sum())}).\n")
    md.append("Etiqueta de mayoría (sin las filas que van a revisores) por país:\n\n" +
              pd.crosstab(t.pais, t.mayoria.where(~t.a_revisores)).to_markdown())
    md.append("\nVotos SF por país (0–3 anotadores que dicen SF):\n\n" +
              pd.crosstab(t.pais, sf_votos).to_markdown())
    return t


def main():
    md = ["# Acuerdo entre anotadores (E4c)\n"]
    bloque_calib(md)
    t = bloque_hisp(md)
    t = consenso(t, md)
    os.makedirs(os.path.join(BASE, "annotation", "consenso"), exist_ok=True)
    t.to_csv(os.path.join(BASE, "annotation", "consenso", "mayoria.csv"))
    with open(os.path.join(AB, "acuerdo.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
