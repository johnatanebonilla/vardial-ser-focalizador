"""E4c. Auditoría humana fuera de Colombia (Plan D): evalúa las 200 etiquetas de la anotadora.

Entrada: annotation/auditoria/auditoria_200.xlsx (hoja 'auditoria': id, tuit, etiqueta, nota), rellenado por la
anotadora, y annotation/auditoria/clave_auditoria.csv (composición del lote y votos de cada familia).

Calcula:
  - acuerdo y κ de Cohen humano–consenso final, global y por grupo (disputado / sf_consenso / no_sf_consenso_E0);
  - en los disputados, con quién coincide la persona: Claude o Gemma+Mistral (sentido del sesgo de familia);
  - precisión humana de los SF de consenso y de los no SF de consenso del estrato E0;
  - con la auditoría como referencia, P y R de SF de v2 y de hisp en esos 200 (sin ponderar; es un lote estratificado).

Uso:  python scripts/04c_auditoria.py
Salida: results/eval/auditoria_humana.md
"""
import os
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(BASE, "annotation", "auditoria")
TR = os.path.join(BASE, "results", "eval", "train_hisp")
LABELS = ["COP", "EC", "SF", "SH"]


def main():
    archivo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AUD, "auditoria_200.xlsx")
    h = pd.read_excel(archivo, sheet_name="auditoria")
    h = h.rename(columns={"id": "id_aud", "etiqueta": "humana"})
    k = pd.read_csv(os.path.join(AUD, "clave_auditoria.csv"))
    d = k.merge(h[["id_aud", "humana", "nota"]], on="id_aud")
    d["humana"] = d.humana.astype(str).str.strip().str.upper()
    hechas = d[d.humana.isin(LABELS + ["SIN_SER", "OTRA_LENGUA"])]
    md = [f"# Auditoría humana fuera de Colombia\n", f"Etiquetados: {len(hechas)} de {len(d)}.\n"]
    v = hechas[hechas.humana.isin(LABELS) & hechas.etiqueta.isin(LABELS)]
    md += ["## Acuerdo humano–consenso final\n",
           f"- Global: acuerdo {(v.humana == v.etiqueta).mean():.3f}, κ = {cohen_kappa_score(v.humana, v.etiqueta):.3f} (n = {len(v)}).",
           f"- SF binario: κ = {cohen_kappa_score(v.humana == 'SF', v.etiqueta == 'SF'):.3f}."]
    for g, gg in v.groupby("grupo"):
        md.append(f"- {g}: acuerdo {(gg.humana == gg.etiqueta).mean():.3f} (n = {len(gg)}).")
    md += ["", "Matriz (filas: humana; columnas: consenso):\n", pd.crosstab(v.humana, v.etiqueta).to_markdown(), ""]
    disp = hechas[hechas.grupo == "disputado"]
    con_claude = (disp.humana == disp.claude).mean()
    con_abiertos = ((disp.humana == disp.gemma_nothink) | (disp.humana == disp.mistral_nothink)).mean()
    sf_h = (disp.humana == "SF").mean()
    md += ["## Disputados: ¿con quién coincide la persona?\n",
           f"- Coincide con Claude en el {100 * con_claude:.0f} %; con Gemma o Mistral en el {100 * con_abiertos:.0f} %.",
           f"- La persona ve SF en el {100 * sf_h:.0f} % de los disputados (Claude en el {100 * (disp.claude == 'SF').mean():.0f} %; "
           f"Gemma y Mistral en el {100 * ((disp.gemma_nothink == 'SF') & (disp.mistral_nothink == 'SF')).mean():.0f} %).\n"]
    sfc = hechas[hechas.grupo == "sf_consenso"]; nsf = hechas[hechas.grupo == "no_sf_consenso_E0"]
    md += ["## Precisión de los grupos de consenso\n",
           f"- SF de consenso: la persona confirma SF en el {100 * (sfc.humana == 'SF').mean():.0f} % (n = {len(sfc)}).",
           f"- No SF de consenso (estrato E0): la persona confirma no SF en el {100 * (nsf.humana != 'SF').mean():.0f} % (n = {len(nsf)}).\n"]
    # modelos frente a la referencia humana (sin ponderar)
    filas = []
    for tag, f in (("v2", "pred_v2.parquet"), ("hisp (seed 42)", "pred_robertuito_seed42.parquet")):
        p = pd.read_parquet(os.path.join(TR, f)).set_index("id")
        m = hechas[hechas.id.isin(p.index)].assign(pred=lambda x: p.loc[x.id, "pred"].values)
        y, q = m.humana == "SF", m.pred == "SF"
        P = (y & q).sum() / max(q.sum(), 1); R = (y & q).sum() / max(y.sum(), 1)
        filas.append({"modelo": tag, "n": len(m), "P_SF": P, "R_SF": R, "F1_SF": 2 * P * R / max(P + R, 1e-9)})
    md += ["## Modelos frente a la referencia humana (lote estratificado, sin ponderar)\n",
           pd.DataFrame(filas).round(3).to_markdown(index=False), ""]
    # SF de consenso por nivel de país
    NIVEL = {"venezuela": "core", "panama": "core", "republica_dominicana": "secondary", "ecuador": "secondary", "usa": "secondary"}
    hechas = hechas.assign(nivel=hechas.pais.map(NIVEL).fillna("floor"))
    md += ["## Por nivel de país\n", "| grupo | nivel | n | humana SF | consenso SF |", "|---|---|---|---|---|"]
    for (g, n), gg in hechas.groupby(["grupo", "nivel"]):
        md.append(f"| {g} | {n} | {len(gg)} | {(gg.humana == 'SF').sum()} | {(gg.etiqueta == 'SF').sum()} |")
    md.append("")
    # notas de la anotadora
    notas = hechas[hechas.nota.notna() & (hechas.nota.astype(str).str.strip() != "")]
    md += ["## Notas de la anotadora\n", f"- Tuits con nota: {len(notas)}; mencionan errata: "
           f"{notas.nota.astype(str).str.contains('errat', case=False).sum()}.", "",
           "| id | grupo | humana | consenso | nota |", "|---|---|---|---|---|"]
    md += [f"| {r.id_aud} | {r.grupo} | {r.humana} | {r.etiqueta} | {str(r.nota).replace('|', '/')} |" for r in notas.itertuples()]
    # relectura a ciegas de Claude
    rev = os.path.join(AUD, "auditoria_200_claude_rev.csv")
    if os.path.exists(rev):
        c = pd.read_csv(rev)[["id_aud", "claude_rev"]]
        m = hechas.merge(c, on="id_aud")
        m = m[m.humana.isin(LABELS) & m.claude_rev.isin(LABELS)]
        sfc2 = m[m.grupo == "sf_consenso"]
        md += ["", "## Relectura a ciegas de Claude frente a la anotadora\n",
               f"- Acuerdo {(m.humana == m.claude_rev).mean():.3f}, κ = {cohen_kappa_score(m.humana, m.claude_rev):.3f} (n = {len(m)}).",
               f"- SF de consenso: la anotadora confirma {(sfc2.humana == 'SF').sum()} de {len(sfc2)}; la relectura de Claude, "
               f"{(sfc2.claude_rev == 'SF').sum()}; coinciden en {(sfc2.humana == sfc2.claude_rev).sum()}.", ""]
    open(os.path.join(BASE, "results", "eval", "auditoria_humana.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
