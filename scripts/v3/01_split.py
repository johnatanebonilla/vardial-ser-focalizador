"""VarDial, opción b: sorteo prerregistrado de la auditoría (200) en 100 de ajuste y 100 sellados.

Estratificado por grupo de auditoría × (humano = SF), semilla 20261120. Rehace las listas de id y su SHA-256 a partir
de data/human_audit_labels.csv y las compara con data/preregistration/hashes.txt (no sobrescribe los archivos
sellados). Si existe $PRIV/ciega.csv (id, tweet; no se distribuye), escribe además los textos de cada parte en
$PRIV/auditoria_{ajuste,sellado}.csv. Los agentes anotadores solo vieron ajuste hasta que la guía v3 quedó congelada.
Uso: [PRIV=/path/to/private] python scripts/v3/01_split.py
"""
import hashlib
import os

import numpy as np
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PREREG = os.path.join(REPO, "data", "preregistration")
PRIV = os.environ.get("PRIV", "/path/to/private")
a = pd.read_csv(os.path.join(REPO, "data", "human_audit_labels.csv"))
rng = np.random.default_rng(20261120)
a["capa"] = a.grupo + "|" + (a.human == "SF").map({True: "SF", False: "noSF"})
ajuste = []
for _, d in a.groupby("capa", sort=True):
    idx = rng.permutation(d.index.to_numpy())
    k = len(idx) // 2 + (rng.integers(2) if len(idx) % 2 else 0)
    ajuste += list(idx[:k])
a["parte"] = np.where(a.index.isin(ajuste), "ajuste", "sellado")
# ajustar a 100/100 exactos si las capas impares descuadran
while (a.parte == "ajuste").sum() > 100:
    a.loc[a[a.parte == "ajuste"].sample(1, random_state=1).index, "parte"] = "sellado"
while (a.parte == "ajuste").sum() < 100:
    a.loc[a[a.parte == "sellado"].sample(1, random_state=1).index, "parte"] = "ajuste"
sellado = open(os.path.join(PREREG, "hashes.txt"), encoding="utf-8").read().split()
txt_f = os.path.join(PRIV, "ciega.csv")
txt = pd.read_csv(txt_f) if os.path.exists(txt_f) else None
lines = []
for p in ("ajuste", "sellado"):
    ids = sorted(a[a.parte == p].id)
    s = "\n".join(ids) + "\n"
    h = hashlib.sha256(s.encode()).hexdigest()
    lines.append(f"{p}\t{len(ids)}\tsha256={h}")
    print(f"{p}: {len(ids)} ids, sha256 {h[:12]}…, igual que el sellado: {'sha256=' + h in sellado}")
    if txt is not None:
        txt[txt.id.isin(ids)].sort_values("id").to_csv(os.path.join(PRIV, f"auditoria_{p}.csv"), index=False)
if txt is None:
    print("sin $PRIV/ciega.csv: no se escriben los textos")
print(pd.crosstab(a.capa, a.parte))
