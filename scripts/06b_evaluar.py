"""E6. Evalúa los entrenamientos (local, sobre results/eval/train_hisp/) y elige hisp-model.

Selección como en v2: el encoder con mejor macro-F1 media de val sobre las 3 semillas y,
dentro de él, la semilla con mejor val. Después compara el ganador con el modelo v2
colombiano en los mismos splits: test (Colombia + 20 países) y test_geo, global y por país,
con IC del 95 % por bootstrap (1.000 remuestreos).

Uso:  python scripts/06b_evaluar.py
Salidas: results/eval/evaluacion_hisp.md, results/eval/seleccion_hisp.json
"""
import glob
import json
import os

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(BASE, "results", "eval", "train_hisp")
LABELS = ["COP", "EC", "SF", "SH"]


def metricas(g):
    return {"n": len(g), "n_SF": int((g.label == "SF").sum()),
            "macro_f1": f1_score(g.label, g.pred, average="macro", labels=LABELS),
            "f1_SF": f1_score(g.label == "SF", g.pred == "SF", zero_division=0)}


def ic(g, col, b=1000, seed=0):
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(b):
        s = g.iloc[rng.integers(0, len(g), len(g))]
        v.append(metricas(s)[col])
    return np.percentile(v, [2.5, 97.5])


def main():
    runs = [json.load(open(f)) for f in glob.glob(os.path.join(TR, "*.json"))]
    tr = pd.DataFrame([r for r in runs if "model" in r and not r["tag"].startswith("loco_")])
    for s in ("test", "test_geo"):
        tr[f"{s}_macro_f1"] = [r["eval"][s]["macro_f1"] for r in tr.to_dict("records")]
        tr[f"{s}_f1_SF"] = [r["eval"][s]["f1_SF"] for r in tr.to_dict("records")]
    res = tr.groupby("model")[["val_macro_f1", "test_macro_f1", "test_geo_macro_f1", "test_geo_f1_SF"]].agg(["mean", "std"])
    gana = tr.groupby("model").val_macro_f1.mean().idxmax()
    mejor = tr[tr.model == gana].sort_values("val_macro_f1", ascending=False).iloc[0]
    sel = {"modelo": gana, "seed": int(mejor.seed), "tag": mejor.tag,
           "val_macro_f1": float(mejor.val_macro_f1), "criterio": "media de val por encoder; mejor semilla en val"}
    with open(os.path.join(BASE, "results", "eval", "seleccion_hisp.json"), "w") as fh:
        json.dump(sel, fh, indent=2)

    md = ["# Evaluación de hisp-model (E6)\n", "## Encoders × 3 semillas (media y desviación)\n",
          res.round(4).to_markdown(), "\n" + tr[["tag", "val_macro_f1", "test_macro_f1", "test_geo_macro_f1",
                                                 "test_geo_f1_SF", "epochs_run", "minutos"]]
          .sort_values("tag").round(4).to_markdown(index=False),
          f"\n**Ganador:** `{sel['tag']}` (val macro-F1 {sel['val_macro_f1']:.4f}).\n"]

    ph = pd.read_parquet(os.path.join(TR, f"pred_{sel['tag']}.parquet"))
    pv = pd.read_parquet(os.path.join(TR, "pred_v2.parquet"))
    for split in ("test", "test_geo"):
        filas = []
        for nombre, p in (("v2", pv), ("hisp", ph)):
            g = p[p.split == split]
            for pais, gg in [("TOTAL", g), ("TOTAL sin Colombia", g[g.pais != "Colombia"])] + list(g.groupby("pais")):
                m = metricas(gg)
                lo, hi = ic(gg, "f1_SF") if m["n_SF"] >= 5 else (np.nan, np.nan)
                filas.append({"modelo": nombre, "pais": pais, **m, "f1_SF_ic": f"[{lo:.2f}, {hi:.2f}]"})
        t = pd.DataFrame(filas)
        w = t.pivot(index="pais", columns="modelo", values=["macro_f1", "f1_SF"]).round(3)
        w.columns = [f"{a} {b}" for a, b in w.columns]
        w = w.join(t[t.modelo == "hisp"].set_index("pais")[["n", "n_SF", "f1_SF_ic"]].rename(
            columns={"f1_SF_ic": "IC95 F1 SF hisp"}))
        w["Δ F1 SF"] = (w["f1_SF hisp"] - w["f1_SF v2"]).round(3)
        orden = ["TOTAL", "TOTAL sin Colombia"] + sorted(set(w.index) - {"TOTAL", "TOTAL sin Colombia"})
        md += [f"\n## {split}: modelo v2 colombiano frente a hisp\n", w.loc[orden].to_markdown()]

    out = os.path.join(BASE, "results", "eval", "evaluacion_hisp.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
