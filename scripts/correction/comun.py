"""Funciones comunes de la opción a (rutas, Wilson, estimador por diseño y su bootstrap en dos fases).

Rutas: REPO = raíz de este repositorio; PRIV = carpeta con las copias que no se distribuyen (variable de entorno
PRIV: clave.csv, ciega.csv, a_lustre/ y a_correccion/ids.csv); OUT = results/correction/.
"""
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
PRIV = os.environ.get("PRIV", "/path/to/private")
OUT = os.path.join(REPO, "results", "correction")
os.makedirs(OUT, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8")

SEED = 20261119
NBOOT = 2000
NIVELES = ["core", "secondary", "floor"]
CELDAS = ["U_core", "U_secondary", "U_floor", "D", "N"]
ORDEN_PAIS = ["venezuela", "panama", "republica_dominicana", "ecuador", "usa", "cuba", "puerto_rico", "argentina",
              "honduras", "uruguay", "bolivia", "costa_rica", "guatemala", "el_salvador", "chile", "nicaragua",
              "mexico", "paraguay", "peru", "spain"]


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def fmt_ic(p, lo, hi, d=2):
    return f"{p:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def cargar_ids():
    t = pd.read_csv(os.path.join(PRIV, "a_correccion", "ids.csv"), index_col="id", low_memory=False)
    return t


def poblacion():
    return pd.read_csv(os.path.join(PRIV, "a_lustre", "poblacion.csv"))


def tasas_auditoria(t, pooled_U=False):
    """Tasa humana de SF por celda, con los tuits auditados que están en el oro. Devuelve {celda: (k, n)}."""
    a = t[t.grupo.notna() & (t.celda != "excluida")]
    r = {}
    for c in CELDAS:
        x = a[a.celda.str.startswith("U")] if (pooled_U and c.startswith("U")) else a[a.celda == c]
        r[c] = (int((x.human == "SF").sum()), len(x))
    return r


def tipos(t, noser_mask, extra_sf=None, extra_no=None):
    """Asigna a cada fila de la muestra de diseño un tipo. Las filas fuera de la muestra de diseño quedan en NaN.
    noser_mask: filas excluidas que cuentan como sin ser (descuento del denominador).
    extra_sf / extra_no: filas excluidas que se añaden como SF / no SF (sensibilidad DUDOSO)."""
    ty = pd.Series(np.nan, index=t.index, dtype=object)
    g = t.en_gold
    sf = t.label == "SF"
    ty[g & (t.celda == "fuera") & sf] = "fuera_sf"
    ty[g & (t.celda == "fuera") & ~sf] = "fuera_no"
    for c in ["U_core", "U_secondary", "U_floor", "N"]:
        ty[g & (t.celda == c)] = c
    ty[g & (t.celda == "D") & sf] = "D_sf"
    ty[g & (t.celda == "D") & ~sf] = "D_no"
    ty[noser_mask] = "noser"
    if extra_sf is not None:
        ty[extra_sf] = "fuera_sf"
    if extra_no is not None:
        ty[extra_no] = "fuera_no"
    return ty


TIPOS = ["fuera_sf", "fuera_no", "noser", "U_core", "U_secondary", "U_floor", "D_sf", "D_no", "N"]


def tabla_conteos(t, ty):
    d = pd.DataFrame({"pais": t.pais, "estrato": t.estrato, "ty": ty}).dropna()
    return d.pivot_table(index=["pais", "estrato"], columns="ty", aggfunc="size", fill_value=0).reindex(
        columns=TIPOS, fill_value=0)


def y_por_tipo(r, corregido):
    """Valor de SF de cada tipo. r: dict celda -> tasa humana (escalar o vector de réplicas)."""
    if corregido:
        return {"fuera_sf": 1.0, "fuera_no": 0.0, "noser": 0.0, "U_core": r["U_core"], "U_secondary": r["U_secondary"],
                "U_floor": r["U_floor"], "D_sf": r["D"], "D_no": r["D"], "N": r["N"]}
    return {"fuera_sf": 1.0, "fuera_no": 0.0, "noser": 0.0, "U_core": 1.0, "U_secondary": 1.0, "U_floor": 1.0,
            "D_sf": 1.0, "D_no": 0.0, "N": 0.0}


def estimar(cnt, pob, r, corregido, cnt_boot=None, zero_draw=None):
    """Tasa por diseño (‰) por país. cnt: conteos por (pais, estrato) × tipo.
    cnt_boot: dict (pais, estrato) -> array (B, T) de conteos remuestreados; r con vectores (B,).
    zero_draw: dict estrato -> array (B,) que sustituye la media de SF en ese estrato (Jeffreys agrupado)."""
    y = y_por_tipo(r, corregido)
    out = {}
    for pais, gp in pob.groupby("pais"):
        N = gp.set_index("estrato").N
        num, den = 0.0, 0.0
        for e, Ne in N.items():
            key = (pais, e)
            if key not in cnt.index or cnt.loc[key].sum() == 0:
                den = den + Ne
                continue
            c = cnt_boot[key] if cnt_boot is not None else cnt.loc[key].to_numpy()[None, :].astype(float)
            n = c.sum(1)
            ysum = sum(c[:, j] * np.asarray(y[tp]) for j, tp in enumerate(TIPOS))
            ybar = ysum / n
            if zero_draw is not None and e in zero_draw:
                ybar = zero_draw[e] * (1 - c[:, TIPOS.index("noser")] / n)
            q = c[:, TIPOS.index("noser")] / n
            num = num + Ne * ybar
            den = den + Ne * (1 - q)
        out[pais] = 1000 * num / den
    return out


def remuestrear(cnt, rng, B):
    """Fase 1: remuestreo de filas dentro de país × estrato (multinomial sobre tipos = remuestreo de filas)."""
    res = {}
    for key, row in cnt.iterrows():
        c = row.to_numpy().astype(float)
        n = int(c.sum())
        res[key] = rng.multinomial(n, c / n, size=B).astype(float) if n > 0 else np.zeros((B, len(c)))
    return res


def remuestrear_auditoria(kn, rng, B):
    """Fase 2: remuestreo de los tuits auditados dentro de cada celda (binomial = remuestreo de filas binarias)."""
    return {c: rng.binomial(n, k / n, size=B) / n for c, (k, n) in kn.items()}


# ---------------------------------------------------------------------------------------------------------------
# Añadido el 20 nov. 2026 para 06_brecha_niveles.py, 07_tabla_paises.py y 08_pooling_parcial.py.
# No cambia nada de 00-05: solo repite el arranque de 01_tasas_corregidas.py para que 06-08 usen sus mismas réplicas.

# Países de cada nivel, fijados antes del remuestreo (niveles del paper; el piso de los contrastes va sin Cuba ni
# Bolivia, como en 01_tasas_corregidas.py; floor_todos los incluye).
PAISES_NIVEL = {"core": ["venezuela", "panama"],
                "secondary": ["republica_dominicana", "ecuador", "usa"],
                "floor": [p for p in ORDEN_PAIS[5:] if p not in ("cuba", "bolivia")],
                "floor_todos": ORDEN_PAIS[5:],
                "resto": ORDEN_PAIS[2:]}                      # los 18 países fuera del núcleo
CONTRASTES = [("core − secondary", "core", "secondary"), ("secondary − floor", "secondary", "floor")]
CONTRASTE_RESTO = [("core − resto", "core", "resto")]


def ic(v):
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


class DosFases:
    """Datos y réplicas del estimador en dos fases, con la semilla y el orden de sorteos de 01_tasas_corregidas.py
    (fase 1, fase 2, PPV único, Jeffreys de S4 y C0), así que las réplicas son las de out/tasas_corregidas.csv.
    self.rng queda justo después de esos sorteos, por si un script necesita sorteos nuevos."""

    def __init__(self):
        rng = np.random.default_rng(SEED)
        t = cargar_ids()
        self.pob = pob = poblacion()
        pub = pd.read_csv(os.path.join(REPO, "results", "tables", "tasas_pais.csv"))
        self.pub = pub = pub[pub.fuente == "hisp"].set_index("pais")
        self.kn = kn = tasas_auditoria(t)
        self.r0 = r0 = {c: k / n for c, (k, n) in kn.items()}
        # misma elección del descuento sin ser que 01 (la variante que mejor reproduce tasa_diseno publicada)
        var = {"A_sin_descuento": pd.Series(False, index=t.index),
               "B_excl_resto": t.excl_resto.astype(bool),
               "C_excl_resto_sin_dudoso": t.excl_resto.astype(bool) & ~t.dudoso_cand.astype(bool)}
        dif = {}
        for nombre, m in var.items():
            est = estimar(tabla_conteos(t, tipos(t, m)), pob, r0, corregido=False)
            dif[nombre] = max(abs(est[p][0] - pub.loc[p, "tasa_diseno"]) for p in est)
        self.variante = min(dif, key=dif.get)
        self.cnt = cnt = tabla_conteos(t, tipos(t, var[self.variante]))
        self.cb = remuestrear(cnt, rng, NBOOT)
        self.rb = remuestrear_auditoria(kn, rng, NBOOT)
        self.kn_pool = kp = tasas_auditoria(t, pooled_U=True)
        upool = rng.binomial(kp["U_core"][1], kp["U_core"][0] / kp["U_core"][1], NBOOT) / kp["U_core"][1]
        self.rb_pool = dict(self.rb, U_core=upool, U_secondary=upool, U_floor=upool)
        self.r_pool = dict(r0, **{c: kp[c][0] / kp[c][1] for c in ["U_core", "U_secondary", "U_floor"]})
        g = t[t.en_gold.astype(bool)]
        self.n_cero = {e: int((g.estrato == e).sum()) for e in ["S4", "C0"]}
        self.n_cero_pais = {e: g[g.estrato == e].groupby("pais").size() for e in ["S4", "C0"]}
        self.zero = {e: rng.beta(0.5, self.n_cero[e] + 0.5, NBOOT) for e in ["S4", "C0"]}
        assert all((g[g.estrato == e].label == "SF").sum() == 0 for e in self.zero)
        self.rng = rng

    def puntual(self, r, corregido=True):
        return {p: v[0] for p, v in estimar(self.cnt, self.pob, r, corregido).items()}

    def replicas(self, rb, corregido=True, zero_draw=None):
        return estimar(self.cnt, self.pob, rb, corregido, cnt_boot=self.cb, zero_draw=zero_draw)


def brechas(pt, bs, piso="floor", contrastes=CONTRASTES):
    """Brechas entre niveles con países fijos por nivel. pt: {pais: tasa}; bs: {pais: array (B,)}.
    min_max   mínimo del nivel de arriba − máximo del de abajo (el estadístico de 01_tasas_corregidas.py);
    medias    media de los países de arriba − media de los de abajo (medias no ponderadas);
    medianas  mediana de los países de arriba − mediana de los de abajo;
    razon_medias  media de arriba / media de abajo (p_pos = réplicas con razón > 1).
    Cada estadístico se calcula en la estimación puntual y en cada réplica; IC percentil 2.5-97.5."""
    filas = []
    for nombre, arriba, abajo in contrastes:
        abajo = piso if abajo == "floor" else abajo
        A = np.array([bs[p] for p in PAISES_NIVEL[arriba]])
        Z = np.array([bs[p] for p in PAISES_NIVEL[abajo]])
        a0 = np.array([pt[p] for p in PAISES_NIVEL[arriba]])
        z0 = np.array([pt[p] for p in PAISES_NIVEL[abajo]])
        for est, fa, fz in [("min_max", np.min, np.max), ("medias", np.mean, np.mean),
                            ("medianas", np.median, np.median)]:
            v = fa(A, 0) - fz(Z, 0)
            filas.append({"contraste": nombre, "estadistico": est, "dif": fa(a0) - fz(z0), "lo": ic(v)[0],
                          "hi": ic(v)[1], "p_pos": (v > 0).mean()})
        v = A.mean(0) / Z.mean(0)
        filas.append({"contraste": nombre, "estadistico": "razon_medias", "dif": a0.mean() / z0.mean(),
                      "lo": ic(v)[0], "hi": ic(v)[1], "p_pos": (v > 1).mean()})
    return filas
