"""VarDial: codificador con vLLM (Gemma y Mistral) para la tipología de errores y los SF de España.

Same code as scripts/v3/04v3_anotador.py, with the task (system prompt, blocks and label set) as an argument.

Each request carries the system prompt of the task ($VH/work_b_v3/sistema_<tarea>.txt, a copy of
data/annotation_guidelines/coding/sistema_<tarea>.txt: guide + frozen v3 protocol + task) and one block of up to
10 tweets ($VH/work_b_v3/bloques_<tarea>.jsonl, written by scripts/coding/00_armar.py; not distributed).
Without reasoning, temperature 0, seed 42, as in 04_anotador_abierto.py. The raw response is kept so it can be audited.

Uso:  sbatch scripts/slurm/04c.sbatch --modelo gemma-4-31B-it --tag gemma --chat-kwargs '{"enable_thinking": false}' --tarea tipologia
      sbatch --gres=gpu:2 scripts/slurm/04c.sbatch --modelo Mistral-Medium-3.5-128B --tag mistral --chat-kwargs '{"reasoning_effort": "none"}' --tp 2 --tarea espana
Salida: $VH/work_b_v3/out/<tarea>_<tag>.csv (id, etiqueta, nota, bloque) y _crudo.jsonl. The release keeps only the
        label of each model and the majority (results/coding/etiquetas_<tarea>.csv): nota and the raw responses can quote tweets.
"""
import argparse
import json
import os
import re

import pandas as pd

VH = os.environ.get("VH", "/path/to/vardial_hisp")
W = os.path.join(VH, "work_b_v3")
ETIQUETAS_POR_TAREA = {
    "tipologia": {"SF_REAL", "YUXTAPOSICION", "ERRATA", "OTRA_SER", "SUJETO_CON_VERBO", "HOMOGRAFIA", "IR_U_OTRO",
                  "OTRA_LENGUA", "DUDOSO"},
    "espana": {"SF_SIN_MARCA", "SF_MARCA_PENINSULAR", "SF_MARCA_AMERICANA", "NO_SF", "DUDOSO"}}
ETIQUETAS = set()


def quitar_razonamiento(texto):
    texto = re.sub(r"<think>.*?</think>|\[THINK\].*?\[/THINK\]", "", texto, flags=re.S)
    return re.sub(r"<\|channel>thought.*?<channel\|>", "", texto, flags=re.S)


def parsear(texto, ids):
    """Último arreglo JSON de la respuesta; por id, y si faltan ids, por posición."""
    texto = quitar_razonamiento(texto)
    arr = None
    for m in reversed(list(re.finditer(r"\[\s*\{.*?\}\s*\]", texto, flags=re.S))):
        try:
            arr = json.loads(m.group(0))
            break
        except json.JSONDecodeError:
            continue
    res = {i: ("ERROR", "") for i in ids}
    if not isinstance(arr, list):
        return res
    por_id = {str(d.get("id", "")).strip(): d for d in arr if isinstance(d, dict)}
    for k, i in enumerate(ids):
        d = por_id.get(i) or (arr[k] if k < len(arr) and isinstance(arr[k], dict) else {})
        et = str(d.get("etiqueta", "")).strip().upper()
        res[i] = (et if et in ETIQUETAS else "ERROR", str(d.get("nota", "") or ""))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--chat-kwargs", default="{}")
    ap.add_argument("--tp", type=int, default=1)
    ap.add_argument("--tarea", required=True, choices=sorted(ETIQUETAS_POR_TAREA))
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--max-model-len", type=int, default=16384)
    a = ap.parse_args()
    ETIQUETAS.update(ETIQUETAS_POR_TAREA[a.tarea])

    os.makedirs(os.path.join(W, "out"), exist_ok=True)
    dst = os.path.join(W, "out", f"{a.tarea}_{a.tag}.csv")
    if os.path.exists(dst):
        print(f"ya existe {dst}")
        return
    sis = open(os.path.join(W, f"sistema_{a.tarea}.txt"), encoding="utf-8").read()
    bloques = [json.loads(l) for l in open(os.path.join(W, f"bloques_{a.tarea}.jsonl"), encoding="utf-8")]

    from vllm import LLM, SamplingParams
    llm = LLM(model=os.path.join(VH, "models", "hf", a.modelo), max_model_len=a.max_model_len,
              gpu_memory_utilization=0.92, tensor_parallel_size=a.tp, enable_prefix_caching=True)
    sp = SamplingParams(temperature=0.0, top_p=1.0, max_tokens=a.max_tokens, seed=42)
    conv = [[{"role": "system", "content": sis}, {"role": "user", "content": b["user"]}] for b in bloques]
    outs = llm.chat(conv, sp, chat_template_kwargs=json.loads(a.chat_kwargs))
    filas = []
    with open(dst.replace(".csv", "_crudo.jsonl"), "w", encoding="utf-8") as f:
        for b, o in zip(bloques, outs):
            txt = o.outputs[0].text
            f.write(json.dumps({"bloque": b["bloque"], "crudo": txt}, ensure_ascii=False) + "\n")
            for i, (et, nota) in parsear(txt, b["ids"]).items():
                filas.append({"id": i, "etiqueta": et, "nota": nota, "bloque": b["bloque"]})
    out = pd.DataFrame(filas)
    out.to_csv(dst + ".tmp", index=False)
    os.replace(dst + ".tmp", dst)
    print(out.etiqueta.value_counts().to_string(), flush=True)


if __name__ == "__main__":
    main()
