"""E1d. Valida el filtro nuevo (regex + spaCy en ambiguas) contra el de 2024 (spaCy trf en todo).

Ambos se pasaron sobre tweet_col_new (Colombia, 27,9 M). Se emparejan los tweets por
(user_id, fecha, ciudad, texto), con multiplicidad, y se mide cuánto de lo que encontró
spaCy recupera el filtro nuevo y cuánto añade. Los desacuerdos se desglosan por forma.

Uso:  $PY scripts/01d_validar.py
Salidas: out/validacion_filtro.md, out/validacion_filtro_ejemplos.tsv
"""
import glob
import os
import re
from collections import Counter

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from config import AMBIGUAS, EXTRACCION, OUT, RAW_SER_SPACY

import importlib
enrutar = importlib.import_module("01_extraer").enrutar

CLAVE = ["user_id", "YYYY-MM-DD", "city", "tweet"]
AMB = set(AMBIGUAS)
INF_PAT = re.compile(r"(?<!\w)(ser(?:lo|la|le|me|te|nos|se|los|las|les)?)(?!\w)", re.IGNORECASE)


def con_clave(df):
    df = df.copy()
    df["h"] = pd.util.hash_pandas_object(df[CLAVE].astype(str), index=False).values
    df["occ"] = df.groupby("h").cumcount()
    return df


def main():
    spacy = pa.concat_tables(pa.ipc.open_stream(p).read_all()
                             for p in sorted(glob.glob(os.path.join(RAW_SER_SPACY, "data-*.arrow"))))
    spacy = con_clave(spacy.select(CLAVE).to_pandas())
    nuevo = pa.concat_tables(pq.read_table(p, columns=CLAVE + ["via", "formas_ser"])
                             for p in sorted(glob.glob(os.path.join(EXTRACCION, "col", "u*_ser.parquet"))))
    nuevo = con_clave(nuevo.to_pandas())

    m = spacy.merge(nuevo[["h", "occ", "via", "formas_ser"]], on=["h", "occ"], how="outer", indicator=True)
    ambos = int((m["_merge"] == "both").sum())
    solo_spacy = m[m["_merge"] == "left_only"].copy()
    solo_nuevo = nuevo.merge(spacy[["h", "occ"]], on=["h", "occ"], how="left", indicator=True)
    solo_nuevo = solo_nuevo[solo_nuevo["_merge"] == "left_only"].copy()

    # por qué el filtro nuevo no recoge lo que sí recogió spaCy
    rutas = [enrutar(t or "") for t in solo_spacy["tweet"]]
    solo_spacy["motivo"] = [{None: "regex_no_detecta", "ambiguo": "spacy_gpu_descarta",
                             "directo": "clave_no_coincide"}[r] for _, r in rutas]
    solo_spacy["formas"] = [",".join(f) for f, _ in rutas]

    n_sp, n_nu = len(spacy), len(nuevo)
    cobertura_regex = 1 - (solo_spacy["motivo"] == "regex_no_detecta").sum() / n_sp
    lineas = [
        "# Validación del filtro de *ser* frente a spaCy trf (2024)",
        "",
        "Filtro nuevo: regex de formas finitas (+ sido/siendo, sin infinitivo) y spaCy "
        "`es_dep_news_trf` 3.8 con regla de POS solo en las formas ambiguas (scripts/01b_spacy.py).",
        "Corpus: `tweet_col_new` (Colombia, 27.934.523 tweets).",
        "",
        "| medida | valor |",
        "|---|---|",
        f"| tweets con ser, spaCy trf | {n_sp:,} |",
        f"| tweets con ser, filtro nuevo | {n_nu:,} |",
        f"| en ambos | {ambos:,} |",
        f"| recall frente a spaCy | {ambos / n_sp:.4f} |",
        f"| precisión frente a spaCy | {ambos / n_nu:.4f} |",
        f"| cobertura de la regex sobre spaCy | {cobertura_regex:.4f} |",
        "",
        "## Solo spaCy (el filtro nuevo no los recoge)",
        "",
        "| motivo | n |",
        "|---|---|",
    ]
    lineas += [f"| {k} | {v:,} |" for k, v in solo_spacy["motivo"].value_counts().items()]
    formas_sp = Counter(f for fs in solo_spacy.loc[solo_spacy["motivo"] == "spacy_gpu_descarta", "formas"]
                        for f in set(fs.split(",")) if f in AMB)
    formas_rx = Counter(f for fs in solo_spacy.loc[solo_spacy["motivo"] == "regex_no_detecta", "tweet"]
                        for f in {w.lower() for w in INF_PAT.findall(fs)})
    lineas += ["", "Infinitivos en los que la regex no detecta (excluidos a propósito):", "",
               "| forma | n |", "|---|---|"] + [f"| {k} | {v:,} |" for k, v in formas_rx.most_common(5)]
    lineas += ["", "Formas ambiguas que spaCy en GPU descarta y spaCy 2024 aceptó:", "",
               "| forma | n |", "|---|---|"] + [f"| {k} | {v:,} |" for k, v in formas_sp.most_common(15)]

    lineas += ["", "## Solo filtro nuevo (spaCy no los recogió)", "", "| vía | n |", "|---|---|"]
    lineas += [f"| {k} | {v:,} |" for k, v in solo_nuevo["via"].value_counts().items()]
    formas_nu = Counter(f for fs in solo_nuevo["formas_ser"] for f in set(fs.split(",")))
    lineas += ["", "Formas en los tweets que solo recoge el filtro nuevo:", "",
               "| forma | n |", "|---|---|"] + [f"| {k} | {v:,} |" for k, v in formas_nu.most_common(15)]

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "validacion_filtro.md"), "w") as f:
        f.write("\n".join(lineas) + "\n")

    ej = []
    for motivo, g in solo_spacy.groupby("motivo"):
        ej.append(g.sample(min(30, len(g)), random_state=42).assign(caso="solo_spacy:" + motivo)[["caso", "formas", "tweet"]])
    for via, g in solo_nuevo.groupby("via"):
        ej.append(g.sample(min(30, len(g)), random_state=42).assign(caso="solo_nuevo:" + via)
                  .rename(columns={"formas_ser": "formas"})[["caso", "formas", "tweet"]])
    pd.concat(ej).to_csv(os.path.join(OUT, "validacion_filtro_ejemplos.tsv"), sep="\t", index=False)
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
