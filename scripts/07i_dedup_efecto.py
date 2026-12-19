import glob
import importlib.util
import os

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("agregar", os.path.join(AQUI, "07_agregar.py"))
ag = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ag)
if os.environ.get("VH"):
    ag.LAB = os.path.join(os.environ["VH"], "data", "labeled", "hisp")
if os.path.exists(os.path.join(AQUI, "ciudad_adm1.csv")):
    ag.GEO = os.path.join(AQUI, "ciudad_adm1.csv")
con_dedup = ag.deduplicar


def sin_dedup(d, country, fuente):
    z = np.zeros(len(d), bool)
    return z, z.copy(), {"dup_sobrantes": 0, "dup_lejos_conservados": 0}


filas = []
for path in sorted(glob.glob(os.path.join(ag.LAB, "hisp", "*.parquet"))):
    for cond, f in (("dedup", con_dedup), ("sin_dedup", sin_dedup)):
        ag.deduplicar = f
        h, r = ag.resumir(path, "hisp")
        a = ag.esquema_a(h, False, np.random.default_rng(ag.SEED))
        filas.append({"pais": r["pais"], "cond": cond, "hablantes": len(a), "tweets_A": int(a.n_A.sum()),
                      "SF_A": int(a.sf_A.sum()), "tasa_A": 1000 * a.sf_A.sum() / a.n_A.sum(),
                      "tasa_esperada": 1000 * (a.sf * a.n_A / a.n).sum() / a.n_A.sum(), "tweets_ser": r["tweets_ser"]})
        print(filas[-1], flush=True)
        pd.DataFrame(filas).to_csv(os.path.join(AQUI, "dedup_efecto.csv"), index=False)
