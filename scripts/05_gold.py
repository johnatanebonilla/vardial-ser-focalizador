"""E5. Gold hisp y splits.

Une el gold v2 de Colombia (data_2026/splits_v2.parquet: goldstandard_v2.xlsx con sus splits)
con el consenso nuevo de los 20 países:
  - filas sin revisores: mayoría de 3 familias (Claude ciego, Gemma, Mistral; SIN_SER de
    Mistral = abstención), ya calculada en annotation/consenso/mayoria.csv (04b_acuerdo.py);
  - filas de annotation/consenso/seleccion_revisores.csv: mayoría de 5 votos (los 3 + R-CL +
    R-SOC); el empate pasa a DUDOSO.
Fuera del gold: SIN_SER, OTRA_LENGUA, DUDOSO, erratas (aclaración 11: algún anotador Claude
invoca la errata con '(11)' o 'eliminar'), filas fusionadas de tweet_hisp y retuits con cita.

Splits: Colombia conserva los splits de v2 (si no, el modelo v2 se evaluaría sobre su propio
train). En los 20 países, la mitad 'validacion' de la muestra forma test_geo y el resto se
parte 70/15/15 con StratifiedGroupKFold estratificado por país × etiqueta y agrupado por
plantilla (group_key), como en src/data.py. Las filas hisp cuya plantilla ya está en el gold
v2 se quitan, para que ninguna plantilla cruce splits.

Uso:  python scripts/05_gold.py
Salidas: data/gold/gold_hisp.parquet, data/gold/splits_hisp.parquet, results/eval/informe_gold_hisp.md,
         annotation/consenso/final.csv
"""
import glob
import os
import re

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from textos import group_key, normalize_text

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS_V2 = os.path.join(os.path.dirname(BASE), "data_2026", "splits_v2.parquet")
AN = os.path.join(BASE, "annotation")
LABELS = ["COP", "EC", "SF", "SH"]
LABEL2ID = {l: i for i, l in enumerate(LABELS)}
SEED = 42

FUSION = re.compile(r"[\r\n]+\s*\d+\t\d{4}-\d{2}-\d{2}")
RETWEETED = re.compile(r"\bRetweeted\b")
ERRATA = re.compile(r"errata.*(?:\(11\)|eliminar)|(?:\(11\)|eliminar).*errata", re.I)


def mayoria(votos):
    v = pd.Series([x for x in votos if isinstance(x, str)])
    if v.empty:
        return "DUDOSO"
    c = v.value_counts()
    return c.index[0] if (len(c) == 1 or c.iloc[0] > c.iloc[1]) else "DUDOSO"


def anot(patron):
    fs = glob.glob(patron)
    return pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in fs]).set_index("id") if fs else None


def consenso_hisp():
    t = pd.read_csv(os.path.join(AN, "consenso", "mayoria.csv"), dtype=str, keep_default_na=False).set_index("id")
    t = t.replace("", None)
    clave = pd.read_csv(os.path.join(AN, "muestra", "clave.csv"), dtype=str).set_index("id")
    ciega = pd.read_csv(os.path.join(AN, "muestra", "ciega.csv"), dtype=str).set_index("id")
    cl = anot(os.path.join(AN, "anotaciones", "*_anot.csv"))
    sel = set(pd.read_csv(os.path.join(AN, "consenso", "seleccion_revisores.csv")).id)
    rcl = anot(os.path.join(AN, "revisores", "lote_*_cl.csv"))
    rsoc = anot(os.path.join(AN, "revisores", "lote_*_soc.csv"))
    faltan = sel - set(rcl.index) if rcl is not None else sel
    faltan |= sel - set(rsoc.index) if rsoc is not None else sel
    if faltan:
        raise SystemExit(f"faltan anotaciones de revisores para {len(faltan)} filas")

    t["r_cl"] = rcl.etiqueta.reindex(t.index)
    t["r_soc"] = rsoc.etiqueta.reindex(t.index)
    t["etiqueta"] = t.mayoria.fillna("DUDOSO")
    t["decision"] = t.tipo
    s = t.index.isin(sel)
    t.loc[s, "etiqueta"] = t.loc[s, ["claude", "gemma_nothink", "mistral_abst", "r_cl", "r_soc"]].apply(
        lambda r: mayoria(r.tolist()), axis=1)
    t.loc[s, "decision"] = "revisores_5"

    notas = (cl.regla_guia + " " + cl.nota).reindex(t.index).fillna("")
    for r in (rcl, rsoc):
        notas = notas + " " + (r.regla_guia + " " + r.nota).reindex(t.index).fillna("")
    t["errata"] = notas.str.contains(ERRATA)
    t["tipo_sf"] = cl.tipo_sf.reindex(t.index).where(t.etiqueta == "SF", "")
    t["tweet"] = ciega.tweet.reindex(t.index)
    t["fusion"] = t.tweet.str.contains(FUSION)
    t["retweeted"] = t.tweet.str.contains(RETWEETED)
    return t.join(clave[["country", "city", "user_id", "fecha", "pi", "uso"]])


def make_splits(df, seed=SEED):
    """70/15/15 por país × etiqueta, agrupado por plantilla; 'validacion' → test_geo."""
    geo = df.group_key.isin(set(df.loc[df.uso == "validacion", "group_key"]))
    reservado, df = df[geo], df[~geo].reset_index(drop=True)
    estr = (df.pais + "_" + df.label).values
    rest_idx, test_idx = next(StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=seed)
                              .split(df, estr, df.group_key.values))
    rest = df.iloc[rest_idx]
    tr, va = next(StratifiedGroupKFold(n_splits=6, shuffle=True, random_state=seed)
                  .split(rest, estr[rest_idx], rest.group_key.values))
    df["split"] = "train"
    df.iloc[rest_idx[va], df.columns.get_loc("split")] = "val"
    df.iloc[test_idx, df.columns.get_loc("split")] = "test"
    out = pd.concat([df, reservado.assign(split="test_geo")], ignore_index=True)
    cruces = out.groupby("group_key").split.nunique()
    assert (cruces <= 1).all(), f"{(cruces > 1).sum()} plantillas cruzan splits"
    return out


def main():
    md = ["# Gold hisp (E5)\n"]
    t = consenso_hisp()
    t[["etiqueta", "decision", "errata", "fusion", "retweeted"]].to_csv(
        os.path.join(AN, "consenso", "final.csv"))            # etiqueta final de las 17.268 (para 07_agregar.py)
    md.append("## Consenso de los 20 países\n\nDecisión:\n\n```\n" + t.decision.value_counts().to_string() +
              "\n```\n\nEtiqueta final antes de filtrar:\n\n```\n" + t.etiqueta.value_counts().to_string() + "\n```")
    fuera = {"etiqueta fuera de las 4 clases": ~t.etiqueta.isin(LABELS), "errata (aclaración 11)": t.errata,
             "fila fusionada": t.fusion, "retuit con cita": t.retweeted}
    filtro = pd.Series(False, index=t.index)
    md.append("\nExcluidas (cada criterio cuenta sobre las que siguen dentro):\n")
    for k, m in fuera.items():
        md.append(f"- {k}: {int((m & ~filtro).sum())}")
        filtro |= m
    h = t[~filtro].reset_index()
    hisp = pd.DataFrame({"id": h.id, "tweet": h.tweet, "label": h.etiqueta, "pais": h.country,
                         "ciudad": h.city, "user_id": h.user_id, "fecha": h.fecha, "estrato": h.estrato,
                         "pi": h.pi.astype(float), "uso": h.uso, "tipo_sf": h.tipo_sf,
                         "fuente": "hisp_" + h.decision})

    v2 = pd.read_parquet(SPLITS_V2)
    col = pd.DataFrame({"id": [f"V{i:05d}" for i in range(len(v2))], "tweet": v2.tweet, "text": v2.text,
                        "group_key": v2.group_key, "label": v2.label, "pais": "Colombia", "ciudad": v2.ciudad,
                        "user_id": v2.user_id, "fecha": v2.fecha, "estrato": "", "pi": float("nan"),
                        "uso": v2.uso_v2, "tipo_sf": v2.tipo_sf, "fuente": "v2_" + v2.fuente, "split": v2.split})
    hisp["text"] = hisp.tweet.map(normalize_text)
    hisp["group_key"] = hisp.text.map(group_key)
    n0 = len(hisp)
    hisp = hisp[~hisp.group_key.isin(set(col.group_key))]
    hisp = hisp[~hisp.text.str.lower().duplicated()]
    md.append(f"\nGold v2 de Colombia: {len(col)} filas, con sus splits. Filas hisp quitadas por plantilla "
              f"del gold v2 o texto duplicado: {n0 - len(hisp)}.\n")

    s = pd.concat([col, make_splits(hisp.reset_index(drop=True))], ignore_index=True)
    s["label_id"] = s.label.map(LABEL2ID)
    cruces = s.groupby("group_key").split.nunique()
    assert (cruces <= 1).all(), f"{(cruces > 1).sum()} plantillas cruzan splits"
    g = s.drop(columns="split")
    os.makedirs(os.path.join(BASE, "data", "gold"), exist_ok=True)
    g.to_parquet(os.path.join(BASE, "data", "gold", "gold_hisp.parquet"), index=False)
    s.to_parquet(os.path.join(BASE, "data", "gold", "splits_hisp.parquet"), index=False)
    md.append("## Gold por país y clase\n\n" + pd.crosstab(g.pais, g.label, margins=True).to_markdown())
    md.append("\n## Splits\n\n" + pd.crosstab(s.split, s.label, margins=True).to_markdown())
    md.append("\n## Train por país y clase\n\n" + pd.crosstab(s[s.split == "train"].pais, s[s.split == "train"].label).to_markdown())
    os.makedirs(os.path.join(BASE, "results", "eval"), exist_ok=True)
    with open(os.path.join(BASE, "results", "eval", "informe_gold_hisp.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
