"""E8. Mapa del apéndice (atlas): SF por unidad de primer nivel en los 21 países, con ampliaciones.

Una figura de página completa (results/figures/fig_atlas.pdf/.png):
  (a) vista general, proyección Robinson (lon_0 = -55), de EE. UU. a la Patagonia y la Península;
      recuadros b-e sobre la vista general, unidos a sus ampliaciones con líneas;
  (b) España peninsular y Baleares; (c) Canarias; (d) Antillas Mayores;
  (e) núcleo (Panamá, Colombia, Venezuela, Ecuador) con las ciudades de los transectos fronterizos
      del cuerpo del artículo.
Misma escala que 08_figuras.py (clases de 2 ‰, blanco por debajo de 1 ‰, rayado por nivel de evidencia,
cruzado rojo si > 20 % de tuits de ubicación incierta). Se distinguen dos grises: unidad de los 21 países
sin datos suficientes (< 5.000 tuits con ser tras el tope o sin ciudad en el corpus) y territorio fuera
del área de estudio.

Uso:  python scripts/08b_atlas.py
"""
import os
import sys

import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import ConnectionPatch, Patch, Rectangle
from shapely.geometry import LineString, Polygon, box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib

F = importlib.import_module("08_figuras")
from geo import SHP_PAISES, cargar_adm1

BASE = F.BASE
GEO = os.path.join(BASE, "data", "geo")
ROBIN = "+proj=robin +lon_0=-55 +datum=WGS84 +units=m +no_defs"

FUERA = "#f1f0ec"          # fuera del área de estudio
INSUF = "#cbc9c3"          # área de estudio, sin datos suficientes
MAR = "white"
LINEA = "#3d3c39"          # recuadros y conectores
CONECTOR = "#8a8984"

EXT = {  # lon_min, lon_max, lat_min, lat_max
    "b": (-9.6, 4.6, 35.7, 44.0),
    "c": (-18.4, -13.2, 27.55, 29.5),
    "d": (-85.2, -64.4, 17.4, 23.5),
    "e": (-84.6, -59.4, -5.4, 13.4),
}
TITULOS = {
    "b": "(b) Spain: mainland and Balearic Is.",
    "c": "(c) Canary Is.",
    "d": "(d) Greater Antilles",
    "e": "(e) Core area: Panama, Colombia, Venezuela, Ecuador",
}
# transectos fronterizos del cuerpo del artículo (tabla de transectos): pares de ciudades
PAIS_CIUDAD = {"Riohacha": "Colombia", "Maracaibo": "Venezuela", "Cucuta": "Colombia", "San Cristobal": "Venezuela",
               "Pasto": "Colombia", "Quito": "Ecuador", "David": "Panama", "San Jose": "Costa Rica"}
PARES = [("Riohacha", "Maracaibo"), ("Cucuta", "San Cristobal"), ("Pasto", "Quito"), ("David", "San Jose")]
NOMBRE_CIUDAD = {"Cucuta": "Cúcuta", "San Cristobal": "San Cristóbal", "San Jose": "San José"}


def datos():
    t = F.tasas_adm1("hisp")
    t["admin"] = t.country.replace({"USA": "United States of America", "Republica Dominicana": "Dominican Republic"})
    A = cargar_adm1()
    estudio = set(t.admin)
    w = A.merge(t[["admin", "adm1", "tasa_A", "fiable", "evidencia", "amb_lejos_%"]], left_on=["admin", "name"],
                right_on=["admin", "adm1"], how="left")
    w["estudio"] = w.admin.isin(estudio)
    w = w[w.estudio].copy()
    paises = gpd.read_file(SHP_PAISES)
    return t, w, paises, estudio


def pintar(ax, w, escala, lw=0.15):
    """Como F.pintar, pero con gris de «sin datos suficientes» solo dentro del área de estudio."""
    ev = w.evidencia.fillna("").astype(str)
    con = ev != ""
    colores = [escala.color(v) if c else mpl.colors.to_rgba(INSUF) for v, c in zip(w.tasa_A, con)]
    bordes = [mpl.colors.to_rgba(F.BORDE_SUELO if (c and v == v and v < F.SUELO) else "white")
              for v, c in zip(w.tasa_A, con)]
    w.plot(ax=ax, color=colores, edgecolor=bordes, lw=lw)
    vis = con & (w.tasa_A >= F.SUELO)
    for niv, h in (("B", F.HATCH_B), ("C", F.HATCH_C)):
        sel = w[vis & (ev == niv)]
        if len(sel):
            sel.plot(ax=ax, facecolor="none", edgecolor=F.GRIS, hatch=h, lw=0)
    amb = w[vis & (w["amb_lejos_%"].fillna(0) > 20)]
    if len(amb):
        amb.plot(ax=ax, facecolor="none", edgecolor=F.ROJO, hatch=F.HATCH_AMB, lw=0)


def rect_lonlat(lon0, lon1, lat0, lat1, n=60):
    xs = np.r_[np.linspace(lon0, lon1, n), np.full(n, lon1), np.linspace(lon1, lon0, n), np.full(n, lon0)]
    ys = np.r_[np.full(n, lat0), np.linspace(lat0, lat1, n), np.full(n, lat1), np.linspace(lat1, lat0, n)]
    return Polygon(zip(xs, ys))


def proyectar_punto(lon, lat):
    return gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(ROBIN).iloc[0]


def marco(ax, color="#9c9b97"):
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color(color)
        s.set_linewidth(0.6)


def panel_lonlat(ax, w, paises, escala, clave, lw=0.15):
    lon0, lon1, lat0, lat1 = EXT[clave]
    caja = box(lon0 - 2, lat0 - 2, lon1 + 2, lat1 + 2)
    fondo = paises[paises.intersects(caja)]
    fondo.plot(ax=ax, color=FUERA, edgecolor="white", lw=0.3)
    pintar(ax, w[w.intersects(caja)], escala, lw=lw)
    fondo.boundary.plot(ax=ax, color=F.FRONTERA, lw=0.45)
    ax.set_xlim(lon0, lon1)
    ax.set_ylim(lat0, lat1)
    ax.set_aspect(1 / np.cos(np.radians((lat0 + lat1) / 2)))
    ax.set_facecolor(MAR)
    marco(ax)
    ax.set_title(TITULOS[clave], fontsize=6.6, color=F.TINTA, pad=2.5, loc="left")


def conectar(fig, ax_a, xy_a, ax_b, xy_b):
    c = ConnectionPatch(xyA=xy_a, coordsA=ax_a.transData, xyB=xy_b, coordsB=ax_b.transAxes, color=CONECTOR,
                        lw=0.45, zorder=20)
    fig.add_artist(c)


def rotular_nucleo(ax, fs_pais=5.2, fs_ciudad=5.0):
    """Países y ciudades de los transectos fronterizos sobre el panel del núcleo."""
    for txt, (x, y) in {"COLOMBIA": (-72.3, 2.2), "VENEZUELA": (-64.6, 6.4), "PANAMA": (-80.9, 9.75),
                        "ECUADOR": (-78.6, -2.6), "PERU": (-74.8, -4.6), "BRAZIL": (-63.5, -2.5),
                        "COSTA RICA": (-83.2, 11.9)}.items():
        ax.text(x, y, txt, fontsize=fs_pais, color=F.TINTA2, ha="center", va="center", fontweight="light",
                  linespacing=0.9)
    ciu = pd.read_csv(os.path.join(GEO, "ciudad_adm1.csv"))
    ciu = ciu[ciu.fuente == "hisp"].set_index(["country", "city"])
    tc = pd.read_csv(os.path.join(F.TAB, "tasas_ciudad.csv"))
    tc = tc[tc.fuente == "hisp"].copy()
    tc["tasa"] = 1000 * tc.SF_A / tc.tweets_A
    tc = tc.set_index(["country", "city"])
    desp = {"Riohacha": (0.35, 0.45, "left"), "Maracaibo": (0.35, -0.55, "left"), "Cucuta": (-0.35, 0.0, "right"),
            "San Cristobal": (0.35, -0.35, "left"), "Pasto": (0.35, 0.15, "left"), "Quito": (0.35, -0.2, "left"),
            "David": (0.0, -0.6, "center"), "San Jose": (0.3, 0.5, "left")}
    halo = [mpl.patheffects.withStroke(linewidth=1.6, foreground="white")]
    for a, b in PARES:
        (la1, lo1), (la2, lo2) = ciu.loc[(PAIS_CIUDAD[a], a), ["lat", "lon"]], ciu.loc[(PAIS_CIUDAD[b], b), ["lat", "lon"]]
        ax.plot([lo1, lo2], [la1, la2], color=F.TINTA, lw=0.6, ls=(0, (2, 1.2)), zorder=12)
        for c in (a, b):
            la, lo = ciu.loc[(PAIS_CIUDAD[c], c), ["lat", "lon"]]
            ax.plot(lo, la, "o", ms=2.6, color=F.TINTA, mec="white", mew=0.5, zorder=13)
            dx, dy, ha = desp[c]
            ax.text(lo + dx, la + dy, f"{NOMBRE_CIUDAD.get(c, c)} {tc.loc[(PAIS_CIUDAD[c], c), 'tasa']:.1f}", fontsize=fs_ciudad, ha=ha,
                      va="center", color=F.TINTA, zorder=14, path_effects=halo)



def main():
    t, w, paises, estudio = datos()
    vmax = F.vmax_comun()
    escala = F.Escala("A", vmax)

    # ---------------------------------------------------------------- figura y ejes
    W, H = 6.3, 8.3
    fig = plt.figure(figsize=(W, H))
    ax_a = fig.add_axes([0.0, 0.455, 0.60, 0.482])
    ax_b = fig.add_axes([0.635, 0.735, 0.36, 0.208])
    ax_c = fig.add_axes([0.635, 0.615, 0.215, 0.07])
    ax_d = fig.add_axes([0.635, 0.475, 0.36, 0.085])
    ax_e = fig.add_axes([0.0, 0.02, 0.70, 0.396])

    # ---------------------------------------------------------------- (a) vista general en Robinson
    lon_min, lon_max, lat_min, lat_max = -126, 6, -56.5, 50.5
    clip = box(lon_min - 5, lat_min - 5, lon_max + 5, lat_max + 5)
    pr = paises[paises.intersects(clip)].copy()
    pr["geometry"] = pr.geometry.intersection(clip)
    pr = pr.to_crs(ROBIN)
    wr = w[w.intersects(clip)].to_crs(ROBIN)
    pr.plot(ax=ax_a, color=FUERA, edgecolor="white", lw=0.2)
    pintar(ax_a, wr, escala, lw=0.08)
    pr[pr.ADMIN.isin(estudio)].boundary.plot(ax=ax_a, color=F.FRONTERA, lw=0.3)
    # retícula
    for lat in (-45, -30, -15, 0, 15, 30, 45):
        g = gpd.GeoSeries([LineString([(lo, lat) for lo in np.linspace(lon_min, lon_max, 80)])], crs=4326).to_crs(ROBIN)
        g.plot(ax=ax_a, color="#e3e2de", lw=0.35, zorder=0)
    for lon in (-120, -90, -60, -30, 0):
        g = gpd.GeoSeries([LineString([(lon, la) for la in np.linspace(lat_min, lat_max, 80)])], crs=4326).to_crs(ROBIN)
        g.plot(ax=ax_a, color="#e3e2de", lw=0.35, zorder=0)
    esquinas = gpd.GeoSeries(gpd.points_from_xy([lon_min, lon_max, lon_min, lon_max, -55, -55],
                                                [lat_min, lat_min, lat_max, lat_max, lat_min, lat_max]), crs=4326).to_crs(ROBIN)
    ax_a.set_xlim(esquinas.x.min(), esquinas.x.max())
    ax_a.set_ylim(esquinas.y.min(), esquinas.y.max())
    ax_a.set_aspect("equal")
    ax_a.set_axis_off()
    ax_a.set_title("(a) Overview (Robinson projection)", fontsize=6.6, color=F.TINTA, pad=2.5, loc="left")

    # recuadros sobre la vista general
    cajas = {}
    for k in "bcde":
        lon0, lon1, lat0, lat1 = EXT[k]
        g = gpd.GeoSeries([rect_lonlat(lon0, lon1, lat0, lat1)], crs=4326).to_crs(ROBIN)
        g.boundary.plot(ax=ax_a, color=LINEA, lw=0.7, zorder=10)
        cajas[k] = {n: proyectar_punto(lo, la) for n, (lo, la) in
                    {"so": (lon0, lat0), "se": (lon1, lat0), "no": (lon0, lat1), "ne": (lon1, lat1)}.items()}
        pos = {"b": ("ne", (3e5, 1e5), "left"), "c": ("se", (2e5, -5e5), "left"), "d": ("no", (-3e5, 2e5), "right"),
               "e": ("so", (-3e5, -2e5), "right")}[k]
        p = cajas[k][pos[0]]
        ax_a.text(p.x + pos[1][0], p.y + pos[1][1], k, fontsize=6.5, fontweight="bold", color=LINEA,
                  ha=pos[2], va="center", zorder=11)

    # ---------------------------------------------------------------- (b)-(e) ampliaciones
    panel_lonlat(ax_b, w, paises, escala, "b", lw=0.2)
    panel_lonlat(ax_c, w, paises, escala, "c", lw=0.2)
    panel_lonlat(ax_d, w, paises, escala, "d", lw=0.2)
    panel_lonlat(ax_e, w, paises, escala, "e", lw=0.25)

    # conectores: esquinas del recuadro en (a) → esquinas del panel
    pt = lambda k, n: (cajas[k][n].x, cajas[k][n].y)
    conectar(fig, ax_a, pt("b", "no"), ax_b, (0, 1))
    conectar(fig, ax_a, pt("b", "so"), ax_b, (0, 0))
    conectar(fig, ax_a, pt("c", "ne"), ax_c, (0, 1))
    conectar(fig, ax_a, pt("c", "se"), ax_c, (0, 0))
    conectar(fig, ax_a, pt("d", "ne"), ax_d, (0, 1))
    conectar(fig, ax_a, pt("d", "se"), ax_d, (0, 0))
    conectar(fig, ax_a, pt("e", "so"), ax_e, (0, 1))
    conectar(fig, ax_a, pt("e", "se"), ax_e, (1, 1))

    # ---------------------------------------------------------------- rótulos del núcleo
    rotular_nucleo(ax_e)

    # ---------------------------------------------------------------- leyenda
    lg = fig.add_axes([0.735, 0.03, 0.25, 0.39])
    lg.set_axis_off()
    lg.set_xlim(0, 1)
    lg.set_ylim(0, 1)
    con = t[t.evidencia.fillna("") != ""]
    conteos = escala.conteos(con.tasa_A)
    etiquetas = ["< 1 (below classifier floor)"] + [f"{a}–{b}" for a, b in zip(F.CLASES[:-1], F.CLASES[1:])] + [f"≥ {F.CLASES[-1]}"]
    colores = ["white"] + F.BLUES
    lg.text(0, 1.0, "SF per 1,000 tweets with $\\it{ser}$", fontsize=6.4, va="top", fontweight="bold")
    lg.text(0, 0.955, f"units with ≥ 5,000 tweets ({len(con)}); n per class", fontsize=5.2, va="top", color=F.TINTA2)
    y0, dy = 0.885, 0.048
    for i, (c, e, n) in enumerate(zip(colores[::-1], etiquetas[::-1], conteos[::-1])):
        y = y0 - i * dy
        lg.add_patch(Rectangle((0, y), 0.13, dy * 0.82, facecolor=c, edgecolor=F.BORDE_SUELO if c == "white" else c, lw=0.5))
        lg.text(0.17, y + dy * 0.41, e, fontsize=5.6, va="center")
        lg.text(0.98, y + dy * 0.41, f"{n}", fontsize=5.4, va="center", ha="right", color=F.TINTA2)
    y = y0 - len(colores) * dy - 0.03
    lg.text(0, y, "Evidence (tweets with $\\it{ser}$ after the cap)", fontsize=6.0, va="top", fontweight="bold")
    items = [(dict(facecolor="#9ecae1", edgecolor="#9ecae1"), "A: ≥ 20,000"),
             (dict(facecolor="#9ecae1", edgecolor=F.GRIS, hatch=F.HATCH_B), "B: 10,000–19,999"),
             (dict(facecolor="#9ecae1", edgecolor=F.GRIS, hatch=F.HATCH_C), "C: 5,000–9,999"),
             (dict(facecolor="#9ecae1", edgecolor=F.ROJO, hatch=F.HATCH_AMB), "> 20 % of tweets with\nuncertain location"),
             (dict(facecolor=INSUF, edgecolor=INSUF), "no data: no sampled city\nor < 5,000 tweets"),
             (dict(facecolor=FUERA, edgecolor="#d8d7d2"), "outside the 21 countries")]
    y -= 0.055
    for kw, e in items:
        lg.add_patch(Rectangle((0, y - dy * 0.82), 0.13, dy * 0.82, lw=0.4, **kw))
        lg.text(0.17, y - dy * 0.41, e, fontsize=5.6, va="center", linespacing=0.95)
        y -= dy * (1.45 if "\n" in e else 1.0)
    lg.plot([0.0, 0.13], [y - 0.025, y - 0.025], color=F.TINTA, lw=0.6, ls=(0, (2, 1.2)))
    lg.plot([0.0, 0.13], [y - 0.025, y - 0.025], "o", ms=2.4, color=F.TINTA, mec="white", mew=0.4)
    lg.text(0.17, y - 0.025, "border transect (city rate)", fontsize=5.6, va="center")

    F.guardar(fig, "fig_atlas")
    print("fig_atlas en", F.FIG)


def figura_nucleo():
    """Mapa del núcleo a una columna para el cuerpo del artículo (mismas convenciones que fig_atlas)."""
    t, w, paises, estudio = datos()
    escala = F.Escala("A", F.vmax_comun())
    fig = plt.figure(figsize=(3.15, 3.2))
    ax = fig.add_axes([0.0, 0.245, 1.0, 0.75])
    panel_lonlat(ax, w, paises, escala, "e", lw=0.2)
    ax.set_title("", loc="left")
    rotular_nucleo(ax, fs_pais=4.6, fs_ciudad=4.4)
    # mapa de situación
    loc = fig.add_axes([0.765, 0.262, 0.215, 0.235])
    lon_min, lon_max, lat_min, lat_max = -120, -30, -56, 50
    caja = box(lon_min, lat_min, lon_max, lat_max)
    paises[paises.intersects(caja)].plot(ax=loc, color=FUERA, edgecolor="white", lw=0.15)
    paises[paises.ADMIN.isin(estudio) & paises.intersects(caja)].plot(ax=loc, color=INSUF, edgecolor="white", lw=0.15)
    lon0, lon1, lat0, lat1 = EXT["e"]
    loc.add_patch(Rectangle((lon0, lat0), lon1 - lon0, lat1 - lat0, fill=False, edgecolor=LINEA, lw=0.6))
    loc.set_xlim(lon_min, lon_max)
    loc.set_ylim(lat_min, lat_max)
    loc.set_aspect("equal")
    loc.set_facecolor("white")
    marco(loc)
    # leyenda horizontal: clases de color con su número de unidades, y convenciones
    cax = fig.add_axes([0.13, 0.115, 0.80, 0.032])
    con = t[t.evidencia.fillna("") != ""]
    escala.leyenda(cax, escala.conteos(con.tasa_A))
    fig.text(0.02, 0.192, r"SF per 1,000 tweets with $\it{ser}$ (units with $\geq$ 5,000 tweets)", fontsize=5.6)
    items = [Patch(facecolor="white", edgecolor=F.GRIS, hatch=F.HATCH_B, lw=0.4, label="evidence B"),
             Patch(facecolor="white", edgecolor=F.GRIS, hatch=F.HATCH_C, lw=0.4, label="evidence C"),
             Patch(facecolor="white", edgecolor=F.ROJO, hatch=F.HATCH_AMB, lw=0.4, label="uncertain location"),
             Patch(facecolor=INSUF, label="no data"), Patch(facecolor=FUERA, edgecolor="#d8d7d2", lw=0.4, label="outside study")]
    fig.legend(handles=items, loc="upper left", bbox_to_anchor=(0.0, 0.055), ncol=5, fontsize=4.4, handlelength=1.0,
               columnspacing=0.6, handletextpad=0.3)
    F.guardar(fig, "fig_nucleo")


if __name__ == "__main__":
    import matplotlib.patheffects  # noqa: F401  (halo de los rótulos)
    main()
    figura_nucleo()
