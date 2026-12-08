"""E1a. Extracción del subcorpus con *ser*, paso CPU: regex + enrutado.

Procesa UNA unidad (row groups de un parquet, ~1 M tweets); el job array de Slurm
lanza todas en paralelo (slurm/01_extraer.sbatch).

  A. Regex vectorizada (pyarrow/RE2) con las formas finitas de ser (+ sido/siendo).
  B. Enrutado: si el tweet tiene alguna forma inequívoca (es, soy, sea, sido...) queda
     via="directo"; si solo tiene formas ambiguas (fue/fui = ir, era/son = sustantivo,
     seria = serio) queda via="ambiguo" y lo resuelve spaCy en GPU (01d_spacy.py).

Uso:  $PY scripts/01_extraer.py --fuente hisp --unidad 17 [--limit 50000] [--force]
Salidas: data/extraccion/<fuente>/u<NNNN>.parquet (candidatos, con via y formas_ser)
         data/extraccion/<fuente>/u<NNNN>.json    (conteos por país y tiempos)
Idempotente: si la salida existe, no hace nada (salvo --force).
"""
import argparse
import csv
import json
import os
import re
import time
from collections import Counter, defaultdict

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from config import AMBIGUAS, DATA, EXTRACCION, INEQUIVOCAS, META, SIGLAS_EXCLUIDAS

FORMAS = sorted(set(INEQUIVOCAS) | set(AMBIGUAS), key=len, reverse=True)
_ALT = "|".join(re.escape(f) for f in FORMAS)
# \b de RE2 solo conoce ASCII (fallaría en "será"), así que los límites van explícitos
RE2_PAT = r"(?:^|[^\pL\pN_])(?:" + _ALT + r")(?:[^\pL\pN_]|$)"
PY_PAT = re.compile(r"(?<!\w)(" + _ALT + r")(?!\w)", re.IGNORECASE)
INEQ = set(INEQUIVOCAS)
AMB = set(AMBIGUAS)


def leer_unidad(fuente, unidad):
    with open(os.path.join(DATA, f"unidades_{fuente}.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if int(r["unidad"]) == unidad:
                rgs = list(range(int(r["rg_ini"]), int(r["rg_fin"]) + 1))
                return r["archivo"], rgs, int(r["offset"])
    raise SystemExit(f"unidad {unidad} no está en unidades_{fuente}.tsv")


def enrutar(texto):
    """Devuelve (formas en minúscula, ruta) con ruta en {'directo', 'ambiguo', None}."""
    formas = [m.group(1) for m in PY_PAT.finditer(texto)]
    formas = [f.lower() for f in formas if f not in SIGLAS_EXCLUIDAS]
    if any(f in INEQ for f in formas):
        return formas, "directo"
    if any(f in AMB for f in formas):
        return formas, "ambiguo"
    return formas, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuente", choices=["hisp", "col"], required=True)
    ap.add_argument("--unidad", type=int, required=True)
    ap.add_argument("--limit", type=int, default=0, help="benchmark: solo las primeras N filas")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    out_dir = os.path.join(EXTRACCION, a.fuente + ("_bench" if a.limit else ""))
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.join(out_dir, f"u{a.unidad:04d}")
    if os.path.exists(base + ".json") and not a.force:
        print(f"ya existe {base}.json, nada que hacer")
        return

    t0 = time.time()
    archivo, rgs, offset = leer_unidad(a.fuente, a.unidad)
    tabla = pq.ParquetFile(archivo).read_row_groups(rgs, columns=META)
    if a.limit:
        tabla = tabla.slice(0, a.limit)
    n = tabla.num_rows
    tabla = tabla.append_column("fila", pa.array(range(offset, offset + n), pa.int64()))

    # A. regex vectorizada
    tweets = pc.fill_null(tabla["tweet"], "")
    cand = tabla.filter(pc.match_substring_regex(tweets, RE2_PAT, ignore_case=True))

    # B. enrutado
    rutas = [enrutar(t or "") for t in cand["tweet"].to_pylist()]
    keep = [r is not None for _, r in rutas]
    cand = cand.filter(pa.array(keep))
    rutas = [x for x, k in zip(rutas, keep) if k]
    cand = cand.append_column("via", pa.array([r for _, r in rutas], pa.string()))
    cand = cand.append_column("formas_ser", pa.array([",".join(f) for f, _ in rutas], pa.string()))

    stats = defaultdict(Counter)
    for c in tabla["country"].to_pylist():
        stats[c]["total"] += 1
    for c, (_, r) in zip(cand["country"].to_pylist(), rutas):
        stats[c]["candidatos"] += 1
        stats[c][r] += 1

    tmp = base + ".parquet.tmp"
    pq.write_table(cand, tmp, compression="zstd")
    os.replace(tmp, base + ".parquet")
    resumen = {
        "fuente": a.fuente, "unidad": a.unidad, "archivo": os.path.basename(archivo),
        "row_groups": [rgs[0], rgs[-1]], "filas": n, "candidatos": cand.num_rows,
        "ambiguos": sum(r == "ambiguo" for _, r in rutas), "segundos": round(time.time() - t0, 1),
        "por_pais": {c: dict(v) for c, v in stats.items()},
    }
    with open(base + ".json", "w") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in resumen.items() if k != "por_pais"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
