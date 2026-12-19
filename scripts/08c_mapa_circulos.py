import argparse
import importlib
import os
import sys

import geopandas as gpd
import matplotlib as mpl
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle, Polygon as Parche, Rectangle
from shapely.geometry import box

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = importlib.import_module("08_figuras")
B = importlib.import_module("08b_atlas")

BASE = F.BASE
GEO = os.path.join(BASE, "data", "geo")
MILLA_KM = 1.609344
NIVELES = (20_000, 10_000, 5_000)
ESTILO = {"A": "-", "B": (0, (3.2, 1.6)), "C": (0, (0.9, 1.3))}
TIERRA_ESTUDIO = "#e7e5df"
TIERRA_FUERA = "#f4f3ef"
SIN_TASA = "#9c9a94"
ANILLO = 1.6


RAMPA = ["#c6dbef", "#9ecae1", "#6baed6", "#4292c6", "#2171b5", "#08519c", "#08306b"]
ETIQUETAS = ["<1"] + [f"{a}–{b}" for a, b in zip(F.CLASES[:-1], F.CLASES[1:])] + [f"≥{F.CLASES[-1]}"]
TITULO_ESCALA = "SF per 1,000 tweets with $\\it{ser}$"
FS, FS_MIN = 6.5, 6.0
HALO = [pe.withStroke(linewidth=1.4, foreground="white")]


PAISES_NUCLEO = {"COLOMBIA": (-72.6, 2.6), "VENEZUELA": (-64.4, 6.0), "PANAMA": (-79.9, 6.7), "ECUADOR": (-82.55, -2.05),
                 "PERU": (-75.6, -4.6), "BRAZIL": (-63.6, -1.6), "COSTA\nRICA": (-83.4, 7.2)}
ROTULOS_CIUDAD = {"Riohacha": (-73.1, 12.95, "right"), "Maracaibo": (-72.3, 12.95, "left"),
                  "Cucuta": (-72.7, 8.9, "center"), "San Cristobal": (-71.9, 7.0, "left"),
                  "Pasto": (-76.6, 1.0, "left"), "Quito": (-77.8, -0.45, "left"),
                  "David": (-82.2, 9.85, "left"), "San Jose": (-83.5, 11.0, "left")}


def escala_mapas():
    e = F.Escala("A", F.vmax_comun())
    e.cmap = ListedColormap(RAMPA)
    return e


def ciudades(fuente):
    c = pd.read_csv(os.path.join(F.TAB, "tasas_ciudad.csv"))
    c = c[c.fuente == fuente].copy()
    if fuente == "hisp":
        g = pd.read_csv(os.path.join(GEO, "ciudad_adm1.csv"))
        c = c.merge(g[g.fuente == "hisp"][["country", "city", "lat", "lon"]], on=["country", "city"], how="left")
        c["radio_km"] = 15 * MILLA_KM
    else:
        g = pd.read_csv(os.path.join(GEO, "col_coordenadas.csv"))
        c = c.merge(g[["city", "lat", "lon", "radio_millas"]], on="city", how="left")
        c["radio_km"] = c.radio_millas * MILLA_KM
    c["tasa"] = 1000 * c.SF_A / c.tweets_A.where(c.tweets_A > 0)
    c["nivel"] = np.select([c.tweets_A >= NIVELES[0], c.tweets_A >= NIVELES[1], c.tweets_A >= NIVELES[2]], ["A", "B", "C"], "")
    c["incierta"] = c["amb_lejos_%"].fillna(0) > 20
    return c.dropna(subset=["lat", "lon"]).sort_values("radio_km", ascending=False)


def circulo(lon, lat, r_km, n=72):
    dlat = r_km / 111.32
    dlon = dlat / np.cos(np.radians(lat))
    t = np.linspace(0, 2 * np.pi, n)
    return np.column_stack([lon + dlon * np.cos(t), lat + dlat * np.sin(t)])


def color(escala, fila):
    return escala.color(fila.tasa) if fila.nivel else (1, 1, 1, 0)


def dibujar_circulos(ax, c, escala, lw=0.6):
    for r in c.itertuples():
        xy = circulo(r.lon, r.lat, r.radio_km)
        if r.nivel:
            ax.add_patch(Parche(xy, closed=True, facecolor=color(escala, r), edgecolor=F.TINTA, lw=lw,
                                linestyle=ESTILO[r.nivel], joinstyle="round", zorder=6))
            if r.incierta:
                ax.add_patch(Parche(circulo(r.lon, r.lat, r.radio_km * ANILLO), closed=True, facecolor="none",
                                    edgecolor=F.ROJO, lw=lw * 0.85, zorder=6))
        else:
            ax.add_patch(Parche(xy, closed=True, facecolor="none", edgecolor=SIN_TASA, lw=lw * 0.6, zorder=5))


def simbolos(ax, c, escala, x, y, ms=2.4):
    for r, xi, yi in zip(c.itertuples(), x, y):
        if r.nivel:
            ax.plot(xi, yi, "o", ms=ms, mfc=color(escala, r), mec=F.TINTA, mew=0.3, zorder=6)
        else:
            ax.plot(xi, yi, "o", ms=ms * 0.75, mfc="none", mec=SIN_TASA, mew=0.35, zorder=5)


def recortar(g, caja):
    g = g[g.intersects(caja)].copy()
    g["geometry"] = g.geometry.clip_by_rect(*caja.bounds)
    return g[~g.geometry.is_empty]


def fondo(ax, paises, adm1, estudio, caja, lw_adm1=0.2):
    p = recortar(paises, caja)
    p.plot(ax=ax, color=TIERRA_FUERA, edgecolor="white", lw=0.3)
    p[p.ADMIN.isin(estudio)].plot(ax=ax, color=TIERRA_ESTUDIO, edgecolor="none")
    recortar(adm1, caja).boundary.plot(ax=ax, color="white", lw=lw_adm1)
    p.boundary.plot(ax=ax, color=F.FRONTERA, lw=0.4)


def proporcion(ext):
    lon0, lon1, lat0, lat1 = ext
    return (lat1 - lat0) / ((lon1 - lon0) * np.cos(np.radians((lat0 + lat1) / 2)))


def ejes(fig, x, y, w, h):
    W, H = fig.get_size_inches()
    return fig.add_axes([x / W, y / H, w / W, h / H])


def panel(ax, ext, c, paises, adm1, estudio, escala, lw=0.6, titulo=None, lw_adm1=0.2):
    lon0, lon1, lat0, lat1 = ext
    caja = box(lon0 - 0.5, lat0 - 0.5, lon1 + 0.5, lat1 + 0.5)
    fondo(ax, paises, adm1, estudio, caja, lw_adm1=lw_adm1)
    dentro = c[(c.lon > lon0 - 1) & (c.lon < lon1 + 1) & (c.lat > lat0 - 1) & (c.lat < lat1 + 1)]
    dibujar_circulos(ax, dentro, escala, lw=lw)
    ax.set_xlim(lon0, lon1)
    ax.set_ylim(lat0, lat1)
    ax.set_aspect("auto")
    ax.set_facecolor("white")
    B.marco(ax)
    if titulo:
        ax.set_title(titulo, fontsize=FS, color=F.TINTA, pad=2.5, loc="left", y=1.0)


def rotular_nucleo(ax, c):
    for txt, (x, y) in PAISES_NUCLEO.items():
        ax.text(x, y, txt, fontsize=FS_MIN, color=F.TINTA2, ha="center", va="center", linespacing=0.95, zorder=8)
    pos = c.set_index(["country", "city"])[["lon", "lat"]]
    for a, b in B.PARES:
        (lo1, la1), (lo2, la2) = pos.loc[(B.PAIS_CIUDAD[a], a)], pos.loc[(B.PAIS_CIUDAD[b], b)]
        ax.plot([lo1, lo2], [la1, la2], color=F.TINTA, lw=0.7, ls=(0, (2, 1.2)), zorder=5.5)
        for ciu in (a, b):
            lo, la = pos.loc[(B.PAIS_CIUDAD[ciu], ciu)]
            x, y, ha = ROTULOS_CIUDAD[ciu]
            ax.annotate(B.NOMBRE_CIUDAD.get(ciu, ciu), (lo, la), xytext=(x, y), fontsize=FS_MIN, ha=ha, va="center",
                        color=F.TINTA, zorder=9, path_effects=HALO,
                        arrowprops=dict(arrowstyle="-", color=F.TINTA, lw=0.4, shrinkA=1.0, shrinkB=2.6))


def _clave(lg, r):
    relleno = RAMPA[1]

    def muestra(ls, anillo=False):
        def f(x, y):
            lg.add_patch(Circle((x, y), r, facecolor=relleno, edgecolor=F.TINTA, lw=0.7, linestyle=ls))
            if anillo:
                lg.add_patch(Circle((x, y), r * ANILLO, facecolor="none", edgecolor=F.ROJO, lw=0.6))
        return f

    def hueco(x, y):
        lg.add_patch(Circle((x, y), r, facecolor="none", edgecolor=SIN_TASA, lw=0.5))

    return [("A", muestra("-")), ("B", muestra(ESTILO["B"])), ("C", muestra(ESTILO["C"])),
            ("> 20% shared", muestra("-", anillo=True)), ("< 5,000 tweets", hueco)]


def _lienzo(fig, x, y, w, h):
    lg = ejes(fig, x, y, w, h)
    lg.set_xlim(0, w)
    lg.set_ylim(-h, 0)
    lg.set_axis_off()
    return lg


def _ancho_texto(fig, t):
    return t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi


ALTO_LEYENDA_H = 0.52


def leyenda_h(fig, x, y_sup, ancho):
    lg = _lienzo(fig, x, y_sup - ALTO_LEYENDA_H, ancho, ALTO_LEYENDA_H)
    lg.text(0, 0, TITULO_ESCALA, fontsize=FS, va="top")
    hueco_b, alto = 0.05, 0.085
    w = (ancho - hueco_b) / len(ETIQUETAS)
    y = -0.135
    for i, (col, e) in enumerate(zip(["white"] + RAMPA, ETIQUETAS)):
        x0 = i * w + (hueco_b if i else 0)
        lg.add_patch(Rectangle((x0, y - alto), w, alto, facecolor=col, edgecolor=F.TINTA2 if i == 0 else "none", lw=0.4))
        lg.text(x0 + w / 2, y - alto - 0.022, e, fontsize=FS_MIN, ha="center", va="top")
    r, yk = 0.045, -0.445
    items = _clave(lg, r)
    textos, anchos = [], []
    for e, _ in items:
        t = lg.text(0, yk, e, fontsize=FS_MIN, va="center")
        textos.append(t)
        anchos.append(_ancho_texto(fig, t))
    margen = [r * (ANILLO if "shared" in e else 1) for e, _ in items]
    fijo = sum(2 * m + 0.035 + a for m, a in zip(margen, anchos))
    sep = (ancho - fijo) / (len(items) - 1)
    x0 = 0.0
    for (e, dib), t, a, m in zip(items, textos, anchos, margen):
        dib(x0 + m, yk)
        t.set_x(x0 + 2 * m + 0.035)
        x0 += 2 * m + 0.035 + a + sep


def leyenda_v(fig, x, y_sup, ancho=1.2):
    paso, pk = 0.105, 0.125
    alto = 0.25 + len(ETIQUETAS) * paso + 0.06 + 5 * pk
    lg = _lienzo(fig, x, y_sup - alto, ancho, alto)
    lg.text(0.03, -0.02, TITULO_ESCALA.replace(" tweets", "\ntweets"), fontsize=FS, va="top", linespacing=1.05)
    y = -0.25
    for col, e in zip((["white"] + RAMPA)[::-1], ETIQUETAS[::-1]):
        lg.add_patch(Rectangle((0.03, y - paso), 0.17, paso, facecolor=col,
                               edgecolor=F.TINTA2 if col == "white" else "none", lw=0.4))
        lg.text(0.26, y - paso / 2, e, fontsize=FS_MIN, va="center")
        y -= paso
    y -= 0.06 + pk / 2
    for e, dib in _clave(lg, 0.04):
        dib(0.115, y)
        lg.text(0.26, y, e, fontsize=FS_MIN, va="center")
        y -= pk
    return alto


def nucleo(ancho=F.ANCHO_COL, nombre="fig_nucleo_ciudades"):
    t, w, paises, estudio = B.datos()
    adm1 = w[["admin", "name", "geometry"]]
    escala = escala_mapas()
    c = ciudades("hisp")
    m = 0.015
    wm = ancho - 2 * m
    hm = wm * proporcion(B.EXT["e"])
    alto = hm + ALTO_LEYENDA_H + 0.07 + 2 * m
    fig = plt.figure(figsize=(ancho, alto))
    ax = ejes(fig, m, alto - m - hm, wm, hm)
    panel(ax, B.EXT["e"], c, paises, adm1, estudio, escala, lw=0.6 if ancho < 4 else 0.8)
    rotular_nucleo(ax, c)
    wl = min(wm, 3.6)
    leyenda_h(fig, m + (wm - wl) / 2, alto - m - hm - 0.07, wl)
    F.guardar(fig, nombre, ajustar=False)


def colombia():
    t, w, paises, estudio = B.datos()
    adm1 = w[["admin", "name", "geometry"]]
    escala = escala_mapas()
    c = ciudades("col")
    ext = (-79.6, -66.6, -4.4, 12.8)
    ancho, m = F.ANCHO_COL, 0.015
    wm = ancho - 2 * m
    hm = wm * proporcion(ext)
    alto = hm + ALTO_LEYENDA_H + 0.07 + 2 * m
    fig = plt.figure(figsize=(ancho, alto))
    ax = ejes(fig, m, alto - m - hm, wm, hm)
    panel(ax, ext, c, paises, adm1, estudio, escala, lw=0.6, lw_adm1=0.35)
    leyenda_h(fig, m, alto - m - hm - 0.07, wm)
    F.guardar(fig, "fig_colombia_ciudades", ajustar=False)


def atlas(con_nucleo=True, nombre="fig_atlas_ciudades"):
    t, w, paises, estudio = B.datos()
    adm1 = w[["admin", "name", "geometry"]]
    escala = escala_mapas()
    c = ciudades("hisp")
    W = F.ANCHO_PAG

    lon_min, lon_max, lat_min, lat_max = -126, 6, -56.5, 50.5
    x0, y0, x1, y1 = gpd.GeoSeries([B.rect_lonlat(lon_min, lon_max, lat_min, lat_max)], crs=4326).to_crs(B.ROBIN).total_bounds
    xl, yl = (x0, x1), (y0, y1)
    wa = 3.80
    ha = wa * (yl[1] - yl[0]) / (xl[1] - xl[0])
    tit = 0.16
    x_col, w_col = 4.02, W - 4.02 - 0.01
    hb, hd = w_col * proporcion(B.EXT["b"]), w_col * proporcion(B.EXT["d"])
    wc = 1.35
    hc = wc * proporcion(B.EXT["c"])
    alto_sup = max(ha, hb + hc + hd + 2 * tit + 0.16) + tit
    we = 4.41
    he = we * proporcion(B.EXT["e"])
    H = alto_sup + (he + tit + 0.12 if con_nucleo else 0) + 0.01
    fig = plt.figure(figsize=(W, H))
    y_sup = H - tit
    ax_a = ejes(fig, 0.0, y_sup - ha, wa, ha)
    sep = (alto_sup - tit - hb - hc - hd - 2 * tit) / 2
    ax_b = ejes(fig, x_col, y_sup - hb, w_col, hb)
    y_c = y_sup - hb - sep - tit
    ax_c = ejes(fig, x_col, y_c - hc, wc, hc)
    y_d = y_c - hc - sep - tit
    ax_d = ejes(fig, x_col, y_d - hd, w_col, hd)


    clip = box(lon_min - 25, lat_min - 5, lon_max + 25, lat_max + 5)
    pr = recortar(paises, clip).to_crs(B.ROBIN)
    pr.plot(ax=ax_a, color=TIERRA_FUERA, edgecolor="white", lw=0.2)
    pr[pr.ADMIN.isin(estudio)].plot(ax=ax_a, color=TIERRA_ESTUDIO, edgecolor="none")
    pr[pr.ADMIN.isin(estudio)].boundary.plot(ax=ax_a, color=F.FRONTERA, lw=0.3)
    pts = gpd.GeoSeries(gpd.points_from_xy(c.lon, c.lat), crs=4326).to_crs(B.ROBIN)
    simbolos(ax_a, c, escala, pts.x.values, pts.y.values)
    ax_a.set_axis_off()
    ax_a.set_title("(a)", fontsize=FS, color=F.TINTA, pad=2.5, loc="left", y=1.0)
    cajas = {}
    marcas = {"b": ("b", "so", (-2.5e5, 2e5), "right"), "c": ("c", "so", (-2.5e5, 1e5), "right"),
              "d": ("d", "no", (-2.5e5, 2e5), "right"), "e": ("e" if con_nucleo else "core", "ne", (2.5e5, -2.5e5), "left")}
    for k in "bcde":
        lon0, lon1, lat0, lat1 = B.EXT[k]
        gpd.GeoSeries([B.rect_lonlat(lon0, lon1, lat0, lat1)], crs=4326).to_crs(B.ROBIN).boundary.plot(
            ax=ax_a, color=B.LINEA, lw=0.7, zorder=10)
        cajas[k] = {n: B.proyectar_punto(lo, la) for n, (lo, la) in
                    {"so": (lon0, lat0), "se": (lon1, lat0), "no": (lon0, lat1), "ne": (lon1, lat1)}.items()}
        txt, esquina, (dx, dy), al = marcas[k]
        p = cajas[k][esquina]
        ax_a.text(p.x + dx, p.y + dy, txt, fontsize=FS, fontweight="bold", color=B.LINEA, ha=al, va="center", zorder=11)
    ax_a.set_xlim(*xl)
    ax_a.set_ylim(*yl)
    ax_a.set_aspect("auto")


    panel(ax_b, B.EXT["b"], c, paises, adm1, estudio, escala, lw=0.75, titulo="(b) Spain")
    panel(ax_c, B.EXT["c"], c, paises, adm1, estudio, escala, lw=0.75, titulo="(c) Canary Islands")
    panel(ax_d, B.EXT["d"], c, paises, adm1, estudio, escala, lw=0.6, titulo="(d) Greater Antilles")
    pt = lambda k, n: (cajas[k][n].x, cajas[k][n].y)
    conexiones = [("b", ax_b, (("no", (0, 1)), ("so", (0, 0)))), ("c", ax_c, (("ne", (0, 1)), ("se", (0, 0)))),
                  ("d", ax_d, (("ne", (0, 1)), ("se", (0, 0))))]
    if con_nucleo:
        ax_e = ejes(fig, 0.01, 0.01, we, he)
        panel(ax_e, B.EXT["e"], c, paises, adm1, estudio, escala, lw=0.7, titulo="(e) Core area")
        rotular_nucleo(ax_e, c)
        conexiones.append(("e", ax_e, (("so", (0, 1)), ("se", (1, 1)))))
        leyenda_v(fig, we + 0.35, 0.01 + he)
    else:
        leyenda_v(fig, 0.04, y_sup - ha + 1.80)
    for k, ax, pares in conexiones:
        for esquina, xy in pares:
            B.conectar(fig, ax_a, pt(k, esquina), ax, xy)
    F.guardar(fig, nombre, ajustar=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variantes", action="store_true",
                    help="genera también el atlas sin el panel del núcleo y el núcleo a ancho de página")
    a = ap.parse_args()
    atlas()
    colombia()
    nucleo()
    if a.variantes:
        atlas(con_nucleo=False, nombre="fig_atlas_ciudades_sin_nucleo")
        nucleo(ancho=F.ANCHO_PAG, nombre="fig_nucleo_ciudades_ancho")
    print("mapas por ciudades en", F.FIG)
