"""Opción a, tarea 11 (21 nov. 2026). Sensibilidad de las tasas corregidas a la celda discutida.

Motivo. La tercera revisión independiente señala que los 100 tuits discutidos de la auditoría no son un sorteo de
toda la celda D. La auditoría sorteó tuits en que Claude se opone a Gemma y Mistral (91 con SF de Gemma y de
Mistral sin Claude, 9 con SF solo de Claude). La celda D del conjunto de referencia tiene además 154 tuits con SF
de Claude y de uno solo de los otros dos (todos SF de consenso), que la auditoría no cubre. La corrección
publicada da a toda la celda D una sola tasa (13/95).

Qué hace. Divide D en tres partes según el patrón de voto y recalcula las tasas corregidas por país con el mismo
estimador en dos fases (Hájek por estrato, bootstrap de 2.000 réplicas, semilla de comun.py):
  D_gm   SF de Gemma y de Mistral, sin Claude       auditada (tasa propia)
  D_c    SF solo de Claude                          auditada (tasa propia)
  D_c2   SF de Claude y de uno de los otros dos     sin auditar
Alternativas (fijadas en esta cabecera antes de correr):
  publicada      toda la celda D con 13/95 (reproduce out/tasas_corregidas.csv)
  dividida_U     D_gm y D_c con su tasa; D_c2 con la tasa de los SF unánimes del nivel de su país
  dividida_C     D_gm y D_c con su tasa; D_c2 con la tasa de los SF solo de Claude
  dividida_1     D_gm y D_c con su tasa; D_c2 conserva su etiqueta de consenso (cota superior)
  dividida_baja  D_gm y D_c con su tasa; D_c2 con la tasa de D_gm (cota inferior)
Las brechas entre niveles se calculan como en 06_brecha_niveles.py (medias de países fijos por nivel).

Segunda parte (misma cabecera, fijada antes de correr). La precisión del modelo colombiano frente a la etiqueta
humana (09_precision_humana_diseno.py) usa las mismas celdas dentro del estrato E0, así que se recalcula con las
mismas alternativas. Se añade una cota inferior: las filas de E0 excluidas del conjunto de referencia (erratas,
empates, duplicados y plantillas, además de las descontadas como sin ser) cuentan como falsos positivos.

Uso: python 11_celda_discutida.py     Salidas: out/celda_discutida.csv, out/celda_discutida.md
"""
import os

import numpy as np
import pandas as pd

from comun import (NBOOT, NIVELES, ORDEN_PAIS, OUT, PAISES_NIVEL, SEED, cargar_ids, ic, poblacion)

TIPOS = ["fuera_sf", "fuera_no", "noser", "U_core", "U_secondary", "U_floor", "N", "Dgm", "Dc",
         "Dc2_core", "Dc2_secondary", "Dc2_floor"]


def partes(t):
    """Parte de la celda D de cada fila (NaN fuera de D)."""
    cs = t.claude_sf == 1
    gm = t.g_sf.astype(bool) & t.m_sf.astype(bool)
    uno = t.g_sf.astype(bool) ^ t.m_sf.astype(bool)
    p = pd.Series(np.nan, index=t.index, dtype=object)
    d = t.celda == "D"
    p[d & gm & ~cs] = "Dgm"
    p[d & ~gm & ~uno] = "Dc"            # ni Gemma ni Mistral: revisada por SF solo de Claude
    p[d & cs & uno] = "Dc2"
    assert p[d].notna().all(), "filas de D sin parte"
    return p


def tipos(t, noser):
    ty = pd.Series(np.nan, index=t.index, dtype=object)
    g = t.en_gold.astype(bool)
    sf = t.label == "SF"
    ty[g & (t.celda == "fuera") & sf] = "fuera_sf"
    ty[g & (t.celda == "fuera") & ~sf] = "fuera_no"
    for c in ["U_core", "U_secondary", "U_floor", "N"]:
        ty[g & (t.celda == c)] = c
    p = partes(t)
    ty[g & (p == "Dgm")] = "Dgm"
    ty[g & (p == "Dc")] = "Dc"
    for n in NIVELES:
        ty[g & (p == "Dc2") & (t.nivel == n)] = f"Dc2_{n}"
    ty[noser] = "noser"
    return ty


def estimar(cnt, pob, y, cb=None):
    out = {}
    iq = TIPOS.index("noser")
    for pais, gp in pob.groupby("pais"):
        num, den = 0.0, 0.0
        for e, Ne in gp.set_index("estrato").N.items():
            key = (pais, e)
            if key not in cnt.index or cnt.loc[key].sum() == 0:
                den = den + Ne
                continue
            c = cb[key] if cb is not None else cnt.loc[key].to_numpy()[None, :].astype(float)
            n = c.sum(1)
            ybar = sum(c[:, j] * np.asarray(y[tp]) for j, tp in enumerate(TIPOS)) / n
            num = num + Ne * ybar
            den = den + Ne * (1 - c[:, iq] / n)
        out[pais] = 1000 * num / den
    return out


def main():
    rng = np.random.default_rng(SEED)
    t = cargar_ids()
    pob = poblacion()
    # variante C del descuento sin ser, la que eligió 01_tasas_corregidas.py (comun.DosFases().variante)
    noser = t.excl_resto.astype(bool) & ~t.dudoso_cand.astype(bool)
    ty = tipos(t, noser)
    d = pd.DataFrame({"pais": t.pais, "estrato": t.estrato, "ty": ty}).dropna()
    cnt = d.pivot_table(index=["pais", "estrato"], columns="ty", aggfunc="size", fill_value=0).reindex(
        columns=TIPOS, fill_value=0)

    # tasas humanas por celda (tuits auditados que están en el conjunto de referencia)
    a = t[t.grupo.notna() & (t.celda != "excluida")].copy()
    a["parte"] = partes(t).reindex(a.index)
    kn = {c: (int((a[a.celda == c].human == "SF").sum()), int((a.celda == c).sum()))
          for c in ["U_core", "U_secondary", "U_floor", "N", "D"]}
    for p in ["Dgm", "Dc", "Dc2"]:
        x = a[a.parte == p]
        kn[p] = (int((x.human == "SF").sum()), len(x))
    r = {c: (k / n if n else np.nan) for c, (k, n) in kn.items()}
    cb = {key: (rng.multinomial(int(row.sum()), row.to_numpy() / row.sum(), size=NBOOT).astype(float)
                if row.sum() > 0 else np.zeros((NBOOT, len(TIPOS)))) for key, row in cnt.iterrows()}
    rb = {c: rng.binomial(n, k / n, size=NBOOT) / n for c, (k, n) in kn.items() if n}

    def y(alt, rr):
        base = {"fuera_sf": 1.0, "fuera_no": 0.0, "noser": 0.0, "U_core": rr["U_core"],
                "U_secondary": rr["U_secondary"], "U_floor": rr["U_floor"], "N": rr["N"]}
        if alt == "publicada":
            return dict(base, Dgm=rr["D"], Dc=rr["D"], **{f"Dc2_{n}": rr["D"] for n in NIVELES})
        base = dict(base, Dgm=rr["Dgm"], Dc=rr["Dc"])
        if alt == "dividida_U":
            return dict(base, **{f"Dc2_{n}": rr[f"U_{n}"] for n in NIVELES})
        if alt == "dividida_C":
            return dict(base, **{f"Dc2_{n}": rr["Dc"] for n in NIVELES})
        if alt == "dividida_1":
            return dict(base, **{f"Dc2_{n}": 1.0 for n in NIVELES})
        if alt == "dividida_baja":
            return dict(base, **{f"Dc2_{n}": rr["Dgm"] for n in NIVELES})
        raise ValueError(alt)

    ALT = ["publicada", "dividida_U", "dividida_C", "dividida_1", "dividida_baja"]
    pub = pd.read_csv(os.path.join(OUT, "tasas_corregidas.csv")).set_index("pais")
    filas, res = [], {}
    for alt in ALT:
        pt = {p: v[0] for p, v in estimar(cnt, pob, y(alt, r)).items()}
        bs = estimar(cnt, pob, y(alt, rb), cb)
        res[alt] = (pt, bs)
        for p in ORDEN_PAIS:
            lo, hi = ic(bs[p])
            dsp = bs[p] - bs["spain"]
            filas.append({"alternativa": alt, "pais": p, "tasa": pt[p], "lo": lo, "hi": hi,
                          "dif_espana_lo": ic(dsp)[0], "supera_espana": bool(ic(dsp)[0] > 0) if p != "spain" else False})
    T = pd.DataFrame(filas)
    T.to_csv(os.path.join(OUT, "celda_discutida.csv"), index=False)
    chk = max(abs(res["publicada"][0][p] - pub.loc[p, "corr_tasa"]) for p in ORDEN_PAIS)
    assert chk < 1e-9, chk

    L = ["## Tarea 11. Sensibilidad de las tasas corregidas a la celda discutida", "",
         "Tasas humanas de SF por celda (auditados que están en el conjunto de referencia): "
         + "; ".join(f"{c} {k}/{n}" for c, (k, n) in kn.items()) + ".",
         f"Filas de la celda D en el conjunto de referencia: Dgm {int((ty == 'Dgm').sum())}, Dc {int((ty == 'Dc').sum())}, "
         f"Dc2 {int(ty.astype(str).str.startswith('Dc2').sum())} "
         f"(núcleo {int((ty == 'Dc2_core').sum())}, secundario {int((ty == 'Dc2_secondary').sum())}, piso {int((ty == 'Dc2_floor').sum())}).",
         f"Comprobación: la alternativa «publicada» reproduce `tasas_corregidas.csv` con diferencia máxima {chk:.2e} ‰.", "",
         "### Tasas corregidas (‰) con IC 95 %", "",
         "| país | " + " | ".join(ALT) + " |", "|---|" + "---|" * len(ALT)]
    for p in ORDEN_PAIS:
        celdas = []
        for alt in ALT:
            x = T[(T.alternativa == alt) & (T.pais == p)].iloc[0]
            celdas.append(f"{x.tasa:.2f} [{x.lo:.2f}, {x.hi:.2f}]")
        L.append(f"| {p} | " + " | ".join(celdas) + " |")
    L += ["", "### Brechas entre niveles (medias de países, ‰) y países del piso por encima de España", "",
          "| alternativa | núcleo − secundario | secundario − piso | núcleo − resto | máximo fuera del núcleo | piso > España |",
          "|---|---|---|---|---|---|"]
    for alt in ALT:
        pt, bs = res[alt]

        def brecha(arriba, abajo):
            A = np.array([bs[p] for p in PAISES_NIVEL[arriba]]).mean(0)
            Z = np.array([bs[p] for p in PAISES_NIVEL[abajo]]).mean(0)
            d0 = np.mean([pt[p] for p in PAISES_NIVEL[arriba]]) - np.mean([pt[p] for p in PAISES_NIVEL[abajo]])
            lo, hi = ic(A - Z)
            return f"{d0:.2f} [{lo:.2f}, {hi:.2f}]"

        x = T[T.alternativa == alt].set_index("pais")
        piso = [p for p in PAISES_NIVEL["floor"] if p != "spain"]
        mx = max(ORDEN_PAIS[2:], key=lambda p: pt[p])
        L.append(f"| {alt} | {brecha('core', 'secondary')} | {brecha('secondary', 'floor')} | {brecha('core', 'resto')} | "
                 f"{pt[mx]:.2f} ({mx}) | {int(x.loc[piso, 'supera_espana'].sum())} de {len(piso)} |")
    # ---- precisión del modelo colombiano en E0 (población: tuits que ese modelo etiqueta SF)
    AMB = {"20 países": ORDEN_PAIS, "núcleo": PAISES_NIVEL["core"], "secundario": PAISES_NIVEL["secondary"],
           "piso (15 países)": PAISES_NIVEL["floor_todos"]}
    NE0 = pob[pob.estrato == "E0"].set_index("pais").N
    iq = TIPOS.index("noser")
    e0 = t.estrato == "E0"
    n_excl = {q: int((e0 & (t.pais == q) & ty.isna()).sum()) for q in ORDEN_PAIS}   # excluidas sin tipo
    pr_filas = []
    L += ["", "### Precisión del modelo colombiano frente a la etiqueta humana (estrato E0, ponderada por el diseño)", "",
          f"Filas de E0 excluidas del conjunto de referencia y sin tipo: {sum(n_excl.values())} "
          f"(además de las {int(cnt.xs('E0', level='estrato')['noser'].sum())} descontadas como sin *ser*).", "",
          "| alternativa | " + " | ".join(AMB) + " |", "|---|" + "---|" * len(AMB)]

    def prec(yv, paises, boot, cota=False):
        num, den = 0.0, 0.0
        for q in paises:
            x = cb[(q, "E0")] if boot else cnt.loc[(q, "E0")].to_numpy()[None, :].astype(float)
            n = x.sum(1)
            W = NE0[q] / (n + (n_excl[q] if cota else 0))
            num = num + W * sum(x[:, j] * np.asarray(yv[tp]) for j, tp in enumerate(TIPOS))
            den = den + W * ((n + n_excl[q]) if cota else (n - x[:, iq]))
        return num / den

    for alt in ALT + ["dividida_U, excluidas como falsos positivos"]:
        base, cota = (alt, False) if alt in ALT else ("dividida_U", True)
        celdas = []
        for amb, paises in AMB.items():
            pt0 = prec(y(base, r), paises, False, cota)[0]
            lo, hi = ic(prec(y(base, rb), paises, True, cota))
            celdas.append(f"{pt0:.3f} [{lo:.3f}, {hi:.3f}]")
            pr_filas.append({"alternativa": alt, "ambito": amb, "precision": pt0, "lo": lo, "hi": hi})
        L.append(f"| {alt} | " + " | ".join(celdas) + " |")
    pd.DataFrame(pr_filas).to_csv(os.path.join(OUT, "celda_discutida_precision.csv"), index=False)
    open(os.path.join(OUT, "celda_discutida.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
