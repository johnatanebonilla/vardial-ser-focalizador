"""E6. Entrena hisp-model (un modelo × semilla por tarea del array) y predice test/test_geo.

Adapta src/train.py (run_one, CANDIDATES, MAX_LEN=64, mismos hiperparámetros y early stopping
sobre macro-F1 de val). Cambios: checkpoints base locales en models/hf/ (sin red en los
nodos), preprocess_tweet de scripts/preprocess.py en vez de pysentimiento, warmup en pasos
(API de transformers 5.x) y predicciones guardadas para evaluar en local por país.

Modo --predecir: solo predice test/test_geo con un modelo ya entrenado (p. ej. el v2
colombiano), para comparar en los mismos splits.

Uso:  $PY scripts/06_train.py --tarea 0          (tareas 0-5: robertuito/beto × 42, 1337, 2024)
      $PY scripts/06_train.py --predecir models/ser_foc_classifier_v2 --tag v2
      $PY scripts/06_train.py --tarea 0 --loco Venezuela   (deja fuera un país del train/val)
      $PY scripts/06_train.py --tarea 0 --variante solo_neg  (ablación, 3-nov-2026: Colombia + solo los no SF
                                   de los otros 20 países en train/val)
      $PY scripts/06_train.py --tarea 0 --variante solo_col  (línea base: solo Colombia en train/val)
Salidas: models/hisp/<modelo>_seed<N>/ (+ seleccion.json), out/train_hisp/<tag>.json,
         out/train_hisp/pred_<tag>.parquet (id, split, pais, label, pred, p_*)
"""
import argparse
import json
import os
import shutil
import time

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score
from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                          DataCollatorWithPadding, EarlyStoppingCallback,
                          Trainer, TrainingArguments, set_seed)

from preprocess import preprocess_tweet

VH = os.environ.get("VH", "/path/to/vardial_hisp")
SPLITS = os.path.join(VH, "data", "gold", "splits_hisp.parquet")
OUT = os.path.join(VH, "out", "train_hisp")
MODELS = os.path.join(VH, "models", "hisp")

LABELS = ["COP", "EC", "SF", "SH"]
LABEL2ID = {l: i for i, l in enumerate(LABELS)}
ID2LABEL = {i: l for l, i in LABEL2ID.items()}
MAX_LEN = 64
SEEDS = [42, 1337, 2024]
CANDIDATES = {
    # robertuito exige su propio preprocesado (preprocess_tweet)
    "robertuito": (os.path.join(VH, "models", "hf", "robertuito-base-cased"), True),
    "beto":       (os.path.join(VH, "models", "hf", "bert-base-spanish-wwm-cased"), False),
}
TAREAS = [(m, s) for m in CANDIDATES for s in SEEDS]


class DS(torch.utils.data.Dataset):
    def __init__(self, enc, labels):
        self.enc, self.labels = enc, labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        item = {k: v[i] for k, v in self.enc.items()}
        item["labels"] = self.labels[i]
        return item


def compute_metrics(p):
    preds = p.predictions.argmax(-1)
    return {"accuracy": accuracy_score(p.label_ids, preds),
            "macro_f1": f1_score(p.label_ids, preds, average="macro")}


def textos(df, use_pysent):
    if use_pysent:
        return [preprocess_tweet(str(t), lang="es") for t in df.tweet]
    return list(df.text)                    # normalize_text de src/data.py (05_gold.py)


def build(df, tok, use_pysent):
    return DS(tok(textos(df, use_pysent), truncation=True, max_length=MAX_LEN), df.label_id.tolist())


def predecir(model, tok, df, use_pysent, tag):
    """Probabilidades sobre test y test_geo (y val), en el orden de LABELS."""
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(dev).eval()
    id2 = {int(k): v for k, v in model.config.id2label.items()}
    sub = df[df.split.isin(["val", "test", "test_geo"])].reset_index(drop=True)
    tx = textos(sub, use_pysent)
    probs = []
    with torch.inference_mode():
        for i in range(0, len(tx), 512):
            enc = tok(tx[i:i + 512], truncation=True, max_length=MAX_LEN, padding=True, return_tensors="pt").to(dev)
            probs.append(torch.softmax(model(**enc).logits.float(), -1).cpu().numpy())
    p = np.concatenate(probs)
    out = sub[["id", "split", "pais", "label"]].copy()
    for j in range(p.shape[1]):
        out[f"p_{id2[j]}"] = p[:, j]
    out["pred"] = [id2[j] for j in p.argmax(1)]
    out.to_parquet(os.path.join(OUT, f"pred_{tag}.parquet"), index=False)
    res = {}
    for s, g in out.groupby("split"):
        res[s] = {"n": len(g), "macro_f1": f1_score(g.label, g.pred, average="macro"),
                  "f1_SF": f1_score(g.label == "SF", g.pred == "SF")}
    return res


def run_one(key, seed, df, tag, epochs=10, lr=2e-5, bs=32):
    ckpt, use_pysent = CANDIDATES[key]
    set_seed(seed)
    tok = AutoTokenizer.from_pretrained(ckpt)
    model = AutoModelForSequenceClassification.from_pretrained(
        ckpt, num_labels=len(LABELS), id2label=ID2LABEL, label2id=LABEL2ID)
    parts = {s: build(df[df.split == s], tok, use_pysent) for s in ("train", "val")}
    out_dir = os.path.join(MODELS, tag)
    pasos = epochs * int(np.ceil(len(parts["train"]) / bs))
    args = TrainingArguments(
        output_dir=out_dir, num_train_epochs=epochs, learning_rate=lr,
        per_device_train_batch_size=bs, per_device_eval_batch_size=256, weight_decay=0.01,
        warmup_steps=int(0.1 * pasos), lr_scheduler_type="linear",
        eval_strategy="epoch", save_strategy="epoch", save_total_limit=1,
        load_best_model_at_end=True, metric_for_best_model="macro_f1", greater_is_better=True,
        bf16=torch.cuda.is_available(), logging_steps=50, report_to="none", seed=seed,
        dataloader_num_workers=4)
    trainer = Trainer(model=model, args=args, train_dataset=parts["train"], eval_dataset=parts["val"],
                      data_collator=DataCollatorWithPadding(tok), compute_metrics=compute_metrics,
                      callbacks=[EarlyStoppingCallback(early_stopping_patience=3)])
    t0 = time.time()
    trainer.train()
    val = trainer.evaluate(parts["val"])
    trainer.save_model(out_dir)
    tok.save_pretrained(out_dir)
    for sub in os.listdir(out_dir):
        if sub.startswith("checkpoint-"):
            shutil.rmtree(os.path.join(out_dir, sub))
    with open(os.path.join(out_dir, "seleccion.json"), "w") as fh:
        json.dump({"modelo": key, "checkpoint": os.path.basename(ckpt), "seed": seed,
                   "usar_pysentimiento_preprocess": use_pysent}, fh, indent=2)
    row = {"tag": tag, "model": key, "seed": seed, "val_accuracy": val["eval_accuracy"],
           "val_macro_f1": val["eval_macro_f1"], "epochs_run": trainer.state.epoch,
           "minutos": round((time.time() - t0) / 60, 1)}
    row["eval"] = predecir(trainer.model, tok, df, use_pysent, tag)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarea", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_ID", 0)))
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--predecir", help="solo predice con este modelo (relativo a VH)")
    ap.add_argument("--tag", help="nombre de la salida en modo --predecir")
    ap.add_argument("--loco", help="país que se deja fuera de train/val (leave-one-country-out)")
    ap.add_argument("--variante", choices=["solo_neg", "solo_col"],
                    help="ablación de train/val: solo_neg = Colombia + no SF del resto; solo_col = solo Colombia")
    ap.add_argument("--prueba", action="store_true",
                    help="humo: splits provisionales (splits_prueba.parquet), 1 época, sufijo _prueba")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    df = pd.read_parquet(SPLITS.replace("splits_hisp", "splits_prueba") if a.prueba else SPLITS)
    if a.prueba:
        a.epochs = 1

    if a.predecir:
        d = os.path.join(VH, a.predecir)
        sel = os.path.join(d, "seleccion.json")
        use_pysent = json.load(open(sel))["usar_pysentimiento_preprocess"] if os.path.exists(sel) else True
        row = {"tag": a.tag, "modelo": a.predecir,
               "eval": predecir(AutoModelForSequenceClassification.from_pretrained(d),
                                AutoTokenizer.from_pretrained(d), df, use_pysent, a.tag)}
    else:
        key, seed = TAREAS[a.tarea]
        tag = f"{key}_seed{seed}"
        if a.loco:
            df = df[~((df.pais == a.loco) & df.split.isin(["train", "val"]))]
            tag = f"loco_{a.loco.replace(' ', '_')}_{tag}"
        if a.variante:
            fuera = df.split.isin(["train", "val"]) & (df.pais != "Colombia")
            if a.variante == "solo_neg":
                fuera &= df.label == "SF"
            df = df[~fuera]
            tag = f"{a.variante}_{tag}"
        if a.prueba:
            tag += "_prueba"
        print(f"{tag}: train {int((df.split == 'train').sum())}, val {int((df.split == 'val').sum())}", flush=True)
        row = run_one(key, seed, df, tag, epochs=a.epochs)
    with open(os.path.join(OUT, f"{row['tag']}.json"), "w") as fh:
        json.dump(row, fh, indent=2)
    print(json.dumps(row, indent=2), flush=True)


if __name__ == "__main__":
    main()
