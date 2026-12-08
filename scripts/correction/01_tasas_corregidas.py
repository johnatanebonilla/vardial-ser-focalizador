"""Opción a, tarea 1. Tasas por país corregidas con la auditoría (muestreo doble, dos fases).

Fase 1: la muestra estratificada (país × estrato, pi conocida). Fase 2: los 200 tuits auditados, que se tratan
como una submuestra al azar dentro de cada celda (U_core, U_secondary, U_floor, D, N; ver 00_datos.py).
En el estimador de Horvitz–Thompson (Hájek por estrato, como 07_agregar.py:diseno) cada tuit de una celda
cuenta con la tasa humana de SF de su celda en lugar de su 0/1 de consenso; el resto conserva su etiqueta.

Fijado antes de mirar el resultado (cabecera, una sola pasada):
  - celdas: las de 00_datos.py; U separado por nivel, D y N agrupados para todos los países;
  - una sola sensibilidad: un único PPV para U en los tres niveles (24/50);
  - IC: bootstrap de 2.000 réplicas que remuestrea la fase 1 dentro de país × estrato y la fase 2 dentro de celda;
  - columna aparte con cero agrupado: en S4 y C0 (ningún SF en ningún país, incluidos Venezuela y Panamá) la media
    de SF de cada réplica se sortea de una Beta(0.5, n+0.5) agrupada (Jeffreys), en lugar de quedar fija en 0;
  - niveles con la regla de main.tex:216 (límite inferior >= 4 ‰ núcleo, >= 1 ‰ secundario) y España como
    control negativo (diferencia país − España con el mismo remuestreo).
Reconstrucción: sin final.csv no se pueden separar SIN_SER/OTRA_LENGUA de DUDOSO y erratas, ni recuperar las
274 filas quitadas por plantilla. Se prueban tres variantes del descuento "sin ser" y se queda la que mejor
reproduce tasa_diseno publicada; corregida y sin corregir usan la misma.

Uso: python 01_tasas_corregidas.py      Salidas: out/tasas_corregidas.csv, out/tasas_corregidas.md
"""
import numpy as np
import pandas as pd

from comun import (NBOOT, OUT, ORDEN_PAIS, REPO, SEED, cargar_ids, estimar, fmt_ic, poblacion, remuestrear,
                   remuestrear_auditoria, tabla_conteos, tasas_auditoria, tipos, wilson)
import os

NIVEL_PAPER = pd.read_csv(os.path.join(REPO, "results", "tables", "niveles_pais.csv")).set_index("country").tier


def nivel_regla(lo):
    return "core" if lo >= 4 else ("secondary" if lo >= 1 else "floor")


def variantes(t):
    return {"A_sin_descuento": pd.Series(False, index=t.index),
            "B_excl_resto": t.excl_resto.astype(bool),
            "C_excl_resto_sin_dudoso": t.excl_resto.astype(bool) & ~t.dudoso_cand.astype(bool)}


def main(verbose=True):
    rng = np.random.default_rng(SEED)
    t = cargar_ids()
    pob = poblacion()
    pub = pd.read_csv(os.path.join(REPO, "results", "tables", "tasas_pais.csv"))
    pub = pub[pub.fuente == "hisp"].set_index("pais")
    kn = tasas_auditoria(t)
    r0 = {c: k / n for c, (k, n) in kn.items()}

    # 1. elegir la reconstrucción del descuento sin ser
    ajuste = []
    for nombre, m in variantes(t).items():
        cnt = tabla_conteos(t, tipos(t, m))
        est = estimar(cnt, pob, r0, corregido=False)
        dif = pd.Series({p: est[p][0] - pub.loc[p, "tasa_diseno"] for p in est})
        ajuste.append({"variante": nombre, "max_abs_dif": dif.abs().max(), "media_abs_dif": dif.abs().mean()})
    ajuste = pd.DataFrame(ajuste).sort_values("max_abs_dif")
    elegida = ajuste.variante.iloc[0]
    noser = variantes(t)[elegida]
    cnt = tabla_conteos(t, tipos(t, noser))

    # 2. bootstrap común a todas las columnas
    cb = remuestrear(cnt, rng, NBOOT)
    rb = remuestrear_auditoria(kn, rng, NBOOT)
    kn_pool = tasas_auditoria(t, pooled_U=True)
    upool = rng.binomial(kn_pool["U_core"][1], kn_pool["U_core"][0] / kn_pool["U_core"][1], NBOOT) / kn_pool["U_core"][1]
    rb_pool = dict(rb, U_core=upool, U_secondary=upool, U_floor=upool)
    r_pool = dict(r0, **{c: kn_pool[c][0] / kn_pool[c][1] for c in ["U_core", "U_secondary", "U_floor"]})
    g = t[t.en_gold.astype(bool)]
    zero = {e: rng.beta(0.5, (g.estrato == e).sum() + 0.5, NBOOT) for e in ["S4", "C0"]}
    assert all((g[g.estrato == e].label == "SF").sum() == 0 for e in zero)

    pt_u = estimar(cnt, pob, r0, False)
    pt_c = estimar(cnt, pob, r0, True)
    pt_p = estimar(cnt, pob, r_pool, True)
    bs_u = estimar(cnt, pob, rb, False, cnt_boot=cb)
    bs_c = estimar(cnt, pob, rb, True, cnt_boot=cb)
    bs_p = estimar(cnt, pob, rb_pool, True, cnt_boot=cb)
    bs_z = estimar(cnt, pob, rb, True, cnt_boot=cb, zero_draw=zero)

    q = lambda v: (np.percentile(v, 2.5), np.percentile(v, 97.5))
    filas = []
    for p in ORDEN_PAIS:
        c = pub.loc[p, "country"]
        lo_u, hi_u = q(bs_u[p]); lo_c, hi_c = q(bs_c[p]); lo_p, hi_p = q(bs_p[p]); _, hi_z = q(bs_z[p])
        d = bs_c[p] - bs_c["spain"]
        filas.append({"pais": p, "country": c, "nivel_paper": NIVEL_PAPER.get(c, NIVEL_PAPER.get("Dominican Rep.") if p == "republica_dominicana" else np.nan),
                      "pub_tasa": pub.loc[p, "tasa_diseno"], "pub_lo": pub.loc[p, "diseno_lo"], "pub_hi": pub.loc[p, "diseno_hi"],
                      "rec_tasa": pt_u[p][0], "rec_lo": lo_u, "rec_hi": hi_u,
                      "corr_tasa": pt_c[p][0], "corr_lo": lo_c, "corr_hi": hi_c, "corr_hi_cero_jeffreys": hi_z,
                      "corr_pool_tasa": pt_p[p][0], "corr_pool_lo": lo_p, "corr_pool_hi": hi_p,
                      "razon_corr_rec": pt_c[p][0] / pt_u[p][0],
                      "dif_espana": pt_c[p][0] - pt_c["spain"][0], "dif_espana_lo": q(d)[0], "dif_espana_hi": q(d)[1],
                      "nivel_rec": nivel_regla(lo_u), "nivel_corr": nivel_regla(lo_c), "nivel_corr_pool": nivel_regla(lo_p)})
    res = pd.DataFrame(filas)
    res["supera_espana"] = (res.dif_espana_lo > 0) & (res.pais != "spain")
    res.to_csv(os.path.join(OUT, "tasas_corregidas.csv"), index=False)

    # 3. agregados por nivel (media no ponderada de los países del nivel del paper, sin Cuba ni Bolivia en el piso)
    niv = []
    for nv, ps in [("core", ["venezuela", "panama"]), ("secondary", ["republica_dominicana", "ecuador", "usa"]),
                   ("floor (sin Cuba ni Bolivia)", [p for p in ORDEN_PAIS[5:] if p not in ("cuba", "bolivia")])]:
        x = res[res.pais.isin(ps)]
        niv.append({"nivel": nv, "paises": len(ps), "rec_min": x.rec_tasa.min(), "rec_max": x.rec_tasa.max(),
                    "corr_min": x.corr_tasa.min(), "corr_max": x.corr_tasa.max(),
                    "corr_pool_min": x.corr_pool_tasa.min(), "corr_pool_max": x.corr_pool_tasa.max(),
                    "razon_media": x.razon_corr_rec.mean()})
    niv = pd.DataFrame(niv)
    # separación entre niveles: mínimo del nivel superior − máximo del inferior, en cada réplica
    piso = [p for p in ORDEN_PAIS[5:] if p not in ("cuba", "bolivia")]
    sep = []
    for nombre, arriba, abajo in [("min(núcleo) − max(secundario)", ["venezuela", "panama"], ["republica_dominicana", "ecuador", "usa"]),
                                  ("min(secundario) − max(piso)", ["republica_dominicana", "ecuador", "usa"], piso)]:
        for col, bs, pt in [("sin corregir", bs_u, pt_u), ("corregida", bs_c, pt_c), ("PPV único", bs_p, pt_p)]:
            v = np.min([bs[p] for p in arriba], 0) - np.max([bs[p] for p in abajo], 0)
            v0 = min(pt[p][0] for p in arriba) - max(pt[p][0] for p in abajo)
            sep.append({"contraste": nombre, "tasa": col, "dif": v0, "lo": q(v)[0], "hi": q(v)[1]})
    sep = pd.DataFrame(sep)
    sep.to_csv(os.path.join(OUT, "separacion_niveles.csv"), index=False)

    # 4. markdown
    L = ["## Tarea 1. Tasas por país corregidas con la auditoría\n",
         f"Reconstrucción del estimador sin corregir: se elige la variante `{elegida}` del descuento sin *ser* "
         f"(diferencia máxima con `tasa_diseno` publicada {ajuste.max_abs_dif.iloc[0]:.3f} ‰, media "
         f"{ajuste.media_abs_dif.iloc[0]:.3f} ‰).\n", ajuste.round(3).to_markdown(index=False), "",
         "Tasas humanas por celda (tuits auditados que están en el oro):\n",
         "| celda | k | n | tasa humana de SF | Wilson 95 % |", "|---|---|---|---|---|"]
    for c, (k, n) in kn.items():
        lo, hi = wilson(k, n)
        L.append(f"| {c} | {k} | {n} | {k / n:.3f} | [{lo:.3f}, {hi:.3f}] |")
    lo, hi = wilson(*kn_pool["U_core"])
    L.append(f"| U agrupado (sensibilidad) | {kn_pool['U_core'][0]} | {kn_pool['U_core'][1]} | "
             f"{kn_pool['U_core'][0] / kn_pool['U_core'][1]:.3f} | [{lo:.3f}, {hi:.3f}] |")
    L += ["", "Tamaño de cada celda en la fase 1 (filas del oro):\n",
          t[t.en_gold.astype(bool)].celda.value_counts().to_frame("filas").to_markdown(), "",
          "Tasas por país (‰). *pub*: `tasa_diseno` de `results/tables/tasas_pais.csv`; *rec*: la misma, "
          "reconstruida aquí; *corr*: corregida con la auditoría; *pool*: corregida con un único PPV; "
          "*hi0*: límite superior si S4 y C0 no se fijan en cero (Jeffreys agrupado). Nivel con la regla de main.tex:216.\n",
          "| país | nivel paper | pub | rec | corr | hi0 | pool | corr/rec | corr − España | nivel rec | nivel corr | nivel pool |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.country} | {r.nivel_paper} | {fmt_ic(r.pub_tasa, r.pub_lo, r.pub_hi)} | "
                 f"{fmt_ic(r.rec_tasa, r.rec_lo, r.rec_hi)} | {fmt_ic(r.corr_tasa, r.corr_lo, r.corr_hi)} | "
                 f"{r.corr_hi_cero_jeffreys:.2f} | {fmt_ic(r.corr_pool_tasa, r.corr_pool_lo, r.corr_pool_hi)} | "
                 f"{r.razon_corr_rec:.2f} | {fmt_ic(r.dif_espana, r.dif_espana_lo, r.dif_espana_hi)} | "
                 f"{r.nivel_rec} | {r.nivel_corr} | {r.nivel_corr_pool} |")
    L += ["", "Por nivel del paper (rango de los países):\n", niv.round(2).to_markdown(index=False), "",
          "Separación entre niveles (‰, IC bootstrap; piso sin Cuba ni Bolivia):\n",
          sep.round(2).to_markdown(index=False), "",
          "Países cuya tasa corregida supera a España (límite inferior de la diferencia > 0): " +
          ", ".join(res[res.supera_espana].country) + ".", "",
          "Países que cambian de nivel (regla de main.tex:216) entre la tasa publicada y la corregida: " +
          (", ".join(f"{r.country} ({r.nivel_paper} → {r.nivel_corr})" for r in res.itertuples()
                     if r.nivel_corr != r.nivel_paper) or "ninguno") + ".", ""]
    open(os.path.join(OUT, "tasas_corregidas.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    if verbose:
        print("\n".join(L))
    return res


if __name__ == "__main__":
    main()
