import glob
import os
import sys

import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(AQUI))
PRIV = os.environ.get("PRIV", "/path/to/private")
LUS = os.path.join(PRIV, "a_lustre")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from textos import group_key, normalize_text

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
    mab = t.mistral.where(t.mistral != "SIN_SER")
    t["g_sf"], t["m_sf"] = t.gemma == "SF", mab == "SF"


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
    t["excl_resto"] = ex & ~t.excl_explicada
    t["dudoso_cand"] = t.excl_resto & t.g_sf & t.m_sf


    t["nivel"] = t.pais.map(NIVEL).fillna("floor")
    g = t.en_gold
    ud = t.estrato.isin(ESTR_UD)
    U = g & (t.decision == "unanime") & (t.label == "SF") & ud
    rev = g & (t.decision == "revisores_5")
    claude_solo_seguro = ~t.g_sf & ~t.m_sf & mab.notna() & (t.gemma == mab)
    D = rev & ud & ((t.g_sf & t.m_sf) | (t.claude_sf == 1) | claude_solo_seguro)
    sin_voto = ~t.g_sf & ~t.m_sf
    N = g & (t.estrato == "E0") & (t.label != "SF") & sin_voto & ~D & (
        t.decision.isin(["unanime", "mayoria"]) | rev)
    t["celda"] = "fuera"
    t.loc[N, "celda"] = "N"
    t.loc[D, "celda"] = "D"
    t.loc[U, "celda"] = "U_" + t.loc[U, "nivel"]
    t.loc[ex, "celda"] = "excluida"
    t["revisada_ambigua"] = rev & ~D & ~N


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
