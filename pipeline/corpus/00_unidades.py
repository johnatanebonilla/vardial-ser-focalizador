import argparse
import glob
import os
import re

import pyarrow.parquet as pq

from config import DATA, FUENTES


def orden_numerico(path):
    return [int(n) for n in re.findall(r"\d+", os.path.basename(path))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuente", choices=FUENTES, required=True)
    ap.add_argument("--filas", type=int, default=1_000_000, help="filas objetivo por unidad")
    a = ap.parse_args()
    carpeta, patron = FUENTES[a.fuente]
    archivos = sorted(glob.glob(os.path.join(carpeta, patron)), key=orden_numerico)
    assert archivos, f"no hay parquet en {carpeta}"

    out = os.path.join(DATA, f"unidades_{a.fuente}.tsv")
    unidad, offset = 0, 0
    with open(out, "w") as f:
        f.write("unidad\tarchivo\trg_ini\trg_fin\tfilas\toffset\n")
        for path in archivos:
            md = pq.ParquetFile(path).metadata
            ini, filas = 0, 0
            for rg in range(md.num_row_groups):
                filas += md.row_group(rg).num_rows
                if filas >= a.filas or rg == md.num_row_groups - 1:
                    f.write(f"{unidad}\t{path}\t{ini}\t{rg}\t{filas}\t{offset}\n")
                    unidad += 1
                    offset += filas
                    ini, filas = rg + 1, 0
    print(f"{len(archivos)} archivos, {unidad} unidades, {offset:,} filas -> {out}")


if __name__ == "__main__":
    main()
