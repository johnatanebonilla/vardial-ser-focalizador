"""Opción a, tarea 2. Todas las configuraciones frente a la etiqueta humana en los tuits auditados de test y test_geo.

Predicciones guardadas: $PRIV/a_lustre/preds/pred_*.parquet (copias de out/train_hisp). Configuraciones: v2, COL only
(solo_col), +negatives (solo_neg), full (robertuito) y BETO, con sus tres semillas, y LOCO (cada tuit con el modelo
que no vio su país, semilla 42). Referencia: humana == SF (SIN_SER humano cuenta como no SF). Se compara con el
consenso (label == SF) en los mismos tuits y con la F1 ponderada del paper (Tabla 2).

Conjunto principal: test + test_geo (115 tuits). main.tex:199 usa 132, que incluyen 17 de val; se da también,
solo para v2 y full (COL only y +negatives no tienen predicción en el val de fuera de Colombia).
IC: Wilson para P y R de cada modelo; bootstrap (2.000) estratificado por grupo de auditoría para F1, para la media
de semillas y para las diferencias pareadas.

Uso: python 02_modelos_vs_humano.py     Salidas: out/modelos_vs_humano.csv, out/modelos_vs_humano.md
"""
import os

import numpy as np
import pandas as pd

from comun import NBOOT, OUT, PRIV, SEED, cargar_ids, wilson

PRED = os.path.join(PRIV, "a_lustre", "preds")
SEEDS = [42, 1337, 2024]
CONFIG = {"v2": ["pred_v2"], "COL only": [f"pred_solo_col_robertuito_seed{s}" for s in SEEDS],
          "+negatives": [f"pred_solo_neg_robertuito_seed{s}" for s in SEEDS],
          "full": [f"pred_robertuito_seed{s}" for s in SEEDS], "full, BETO": [f"pred_beto_seed{s}" for s in SEEDS],
          "LOCO (seed 42)": ["LOCO"]}
F1_PAPER = {"v2": .63, "COL only": .64, "+negatives": .78, "full": .80, "full, BETO": .74}   # main.tex:145-149
PARES = [("full", "+negatives"), ("full", "v2"), ("+negatives", "v2"), ("COL only", "v2"), ("full", "full, BETO"),
         ("full", "COL only"), ("LOCO (seed 42)", "full")]


def prf(y, p):
    tp = (y & p).sum(-1); P = tp / np.maximum(p.sum(-1), 1); R = tp / np.maximum(y.sum(-1), 1)
    return P, R, np.where(P + R > 0, 2 * P * R / np.maximum(P + R, 1e-12), 0.0)


def preds(a, archivo):
    if archivo == "LOCO":
        out = pd.Series(index=a.index, dtype=object)
        for pais, g in a.groupby("country"):
            q = pd.read_parquet(os.path.join(PRED, f"pred_loco_{pais.replace(' ', '_')}_robertuito_seed42.parquet")).set_index("id")
            out[g.index] = q.pred.reindex(g.index).values
        return out
    return pd.read_parquet(os.path.join(PRED, archivo + ".parquet")).set_index("id").pred.reindex(a.index)


def evaluar(a, nombre, rng, confs=None):
    confs = confs or list(CONFIG)
    yh = (a.human == "SF").to_numpy(); yc = (a.label == "SF").to_numpy()
    grupos = a.grupo.to_numpy()
    idx = np.stack([np.concatenate([rng.choice(np.where(grupos == g)[0], (grupos == g).sum()) for g in np.unique(grupos)])
                    for _ in range(NBOOT)])                                     # mismo remuestreo para todo
    filas, boot = [], {}
    for conf in confs:
        archivos = CONFIG[conf]
        ps = np.stack([(preds(a, f) == "SF").to_numpy() for f in archivos])
        assert not pd.isna(np.stack([preds(a, f) for f in archivos])).any(), conf
        P, R, F = prf(yh[None, :], ps)
        Pc, Rc, Fc = prf(yc[None, :], ps)
        Pb, Rb, Fb = prf(yh[idx][None], ps[:, idx])                              # (semillas, B)
        boot[conf] = {"P": Pb.mean(0), "R": Rb.mean(0), "F1": Fb.mean(0)}
        tp = (yh & ps).sum(1); npred = ps.sum(1)
        for i, f in enumerate(archivos):
            plo, phi = wilson(tp[i], npred[i]); rlo, rhi = wilson(tp[i], yh.sum())
            filas.append({"conjunto": nombre, "config": conf, "modelo": f, "n": len(a), "SF_humano": int(yh.sum()),
                          "pred_SF": int(npred[i]), "TP": int(tp[i]), "P": P[i], "P_lo": plo, "P_hi": phi,
                          "R": R[i], "R_lo": rlo, "R_hi": rhi, "F1": F[i],
                          "F1_lo": np.percentile(Fb[i], 2.5), "F1_hi": np.percentile(Fb[i], 97.5),
                          "P_cons": Pc[i], "R_cons": Rc[i], "F1_cons": Fc[i]})
    d = pd.DataFrame(filas)
    media = d.groupby("config", sort=False)[["P", "R", "F1", "P_cons", "R_cons", "F1_cons"]].mean()
    for m in ["P", "R", "F1"]:
        media[f"{m}_lo"] = [np.percentile(boot[c][m], 2.5) for c in media.index]
        media[f"{m}_hi"] = [np.percentile(boot[c][m], 97.5) for c in media.index]
    media["F1_paper_ponderada"] = [F1_PAPER.get(c, np.nan) for c in media.index]
    media.insert(0, "conjunto", nombre)
    pares = []
    for x, z in [pr for pr in PARES if pr[0] in confs and pr[1] in confs]:
        for m in ["P", "R", "F1"]:
            v = boot[x][m] - boot[z][m]
            pares.append({"conjunto": nombre, "par": f"{x} − {z}", "métrica": m,
                          "dif": media.loc[x, m] - media.loc[z, m],
                          "lo": np.percentile(v, 2.5), "hi": np.percentile(v, 97.5)})
    return d, media.reset_index(), pd.DataFrame(pares)


def main():
    rng = np.random.default_rng(SEED)
    t = cargar_ids()
    a0 = t[t.grupo.notna() & t.en_gold.astype(bool)]
    res = [evaluar(a0[a0.split.isin(["test", "test_geo"])], "test + test_geo", rng),
           evaluar(a0[a0.split.isin(["test", "test_geo", "val"])], "test + test_geo + val (main.tex:199)", rng, ["v2", "full"])]
    d = pd.concat([r[0] for r in res]); m = pd.concat([r[1] for r in res]); p = pd.concat([r[2] for r in res])
    d.to_csv(os.path.join(OUT, "modelos_vs_humano.csv"), index=False)
    m.to_csv(os.path.join(OUT, "modelos_vs_humano_media.csv"), index=False)
    p.to_csv(os.path.join(OUT, "modelos_vs_humano_pares.csv"), index=False)
    L = ["## Tarea 2. Configuraciones frente a la etiqueta humana\n"]
    for nombre, mm in m.groupby("conjunto", sort=False):
        a = a0[a0.split.isin(["test", "test_geo"] + (["val"] if "val" in nombre else []))]
        L += [f"### {nombre}: n = {len(a)}, SF humanos {int((a.human == 'SF').sum())}, SF de consenso "
              f"{int((a.label == 'SF').sum())}\n",
              "Media de semillas; IC bootstrap estratificado por grupo de auditoría. *cons*: lo mismo contra el consenso "
              "en estos tuits. *F1 pond.*: F1 ponderada contra el consenso en test_geo (main.tex:145-149).\n",
              "| config | P humano | R humano | F1 humano | P cons | R cons | F1 cons | F1 pond. |", "|---|---|---|---|---|---|---|---|"]
        for r in mm.itertuples():
            L.append(f"| {r.config} | {r.P:.2f} [{r.P_lo:.2f}, {r.P_hi:.2f}] | {r.R:.2f} [{r.R_lo:.2f}, {r.R_hi:.2f}] | "
                     f"{r.F1:.2f} [{r.F1_lo:.2f}, {r.F1_hi:.2f}] | {r.P_cons:.2f} | {r.R_cons:.2f} | {r.F1_cons:.2f} | "
                     f"{'' if np.isnan(r.F1_paper_ponderada) else f'{r.F1_paper_ponderada:.2f}'} |")
        rk = lambda col: " > ".join(mm.sort_values(col, ascending=False).config)
        L += ["", f"Orden por F1 humano: {rk('F1')}.", f"Orden por F1 contra el consenso (mismos tuits): {rk('F1_cons')}.",
              "Orden por F1 ponderada del paper: full > +negatives > full, BETO > COL only > v2.", "",
              "Diferencias pareadas (media de semillas, IC bootstrap pareado):\n",
              p[p.conjunto == nombre].drop(columns="conjunto").round(3).to_markdown(index=False), ""]
        dd = d[d.conjunto == nombre]
        L += ["Cada modelo (Wilson para P y R; bootstrap para F1):\n",
              "| modelo | pred SF | TP | P | R | F1 |", "|---|---|---|---|---|---|"]
        L += [f"| {r.modelo.replace('pred_', '')} | {r.pred_SF} | {r.TP} | {r.P:.2f} [{r.P_lo:.2f}, {r.P_hi:.2f}] | "
              f"{r.R:.2f} [{r.R_lo:.2f}, {r.R_hi:.2f}] | {r.F1:.2f} [{r.F1_lo:.2f}, {r.F1_hi:.2f}] |" for r in dd.itertuples()]
        L.append("")
    open(os.path.join(OUT, "modelos_vs_humano.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
