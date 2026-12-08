"""VarDial: Claude Fable 5.2 through the API as a further annotator (exploratory, 8 Dec. 2026).

Same system prompts and the same blocks of 10 shuffled tweets as the three families (04v3_anotador.py and
04c_codificador.py), one request per block:
  tipologia    150 false positives of the Colombian model   sistema_tipologia.txt       bloques_tipologia.jsonl
  espana       61 Spanish consensus SF                       sistema_espana.txt          bloques_espana.jsonl
  v3_sellado   100 sealed audit tweets                       sistema_v3_congelado.txt    bloques_v3_sellado.jsonl
  v3_ajuste    100 tuning audit tweets                       sistema_v3_congelado.txt    bloques_v3_ajuste.jsonl
The model always reasons (it cannot be switched off) and takes no temperature or seed, so a run is not
reproducible bit by bit. No fallback model is configured, so that every label comes from the model named here: a
declined request is recorded as ERROR.

The API key is read from the environment or from a file, and is never printed, logged or written anywhere.
Uso:  PRIV=/path/to/private python scripts/v3/04f_fable.py --tarea espana [--key-file FILE] [--max-bloques 1]
Salida (private, the notes and raw responses can quote tweets): $PRIV/f_out/<tarea>_fable.csv (id, etiqueta, nota,
        bloque), _crudo.jsonl (raw text and token usage per block)
"""
import argparse
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

import anthropic
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(os.path.dirname(H))
if os.path.isdir(os.path.join(B, "data", "annotation_guidelines")):       # repository: scripts/v3/
    GUIAS = os.path.join(B, "data", "annotation_guidelines")
    PRIV = os.environ.get("PRIV", "/path/to/private")
else:                                                                     # working folder
    GUIAS = os.path.join(B, "vardial_latex", "release", "data", "annotation_guidelines")
    PRIV = os.environ.get("PRIV", os.path.join(B, "private_b"))
COD = os.path.join(GUIAS, "coding")
V3 = os.path.join(GUIAS, "v3", "sistema_v3_congelado.txt")
ET_V3 = {"COP", "EC", "SF", "SH", "SIN_SER", "ERRATA", "OTRA_LENGUA"}
TAREAS = {
    "tipologia": (os.path.join(COD, "sistema_tipologia.txt"), "bloques_tipologia.jsonl",
                  {"SF_REAL", "YUXTAPOSICION", "ERRATA", "OTRA_SER", "SUJETO_CON_VERBO", "HOMOGRAFIA", "IR_U_OTRO",
                   "OTRA_LENGUA", "DUDOSO"}),
    "espana": (os.path.join(COD, "sistema_espana.txt"), "bloques_espana.jsonl",
               {"SF_SIN_MARCA", "SF_MARCA_PENINSULAR", "SF_MARCA_AMERICANA", "NO_SF", "DUDOSO"}),
    "v3_sellado": (V3, "bloques_v3_sellado.jsonl", ET_V3),
    "v3_ajuste": (V3, "bloques_v3_ajuste.jsonl", ET_V3),
}
MODELO = "claude-fable-5-2"
# USD per million tokens (input, cache write, cache read, output), to report what the run cost
PRECIO = {"input_tokens": 8.0, "cache_creation_input_tokens": 10.0, "cache_read_input_tokens": 0.20, "output_tokens": 40.0}


def parsear(texto, ids, etiquetas):
    """Last JSON array of the response; by id, and by position if ids are missing (as in 04c_codificador.py)."""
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
        res[i] = (et if et in etiquetas else "ERROR", str(d.get("nota", "") or ""))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarea", required=True, choices=sorted(TAREAS))
    ap.add_argument("--key-file", default=None, help="file with the API key; without it the SDK reads ANTHROPIC_API_KEY")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--max-bloques", type=int, default=0, help="only the first N blocks still to do (0 = all)")
    ap.add_argument("--hilos", type=int, default=3)
    a = ap.parse_args()
    f_sis, f_blo, etiquetas = TAREAS[a.tarea]
    sis = open(f_sis, encoding="utf-8").read()
    bloques = [json.loads(l) for l in open(os.path.join(PRIV, f_blo), encoding="utf-8")]
    os.makedirs(os.path.join(PRIV, "f_out"), exist_ok=True)
    crudo = os.path.join(PRIV, "f_out", f"{a.tarea}_fable_crudo.jsonl")
    hechos = {}
    if os.path.exists(crudo):
        hechos = {d["bloque"]: d for d in map(json.loads, open(crudo, encoding="utf-8"))}
    falta = [b for b in bloques if b["bloque"] not in hechos]
    if a.max_bloques:
        falta = falta[:a.max_bloques]

    clave = open(a.key_file, encoding="utf-8").read().strip() if a.key_file else None
    client = anthropic.Anthropic(api_key=clave, max_retries=6)

    def pedir(b):
        try:
            r = client.messages.create(
                model=MODELO, max_tokens=16000, output_config={"effort": a.effort},
                system=[{"type": "text", "text": sis, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": "user", "content": b["user"]}])
        except anthropic.RateLimitError as e:
            return {"bloque": b["bloque"], "error": f"rate limit: {e.message}"}
        except anthropic.APIStatusError as e:
            return {"bloque": b["bloque"], "error": f"{e.status_code}: {e.message}"}
        except anthropic.APIConnectionError as e:
            return {"bloque": b["bloque"], "error": f"connection: {e}"}
        texto = "".join(x.text for x in r.content if x.type == "text")
        uso = {k: int(getattr(r.usage, k, 0) or 0) for k in PRECIO}
        return {"bloque": b["bloque"], "crudo": texto, "stop_reason": r.stop_reason, "modelo": r.model,
                "effort": a.effort, "uso": uso, "request_id": r._request_id}

    with ThreadPoolExecutor(a.hilos) as ex, open(crudo, "a", encoding="utf-8") as f:
        for d in ex.map(pedir, falta):
            if "error" in d:
                print(f"bloque {d['bloque']}: {d['error']}", flush=True)
                continue
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            f.flush()
            hechos[d["bloque"]] = d
            print(f"bloque {d['bloque']}: {d['stop_reason']}, {d['uso']}", flush=True)

    usd = sum(d["uso"][k] * PRECIO[k] for d in hechos.values() for k in PRECIO) / 1e6
    print(f"{a.tarea}: {len(hechos)} of {len(bloques)} blocks, about {usd:.2f} USD so far")
    if len(hechos) < len(bloques):
        return
    filas = []
    for b in bloques:
        d = hechos[b["bloque"]]
        assert d["modelo"].startswith(MODELO), d["modelo"]
        res = parsear(d["crudo"], b["ids"], etiquetas) if d["stop_reason"] == "end_turn" else {i: ("ERROR", d["stop_reason"]) for i in b["ids"]}
        for i, (et, nota) in res.items():
            filas.append({"id": i, "etiqueta": et, "nota": nota, "bloque": b["bloque"]})
    out = pd.DataFrame(filas)
    out.to_csv(os.path.join(PRIV, "f_out", f"{a.tarea}_fable.csv"), index=False, lineterminator="\n")
    print(out.etiqueta.value_counts().to_string())


if __name__ == "__main__":
    main()
