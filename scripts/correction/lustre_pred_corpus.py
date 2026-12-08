"""Lustre (solo lectura): etiqueta del modelo publicado (bert_focalizador_hisp) y de v2 para las 17.268 filas
de la muestra, leídas del corpus clasificado (data/labeled/{hisp,v2}/hisp/<pais>.parquet) por su puntero `fila`.

Sirve para la sensibilidad DUDOSO (tarea 4): las filas DUDOSO no están en out/train_hisp/pred_*.parquet.
No lee ni escribe texto. Salida: $VH/work_a_correccion/pred_corpus_muestra.csv (id, pais, fila, pred_hisp, pred_v2_corpus).

Uso (nodo de cómputo):
  srun -p standard --cpus-per-task 4 --mem 16G --time 00:30:00 bash -c \
    'source /path/to/vardial_hisp/env.sh; $PY $VH/work_a_correccion/lustre_pred_corpus.py'
"""
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

VH = os.environ["VH"]
OUT = os.path.join(VH, "work_a_correccion")
clave = pd.read_csv(os.path.join(VH, "out", "muestra", "clave.csv"), usecols=["id", "pais", "fila", "predicho"])
filas = []
for pais, g in clave.groupby("pais"):
    r = {}
    for tag in ("hisp", "v2"):
        f = os.path.join(VH, "data", "labeled", tag, "hisp", f"{pais}.parquet")
        cols = pq.ParquetFile(f).schema_arrow.names
        if "fila" in cols:
            t = pq.read_table(f, columns=["fila", "label"]).to_pandas().set_index("fila").label
            r[tag] = t.reindex(g.fila.values).values
        else:   # sin columna fila: el puntero es la posición
            t = pq.read_table(f, columns=["label"]).column(0).to_numpy(zero_copy_only=False)
            r[tag] = t[g.fila.values]
        print(pais, tag, "fila" in cols, flush=True)
    filas.append(pd.DataFrame({"id": g.id.values, "pais": pais, "fila": g.fila.values,
                               "pred_hisp": r["hisp"], "pred_v2_corpus": r["v2"], "predicho_clave": g.predicho.values}))
d = pd.concat(filas)
print("v2 corpus == predicho de clave:", (d.pred_v2_corpus == d.predicho_clave).mean())
d.drop(columns="predicho_clave").to_csv(os.path.join(OUT, "pred_corpus_muestra.csv"), index=False)
