"""E4. Anotador independiente de otra familia de modelos (modelo abierto con vLLM, en GPU).

Modelos elegidos por el investigador el 21-oct (Qwen descartado por malos resultados en
otros experimentos), los dos sin razonamiento:
  gemma-4-31B-it            1 GPU
  Mistral-Medium-3.5-128B   FP8, --tp 2
El razonamiento se fija siempre de forma explícita con --chat-kwargs, aunque coincida con
el valor por defecto de la plantilla (Gemma enable_thinking=false; Mistral
reasoning_effort="none"), para que quede en el registro.

Aplica la misma guía y los mismos protocolos que el anotador ciego de Claude, un tweet por
petición, y devuelve la etiqueta en el mismo formato. Sirve para medir el acuerdo entre
familias de modelos (Claude frente a Gemma y Mistral) y, en Colombia, frente a la anotadora humana.
No decide la etiqueta final.

El prompt de sistema es la concatenación literal de los cuatro archivos de instrucciones
(annotation/instrucciones/, copiados a data/abierto/instrucciones/) más el bloque SALIDA de
abajo. Se guarda la respuesta cruda para auditar.

Uso:  $PYV scripts/04_anotador_abierto.py --modelo gemma-4-31B-it --tag gemma_nothink \
          --chat-kwargs '{"enable_thinking": false}' --entrada data/abierto/hisp.csv --tareas 4 --tarea 0
Salida: out/abierto/<entrada>_<tag>_t<tarea>.csv (id, etiqueta, tipo_sf, regla_guia, nota, crudo)
"""
import argparse
import json
import os
import re

import pandas as pd

VH = os.environ.get("VH", "/path/to/vardial_hisp")
INSTR = os.path.join(VH, "data", "abierto", "instrucciones")
ARCHIVOS = ["guía_categorización.txt", "protocolo_anotacion_ciega.md",
            "protocolo_anotacion_v2.md", "protocolo_anotacion_hisp.md"]
ETIQUETAS = {"COP", "EC", "SF", "SH", "SIN_SER", "OTRA_LENGUA"}

SALIDA = """
# SALIDA PARA ESTA TAREA
Recibirás UN tweet. Clasifícalo según la guía y los protocolos anteriores (orden EC → SH → SF → COP).
Las instrucciones sobre archivos, bloques y tandas de 10 no se aplican aquí.
Responde SOLO con un objeto JSON en una línea, sin texto adicional:
{"etiqueta": "COP|EC|SF|SH|SIN_SER|OTRA_LENGUA", "tipo_sf": "forma|foco|posición o vacío", "regla_guia": "regla breve", "nota": "vacío o DUDA: motivo"}
"""


def sistema():
    partes = []
    for f in ARCHIVOS:
        with open(os.path.join(INSTR, f), encoding="utf-8") as fh:
            partes.append(f"# ARCHIVO: {f}\n\n{fh.read()}")
    return "\n\n".join(partes) + "\n" + SALIDA


def quitar_razonamiento(texto):
    """Quita bloques de razonamiento (<think>, [THINK], canal de pensamiento de Gemma)."""
    texto = re.sub(r"<think>.*?</think>|\[THINK\].*?\[/THINK\]", "", texto, flags=re.S)
    return re.sub(r"<\|channel>thought.*?<channel\|>", "", texto, flags=re.S)


def parsear(texto):
    """Último objeto JSON de la respuesta (tras el bloque <think>, si lo hay)."""
    texto = quitar_razonamiento(texto)
    for m in reversed(list(re.finditer(r"\{[^{}]*\}", texto))):
        try:
            d = json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
        et = str(d.get("etiqueta", "")).strip().upper()
        if et in ETIQUETAS:
            return et, str(d.get("tipo_sf", "") or ""), str(d.get("regla_guia", "") or ""), str(d.get("nota", "") or "")
    return "ERROR", "", "", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True, help="carpeta del modelo bajo models/hf/")
    ap.add_argument("--tag", required=True, help="nombre de la variante en la salida (p. ej. gemma_nothink)")
    ap.add_argument("--chat-kwargs", default="{}", help="JSON para la plantilla de chat (razonamiento on/off)")
    ap.add_argument("--tp", type=int, default=1, help="tensor parallel (GPU por instancia)")
    ap.add_argument("--temperature", type=float, default=0.0, help="0 = determinista (sin razonamiento)")
    ap.add_argument("--entrada", required=True, help="CSV con id, tweet (relativo a VH)")
    ap.add_argument("--tareas", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_COUNT", 1)))
    ap.add_argument("--tarea", type=int, default=int(os.environ.get("SLURM_ARRAY_TASK_ID", 0)))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--max-model-len", type=int, default=16384,
                    help="12288 para Gemma en A100 80 GB (16384 no deja KV cache suficiente)")
    a = ap.parse_args()

    nombre = os.path.splitext(os.path.basename(a.entrada))[0]
    out_dir = os.path.join(VH, "out", "abierto")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, f"{nombre}_{a.tag}_t{a.tarea}.csv")
    if os.path.exists(dst):
        print(f"ya existe {dst}")
        return

    df = pd.read_csv(os.path.join(VH, a.entrada))
    df = df.iloc[a.tarea::a.tareas]
    if a.limit:
        df = df.head(a.limit)
    print(f"{nombre} tarea {a.tarea}/{a.tareas}: {len(df)} tweets", flush=True)

    from vllm import LLM, SamplingParams
    llm = LLM(model=os.path.join(VH, "models", "hf", a.modelo), max_model_len=a.max_model_len, gpu_memory_utilization=0.92,
              tensor_parallel_size=a.tp,
              enable_prefix_caching=True)          # el prompt de sistema es común a todas las peticiones
    sp = SamplingParams(temperature=a.temperature, top_p=0.95 if a.temperature else 1.0,
                        max_tokens=a.max_tokens, seed=42)
    sys_msg = sistema()
    conv = [[{"role": "system", "content": sys_msg}, {"role": "user", "content": f"Tweet: {t}"}]
            for t in df.tweet.astype(str)]
    outs = llm.chat(conv, sp, chat_template_kwargs=json.loads(a.chat_kwargs))
    crudos = [o.outputs[0].text for o in outs]
    res = [parsear(c) for c in crudos]

    out = pd.DataFrame({"id": df.id.values,
                        "etiqueta": [r[0] for r in res], "tipo_sf": [r[1] for r in res],
                        "regla_guia": [r[2] for r in res], "nota": [r[3] for r in res],
                        "crudo": [quitar_razonamiento(c).strip()[-500:] for c in crudos],
                        "n_chars_salida": [len(c) for c in crudos]})
    out.to_csv(dst + ".tmp", index=False)
    os.replace(dst + ".tmp", dst)
    print(out.etiqueta.value_counts().to_string(), flush=True)


if __name__ == "__main__":
    main()
