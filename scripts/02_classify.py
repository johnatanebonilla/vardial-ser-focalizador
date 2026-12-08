"""E2/E7. Clasifica el subcorpus ser de un país con un modelo (v2 colombiano o hisp).

Adapta src/classify_corpus.py: mismo orden por longitud, mismo id2label desde la config
del modelo, mismo preprocesado (preprocess_tweet si seleccion.json lo pide). Lee y
escribe parquet, por lotes, sin xlsx ni TSV.

Uso:  $PY scripts/02_classify.py --modelo models/ser_foc_classifier_v2 --tag v2 --tarea 3
      (--tarea = índice en la lista ordenada de data/ser/hisp/*.parquet, para el array)
Salidas: data/labeled/<tag>/<fuente>/<pais>.parquet  (metadatos + label, prob_max, p_*)
         out/clasif_<tag>_<fuente>/<pais>.json        (conteos por etiqueta y sanity check)
"""
import argparse
import glob
import json
import os
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from config import LABELED, OUT, SER, VH
from preprocess import preprocess_tweet
from textos import normalize_text

MAX_LEN = 64          # el de src/train.py
BATCH = 1024
LOTE = 200_000        # filas leídas del parquet por vuelta
DEV = "cuda" if torch.cuda.is_available() else "cpu"

SANITY = [  # las de src/evaluate.py
    ("Me estoy es muriendo", "SF"),
    ("Ya me da es risa", "SF"),
    ("Si me cai es porque estaba caminando", "EC"),
    ("Si no te hablo es porque siento que te molesto", "EC"),
    ("Lo que yo quiero es estar contigo", "SH"),
    ("Lo unico que sobra es la ropa", "SH"),
    ("La vida es dura", "COP"),
    ("Ese momento es muy triste", "COP"),
]


def load_model(model_dir):
    tok = AutoTokenizer.from_pretrained(model_dir)
    model = AutoModelForSequenceClassification.from_pretrained(model_dir).to(DEV).eval()
    # El orden de clases SIEMPRE sale de la config del modelo. Hardcodearlo fue el bug de 2025.
    id2label = {int(k): v for k, v in model.config.id2label.items()}
    labels = [id2label[i] for i in range(len(id2label))]
    sel = os.path.join(model_dir, "seleccion.json")
    use_pysent = json.load(open(sel))["usar_pysentimiento_preprocess"] if os.path.exists(sel) else False
    return tok, model, labels, use_pysent


def classify(texts, tok, model, use_pysent=True):
    """Devuelve probs (n, clases), ordenando por longitud para reducir padding.
    RoBERTuito usa preprocess_tweet; BETO, normalize_text de src/data.py (como en el entrenamiento)."""
    prep = (lambda t: preprocess_tweet(t, lang="es")) if use_pysent else normalize_text
    texts = [prep(str(t)) for t in texts]
    order = np.argsort([len(t) for t in texts])
    probs = np.empty((len(texts), model.config.num_labels), dtype=np.float32)
    with torch.inference_mode():
        for i in range(0, len(order), BATCH):
            sel = order[i:i + BATCH]
            enc = tok([texts[j] for j in sel], truncation=True, max_length=MAX_LEN,
                      padding=True, return_tensors="pt").to(DEV)
            with torch.autocast(DEV, dtype=torch.bfloat16, enabled=(DEV == "cuda")):
                logits = model(**enc).logits
            probs[sel] = torch.softmax(logits.float(), -1).cpu().numpy()
    return probs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True, help="carpeta del modelo, relativa a VH o absoluta")
    ap.add_argument("--tag", required=True, help="nombre de la salida: v2, hisp...")
    ap.add_argument("--fuente", default="hisp")
    ap.add_argument("--tarea", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_ID", 0)))
    a = ap.parse_args()

    paises = sorted(glob.glob(os.path.join(SER, a.fuente, "*.parquet")))
    src = paises[a.tarea]
    pais = os.path.basename(src)[:-len(".parquet")]
    out_dir = os.path.join(LABELED, a.tag, a.fuente)
    res_dir = os.path.join(OUT, f"clasif_{a.tag}_{a.fuente}")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(res_dir, exist_ok=True)
    dst = os.path.join(out_dir, f"{pais}.parquet")
    if os.path.exists(dst):
        print(f"ya existe {dst}")
        return

    model_dir = a.modelo if os.path.isabs(a.modelo) else os.path.join(VH, a.modelo)
    tok, model, labels, use_pysent = load_model(model_dir)
    sp = classify([t for t, _ in SANITY], tok, model, use_pysent)
    sanity = [{"frase": t, "esperado": e, "predicho": labels[i]} for (t, e), i in zip(SANITY, sp.argmax(1))]
    n_ok = sum(s["esperado"] == s["predicho"] for s in sanity)
    print(f"{pais} | {DEV} | clases {labels} | sanity {n_ok}/{len(SANITY)}")
    assert n_ok == len(SANITY), sanity

    pf = pq.ParquetFile(src)
    total, hechos, t0 = pf.metadata.num_rows, 0, time.time()
    conteo = dict.fromkeys(labels, 0)
    writer = None
    tmp = dst + ".tmp"
    for lote in pf.iter_batches(batch_size=LOTE):
        t = pa.Table.from_batches([lote])
        probs = classify(t["tweet"].to_pylist(), tok, model, use_pysent)
        ids = probs.argmax(1)
        t = t.append_column("label", pa.array([labels[i] for i in ids]))
        t = t.append_column("prob_max", pa.array(probs.max(1)))
        for k, l in enumerate(labels):
            t = t.append_column(f"p_{l}", pa.array(probs[:, k]))
            conteo[l] += int((ids == k).sum())
        if writer is None:
            writer = pq.ParquetWriter(tmp, t.schema, compression="zstd")
        writer.write_table(t)
        hechos += t.num_rows
        el = time.time() - t0
        print(f"  {hechos:,}/{total:,} | {el / 60:.1f} min | {hechos / el:,.0f} tweets/s", flush=True)
    writer.close()
    os.replace(tmp, dst)

    json.dump({"pais": pais, "modelo": model_dir, "filas": total, "conteo": conteo,
               "minutos": round((time.time() - t0) / 60, 1), "sanity": f"{n_ok}/{len(SANITY)}"},
              open(os.path.join(res_dir, f"{pais}.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(conteo))


if __name__ == "__main__":
    main()
