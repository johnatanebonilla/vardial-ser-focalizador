"""E6c. Ablación (3-nov-2026): ¿la mejora fuera de Colombia viene de los SF de otros países o de sus negativos?

Configuraciones (RoBERTuito, misma receta de 06_train.py, semillas 42, 1337 y 2024; v2 es un solo modelo):
  v2        modelo colombiano anterior (src/train.py)
  solo_col  train/val solo de Colombia (línea base con la receta de hisp)
  solo_neg  Colombia + los COP, EC y SH de los otros 20 países (sin sus SF)
  completo  Colombia + todo lo de los otros 20 países (hisp-model y sus semillas)
Evaluación en test + test_geo, por separado fuera de Colombia y en Colombia: macro-F1, y precisión,
exhaustividad y F1 de SF. Media y desviación típica entre semillas.

Uso:  python scripts/06d_ablacion.py
Entrada: results/eval/train_hisp/pred_*.parquet (traídos de lustre out/train_hisp/)
Salida: results/eval/ablacion_hisp.{md,csv}
"""
import os

import pandas as pd
from sklearn.metrics import f1_score, precision_recall_fscore_support

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(BASE, "results", "eval", "train_hisp")
SEMILLAS = [42, 1337, 2024]
CONFIG = {"v2": ["pred_v2.parquet"],
          "solo_col": [f"pred_solo_col_robertuito_seed{s}.parquet" for s in SEMILLAS],
          "solo_neg": [f"pred_solo_neg_robertuito_seed{s}.parquet" for s in SEMILLAS],
          "completo": [f"pred_robertuito_seed{s}.parquet" for s in SEMILLAS]}


def metricas(d):
    y, p = d.label.values == "SF", d.pred.values == "SF"
    pr, rc, f1, _ = precision_recall_fscore_support(y, p, average="binary", zero_division=0)
    return {"macro_F1": f1_score(d.label, d.pred, average="macro"), "P_SF": pr, "R_SF": rc, "F1_SF": f1,
            "SF_predichos_%": 100 * p.mean()}


def main():
    filas = []
    for conf, archivos in CONFIG.items():
        for f in archivos:
            d = pd.read_parquet(os.path.join(TR, f))
            d = d[d.split.isin(["test", "test_geo"])]
            for zona, z in (("fuera de Colombia", d[d.pais != "Colombia"]), ("Colombia", d[d.pais == "Colombia"])):
                filas.append({"config": conf, "archivo": f, "zona": zona, "n": len(z), **metricas(z)})
    t = pd.DataFrame(filas)
    t.to_csv(os.path.join(BASE, "results", "eval", "ablacion_hisp.csv"), index=False)
    cols = ["macro_F1", "P_SF", "R_SF", "F1_SF", "SF_predichos_%"]
    g = t.groupby(["zona", "config"], sort=False)[cols]
    res = g.mean().round(3).astype(str) + " ± " + g.std().fillna(0).round(3).astype(str)
    res["semillas"] = g.size()
    n_sf = (lambda d: int((d.label == "SF").sum()))(pd.read_parquet(os.path.join(TR, CONFIG["completo"][0])).query(
        "split in ['test','test_geo'] and pais != 'Colombia'"))
    md = ["# Ablación: SF frente a negativos de los otros países (E6c)\n",
          "RoBERTuito con la receta de `06_train.py`; media ± desviación típica entre 3 semillas (v2: un solo modelo). "
          f"Evaluación en test + test_geo. Fuera de Colombia hay {n_sf} SF de referencia.\n",
          res.to_markdown(), "\n",
          "- `solo_col`: train/val solo de Colombia.",
          "- `solo_neg`: Colombia + COP/EC/SH de los otros 20 países, sin sus SF (714 SF menos en train/val).",
          "- `completo`: hisp-model y sus dos semillas hermanas."]
    with open(os.path.join(BASE, "results", "eval", "ablacion_hisp.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
