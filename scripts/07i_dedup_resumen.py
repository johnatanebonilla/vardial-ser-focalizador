"""Summary of results/tables/dedup_efecto.csv (from 07i_dedup_efecto.py): effect of the deduplication on the classifier rate
per country, in expectation over the cap of 10 tweets per speaker and for one draw of the cap.
Writes results/tables/dedup_efecto.md."""
import os

import pandas as pd
from scipy.stats import spearmanr

AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "..", "results", "tables")
d = pd.read_csv(os.path.join(TAB, "dedup_efecto.csv"))
rel = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
rel = rel[rel.fuente == "hisp"].set_index("pais").sort_index()
e = d.pivot(index="pais", columns="cond", values="tasa_esperada").sort_index()
a = d.pivot(index="pais", columns="cond", values="tasa_A").sort_index()
n = d[d.cond == "dedup"].set_index("pais").sort_index()
assert (n.hablantes == rel.hablantes).all() and (n.tweets_A == rel.tweets_A).all(), "the run does not reproduce the release"
dif_e, dif_a = e.dedup - e.sin_dedup, a.dedup - a.sin_dedup
ruido = rel.tasa_A - a.dedup
out = ["# Efecto de la deduplicación en la tasa del clasificador por país (colección de 21 países)", "",
       "Recalculado el 8 dic. 2026 con `07_agregar.py` con y sin deduplicación (`07i_dedup_efecto.py`), "
       "porque las tablas del 22 oct. 2026 que usaba `06f_cifras_paper.py` no se conservaron. La corrida con deduplicación "
       "reproduce los hablantes y los tuits tras el tope de `tasas_pais.csv`.", "",
       "La tasa esperada es la tasa tras el tope de 10 tuits por hablante en esperanza sobre el sorteo del tope, "
       "así que la diferencia no lleva ruido de muestreo.", "",
       "| cifra | valor |", "|---|---|",
       f"| países | {len(e)} |",
       f"| cambio máximo de la tasa esperada por país (‰) | {dif_e.abs().max():.2f} ({dif_e.abs().idxmax()}) |",
       f"| cambio mediano de la tasa esperada (‰) | {dif_e.abs().median():.3f} |",
       f"| ρ de Spearman entre países, tasa esperada con y sin deduplicación | {spearmanr(e.dedup, e.sin_dedup)[0]:.3f} |",
       f"| cambio máximo con un solo sorteo del tope en cada condición (‰) | {dif_a.abs().max():.2f} ({dif_a.abs().idxmax()}) |",
       f"| diferencia máxima entre dos sorteos del tope con deduplicación, tabla publicada frente a esta corrida (‰) | {ruido.abs().max():.2f} ({ruido.abs().idxmax()}) |",
       "", "| país | esperada con dedup. | esperada sin dedup. | diferencia |", "|---|---|---|---|"]
out += [f"| {p} | {e.dedup[p]:.3f} | {e.sin_dedup[p]:.3f} | {dif_e[p]:+.3f} |" for p in e.index]
open(os.path.join(TAB, "dedup_efecto.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("\n".join(out[7:14]))
