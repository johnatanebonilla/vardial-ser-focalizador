"""E7c. Tuits duplicados entre ciudades por círculos de geolocalización solapados (4-nov-2026).

En tweet_hisp cada ciudad es un círculo; cuando dos círculos se solapan, el mismo tuit (mismo texto y fecha)
aparece en las dos ciudades con user_id distinto, porque user_id es un índice por ciudad. Cuenta, por país,
cuántos tuits con ser aparecen en más de una ciudad y en qué pares, para decidir la deduplicación.

Uso:  python scripts/07c_duplicados.py
Salida: results/tables/duplicados_ciudades.md (+ .csv con los pares)
"""
import glob
import os
from collections import Counter

import pandas as pd
import pyarrow.parquet as pq

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(BASE, "results", "tables")


def main():
    resumen, pares_tot = [], []
    for f in sorted(glob.glob(os.path.join(BASE, "data", "labeled", "hisp", "hisp", "*.parquet"))):
        pais = os.path.basename(f)[:-8]
        t = pq.read_table(f, columns=["city", "YYYY-MM-DD", "tweet"]).to_pandas()
        n = len(t)
        t = t.drop_duplicates(["city", "YYYY-MM-DD", "tweet"])               # el mismo tuit dos veces en la misma ciudad no cuenta
        g = t.groupby(["YYYY-MM-DD", "tweet"], sort=False).city.agg(["size", "nunique"])
        multi = g[g["nunique"] > 1]
        filas_dup = int((multi["size"]).sum())
        tuits_dup = len(multi)
        # pares de ciudades implicados
        d = t.merge(multi.reset_index()[["YYYY-MM-DD", "tweet"]], on=["YYYY-MM-DD", "tweet"])
        pares = Counter()
        for _, grp in d.groupby(["YYYY-MM-DD", "tweet"], sort=False).city:
            cs = sorted(set(grp))
            for i in range(len(cs)):
                for j in range(i + 1, len(cs)):
                    pares[(cs[i], cs[j])] += 1
        for (a, b), k in pares.most_common(8):
            pares_tot.append({"pais": pais, "city_A": a, "city_B": b, "tuits_compartidos": k})
        resumen.append({"pais": pais, "tuits_con_ser": n, "tuits_distintos": len(g), "tuits_en_varias_ciudades": tuits_dup,
                        "filas_sobrantes": filas_dup - tuits_dup, "sobrantes_%": 100 * (filas_dup - tuits_dup) / n})
        print(resumen[-1], flush=True)
    r = pd.DataFrame(resumen).sort_values("sobrantes_%", ascending=False)
    p = pd.DataFrame(pares_tot)
    r.round(2).to_csv(os.path.join(TAB, "duplicados_pais.csv"), index=False)
    p.to_csv(os.path.join(TAB, "duplicados_pares.csv"), index=False)
    md = ["# Tuits duplicados entre ciudades (círculos solapados)\n",
          "`filas_sobrantes` = filas que sobran si cada tuit (texto + fecha) se cuenta una sola vez por país.\n",
          r.round(2).to_markdown(index=False), "\n## Pares de ciudades con más tuits compartidos (8 por país)\n", p.to_markdown(index=False)]
    open(os.path.join(TAB, "duplicados_ciudades.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print(r.round(2).to_string())


if __name__ == "__main__":
    main()
