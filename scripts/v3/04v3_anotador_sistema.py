"""VarDial, control de la guía: anotador v3 con vLLM (Gemma y Mistral) con el texto de sistema que se le indique.

Same script as 04v3_anotador.py, plus the option --sistema, which names the system prompt file. The guideline
control (21 Nov 2026) ran it with sistema_control.txt, the revised guideline without the deletion test, on the same
blocks of 10 tweets (bloques_v3_<parte>.jsonl). Without reasoning, temperature 0, seed 42.
The raw response is kept so it can be audited.
Inputs in $VH/work_b_v3/: sistema_control.txt (= data/annotation_guidelines/v3/sistema_control.txt) and the blocks
written by 00_armar_prompts.py (they hold tweet text and are not distributed).

Uso:  sbatch scripts/v3/04v3_control.sbatch ...  or  $VH/venv_vllm/bin/python 04v3_anotador_sistema.py \
          --modelo gemma-4-31B-it --tag gemma_v3 --chat-kwargs '{"enable_thinking": false}' \
          --sistema sistema_control.txt --parte sellado --ronda CTRL
Salida: $VH/work_b_v3/out/<parte>_<ronda>_<tag>.csv (id, etiqueta, nota, bloque) y _crudo.jsonl.
        The release keeps only id, etiqueta and bloque (data/v3_labels/): nota and the raw responses can quote tweets.
"""
import argparse
import json
import os
import re

import pandas as pd

VH = os.environ.get("VH", "/path/to/vardial_hisp")
W = os.path.join(VH, "work_b_v3")
ETIQUETAS = {"COP", "EC", "SF", "SH", "SIN_SER", "ERRATA", "OTRA_LENGUA"}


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
    ap.add_argument("--parte", required=True, choices=["ajuste", "sellado"])
    ap.add_argument("--ronda", required=True)
    ap.add_argument("--sistema", default="sistema_v3.txt", help="archivo del texto de sistema, en work_b_v3/")
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--max-model-len", type=int, default=16384)
    a = ap.parse_args()

    os.makedirs(os.path.join(W, "out"), exist_ok=True)
    dst = os.path.join(W, "out", f"{a.parte}_{a.ronda}_{a.tag}.csv")
    if os.path.exists(dst):
        print(f"ya existe {dst}")
        return
    sis = open(os.path.join(W, a.sistema), encoding="utf-8").read()
    bloques = [json.loads(l) for l in open(os.path.join(W, f"bloques_v3_{a.parte}.jsonl"), encoding="utf-8")]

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
