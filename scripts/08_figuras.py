"""E7. Figuras del paper (PDF + PNG en results/figures/).

  fig_tasas_pais     tasa de SF por 1.000 tuits con ser por país: clasificador hisp (tope de 10
                     tuits por hablante, IC bootstrap de hablantes) frente a la estimación por
                     diseño (solo anotación). Eje lineal, banda gris = suelo de ruido.
  fig_mapa_adm1      coropleta por provincia / estado / departamento (tweet_hisp): las Américas,
                     España peninsular y Baleares, Canarias y el Caribe en recuadros propios.
  fig_mapa_colombia  departamentos de Colombia con tweet_col_new (234 ciudades).
  fig_adm1_pais      variación interna: una marca por unidad de primer nivel, por país.
  fig_control_pais / fig_control_colombia
                     control interno de v2: SF, SH y EC relativas a su media, por país (hisp) y por
                     departamento (col); unidades con >= 10.000 tuits con ser.
  fig_f1_pais        F1 SF por país en test + test_geo: v2 colombiano, LOCO y hisp completo.

Escala de los mapas (3-nov-2026). Por debajo de SUELO (1 ‰, el máximo de la tasa del modelo en
los países sin SF documentado) la unidad va sin color: las tasas mínimas son sobre todo ruido del
clasificador y no deben verse. Rampa secuencial azul desde casi blanco. Rayado = menos de 20.000
tuits con ser (poco fiable). Gris = sin datos. Tres variantes, para elegir:
  A  clases de 2 ‰ (1-2, 2-4, ..., >= 12)
  B  lineal continua del suelo al máximo
  C  lineal continua del suelo a 12 ‰ (>= 12 con el tono máximo)
ESCALA fija la variante de fig_mapa_adm1 / fig_mapa_colombia; --variantes genera las tres en
results/figures/variantes/ con la hoja comparacion_mapas.png.

Uso:  python scripts/08_figuras.py [--variantes]
"""
import argparse
import os
import textwrap

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap, LinearSegmentedColormap, Normalize
from matplotlib.patches import Patch
from sklearn.metrics import f1_score

from geo import cargar_adm1

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(BASE, "results", "tables")
TR = os.path.join(BASE, "results", "eval", "train_hisp")
FIG = os.path.join(BASE, "results", "figures")
VAR = os.path.join(FIG, "variantes")

ESCALA = "A"                 # variante elegida para las figuras finales (A, B o C)
SUELO = 1.0                  # ‰: por debajo, sin color
MIN_USOS = 5_000             # tuits con ser tras el tope: mínimo para entrar; niveles A/B/C en la columna evidencia
TOPE_C = 12.0
CLASES = [1, 2, 4, 6, 8, 10, 12]

AZUL, NARANJA, GRIS = "#2a78d6", "#eb6834", "#8a8984"
TINTA, TINTA2, REJILLA = "#0b0b0b", "#52514e", "#e4e3df"
SIN_DATOS, BORDE_SUELO, FRONTERA = "#e6e5e1", "#c9c8c4", "#6f6e6a"
BLUES = ["#deebf7", "#c6dbef", "#9ecae1", "#6baed6", "#3182bd", "#08519c", "#08306b"]   # ColorBrewer Blues
ETIQ = "SF per 1,000 tweets with ser"

NOMBRES = {  # archivo → nombre en inglés (paper)
    "argentina": "Argentina", "bolivia": "Bolivia", "chile": "Chile", "colombia": "Colombia",
    "costa_rica": "Costa Rica", "cuba": "Cuba", "ecuador": "Ecuador", "el_salvador": "El Salvador",
    "guatemala": "Guatemala", "honduras": "Honduras", "mexico": "Mexico", "nicaragua": "Nicaragua",
    "panama": "Panama", "paraguay": "Paraguay", "peru": "Peru", "puerto_rico": "Puerto Rico",
    "republica_dominicana": "Dominican Rep.", "spain": "Spain", "usa": "USA", "uruguay": "Uruguay",
    "venezuela": "Venezuela",
}
GOLD2FILE = {"Republica Dominicana": "republica_dominicana", "USA": "usa"}
FONDO = {"Brazil", "Guyana", "Suriname", "Belize", "Haiti", "Jamaica", "Canada", "Portugal", "France", "Morocco",
         "Andorra", "Bahamas", "French Guiana", "Trinidad and Tobago", "Algeria", "Western Sahara"}

mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": TINTA2,
                     "axes.labelcolor": TINTA, "xtick.color": TINTA2, "ytick.color": TINTA2,
                     "text.color": TINTA, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                     "legend.frameon": False, "savefig.dpi": 300, "hatch.linewidth": 0.4})


ANCHO_COL, ANCHO_PAG = 7.7 / 2.54, 16 / 2.54     # pulgadas: una columna y ancho de página de la plantilla ACL


def guardar(fig, nombre, carpeta=FIG, ajustar=True):
    """ajustar=False guarda la figura con su tamaño exacto (figuras dibujadas al ancho final, sin recorte automático)."""
    os.makedirs(carpeta, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(carpeta, f"{nombre}.{ext}"), bbox_inches="tight" if ajustar else None, facecolor="white")
    plt.close(fig)


def tasas_adm1(fuente):
    t = pd.read_csv(os.path.join(TAB, "tasas_adm1.csv"))
    t = t[t.fuente == fuente].copy()
    if "fiable" not in t:
        t["fiable"] = t.tweets_A >= MIN_USOS
    return t


# ---------------------------------------------------------------- escala de los mapas
class Escala:
    """Color de cada tasa según la variante; None = por debajo del suelo (sin color)."""

    def __init__(self, variante, vmax):
        self.v = variante
        if variante == "A":
            self.titulo = "A. Classes of 2 ‰"
            self.cmap = ListedColormap(BLUES)
            self.norm = BoundaryNorm(CLASES + [max(vmax, CLASES[-1]) + 1], len(BLUES))
        else:
            tope = vmax if variante == "B" else TOPE_C
            self.titulo = "B. Linear, 0 to maximum" if variante == "B" else f"C. Linear, capped at {TOPE_C:g} ‰"
            self.cmap = LinearSegmentedColormap.from_list("azul", ["#f4f8fc"] + BLUES[1:])
            self.norm = Normalize(vmin=SUELO, vmax=tope, clip=True)

    def color(self, v):
        if v != v:
            return mpl.colors.to_rgba(SIN_DATOS)
        if v < SUELO:
            return mpl.colors.to_rgba("white")
        return tuple(self.cmap(self.norm(v)))

    def leyenda(self, cax, conteos=None, etiqueta="units"):
        if self.v == "A":
            n = len(BLUES)
            for i, c in enumerate(BLUES):
                cax.add_patch(plt.Rectangle((i, 0), 1, 1, color=c))
            cax.add_patch(plt.Rectangle((-1.15, 0), 1, 1, facecolor="white", edgecolor=BORDE_SUELO, lw=0.6))
            cax.set_xlim(-1.2, n)
            cax.set_ylim(0, 1)
            etiquetas = ["<1"] + [f"{a}–{b}" for a, b in zip(CLASES[:-1], CLASES[1:])] + [f"≥{CLASES[-1]}"]
            for i, e in enumerate(etiquetas):
                x = -0.65 if i == 0 else i - 0.5
                cax.text(x, -0.35, e, ha="center", va="top", fontsize=5.6, color=TINTA2)
                if conteos is not None:
                    cax.text(x, 1.2, f"{conteos[i]}", ha="center", va="bottom", fontsize=5.2, color=TINTA2)
            cax.set_axis_off()
            if conteos is not None:
                cax.text(n, 1.2, " " + etiqueta, ha="left", va="bottom", fontsize=5.2, color=TINTA2)
        else:
            cb = plt.colorbar(mpl.cm.ScalarMappable(norm=self.norm, cmap=self.cmap), cax=cax, orientation="horizontal",
                              extend="max" if self.v == "C" else "neither")
            ticks = [SUELO] + [t for t in (4, 8, 12, 16, 20) if t <= self.norm.vmax]
            cb.set_ticks(ticks, labels=[f"{t:g}" for t in ticks])
            cb.ax.tick_params(labelsize=5.6, length=2)
            cb.outline.set_visible(False)

    def conteos(self, valores):
        v = np.asarray(valores, float)
        v = v[~np.isnan(v)]
        bordes = [-np.inf] + CLASES + [np.inf]
        return [int(((v >= a) & (v < b)).sum()) for a, b in zip(bordes[:-1], bordes[1:])]


HATCH_B, HATCH_C, HATCH_AMB, ROJO = "//", "////", "xx", "#b3261e"


def pintar(ax, geo, escala, borde="white", lw=0.15):
    """Color = tasa en las unidades con >= 5.000 tuits tras el tope; rayado claro = nivel B (10.000-19.999), rayado denso =
    nivel C (5.000-9.999); cruzado rojo = más del 20 % de tuits de ubicación incierta; gris = sin datos o < 5.000."""
    ev = geo.evidencia.fillna("").astype(str)
    con = ev != ""
    colores = [escala.color(v) if c else mpl.colors.to_rgba(SIN_DATOS) for v, c in zip(geo.tasa_A, con)]
    bordes = [mpl.colors.to_rgba(BORDE_SUELO if (c and v == v and v < SUELO) else borde) for v, c in zip(geo.tasa_A, con)]
    geo.plot(ax=ax, color=colores, edgecolor=bordes, lw=lw)
    vis = con & (geo.tasa_A >= SUELO)          # bajo el suelo la unidad ya va en blanco: el rayado solo distraería
    for niv, h in (("B", HATCH_B), ("C", HATCH_C)):
        sel = geo[vis & (ev == niv)]
        if len(sel):
            sel.plot(ax=ax, facecolor="none", edgecolor=GRIS, hatch=h, lw=0)
    amb = geo[vis & (geo["amb_lejos_%"].fillna(0) > 20)]
    if len(amb):
        amb.plot(ax=ax, facecolor="none", edgecolor=ROJO, hatch=HATCH_AMB, lw=0)


def leyenda_evidencia():
    return [Patch(facecolor="white", edgecolor=BORDE_SUELO, lw=0.6, label=f"< {SUELO:g} ‰: below classifier floor"),
            Patch(facecolor=SIN_DATOS, label="no data or < 5,000 tweets"),
            Patch(facecolor="white", edgecolor=GRIS, hatch=HATCH_B, lw=0.4, label="10,000–19,999 tweets with ser"),
            Patch(facecolor="white", edgecolor=GRIS, hatch=HATCH_C, lw=0.4, label="5,000–9,999 tweets"),
            Patch(facecolor="white", edgecolor=ROJO, hatch=HATCH_AMB, lw=0.4, label="> 20 % uncertain location")]


def base_mapa(fuente):
    t = tasas_adm1(fuente)
    A = cargar_adm1()
    if fuente == "hisp":
        t["admin"] = t.country.replace({"USA": "United States of America", "Republica Dominicana": "Dominican Republic"})
        A = A[A.admin.isin(set(t.admin) | FONDO)]
        w = A.merge(t[["admin", "adm1", "tasa_A", "fiable", "evidencia", "amb_lejos_%"]], left_on=["admin", "name"], right_on=["admin", "adm1"],
                    how="left")
    else:
        t["name"] = t.adm1.replace({"Bogotá D.C.": "Bogota"})
        A = A[A.admin.isin(["Colombia", "Venezuela", "Ecuador", "Peru", "Brazil", "Panama"])]
        w = A.merge(t[["name", "tasa_A", "fiable", "evidencia", "amb_lejos_%"]], on="name", how="left")
        w.loc[w.admin != "Colombia", ["tasa_A", "fiable", "evidencia", "amb_lejos_%"]] = np.nan
    return t, w


def recuadro(fig, rect, w, paises, escala, xlim, ylim, titulo):
    ax = fig.add_axes(rect)
    pintar(ax, w, escala)
    paises.boundary.plot(ax=ax, color=FRONTERA, lw=0.35)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color("#b5b4b0")
        s.set_linewidth(0.5)
    ax.set_title(titulo, fontsize=6.5, color=TINTA2, pad=2, loc="left")
    return ax


def mapa_hisp(escala, carpeta, nombre, con_titulo):
    t, w = base_mapa("hisp")
    paises = w.dissolve(by="admin")
    fig = plt.figure(figsize=(6.3, 4.9))
    ax = fig.add_axes([0.0, 0.0, 0.60, 1.0])
    pintar(ax, w, escala)
    paises.boundary.plot(ax=ax, color=FRONTERA, lw=0.35)
    ax.set_xlim(-125, -33)
    ax.set_ylim(-56, 50)
    ax.set_axis_off()
    rotulos = {"Panama": ((-80.3, 8.4), (-104, 9.0)), "Colombia": ((-75.5, 4.5), (-104, 3.5)),
               "Ecuador": ((-78.8, -1.5), (-104, -2.0)), "Venezuela": ((-66.5, 8.5), (-60, 15.0))}
    for txt, (pto, pos) in rotulos.items():
        ax.annotate(txt, pto, xytext=pos, fontsize=6, color=TINTA,
                    arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.4))
    # columna derecha: España, Canarias, Caribe
    recuadro(fig, [0.62, 0.60, 0.37, 0.36], w, paises, escala, (-9.6, 4.6), (35.7, 44.0),
             "Spain (mainland and Balearic Is.)")
    recuadro(fig, [0.62, 0.45, 0.20, 0.11], w, paises, escala, (-18.3, -13.3), (27.5, 29.5), "Canary Is.")
    recuadro(fig, [0.62, 0.22, 0.37, 0.17], w, paises, escala, (-85.2, -64.8), (17.4, 23.4),
             "Caribbean (Cuba, Dominican Rep., Puerto Rico)")
    cax = fig.add_axes([0.66, 0.085, 0.30, 0.025])
    escala.leyenda(cax, escala.conteos(t.tasa_A) if escala.v == "A" else None)
    fig.text(0.62, 0.135, ETIQ.replace("ser", "$\\it{ser}$"), fontsize=6.5, color=TINTA)
    fig.legend(handles=leyenda_evidencia(), loc="upper left", bbox_to_anchor=(0.62, 0.06), fontsize=5.4, ncol=3,
               handlelength=1.2, columnspacing=0.8, handletextpad=0.4)
    if con_titulo:
        fig.suptitle(escala.titulo, x=0.01, y=1.03, ha="left", fontsize=10, fontweight="bold")
    guardar(fig, nombre, carpeta)


def mapa_nucleo(escala, carpeta, nombre):
    """Mapa del núcleo (istmo y norte andino) para el cuerpo del artículo; el completo va a apéndice."""
    t, w = base_mapa("hisp")
    paises = w.dissolve(by="admin")
    fig = plt.figure(figsize=(3.15, 4.05))
    ax = fig.add_axes([0.0, 0.26, 1.0, 0.74])
    pintar(ax, w, escala, lw=0.2)
    paises.boundary.plot(ax=ax, color=FRONTERA, lw=0.45)
    ax.set_xlim(-84.5, -59.5)
    ax.set_ylim(-5.5, 13.5)
    ax.set_axis_off()
    for txt, (x, y) in {"COLOMBIA": (-73.0, 2.6), "VENEZUELA": (-65.5, 7.0), "PANAMA": (-80.5, 9.6), "ECUADOR": (-78.3, -1.8),
                        "PERU": (-75.5, -4.5), "BRAZIL": (-63.5, -3.5), "COSTA RICA": (-84.2, 10.9)}.items():
        ax.text(x, y, txt, fontsize=4.8, color=TINTA2, ha="center")
    for adm1, pais in (("Chocó", "Colombia"), ("La Guajira", "Colombia"), ("Lara", "Venezuela"), ("Zulia", "Venezuela"),
                       ("Nariño", "Colombia"), ("Guayas", "Ecuador"), ("Chiriquí", "Panama")):
        r = t[(t.adm1 == adm1) & (t.country == pais)]
        geo = w[(w.name == adm1) & (w.admin == pais)].geometry
        if len(r) and len(geo) and bool(r.fiable.iloc[0]):      # solo se rotulan las unidades fiables, como en el artículo de Colombia
            pt = geo.iloc[0].representative_point()
            ax.text(pt.x, pt.y, f"{r.tasa_A.iloc[0]:.0f}", fontsize=4.5, color="white" if r.tasa_A.iloc[0] >= 8 else TINTA,
                    ha="center", va="center")
    loc = fig.add_axes([0.70, 0.74, 0.28, 0.24])
    paises.plot(ax=loc, color=SIN_DATOS, edgecolor="white", lw=0.2)
    loc.add_patch(plt.Rectangle((-84.5, -5.5), 25, 19, fill=False, edgecolor=TINTA, lw=0.6))
    loc.set_xlim(-120, -34)
    loc.set_ylim(-56, 50)
    loc.set_axis_off()
    cax = fig.add_axes([0.16, 0.17, 0.76, 0.022])
    escala.leyenda(cax, escala.conteos(t.tasa_A) if escala.v == "A" else None)
    fig.text(0.06, 0.215, ETIQ.replace("ser", r"$\it{ser}$") + " (classes over all 233 units)", fontsize=6.2, color=TINTA)
    fig.legend(handles=leyenda_evidencia(), loc="upper left", bbox_to_anchor=(0.02, 0.105), fontsize=4.6, ncol=3,
               handlelength=1.1, columnspacing=0.6, handletextpad=0.3)
    guardar(fig, nombre, carpeta)


def mapa_col(escala, carpeta, nombre, con_titulo):
    t, w = base_mapa("col")
    fig = plt.figure(figsize=(3.15, 4.95))
    ax = fig.add_axes([0.0, 0.25, 1.0, 0.75])
    pintar(ax, w, escala, lw=0.3)
    ax.set_xlim(-79.5, -66.5)
    ax.set_ylim(-4.5, 12.8)
    ax.set_axis_off()
    rotulos = {"Chocó": (-79.3, 3.2), "Cesar": (-71.2, 11.6), "Atlántico": (-78.8, 11.6),
               "Bogotá D.C.": (-71.0, 4.4), "Nariño": (-79.3, -0.6), "Guaviare": (-71.0, 0.6)}
    for adm1, (tx, ty) in rotulos.items():
        r = t[t.adm1 == adm1].iloc[0]
        g = w[w.name == r["name"]].geometry.iloc[0].representative_point()
        ax.annotate(f"{adm1} {r.tasa_A:.1f}", (g.x, g.y), xytext=(tx, ty), fontsize=5.5, color=TINTA,
                    arrowprops=dict(arrowstyle="-", color=TINTA2, lw=0.4))
    cax = fig.add_axes([0.16, 0.165, 0.76, 0.022])
    escala.leyenda(cax, escala.conteos(t.tasa_A) if escala.v == "A" else None)
    fig.text(0.06, 0.21, ETIQ.replace("ser", "$\\it{ser}$"), fontsize=6.5, color=TINTA)
    fig.legend(handles=leyenda_evidencia(), loc="upper left", bbox_to_anchor=(0.02, 0.10), fontsize=4.6, ncol=3,
               handlelength=1.1, columnspacing=0.6, handletextpad=0.3)
    if con_titulo:
        ax.set_title(escala.titulo, loc="left", fontsize=9, fontweight="bold")
    guardar(fig, nombre, carpeta)


def vmax_comun():
    t = pd.read_csv(os.path.join(TAB, "tasas_adm1.csv"))
    return float(np.ceil(t.tasa_A.max()))


def fig_mapas(variantes=False):
    vmax = vmax_comun()
    mapa_hisp(Escala(ESCALA, vmax), FIG, "fig_mapa_adm1", False)
    mapa_col(Escala(ESCALA, vmax), FIG, "fig_mapa_colombia", False)
    mapa_nucleo(Escala(ESCALA, vmax), FIG, "fig_mapa_nucleo")
    if not variantes:
        return
    for v in "ABC":
        mapa_hisp(Escala(v, vmax), VAR, f"fig_mapa_adm1_{v}", True)
        mapa_col(Escala(v, vmax), VAR, f"fig_mapa_colombia_{v}", True)
    # hoja de comparación: una fila por variante, mapa panhispánico y de Colombia lado a lado
    fig, axs = plt.subplots(3, 2, figsize=(11, 13.5), gridspec_kw={"width_ratios": [2.1, 1]})
    for i, v in enumerate("ABC"):
        for j, n in enumerate(("fig_mapa_adm1", "fig_mapa_colombia")):
            axs[i, j].imshow(plt.imread(os.path.join(VAR, f"{n}_{v}.png")))
            axs[i, j].set_axis_off()
    fig.tight_layout(h_pad=2.5)
    fig.savefig(os.path.join(VAR, "comparacion_mapas.png"), dpi=150, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- diagramas
def banda_suelo(ax):
    ax.axvspan(0, SUELO, color="#f0efeb", zorder=0, lw=0)


def fig_tasas():
    t = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
    t = t[(t.fuente == "hisp") & (t.pais != "cuba")].copy()        # Cuba: 1 SF, sin IC útil
    t["nombre"] = t.pais.map(NOMBRES)
    t = t.sort_values("tasa_A")
    y = np.arange(len(t))
    fig, ax = plt.subplots(figsize=(3.15, 4.2))
    ax.grid(axis="x", color=REJILLA, lw=0.5)
    ax.set_axisbelow(True)
    banda_suelo(ax)
    d = t.dropna(subset=["tasa_diseno"])
    yd = y[t.tasa_diseno.notna().values] - 0.18
    ax.hlines(yd, d.diseno_lo, d.diseno_hi, color=NARANJA, lw=1.2)
    ax.plot(d.tasa_diseno, yd, "o", ms=3.6, color=NARANJA, mec="white", mew=0.6, label="Annotation (design-based)")
    ax.hlines(y + 0.18, t.boot_lo, t.boot_hi, color=AZUL, lw=1.2)
    ax.plot(t.tasa_A, y + 0.18, "o", ms=3.6, color=AZUL, mec="white", mew=0.6, label="Classifier (hisp)")
    ax.text(SUELO / 2, len(t) - 0.4, "classifier\nfloor", ha="center", va="bottom", fontsize=5.5, color=TINTA2)
    ax.set_yticks(y, t.nombre)
    ax.set_xlim(0, 9)
    ax.set_xlabel(ETIQ.replace("ser", "$\\it{ser}$"))
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.04), ncol=2, handletextpad=0.3, fontsize=6.5)
    guardar(fig, "fig_tasas_pais")


def fig_adm1():
    """Variación interna: una marca por unidad de primer nivel; hueca si no es fiable."""
    t = tasas_adm1("hisp")
    t = t[(t.pais != "cuba") & (t.pais != "puerto_rico")]
    tp = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
    tp = tp[(tp.fuente == "hisp") & tp.pais.isin(t.pais)].sort_values("tasa_A")
    fig, ax = plt.subplots(figsize=(3.15, 4.2))
    ax.grid(axis="x", color=REJILLA, lw=0.5)
    ax.set_axisbelow(True)
    banda_suelo(ax)
    for i, p in enumerate(tp.pais):
        g = t[t.pais == p]
        ax.hlines(i, g.tasa_A.min(), g.tasa_A.max(), color=REJILLA, lw=2)
        f, nf = g[g.fiable], g[~g.fiable]
        ax.plot(f.tasa_A, np.full(len(f), i), "o", ms=3, color=AZUL, alpha=0.8, mec="white", mew=0.4)
        ax.plot(nf.tasa_A, np.full(len(nf), i), "o", ms=3, mfc="white", mec=AZUL, mew=0.6)
        ax.plot(tp.tasa_A.iloc[i], i, "|", ms=8, mew=1.4, color=TINTA)
        top = f.loc[f.tasa_A.idxmax()] if len(f) else None
        if top is not None and len(g) > 1 and top.tasa_A > 3:
            ax.text(top.tasa_A + 0.4, i, top.adm1, va="center", fontsize=5.5, color=TINTA2)
    ax.set_yticks(range(len(tp)), [NOMBRES[p] for p in tp.pais])
    ax.set_xlim(0, 22)
    ax.set_xlabel(ETIQ.replace("ser", "$\\it{ser}$"))
    ax.tick_params(axis="y", length=0)
    ax.plot([], [], "o", ms=3, color=AZUL, label="Province / state / dept.")
    ax.plot([], [], "o", ms=3, mfc="white", mec=AZUL, label="< 10,000 tweets")
    ax.plot([], [], "|", ms=8, mew=1.4, color=TINTA, label="Country")
    ax.legend(loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=3, fontsize=6, handletextpad=0.3, columnspacing=0.8)
    guardar(fig, "fig_adm1_pais")


AQUA = "#1baf7a"


def control(d, etiqueta, nombre, alto):
    """Control interno de v2: SF, SH y EC de cada unidad relativas a la media de cada construcción.

    Si las diferencias de SF vinieran de un sesgo del clasificador o del estilo de los tuits
    de cada región, SH y EC (mismo modelo, mismos textos) variarían en proporción parecida.
    """
    d = d.sort_values("tasa_A").reset_index(drop=True)
    y = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(3.15, alto))
    ax.grid(axis="x", color=REJILLA, lw=0.5)
    ax.set_axisbelow(True)
    ax.axvline(1, color=GRIS, lw=0.7, zorder=1)
    for c, color, lab, dy in (("tasa_A", AZUL, "SF", 0.22), ("tasa_SH_A", NARANJA, "SH", 0.0),
                              ("tasa_EC_A", AQUA, "EC", -0.22)):
        v = d[c]
        ax.plot(v / v.mean(), y + dy, "o", ms=3.4, color=color, mec="white", mew=0.5, zorder=3,
                label=f"{lab} (CV = {v.std() / v.mean():.2f}; max/min = {v.max() / v.min():.1f})")
    ax.set_yticks(y, d[etiqueta])
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Rate per 1,000 tweets with $\\it{ser}$, relative to the mean of each construction")
    ax.legend(loc="lower center", bbox_to_anchor=(0.4, 1.0), fontsize=6.5, handletextpad=0.2)
    guardar(fig, nombre)


def fig_control():
    tp = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
    tp = tp[(tp.fuente == "hisp") & (tp.tweets_A >= MIN_USOS)].assign(nombre=lambda d: d.pais.map(NOMBRES))
    control(tp, "nombre", "fig_control_pais", 4.2)
    ta = pd.read_csv(os.path.join(TAB, "tasas_adm1.csv"))
    col = ta[(ta.fuente == "col") & ta.fiable]
    control(col, "adm1", "fig_control_colombia", 4.4)
    h = ta[ta.fiable]
    filas = []
    for (f, p), g in h.groupby(["fuente", "pais"]):
        if len(g) < 3:
            continue
        cv = lambda c: g[c].std() / g[c].mean()
        filas.append({"fuente": f, "pais": NOMBRES[p], "unidades": len(g), "CV_SF": cv("tasa_A"),
                      "CV_SH": cv("tasa_SH_A"), "CV_EC": cv("tasa_EC_A"),
                      "maxmin_SF": g.tasa_A.max() / max(g.tasa_A.min(), 1e-9),
                      "maxmin_SH": g.tasa_SH_A.max() / g.tasa_SH_A.min(), "maxmin_EC": g.tasa_EC_A.max() / g.tasa_EC_A.min()})
    t = pd.DataFrame(filas).sort_values("CV_SF", ascending=False)
    t.to_csv(os.path.join(TAB, "control_interno_adm1.csv"), index=False)
    with open(os.path.join(TAB, "control_interno_adm1.md"), "w", encoding="utf-8") as fh:
        fh.write("# Control interno dentro de cada país (unidades con al menos 20.000 tuits con ser)\n\n"
                 + t.round(2).to_markdown(index=False) + "\n")


def fig_f1():
    full = pd.read_parquet(os.path.join(TR, "pred_robertuito_seed42.parquet"))
    v2 = pd.read_parquet(os.path.join(TR, "pred_v2.parquet")).set_index("id")
    filas = []
    for pais, a in full[full.split.isin(["test", "test_geo"])].groupby("pais"):
        f = os.path.join(TR, f"pred_loco_{pais.replace(' ', '_')}_robertuito_seed42.parquet")
        lo = pd.read_parquet(f).set_index("id").loc[a.id]
        b = v2.loc[a.id]
        f1 = lambda p: f1_score(a.label.values == "SF", p == "SF", zero_division=0)
        filas.append({"pais": pais, "n_SF": int((a.label == "SF").sum()), "hisp": f1(a.pred.values),
                      "loco": f1(lo.pred.values), "v2": f1(b.pred.values)})
    t = pd.DataFrame(filas)
    t = t[t.n_SF >= 10].sort_values("hisp")                     # Bolivia (4) y Cuba (1) fuera
    t["nombre"] = [NOMBRES[GOLD2FILE.get(p, p.lower().replace(" ", "_"))] for p in t.pais]
    y = np.arange(len(t))
    fig, ax = plt.subplots(figsize=(3.15, 4.0))
    ax.grid(axis="x", color=REJILLA, lw=0.5)
    ax.set_axisbelow(True)
    ax.hlines(y, t[["v2", "loco", "hisp"]].min(1), t[["v2", "loco", "hisp"]].max(1), color=REJILLA, lw=2)
    ax.plot(t.v2, y, "o", ms=4, mfc="white", mec=GRIS, mew=1, label="v2 (Colombia only)")
    ax.plot(t.loco, y, "D", ms=3.4, color=NARANJA, mec="white", mew=0.5, label="hisp without the country (LOCO)")
    ax.plot(t.hisp, y, "o", ms=4, color=AZUL, mec="white", mew=0.5, label="hisp (all countries)")
    ax.set_yticks(y, [f"{n} ({k})" for n, k in zip(t.nombre, t.n_SF)])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0.25, 1.0)
    ax.set_xlabel("F1 for SF on the country's held-out data")
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.12), ncol=1, fontsize=7, handletextpad=0.3)
    guardar(fig, "fig_f1_pais")
    t.to_csv(os.path.join(TAB, "f1_sf_pais_v2_loco_hisp.csv"), index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variantes", action="store_true", help="genera las tres escalas y la hoja de comparación")
    ap.add_argument("--solo-mapas", action="store_true")
    a = ap.parse_args()
    fig_mapas(a.variantes)
    if not a.solo_mapas:
        fig_tasas()
        fig_adm1()
        fig_control()
        fig_f1()
    print("figuras en", FIG)
