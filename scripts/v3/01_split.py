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
