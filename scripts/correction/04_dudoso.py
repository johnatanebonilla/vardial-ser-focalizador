"""Opción a, tarea 4. Sensibilidad DUDOSO: tasas y métricas principales si los empates cuentan como SF o como no SF.

Sin final.csv no se sabe cuáles son los 188 DUDOSO. Se usan las candidatas de 00_datos.py: filas fuera del oro que no
se explican por fusión, retuit con cita, plantilla o texto duplicado y en las que Gemma y Mistral dicen SF (270 filas;
las tres DUDOSO de la auditoría están entre ellas). Es una cota: incluye unas 80 filas que serán SIN_SER o erratas y
deja fuera los DUDOSO con un solo voto SF de los modelos abiertos.

Tasas: el estimador de 01 (misma reconstrucción) con las candidatas (a) fuera, como en el paper, (b) como SF,
(c) como no SF y, en la versión corregida, (d) como tuits de la celda D (tasa humana de D) las de E0-S3
(las dos de S4 y SH, como no SF, porque D no se auditó fuera de E0-S3).
Métricas: P, R y F1 ponderadas en test_geo para v2 y el modelo publicado (full, semilla 42), añadiendo las
candidatas de la mitad de validación (uso = validacion, la que forma test_geo) con la predicción del corpus
(data/labeled/{v2,hisp}; ver lustre_pred_corpus.py).

Uso: python 04_dudoso.py      Salidas: out/dudoso_tasas.csv, out/dudoso_metricas.csv, out/dudoso.md
"""
import os

import numpy as np
import pandas as pd

from comun import OUT, ORDEN_PAIS, PRIV, cargar_ids, estimar, poblacion, tabla_conteos, tasas_auditoria, tipos


def prf(y, p, w):
    tp = (w * (y & p)).sum(); P = tp / (w * p).sum(); R = tp / (w * y).sum()
    return P, R, 2 * P * R / (P + R)


def main():
    t = cargar_ids()
    pob = poblacion()
    kn = tasas_auditoria(t)
    r0 = {c: k / n for c, (k, n) in kn.items()}
    cand = t.dudoso_cand.astype(bool)
    noser = t.excl_resto.astype(bool) & ~cand                       # variante C, la elegida en 01
    filas = []
    versiones = {"fuera (paper)": dict(), "como SF": dict(extra_sf=cand), "como no SF": dict(extra_no=cand)}
    for nombre, kw in versiones.items():
        cnt = tabla_conteos(t, tipos(t, noser, **kw))
        u = estimar(cnt, pob, r0, False)
        c = estimar(cnt, pob, r0, True)
        for p in ORDEN_PAIS:
            filas.append({"pais": p, "version": nombre, "sin_corregir": u[p][0], "corregida": c[p][0]})
    ty = tipos(t, noser)
    ud = t.estrato.isin(["E0", "S1", "S2", "S3"])
    ty[cand & ud] = "D_no"                                           # (d) candidatas de E0-S3 como celda D
    ty[cand & ~ud] = "fuera_no"                                      #     las otras dos (S4, SH), como no SF
    cd = estimar(tabla_conteos(t, ty), pob, r0, True)
    for p in ORDEN_PAIS:
        filas.append({"pais": p, "version": "como celda D", "sin_corregir": np.nan, "corregida": cd[p][0]})
    tas = pd.DataFrame(filas)
    tas.to_csv(os.path.join(OUT, "dudoso_tasas.csv"), index=False)
    orden = ["fuera (paper)", "como SF", "como no SF", "como celda D"]
    ancho = pd.concat({"sin corregir": tas.pivot(index="pais", columns="version", values="sin_corregir")[orden[:3]],
                       "corregida": tas.pivot(index="pais", columns="version", values="corregida")[orden]}, axis=1).reindex(ORDEN_PAIS)
    ancho.columns = [f"{a}, {b}" for a, b in ancho.columns]
    alto = t[cand & t.estrato.isin(["S4", "C0", "SH", "EC"])]

    # métricas
    pc = pd.read_csv(os.path.join(PRIV, "a_lustre", "pred_corpus_muestra.csv")).set_index("id")
    p42 = pd.read_parquet(os.path.join(PRIV, "a_lustre", "preds", "pred_robertuito_seed42.parquet")).set_index("id")
    pv2 = pd.read_parquet(os.path.join(PRIV, "a_lustre", "preds", "pred_v2.parquet")).set_index("id")
    g = t[(t.split == "test_geo")]
    c = t[cand & (t.uso == "validacion")]
    met = []
    for nombre, add in [("fuera (paper)", None), ("como SF", True), ("como no SF", False)]:
        for modelo, pg, pcol in [("v2", pv2, "pred_v2_corpus"), ("full (seed 42)", p42, "pred_hisp")]:
            y = (g.label == "SF").to_numpy(); p = (pg.pred.reindex(g.index) == "SF").to_numpy(); w = (1 / g.pi).to_numpy()
            if add is not None:
                y = np.concatenate([y, np.full(len(c), add)])
                p = np.concatenate([p, (pc[pcol].reindex(c.index) == "SF").to_numpy()])
                w = np.concatenate([w, (1 / c.pi).to_numpy()])
            P, R, F = prf(y, p, w)
            met.append({"version": nombre, "modelo": modelo, "n": len(y), "P": P, "R": R, "F1": F})
    met = pd.DataFrame(met)
    met.to_csv(os.path.join(OUT, "dudoso_metricas.csv"), index=False)

    L = ["## Tarea 4. Sensibilidad DUDOSO\n",
         f"Candidatas: {int(cand.sum())} filas (188 DUDOSO reales). En la mitad de test_geo: {len(c)}. "
         f"Por estrato: " + ", ".join(f"{e} {n}" for e, n in t[cand].estrato.value_counts().items()) + ".\n",
         "Tasas por diseño (‰):\n", ancho.round(2).to_markdown(), "",
         "Candidatas en estratos de peso alto (una sola fila mueve la tasa del país): " +
         "; ".join(f"{r.pais} {r.estrato} (1/pi = {1 / r.pi:,.0f})" for r in alto.itertuples()) + ".\n",
         "Métricas ponderadas en test_geo (predicciones de las candidatas tomadas del corpus clasificado):\n",
         met.round(3).to_markdown(index=False), ""]
    open(os.path.join(OUT, "dudoso.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
