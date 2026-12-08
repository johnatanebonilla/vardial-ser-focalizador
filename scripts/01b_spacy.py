"""E1b. Extracción, paso GPU: spaCy es_dep_news_trf resuelve las formas ambiguas.

Para los candidatos con via="ambiguo" (solo fue/fui/fuera/era/son/seria...) se guarda,
por cada token ambiguo, forma/lema/POS/siguiente (u<NNNN>_amb.parquet), y el tweet entra
si algún token cumple es_ser(). Solo se miran los tokens ambiguos, así que un infinitivo
"ser" en el mismo tweet no lo hace entrar.

El lematizador de es_dep_news_trf 3.8 da lemas basura a formas de ser (eras -> erar,
fuiste -> fuistir) aunque las etiqueta AUX; de ahí la regla con POS (28/32 en casos
difíciles frente a 9/20 solo con el lema). Con --solo-reglas se recalcula la decisión
desde _amb.parquet, en CPU, sin volver a pasar spaCy.

Uso:  $PY scripts/01b_spacy.py --fuente hisp --tareas 16 --tarea 3 [--solo-reglas]
Salidas: data/extraccion/<fuente>/u<NNNN>_amb.parquet (fila, analisis de los ambiguos)
         data/extraccion/<fuente>/u<NNNN>_ser.parquet (subcorpus final de la unidad)
         data/extraccion/<fuente>/u<NNNN>_ser.json    (ambiguos que entran, por país)
"""
import argparse
import glob
import json
import os
import time
from collections import Counter, defaultdict

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from config import AMBIGUAS, EXTRACCION, SPACY_MODEL

AMB = set(AMBIGUAS)
BATCH = 512


def es_ser(forma, lema, pos, sig):
    """Decide si un token ambiguo es ser. Errar por exceso solo infla el denominador;
    errar por defecto puede quitar SF (se fue fue a dormir), así que lema ser siempre entra."""
    if lema == "ser":
        return True
    if pos == "AUX":                       # cópula/pasiva con lema roto, o "fui criado"
        return lema != "ir" or sig not in ("a", "al")
    return False                           # VERB ir, ADV/NOUN fuera, son, era...


def analizar(nlp, textos):
    """Por tweet: 'forma/lema/pos/siguiente' de cada token ambiguo, separados por ';'."""
    out = []
    for doc in nlp.pipe(textos, batch_size=BATCH):
        toks = []
        for w in doc:
            f = w.text.lower()
            if f in AMB:
                sig = doc[w.i + 1].text.lower() if w.i + 1 < len(doc) else ""
                toks.append("/".join([f, w.lemma_.lower(), w.pos_, sig.replace("/", "").replace(";", "")]))
        out.append(";".join(toks))
    return out


def decidir(analisis):
    """Formas ambiguas que es_ser() acepta, a partir de la cadena de analizar()."""
    hits = []
    for tok in filter(None, analisis.split(";")):
        forma, lema, pos, sig = (tok.split("/") + ["", "", "", ""])[:4]
        if es_ser(forma, lema, pos, sig):
            hits.append(forma)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuente", choices=["hisp", "col"], required=True)
    ap.add_argument("--tareas", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_COUNT", 1)))
    ap.add_argument("--tarea", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_ID", 0)))
    ap.add_argument("--solo-reglas", action="store_true", help="recalcula desde _amb.parquet, sin GPU")
    a = ap.parse_args()

    src = os.path.join(EXTRACCION, a.fuente)
    unidades = sorted(glob.glob(os.path.join(src, "u[0-9][0-9][0-9][0-9].parquet")))
    mias = [p for p in unidades if int(os.path.basename(p)[1:5]) % a.tareas == a.tarea]
    if a.solo_reglas:
        pendientes = mias
    else:
        pendientes = [p for p in mias if not os.path.exists(p.replace(".parquet", "_amb.parquet"))]
    print(f"tarea {a.tarea}/{a.tareas}: {len(mias)} unidades, {len(pendientes)} a procesar", flush=True)
    if not pendientes:
        return

    nlp = None
    if not a.solo_reglas:
        import spacy
        print("gpu:", spacy.require_gpu(), flush=True)
        nlp = spacy.load(SPACY_MODEL, disable=["parser", "ner"])   # el parser no cambia lema ni POS

    for p in pendientes:
        t0 = time.time()
        t = pq.read_table(p)
        amb_mask = pc.equal(t["via"], "ambiguo")
        directos = t.filter(pc.invert(amb_mask))
        amb = t.filter(amb_mask)
        amb_path = p.replace(".parquet", "_amb.parquet")
        if a.solo_reglas:
            analisis = pq.read_table(amb_path, columns=["analisis"])["analisis"].to_pylist()
        else:
            analisis = analizar(nlp, amb["tweet"].to_pylist())
            pq.write_table(pa.table({"fila": amb["fila"], "analisis": pa.array(analisis, pa.string())}),
                           amb_path, compression="zstd")
        hits = [decidir(x) for x in analisis]
        amb_ser = amb.filter(pa.array([bool(h) for h in hits]))
        amb_ser = amb_ser.set_column(amb_ser.schema.get_field_index("formas_ser"), "formas_ser",
                                     pa.array([",".join(h) for h in hits if h], pa.string()))
        final = pa.concat_tables([directos, amb_ser]).sort_by("fila")

        stats = defaultdict(Counter)
        for c in amb_ser["country"].to_pylist():
            stats[c]["ambiguo_ser"] += 1
        tmp = p.replace(".parquet", "_ser.parquet.tmp")
        pq.write_table(final, tmp, compression="zstd")
        os.replace(tmp, p.replace(".parquet", "_ser.parquet"))
        seg = time.time() - t0
        res = {"unidad": os.path.basename(p), "ambiguos": amb.num_rows, "ambiguo_ser": amb_ser.num_rows,
               "ser": final.num_rows, "segundos": round(seg, 1),
               "tweets_s": round(amb.num_rows / seg, 1) if seg else None,
               "por_pais": {c: dict(v) for c, v in stats.items()}}
        if a.solo_reglas:   # conserva el tiempo de GPU de la pasada original
            viejo = p.replace(".parquet", "_ser.json")
            if os.path.exists(viejo):
                v = json.load(open(viejo))
                res["segundos"], res["tweets_s"] = v.get("segundos"), v.get("tweets_s")
        json.dump(res, open(p.replace(".parquet", "_ser.json"), "w"), ensure_ascii=False, indent=1)
        print(json.dumps({k: v for k, v in res.items() if k != "por_pais"}), flush=True)


if __name__ == "__main__":
    main()
