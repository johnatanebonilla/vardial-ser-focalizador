"""Evaluación de los controles de la ablación y del LOCO con tres semillas, según plan_analisis.md.

A. P, R y F1 de SF ponderadas (1/pi) en test_geo fuera de Colombia frente al consenso, media de tres semillas, con
   el bootstrap bayesiano estratificado por país × estrato de correction/03_ic_ponderadas.py y las diferencias
   pareadas fijadas en el plan.
B. Lo mismo frente a las etiquetas humanas de la auditoría en test y test_geo (115 tuits), sin ponderar, con
   bootstrap estratificado por grupo de auditoría (como correction/02_modelos_vs_humano.py). Incluye LOCO (cada
   tuit auditado con el modelo que no vio su país) con las tres semillas y su diferencia pareada con el modelo
   completo. Esta fila se añadió el 20 nov. 2026, después de los primeros resultados, y no figura en el plan:
   sustituye a la fila LOCO de una semilla de 02_modelos_vs_humano.py. No cambia ninguna otra cifra, porque usa
   el mismo remuestreo y no consume sorteos nuevos.
C. LOCO: F1 de SF del modelo sin el país frente al modelo completo de la misma semilla, por país (test + test_geo
   del país) y en conjunto (cada tuit con el modelo que no vio su país), con las tres semillas.

Uso:  PRIV=/path/to/private python scripts/control/09_evaluar_control.py
Entradas: $PRIV/a_lustre/preds/pred_*.parquet (copias de $VH/out/train_hisp) y $PRIV/a_correccion/ids.csv (lo escribe
         scripts/correction/00_datos.py). Ninguna de las dos se distribuye.
Salidas: results/control/{control_ponderado,control_pares,control_humano,control_semillas,loco_semillas}.csv y
         results/control/resultados_control.md. control_semillas.csv (valores de cada semilla) se añadió el 20 nov. 2026
         con la fila LOCO de B; son los mismos valores cuya media y desviación típica ya estaban en las tablas.
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "correction"))
from comun import NBOOT, PRIV, REPO, SEED, cargar_ids  # noqa: E402

PRED = os.path.join(PRIV, "a_lustre", "preds")
OUT = os.path.join(REPO, "results", "control")
os.makedirs(OUT, exist_ok=True)
SEEDS = [42, 1337, 2024]
CONFIG = {"COL only": "solo_col", "COL + repeated COL negatives": "col_prior",
          "COL + easy negatives": "neg_faciles", "COL + hard negatives": "neg_dificiles",
          "+negatives": "solo_neg", "full": ""}
PARES = [("COL + repeated COL negatives", "COL only"), ("COL + easy negatives", "COL only"),
         ("COL + hard negatives", "COL + easy negatives"), ("+negatives", "COL + hard negatives"),
         ("+negatives", "COL only"), ("full", "+negatives")]
PAISES = ["Argentina", "Bolivia", "Chile", "Colombia", "Costa Rica", "Cuba", "Ecuador", "El Salvador", "Guatemala",
          "Honduras", "Mexico", "Nicaragua", "Panama", "Paraguay", "Peru", "Puerto Rico", "Republica Dominicana",
          "Spain", "USA", "Uruguay", "Venezuela"]


def archivo(pref, s):
    return os.path.join(PRED, f"pred_{pref + '_' if pref else ''}robertuito_seed{s}.parquet")


def leer(pref, s):
    return pd.read_parquet(archivo(pref, s)).drop_duplicates("id").set_index("id")


def metricas(W, y, P):
    tp = np.einsum("bn,mn->mb", W, (P & y).astype(float))
    pp = np.einsum("bn,mn->mb", W, P.astype(float))
    pos = W @ y.astype(float)
    prec = tp / np.maximum(pp, 1e-12)
    rec = tp / np.maximum(pos, 1e-12)[None]
    return prec, rec, 2 * prec * rec / np.maximum(prec + rec, 1e-12)


def q(v):
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


def archivo_loco(pais, s):
    return archivo(f"loco_{pais.replace(' ', '_')}", s)


def pred_loco(ids, paises, s):
    """Predicción de cada tuit con el modelo de la semilla s que no vio su país (ids y paises alineados)."""
    out = pd.Series(index=ids, dtype=object)
    for pais in pd.unique(paises):
        lo = pd.read_parquet(archivo_loco(pais, s)).drop_duplicates("id").set_index("id")
        m = np.asarray(paises == pais)
        out[ids[m]] = lo.pred.reindex(ids[m]).values
    assert out.notna().all()
    return out


def main():
    rng = np.random.default_rng(SEED)
    t = cargar_ids()
    confs = {c: p for c, p in CONFIG.items() if all(os.path.exists(archivo(p, s)) for s in SEEDS)}
    faltan = [c for c in CONFIG if c not in confs]
    L = ["# Controles de la ablación y LOCO con tres semillas", "",
         "Según `plan_analisis.md` (20 nov. 2026). RoBERTuito, semillas 42, 1337 y 2024.", ""]
    if faltan:
        L += [f"**Faltan predicciones de: {', '.join(faltan)}.**", ""]

    # ---------------------------------------------------------------- A. ponderado frente al consenso
    base = leer("", 42)
    g = base[(base.split == "test_geo") & (base.pais != "Colombia")][["label"]].join(t[["pais", "estrato", "pi"]])
    y = (g.label == "SF").to_numpy()
    w0 = (1 / g.pi).to_numpy()
    cel = (g.pais + "|" + g.estrato).to_numpy()
    P = {c: np.stack([(leer(p, s).pred.reindex(g.index) == "SF").to_numpy() for s in SEEDS]) for c, p in confs.items()}
    gam = rng.gamma(1.0, size=(NBOOT, len(g)))
    W = np.zeros_like(gam)
    for c in pd.unique(cel):
        idx = np.where(cel == c)[0]
        W[:, idx] = len(idx) * gam[:, idx] / gam[:, idx].sum(1, keepdims=True) * w0[idx][None]
    filas, boot, sem = [], {}, []
    for c in confs:
        pt = [m[:, 0] for m in metricas(w0[None], y, P[c])]
        bt = [m.mean(0) for m in metricas(W, y, P[c])]
        boot[c] = dict(zip("PRF", bt))
        r = {"config": c}
        for k, v, b in zip(("P", "R", "F1"), pt, bt):
            r[k], r[k + "_dt"] = v.mean(), v.std(ddof=0)
            r[k + "_lo"], r[k + "_hi"] = q(b)
        filas.append(r)
        sem += [{"referencia": "consenso", "config": c, "seed": s_, "P": pt[0][i], "R": pt[1][i], "F1": pt[2][i]}
                for i, s_ in enumerate(SEEDS)]
    A = pd.DataFrame(filas)
    A.to_csv(os.path.join(OUT, "control_ponderado.csv"), index=False)
    pares = []
    for a_, b_ in PARES:
        if a_ in confs and b_ in confs:
            for k, kk in (("P", "P"), ("R", "R"), ("F1", "F")):
                d = boot[a_][kk] - boot[b_][kk]
                pares.append({"par": f"{a_} − {b_}", "métrica": k, "dif": A.set_index("config").loc[a_, k] -
                              A.set_index("config").loc[b_, k], "lo": q(d)[0], "hi": q(d)[1], "referencia": "consenso"})
    L += [f"## A. Frente al consenso, ponderado (test_geo fuera de Colombia, n = {len(g):,}, SF = {int(y.sum())})", "",
          "Media de tres semillas; IC 95 % del bootstrap bayesiano estratificado por país × estrato (2.000 réplicas); "
          "DT = desviación típica entre semillas.", "",
          "| configuración | P | R | F1 | DT (P/R/F1) |", "|---|---|---|---|---|"]
    for r in A.itertuples():
        L.append(f"| {r.config} | {r.P:.3f} [{r.P_lo:.3f}, {r.P_hi:.3f}] | {r.R:.3f} [{r.R_lo:.3f}, {r.R_hi:.3f}] | "
                 f"{r.F1:.3f} [{r.F1_lo:.3f}, {r.F1_hi:.3f}] | {r.P_dt:.3f}/{r.R_dt:.3f}/{r.F1_dt:.3f} |")
    L += ["", "Cada semilla (" + ", ".join(map(str, SEEDS)) + "), frente al consenso. Los intervalos de arriba y los de las "
          "diferencias pareadas remuestrean tuits y no incluyen la variación entre semillas.", "",
          "| configuración | P | R | F1 |", "|---|---|---|---|"]
    for c in confs:
        v = [[f"{x[k]:.3f}" for x in sem if x["config"] == c] for k in ("P", "R", "F1")]
        L.append(f"| {c} | " + " | ".join(", ".join(x) for x in v) + " |")

    # ---------------------------------------------------------------- B. frente a las etiquetas humanas
    a = t[t.grupo.notna() & t.en_gold.astype(bool) & t.split.isin(["test", "test_geo"])]
    yh = (a.human == "SF").to_numpy()
    grupos = a.grupo.to_numpy()
    idx = np.stack([np.concatenate([rng.choice(np.where(grupos == gr)[0], (grupos == gr).sum())
                                    for gr in np.unique(grupos)]) for _ in range(NBOOT)])

    def prf(yy, pp):
        tp = (yy & pp).sum(-1)
        p_ = tp / np.maximum(pp.sum(-1), 1)
        r_ = tp / np.maximum(yy.sum(-1), 1)
        return p_, r_, np.where(p_ + r_ > 0, 2 * p_ * r_ / np.maximum(p_ + r_, 1e-12), 0.0)

    filas, bh = [], {}
    for c, p in confs.items():
        ps = np.stack([(leer(p, s).pred.reindex(a.index) == "SF").to_numpy() for s in SEEDS])
        pt = prf(yh[None], ps)
        bt = [m.mean(0) for m in prf(yh[idx][None], ps[:, idx])]
        bh[c] = dict(zip("PRF", bt))
        r = {"config": c}
        for k, v, b in zip(("P", "R", "F1"), pt, bt):
            r[k] = v.mean()
            r[k + "_lo"], r[k + "_hi"] = q(b)
        filas.append(r)
        sem += [{"referencia": "humana", "config": c, "seed": s_, "P": pt[0][i], "R": pt[1][i], "F1": pt[2][i]}
                for i, s_ in enumerate(SEEDS)]
    # LOCO frente a las etiquetas humanas, tres semillas (fila añadida después de los primeros resultados)
    loco_ok = [s for s in SEEDS if all(os.path.exists(archivo_loco(p, s)) for p in PAISES)]
    loco_h = len(loco_ok) == len(SEEDS) and "full" in confs
    pares_h = list(PARES)
    if loco_h:
        ps = np.stack([(pred_loco(a.index, a.country.to_numpy(), s) == "SF").to_numpy() for s in SEEDS])
        pt = prf(yh[None], ps)
        bt = [m.mean(0) for m in prf(yh[idx][None], ps[:, idx])]
        bh["LOCO"] = dict(zip("PRF", bt))
        r = {"config": "LOCO"}
        for k, v, b in zip(("P", "R", "F1"), pt, bt):
            r[k] = v.mean()
            r[k + "_lo"], r[k + "_hi"] = q(b)
        filas.append(r)
        loco_semilla = {"pred_SF": ps.sum(1), "TP": (ps & yh[None]).sum(1), "F1": pt[2]}
        sem += [{"referencia": "humana", "config": "LOCO", "seed": s_, "P": pt[0][i], "R": pt[1][i], "F1": pt[2][i]}
                for i, s_ in enumerate(SEEDS)]
        pares_h.append(("LOCO", "full"))
    Bh = pd.DataFrame(filas)
    Bh.to_csv(os.path.join(OUT, "control_humano.csv"), index=False)
    pd.DataFrame(sem).to_csv(os.path.join(OUT, "control_semillas.csv"), index=False)
    for a_, b_ in pares_h:
        if a_ in bh and b_ in bh:
            for k, kk in (("P", "P"), ("R", "R"), ("F1", "F")):
                d = bh[a_][kk] - bh[b_][kk]
                pares.append({"par": f"{a_} − {b_}", "métrica": k, "dif": Bh.set_index("config").loc[a_, k] -
                              Bh.set_index("config").loc[b_, k], "lo": q(d)[0], "hi": q(d)[1], "referencia": "humana"})
    pares = pd.DataFrame(pares)
    pares.to_csv(os.path.join(OUT, "control_pares.csv"), index=False)
    L += ["", "Diferencias pareadas frente al consenso:", "",
          pares[pares.referencia == "consenso"].drop(columns="referencia").round(3).to_markdown(index=False), "",
          f"## B. Frente a las etiquetas humanas (auditoría en test y test_geo, n = {len(a)}, SF humanos = {int(yh.sum())})",
          "", "Sin ponderar; media de tres semillas; IC del bootstrap estratificado por grupo de auditoría.", "",
          "| configuración | P | R | F1 |", "|---|---|---|---|"]
    for r in Bh.itertuples():
        L.append(f"| {r.config} | {r.P:.2f} [{r.P_lo:.2f}, {r.P_hi:.2f}] | {r.R:.2f} [{r.R_lo:.2f}, {r.R_hi:.2f}] | "
                 f"{r.F1:.2f} [{r.F1_lo:.2f}, {r.F1_hi:.2f}] |")
    if loco_h:
        L += ["", "En la fila LOCO cada tuit auditado se puntúa con el modelo de esa semilla que no vio su país. La fila "
              "se añadió después de los primeros resultados y no figura en el plan. "
              "Por semilla (" + ", ".join(map(str, SEEDS)) + "), SF predichos " +
              ", ".join(str(int(x)) for x in loco_semilla["pred_SF"]) + ", aciertos " +
              ", ".join(str(int(x)) for x in loco_semilla["TP"]) + " y F1 " +
              ", ".join(f"{x:.2f}" for x in loco_semilla["F1"]) + "."]
    L += ["", "Diferencias pareadas frente a las etiquetas humanas:", "",
          pares[pares.referencia == "humana"].drop(columns="referencia").round(3).to_markdown(index=False), ""]

    # ---------------------------------------------------------------- C. LOCO con tres semillas
    L += [f"## C. LOCO con las semillas {', '.join(map(str, loco_ok))}", ""]
    if loco_ok:
        filas, conj = [], {}
        for s in loco_ok:
            full = leer("", s)
            full = full[full.split.isin(["test", "test_geo"])]
            pl = pd.Series(index=full.index, dtype=object)
            for pais in PAISES:
                lo = pd.read_parquet(archivo_loco(pais, s)).drop_duplicates("id").set_index("id")
                ids = full.index[full.pais == pais]
                pl[ids] = lo.pred.reindex(ids).values
                yy = full.label[ids] == "SF"
                filas.append({"pais": pais, "seed": s, "n": len(ids), "n_SF": int(yy.sum()),
                              "F1_full": f1_score(yy, full.pred[ids] == "SF", zero_division=0),
                              "F1_loco": f1_score(yy, pl[ids] == "SF", zero_division=0)})
            conj[s] = (full, pl)
        d = pd.DataFrame(filas)
        d["dif"] = d.F1_loco - d.F1_full
        d.to_csv(os.path.join(OUT, "loco_semillas.csv"), index=False)
        r = d.groupby("pais").agg(n=("n", "first"), n_SF=("n_SF", "first"), F1_full=("F1_full", "mean"),
                                  F1_loco=("F1_loco", "mean"), dif=("dif", "mean"), dif_min=("dif", "min"),
                                  dif_max=("dif", "max")).sort_values("dif")
        # conjunto de los 20 países sin Colombia: diferencia de F1 con bootstrap estratificado por país
        full0 = conj[loco_ok[0]][0]
        m = (full0.pais != "Colombia").to_numpy()
        yy = (full0.label == "SF").to_numpy()[m]
        pa = full0.pais.to_numpy()[m]
        Pf = np.stack([(conj[s][0].pred.reindex(full0.index) == "SF").to_numpy()[m] for s in loco_ok])
        Pl = np.stack([(conj[s][1].reindex(full0.index) == "SF").to_numpy()[m] for s in loco_ok])
        f1 = lambda y_, p_: f1_score(y_, p_, zero_division=0)
        punto = np.mean([f1(yy, Pl[i]) - f1(yy, Pf[i]) for i in range(len(loco_ok))])
        por_semilla = [f1(yy, Pl[i]) - f1(yy, Pf[i]) for i in range(len(loco_ok))]
        bs = []
        ix_pais = [np.where(pa == p_)[0] for p_ in np.unique(pa)]
        for _ in range(NBOOT):
            ii = np.concatenate([rng.choice(ix, len(ix)) for ix in ix_pais])
            bs.append(np.mean([f1(yy[ii], Pl[i][ii]) - f1(yy[ii], Pf[i][ii]) for i in range(len(loco_ok))]))
        lo_, hi_ = q(bs)
        L += [f"Conjunto de los 20 países sin Colombia (test + test_geo, n = {int(m.sum()):,}, SF = {int(yy.sum())}): "
              f"F1 de LOCO − F1 del modelo completo = {punto:+.3f} [IC 95 % {lo_:+.3f}, {hi_:+.3f}] "
              f"(media de {len(loco_ok)} semillas; por semilla: {', '.join(f'{x:+.3f}' for x in por_semilla)}).", "",
              "Por país (media de las semillas; mín. y máx. entre semillas):", "",
              r.round(3).to_markdown(), ""]
    else:
        L += ["Todavía no están las predicciones LOCO de las tres semillas.", ""]
    open(os.path.join(OUT, "resultados_control.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
