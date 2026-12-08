"""E6g. Controles de la ablación y LOCO con tres semillas (revisión ARR, 20-nov-2026).

Reuses run_one, the hyperparameters and the prediction code of scripts/06_train.py without changing them.
Three control variants of train/val (RoBERTuito, seeds 42, 1337, 2024; test and test_geo are never touched):

  neg_dificiles  Colombia + the non-SF tweets of the other 20 countries from strata E0, S1 and S2, i.e. those to
                 which the Colombian model gave an SF probability of .05 or more (hard negatives).
  neg_faciles    Colombia + the same number of non-SF tweets of the other 20 countries, with the same labels
                 and split, drawn from strata SH, EC, S3, S4 and C0 (SF probability below .05). Sampling seed 0.
  col_prior      Colombia only, plus Colombian non-SF tweets repeated (sampled with replacement, seed 0) in the
                 same number, labels and split as the non-SF tweets that solo_neg adds. It moves the class prior
                 as solo_neg does, without any tweet from another country.

With solo_col and solo_neg, already trained, they separate three explanations of the gain of solo_neg: the
shift of the class prior (col_prior), negatives from other varieties as such (neg_faciles) and negatives from
other varieties that carry the string verb + es + phrase (neg_dificiles).

LOCO mode: the full training set without one country, for seeds 1337 and 2024 (seed 42 exists).

Uso:  $PY 06g_control.py --control 0..8      (variante = i // 3, semilla = i % 3)
      $PY 06g_control.py --loco 0..41        (país = i // 2, semilla 1337 o 2024)
Salidas: out/train_hisp/<tag>.json y pred_<tag>.parquet; el modelo se borra tras predecir (--guardar lo conserva).
"""
import argparse
import importlib.util
import json
import os
import shutil

import numpy as np
import pandas as pd

VH = os.environ.get("VH", "/path/to/vardial_hisp")
spec = importlib.util.spec_from_file_location("t06", os.path.join(VH, "scripts", "06_train.py"))
t06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t06)

VARIANTES = ["neg_dificiles", "neg_faciles", "col_prior"]
DIFICILES = ["E0", "S1", "S2"]
PAISES = ["Argentina", "Bolivia", "Chile", "Colombia", "Costa Rica", "Cuba", "Ecuador", "El Salvador", "Guatemala",
          "Honduras", "Mexico", "Nicaragua", "Panama", "Paraguay", "Peru", "Puerto Rico", "Republica Dominicana",
          "Spain", "USA", "Uruguay", "Venezuela"]


def datos_control(df, variante):
    tv = df.split.isin(["train", "val"])
    col = df.pais == "Colombia"
    neg = tv & ~col & (df.label != "SF")
    dif = neg & df.estrato.isin(DIFICILES)
    fac = neg & ~df.estrato.isin(DIFICILES)
    base = df[col | ~tv]                       # Colombia entera + test y test_geo de todos los países
    rng = np.random.default_rng(0)
    if variante == "neg_dificiles":
        extra = df[dif]
    else:
        molde = df[dif] if variante == "neg_faciles" else df[neg]
        partes = []
        for (s, l), g in molde.groupby(["split", "label"], sort=True):
            pool = df[(fac if variante == "neg_faciles" else col) & (df.split == s) & (df.label == l)]
            partes.append(pool.sample(len(g), replace=(variante == "col_prior"),
                                      random_state=int(rng.integers(1_000_000_000))))
        extra = pd.concat(partes)
    out = pd.concat([base, extra], ignore_index=True)
    resumen = extra.groupby(["split", "label"]).size().unstack(fill_value=0)   # crosstab falla con índices repetidos
    print(f"{variante}: filas añadidas a train/val\n{resumen.to_string()}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--control", type=int)
    g.add_argument("--loco", type=int)
    ap.add_argument("--guardar", action="store_true", help="conserva el modelo (por defecto se borra tras predecir)")
    ap.add_argument("--solo-datos", action="store_true", help="imprime los tamaños y sale (sin GPU)")
    a = ap.parse_args()
    os.makedirs(t06.OUT, exist_ok=True)
    df = pd.read_parquet(t06.SPLITS)
    if a.control is not None:
        variante, seed = VARIANTES[a.control // 3], t06.SEEDS[a.control % 3]
        df = datos_control(df, variante)
        tag = f"{variante}_robertuito_seed{seed}"
    else:
        pais, seed = PAISES[a.loco // 2], t06.SEEDS[1 + a.loco % 2]
        df = df[~((df.pais == pais) & df.split.isin(["train", "val"]))]
        tag = f"loco_{pais.replace(' ', '_')}_robertuito_seed{seed}"
    tr = df[df.split == "train"]
    print(f"{tag}: train {len(tr)} (SF {int((tr.label == 'SF').sum())}, {100 * (tr.label == 'SF').mean():.1f} %), "
          f"val {int((df.split == 'val').sum())}", flush=True)
    if a.solo_datos:
        return
    if os.path.exists(os.path.join(t06.OUT, f"pred_{tag}.parquet")):
        print("ya existe", tag)
        return
    row = t06.run_one("robertuito", seed, df, tag)
    with open(os.path.join(t06.OUT, f"{tag}.json"), "w") as fh:
        json.dump(row, fh, indent=2)
    print(json.dumps(row, indent=2), flush=True)
    if not a.guardar:
        shutil.rmtree(os.path.join(t06.MODELS, tag), ignore_errors=True)


if __name__ == "__main__":
    main()
