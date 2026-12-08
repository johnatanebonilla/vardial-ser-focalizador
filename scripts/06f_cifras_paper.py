"""Cifras del artículo de VarDial que no estaban en ninguna tabla de results/ (pedido del revisor, 18-nov-2026).

Uso:  python scripts/06f_cifras_paper.py
Salida: results/tables/cifras_paper.md
"""
import glob
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(BASE, "annotation")
TR = os.path.join(BASE, "results", "eval", "train_hisp")
TAB = os.path.join(BASE, "results", "tables")
FUERA_E0 = ["venezuela", "panama", "ecuador", "republica_dominicana", "usa", "puerto_rico", "cuba"]


def main():
    out = ["# Cifras del artículo de VarDial sin tabla propia\n", "| cifra | valor | cálculo |", "|---|---|---|"]
    fila = lambda a, b, c: out.append(f"| {a} | {b} | {c} |")
    k = pd.read_csv(os.path.join(AN, "muestra", "clave.csv"))
    fin = pd.read_csv(os.path.join(AN, "consenso", "final.csv"))

    # 1. tasa de referencia en test_geo fuera de Colombia, ponderada por 1/pi
    p = pd.read_parquet(os.path.join(TR, "pred_robertuito_seed42.parquet"))
    g = p[(p.split == "test_geo") & (p.pais != "Colombia")].merge(k[["id", "pi"]], on="id")
    w = 1 / g.pi
    fila("SF de referencia en test_geo fuera de Colombia (‰, ponderado)", f"{1000 * (w * (g.label == 'SF')).sum() / w.sum():.2f}",
         f"n = {len(g):,}; etiquetas del consenso, pesos 1/π")

    # 2. falsos positivos de v2: probabilidad de SF
    v2 = pd.read_parquet(os.path.join(TR, "pred_v2.parquet"))
    gv = v2[(v2.split == "test_geo") & (v2.pais != "Colombia")]
    fp = gv[(gv.pred == "SF") & (gv.label != "SF")]
    col = "p_SF" if "p_SF" in fp else [c for c in fp.columns if c.lower().endswith("sf")][0]
    fila("falsos positivos de v2 en test_geo fuera de Colombia: mediana de p(SF)", f"{fp[col].median():.3f}", f"n = {len(fp)}")
    fila("idem: proporción con p(SF) < 0,9", f"{(fp[col] < 0.9).mean():.2f}", "")

    # 3. E0 en los 13 países fuera del núcleo, el nivel secundario y el Caribe
    m = k.merge(fin, on="id")
    e0 = m[(m.estrato == "E0") & ~m.pais.isin(FUERA_E0)]
    fila("E0 confirmado como SF por el consenso, 13 países", f"{(e0.etiqueta == 'SF').mean():.3f}",
         f"{(e0.etiqueta == 'SF').sum()} de {len(e0)}; países: {', '.join(sorted(e0.pais.unique()))}")

    # 4. revisores R-CL y R-SOC frente a los tres anotadores
    may = pd.read_csv(os.path.join(AN, "consenso", "mayoria.csv")).set_index("id")
    rev = []
    for perfil in ("cl", "soc"):
        for f in glob.glob(os.path.join(AN, "revisores", f"lote_*_{perfil}.csv")):
            rev.append(pd.read_csv(f)[["id", "etiqueta"]].assign(perfil=perfil))
    rev = pd.concat(rev).merge(may[["claude", "gemma_nothink", "mistral_nothink"]], left_on="id", right_index=True)
    for perfil, d in rev.groupby("perfil"):
        acu = {a: (d.etiqueta == d[a]).mean() for a in ("claude", "gemma_nothink", "mistral_nothink")}
        fila(f"revisor R-{perfil.upper()}: acuerdo con cada anotador (n = {len(d):,})",
             "; ".join(f"{a.split('_')[0]} {v:.2f}" for a, v in acu.items()), "misma etiqueta de 4+ clases")
    # en las filas donde Claude discrepa de Gemma y de Mistral a la vez
    d3 = rev[(rev.claude != rev.gemma_nothink) & (rev.claude != rev.mistral_nothink)]
    fila("idem, filas donde Claude discrepa de los dos modelos abiertos", f"con Claude {(d3.etiqueta == d3.claude).mean():.2f}; "
         f"con Gemma {(d3.etiqueta == d3.gemma_nothink).mean():.2f}; con Mistral {(d3.etiqueta == d3.mistral_nothink).mean():.2f}",
         f"n = {len(d3):,}")

    # 5. efecto de la deduplicación por país (tablas del 22-oct, sin deduplicar, frente a las actuales)
    # las tablas del 22-oct no se conservaron: el efecto se recalculó con 07i_dedup_efecto.py (results/tables/dedup_efecto.md)
    a = pd.read_csv(os.path.join(TAB, "v_2026-10-22", "tasas_pais.csv"))
    b = pd.read_csv(os.path.join(TAB, "tasas_pais.csv"))
    ab = a[a.fuente == "hisp"].merge(b[b.fuente == "hisp"], on="pais", suffixes=("_antes", "_dedup"))
    fila("deduplicación: cambio máximo de la tasa por país (‰)", f"{(ab.tasa_A_dedup - ab.tasa_A_antes).abs().max():.2f}",
         "tasas_pais.csv del 22-oct frente a la actual")
    fila("deduplicación: ρ de Spearman entre países", f"{spearmanr(ab.tasa_A_antes, ab.tasa_A_dedup)[0]:.3f}", "")

    # 6. con respuestas
    r = pd.read_csv(os.path.join(TAB, "tasas_pais_resp.csv"))
    br = b[b.fuente == "hisp"].merge(r[r.fuente == "hisp"], on="pais", suffixes=("", "_resp"))
    fila("con respuestas: ρ entre países", f"{spearmanr(br.tasa_A, br.tasa_A_resp)[0]:.3f}", "tasas_pais_resp.csv")

    # 7. Colombia: departamentos en los dos corpus
    t = pd.read_csv(os.path.join(TAB, "tasas_adm1.csv"))
    c1 = t[(t.fuente == "col") & t.fiable][["adm1", "tasa_A"]]
    c2 = t[(t.fuente == "hisp") & (t.country == "Colombia") & t.fiable][["adm1", "tasa_A"]].replace({"adm1": {"Bogota": "Bogotá D.C."}})
    cc = c1.merge(c2, on="adm1")
    fila("Colombia: ρ departamentos 234 ciudades frente a 31 ciudades", f"{spearmanr(cc.tasa_A_x, cc.tasa_A_y)[0]:.3f}",
         f"{len(cc)} departamentos fiables en los dos")

    # 8. clasificador sin tope frente a diseño, en el suelo
    s = b[(b.fuente == "hisp") & b.tasa_diseno.notna()].copy()
    s["f_tope"] = s.tasa_A / s.tasa_diseno
    s["f_bruta"] = s.bruta_tweet / s.tasa_diseno
    suelo = s[(s.diseno_hi < 1) & ~s.pais.isin(["bolivia", "cuba"])]
    fila("suelo (sin Bolivia ni Cuba): clasificador con tope / diseño", f"{suelo.f_tope.min():.2f}–{suelo.f_tope.max():.2f}",
         ", ".join(f"{p} {v:.2f}" for p, v in zip(suelo.pais, suelo.f_tope)))
    fila("suelo: clasificador sin tope (misma población que el diseño) / diseño", f"{suelo.f_bruta.min():.2f}–{suelo.f_bruta.max():.2f}",
         ", ".join(f"{p} {v:.2f}" for p, v in zip(suelo.pais, suelo.f_bruta)))
    fila("suelo: rango de la tasa por diseño (‰)", f"{suelo.tasa_diseno.min():.2f}–{suelo.tasa_diseno.max():.2f}", "")
    fila("ρ clasificador sin tope frente a diseño (20 países)", f"{spearmanr(s.bruta_tweet, s.tasa_diseno)[0]:.2f}", "")

    # 9. ciudades con tasa propia (mapas por círculos)
    ci = pd.read_csv(os.path.join(TAB, "tasas_ciudad.csv"))
    for f, d in ci.groupby("fuente"):
        fila(f"ciudades ({f}) con ≥ 5.000 tuits tras el tope", f"{(d.tweets_A >= 5000).sum()} de {len(d)}",
             f"tuits de esas ciudades: {d[d.tweets_A >= 5000].tweets_A.sum() / d.tweets_A.sum():.1%} del total")

    md = "\n".join(out) + "\n"
    open(os.path.join(TAB, "cifras_paper.md"), "w", encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()
