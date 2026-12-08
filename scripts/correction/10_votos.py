"""Opción a, tarea 10. Patrones de voto SF de las tres familias (Claude, Gemma, Mistral).

Tabula los ocho patrones de voto SF / no SF en las 17.268 filas de la muestra y en el conjunto de referencia (oro,
16.070), qué parte del SF final de consenso viene de cada patrón y, en los 200 tuits auditados, cuántos de cada
patrón etiquetan SF los lingüistas. Un patrón se escribe en el orden Claude, Gemma, Mistral, con S = voto SF y
N = cualquier otra etiqueta (SNN = SF solo de Claude).

Qué votos son registros originales y cuáles reconstruidos:
  Gemma, Mistral   registros originales en toda la muestra (salidas hisp_{gemma,mistral}_nothink_t*.csv del clúster;
                   columnas g_sf y m_sf de ids.csv). SIN_SER y OTRA_LENGUA cuentan como voto no SF.
  Claude, auditoría   registro original en los 200 tuits auditados (columna claude de data/human_audit_labels.csv).
  Claude, resto    RECONSTRUIDO. Los votos ciegos de Claude (annotation/anotaciones/*_anot.csv) no se conservaron.
                   Se deduce de la etiqueta final, del tipo de decisión y de la regla de envío a revisores
                   (dos votos SF, o SF solo de Claude, o sin mayoría; nunca SF solo de Gemma o de Mistral):
     tipo_sf       fila final SF: Claude dijo SF si y solo si tipo_sf no está vacío (05_gold.py toma tipo_sf de
                   Claude; columna claude_sf de ids.csv, 00_datos.py);
     sin_revision  fila final no SF decidida sin revisores (unánime o mayoría): Claude no dijo SF, porque con un
                   voto SF de Claude habría ido a revisores;
     revisada_GM   fila revisada con voto SF de Gemma y de Mistral: Claude no dijo SF (si no, sería SF unánime y
                   no se habría revisado);
     revisada_solo fila revisada sin voto SF de Gemma ni de Mistral y con los dos de acuerdo en la etiqueta: había
                   mayoría sin Claude, así que solo pudo revisarse por SF de Claude solo;
     desconocido   no se puede deducir (patrones ?..): filas revisadas con un único voto SF de Gemma o Mistral o sin
                   acuerdo entre los dos, y las 1.198 filas excluidas del oro.
  La reconstrucción se comprueba contra el registro de la auditoría y se informa del resultado. En las tablas de la
  auditoría se usa siempre el registro original de Claude.

Uso: python 10_votos.py
Salidas: out/votos_patrones.csv (muestra, oro, SF final), out/votos_auditoria.csv (200 auditados), out/votos.md
"""
import os

import numpy as np
import pandas as pd

from comun import OUT, REPO, cargar_ids, wilson

PATRONES = ["SSS", "SSN", "SNS", "SNN", "NSS", "NSN", "NNS", "NNN", "?SS", "?SN", "?NS", "?NN"]
LECTURA = {"SSS": "SF unánime", "SSN": "Claude y Gemma", "SNS": "Claude y Mistral", "SNN": "solo Claude",
           "NSS": "Gemma y Mistral", "NSN": "solo Gemma", "NNS": "solo Mistral", "NNN": "ningún voto SF",
           "?SS": "Gemma y Mistral, Claude desconocido", "?SN": "Gemma, Claude desconocido",
           "?NS": "Mistral, Claude desconocido", "?NN": "ni Gemma ni Mistral, Claude desconocido"}


def voto_claude(t):
    """Voto SF de Claude reconstruido: (voto 'S' / 'N' / '?', origen)."""
    c = pd.Series("?", index=t.index)
    o = pd.Series("desconocido", index=t.index)
    oro = t.en_gold.astype(bool)
    sf = t.label == "SF"
    m = oro & sf
    c[m] = np.where(t.claude_sf[m].astype(str) == "True", "S", "N"); o[m] = "tipo_sf"
    m = oro & ~sf & t.decision.isin(["unanime", "mayoria"])
    c[m] = "N"; o[m] = "sin_revision"
    rev = oro & ~sf & (t.decision == "revisores_5")
    m = rev & t.g_sf & t.m_sf
    c[m] = "N"; o[m] = "revisada_GM"
    mab = t.mistral.where(t.mistral != "SIN_SER")                    # SIN_SER de Mistral = abstención (04b)
    m = rev & ~t.g_sf & ~t.m_sf & mab.notna() & (t.gemma == mab)
    c[m] = "S"; o[m] = "revisada_solo"
    return c, o


def patron(c, g, m):
    return c + np.where(g, "S", "N") + np.where(m, "S", "N")


def main():
    t = cargar_ids()
    t["g_sf"], t["m_sf"] = t.g_sf.astype(bool), t.m_sf.astype(bool)
    oro = t.en_gold.astype(bool)
    sf = oro & (t.label == "SF")
    # coherencia de los registros de Gemma y Mistral con el tipo de decisión (la regla de envío a revisores)
    assert not ((t.decision == "unanime") & ~sf & (t.g_sf | t.m_sf)).any()
    assert not ((t.decision == "mayoria") & ((t.g_sf & t.m_sf) | sf)).any()
    c, o = voto_claude(t)
    t["patron"] = patron(c, t.g_sf, t.m_sf)
    sss_ud = int(((t.patron == "SSS") & t.estrato.isin(["E0", "S1", "S2", "S3"])).sum())

    # auditoría: registro original de los tres votos
    a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv")).set_index("id")
    assert (a.gemma_nothink == t.gemma.reindex(a.index)).all() and (a.mistral_nothink == t.mistral.reindex(a.index)).all()
    a["patron"] = patron(pd.Series(np.where(a.claude == "SF", "S", "N"), index=a.index), a.gemma_nothink == "SF",
                         a.mistral_nothink == "SF")
    a["rec"], a["origen"] = c.reindex(a.index), o.reindex(a.index)
    a["nivel"] = t.nivel.reindex(a.index)
    con = a[a.rec != "?"]
    acierto = int((con.rec == np.where(con.claude == "SF", "S", "N")).sum())
    chk = pd.crosstab(a.origen, [a.rec, np.where(a.claude == "SF", "registro S", "registro N")])

    # tabla principal
    filas = []
    for p in PATRONES:
        m = t.patron == p
        x = a[a.patron == p] if "?" not in p else a.iloc[0:0]
        filas.append({"patron": p, "lectura": LECTURA[p], "muestra": int(m.sum()), "oro": int((m & oro).sum()),
                      "excluidas": int((m & ~oro).sum()), "sf_final": int((m & sf).sum()),
                      "cuota_sf_final": (m & sf).sum() / sf.sum(),
                      "tasa_sf_en_oro": (m & sf).sum() / max((m & oro).sum(), 1),
                      "auditados": len(x), "auditados_consenso_sf": int((x.consensus == "SF").sum()),
                      "auditados_humano_sf": int((x.human == "SF").sum())})
    res = pd.DataFrame(filas)
    assert res.muestra.sum() == len(t) and res.oro.sum() == oro.sum() and res.sf_final.sum() == sf.sum()
    assert res.auditados.sum() == len(a)
    res.to_csv(os.path.join(OUT, "votos_patrones.csv"), index=False)

    # auditoría por patrón y nivel
    au = []
    for p in PATRONES[:8]:
        x = a[a.patron == p]
        f = {"patron": p, "lectura": LECTURA[p], "auditados": len(x), "en_oro": int(t.en_gold.reindex(x.index).sum()),
             "consenso_sf": int((x.consensus == "SF").sum()), "humano_sf": int((x.human == "SF").sum())}
        for nv in ["core", "secondary", "floor"]:
            f[f"n_{nv}"] = int((x.nivel == nv).sum())
            f[f"humano_sf_{nv}"] = int(((x.nivel == nv) & (x.human == "SF")).sum())
        for gr in ["sf_consenso", "disputado", "no_sf_consenso_E0"]:
            f[f"grupo_{gr}"] = int((x.grupo == gr).sum())
        au.append(f)
    au = pd.DataFrame(au)
    au.to_csv(os.path.join(OUT, "votos_auditoria.csv"), index=False)

    # SF final por número de votos SF (solo con voto de Claude reconstruido; en SF final siempre lo está)
    nv = (c[sf] == "S").astype(int) + t.g_sf[sf].astype(int) + t.m_sf[sf].astype(int)
    por_votos = nv.value_counts().reindex([3, 2, 1, 0], fill_value=0)
    dec = pd.crosstab(t.patron[sf], t.decision[sf]).reindex(PATRONES, fill_value=0)

    L = ["## Tarea 10. Patrones de voto SF de las tres familias\n",
         "Patrón en el orden Claude, Gemma, Mistral (S = voto SF, N = otra etiqueta, ? = voto de Claude que no se "
         "puede reconstruir). Los votos de Gemma y de Mistral son registros originales en toda la muestra. El de "
         "Claude es un registro original solo en los 200 tuits auditados, y en el resto está reconstruido a partir "
         "de la etiqueta final, el tipo de decisión y la regla de envío a revisores (cabecera de `10_votos.py`).\n",
         "### Origen del voto de Claude\n",
         "| origen | filas | voto S | voto N | en la auditoría | coincide con el registro |", "|---|---|---|---|---|---|"]
    for origen in ["tipo_sf", "sin_revision", "revisada_GM", "revisada_solo", "desconocido"]:
        m = o == origen
        x = a[a.origen == origen]
        ok = "—" if origen == "desconocido" else f"{int((x.rec == np.where(x.claude == 'SF', 'S', 'N')).sum())}/{len(x)}"
        L.append(f"| {origen} | {int(m.sum()):,} | {int((m & (c == 'S')).sum()):,} | {int((m & (c == 'N')).sum()):,} | "
                 f"{len(x)} | {ok} |")
    L += ["", f"El voto reconstruido coincide con el registro en {acierto} de los {len(con)} tuits auditados en los "
          f"que se puede reconstruir ({len(a) - len(con)} auditados quedan sin reconstruir: "
          f"{int((~t.en_gold.reindex(a.index).astype(bool)).sum())} excluidos del oro y el resto revisados sin "
          f"motivo deducible). Desconocido en el oro: {int(((o == 'desconocido') & oro).sum()):,} filas; fuera del "
          f"oro: {int(((o == 'desconocido') & ~oro).sum()):,}.\n",
          "### Patrones en la muestra y en el conjunto de referencia\n",
          f"*SF final*: filas del patrón con etiqueta final SF de consenso (total {int(sf.sum()):,}). *cuota*: parte "
          "del SF final que viene del patrón. *SF / oro*: parte de las filas del patrón en el oro que acaban SF.\n",
          "| patrón | lectura | muestra (17.268) | oro (16.070) | excluidas | SF final | cuota del SF final | SF / oro |",
          "|---|---|---|---|---|---|---|---|"]
    for r in res.itertuples():
        L.append(f"| {r.patron} | {r.lectura} | {r.muestra:,} | {r.oro:,} | {r.excluidas:,} | {r.sf_final:,} | "
                 f"{r.cuota_sf_final:.3f} | {r.tasa_sf_en_oro:.2f} |")
    L += [f"| total | | {res.muestra.sum():,} | {res.oro.sum():,} | {res.excluidas.sum():,} | {res.sf_final.sum():,} | "
          "1.000 | |", "",
          "SF final por número de votos SF de las tres familias: " +
          ", ".join(f"{k} votos {int(v):,} ({v / sf.sum():.1%})" for k, v in por_votos.items()) +
          ". Por tipo de decisión: " +
          ", ".join(f"{k} {int(v):,}" for k, v in t.decision[sf].value_counts().items()) +
          f". De los {int((t.patron == 'SSS').sum()):,} SF unánimes del oro, {sss_ud:,} están en los estratos E0–S3 "
          "(las celdas U de la auditoría) y el resto en otro estrato.\n",
          "### Patrones en los 200 tuits auditados (los tres votos son registros originales)\n",
          "*humano SF*: tuits del patrón que los lingüistas etiquetan SF, con Wilson 95 %.\n",
          "| patrón | lectura | auditados | consenso SF | humano SF | núcleo | secundario | piso |",
          "|---|---|---|---|---|---|---|---|"]
    for r in au.itertuples():
        lo, hi = wilson(r.humano_sf, r.auditados)
        hs = f"{r.humano_sf}/{r.auditados} = {r.humano_sf / r.auditados:.2f} [{lo:.2f}, {hi:.2f}]" if r.auditados else "—"
        L.append(f"| {r.patron} | {r.lectura} | {r.auditados} | {r.consenso_sf} | {hs} | "
                 f"{r.humano_sf_core}/{r.n_core} | {r.humano_sf_secondary}/{r.n_secondary} | "
                 f"{r.humano_sf_floor}/{r.n_floor} |")
    L += [f"| total | | {au.auditados.sum()} | {au.consenso_sf.sum()} | {au.humano_sf.sum()}/{au.auditados.sum()} | "
          f"{au.humano_sf_core.sum()}/{au.n_core.sum()} | {au.humano_sf_secondary.sum()}/{au.n_secondary.sum()} | "
          f"{au.humano_sf_floor.sum()}/{au.n_floor.sum()} |", "",
          "Comprobación de la reconstrucción en la auditoría (origen × voto reconstruido y registro):\n",
          chk.to_markdown(), "", "SF final por patrón y tipo de decisión:\n", dec[dec.sum(1) > 0].to_markdown(), ""]
    open(os.path.join(OUT, "votos.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
