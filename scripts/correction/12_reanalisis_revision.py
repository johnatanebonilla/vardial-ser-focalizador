"""Checks added in the revision of 8 Dec. 2026, all on files that already exist.
No tweet is relabelled and no model is trained.

  A  gaps between levels when strata S4 and C0 receive a pooled Jeffreys rate (one draw for all countries, and an
     independent draw per country), with the replicates of 07_tabla_paises.py;
  B  country rates when the rows of E0-S3 outside the audited cells receive the share of the cell without SF votes;
  C  Spain with the confirmation rate of the hand coding (44 of 61) instead of the rates of the linguists;
  D  the Colombian model with a tuned threshold and with the base-rate correction, against the human labels;
  E  SF precision and recall of each family in the guideline control;
  F  composition of the audit by country and stratum against the cells it was drawn from;
  G  audit tweets that contain a form covered by the four clarifications.

Uso: PRIV=/path/to/private python scripts/correction/12_reanalisis_revision.py
Salidas: results/correction/revision.md and revision_claves.csv (key, value). No tweet text is written.
"""
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun  # noqa: E402
from comun import NBOOT, ORDEN_PAIS, PAISES_NIVEL, SEED, DosFases, estimar, ic  # noqa: E402

REPO, PRIVADO, OUT = comun.REPO, comun.PRIV, comun.OUT
LABELS = ["COP", "EC", "SF", "SH"]
L, K = [], {}


def p(*a):
    s = " ".join(str(x) for x in a)
    L.append(s)
    print(s)


def clave(k, v):
    K[k] = v


def f2(x):
    return f"{x:.2f}"


def prf(y, q, w=None):
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    tp = (w * (y & q)).sum()
    P = tp / max((w * q).sum(), 1e-12)
    R = tp / max((w * y).sum(), 1e-12)
    return P, R, (2 * P * R / (P + R) if P + R else 0.0)


def gaps(bs, nombre):
    """min of the upper level minus max of the lower one, and difference of level means, per replicate."""
    out = {}
    for arriba, abajo in [("core", "secondary"), ("secondary", "floor")]:
        A = np.array([bs[x] for x in PAISES_NIVEL[arriba]])
        Z = np.array([bs[x] for x in PAISES_NIVEL[abajo]])
        for est, v in [("minmax", A.min(0) - Z.max(0)), ("medias", A.mean(0) - Z.mean(0))]:
            lo, hi = ic(v)
            out[(arriba, est)] = (np.median(v), lo, hi)
            p(f"| {nombre} | {arriba} − {abajo} | {est} | {np.median(v):.2f} | [{lo:.2f}, {hi:.2f}] | {(v > 0).mean():.3f} |")
            clave(f"A_{nombre}_{arriba}_{est}_lo", lo)
            clave(f"A_{nombre}_{arriba}_{est}_hi", hi)
            clave(f"A_{nombre}_{arriba}_{est}_ppos", (v > 0).mean())
    return out


def sobre_espana(pt, bs, esp_bs=None):
    e = bs["spain"] if esp_bs is None else esp_bs
    return [x for x in ORDEN_PAIS if x != "spain" and ic(bs[x] - e)[0] > 0]


# =============================================================================================================== A
p("# Final revision: checks on existing files (8 Dec. 2026)\n")
p("## A. Gaps between levels without the zero assumption in S4 and C0\n")
d = DosFases()
pt = d.puntual(d.r0)
bs = d.replicas(d.rb)
bs_z = d.replicas(d.rb, zero_draw=d.zero)
ind = {e: d.rng.beta(0.5, d.n_cero[e] + 0.5, (len(ORDEN_PAIS), NBOOT)) for e in ["S4", "C0"]}   # as in 07
bs_i = {x: estimar(d.cnt, d.pob[d.pob.pais == x], d.rb, True, cnt_boot=d.cb,
                   zero_draw={e: ind[e][i] for e in ind})[x] for i, x in enumerate(ORDEN_PAIS)}
tp = pd.read_csv(os.path.join(REPO, "results", "correction", "tabla_paises.csv")).set_index("pais")
for x in ["venezuela", "panama"]:                                   # same replicates as the published table
    lo, hi = ic(bs_i[x] - bs_i["spain"])
    assert abs(lo - tp.loc[x, "dif_espana_jeffind_lo"]) < 1e-9 and abs(hi - tp.loc[x, "dif_espana_jeffind_hi"]) < 1e-9
p("The replicates reproduce the differences from Spain of `tabla_paises.csv` (Venezuela and Panama, independent draw).\n")
p("| S4 and C0 | contrast | statistic | median | 95% interval | share of replicates above zero |")
p("|---|---|---|---|---|---|")
gaps(bs, "cero")
gaps(bs_z, "jeffreys_comun")
gaps(bs_i, "jeffreys_pais")
p("")
for nombre, b in [("cero", bs), ("jeffreys_comun", bs_z), ("jeffreys_pais", bs_i)]:
    s = sobre_espana(pt, b)
    p(f"- Above Spain, {nombre}: {len(s)} ({', '.join(s)}).")
    clave(f"A_{nombre}_sobre_espana", len(s))
# pairwise: each core country against each secondary country, independent draw
for c in PAISES_NIVEL["core"]:
    for s in PAISES_NIVEL["secondary"]:
        lo, hi = ic(bs_i[c] - bs_i[s])
        p(f"- independent draw, {c} − {s}: [{lo:.2f}, {hi:.2f}]")
        clave(f"A_ind_{c}_{s}_lo", lo)
p("")

# =============================================================================================================== B
p("## B. Rows of E0-S3 outside the audited cells\n")
t0 = comun.cargar_ids()
g = t0.en_gold.astype(bool)
fuera = g & (t0.celda == "fuera") & t0.estrato.isin(["E0", "S1", "S2", "S3"])
gs, ms = t0.g_sf.astype(bool), t0.m_sf.astype(bool)
un_voto = fuera & (gs ^ ms)
p(f"Rows of E0-S3 in the reference set outside the cells: {int(fuera.sum())}; with a single SF vote from Gemma or "
  f"Mistral: {int(un_voto.sum())}; of these, consensus SF: {int((un_voto & (t0.label == 'SF')).sum())}.")
clave("B_fuera", int(fuera.sum()))
clave("B_un_voto", int(un_voto.sum()))
p("By stratum (all rows outside the cells / single-vote rows):")
for e in ["E0", "S1", "S2", "S3"]:
    p(f"- {e}: {int((fuera & (t0.estrato == e)).sum())} / {int((un_voto & (t0.estrato == e)).sum())}")
orig = comun.cargar_ids
res_b = {}
for nombre, mask in [("un_voto", un_voto), ("todas", fuera)]:
    tm = t0.copy()
    tm.loc[mask & (tm.label != "SF"), "celda"] = "N"               # they receive the share of the cell without votes
    comun.cargar_ids = lambda tm=tm: tm
    dm = DosFases()
    comun.cargar_ids = orig
    assert dm.kn == d.kn                                           # the audited shares do not change
    ptm, bsm = dm.puntual(dm.r0), dm.replicas(dm.rb)
    res_b[nombre] = (ptm, bsm)
    p(f"\n### Variant {nombre}: {int((mask & (t0.label != 'SF')).sum())} rows receive the share of cell N "
      f"({d.kn['N'][0]}/{d.kn['N'][1]})\n")
    p("| country | corrected (main) | variant | 95% interval |")
    p("|---|---|---|---|")
    for x in ORDEN_PAIS:
        lo, hi = ic(bsm[x])
        p(f"| {x} | {pt[x]:.2f} | {ptm[x]:.2f} | [{lo:.2f}, {hi:.2f}] |")
        clave(f"B_{nombre}_{x}", ptm[x])
    p("")
    p("| S4 and C0 | contrast | statistic | median | 95% interval | share above zero |")
    p("|---|---|---|---|---|---|")
    gaps(bsm, f"B_{nombre}")
    A = [ptm[x] for x in PAISES_NIVEL["core"]]
    S = [ptm[x] for x in PAISES_NIVEL["secondary"]]
    Fl = [ptm[x] for x in PAISES_NIVEL["floor"]]
    p(f"\nPoint estimates: core {min(A):.2f}-{max(A):.2f}, secondary {min(S):.2f}-{max(S):.2f}, floor "
      f"{min(Fl):.2f}-{max(Fl):.2f}; core − secondary gap {min(A) - max(S):.2f}, secondary − floor gap "
      f"{min(S) - max(Fl):.2f}.")
    for k, v in [("core_min", min(A)), ("core_max", max(A)), ("sec_min", min(S)), ("sec_max", max(S)),
                 ("floor_min", min(Fl)), ("floor_max", max(Fl)), ("gap_core", min(A) - max(S)),
                 ("gap_sec", min(S) - max(Fl)), ("spain", ptm["spain"])]:
        clave(f"B_{nombre}_{k}", v)
    s = sobre_espana(ptm, bsm)
    p(f"Above Spain: {len(s)} ({', '.join(s)}).")
    clave(f"B_{nombre}_sobre_espana", len(s))
    aum = [ptm[x] - pt[x] for x in ORDEN_PAIS]
    p(f"Rise of the corrected rate: {min(aum):.2f} to {max(aum):.2f} ‰ (median {np.median(aum):.2f}).")
    clave(f"B_{nombre}_aum_min", min(aum))
    clave(f"B_{nombre}_aum_max", max(aum))
p("")

# =============================================================================================================== C
p("## C. Spain with the confirmation rate of the hand coding\n")
ty = comun.tipos(t0, pd.Series(False, index=t0.index))
esp = (t0.pais == "spain") & g & (t0.label == "SF")
p(f"Spanish consensus SF in the reference set: {int(esp.sum())} "
  f"({ty[esp].value_counts().to_dict()}).")
assert int(esp.sum()) == 61
rngc = np.random.default_rng(SEED + 1)
y_orig = comun.y_por_tipo
pob_es = d.pob[d.pob.pais == "spain"]
for nombre, k in [("mano_44", 44), ("mano_49", 49)]:
    h0 = k / 61
    hb = rngc.binomial(61, h0, NBOOT) / 61

    def y_mano(r, corregido, h=None):
        y = y_orig(r, corregido)
        y.update({"U_floor": h, "D_sf": h, "fuera_sf": h})
        return y
    comun.y_por_tipo = lambda r, c: y_mano(r, c, h0)
    e0 = estimar(d.cnt, pob_es, d.r0, True)["spain"][0]
    comun.y_por_tipo = lambda r, c: y_mano(r, c, hb)
    eb = estimar(d.cnt, pob_es, d.rb, True, cnt_boot=d.cb)["spain"]
    comun.y_por_tipo = y_orig
    lo, hi = ic(eb)
    s = sobre_espana(pt, bs, esp_bs=eb)
    piso = [x for x in s if x in PAISES_NIVEL["floor_todos"]]
    p(f"- {nombre} ({k}/61 = {h0:.2f}): Spain {e0:.2f} ‰ [{lo:.2f}, {hi:.2f}] (main {pt['spain']:.2f}); countries above "
      f"Spain {len(s)} ({', '.join(s)}), of them at the floor {len(piso)}.")
    clave(f"C_{nombre}_espana", e0)
    clave(f"C_{nombre}_espana_lo", lo)
    clave(f"C_{nombre}_espana_hi", hi)
    clave(f"C_{nombre}_sobre", len(s))
    clave(f"C_{nombre}_sobre_piso", len(piso))
# vote patterns of the 61 Spanish SF
cs = t0.claude_sf.astype(str).isin(["True", "1", "1.0"])
un = esp & cs & gs & ms
p(f"- Of the 61, unanimous SF: {int(un.sum())}; by cell: {t0.celda[esp].value_counts().to_dict()}.")
clave("C_unanimes_61", int(un.sum()))
p("")

# =============================================================================================================== D
p("## D. Threshold and base-rate correction of the Colombian model against the human labels\n")
p2 = pd.read_parquet(os.path.join(PRIVADO, "a_lustre", "preds", "pred_v2.parquet"))
k = t0[["pi"]].reset_index()
sel = p2[(p2.split == "val") & (p2.pais != "Colombia")].merge(k, on="id", how="left")
sel["w"] = 1 / sel.pi.fillna(sel.pi.median())


def con_umbral(x, u):
    return np.where(x.p_SF >= u, "SF", np.where(x.pred == "SF", "COP", x.pred))


mejor = max(np.arange(0.5, 0.999, 0.005),
            key=lambda u: prf((sel.label == "SF").to_numpy(), con_umbral(sel, u) == "SF", sel.w)[2])
gg = p2[(p2.split == "test_geo") & (p2.pais != "Colombia")].merge(k, on="id")
w = 1 / gg.pi
yb = (gg.label == "SF").to_numpy()
base = prf(yb, (gg.pred == "SF").to_numpy(), w)
umb = prf(yb, con_umbral(gg, mejor) == "SF", w)
prior_tr = np.array([0.36, 0.17, 0.30, 0.16])
priors = {}
pred_em = pd.Series(index=gg.index, dtype=object)
for pais, gp in gg.groupby("pais"):
    P = gp[[f"p_{c}" for c in LABELS]].to_numpy()
    P = P / P.sum(1, keepdims=True)
    prior = prior_tr.copy()
    for _ in range(100):
        Q = P * (prior / prior_tr)
        Q /= Q.sum(1, keepdims=True)
        nuevo = np.average(Q, axis=0, weights=1 / gp.pi)
        if np.abs(nuevo - prior).max() < 1e-6:
            break
        prior = nuevo
    priors[pais] = prior
    pred_em[gp.index] = np.array(LABELS)[Q.argmax(1)]
em = prf(yb, (pred_em == "SF").to_numpy(), w)
p(f"On test_geo outside Colombia (n = {len(gg):,}), weighted, against the consensus: no change P {base[0]:.2f} R "
  f"{base[1]:.2f} F1 {base[2]:.2f}; threshold {mejor:.3f} chosen on the validation set P {umb[0]:.2f} R {umb[1]:.2f} "
  f"F1 {umb[2]:.2f}; base-rate correction (EM per country) P {em[0]:.2f} R {em[1]:.2f} F1 {em[2]:.2f}.")
clave("D_umbral", mejor)
for nombre, v in [("base", base), ("umbral", umb), ("em", em)]:
    for m, x in zip("PRF", v):
        clave(f"D_cons_{nombre}_{m}", x)
sf_prior = pd.Series({x: v[2] for x, v in priors.items()})
p(f"Estimated prior of SF per country (EM): {sf_prior.min():.3f} to {sf_prior.max():.3f}, against .30 in training.")
a = t0[t0.grupo.notna()].join(p2.set_index("id")[["split", "p_COP", "p_EC", "p_SF", "p_SH", "pred"]], how="inner",
                              rsuffix="_p")
a = a[a.split_p.isin(["test", "test_geo"])] if "split_p" in a else a[a.split.isin(["test", "test_geo"])]
yh = (a.human == "SF").to_numpy()
assert len(a) == 115 and yh.sum() == 19, (len(a), yh.sum())
pais_pred = p2.set_index("id").pais.reindex(a.index)
Pa = a[[f"p_{c}" for c in LABELS]].to_numpy()
Pa = Pa / Pa.sum(1, keepdims=True)
Qa = Pa * np.array([priors[x] / prior_tr for x in pais_pred])
q_em = np.array(LABELS)[Qa.argmax(1)] == "SF"
p("\nOn the 115 audit tweets of test and test_geo (19 human SF), unweighted:\n")
p("| Colombian model | accepted / predicted | P | R | F1 |")
p("|---|---|---|---|---|")
for nombre, q in [("base", (a.pred == "SF").to_numpy()), ("umbral", con_umbral(a, mejor) == "SF"), ("em", q_em)]:
    P_, R_, F_ = prf(yh, q)
    p(f"| {nombre} | {int((yh & q).sum())}/{int(q.sum())} | {P_:.2f} | {R_:.2f} | {F_:.2f} |")
    clave(f"D_hum_{nombre}_acc", int((yh & q).sum()))
    clave(f"D_hum_{nombre}_pred", int(q.sum()))
    for m, x in zip("PRF", (P_, R_, F_)):
        clave(f"D_hum_{nombre}_{m}", x)
p("")

# =============================================================================================================== E
p("## E. SF precision and recall of each family in the guideline control\n")
hum = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv")).set_index("id").human
V3 = os.path.join(REPO, "data", "v3_labels")


def etiquetas(parte, ronda):
    return pd.DataFrame({f: pd.read_csv(os.path.join(V3, f"{parte}_{ronda}_{tag}.csv")).set_index("id").etiqueta
                         for f, tag in [("claude", "claude"), ("gemma", "gemma_v3"), ("mistral", "mistral_v3")]})


def mayoria(e):
    def una(r):
        c = r.value_counts()
        return c.index[0] if c.iloc[0] >= 2 else "SIN_MAYORIA"
    return e.apply(una, axis=1)


p("| part | annotator | without the test (acc./pred., found/human) | with the test |")
p("|---|---|---|---|")
for parte, con, nombre in [("sellado", "FINAL", "held-out"), ("ajuste", "R1", "tuning")]:
    sin_, con_ = etiquetas(parte, "CTRL"), etiquetas(parte, con)
    sin_["majority"], con_["majority"] = mayoria(sin_[["claude", "gemma", "mistral"]]), mayoria(con_[["claude", "gemma", "mistral"]])
    y = (hum.reindex(sin_.index) == "SF").to_numpy()
    for f in ["claude", "gemma", "mistral", "majority"]:
        c = []
        for e in (sin_, con_):
            q = (e[f].reindex(sin_.index) == "SF").to_numpy()
            c.append((int((y & q).sum()), int(q.sum()), int(y.sum())))
        p(f"| {nombre} | {f} | {c[0][0]}/{c[0][1]}, {c[0][0]}/{c[0][2]} | {c[1][0]}/{c[1][1]}, {c[1][0]}/{c[1][2]} |")
        for j, cond in enumerate(["sin", "con"]):
            clave(f"E_{parte}_{f}_{cond}_acc", c[j][0])
            clave(f"E_{parte}_{f}_{cond}_pred", c[j][1])
            clave(f"E_{parte}_{f}_{cond}_hum", c[j][2])
p("")

# =============================================================================================================== F
p("## F. Composition of the audit against the cells it was drawn from\n")
rngf = np.random.default_rng(SEED + 2)
aud = t0.grupo.notna()
gm_ = gs & ms
marco = {"sf_consenso": t0.celda.astype(str).str.startswith("U_") | (aud & (t0.grupo == "sf_consenso")),
         "no_sf_consenso_E0": (t0.celda == "N") | (aud & (t0.grupo == "no_sf_consenso_E0")),
         "disputado": ((t0.celda == "D") & ~(cs & (gs ^ ms))) | (aud & (t0.grupo == "disputado"))}
p("Monte Carlo test of a simple random draw without replacement from the cell (20,000 draws; the statistic is the "
  "chi-square distance between the audited counts and their expectation).\n")
p("| audit group | cell rows | audited | by country, p | by stratum, p | by level, p |")
p("|---|---|---|---|---|---|")
nivel = t0.nivel.fillna("floor") if "nivel" in t0 else None
for grupo, m in marco.items():
    fr = t0[m]
    au = t0[aud & (t0.grupo == grupo)]
    assert au.index.isin(fr.index).all()
    ps = []
    for col in ["pais", "estrato", "nivel"]:
        N = fr[col].value_counts().sort_index()
        obs = au[col].value_counts().reindex(N.index, fill_value=0).to_numpy()
        esp_ = len(au) * N.to_numpy() / N.sum()
        chi = ((obs - esp_) ** 2 / esp_).sum()
        sim = rngf.multivariate_hypergeometric(N.to_numpy(), len(au), size=20000)
        chis = ((sim - esp_) ** 2 / esp_).sum(1)
        ps.append((chis >= chi - 1e-12).mean())
        clave(f"F_{grupo}_{col}_p", ps[-1])
    p(f"| {grupo} | {len(fr):,} | {len(au)} | {ps[0]:.2f} | {ps[1]:.2f} | {ps[2]:.2f} |")
    clave(f"F_{grupo}_marco", len(fr))
fr = t0[marco["disputado"]]
p(f"\nContested cell without the 154 tweets backed by Claude and one open model: {int((fr.g_sf.astype(bool) & fr.m_sf.astype(bool)).sum())} "
  f"with SF from both open models and {int((~(fr.g_sf.astype(bool) & fr.m_sf.astype(bool))).sum())} with SF from Claude "
  f"alone; audited 91 and 9.")
p("")

# =============================================================================================================== G
p("## G. Audit tweets that contain a form covered by the four clarifications\n")
tx = pd.concat([pd.read_csv(os.path.join(PRIVADO, f"auditoria_{x}.csv")) for x in ("ajuste", "sellado")]).set_index("id").tweet
au = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv")).set_index("id")
tx = tx.reindex(au.index).astype(str)
assert tx.notna().all() and len(tx) == 200
PAT = {"voseo (sos)": r"\bsos\b",
       "es que": r"\b(?:es|era|fue)\s+que\b",
       "es por eso que": r"\b(?:es|fue|era)\s+por\s+eso\s+que\b|\bpor\s+eso\s+(?:es|fue|era)\s+que\b"}
ol = (au[["claude", "gemma_nothink", "mistral_nothink", "consensus", "human"]] == "OTRA_LENGUA").any(axis=1)
marcas = pd.DataFrame({k_: tx.str.contains(v, flags=re.I, regex=True) for k_, v in PAT.items()})
marcas["other language (any label)"] = ol
alguna = marcas.any(axis=1)
dis5 = au.human != au.consensus
dis_sf = (au.human == "SF") != (au.consensus == "SF")
p("| form | audit tweets | human and consensus differ | of these, on SF |")
p("|---|---|---|---|")
for c in marcas.columns:
    m = marcas[c]
    p(f"| {c} | {int(m.sum())} | {int((m & dis5).sum())} | {int((m & dis_sf).sum())} |")
    clave(f"G_{c}", int(m.sum()))
p(f"| any | {int(alguna.sum())} | {int((alguna & dis5).sum())} | {int((alguna & dis_sf).sum())} |")
p(f"| none | {int((~alguna).sum())} | {int((~alguna & dis5).sum())} | {int((~alguna & dis_sf).sum())} |")
for k_, v in [("G_alguna", alguna.sum()), ("G_alguna_dis", (alguna & dis5).sum()), ("G_alguna_dis_sf", (alguna & dis_sf).sum()),
              ("G_ninguna_dis", (~alguna & dis5).sum()), ("G_ninguna_dis_sf", (~alguna & dis_sf).sum())]:
    clave(k_, int(v))
x = au[alguna & dis5]
p("\nLabels of the tweets with a form and a disagreement (human / consensus): " +
  ", ".join(f"{h}/{c} {n}" for (h, c), n in x.groupby(["human", "consensus"]).size().items()) + ".")
p("")

open(os.path.join(OUT, "revision.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
pd.DataFrame({"clave": list(K), "valor": list(K.values())}).to_csv(os.path.join(OUT, "revision_claves.csv"), index=False)
