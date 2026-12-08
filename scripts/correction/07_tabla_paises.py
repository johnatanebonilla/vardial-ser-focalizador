"""Opción a, tarea 7. Tabla por país con intervalos, lista para sustituir la tabla tab:countries del paper.

Columnas (‰ de tuits con ser, IC 95 %):
  clasif        tasa del clasificador (tasa_A de results/tables/tasas_pais.csv, IC bootstrap sobre hablantes);
  diseno        tasa por diseño publicada (tasa_diseno, diseno_lo, diseno_hi del mismo archivo);
  corr          tasa corregida con la auditoría (las réplicas de 01_tasas_corregidas.py; se comprueba que coincide
                con out/tasas_corregidas.csv);
  corr_hi_jeffreys   límite superior de la corregida si S4 y C0 no se fijan en cero: en cada réplica la tasa de SF de
                esos estratos se sortea de una Beta(0.5, n + 0.5) agrupada sobre todos los países (n = 757 y 1.154),
                el mismo sorteo para todos los países (es la columna corr_hi_cero_jeffreys de 01);
  dif_espana    corregida − España, con la diferencia calculada en cada réplica.
Dos columnas más, solo en el CSV, para la pregunta del revisor sobre qué diferencias con España sobreviven sin el
supuesto de cero. Las dos usan sorteos nuevos (después de los de 01, con el mismo generador):
  dif_espana_jeff_*       Jeffreys agrupado con el mismo sorteo en todos los países (el de corr_hi_jeffreys): supone
                          que S4 y C0 tienen la misma tasa en todos los países, y el desplazamiento casi se cancela;
  dif_espana_jeffind_*    la misma Beta agrupada, pero con un sorteo independiente por país (la tasa de S4 y C0 puede
                          diferir entre países dentro de lo que permite el cero agrupado);
  corr_hi_jeffreys_pais   límite superior con una Beta(0.5, n_pais + 0.5) propia de cada país (35-40 tuits de S4 y
                          50-60 de C0 por país), sin agrupar: lo que acota la muestra de cada país por sí sola.

Uso: python 07_tabla_paises.py
Salidas: out/tabla_paises.csv, out/tabla_paises.md, out/tabla_paises.tex (una columna, con \\resizebox) y
         out/tabla_paises_ancha.tex (table*, con hablantes).
"""
import os

import numpy as np
import pandas as pd

from comun import NBOOT, ORDEN_PAIS, OUT, DosFases, estimar, fmt_ic, ic

EN = {"republica_dominicana": "Dominican Rep.", "usa": "United States"}
NIVEL = {"colombia": "core", "venezuela": "core", "panama": "core", "republica_dominicana": "secondary",
         "ecuador": "secondary", "usa": "secondary"}
ORDEN_TABLA = ["colombia"] + [p for p in ORDEN_PAIS if p != "cuba"] + ["cuba"]     # el orden de la tabla del paper


def por_pais(d, sorteos):
    """Réplicas de la tasa corregida con un sorteo de S4 y C0 propio de cada país. sorteos: {pais: {estrato: (B,)}}."""
    return {p: estimar(d.cnt, d.pob[d.pob.pais == p], d.rb, True, cnt_boot=d.cb, zero_draw=sorteos[p])[p]
            for p in ORDEN_PAIS}


def num(x, negrita=False):
    s = f"{x:.2f}".replace("-", "$-$")
    return f"\\textbf{{{s}}}" if negrita else s


def con_ic(x, lo, hi, negrita=False):
    if pd.isna(x):
        return "--"
    return f"{num(x, negrita)} {{\\scriptsize [{num(lo)}, {num(hi)}]}}"


def latex(res, ancha):
    cols = "@{}l" + ("r" if ancha else "") + "rllrl" + "r@{}"
    cab = ["Country"] + (["speakers"] if ancha else []) + ["classif.", "design", "corrected", "upper", "$-$ Spain",
                                                           "\\SF{}/(\\SF{}+\\SH{})"]
    L = ["\\begin{table*}[t]" if ancha else "\\begin{table}[t]",
         "\\centering\\small" if ancha else "\\centering\\footnotesize",
         "\\setlength\\tabcolsep{4pt}" if ancha else "\\setlength\\tabcolsep{2.4pt}",
         ("" if ancha else "\\resizebox{\\columnwidth}{!}{") + f"\\begin{{tabular}}{{{cols}}}",
         "\\toprule", " & ".join(cab) + " \\\\", "\\midrule"]
    for r in res.itertuples():
        b = r.nivel == "core"
        f = [r.country] + ([f"{r.hablantes:,}"] if ancha else [])
        f += [num(r.clasif, b), con_ic(r.diseno, r.diseno_lo, r.diseno_hi, b), con_ic(r.corr, r.corr_lo, r.corr_hi, b),
              "--" if pd.isna(r.corr_hi_jeffreys) else num(r.corr_hi_jeffreys),
              "--" if r.pais in ("colombia", "spain") else con_ic(r.dif_espana, r.dif_espana_lo, r.dif_espana_hi),
              f"{r.sf_pref_pct:.1f}"]
        L.append(" & ".join(f) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}" + ("" if ancha else "}"),
          "\\caption{\\SF{} per 1,000 tweets with \\ser{} by country, as classifier rate, design-based rate and "
          "audit-corrected design-based rate, with 95\\% intervals. \\emph{Upper} is the upper bound of the corrected "
          "rate when strata S4 and C0 receive a pooled Jeffreys rate instead of zero, and \\emph{$-$ Spain} is the "
          "corrected rate minus that of Spain. The last column gives \\SF{} as a percentage of \\SF{}+\\SH{} "
          "(classifier). Bold marks the core.}",
          "\\label{tab:countries}", "\\end{table*}" if ancha else "\\end{table}"]
    return "\n".join(L) + "\n"


def main():
    d = DosFases()
    pt = d.puntual(d.r0)
    bs = d.replicas(d.rb)
    bs_z = d.replicas(d.rb, zero_draw=d.zero)
    # sorteos nuevos, después de los de 01: Beta agrupada independiente por país y Beta propia de cada país
    ind = {e: d.rng.beta(0.5, d.n_cero[e] + 0.5, (len(ORDEN_PAIS), NBOOT)) for e in ["S4", "C0"]}
    pro = {e: np.array([d.rng.beta(0.5, d.n_cero_pais[e][p] + 0.5, NBOOT) for p in ORDEN_PAIS]) for e in ["S4", "C0"]}
    bs_i = por_pais(d, {p: {e: ind[e][i] for e in ind} for i, p in enumerate(ORDEN_PAIS)})
    bs_p = por_pais(d, {p: {e: pro[e][i] for e in pro} for i, p in enumerate(ORDEN_PAIS)})

    pub = d.pub
    filas = []
    for p in ORDEN_TABLA:
        f = {"pais": p, "country": EN.get(p, pub.loc[p, "country"]), "nivel": NIVEL.get(p, "floor"),
             "hablantes": int(pub.loc[p, "hablantes"]), "clasif": pub.loc[p, "tasa_A"],
             "clasif_lo": pub.loc[p, "boot_lo"], "clasif_hi": pub.loc[p, "boot_hi"],
             "diseno": pub.loc[p, "tasa_diseno"], "diseno_lo": pub.loc[p, "diseno_lo"],
             "diseno_hi": pub.loc[p, "diseno_hi"]}
        if p in pt:
            dif, dz, di = bs[p] - bs["spain"], bs_z[p] - bs_z["spain"], bs_i[p] - bs_i["spain"]
            f.update({"corr": pt[p], "corr_lo": ic(bs[p])[0], "corr_hi": ic(bs[p])[1],
                      "corr_lo_jeffreys": ic(bs_z[p])[0], "corr_hi_jeffreys": ic(bs_z[p])[1],
                      "dif_espana": pt[p] - pt["spain"], "dif_espana_lo": ic(dif)[0], "dif_espana_hi": ic(dif)[1],
                      "supera_espana": bool(ic(dif)[0] > 0) and p != "spain",
                      "dif_espana_jeff_lo": ic(dz)[0], "dif_espana_jeff_hi": ic(dz)[1],
                      "supera_espana_jeff": bool(ic(dz)[0] > 0) and p != "spain",
                      "dif_espana_jeffind_lo": ic(di)[0], "dif_espana_jeffind_hi": ic(di)[1],
                      "supera_espana_jeffind": bool(ic(di)[0] > 0) and p != "spain",
                      "corr_hi_jeffreys_pais": ic(bs_p[p])[1]})
        f["sf_pref_pct"] = 100 * pub.loc[p, "SF_A"] / (pub.loc[p, "SF_A"] + pub.loc[p, "SH_A"])
        filas.append(f)
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(OUT, "tabla_paises.csv"), index=False)

    # comprobación con las salidas de 01
    t1 = pd.read_csv(os.path.join(OUT, "tasas_corregidas.csv")).set_index("pais")
    x = res.set_index("pais").loc[t1.index]
    pares = [("corr", "corr_tasa"), ("corr_lo", "corr_lo"), ("corr_hi", "corr_hi"),
             ("corr_hi_jeffreys", "corr_hi_cero_jeffreys"), ("dif_espana", "dif_espana"),
             ("dif_espana_lo", "dif_espana_lo"), ("dif_espana_hi", "dif_espana_hi"), ("diseno", "pub_tasa")]
    igual = all(np.allclose(x[a].to_numpy(float), t1[b].to_numpy(float), atol=1e-9) for a, b in pares)
    assert igual, "no coincide con tasas_corregidas.csv"

    open(os.path.join(OUT, "tabla_paises.tex"), "w", encoding="utf-8").write(latex(res, ancha=False))
    open(os.path.join(OUT, "tabla_paises_ancha.tex"), "w", encoding="utf-8").write(latex(res, ancha=True))

    v = res[res["corr"].notna()]
    L = ["## Tarea 7. Tabla por país con intervalos\n",
         "Tasas en ‰ con IC 95 %. *sup. Jeffreys*: límite superior de la corregida si S4 y C0 reciben una tasa de "
         "Jeffreys agrupada en lugar de cero. Coincide con `tasas_corregidas.csv`: " + ("sí" if igual else "no") + ".\n",
         "| país | clasificador | diseño | corregida | sup. Jeffreys | corregida − España |", "|---|---|---|---|---|---|"]
    for r in res.itertuples():
        if pd.isna(r.corr):
            L.append(f"| {r.country} | {fmt_ic(r.clasif, r.clasif_lo, r.clasif_hi)} | — | — | — | — |")
            continue
        dif = "—" if r.pais == "spain" else fmt_ic(r.dif_espana, r.dif_espana_lo, r.dif_espana_hi)
        L.append(f"| {r.country} | {fmt_ic(r.clasif, r.clasif_lo, r.clasif_hi)} | "
                 f"{fmt_ic(r.diseno, r.diseno_lo, r.diseno_hi)} | {fmt_ic(r.corr, r.corr_lo, r.corr_hi)} | "
                 f"{r.corr_hi_jeffreys:.2f} | {dif} |")
    L += ["", "Diferencia con España sin el supuesto de cero en S4 y C0 (IC 95 % de corregida − España):\n",
          "| país | cero en S4 y C0 (principal) | Jeffreys agrupado, mismo sorteo | Jeffreys agrupado, sorteo por país | "
          "sup. con Jeffreys por país |", "|---|---|---|---|---|"]
    for r in v.itertuples():
        if r.pais == "spain":
            L.append(f"| {r.country} | — | — | — | {r.corr_hi_jeffreys_pais:.1f} |")
            continue
        L.append(f"| {r.country} | [{r.dif_espana_lo:.2f}, {r.dif_espana_hi:.2f}] | "
                 f"[{r.dif_espana_jeff_lo:.2f}, {r.dif_espana_jeff_hi:.2f}] | "
                 f"[{r.dif_espana_jeffind_lo:.2f}, {r.dif_espana_jeffind_hi:.2f}] | {r.corr_hi_jeffreys_pais:.1f} |")
    for col, nombre in [("supera_espana", "cero en S4 y C0"), ("supera_espana_jeff", "Jeffreys agrupado, mismo sorteo"),
                        ("supera_espana_jeffind", "Jeffreys agrupado, sorteo por país")]:
        ps = list(v[v[col].astype(bool)].country)
        L.append(f"\nPor encima de España (límite inferior > 0), {nombre}: {len(ps)} países" +
                 (" (" + ", ".join(ps) + ")." if ps else "."))
    L.append(f"\nDesplazamiento del límite superior con Jeffreys agrupado: de "
             f"{(v.corr_hi_jeffreys - v.corr_hi).min():.2f} a {(v.corr_hi_jeffreys - v.corr_hi).max():.2f} ‰ "
             f"(mediana {(v.corr_hi_jeffreys - v.corr_hi).median():.2f}).")
    L.append("")
    open(os.path.join(OUT, "tabla_paises.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
