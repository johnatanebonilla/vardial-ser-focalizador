"""Horas de GPU del proyecto reconstruidas a partir de los logs de Slurm traídos de lustre (slurm/logs_lustre).

Los informes DCGM solo cubren un segundo por trabajo y no sirven. Se usa, por etapa:
  train_*   'train_runtime' del Trainer de Hugging Face (una GPU por modelo; no incluye carga ni predicción);
  clasif_*  último tiempo de progreso («| X min |») de cada tarea (una GPU por tarea);
  spacy_*   suma de «segundos» por unidad (una GPU por tarea);
  abierto_* (vLLM) diferencia entre la primera y la última marca de hora del log × GPU del modelo
            (Mistral Medium 3.5: 2 GPU con --tp 2; Gemma: 1 GPU);
  bench_*   igual que abierto si hay marcas de hora; si no, se ignora.
Es una cota inferior (no cuenta colas, arranque de los trabajos ni reintentos sin log). La cifra exacta sale de
`sacct -u $USER -S 2026-10-15 -X --format=JobID,AllocTRES,ElapsedRaw` en lustre (requiere la VPN de la universidad).

Uso:  python scripts/11_horas_gpu.py
Salida: results/tables/horas_gpu.md
"""
import glob
import os
import re
from collections import defaultdict
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(BASE, "slurm", "logs_lustre")


def leer(f):
    return open(f, encoding="utf-8", errors="ignore").read()


def main():
    seg = defaultdict(float)
    n = defaultdict(int)
    for f in glob.glob(os.path.join(LOGS, "train_*.log")):
        v = [float(x) for x in re.findall(r"train_runtime'?\"?:\s*'?([\d.]+)", leer(f))]
        if v:
            seg["entrenamiento (RoBERTuito, BETO, LOCO, ablación)"] += sum(v)
            n["entrenamiento (RoBERTuito, BETO, LOCO, ablación)"] += len(v)
    for f in glob.glob(os.path.join(LOGS, "clasif_*.log")):
        v = [float(x) for x in re.findall(r"\|\s*([\d.]+) min\s*\|", leer(f))]
        if v:
            seg["clasificación del corpus (v2 y modelo completo)"] += 60 * v[-1]
            n["clasificación del corpus (v2 y modelo completo)"] += 1
    for f in glob.glob(os.path.join(LOGS, "spacy_*.log")):
        v = [float(x) for x in re.findall(r'"segundos":\s*([\d.]+)', leer(f))]
        if v:
            seg["spaCy sobre las formas ambiguas de ser"] += sum(v)
            n["spaCy sobre las formas ambiguas de ser"] += 1
    for pref in ("abierto", "bench"):
        for f in glob.glob(os.path.join(LOGS, f"{pref}_*.log")):
            t = leer(f)
            marcas = re.findall(r"(\d{2}-\d{2} \d{2}:\d{2}:\d{2})", t)
            if len(marcas) < 2:
                continue
            a, b = (datetime.strptime("2026-" + m, "%Y-%m-%d %H:%M:%S") for m in (marcas[0], marcas[-1]))
            gpus = 2 if re.search(r"mistral", t, re.I) else 1
            clave = "anotación con modelos abiertos (vLLM)" if pref == "abierto" else "pruebas de velocidad"
            seg[clave] += max((b - a).total_seconds(), 0) * gpus
            n[clave] += 1
    tot = sum(seg.values()) / 3600
    md = ["# Horas de GPU (reconstruidas de los logs de Slurm)\n", "| etapa | tareas con tiempo | horas de GPU |", "|---|---|---|"]
    md += [f"| {e} | {n[e]} | {s / 3600:.1f} |" for e, s in sorted(seg.items(), key=lambda x: -x[1])]
    md += [f"| **total (cota inferior)** | {sum(n.values())} | **{tot:.0f}** |", "",
           "Nodos del clúster universitario (A100, L40 y H100). No incluye colas, arranque, carga de modelos ni reintentos "
           "sin log; la cifra exacta sale de sacct en lustre."]
    os.makedirs(os.path.join(BASE, "results", "tables"), exist_ok=True)
    open(os.path.join(BASE, "results", "tables", "horas_gpu.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
