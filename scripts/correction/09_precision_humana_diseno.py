"""Opción a, tarea 9. Precisión del modelo colombiano (v2) frente a la etiqueta humana, ponderada por el diseño.

Pregunta de la revisión: la precisión .20 «against the human audit» es una proporción cruda (18 de 91) sobre los 115
tuits auditados de test y test_geo, y la auditoría está enriquecida con casos difíciles. Aquí se da la estimación
poblacional, con numerador, denominador y pesos.

Población. El estrato E0 de la muestra es, por construcción (03_muestra.py), el conjunto de tuits que el modelo
colombiano etiqueta SF en el corpus. La precisión del modelo colombiano en los 20 países es, entonces, la proporción
de SF entre los tuits con ser de E0, y E0 es un estrato del diseño con tamaño conocido en cada país (N de
poblacion.csv; 64.809 tuits en total).

Estimador (el de las tasas corregidas de 01_tasas_corregidas.py, restringido a E0 y agrupando países).
  Fase 1: las filas de E0 de cada país, con peso N_pais / n_pais (n = filas con tipo; Hájek por estrato).
  Fase 2: la auditoría. Cada fila de E0 que cae en una celda auditada cuenta con la tasa humana de SF de su celda
          (U_core, U_secondary, U_floor, D, N; las mismas tasas que usa 01, con todos los tuits auditados de la celda).
  Filas de E0 fuera de toda celda (regla de comun.y_por_tipo, la misma de 01): conservan su etiqueta de consenso
          (SF = 1, no SF = 0). Son las revisadas cuyo motivo no se puede reconstruir y las que tienen un único voto SF
          de Gemma o de Mistral, que la auditoría no muestreó.
  Filas excluidas del oro: las que cuentan como sin ser (variante elegida en 01) salen del denominador, y las demás
          (fusión, retuit con cita, plantilla, duplicado, candidatas a DUDOSO) se tratan como ausentes al azar.
  precisión = Σ_p W_p Σ_tipo c_p,tipo · y_tipo / Σ_p W_p (n_p − sin_ser_p),  W_p = N_p / n_p.
  IC: el bootstrap en dos fases de 01 (2.000 réplicas, mismas réplicas que out/tasas_corregidas.csv): fase 1 dentro
  de país × estrato, fase 2 dentro de celda.
Antes de calcular nada nuevo, el script comprueba que reproduce out/tasas_corregidas.csv (tolerancia 1e-9) y que su
estimador coincide con comun.estimar país por país.

Junto a la estimación principal:
  - lo mismo contra el consenso (y = etiqueta de consenso), en toda la muestra y solo en test_geo. La cifra del paper
    (.49, Tabla 2) es de test_geo, con pesos 1/pi y con la predicción guardada de v2 (pred_v2.parquet), que difiere
    del estrato en unas pocas filas; se dan las dos definiciones;
  - la proporción cruda de la auditoría con numerador y denominador (18/91 en los 115 de test y test_geo);
  - todo por nivel (núcleo VE, PA; secundario RD, EC, EE. UU.; piso los 15 restantes);
  - sensibilidades. Fijada de antemano en 01: un único PPV para U (24/50). Posteriores a la revisión, no fijadas de
    antemano: (E0) tasas de celda solo con los tuits auditados de E0, porque U y D abarcan E0–S3 y la precisión
    condiciona a E0; (sin ser) las filas sin ser de E0 cuentan como falsos positivos; (fuera) las filas no SF fuera
    de celda reciben la tasa de N en lugar de 0.
  - para los modelos reentrenados, solo las proporciones crudas (TP / predichos SF) por semilla, y una tabla que
    muestra que dentro de una celda su predicción no es independiente de la etiqueta humana.
Los sorteos nuevos (test_geo, sensibilidad E0) se hacen con el generador de DosFases después de los de 01.

Uso: python 09_precision_humana_diseno.py
Salidas: out/precision_humana_diseno.csv (estimaciones), out/precision_humana_diseno_paises.csv (pesos por país),
         out/precision_humana_diseno_celdas.csv (composición de E0 por celda), out/precision_cruda_modelos.csv
         (proporciones crudas de todos los modelos), out/precision_dependencia_celda.csv, out/precision_humana_diseno.md
"""
import os

import numpy as np
import pandas as pd

from comun import (CELDAS, NBOOT, ORDEN_PAIS, OUT, PRIV, REPO, TIPOS, DosFases, cargar_ids, estimar, fmt_ic, ic,
                   tabla_conteos, tipos, wilson, y_por_tipo)

PRED = os.path.join(PRIV, "a_lustre", "preds")
SEEDS = [42, 1337, 2024]
NOSER = TIPOS.index("noser")
AMBITOS = {"20 países": ORDEN_PAIS, "núcleo (VE, PA)": ORDEN_PAIS[:2], "secundario (RD, EC, EE. UU.)": ORDEN_PAIS[2:5],
           "piso (15 países)": ORDEN_PAIS[5:]}
NIVEL = {**{p: "núcleo (VE, PA)" for p in ORDEN_PAIS[:2]}, **{p: "secundario (RD, EC, EE. UU.)" for p in ORDEN_PAIS[2:5]},
         **{p: "piso (15 países)" for p in ORDEN_PAIS[5:]}}
# modelos reentrenados: nombre del paper -> prefijo del archivo pred_<prefijo>robertuito_seed<s>.parquet
REENTRENADOS = {"COL only": "pred_solo_col_robertuito", "Repeated (col_prior)": "pred_col_prior_robertuito",
                "Easy (neg_faciles)": "pred_neg_faciles_robertuito", "Hard (neg_dificiles)": "pred_neg_dificiles_robertuito",
                "+negatives": "pred_solo_neg_robertuito", "full": "pred_robertuito", "full, BETO": "pred_beto"}
CONTROL = {"COL only": "COL only", "Repeated (col_prior)": "COL + repeated COL negatives",
           "Easy (neg_faciles)": "COL + easy negatives", "Hard (neg_dificiles)": "COL + hard negatives",
           "+negatives": "+negatives", "full": "full", "LOCO": "LOCO"}


def precision(c, W, y, paises, sin_ser_en_denominador=False):
    """c: {pais: (B, T) conteos por tipo}; W: {pais: peso por fila}; y: {tipo: valor de SF, escalar o (B,)}.
    Devuelve (precisión, numerador ponderado, denominador ponderado), cada uno de forma (B,)."""
    num, den = 0.0, 0.0
    for p in paises:
        x = c[p]
        num = num + W[p] * sum(x[:, j] * np.asarray(y[tp]) for j, tp in enumerate(TIPOS))
        den = den + W[p] * (x.sum(1) - (0 if sin_ser_en_denominador else x[:, NOSER]))
    return num / den, num, den


def comprobar(d):
    """Reproduce out/tasas_corregidas.csv con las réplicas de DosFases (como 07_tabla_paises.py)."""
    t1 = pd.read_csv(os.path.join(OUT, "tasas_corregidas.csv")).set_index("pais")
    pt_u, pt_c, pt_p = d.puntual(d.r0, False), d.puntual(d.r0), d.puntual(d.r_pool)
    bs_u, bs_c, bs_p = d.replicas(d.rb, False), d.replicas(d.rb), d.replicas(d.rb_pool)
    cols = {"rec_tasa": pt_u, "corr_tasa": pt_c, "corr_pool_tasa": pt_p,
            "rec_lo": {p: ic(v)[0] for p, v in bs_u.items()}, "rec_hi": {p: ic(v)[1] for p, v in bs_u.items()},
            "corr_lo": {p: ic(v)[0] for p, v in bs_c.items()}, "corr_hi": {p: ic(v)[1] for p, v in bs_c.items()},
            "corr_pool_lo": {p: ic(v)[0] for p, v in bs_p.items()}, "corr_pool_hi": {p: ic(v)[1] for p, v in bs_p.items()}}
    dif = max(float(np.abs(t1[c].to_numpy(float) - np.array([v[p] for p in t1.index], float)).max())
              for c, v in cols.items())
    assert dif < 1e-9, "no reproduce tasas_corregidas.csv"
    return dif, len(cols)


def pred_archivo(nombre, ids):
    return (pd.read_parquet(os.path.join(PRED, nombre + ".parquet")).drop_duplicates("id").set_index("id").pred
            .reindex(ids) == "SF").to_numpy()


def pred_loco(a, s):
    out = np.zeros(len(a), bool)
    for pais in pd.unique(a.country):
        m = (a.country == pais).to_numpy()
        out[m] = pred_archivo(f"pred_loco_{pais.replace(' ', '_')}_robertuito_seed{s}", a.index[m])
    return out


def kn(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n}" + (f" = {k / n:.2f} [{lo:.2f}, {hi:.2f}]" if n else "")


def main():
    d = DosFases()
    dif, ncol = comprobar(d)
    t = cargar_ids()
    noser = {"A_sin_descuento": pd.Series(False, index=t.index), "B_excl_resto": t.excl_resto.astype(bool),
             "C_excl_resto_sin_dudoso": t.excl_resto.astype(bool) & ~t.dudoso_cand.astype(bool)}[d.variante]
    ty = tipos(t, noser)
    assert tabla_conteos(t, ty).equals(d.cnt), "los tipos no son los de DosFases"
    assert ((t.estrato == "E0") == (t.predicho == "SF")).all(), "E0 no es el conjunto que v2 etiqueta SF"
    pob = d.pob[d.pob.estrato == "E0"].set_index("pais").N
    e0 = t.estrato == "E0"
    gold = t.en_gold.astype(bool)

    # ---- conteos y pesos: toda la muestra (réplicas de 01) y test_geo (sorteos nuevos)
    c_m = {p: d.cnt.loc[(p, "E0")].to_numpy()[None, :].astype(float) for p in ORDEN_PAIS}
    b_m = {p: d.cb[(p, "E0")] for p in ORDEN_PAIS}
    W_m = {p: pob[p] / c_m[p].sum() for p in ORDEN_PAIS}
    tg = e0 & gold & (t.split == "test_geo")
    cnt_tg = pd.crosstab(t.pais[tg], ty[tg]).reindex(index=ORDEN_PAIS, columns=TIPOS, fill_value=0)
    c_g = {p: cnt_tg.loc[p].to_numpy()[None, :].astype(float) for p in ORDEN_PAIS}
    assert t[e0].groupby("pais").pi.nunique().eq(1).all()
    W_g = (1 / t[e0].groupby("pais").pi.first()).to_dict()                      # pesos 1/pi, como la Tabla 2
    b_g = {p: (d.rng.multinomial(int(c_g[p].sum()), c_g[p][0] / c_g[p].sum(), size=NBOOT).astype(float)
               if c_g[p].sum() > 0 else np.zeros((NBOOT, len(TIPOS)))) for p in ORDEN_PAIS}

    # ---- valores de SF por tipo
    y_h, y_hb = y_por_tipo(d.r0, True), y_por_tipo(d.rb, True)                  # humano, tasas de celda de 01
    y_c = y_por_tipo(d.r0, False)                                                # consenso
    y_p, y_pb = y_por_tipo(d.r_pool, True), y_por_tipo(d.rb_pool, True)          # un único PPV para U
    a = t[t.grupo.notna() & gold]                                                # auditados en el oro (195)
    kn_e0 = {c: (int((a[(a.celda == c) & (a.estrato == "E0")].human == "SF").sum()),
                 int(((a.celda == c) & (a.estrato == "E0")).sum())) for c in CELDAS}
    r_e0 = {c: k / n for c, (k, n) in kn_e0.items()}
    rb_e0 = {c: d.rng.binomial(n, k / n, NBOOT) / n for c, (k, n) in kn_e0.items()}
    y_e, y_eb = y_por_tipo(r_e0, True), y_por_tipo(rb_e0, True)
    y_f, y_fb = dict(y_h, fuera_no=d.r0["N"]), dict(y_hb, fuera_no=d.rb["N"])    # no SF fuera de celda con la tasa de N

    # ---- comprobación del estimador con comun.estimar, país por país (solo E0)
    est = estimar(d.cnt, d.pob[d.pob.estrato == "E0"], d.r0, True)
    for p in ORDEN_PAIS:
        assert abs(est[p][0] / 1000 - precision(c_m, W_m, y_h, [p])[0][0]) < 1e-12

    filas = []

    def fila(conjunto, referencia, variante, c, b, W, y, yb, ssd=False):
        for amb, ps in AMBITOS.items():
            p0, n0, d0 = (v[0] for v in precision(c, W, y, ps, ssd))
            lo, hi = ic(precision(b, W, yb, ps, ssd)[0])
            filas_n = sum(c[p].sum() - (0 if ssd else c[p][0, NOSER]) for p in ps)
            sf_n = sum(sum(c[p][0, j] * y[tp] for j, tp in enumerate(TIPOS)) for p in ps)
            filas.append({"conjunto": conjunto, "referencia": referencia, "variante": variante, "ambito": amb,
                          "precision": p0, "lo": lo, "hi": hi, "numerador_pond": n0, "denominador_pond": d0,
                          "filas_muestra": int(filas_n), "sf_esperados_muestra": sf_n, "sin_ponderar": sf_n / filas_n})

    fila("toda la muestra", "humano", "principal (tasas de celda de 01)", c_m, b_m, W_m, y_h, y_hb)
    fila("toda la muestra", "consenso", "principal", c_m, b_m, W_m, y_c, y_c)
    fila("test_geo", "humano", "principal (tasas de celda de 01)", c_g, b_g, W_g, y_h, y_hb)
    fila("test_geo", "consenso", "principal", c_g, b_g, W_g, y_c, y_c)
    fila("toda la muestra", "humano", "sens. un único PPV para U (fijada en 01)", c_m, b_m, W_m, y_p, y_pb)
    fila("toda la muestra", "humano", "sens. tasas de celda solo con auditados de E0", c_m, b_m, W_m, y_e, y_eb)
    fila("toda la muestra", "humano", "sens. sin ser de E0 como falsos positivos", c_m, b_m, W_m, y_h, y_hb, True)
    fila("toda la muestra", "humano", "sens. no SF fuera de celda con la tasa de N", c_m, b_m, W_m, y_f, y_fb)
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(OUT, "precision_humana_diseno.csv"), index=False)
    R = res.set_index(["conjunto", "referencia", "variante", "ambito"])

    # ---- definición del paper para .49: pred_v2 == SF en test_geo, pesos 1/pi (Tabla 2)
    v2 = pd.read_parquet(os.path.join(PRED, "pred_v2.parquet")).drop_duplicates("id").set_index("id")
    v2 = v2[(v2.split == "test_geo") & (v2.pais != "Colombia")]
    g = t.loc[v2.index]
    pv = (v2.pred == "SF").to_numpy()
    w = (1 / g.pi).to_numpy()
    yc = (g.label == "SF").to_numpy().astype(float)
    yh = g.celda.map(d.r0).where(g.celda.isin(CELDAS), yc).to_numpy().astype(float)       # tasa de celda o etiqueta
    paper = {"P_consenso": (w * pv * yc).sum() / (w * pv).sum(), "P_humano_celdas": (w * pv * yh).sum() / (w * pv).sum(),
             "pred_SF": int(pv.sum()), "E0": int((g.estrato == "E0").sum()),
             "pred_SF_fuera_E0": int((pv & (g.estrato != "E0")).sum()),
             "E0_sin_pred_SF": int((~pv & (g.estrato == "E0")).sum())}
    icp = pd.read_csv(os.path.join(OUT, "ic_ponderadas.csv")).set_index("config").loc["v2"]
    assert abs(paper["P_consenso"] - icp.P) < 1e-12, "no reproduce la P ponderada de v2 de 03_ic_ponderadas.py"

    # ---- pesos por país
    bs_h = {p: precision(b_m, W_m, y_hb, [p])[0] for p in ORDEN_PAIS}
    bs_c = {p: precision(b_m, W_m, y_c, [p])[0] for p in ORDEN_PAIS}
    den_tot = precision(c_m, W_m, y_h, ORDEN_PAIS)[2][0]
    pa = []
    for p in ORDEN_PAIS:
        x = dict(zip(TIPOS, c_m[p][0].astype(int)))
        ph, nh, dh = (v[0] for v in precision(c_m, W_m, y_h, [p]))
        pc = precision(c_m, W_m, y_c, [p])[0][0]
        pa.append({"pais": p, "nivel": NIVEL[p], "N_E0": int(pob[p]), "n_muestra_E0": int((e0 & (t.pais == p)).sum()),
                   "n_con_tipo": int(c_m[p].sum()), "sin_ser": x["noser"], "filas_oro": int(c_m[p].sum()) - x["noser"],
                   "peso_fila": W_m[p], "U": x["U_core"] + x["U_secondary"] + x["U_floor"], "D": x["D_sf"] + x["D_no"],
                   "N": x["N"], "fuera_sf": x["fuera_sf"], "fuera_no": x["fuera_no"], "denominador_pond": dh,
                   "cuota_denominador": dh / den_tot, "numerador_pond_humano": nh,
                   "P_consenso": pc, "P_consenso_lo": ic(bs_c[p])[0], "P_consenso_hi": ic(bs_c[p])[1],
                   "P_humano": ph, "P_humano_lo": ic(bs_h[p])[0], "P_humano_hi": ic(bs_h[p])[1]})
    pa = pd.DataFrame(pa)
    pa.to_csv(os.path.join(OUT, "precision_humana_diseno_paises.csv"), index=False)

    # ---- composición de E0 por celda (toda la muestra), con la tasa que recibe cada tipo
    grupos = [("U núcleo", ["U_core"], "U_core"), ("U secundario", ["U_secondary"], "U_secondary"),
              ("U piso", ["U_floor"], "U_floor"), ("D (SF discutido revisado)", ["D_sf", "D_no"], "D"),
              ("N (sin ningún voto SF)", ["N"], "N"), ("fuera de celda, consenso SF", ["fuera_sf"], None),
              ("fuera de celda, consenso no SF", ["fuera_no"], None)]
    ce = []
    for nombre, tps, celda in grupos:
        js = [TIPOS.index(x) for x in tps]
        filas_n = sum(c_m[p][0, js].sum() for p in ORDEN_PAIS)
        pond = sum(W_m[p] * c_m[p][0, js].sum() for p in ORDEN_PAIS)
        cons = sum(W_m[p] * sum(c_m[p][0, j] * y_c[TIPOS[j]] for j in js) for p in ORDEN_PAIS)
        k, n = d.kn[celda] if celda else (np.nan, np.nan)
        k2, n2 = kn_e0[celda] if celda else (np.nan, np.nan)
        ce.append({"tipo": nombre, "filas_E0": int(filas_n), "tuits_pond": pond, "cuota_pond": pond / den_tot,
                   "consenso_SF_pond": cons / pond if pond else np.nan, "auditoria_k": k, "auditoria_n": n,
                   "valor_SF": y_h[tps[0]], "auditoria_E0_k": k2, "auditoria_E0_n": n2, "valor_SF_solo_E0": y_e[tps[0]],
                   "aporte_numerador": sum(W_m[p] * c_m[p][0, j] * y_h[TIPOS[j]] for p in ORDEN_PAIS for j in js) / den_tot})
    ce = pd.DataFrame(ce)
    ce.to_csv(os.path.join(OUT, "precision_humana_diseno_celdas.csv"), index=False)

    # ---- proporciones crudas en la auditoría (sin ponderar)
    a115 = a[a.split.isin(["test", "test_geo"])]
    hum = (a115.human == "SF").to_numpy()
    cr = []

    def crudo(modelo, conf, semilla, pr, conjunto="test + test_geo (115)", h=hum, niveles=a115.pais.map(NIVEL)):
        for amb in list(AMBITOS):
            m = np.ones(len(pr), bool) if amb == "20 países" else (niveles == amb).to_numpy()
            k, n = int((pr & h & m).sum()), int((pr & m).sum())
            lo, hi = wilson(k, n)
            cr.append({"conjunto": conjunto, "config": conf, "modelo": modelo, "semilla": semilla, "ambito": amb,
                       "TP": k, "pred_SF": n, "P": k / n if n else np.nan, "P_lo": lo, "P_hi": hi})

    p_v2 = pred_archivo("pred_v2", a115.index)
    crudo("pred_v2", "Colombian (v2)", "", p_v2)
    crudo("estrato E0", "Colombian (v2), por estrato", "", (a.estrato == "E0").to_numpy(),
          "auditados de E0 en el oro, todas las particiones", (a.human == "SF").to_numpy(), a.pais.map(NIVEL))
    for conf, pref in REENTRENADOS.items():
        for s in SEEDS:
            crudo(f"{pref}_seed{s}", conf, s, pred_archivo(f"{pref}_seed{s}", a115.index))
    for s in SEEDS:
        crudo(f"LOCO_seed{s}", "LOCO", s, pred_loco(a115, s))
    cr = pd.DataFrame(cr)
    cr.to_csv(os.path.join(OUT, "precision_cruda_modelos.csv"), index=False)
    tot = cr[cr.ambito == "20 países"]
    # comprobación con las tablas publicadas
    mh = pd.read_csv(os.path.join(OUT, "modelos_vs_humano.csv"))
    mh = mh[mh.conjunto == "test + test_geo"].set_index("modelo")
    for r in tot.itertuples():
        if r.modelo in mh.index:
            assert (r.TP, r.pred_SF) == (mh.loc[r.modelo, "TP"], mh.loc[r.modelo, "pred_SF"]), r.modelo
    ch = pd.read_csv(os.path.join(REPO, "results", "control", "control_humano.csv")).set_index("config").P
    media = tot[tot.semilla != ""].groupby("config", sort=False).P.mean()
    for conf, nombre in CONTROL.items():
        assert abs(media[conf] - ch[nombre]) < 1e-12, conf
    assert (int(tot.TP.iloc[0]), int(tot.pred_SF.iloc[0])) == (18, 91)

    # ---- dependencia entre predicción y etiqueta humana dentro de una celda
    dep = []

    def dependencia(modelo, aa, pr, pr_tg=None):
        """pr: predicción en los auditados aa; pr_tg: predicción en test_geo (filas g, pesos w), para la cuota
        ponderada de los predichos SF del modelo que cae en cada celda."""
        h = (aa.human == "SF").to_numpy()
        for celda, m, mg in [("U (las tres)", aa.celda.str.startswith("U"), g.celda.str.startswith("U")),
                             ("D", aa.celda == "D", g.celda == "D"), ("N", aa.celda == "N", g.celda == "N"),
                             ("fuera de celda (sin auditar)", ~aa.celda.isin(CELDAS), ~g.celda.isin(CELDAS))]:
            m, mg = m.to_numpy(), mg.to_numpy()
            if pr_tg is None and not m.any():
                continue
            dep.append({"modelo": modelo, "celda": celda, "auditados": int(m.sum()),
                        "pred_SF_n": int((m & pr).sum()), "pred_SF_humano_SF": int((m & pr & h).sum()),
                        "pred_no_n": int((m & ~pr).sum()), "pred_no_humano_SF": int((m & ~pr & h).sum()),
                        "cuota_pond_pred_SF_test_geo": np.nan if pr_tg is None else
                        (w * pr_tg * mg).sum() / (w * pr_tg).sum()})

    dependencia("Colombian (v2): E0 frente a S1–S3, auditados en el oro (195)", a, (a.estrato == "E0").to_numpy())
    dependencia("Colombian (v2), test + test_geo (115)", a115, p_v2, pv)
    for conf in ["+negatives", "full"]:
        dependencia(f"{conf}, semilla 42, test + test_geo (115)", a115,
                    pred_archivo(f"{REENTRENADOS[conf]}_seed42", a115.index),
                    pred_archivo(f"{REENTRENADOS[conf]}_seed42", g.index))
    dep = pd.DataFrame(dep)
    dep.to_csv(os.path.join(OUT, "precision_dependencia_celda.csv"), index=False)

    # ---- markdown
    def celda_ic(key):
        r = R.loc[key]
        return fmt_ic(r.precision, r.lo, r.hi, 3)

    M, C, H = "toda la muestra", "consenso", "humano"
    VP = "principal (tasas de celda de 01)"
    r20 = R.loc[(M, H, VP, "20 países")]
    L = ["## Tarea 9. Precisión del modelo colombiano frente a la etiqueta humana, ponderada por el diseño\n",
         f"Comprobación previa: las réplicas de `DosFases` reproducen las {ncol} columnas de tasas de "
         f"`out/tasas_corregidas.csv` (diferencia máxima {dif:.1e}), y el estimador de este script coincide con "
         f"`comun.estimar` en E0 país por país. Variante del descuento sin *ser*: `{d.variante}`.\n",
         f"Población: E0 = tuits que el modelo colombiano etiqueta SF en el corpus de los 20 países, "
         f"{int(pob.sum()):,} tuits ({int(e0.sum()):,} en la muestra, {int(pa.filas_oro.sum()):,} en el oro, "
         f"{int(pa.sin_ser.sum())} descontados como sin *ser*, "
         f"{int(e0.sum()) - int(pa.n_con_tipo.sum())} excluidos y tratados como ausentes).\n",
         "### Estimación principal y contraste con el consenso\n",
         "Precisión de SF del modelo colombiano con IC 95 % (bootstrap en dos fases, 2.000 réplicas; contra el consenso "
         "solo se remuestrea la fase 1). *Toda la muestra*: filas de E0 de todas las particiones, pesos N/n. "
         "*test_geo*: solo las filas de E0 de test_geo, pesos 1/π.\n",
         "| ámbito | humano, toda la muestra | consenso, toda la muestra | humano, test_geo | consenso, test_geo |",
         "|---|---|---|---|---|"]
    for amb in AMBITOS:
        L.append(f"| {amb} | **{celda_ic((M, H, VP, amb))}** | {celda_ic((M, C, 'principal', amb))} | "
                 f"{celda_ic(('test_geo', H, VP, amb))} | {celda_ic(('test_geo', C, 'principal', amb))} |")
    L += ["", f"Numerador y denominador de la estimación principal (20 países): {r20.numerador_pond:,.0f} tuits SF "
          f"estimados entre {r20.denominador_pond:,.0f} tuits con *ser* de E0 (ponderados); en la muestra, "
          f"{r20.sf_esperados_muestra:.1f} SF esperados en {int(r20.filas_muestra):,} filas del oro "
          f"({r20.sin_ponderar:.3f} sin ponderar).\n",
          "| ámbito | numerador ponderado (SF humanos estimados) | denominador ponderado (tuits de E0 con *ser*) | "
          "filas del oro | SF esperados en la muestra | sin ponderar |", "|---|---|---|---|---|---|"]
    for amb in AMBITOS:
        r = R.loc[(M, H, VP, amb)]
        L.append(f"| {amb} | {r.numerador_pond:,.0f} | {r.denominador_pond:,.0f} | {int(r.filas_muestra):,} | "
                 f"{r.sf_esperados_muestra:.1f} | {r.sin_ponderar:.3f} |")
    L += ["", "### La cifra .49 del paper (Tabla 2)\n",
          f"Con la definición del paper (test_geo fuera de Colombia, pesos 1/π, predicción guardada `pred_v2`), la "
          f"precisión contra el consenso es {paper['P_consenso']:.3f} [{icp.P_lo:.3f}, {icp.P_hi:.3f}] "
          f"(`out/ic_ponderadas.csv`), sobre {paper['pred_SF']:,} tuits predichos SF. Con las tasas humanas de celda "
          f"en esos mismos tuits sale {paper['P_humano_celdas']:.3f}. En test_geo el estrato E0 tiene {paper['E0']:,} "
          f"filas; {paper['pred_SF_fuera_E0']} tuits predichos SF por `pred_v2` están fuera de E0 y "
          f"{paper['E0_sin_pred_SF']} filas de E0 no son SF para `pred_v2` (la predicción guardada se hizo sobre el "
          f"texto del oro, y el estrato, sobre el corpus). Por estrato, la precisión contra el consenso en test_geo es "
          f"{R.loc[('test_geo', C, 'principal', '20 países')].precision:.3f} y en toda la muestra "
          f"{R.loc[(M, C, 'principal', '20 países')].precision:.3f}.\n",
          "### Composición de E0 por celda (toda la muestra, 20 países)\n",
          "*cuota*: parte del denominador ponderado. *valor*: lo que cuenta cada fila del tipo en el numerador "
          "(tasa humana de la celda, o la etiqueta de consenso fuera de celda). *aporte*: parte de la precisión que "
          "viene del tipo.\n",
          "| tipo | filas de E0 | cuota ponderada | consenso SF | auditoría (celda entera) | valor | "
          "auditoría (solo E0) | aporte a la precisión |", "|---|---|---|---|---|---|---|---|"]
    for r in ce.itertuples():
        au = "—" if pd.isna(r.auditoria_n) else f"{int(r.auditoria_k)}/{int(r.auditoria_n)}"
        au2 = "—" if pd.isna(r.auditoria_E0_n) else f"{int(r.auditoria_E0_k)}/{int(r.auditoria_E0_n)}"
        L.append(f"| {r.tipo} | {r.filas_E0:,} | {r.cuota_pond:.3f} | {r.consenso_SF_pond:.2f} | {au} | "
                 f"{r.valor_SF:.3f} | {au2} | {r.aporte_numerador:.3f} |")
    L += ["", "### Sensibilidades (toda la muestra, contra la etiqueta humana)\n",
          "| variante | " + " | ".join(AMBITOS) + " |", "|---|" + "---|" * len(AMBITOS)]
    for v in [VP] + [x for x in pd.unique(res.variante) if x.startswith("sens.")]:
        L.append(f"| {v} | " + " | ".join(celda_ic((M, H, v, amb)) for amb in AMBITOS) + " |")
    L += ["", "### Pesos por país (toda la muestra)\n",
          "*peso*: tuits del corpus que representa cada fila (N/n). *cuota*: parte del denominador ponderado.\n",
          "| país | N de E0 | filas con tipo | sin *ser* | filas del oro | peso | cuota | U | D | N | fuera SF | "
          "fuera no SF | P consenso | P humano |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in pa.itertuples():
        L.append(f"| {r.pais} | {r.N_E0:,} | {r.n_con_tipo} | {r.sin_ser} | {r.filas_oro} | {r.peso_fila:.2f} | "
                 f"{r.cuota_denominador:.3f} | {r.U} | {r.D} | {r.N} | {r.fuera_sf} | {r.fuera_no} | "
                 f"{fmt_ic(r.P_consenso, r.P_consenso_lo, r.P_consenso_hi)} | "
                 f"{fmt_ic(r.P_humano, r.P_humano_lo, r.P_humano_hi)} |")
    L += ["", "### Proporciones crudas en la auditoría (sin ponderar)\n",
          "TP / predichos SF, con Wilson 95 %. Para los modelos de tres semillas, las tres proporciones y su media "
          "(la cifra del paper). Coinciden con `out/modelos_vs_humano.csv` y con `control_humano.csv`.\n",
          "| modelo | conjunto | 20 países | núcleo | secundario | piso |", "|---|---|---|---|---|---|"]
    for (conj, conf), gconf in cr.groupby(["conjunto", "config"], sort=False):
        celdas_md = []
        for amb in AMBITOS:
            x = gconf[gconf.ambito == amb]
            if len(x) == 1:
                celdas_md.append(kn(int(x.TP.iloc[0]), int(x.pred_SF.iloc[0])))
            else:
                celdas_md.append(", ".join(f"{k}/{n}" for k, n in zip(x.TP, x.pred_SF)) + f"; media {x.P.mean():.2f}")
        L.append(f"| {conf} | {conj} | " + " | ".join(celdas_md) + " |")
    L += ["", "### Predicción y etiqueta humana dentro de una celda\n",
          "Tuits auditados de cada celda según la predicción del modelo: humanos SF / auditados. Si la predicción fuera "
          "independiente de la etiqueta humana dentro de la celda, las dos proporciones serían iguales. *cuota*: parte "
          "de los predichos SF del modelo en test_geo (pesos 1/π) que cae en la celda.\n",
          "| modelo | celda | auditados | predichos SF: humanos SF | predichos no SF: humanos SF | cuota |",
          "|---|---|---|---|---|---|"]
    for r in dep.itertuples():
        cuota = "—" if pd.isna(r.cuota_pond_pred_SF_test_geo) else f"{r.cuota_pond_pred_SF_test_geo:.3f}"
        L.append(f"| {r.modelo} | {r.celda} | {r.auditados} | {r.pred_SF_humano_SF}/{r.pred_SF_n} | "
                 f"{r.pred_no_humano_SF}/{r.pred_no_n} | {cuota} |")
    L.append("")
    open(os.path.join(OUT, "precision_humana_diseno.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
