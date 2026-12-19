import os

import numpy as np
import pandas as pd

from comun import CONTRASTE_RESTO, CONTRASTES, OUT, PAISES_NIVEL, DosFases, brechas, fmt_ic

TASAS = ["sin corregir", "corregida", "PPV único"]
NOMBRE_EST = {"min_max": "mínimo − máximo (publicado)", "medias": "diferencia de medias",
              "medianas": "diferencia de medianas", "razon_medias": "razón de medias"}


def main():
    d = DosFases()
    pt = {"sin corregir": d.puntual(d.r0, False), "corregida": d.puntual(d.r0), "PPV único": d.puntual(d.r_pool)}
    bs = {"sin corregir": d.replicas(d.rb, False), "corregida": d.replicas(d.rb), "PPV único": d.replicas(d.rb_pool)}
    filas = []
    for piso, etiqueta in [("floor", "sin Cuba ni Bolivia (13)"), ("floor_todos", "todos (15)")]:
        for tasa in TASAS:
            for f in brechas(pt[tasa], bs[tasa], piso):
                if piso == "floor_todos" and f["contraste"] == CONTRASTES[0][0]:
                    continue
                filas.append(dict(piso=etiqueta, tasa=tasa, **f))
    for tasa in TASAS:
        filas += [dict(piso="resto (los 18 países fuera del núcleo)", tasa=tasa, **f)
                  for f in brechas(pt[tasa], bs[tasa], contrastes=CONTRASTE_RESTO)]
    res = pd.DataFrame(filas)
    res.to_csv(os.path.join(OUT, "brecha_niveles.csv"), index=False)


    sep = pd.read_csv(os.path.join(OUT, "separacion_niveles.csv"))
    mm = res[(res.estadistico == "min_max") & res.piso.str.startswith("sin")].reset_index(drop=True)
    orden = [(c, t) for c, _, _ in CONTRASTES for t in TASAS]
    mm = mm.set_index(["contraste", "tasa"]).loc[orden]
    igual = np.allclose(mm[["dif", "lo", "hi"]].to_numpy(), sep[["dif", "lo", "hi"]].to_numpy(), atol=1e-9)
    assert igual, "min_max no reproduce separacion_niveles.csv"


    quien = []
    for nombre, arriba, abajo in CONTRASTES:
        A, Z = PAISES_NIVEL[arriba], PAISES_NIVEL[abajo]
        p_min = min(A, key=lambda p: pt["corregida"][p])
        p_max = max(Z, key=lambda p: pt["corregida"][p])
        i_min = np.argmin([bs["corregida"][p] for p in A], 0)
        i_max = np.argmax([bs["corregida"][p] for p in Z], 0)
        mismos = ((i_min == A.index(p_min)) & (i_max == Z.index(p_max))).mean()
        quien.append((nombre, p_min, p_max, mismos, len(set(i_max.tolist()))))

    L = ["## Tarea 6. Brecha entre niveles\n",
         "Tasas en ‰, IC percentil del bootstrap en dos fases (2.000 réplicas, las mismas de `tasas_corregidas.csv`). "
         "*p > 0* es la proporción de réplicas con brecha positiva (razón > 1 en la razón de medias). "
         "`min_max` reproduce `separacion_niveles.csv`: " + ("sí" if igual else "no") + ".\n"]
    for piso in res.piso.unique():
        L += [f"Nivel de abajo, {piso}:\n", "| contraste | estadístico | sin corregir | corregida | PPV único | p > 0 (corr. / PPV único) |",
              "|---|---|---|---|---|---|"]
        x = res[res.piso == piso].set_index(["contraste", "estadistico", "tasa"])
        for c, e in x.index.droplevel(2).unique():
            r = [x.loc[(c, e, t)] for t in TASAS]
            L.append(f"| {c} | {NOMBRE_EST[e]} | " + " | ".join(fmt_ic(q.dif, q.lo, q.hi) for q in r) +
                     f" | {r[1].p_pos:.3f} / {r[2].p_pos:.3f} |")
        L.append("")
    L.append("Países que dan el mínimo y el máximo con la tasa corregida (piso de 13):\n")
    for nombre, p_min, p_max, mismos, n_max in quien:
        L.append(f"- {nombre}: mínimo de arriba = {p_min}, máximo de abajo = {p_max}; son los mismos dos países en el "
                 f"{100 * mismos:.0f} % de las réplicas ({n_max} países distintos dan el máximo de abajo).")
    L.append("")
    open(os.path.join(OUT, "brecha_niveles.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
