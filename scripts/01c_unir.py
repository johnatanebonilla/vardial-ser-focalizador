"""E1c. Une las unidades de la extracción en un parquet por país y resume los conteos.

Uso:  $PY scripts/01c_unir.py --fuente hisp
Salidas: data/ser/<fuente>/<pais>.parquet
         out/extraccion_<fuente>_por_pais.csv   (total, candidatos, directo, ambiguo, ser...)
         out/extraccion_<fuente>_tiempos.csv    (segundos por unidad, CPU y GPU)
Falla si falta alguna unidad: primero hay que relanzar las que no terminaron.
"""
import argparse
import csv
import glob
import json
import os
import re
from collections import Counter, defaultdict

import pyarrow.compute as pc
import pyarrow.parquet as pq

from config import DATA, EXTRACCION, OUT, SER


def slug(pais):
    return re.sub(r"[^a-z0-9]+", "_", pais.lower()).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuente", choices=["hisp", "col"], required=True)
    a = ap.parse_args()

    with open(os.path.join(DATA, f"unidades_{a.fuente}.tsv")) as f:
        n_unidades = sum(1 for _ in f) - 1
    src = os.path.join(EXTRACCION, a.fuente)
    faltan = [u for u in range(n_unidades) if not os.path.exists(os.path.join(src, f"u{u:04d}_ser.json"))]
    if faltan:
        raise SystemExit(f"faltan {len(faltan)} unidades: {faltan[:20]}")

    conteos = defaultdict(Counter)
    tiempos = []
    for u in range(n_unidades):
        r1 = json.load(open(os.path.join(src, f"u{u:04d}.json")))
        r2 = json.load(open(os.path.join(src, f"u{u:04d}_ser.json")))
        for pais, c in r1["por_pais"].items():
            conteos[pais].update(c)
        for pais, c in r2["por_pais"].items():
            conteos[pais].update(c)
        tiempos.append({"unidad": u, "filas": r1["filas"], "candidatos": r1["candidatos"],
                        "ambiguos": r2["ambiguos"], "seg_cpu": r1["segundos"], "seg_gpu": r2["segundos"],
                        "spacy_tweets_s": r2["tweets_s"]})

    # parquet por país: una unidad puede mezclar dos países, así que se reparte fila a fila
    out_dir = os.path.join(SER, a.fuente)
    os.makedirs(out_dir, exist_ok=True)
    writers = {}
    try:
        for u in range(n_unidades):
            t = pq.read_table(os.path.join(src, f"u{u:04d}_ser.parquet"))
            for pais in pc.unique(t["country"]).to_pylist():
                parte = t.filter(pc.equal(t["country"], pais))
                if pais not in writers:
                    writers[pais] = pq.ParquetWriter(os.path.join(out_dir, f"{slug(pais)}.parquet"),
                                                     parte.schema, compression="zstd")
                writers[pais].write_table(parte)
    finally:
        for w in writers.values():
            w.close()

    os.makedirs(OUT, exist_ok=True)
    res = os.path.join(OUT, f"extraccion_{a.fuente}_por_pais.csv")
    campos = ["total", "candidatos", "directo", "ambiguo", "ambiguo_ser", "ser"]
    with open(res, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pais"] + campos + ["pct_ser", "pct_ambiguos_descartados"])
        tot = Counter()
        for pais in sorted(conteos) + ["TOTAL"]:
            c = tot if pais == "TOTAL" else conteos[pais]
            c["ser"] = c["directo"] + c["ambiguo_ser"]
            if pais != "TOTAL":
                tot.update({k: c[k] for k in campos if k != "ser"})
            descart = (c["ambiguo"] - c["ambiguo_ser"]) / c["ambiguo"] if c["ambiguo"] else 0
            w.writerow([pais] + [c[k] for k in campos] + [round(100 * c["ser"] / c["total"], 2), round(100 * descart, 1)])

    tcsv = os.path.join(OUT, f"extraccion_{a.fuente}_tiempos.csv")
    with open(tcsv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tiempos[0]))
        w.writeheader()
        w.writerows(tiempos)
    print(f"{len(writers)} países -> {out_dir}\n-> {res}\n-> {tcsv}")
    print(open(res).read())


if __name__ == "__main__":
    main()
