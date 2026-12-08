"""E3. Muestra estratificada por país para ampliar el gold (adapta src/muestras_v2.py).

Parte de la clasificación previa con el modelo colombiano v2 (data/labeled/v2/hisp/).
Objetivo: hasta ~200 tweets por categoría verdadera y país. Como la etiqueta verdadera no
se conoce, se muestrea por clase predicha y se piden algo más de 200; los SF predichos que
resulten falsos sirven de negativos difíciles.

  E0  predicho SF                    SH  predicho SH            EC  predicho EC
  S1  predicho COP, 0,20 <= p_SF < 0,50
  S2  predicho COP, 0,05 <= p_SF < 0,20
  S3  predicho COP, 0,01 <= p_SF < 0,05
  S4  predicho COP, p_SF < 0,01 CON marca léxica de SF (verbo + es/fue/era/son + X)
  C0  predicho COP, p_SF < 0,01 sin marca (COP al azar)

Restricciones (como en v2): sin RT/Replying, sin textos del gold, 1 tweet por hablante
(país, ciudad, user_id) y 1 por plantilla (group_key). Cada fila lleva pi = n/N dentro de
(estrato, país) y se asigna al azar a 'validacion' o 'entrenamiento' (50/50 por estrato).
Colombia no se muestrea: ya tiene el gold v2 (>1.800 por categoría).

Uso:  $PY scripts/03_muestra.py
Salidas en out/muestra/: ciega.csv (id, tweet), clave.csv, poblacion.csv, bloques/, README.md
"""
import glob
import os
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from config import DATA, LABELED, OUT
from textos import group_key, normalize_text

SEED = 20261021
BLOQUE = 100
EXCLUIR = {"colombia"}
CUOTAS = {"E0": 250, "SH": 220, "EC": 220, "S1": 60, "S2": 50, "S3": 40, "S4": 40, "C0": 60}
ORDEN = list(CUOTAS)

RT = re.compile(r"^(RT\s|Replying to @)")
# marca léxica de src/muestras_v2.py
SER = r"(?:es|era|fue|son|eran|fueron|sea|sería|seria)"
NO_VERBO = (r"que|lo|la|el|los|las|esto|eso|esta|este|ese|esa|aquello|él|el|ella|yo|tu|tú|usted|"
            r"quien|quién|cual|cuál|donde|dónde|como|cómo|cuando|cuándo|si|sí|no|y|o|pero|porque|"
            r"también|tambien|ya|más|mas|muy|todo|nada|algo|eso|mi|su|tan|solo|sólo|nunca|siempre|"
            r"hoy|ahora|aquí|aqui|ahí|ahi|vida|amor|dios|problema|verdad")
MARCA = re.compile(rf"\b(?!(?:{NO_VERBO})\b)[a-záéíóúñ]{{2,}}\s+{SER}\s+[a-záéíóúñ]", re.I)
COLS = ["fila", "user_id", "YYYY-MM-DD", "tweet", "country", "city", "label", "prob_max", "p_SF"]


def estrato(label, p_sf):
    if label in ("SH", "EC"):
        return label
    if label == "SF":
        return "E0"
    if p_sf >= 0.20:
        return "S1"
    if p_sf >= 0.05:
        return "S2"
    if p_sf >= 0.01:
        return "S3"
    return "S4"          # S4 con marca, C0 sin marca: se separa después


def elegir(pool, n, usados_h, usados_g):
    """Toma los n primeros de pool (ya barajado) sin repetir hablante ni plantilla."""
    out = []
    for idx, h, g in zip(pool.index, pool.hablante, pool.gk):
        if len(out) >= n:
            break
        if h in usados_h or g in usados_g:
            continue
        usados_h.add(h)
        usados_g.add(g)
        out.append(idx)
    return out


def main():
    rng = np.random.default_rng(SEED)
    gold_k = set(open(os.path.join(DATA, "gold", "gold_v2_claves.txt"), encoding="utf-8").read().split("\n"))
    out_dir = os.path.join(OUT, "muestra")
    os.makedirs(out_dir, exist_ok=True)

    sel, pobl = [], []
    for path in sorted(glob.glob(os.path.join(LABELED, "v2", "hisp", "*.parquet"))):
        pais = os.path.basename(path)[:-len(".parquet")]
        if pais in EXCLUIR:
            continue
        d = pq.read_table(path, columns=COLS).to_pandas()
        n0 = len(d)
        d = d[~d.tweet.astype(str).str.match(RT)]
        d["estrato"] = [estrato(l, p) for l, p in zip(d.label, d.p_SF)]
        s4 = d.estrato == "S4"
        d.loc[s4 & ~d.tweet.astype(str).str.contains(MARCA), "estrato"] = "C0"
        N = d.groupby("estrato").size()
        pobl += [{"pais": pais, "estrato": e, "N": int(N.get(e, 0))} for e in ORDEN]

        d["u"] = rng.random(len(d))
        # recorte temprano: basta con los u más bajos de cada estrato
        d = d.sort_values("u").groupby("estrato").head(max(CUOTAS.values()) * 6)
        d["k"] = d.tweet.map(lambda s: normalize_text(s).lower())
        d = d[~d.k.isin(gold_k)]
        d["gk"] = d.k.map(group_key)
        d["hablante"] = d.city.astype(str) + "|" + d.user_id.astype(str)
        usados_h, usados_g = set(), set()
        n_sel = {}
        for e in ORDEN:            # E0 primero: los SF son los más escasos
            ids = elegir(d[d.estrato == e], CUOTAS[e], usados_h, usados_g)
            n_sel[e] = len(ids)
            sel.append(d.loc[ids].assign(pais=pais, N_estrato=int(N.get(e, 0))))
        print(f"{pais}: {n0:,} tweets ser | elegidos {n_sel}", flush=True)

    m = pd.concat(sel, ignore_index=True)
    m["n_estrato"] = m.groupby(["pais", "estrato"]).tweet.transform("size")
    m["pi"] = m.n_estrato / m.N_estrato
    m["u2"] = rng.random(len(m))
    m["rk"] = m.groupby(["pais", "estrato"]).u2.rank(method="first")
    m["uso"] = np.where(m.rk % 2 == 1, "validacion", "entrenamiento")

    # orden aleatorio global: los bloques mezclan países y estratos (anotación ciega)
    m = m.sample(frac=1, random_state=SEED).reset_index(drop=True)
    m["id"] = [f"H{i:05d}" for i in range(len(m))]
    m = m.rename(columns={"label": "predicho", "YYYY-MM-DD": "fecha"})
    ciega = m[["id", "tweet"]]
    ciega.to_csv(os.path.join(out_dir, "ciega.csv"), index=False)
    clave = m[["id", "pais", "country", "city", "user_id", "fecha", "fila", "estrato", "predicho",
               "prob_max", "p_SF", "N_estrato", "n_estrato", "pi", "uso"]]
    clave.to_csv(os.path.join(out_dir, "clave.csv"), index=False)
    pd.DataFrame(pobl).to_csv(os.path.join(out_dir, "poblacion.csv"), index=False)
    bl = os.path.join(out_dir, "bloques")
    os.makedirs(bl, exist_ok=True)
    for f in glob.glob(os.path.join(bl, "*.csv")):
        os.remove(f)
    nb = 0
    for nb, i in enumerate(range(0, len(ciega), BLOQUE)):
        ciega.iloc[i:i + BLOQUE].to_csv(os.path.join(bl, f"bloque_{nb:03d}.csv"), index=False)

    res = clave.pivot_table(index="pais", columns="estrato", values="id", aggfunc="count", fill_value=0)
    res = res.reindex(columns=[e for e in ORDEN if e in res.columns])
    res["total"] = res.sum(axis=1)
    L = ["# E3 - Muestra hisp para ampliar el gold", "",
         f"Total: **{len(m):,}** tweets de {m.pais.nunique()} países (sin Colombia) en {nb + 1} bloques de "
         f"{BLOQUE}. Validacion {int((m.uso == 'validacion').sum()):,} / entrenamiento "
         f"{int((m.uso == 'entrenamiento').sum()):,}.", "",
         "Cuotas por país: " + ", ".join(f"{e} {q}" for e, q in CUOTAS.items()) + ". Estratos según la "
         "clasificación previa con el modelo colombiano v2 (ver docstring de scripts/03_muestra.py).", "",
         "Faltantes: si una celda tiene menos de lo pedido es que la población (tras quitar RT, gold, "
         "hablantes y plantillas repetidas) no daba más.", "",
         "| país | " + " | ".join(res.columns) + " |", "|---|" + "---|" * len(res.columns)]
    for p, r in res.iterrows():
        L.append(f"| {p} | " + " | ".join(str(int(v)) for v in r) + " |")
    L.append("| **total** | " + " | ".join(str(int(v)) for v in res.sum()) + " |")
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
