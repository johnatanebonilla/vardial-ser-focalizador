"""Opción a, paso 0. Tabla por id (sin texto) de las 17.268 filas de la muestra fuera de Colombia.

Entradas (copias de $VH en la carpeta privada $PRIV, que no se distribuye; solo se leen):
  $PRIV/clave.csv                             muestra (pais, estrato, pi, uso)
  $PRIV/ciega.csv                             texto, SOLO para marcar filas fusionadas, retuits con cita y plantillas
  $PRIV/a_lustre/splits_hisp.parquet          oro final (label, fuente = hisp_{unanime,mayoria,revisores_5}, split)
  $PRIV/a_lustre/hisp_{gemma,mistral}_nothink_t*.csv       votos de Gemma y Mistral
  data/human_audit_labels.csv (este repositorio)          auditoría humana (200)

Faltan los votos de Claude ciego (annotation/anotaciones/*_anot.csv), mayoria.csv, seleccion_revisores.csv y
final.csv: no están ni en Lustre ni en local. El voto SF de Claude se deduce así:
  - en filas finales SF, tipo_sf no vacío <=> Claude dijo SF (05_gold.py toma tipo_sf de Claude; se comprueba en
    la auditoría, 58 de 58);
  - en filas unanime/mayoria sin voto SF de Gemma ni de Mistral, Claude no dijo SF (si no, sería "SF solo de
    Claude" y habría ido a revisores, regla de main.tex:122).

Celdas de la segunda fase (las de la auditoría). Se fijan aquí y no se tocan después:
  U_core / U_secondary / U_floor  SF unánime (3 votos SF), estratos E0-S3, por nivel del país (main.tex:216)
  D                               SF discutido revisado (2 votos SF, o SF solo de Claude), estratos E0-S3
  N                               E0 con consenso no SF y ningún voto SF (incluye revisadas sin voto SF visible)
  fuera                           el resto: conserva su etiqueta 0/1
Los marcos se infieren de la composición de la auditoría (E0-S3 en U y D, solo E0 en N, ningún tuit con un
único voto SF de Gemma o Mistral); el script comprueba que cada tuit auditado cae en la celda de su grupo.

Salida: $PRIV/a_correccion/ids.csv (solo ids y etiquetas, sin texto; queda en $PRIV porque se deriva de copias
privadas, como clave.csv y los votos de toda la muestra).
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))                     # raíz del repositorio
PRIV = os.environ.get("PRIV", "/path/to/private")
LUS = os.path.join(PRIV, "a_lustre")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from textos import group_key, normalize_text  # noqa: E402

NIVEL = {"venezuela": "core", "panama": "core", "republica_dominicana": "secondary", "ecuador": "secondary",
         "usa": "secondary"}
ESTR_UD = ["E0", "S1", "S2", "S3"]
FUSION = r"[\r\n]+\s*\d+\t\d{4}-\d{2}-\d{2}"
RETWEETED = r"\bRetweeted\b"


def votos(patron):
    fs = sorted(glob.glob(os.path.join(LUS, patron)))
    return pd.concat([pd.read_csv(f, usecols=["id", "etiqueta"]) for f in fs]).drop_duplicates("id").set_index("id").etiqueta


def main():
    k = pd.read_csv(os.path.join(PRIV, "clave.csv")).set_index("id")
    t = k[["pais", "country", "estrato", "pi", "N_estrato", "n_estrato", "uso", "fila", "predicho"]].copy()
    s = pd.read_parquet(os.path.join(LUS, "splits_hisp.parquet"))
    h = s[s.id.str.startswith("H")].set_index("id")
    t["en_gold"] = t.index.isin(h.index)
    t["label"] = h.label
    t["decision"] = h.fuente.str.replace("hisp_", "", regex=False)
    t["split"] = h.split
    t["claude_sf"] = np.where(t.label == "SF", (h.tipo_sf.fillna("") != "").reindex(t.index), np.nan)
    t["gemma"] = votos("hisp_gemma_nothink_t*.csv")
    t["mistral"] = votos("hisp_mistral_nothink_t*.csv")
    mab = t.mistral.where(t.mistral != "SIN_SER")                    # SIN_SER de Mistral = abstención (04b)
    t["g_sf"], t["m_sf"] = t.gemma == "SF", mab == "SF"

    # exclusiones que se pueden ver en el texto (el texto no sale de esta función)
    c = pd.read_csv(os.path.join(PRIV, "ciega.csv"))
    c = c.drop_duplicates("id").set_index("id").tweet.reindex(t.index).astype(str)
    t["fusion"] = c.str.contains(FUSION)
    t["retweeted"] = c.str.contains(RETWEETED)
    norm = c.map(normalize_text)
    col_gk = set(s.loc[s.id.str.startswith("V"), "group_key"])
    t["plantilla_col"] = norm.map(group_key).isin(col_gk)
    gold_txt = set(h.text.str.lower())
    t["dup_texto"] = ~t.en_gold & norm.str.lower().isin(gold_txt)
    del c, norm
    ex = ~t.en_gold
    t["excl_explicada"] = ex & (t.fusion | t.retweeted | t.plantilla_col | t.dup_texto)
    t["excl_resto"] = ex & ~t.excl_explicada          # SIN_SER, OTRA_LENGUA, DUDOSO y erratas, sin poder separarlos
    t["dudoso_cand"] = t.excl_resto & t.g_sf & t.m_sf  # candidatas a DUDOSO: los dos modelos abiertos dicen SF

    # celdas
    t["nivel"] = t.pais.map(NIVEL).fillna("floor")
    g = t.en_gold
    ud = t.estrato.isin(ESTR_UD)
    U = g & (t.decision == "unanime") & (t.label == "SF") & ud
    rev = g & (t.decision == "revisores_5")
    claude_solo_seguro = ~t.g_sf & ~t.m_sf & mab.notna() & (t.gemma == mab)   # revisada solo puede ser por Claude SF
    D = rev & ud & ((t.g_sf & t.m_sf) | (t.claude_sf == 1) | claude_solo_seguro)
    sin_voto = ~t.g_sf & ~t.m_sf
    N = g & (t.estrato == "E0") & (t.label != "SF") & sin_voto & ~D & (
        t.decision.isin(["unanime", "mayoria"]) | rev)
    t["celda"] = "fuera"
    t.loc[N, "celda"] = "N"
    t.loc[D, "celda"] = "D"
    t.loc[U, "celda"] = "U_" + t.loc[U, "nivel"]
    t.loc[ex, "celda"] = "excluida"
    t["revisada_ambigua"] = rev & ~D & ~N            # revisadas cuyo motivo no se puede saber sin los votos de Claude

    # auditoría
    a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv")).set_index("id")
    t = t.join(a[["id_aud", "grupo", "claude", "consensus", "human"]].rename(columns={"claude": "claude_aud"}))
    esperada = {"sf_consenso": "U", "disputado": "D", "no_sf_consenso_E0": "N"}
    chk = t[t.grupo.notna()]
    ok = chk.apply(lambda r: r.celda.startswith(esperada[r.grupo]) or r.celda == "excluida", axis=1)
    print("Auditoría: tuits en la celda de su grupo:", int(ok.sum()), "de", len(chk))
    print(pd.crosstab(chk.grupo, chk.celda))
    print("Comprobación claude_sf en la auditoría:",
          pd.crosstab(chk.claude_aud == "SF", chk.claude_sf.fillna(-1)).to_dict())
    print("\nCeldas en el oro:\n", pd.crosstab(t.celda, t.estrato))
    print("\nExcluidas: explicadas", int(t.excl_explicada.sum()), "resto", int(t.excl_resto.sum()),
          "candidatas DUDOSO", int(t.dudoso_cand.sum()), "| revisadas ambiguas", int(t.revisada_ambigua.sum()))
    os.makedirs(os.path.join(PRIV, "a_correccion"), exist_ok=True)
    t.drop(columns=["claude_aud"]).to_csv(os.path.join(PRIV, "a_correccion", "ids.csv"))


if __name__ == "__main__":
    main()
