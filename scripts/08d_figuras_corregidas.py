"""E7d. Figuras 1 y 2 del paper con las tasas corregidas por la auditoría y los nombres del texto (20-nov-2026).

  fig_tasas_pais  same as 08_figuras.fig_tasas, plus the audit-corrected design-based rate (two-phase
                  estimator, results/tables/tasas_corregidas.csv from scripts/correction/01_tasas_corregidas.py).
  fig_f1_pais     same as 08_figuras.fig_f1, with the legend using the text's names (Colombian model, full model).
                  Since 20 Nov 2026 the full model and LOCO are the mean of seeds 42, 1337 and 2024 (the Colombian
                  model is a single model), and the table behind the figure is results/tables/f1_sf_pais_semillas.csv.
The style, the colours and the country names come from 08_figuras.py.

Revisión del 20-nov-2026 (lectura en gris y a tamaño de imprenta):
  - cada serie tiene su propia forma de marca además del color: círculo lleno, cuadrado hueco y rombo lleno en
    fig_tasas_pais; círculo hueco, barra vertical y círculo lleno en fig_f1_pais;
  - las figuras se guardan al ancho exacto de una columna (7,7 cm) y ningún texto baja de 6 pt;
  - la leyenda solo lleva el nombre corto de cada serie; las explicaciones van en el pie de figura;
  - fig_tasas_pais ya no lleva la banda gris de 0 a 1 por mil (08_figuras.banda_suelo). El artículo no define ese
    umbral, y la banda cruza los niveles que sí define: las tasas corregidas del nivel secundario (0,85 a 1,06) quedan
    a ambos lados. --banda la vuelve a dibujar.

Revisión del 21-nov-2026 (los niveles a la vista en las dos figuras):
  - the countries are grouped by the level of the paper (results/tables/niveles_pais.csv: core = Colombia,
    Venezuela and Panama; secondary = Dominican Republic, Ecuador and United States; the rest), with a gap between
    groups and a short label over each one (Core, Secondary, Other). Inside a group the order is the earlier one,
    by classifier rate in fig_tasas_pais and by F1 of the full model in fig_f1_pais.
  - sizes, fonts, marker shapes and colours do not change.

Uso:  python scripts/08d_figuras_corregidas.py [--preds CARPETA_CON_pred_*.parquet] [--banda] [--solo tasas|f1]
      Con las predicciones (pred_v2, pred_robertuito_seed* y pred_loco_<país>_robertuito_seed* de las tres semillas),
      fig_f1_pais recalcula la F1 por país y escribe results/tables/f1_sf_pais_semillas.csv (21 países, sin texto).
      Sin ellas se dibuja con esa tabla (mismos valores).
Salida: results/figures/fig_tasas_pais.{pdf,png}, fig_f1_pais.{pdf,png}
"""
import argparse
import importlib.util
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("f08", os.path.join(AQUI, "08_figuras.py"))
f08 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(f08)

FS, FS_LEYENDA = 7.0, 6.5                    # a tamaño final (la figura se guarda al ancho de una columna)
TABLA_F1 = os.path.join(f08.TAB, "f1_sf_pais_semillas.csv")
SEEDS = [42, 1337, 2024]
NOMBRE_TEXTO = {"USA": "United States"}         # the figures write the country name as the text does
NIVELES = [("floor", "Other"), ("secondary", "Secondary"), ("core", "Core")]      # de abajo arriba en el eje
HUECO = 0.9                                     # espacio entre grupos, en filas; ahí va el rótulo del grupo


def por_nivel(t, orden):
    """Ordena t por nivel del artículo (results/tables/niveles_pais.csv) y, dentro del nivel, por `orden` (creciente,
    el mayor arriba). Devuelve t con la columna y (posición en el eje, con HUECO entre grupos) y la lista de
    (rótulo, y del rótulo), que queda centrado en el hueco de encima de cada grupo. t.nombre lleva los nombres de
    08_figuras.NOMBRES."""
    nivel = pd.read_csv(os.path.join(f08.TAB, "niveles_pais.csv")).set_index("country").tier
    t = t.assign(nivel=t.nombre.map(nivel))
    assert t.nivel.notna().all(), t[t.nivel.isna()].nombre.tolist()
    partes, rotulos, y0 = [], [], 0.0
    for clave, rotulo in NIVELES:
        g = t[t.nivel == clave].sort_values(orden)
        partes.append(g.assign(y=y0 + np.arange(len(g))))
        y0 += len(g) + HUECO
        rotulos.append((rotulo, y0 - (1 + HUECO) / 2))
    return pd.concat(partes), rotulos


def rotular(ax, t, rotulos):
    """Rótulo de cada nivel en el hueco de encima de su grupo, pegado al eje de los países, y límites del eje y."""
    for rotulo, yr in rotulos:
        ax.annotate(rotulo, (0, yr), xycoords=("axes fraction", "data"), xytext=(2.5, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=FS_LEYENDA, color=f08.TINTA)
    ax.set_ylim(-0.7, t.y.max() + HUECO + 0.25)


def ejes(alto):
    fig, ax = plt.subplots(figsize=(f08.ANCHO_COL, alto), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01)
    ax.grid(axis="x", color=f08.REJILLA, lw=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", labelsize=FS)
    ax.tick_params(axis="y", length=0)
    return fig, ax


def leyenda(fig, ax):
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=3, fontsize=FS_LEYENDA,
               handletextpad=0.2, columnspacing=1.0, borderaxespad=0.1)


def fig_tasas(banda=False):
    t = pd.read_csv(os.path.join(f08.TAB, "tasas_pais.csv"))
    t = t[(t.fuente == "hisp") & (t.pais != "cuba")].copy()
    c = pd.read_csv(os.path.join(f08.TAB, "tasas_corregidas.csv"))[["pais", "corr_tasa", "corr_lo", "corr_hi"]]
    t = t.merge(c, on="pais", how="left")
    t["nombre"] = t.pais.map(f08.NOMBRES)
    t, rotulos = por_nivel(t, "tasa_A")
    y = t.y.values
    fig, ax = ejes(3.6)
    if banda:
        f08.banda_suelo(ax)
    ax.hlines(y + 0.27, t.boot_lo, t.boot_hi, color=f08.AZUL, lw=1.0)
    ax.plot(t.tasa_A, y + 0.27, "o", ms=3.6, color=f08.AZUL, mec="white", mew=0.5, label="Classifier")
    m = t.tasa_diseno.notna().values
    d = t[m]
    ax.hlines(y[m], d.diseno_lo, d.diseno_hi, color=f08.NARANJA, lw=1.0)
    ax.plot(d.tasa_diseno, y[m], "s", ms=3.0, mfc="white", mec=f08.NARANJA, mew=0.9, label="Design-based")
    m2 = t.corr_tasa.notna().values
    e = t[m2]
    ax.hlines(y[m2] - 0.27, e.corr_lo, e.corr_hi, color=f08.TINTA, lw=1.0)
    ax.plot(e.corr_tasa, y[m2] - 0.27, "D", ms=3.2, color=f08.TINTA, mec="white", mew=0.5, label="Corrected")
    ax.set_yticks(y, t.nombre.replace(NOMBRE_TEXTO))
    rotular(ax, t, rotulos)
    ax.set_xlim(0, 9)
    ax.set_xlabel(f08.ETIQ.replace("ser", "$\\it{ser}$"), fontsize=FS)
    leyenda(fig, ax)
    f08.guardar(fig, "fig_tasas_pais", ajustar=False)


def f1_por_pais(preds):
    """F1 de SF por país en test + test_geo: modelo colombiano (un solo modelo) y media, mínimo y máximo de las tres
    semillas del modelo completo y de LOCO (el modelo completo entrenado sin el país). dif = LOCO − completo con la
    misma semilla. Con las predicciones se recalcula y se escribe la tabla; sin ellas se lee la tabla publicada."""
    if not os.path.exists(os.path.join(preds, "pred_robertuito_seed42.parquet")):
        return pd.read_csv(TABLA_F1)
    from sklearn.metrics import f1_score

    v2 = pd.read_parquet(os.path.join(preds, "pred_v2.parquet")).drop_duplicates("id").set_index("id")
    filas = []
    for s in SEEDS:
        full = pd.read_parquet(os.path.join(preds, f"pred_robertuito_seed{s}.parquet")).drop_duplicates("id")
        for pais, a in full[full.split.isin(["test", "test_geo"])].groupby("pais"):
            lo = pd.read_parquet(os.path.join(preds, f"pred_loco_{pais.replace(' ', '_')}_robertuito_seed{s}.parquet"))
            lo = lo.drop_duplicates("id").set_index("id").loc[a.id]
            f1 = lambda p: f1_score(a.label.values == "SF", p == "SF", zero_division=0)
            filas.append({"pais": pais, "n": len(a), "n_SF": int((a.label == "SF").sum()), "full": f1(a.pred.values),
                          "loco": f1(lo.pred.values), "v2": f1(v2.loc[a.id].pred.values)})
    d = pd.DataFrame(filas)
    d["dif"] = d.loco - d.full
    t = d.groupby("pais").agg(n=("n", "first"), n_SF=("n_SF", "first"), v2=("v2", "first"), full=("full", "mean"),
                              full_min=("full", "min"), full_max=("full", "max"), loco=("loco", "mean"),
                              loco_min=("loco", "min"), loco_max=("loco", "max"), dif=("dif", "mean"),
                              dif_min=("dif", "min"), dif_max=("dif", "max")).reset_index().sort_values("full")
    t.insert(1, "nombre", [f08.NOMBRES[f08.GOLD2FILE.get(p, p.lower().replace(" ", "_"))] for p in t.pais])
    t.to_csv(TABLA_F1, index=False, lineterminator=chr(10))
    return t


def fig_f1(preds):
    t = f1_por_pais(preds)
    t, rotulos = por_nivel(t[t.n_SF >= 10], "full")              # Bolivia (4) y Cuba (1) fuera
    y = t.y.values
    fig, ax = ejes(3.3)
    # barra gris: del menor al mayor de los tres valores de la fila (une las tres marcas)
    ax.hlines(y, t[["v2", "loco", "full"]].min(1), t[["v2", "loco", "full"]].max(1), color=f08.REJILLA, lw=2)
    ax.plot(t.v2, y, "o", ms=4, mfc="white", mec=f08.GRIS, mew=1, label="Colombian model")
    ax.plot(t.full, y, "o", ms=4, color=f08.AZUL, mec="white", mew=0.5, label="Full model")
    ax.plot(t.loco, y, "|", ms=7.5, mew=1.4, color=f08.NARANJA, label="LOCO")      # barra: se ve aunque coincida con el círculo
    ax.set_yticks(y, [f"{n} ({k})" for n, k in zip(t.nombre.replace(NOMBRE_TEXTO), t.n_SF)])
    rotular(ax, t, rotulos)
    ax.set_xlim(0.25, 1.0)
    ax.set_xlabel("F1 for SF", fontsize=FS)
    leyenda(fig, ax)
    f08.guardar(fig, "fig_f1_pais", ajustar=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preds", default=f08.TR, help="carpeta con pred_*.parquet (por defecto results/eval/train_hisp)")
    ap.add_argument("--banda", action="store_true", help="dibuja la banda gris de 0 a 1 por mil en fig_tasas_pais")
    ap.add_argument("--solo", choices=["tasas", "f1"], help="dibuja solo una de las dos figuras")
    a = ap.parse_args()
    if a.solo != "f1":
        fig_tasas(a.banda)
    if a.solo != "tasas":
        fig_f1(a.preds)
