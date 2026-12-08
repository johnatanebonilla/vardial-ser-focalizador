"""E6e. Protocolo de evaluación único del artículo de VarDial (Plan D, 4-nov-2026).

Conjunto principal: test_geo fuera de Colombia, ponderado por 1/pi (Horvitz-Thompson), media y desviación
de 3 semillas. test_geo se muestreó estratificando por la predicción del modelo colombiano v2, así que sin
ponderar las métricas describen una muestra enriquecida en SF predichos y no la población.

  1. Tabla única: v2 / solo_col / solo_neg / completo (RoBERTuito) y BETO; P, R, F1 de SF y macro-F1,
     ponderadas y sin ponderar; Colombia por clase y matriz de confusión.
  2. Robustez a la fuente de etiquetas: las mismas métricas con cinco referencias (Claude, Gemma, Mistral,
     SF estricto = 3 votos, SF laxo = >= 2 votos) y la tasa por diseño por país con cada una (rho con la principal).
  3. Umbral y prior de v2: AUPRC ponderada; v2 con el umbral que maximiza la F1 ponderada en val fuera de Colombia
     (si v2 no tiene val, se elige en el propio test_geo y se dice); corrección de prior por país (Saerens et al., 2002).
  4. LOCO agregado: delta de F1 SF (LOCO - completo) sobre los mismos ítems fuera de Colombia, bootstrap pareado
     por ítem; ruido entre semillas del completo como referencia.
  5. Mecanismo: qué predice hisp sobre los errores codificados de v2 que caen en test_geo.

Uso:  python scripts/06e_evaluacion_final.py
Salida: results/eval/evaluacion_final.md (+ evaluacion_final_*.csv)
"""
import glob
import os

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TR = os.path.join(BASE, "results", "eval", "train_hisp")
AN = os.path.join(BASE, "annotation")
OUT = os.path.join(BASE, "results", "eval")
LABELS = ["COP", "EC", "SF", "SH"]
SEEDS = [42, 1337, 2024]
CONFIG = {"v2 (COL only, original)": ["pred_v2.parquet"],
          "solo_col (COL only, hisp recipe)": [f"pred_solo_col_robertuito_seed{s}.parquet" for s in SEEDS],
          "solo_neg (COL + non-COL negatives)": [f"pred_solo_neg_robertuito_seed{s}.parquet" for s in SEEDS],
          "completo (hisp)": [f"pred_robertuito_seed{s}.parquet" for s in SEEDS],
          "completo BETO": [f"pred_beto_seed{s}.parquet" for s in SEEDS]}
NBOOT = 1000
rng = np.random.default_rng(42)


def prf(y, p, w=None):
    """P, R, F1 de SF y macro-F1, con pesos opcionales."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    y, p = np.asarray(y), np.asarray(p)
    out = {}
    f1s = []
    for c in LABELS:
        tp = (w * ((y == c) & (p == c))).sum()
        P = tp / max((w * (p == c)).sum(), 1e-9)
        R = tp / max((w * (y == c)).sum(), 1e-9)
        F = 2 * P * R / max(P + R, 1e-9)
        f1s.append(F)
        if c == "SF":
            out.update({"P_SF": P, "R_SF": R, "F1_SF": F})
    out["macro_F1"] = float(np.mean(f1s))
    return out


def carga(f):
    p = pd.read_parquet(os.path.join(TR, f))
    return p


def main():
    k = pd.read_csv(os.path.join(AN, "muestra", "clave.csv"))[["id", "pi", "estrato", "N_estrato", "n_estrato"]]
    may = pd.read_csv(os.path.join(AN, "consenso", "mayoria.csv")).set_index("id")
    fin = pd.read_csv(os.path.join(AN, "consenso", "final.csv")).set_index("id")
    pob = pd.read_csv(os.path.join(AN, "muestra", "poblacion.csv"))
    md = ["# Evaluación final (E6e): test_geo fuera de Colombia, ponderado por 1/π\n"]

    # ---- 1. tabla única
    filas, colombia = [], []
    for conf, archivos in CONFIG.items():
        for f in archivos:
            p = carga(f)
            g = p[(p.split == "test_geo") & (p.pais != "Colombia")].merge(k, on="id")
            w = 1 / g.pi
            r = {"config": conf, "archivo": f}
            r.update({f"{m}_w": v for m, v in prf(g.label, g.pred, w).items()})
            r.update({f"{m}_raw": v for m, v in prf(g.label, g.pred).items()})
            r["SF_pred_%_w"] = 100 * (w * (g.pred == "SF")).sum() / w.sum()
            filas.append(r)
            c = p[(p.split == "test_geo") & (p.pais == "Colombia")]
            cm = prf(c.label, c.pred)
            porclase = {cl: prf(c.label, c.pred)["macro_F1"] for cl in []}  # placeholder
            f1c = {}
            for cl in LABELS:
                tp = ((c.label == cl) & (c.pred == cl)).sum()
                P = tp / max((c.pred == cl).sum(), 1); R = tp / max((c.label == cl).sum(), 1)
                f1c[f"F1_{cl}"] = 2 * P * R / max(P + R, 1e-9)
            colombia.append({"config": conf, "archivo": f, **f1c, "n": len(c),
                             **{f"n_{cl}": int((c.label == cl).sum()) for cl in LABELS}})
    t = pd.DataFrame(filas)
    t.to_csv(os.path.join(OUT, "evaluacion_final_configs.csv"), index=False)
    cols = ["P_SF_w", "R_SF_w", "F1_SF_w", "macro_F1_w", "F1_SF_raw", "macro_F1_raw", "SF_pred_%_w"]
    g1 = t.groupby("config", sort=False)[cols]
    res = (g1.mean().round(3).astype(str) + " ± " + g1.std().fillna(0).round(3).astype(str))
    res["semillas"] = g1.size()
    n_test = len(carga(CONFIG["completo (hisp)"][0]).query("split == 'test_geo' and pais != 'Colombia'"))
    md += [f"## 1. Configuraciones (n = {n_test:,} tuits de 20 países; media ± DT entre semillas)\n",
           "`_w` = ponderado por 1/π (población); `_raw` = sin ponderar (muestra enriquecida en SF predichos por v2).\n",
           res.to_markdown(), ""]
    tc = pd.DataFrame(colombia)
    gc = tc.groupby("config", sort=False)[[f"F1_{c}" for c in LABELS]]
    resc = gc.mean().round(3).astype(str) + " ± " + gc.std().fillna(0).round(3).astype(str)
    md += [f"### Colombia, test_geo por clase (n = {tc.n.iloc[0]:,}; SF {tc.n_SF.iloc[0]}, COP {tc.n_COP.iloc[0]}, "
           f"SH {tc.n_SH.iloc[0]}, EC {tc.n_EC.iloc[0]})\n", resc.to_markdown(), "",
           "La macro-F1 de Colombia depende de 4 casos de EC; se informa por clase.\n"]
    for conf in ("v2 (COL only, original)", "completo (hisp)"):
        p = carga(CONFIG[conf][0]); c = p[(p.split == "test_geo") & (p.pais == "Colombia")]
        md += [f"Matriz de confusión, {conf} (filas: referencia):\n", pd.crosstab(c.label, c.pred).to_markdown(), ""]

    # ---- 2. robustez a la fuente de etiquetas
    votos_sf = (may.claude == "SF").astype(int) + (may.gemma_nothink == "SF").astype(int) + (may.mistral_nothink == "SF").astype(int)
    fuentes = {"consenso final": fin.etiqueta, "Claude": may.claude, "Gemma": may.gemma_nothink, "Mistral": may.mistral_nothink,
               "SF estricto (3 votos)": fin.etiqueta.where(votos_sf == 3, fin.etiqueta.where(fin.etiqueta != "SF", "COP")),
               "SF laxo (>= 2 votos)": fin.etiqueta.mask(votos_sf >= 2, "SF")}
    rob = []
    for nombre, ref in fuentes.items():
        for conf in ("v2 (COL only, original)", "solo_neg (COL + non-COL negatives)", "completo (hisp)"):
            vals = []
            for f in CONFIG[conf]:
                p = carga(f); g = p[(p.split == "test_geo") & (p.pais != "Colombia")].merge(k, on="id")
                g["ref"] = ref.reindex(g.id).values
                g = g[g.ref.isin(LABELS)]
                vals.append(prf(g.ref, g.pred, 1 / g.pi))
            v = pd.DataFrame(vals).mean()
            rob.append({"referencia": nombre, "config": conf, **v.round(3).to_dict(), "n": len(g)})
    rob = pd.DataFrame(rob)
    rob.to_csv(os.path.join(OUT, "evaluacion_final_fuentes.csv"), index=False)
    # tasa por diseño por fuente
    cl = pd.read_csv(os.path.join(AN, "muestra", "clave.csv")).set_index("id").join(fin)
    cl = cl[~cl.errata & ~cl.fusion & ~cl.retweeted]
    dis = {}
    for nombre, ref in fuentes.items():
        e = ref.reindex(cl.index)
        m = cl.assign(sf=(e == "SF"), noser=e.isin(["SIN_SER", "OTRA_LENGUA"]))
        m = m[e.isin(LABELS + ["SIN_SER", "OTRA_LENGUA"])]
        tasas = {}
        for pais, gp in m.groupby("pais"):
            N = pob[pob.pais == pais].set_index("estrato").N
            num = sum(N[s] * x.sf.mean() for s, x in gp.groupby("estrato"))
            den = sum(N[s] * (1 - x.noser.mean()) for s, x in gp.groupby("estrato"))
            den += sum(N[s] for s in N.index if s not in set(gp.estrato))
            tasas[pais] = 1000 * num / den
        dis[nombre] = pd.Series(tasas)
    dis = pd.DataFrame(dis)
    rhos = {c: dis[c].corr(dis["consenso final"], method="spearman") for c in dis.columns}
    dis.loc["ρ con consenso"] = pd.Series(rhos)
    dis.round(2).to_csv(os.path.join(OUT, "evaluacion_final_diseno_fuentes.csv"))
    md += ["## 2. Robustez a la fuente de etiquetas (ponderado; media de semillas)\n", rob.to_markdown(index=False), "",
           "Tasa de SF por diseño (‰) según la fuente de etiquetas:\n", dis.round(2).to_markdown(), ""]

    # ---- 3. umbral y prior de v2
    p2 = carga("pred_v2.parquet")
    tiene_val = (p2.split == "val").any()
    sel = p2[(p2.split == ("val" if tiene_val else "test_geo")) & (p2.pais != "Colombia")].merge(k, on="id", how="left")
    sel["w"] = 1 / sel.pi.fillna(sel.pi.median())
    mejor = max(np.arange(0.5, 0.999, 0.005), key=lambda u: prf(sel.label, np.where(sel.p_SF >= u, "SF", np.where(sel.pred == "SF", "COP", sel.pred)), sel.w)["F1_SF"])
    g = p2[(p2.split == "test_geo") & (p2.pais != "Colombia")].merge(k, on="id"); w = 1 / g.pi
    base = prf(g.label, g.pred, w)
    conu = prf(g.label, np.where(g.p_SF >= mejor, "SF", np.where(g.pred == "SF", "COP", g.pred)), w)
    auprc_v2 = average_precision_score(g.label == "SF", g.p_SF, sample_weight=w)
    ph = carga("pred_robertuito_seed42.parquet"); gh = ph[(ph.split == "test_geo") & (ph.pais != "Colombia")].merge(k, on="id")
    auprc_h = average_precision_score(gh.label == "SF", gh.p_SF, sample_weight=1 / gh.pi)
    # corrección de prior (EM de Saerens) por país sobre las 4 probabilidades
    filas_em = []
    for pais, gp in g.groupby("pais"):
        P = gp[[f"p_{c}" for c in LABELS]].to_numpy(); P = P / P.sum(1, keepdims=True)
        prior_tr = np.array([0.36, 0.17, 0.30, 0.16])          # composición del train de v2 (COP, EC, SF, SH)
        prior = prior_tr.copy()
        for _ in range(100):
            Q = P * (prior / prior_tr); Q /= Q.sum(1, keepdims=True)
            nuevo = np.average(Q, axis=0, weights=1 / gp.pi)
            if np.abs(nuevo - prior).max() < 1e-6:
                break
            prior = nuevo
        pred_em = np.array(LABELS)[Q.argmax(1)]
        filas_em.append(gp.assign(pred_em=pred_em))
    gem = pd.concat(filas_em)
    em = prf(gem.label, gem.pred_em, 1 / gem.pi)
    md += ["## 3. ¿Basta con recalibrar v2?\n",
           f"- AUPRC ponderada de SF fuera de Colombia: v2 {auprc_v2:.3f}; hisp {auprc_h:.3f}.",
           f"- v2 con umbral {mejor:.3f} elegido en {'val' if tiene_val else 'el propio test_geo (optimista)'} fuera de Colombia: "
           f"P {conu['P_SF']:.2f}, R {conu['R_SF']:.2f}, F1 {conu['F1_SF']:.2f} (sin umbral: P {base['P_SF']:.2f}, R {base['R_SF']:.2f}, F1 {base['F1_SF']:.2f}).",
           f"- v2 con corrección de prior por país (EM): P {em['P_SF']:.2f}, R {em['R_SF']:.2f}, F1 {em['F1_SF']:.2f}.",
           f"- Mediana de p(SF) de los falsos positivos de v2: {g[(g.pred == 'SF') & (g.label != 'SF')].p_SF.median():.3f}.\n"]

    # ---- 4. LOCO agregado
    full = carga("pred_robertuito_seed42.parquet").set_index("id")
    partes = []
    for f in sorted(glob.glob(os.path.join(TR, "pred_loco_*_robertuito_seed42.parquet"))):
        pais = os.path.basename(f)[len("pred_loco_"):-len("_robertuito_seed42.parquet")].replace("_", " ")
        if pais == "Colombia":
            continue
        lo = pd.read_parquet(f); lo = lo[(lo.pais == pais) & lo.split.isin(["test", "test_geo"])]
        lo = lo.assign(pred_full=full.loc[lo.id, "pred"].values)
        partes.append(lo)
    L = pd.concat(partes)
    y, pl, pf = (L.label == "SF").to_numpy(), (L.pred == "SF").to_numpy(), (L.pred_full == "SF").to_numpy()
    def f1(y, p):
        tp = (y & p).sum(); P = tp / max(p.sum(), 1); R = tp / max(y.sum(), 1); return 2 * P * R / max(P + R, 1e-9)
    d0 = f1(y, pl) - f1(y, pf)
    idx = np.arange(len(L)); deltas = []
    for _ in range(NBOOT):
        b = rng.choice(idx, len(idx)); deltas.append(f1(y[b], pl[b]) - f1(y[b], pf[b]))
    lo_ci, hi_ci = np.percentile(deltas, [2.5, 97.5])
    ruido = []
    for s in SEEDS:
        ps = carga(f"pred_robertuito_seed{s}.parquet"); ps = ps[ps.split.isin(["test", "test_geo"]) & (ps.pais != "Colombia")]
        ruido.append(f1((ps.label == "SF").to_numpy(), (ps.pred == "SF").to_numpy()))
    md += ["## 4. LOCO agregado (test + test_geo fuera de Colombia, mismos ítems)\n",
           f"- F1 SF con el modelo LOCO de cada país: {f1(y, pl):.3f}; con el completo (semilla 42): {f1(y, pf):.3f}; "
           f"Δ = {d0:+.3f} [{lo_ci:+.3f}, {hi_ci:+.3f}] (bootstrap pareado, {NBOOT} réplicas, n = {len(L):,}).",
           f"- Ruido entre las 3 semillas del completo en el mismo conjunto: F1 SF {np.mean(ruido):.3f} ± {np.std(ruido, ddof=1):.3f}.\n"]

    # ---- 5. mecanismo
    e = pd.read_csv(os.path.join(OUT, "errores_v2_muestra.csv"))
    e = e[e.id.isin(full.index)].assign(pred_hisp=lambda d: full.loc[d.id, "pred"].values)
    NOM = {"A": "yuxtaposición sin puntuación", "B": "errata u otra palabra", "C": "formas de ir / otros valores",
           "D": "homografía a la izquierda", "S": "verbo dentro del sujeto", "E": "otra construcción con ser", "F": "otra lengua / ilegible"}
    mec = e.groupby("categoria").agg(n=("id", "size"), corregidos=("pred_hisp", lambda s: (s != "SF").mean())).rename(index=NOM)
    mec.loc["total"] = [len(e), (e.pred_hisp != "SF").mean()]
    md += ["## 5. Qué hace hisp con los errores de v2 que caen en test_geo\n", mec.round(2).to_markdown(), ""]
    with open(os.path.join(OUT, "evaluacion_final.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
