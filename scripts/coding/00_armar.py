import hashlib, json, os
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GV3 = os.path.join(REPO, "data", "annotation_guidelines", "v3")
COD = os.path.join(REPO, "data", "annotation_guidelines", "coding")
IDS = os.path.join(REPO, "data", "coding")
PRIV = os.environ.get("PRIV", "/path/to/private")
g = pd.read_csv(os.path.join(REPO, "data", "gold_hisp_labels.csv"))
g = g.merge(pd.read_csv(os.path.join(PRIV, "ciega.csv")), on="id")
FUERA = {"Venezuela", "Panama", "Ecuador", "Republica Dominicana", "USA", "Puerto Rico", "Cuba"}
muestras = {"tipologia": g[(g.estrato == "E0") & (g.label != "SF") & ~g.pais.isin(FUERA)].sample(150, random_state=2026),
            "espana": g[(g.pais == "Spain") & (g.label == "SF")].sort_values("id")}
base = "\n\n".join(f"# ARCHIVO: {f}\n\n" + open(os.path.join(GV3, f), encoding="utf-8").read()
                   for f in ("guía_categorización.txt", "protocolo_v3.md"))
for k, d in muestras.items():
    sis = base + "\n\n" + open(os.path.join(COD, f"tarea_{k}.md"), encoding="utf-8").read()
    open(os.path.join(COD, f"sistema_{k}.txt"), "w", encoding="utf-8", newline="\n").write(sis)
    open(os.path.join(IDS, f"ids_{k}.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(d.id) + "\n")
    d = d.sample(frac=1, random_state=7)
    with open(os.path.join(PRIV, f"bloques_{k}.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for i in range(0, len(d), 10):
            b = d.iloc[i:i + 10]
            user = "\n".join(f"{r.id}\t{str(r.tweet).replace(chr(10), ' ')}" for r in b.itertuples())
            f.write(json.dumps({"bloque": i // 10, "ids": list(b.id), "user": user}, ensure_ascii=False) + "\n")
    print(k, len(d), "tuits; sistema sha256", hashlib.sha256(sis.encode()).hexdigest()[:16])
