"""Opción a, tarea 8. Agrupación parcial (partial pooling) de las tasas de confirmación del SF unánime.

La corrección principal usa una tasa por nivel (núcleo 9/13, secundario 7/10, piso 8/27) y la única sensibilidad
fijada era una tasa común (24/50). Aquí se ajusta el punto intermedio, como análisis de sensibilidad posterior a
la revisión (no estaba fijado de antemano):

  modelo        k_l ~ Binomial(n_l, p_l),  p_l ~ Beta(a, b),  l = núcleo, secundario, piso;
  ajuste        Bayes empírico: (a, b) por máxima verosimilitud de la beta-binomial marginal,
                sum_l [ln B(k_l + a, n_l − k_l + b) − ln B(a, b)], con mu = a/(a+b) y M = a+b; M acotado en
                [0.01, 10.000] (el límite superior equivale a la tasa común, el inferior a no agrupar);
  tasa encogida media posterior (k_l + a) / (n_l + M) = w_l · k_l/n_l + (1 − w_l) · mu, con w_l = n_l / (n_l + M);
  comprobación  el mismo cálculo con (mu, M) por el método de los momentos de Kleinman (1973), con pesos n_l.
  identificación  con tres niveles M queda mal determinado, así que se informa de su intervalo de verosimilitud
                perfilada (caída de 1.92 en la log-verosimilitud) y del contraste de razón de verosimilitudes de la
                tasa común (M infinito) frente a la beta-binomial, con p de la mezcla 50:50 de chi2(0) y chi2(1)
                porque la hipótesis nula está en el borde del espacio de parámetros.
D y N no cambian (ya son tasas comunes a todos los países).

Intervalos: el mismo bootstrap en dos fases de 01_tasas_corregidas.py (mismas réplicas). En cada réplica se
vuelven a ajustar (a, b) con los k_l remuestreados, así que el intervalo incluye la incertidumbre de M, que con
tres niveles es grande.

Uso: python 08_pooling_parcial.py
Salidas: out/pooling_parcial_ajuste.csv (hiperparámetros), out/pooling_parcial_tasas.csv (tasas de confirmación),
         out/pooling_parcial.csv (países),
         out/pooling_parcial_brechas.csv (brechas), out/pooling_parcial.md,
         out/tabla_brechas.tex (tabla de brechas para el apéndice del paper, con las cuatro versiones de la tasa)
"""
import os

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import betaln, expit
from scipy.stats import chi2

from comun import CONTRASTES, NBOOT, ORDEN_PAIS, OUT, PAISES_NIVEL, DosFases, brechas, fmt_ic, ic, wilson

CELDAS_U = ["U_core", "U_secondary", "U_floor"]
EN = {"republica_dominicana": "Dominican Rep.", "usa": "United States"}
M_MIN, M_MAX = 0.01, 1e4
NOMBRE_EST = {"min_max": "mínimo − máximo", "medias": "diferencia de medias", "medianas": "diferencia de medianas",
              "razon_medias": "razón de medias"}


def nivel_regla(lo):
    return "core" if lo >= 4 else ("secondary" if lo >= 1 else "floor")


def loglik(k, n, mu, M):
    """Log-verosimilitud marginal de la beta-binomial (sin los coeficientes binomiales)."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    return float(np.sum(betaln(k + mu * M, n - k + (1 - mu) * M) - betaln(mu * M, (1 - mu) * M)))


def loglik_comun(k, n):
    """Límite de loglik cuando M tiende a infinito: una binomial con la tasa común."""
    p = np.sum(k) / np.sum(n)
    return float(np.sum(k) * np.log(p) + (np.sum(n) - np.sum(k)) * np.log(1 - p))


def perfil_M(k, n, ll_max):
    """Intervalo de verosimilitud perfilada de M (rejilla fija; M_MAX como límite superior = no acotado)."""
    Ms = np.exp(np.linspace(np.log(M_MIN), np.log(M_MAX), 400))
    mus = np.linspace(0.05, 0.95, 361)
    prof = np.array([max(loglik(k, n, mu, M) for mu in mus) for M in Ms])
    dentro = Ms[prof >= ll_max - 1.92]
    return float(dentro.min()), float(dentro.max())


def ajuste_mv(k, n):
    """(mu, M) de máxima verosimilitud de la beta-binomial. Varios arranques deterministas y L-BFGS-B."""
    k, n = np.asarray(k, float), np.asarray(n, float)

    def nll(x):
        mu, M = expit(x[0]), np.exp(x[1])
        a, b = mu * M, (1 - mu) * M
        return -np.sum(betaln(k + a, n - k + b) - betaln(a, b))

    p = np.clip(k.sum() / n.sum(), 1e-3, 1 - 1e-3)
    mejor = None
    for M0 in [0.5, 2.0, 10.0, 100.0, M_MAX]:
        r = minimize(nll, [np.log(p / (1 - p)), np.log(M0)], method="L-BFGS-B",
                     bounds=[(-8, 8), (np.log(M_MIN), np.log(M_MAX))])
        if mejor is None or r.fun < mejor.fun - 1e-10:
            mejor = r
    return float(expit(mejor.x[0])), float(np.exp(mejor.x[1]))


def ajuste_mm(k, n):
    """(mu, M) por momentos (Kleinman 1973) con pesos n_l. rho <= 0 equivale a la tasa común (M = M_MAX)."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    N, p = n.sum(), k / n
    mu = k.sum() / N
    if mu <= 0 or mu >= 1:
        return float(np.clip(mu, 1e-3, 1 - 1e-3)), M_MAX
    S = np.sum(n * (p - mu) ** 2)
    c = np.sum(1 - n / N)
    rho = (S - mu * (1 - mu) * c) / (mu * (1 - mu) * (np.sum(n * (1 - n / N)) - c))
    if rho <= 0:
        return float(mu), M_MAX
    return float(mu), float(np.clip(1 / rho - 1, M_MIN, M_MAX))


def encoger(k, n, mu, M):
    return (np.asarray(k, float) + mu * M) / (np.asarray(n, float) + M)


def latex_brechas(br):
    """Tabla para el apéndice: brechas (piso sin Cuba ni Bolivia) con las cuatro versiones de la tasa."""
    filas = [("sin corregir", "Uncorrected"), ("niveles", "Rate by level (main)"),
             ("encogida MV", "Shrunken rates"), ("PPV único", "Single rate")]
    x = br[br.piso.str.startswith("sin")].set_index(["contraste", "estadistico", "tasa"])

    def celda(c, e, t):
        r = x.loc[(c, e, t)]
        return (f"{r.dif:.2f} {{\\scriptsize [{r.lo:.2f}, {r.hi:.2f}]}}").replace("-", "$-$")

    L = ["\\begin{table}[t]", "\\centering\\footnotesize", "\\setlength\\tabcolsep{2.4pt}",
         "\\resizebox{\\columnwidth}{!}{\\begin{tabular}{@{}llll@{}}", "\\toprule",
         "Confirmation of unanimous \\SF{} & means & medians & min.\\ $-$ max. \\\\"]
    for (c, _, _), titulo in zip(CONTRASTES, ["Core minus secondary", "Secondary minus floor"]):
        L += ["\\midrule", f"\\multicolumn{{4}}{{@{{}}l}}{{\\emph{{{titulo}}}}} \\\\"]
        for t, nombre in filas:
            L.append(f"{nombre} & " + " & ".join(celda(c, e, t) for e in ["medias", "medianas", "min_max"]) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}}",
          "\\caption{Gaps between adjacent levels in \\permil{} with 95\\% bootstrap intervals, as the difference "
          "between level means, between level medians, and between the lowest rate of the upper level and the "
          "highest rate of the lower level. The first row of each block uses the uncorrected design-based rates, "
          "and the others use the corrected rates with a confirmation rate by level, with the three rates shrunken "
          "towards a common mean, and with a single rate. The floor excludes Bolivia and Cuba.}",
          "\\label{tab:gaps}", "\\end{table}"]
    return "\n".join(L) + "\n"


def replicas_encogidas(d, ajuste):
    """Tasas encogidas en cada réplica: se reajusta (mu, M) con los k remuestreados de la fase 2."""
    n = np.array([d.kn[c][1] for c in CELDAS_U])
    kb = np.rint(np.array([d.rb[c] for c in CELDAS_U]) * n[:, None]).astype(int)      # (3, B)
    cache, r, Ms = {}, np.empty((3, NBOOT)), np.empty(NBOOT)
    for j in range(NBOOT):
        key = tuple(kb[:, j])
        if key not in cache:
            mu, M = ajuste(key, n)
            cache[key] = (encoger(key, n, mu, M), M)
        r[:, j], Ms[j] = cache[key]
    return dict(d.rb, **{c: r[i] for i, c in enumerate(CELDAS_U)}), Ms


def main():
    d = DosFases()
    k = np.array([d.kn[c][0] for c in CELDAS_U])
    n = np.array([d.kn[c][1] for c in CELDAS_U])
    fits = {"MV": ajuste_mv(k, n), "momentos": ajuste_mm(k, n)}
    r_eb = {m: dict(d.r0, **dict(zip(CELDAS_U, encoger(k, n, *f)))) for m, f in fits.items()}
    rb_eb, Ms = {}, {}
    rb_eb["MV"], Ms["MV"] = replicas_encogidas(d, ajuste_mv)
    rb_eb["momentos"], Ms["momentos"] = replicas_encogidas(d, ajuste_mm)

    # 0. hiperparámetros y cuánto los determinan tres niveles
    ll_mv, ll_com = loglik(k, n, *fits["MV"]), loglik_comun(k, n)
    lr = 2 * (ll_mv - ll_com)
    p_lr = 0.5 * chi2.sf(lr, 1)
    M_lo, M_hi = perfil_M(k, n, ll_mv)
    aj = pd.DataFrame([{"metodo": m, "mu": mu, "M": M, "a": mu * M, "b": (1 - mu) * M, "loglik": loglik(k, n, mu, M),
                        "M_boot_p2.5": np.percentile(Ms[m], 2.5), "M_boot_mediana": np.median(Ms[m]),
                        "M_boot_p97.5": np.percentile(Ms[m], 97.5),
                        "replicas_tasa_comun": (Ms[m] >= 0.999 * M_MAX).mean()} for m, (mu, M) in fits.items()])
    aj.loc[aj.metodo == "MV", ["M_perfil_lo", "M_perfil_hi", "loglik_tasa_comun", "LR_tasa_comun", "p_LR"]] = [
        M_lo, M_hi, ll_com, lr, p_lr]
    aj.to_csv(os.path.join(OUT, "pooling_parcial_ajuste.csv"), index=False)

    # 1. tasas de confirmación
    tas = []
    for i, c in enumerate(CELDAS_U):
        lo, hi = wilson(k[i], n[i])
        f = {"celda": c, "k": k[i], "n": n[i], "cruda": k[i] / n[i], "wilson_lo": lo, "wilson_hi": hi,
             "comun": d.kn_pool["U_core"][0] / d.kn_pool["U_core"][1]}
        for m, (mu, M) in fits.items():
            f.update({f"encogida_{m}": r_eb[m][c], f"encogida_{m}_lo": ic(rb_eb[m][c])[0],
                      f"encogida_{m}_hi": ic(rb_eb[m][c])[1], f"peso_propio_{m}": n[i] / (n[i] + M)})
        tas.append(f)
    tas = pd.DataFrame(tas)
    tas.to_csv(os.path.join(OUT, "pooling_parcial_tasas.csv"), index=False)

    # 2. tasas por país
    est = {"niveles": (d.puntual(d.r0), d.replicas(d.rb)), "PPV único": (d.puntual(d.r_pool), d.replicas(d.rb_pool))}
    for m in fits:
        est[f"encogida {m}"] = (d.puntual(r_eb[m]), d.replicas(rb_eb[m]))
    filas = []
    for p in ORDEN_PAIS:
        f = {"pais": p, "country": EN.get(p, d.pub.loc[p, "country"]),
             "nivel_paper": next((nv for nv in ["core", "secondary"] if p in PAISES_NIVEL[nv]), "floor")}
        for nombre, col in [("niveles", "corr"), ("encogida MV", "eb"), ("encogida momentos", "mm"), ("PPV único", "pool")]:
            pt, bs = est[nombre]
            dif = bs[p] - bs["spain"]
            f.update({f"{col}_tasa": pt[p], f"{col}_lo": ic(bs[p])[0], f"{col}_hi": ic(bs[p])[1],
                      f"{col}_nivel_regla": nivel_regla(ic(bs[p])[0]),
                      f"{col}_dif_espana": pt[p] - pt["spain"], f"{col}_dif_espana_lo": ic(dif)[0],
                      f"{col}_dif_espana_hi": ic(dif)[1], f"{col}_supera_espana": bool(ic(dif)[0] > 0) and p != "spain"})
        filas.append(f)
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(OUT, "pooling_parcial.csv"), index=False)

    # 3. brechas
    br = []
    est["sin corregir"] = (d.puntual(d.r0, False), d.replicas(d.rb, False))
    for nombre in ["sin corregir", "niveles", "encogida MV", "encogida momentos", "PPV único"]:
        for piso, etiqueta in [("floor", "sin Cuba ni Bolivia (13)"), ("floor_todos", "todos (15)")]:
            for f in brechas(*est[nombre], piso):
                if piso == "floor_todos" and f["contraste"] == CONTRASTES[0][0]:
                    continue
                br.append(dict(piso=etiqueta, tasa=nombre, **f))
    br = pd.DataFrame(br)
    br["positiva"] = np.where(br.estadistico == "razon_medias", br.lo > 1, br.lo > 0)
    br.to_csv(os.path.join(OUT, "pooling_parcial_brechas.csv"), index=False)
    open(os.path.join(OUT, "tabla_brechas.tex"), "w", encoding="utf-8").write(latex_brechas(br))

    # 4. qué cambia frente a la corrección principal
    orden_ok = {}
    for nombre, (pt, _) in est.items():
        orden_ok[nombre] = (min(pt[p] for p in PAISES_NIVEL["core"]) > max(pt[p] for p in PAISES_NIVEL["secondary"]) >
                            min(pt[p] for p in PAISES_NIVEL["secondary"]) > max(pt[p] for p in PAISES_NIVEL["floor_todos"]))
    cambios = {}
    for col, nombre in [("eb", "encogida MV"), ("mm", "encogida momentos")]:
        b0 = br[br.tasa == "niveles"].set_index(["piso", "contraste", "estadistico"])
        b1 = br[br.tasa == nombre].set_index(["piso", "contraste", "estadistico"])
        cambios[nombre] = {
            "nivel_regla": list(res[res[f"{col}_nivel_regla"] != res.corr_nivel_regla].country),
            "espana": [(r.country, "deja de superar" if r.corr_supera_espana else "pasa a superar")
                       for r in res.itertuples() if getattr(r, f"{col}_supera_espana") != r.corr_supera_espana],
            "brecha_signo": [i for i in b0.index if np.sign(b0.loc[i, "dif"]) != np.sign(b1.loc[i, "dif"])],
            "brecha_cero": [i for i in b0.index if b0.loc[i, "positiva"] != b1.loc[i, "positiva"]],
            "rho": res.corr_tasa.corr(res[f"{col}_tasa"], method="spearman")}

    L = ["## Tarea 8. Agrupación parcial de las tasas de confirmación del SF unánime\n",
         "Beta-binomial con Bayes empírico sobre los tres niveles. Hiperparámetros: " +
         "; ".join(f"{m}: mu = {mu:.3f}, M = a + b = {M:.2f} (a = {mu * M:.2f}, b = {(1 - mu) * M:.2f})"
                   for m, (mu, M) in fits.items()) + ".\n",
         "| celda | k/n | cruda (Wilson) | encogida MV [IC bootstrap] | peso propio MV | encogida momentos [IC] | común |",
         "|---|---|---|---|---|---|---|"]
    for r in tas.itertuples():
        L.append(f"| {r.celda} | {r.k}/{r.n} | {fmt_ic(r.cruda, r.wilson_lo, r.wilson_hi, 3)} | "
                 f"{fmt_ic(r.encogida_MV, r.encogida_MV_lo, r.encogida_MV_hi, 3)} | {r.peso_propio_MV:.2f} | "
                 f"{fmt_ic(r.encogida_momentos, r.encogida_momentos_lo, r.encogida_momentos_hi, 3)} | {r.comun:.3f} |")
    for m in fits:
        q = np.percentile(Ms[m], [2.5, 50, 97.5])
        L.append(f"\nM en las réplicas ({m}): mediana {q[1]:.1f}, percentiles 2.5 y 97.5 {q[0]:.1f} y {q[2]:.0f}; "
                 f"{100 * (Ms[m] >= 0.999 * M_MAX).mean():.1f} % de las réplicas en el límite superior (tasa común) y "
                 f"{100 * (Ms[m] <= 1.001 * M_MIN).mean():.1f} % en el inferior (sin agrupar).")
    L.append(f"\nIdentificación de M (MV): intervalo de verosimilitud perfilada [{M_lo:.1f}, " +
             ("sin límite superior" if M_hi >= 0.999 * M_MAX else f"{M_hi:.0f}") +
             f"]; razón de verosimilitudes de la tasa común frente a la beta-binomial {lr:.2f}, p = {p_lr:.3f}.")
    L += ["", "Tasas corregidas por país (‰, IC 95 %). *regla*: nivel con los umbrales antiguos (límite inferior ≥ 4 y ≥ 1 ‰).\n",
          "| país | nivel | tasa por nivel (principal) | encogida MV | encogida momentos | PPV único | encogida MV − España | regla principal / MV |",
          "|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        dif = "—" if r.pais == "spain" else fmt_ic(r.eb_dif_espana, r.eb_dif_espana_lo, r.eb_dif_espana_hi)
        L.append(f"| {r.country} | {r.nivel_paper} | {fmt_ic(r.corr_tasa, r.corr_lo, r.corr_hi)} | "
                 f"{fmt_ic(r.eb_tasa, r.eb_lo, r.eb_hi)} | {fmt_ic(r.mm_tasa, r.mm_lo, r.mm_hi)} | "
                 f"{fmt_ic(r.pool_tasa, r.pool_lo, r.pool_hi)} | {dif} | {r.corr_nivel_regla} / {r.eb_nivel_regla} |")
    for piso in br.piso.unique():
        L += ["", f"Brechas entre niveles (‰; piso {piso}):\n",
              "| contraste | estadístico | tasa por nivel (principal) | encogida MV | encogida momentos | PPV único |",
              "|---|---|---|---|---|---|"]
        x = br[br.piso == piso].set_index(["contraste", "estadistico", "tasa"])
        for c, e in x.index.droplevel(2).unique():
            L.append(f"| {c} | {NOMBRE_EST[e]} | " + " | ".join(
                fmt_ic(x.loc[(c, e, t)].dif, x.loc[(c, e, t)].lo, x.loc[(c, e, t)].hi)
                for t in ["niveles", "encogida MV", "encogida momentos", "PPV único"]) + " |")
    L += ["", "Qué cambia frente a la corrección principal (tasa por nivel):\n"]
    for nombre, c in cambios.items():
        L += [f"- **{nombre}**. Orden núcleo > secundario > piso en la estimación puntual: "
              f"{'se mantiene' if orden_ok[nombre] else 'NO se mantiene'} (ρ de Spearman con la principal {c['rho']:.3f}). "
              f"Nivel con la regla de umbrales: " + (", ".join(c["nivel_regla"]) or "ningún país cambia") + ". "
              "Diferencia con España: " + (", ".join(f"{p} {q}" for p, q in c["espana"]) or "ningún país cambia") + ". "
              "Brechas que cambian de signo: " + (", ".join(" / ".join(i) for i in c["brecha_signo"]) or "ninguna") + ". "
              "Brechas cuyo intervalo cambia respecto de cero: " +
              (", ".join(" / ".join(i) for i in c["brecha_cero"]) or "ninguna") + "."]
    L.append("")
    open(os.path.join(OUT, "pooling_parcial.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
