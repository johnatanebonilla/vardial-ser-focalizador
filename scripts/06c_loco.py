"""E6b. Leave-one-country-out: cuánto pierde el modelo en un país cuando no ve datos de ese país.

Para cada país compara, sobre sus filas de test + test_geo:
  completo = hisp-model (robertuito_seed42, entrenado con todos los países)
  loco     = la misma configuración sin las filas de train/val de ese país
  v2       = el modelo colombiano (referencia: sin datos de ningún país salvo Colombia)

Uso:  python scripts/06c_loco.py
Salida: results/eval/loco_hisp.md, results/eval/loco_hisp.csv
"""
import glob
import os

import pandas as pd
from sklearn.metrics import f1_score

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(BASE, "results", "eval", "train_hisp")
LABELS = ["COP", "EC", "SF", "SH"]
EVAL = ("test", "test_geo")


def met(g, pre):
    sf_pred = g.pred == "SF"
    return {f"macro_f1 {pre}": f1_score(g.label, g.pred, average="macro", labels=LABELS, zero_division=0),
            f"f1_SF {pre}": f1_score(g.label == "SF", sf_pred, zero_division=0),
            f"SF predichos {pre}": int(sf_pred.sum())}


def main():
    full = pd.read_parquet(os.path.join(TR, "pred_robertuito_seed42.parquet"))
    v2 = pd.read_parquet(os.path.join(TR, "pred_v2.parquet"))
    filas = []
    for f in sorted(glob.glob(os.path.join(TR, "pred_loco_*_robertuito_seed42.parquet"))):
        loco = pd.read_parquet(f)
        pais = os.path.basename(f)[len("pred_loco_"):-len("_robertuito_seed42.parquet")].replace("_", " ")
        sel = lambda d: d[(d.pais == pais) & d.split.isin(EVAL)].set_index("id")
        a, b, c = sel(full), sel(loco), sel(v2)
        b, c = b.loc[a.index], c.loc[a.index]
        filas.append({"pais": pais, "n": len(a), "n_SF": int((a.label == "SF").sum()),
                      **met(a, "completo"), **met(b, "loco"), **met(c, "v2")})
    t = pd.DataFrame(filas).set_index("pais")
    t["Δ macro_f1 (loco − completo)"] = t["macro_f1 loco"] - t["macro_f1 completo"]
    t["Δ f1_SF (loco − completo)"] = t["f1_SF loco"] - t["f1_SF completo"]
    t = t.sort_values("Δ f1_SF (loco − completo)")
    t.to_csv(os.path.join(BASE, "results", "eval", "loco_hisp.csv"))
    cols = ["n", "n_SF", "macro_f1 completo", "macro_f1 loco", "macro_f1 v2", "Δ macro_f1 (loco − completo)",
            "f1_SF completo", "f1_SF loco", "f1_SF v2", "Δ f1_SF (loco − completo)",
            "SF predichos completo", "SF predichos loco"]
    md = ["# Leave-one-country-out (E6b)\n",
          "Configuración del ganador (RoBERTuito, semilla 42). Evaluación en test + test_geo del país excluido. "
          "`v2` = modelo colombiano. Ordenado por la pérdida de F1 SF.\n",
          t[cols].round(3).to_markdown()]
    with open(os.path.join(BASE, "results", "eval", "loco_hisp.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
