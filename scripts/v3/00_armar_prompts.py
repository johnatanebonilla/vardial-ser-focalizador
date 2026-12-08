"""VarDial, opción b: arma el prompt de sistema v3 (idéntico para Claude, Gemma y Mistral) y los bloques de 10.

Sistema = guía + protocolo v3 + salida (data/annotation_guidelines/v3/), concatenados tal cual. Los bloques barajan
los tuits (semilla 7) y llevan solo id y texto. Los textos no se distribuyen: se leen de $PRIV/auditoria_<parte>.csv
(id, tweet), que escribe 01_split.py a partir de los textos del corpus.
Uso:   PRIV=/path/to/private python scripts/v3/00_armar_prompts.py ajuste|sellado
Salidas: $PRIV/sistema_v3.txt (+ sha256, comparado con sistema_v3_congelado.txt) y $PRIV/bloques_v3_<parte>.jsonl
"""
import hashlib
import json
import os
import sys

import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GV3 = os.path.join(REPO, "data", "annotation_guidelines", "v3")
PRIV = os.environ.get("PRIV", "/path/to/private")
parte = sys.argv[1]
sis = "\n\n".join(f"# ARCHIVO: {f}\n\n" + open(os.path.join(GV3, f), encoding="utf-8").read()
                  for f in ("guía_categorización.txt", "protocolo_v3.md", "salida_v3.md"))
os.makedirs(PRIV, exist_ok=True)
open(os.path.join(PRIV, "sistema_v3.txt"), "w", encoding="utf-8").write(sis)
print("sistema_v3 sha256", hashlib.sha256(sis.encode()).hexdigest())
congelado = open(os.path.join(GV3, "sistema_v3_congelado.txt"), encoding="utf-8").read()
print("igual que sistema_v3_congelado.txt (sin contar saltos de línea):", congelado == sis)
t = pd.read_csv(os.path.join(PRIV, f"auditoria_{parte}.csv")).sample(frac=1, random_state=7)
with open(os.path.join(PRIV, f"bloques_v3_{parte}.jsonl"), "w", encoding="utf-8") as f:
    for i in range(0, len(t), 10):
        b = t.iloc[i:i + 10]
        user = "\n".join(f"{r.id}\t{str(r.tweet).replace(chr(10), ' ')}" for r in b.itertuples())
        f.write(json.dumps({"bloque": i // 10, "ids": list(b.id), "user": user}, ensure_ascii=False) + "\n")
print(parte, len(t), "tuits en", (len(t) + 9) // 10, "bloques")
