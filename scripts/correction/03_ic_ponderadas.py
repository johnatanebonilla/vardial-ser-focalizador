"""Opción a, tarea 3. Intervalos por bootstrap estratificado para P, R y F1 de SF ponderadas (1/pi) en test_geo fuera
de Colombia (Tabla 2, main.tex:145-149; results/eval/evaluacion_final_configs.csv) y para las diferencias pareadas.

Remuestreo: bootstrap bayesiano (Rubin 1981) dentro de país × estrato: pesos Dirichlet(1, …, 1) sobre las filas de
cada celda, multiplicados por 1/pi. Las cinco configuraciones (y sus semillas) se puntúan con los mismos pesos en
cada réplica, así que las diferencias son pareadas. Métrica de una configuración = media de sus semillas.

Celdas sin SF. Con el remuestreo simple, una celda sin ningún SF en la muestra no aporta varianza al recall aunque su
población (S4 y C0 son dos tercios de los tuits) pueda tener SF. Columna "suavizada": en cada celda sin SF se
añade un pseudo-tuit SF con peso Dirichlet 0.5 · n_h / n_s (medio tuit de Jeffreys por tipo de estrato, repartido
entre los países según su n). Sus predicciones son las de un SF real sorteado del mismo tipo de estrato en otros
países (para S4 y C0, que no tienen ninguno, de S3, el estrato más bajo con SF). La estimación puntual no cambia.

Uso: python 03_ic_ponderadas.py      Salidas: out/ic_ponderadas.csv, out/ic_ponderadas_pares.csv, out/ic_ponderadas.md
"""
import os

import numpy as np
import pandas as pd

from comun import NBOOT, OUT, PRIV, SEED, cargar_ids

PRED = os.path.join(PRIV, "a_lustre", "preds")
SEEDS = [42, 1337, 2024]
CONFIG = {"v2": ["pred_v2"], "COL only": [f"pred_solo_col_robertuito_seed{s}" for s in SEEDS],
          "+negatives": [f"pred_solo_neg_robertuito_seed{s}" for s in SEEDS],
          "full": [f"pred_robertuito_seed{s}" for s in SEEDS], "full, BETO": [f"pred_beto_seed{s}" for s in SEEDS]}
PARES = [("full", "+negatives"), ("full", "v2"), ("+negatives", "v2"), ("COL only", "v2"), ("full", "full, BETO"),
         ("full", "COL only")]
DONANTE = {"S4": "S3", "C0": "S3"}


def metricas(W, y, P):
    """W: (B, n) pesos; y: (n,) bool; P: (m, n) bool. Devuelve P, R, F1 de forma (m, B)."""
    tp = np.einsum("bn,mn->mb", W, (P & y).astype(float))
    pp = np.einsum("bn,mn->mb", W, P.astype(float))
    pos = W @ y.astype(float)
    prec = tp / np.maximum(pp, 1e-12); rec = tp / np.maximum(pos, 1e-12)[None]
    return prec, rec, 2 * prec * rec / np.maximum(prec + rec, 1e-12)


def main():
    rng = np.random.default_rng(SEED)
    t = cargar_ids()
    base = pd.read_parquet(os.path.join(PRED, "pred_v2.parquet"))
    g = base[(base.split == "test_geo") & (base.pais != "Colombia")][["id", "label"]].set_index("id")
    g = g.join(t[["pais", "estrato", "pi"]])
    archivos = [f for fs in CONFIG.values() for f in fs]
    P = np.stack([(pd.read_parquet(os.path.join(PRED, f + ".parquet")).set_index("id").pred.reindex(g.index) == "SF").to_numpy()
                  for f in archivos])
    y = (g.label == "SF").to_numpy()
    w0 = (1 / g.pi).to_numpy()
    n = len(g)
    cel = (g.pais + "|" + g.estrato).to_numpy()
    celdas = pd.unique(cel)

    # punto
    Pt, Rt, Ft = metricas(w0[None], y, P)

    # bootstrap bayesiano por celda: Gamma(1) normalizado dentro de la celda (= Dirichlet), × n_h / pi
    gam = rng.gamma(1.0, size=(NBOOT, n))
    W = np.zeros((NBOOT, n))
    # pseudo-tuits para celdas sin SF
    sf_tipo = {e: np.where(y & (g.estrato.to_numpy() == e))[0] for e in pd.unique(g.estrato)}
    n_tipo = g.estrato.value_counts()
    ps_w, ps_pred = [], []
    for c in celdas:
        idx = np.where(cel == c)[0]
        nh = len(idx)
        s = gam[:, idx].sum(1, keepdims=True)
        W[:, idx] = nh * gam[:, idx] / s * w0[idx][None]
        if not y[idx].any():
            e = g.estrato.iloc[idx[0]]
            alfa = 0.5 * nh / n_tipo[e]
            gps = rng.gamma(alfa, size=NBOOT)
            don = sf_tipo[DONANTE.get(e, e)]
            don = don[g.pais.to_numpy()[don] != g.pais.iloc[idx[0]]] if len(don) else don
            if len(don) == 0:
                don = sf_tipo["S3"]
            elegido = rng.choice(don, NBOOT)
            tot = s[:, 0] + gps
            ps_w.append((nh * gps / tot * w0[idx[0]], nh * s[:, 0] / tot))   # peso del pseudo y factor de las reales
            ps_pred.append((c, idx, elegido))
    Pb, Rb, Fb = metricas(W, y, P)

    def suavizado(usar):
        """Reales reescaladas + pseudo-tuits SF en las celdas sin SF cuyo estrato está en `usar`."""
        Ws = W.copy()
        tp = np.einsum("bn,mn->mb", W, (P & y).astype(float)) * 0
        pp, pos = tp.copy(), np.zeros(NBOOT)
        for (wps, fac), (c, idx, el) in zip(ps_w, ps_pred):
            if g.estrato.iloc[idx[0]] not in usar:
                continue
            Ws[:, idx] = W[:, idx] * (fac / len(idx))[:, None]          # = W · s / (s + g_pseudo)
            tp += P[:, el] * wps[None]; pp += P[:, el] * wps[None]; pos += wps
        tp += np.einsum("bn,mn->mb", Ws, (P & y).astype(float))
        pp += np.einsum("bn,mn->mb", Ws, P.astype(float))
        pos += Ws @ y.astype(float)
        Ps = tp / np.maximum(pp, 1e-12); Rs = tp / pos[None]
        return Ps, Rs, 2 * Ps * Rs / np.maximum(Ps + Rs, 1e-12)

    con_sf = [e for e in pd.unique(g.estrato) if e not in DONANTE]
    var = {"": (Pb, Rb, Fb), "_suav": suavizado(con_sf), "_suav_todo": suavizado(list(pd.unique(g.estrato)))}

    q = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
    pos_ = {c: [archivos.index(f) for f in fs] for c, fs in CONFIG.items()}
    filas, mb = [], {}
    for c, ix in pos_.items():
        r = {"config": c, "semillas": len(ix)}
        for k, (nombre, pt) in enumerate([("P", Pt), ("R", Rt), ("F1", Ft)]):
            r[nombre] = pt[ix, 0].mean()
            for suf, arr in var.items():
                v = arr[k][ix].mean(0)
                mb[(c, nombre, suf)] = v
                r[f"{nombre}_lo{suf}"], r[f"{nombre}_hi{suf}"] = q(v)
            r[f"{nombre}_DT_semillas"] = pt[ix, 0].std(ddof=0)
        filas.append(r)
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(OUT, "ic_ponderadas.csv"), index=False)
    pares = []
    for a_, b_ in PARES:
        for m in ["P", "R", "F1"]:
            fila = {"par": f"{a_} − {b_}", "métrica": m,
                    "dif": res.set_index("config").loc[a_, m] - res.set_index("config").loc[b_, m]}
            for suf in var:
                d = mb[(a_, m, suf)] - mb[(b_, m, suf)]
                fila[f"lo{suf}"], fila[f"hi{suf}"] = q(d)
            pares.append(fila)
    pares = pd.DataFrame(pares)
    pares.to_csv(os.path.join(OUT, "ic_ponderadas_pares.csv"), index=False)

    n_s4c0 = sum(g.estrato.iloc[idx[0]] in DONANTE for _, (c, idx, el) in zip(ps_w, ps_pred))
    L = ["## Tarea 3. Intervalos para las métricas ponderadas (test_geo fuera de Colombia, n = "
         f"{n:,}; celdas país × estrato {len(celdas)}, sin SF {len(ps_pred)}, de ellas {n_s4c0} en S4 o C0)\n",
         "Media de semillas. IC 95 %: bootstrap bayesiano estratificado (2.000 réplicas). *suav.*: medio pseudo-SF de "
         "Jeffreys por tipo de estrato en las celdas sin SF de E0, S1-S3, SH y EC (S4 y C0 quedan en cero); "
         "*suav. todo*: también en S4 y C0.\n",
         "| config | P | R | F1 | P suav. | R suav. | F1 suav. | P suav. todo | R suav. todo | F1 suav. todo | DT semillas (P/R/F1) |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.config} | {r.P:.3f} [{r.P_lo:.3f}, {r.P_hi:.3f}] | {r.R:.3f} [{r.R_lo:.3f}, {r.R_hi:.3f}] | "
                 f"{r.F1:.3f} [{r.F1_lo:.3f}, {r.F1_hi:.3f}] | [{r.P_lo_suav:.3f}, {r.P_hi_suav:.3f}] | "
                 f"[{r.R_lo_suav:.3f}, {r.R_hi_suav:.3f}] | [{r.F1_lo_suav:.3f}, {r.F1_hi_suav:.3f}] | "
                 f"[{r.P_lo_suav_todo:.3f}, {r.P_hi_suav_todo:.3f}] | [{r.R_lo_suav_todo:.3f}, {r.R_hi_suav_todo:.3f}] | "
                 f"[{r.F1_lo_suav_todo:.3f}, {r.F1_hi_suav_todo:.3f}] | "
                 f"{r.P_DT_semillas:.3f}/{r.R_DT_semillas:.3f}/{r.F1_DT_semillas:.3f} |")
    L += ["", "Diferencias pareadas:\n", pares.round(3).to_markdown(index=False), ""]
    open(os.path.join(OUT, "ic_ponderadas.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
