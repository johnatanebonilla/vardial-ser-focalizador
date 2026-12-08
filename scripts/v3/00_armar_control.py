"""Control de la guía (VarDial): la guía revisada sin la prueba de eliminación (G5).

Builds the control system prompt from the released files of the revised guideline (guide + revised protocol + output
block, data/annotation_guidelines/v3/) by removing only what belongs to the deletion test:
  1. the sentence "Además debe pasar la prueba G5." in the SF definition, replaced by the wording of the earlier
     protocol ("Si se quita, la oración conserva el sentido.");
  2. the whole section "G5. Prueba de dependencia" with its five points and six examples;
  3. the clause ", siempre que pase G5" in clarification 13 and the mention of G5 in the introduction;
  4. in the output block, the mention of the test and the field `prueba`.
Labels (ERRATA included), clarifications, order of decision, blocks and output format stay the same.

Uso:  python scripts/v3/00_armar_control.py
Salida: sistema_control.txt, protocolo_control.md, salida_control.md y diferencias.txt, en data/annotation_guidelines/v3/.
        The script prints the SHA-256 hash of sistema_control.txt, which is the one in
        data/preregistration/hashes_plan_control_guia.txt (f3af67...).
"""
import difflib
import hashlib
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")           # the differences have → and accents; a cp1252 console cannot print them
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = os.path.join(REPO, "data", "annotation_guidelines", "v3")
H = G
leer = lambda f: open(os.path.join(G, f), encoding="utf-8").read().replace("\r\n", "\n")

p0 = leer("protocolo_v3.md")
s0 = leer("salida_v3.md")
p = p0
cambios = [
    (" Además debe pasar la prueba G5.", " Si se quita, la oración conserva el sentido."),
    (", siempre que pase G5", ""),
    (" Añade la prueba de dependencia (G5) y la etiqueta ERRATA.", " Añade la etiqueta ERRATA."),
]
for a, b in cambios:
    assert p.count(a) == 1, a
    p = p.replace(a, b)
i, j = p.index("## G5."), p.index("## Aclaraciones")
p = p[:i] + p[j:]
assert "G5" not in p and "prueba" not in p.lower(), [l for l in p.split("\n") if "G5" in l or "prueba" in l.lower()]

s = s0.replace(" (orden EC → SH → SF → COP y prueba G5 para SF)", " (orden EC → SH → SF → COP)")
s = "\n".join(l for l in s.split("\n") if not l.startswith("Para cada tuit con una forma de *ser* tras un verbo"))
s = s.replace('"prueba": "oración sin ser; función de X", ', "")
assert "prueba" not in s and "G5" not in s, s

open(os.path.join(H, "protocolo_control.md"), "w", encoding="utf-8", newline="\n").write(p)
open(os.path.join(H, "salida_control.md"), "w", encoding="utf-8", newline="\n").write(s)
partes = [("guía_categorización.txt", leer("guía_categorización.txt")), ("protocolo_v3.md", p), ("salida_v3.md", s)]
sis = "\n\n".join(f"# ARCHIVO: {n}\n\n{t}" for n, t in partes)
open(os.path.join(H, "sistema_control.txt"), "w", encoding="utf-8", newline="\n").write(sis)
ref = "\n\n".join(f"# ARCHIVO: {n}\n\n{t}" for n, t in
                  [("guía_categorización.txt", leer("guía_categorización.txt")), ("protocolo_v3.md", p0), ("salida_v3.md", s0)])
d = list(difflib.unified_diff(ref.split("\n"), sis.split("\n"), "sistema_v3 (revisada)", "sistema_control", lineterm="", n=0))
open(os.path.join(H, "diferencias.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(d) + "\n")
print("revisada sha256", hashlib.sha256(ref.encode()).hexdigest()[:16], "| control sha256", hashlib.sha256(sis.encode()).hexdigest())
print(f"líneas quitadas {sum(l.startswith('-') and not l.startswith('---') for l in d)}, añadidas {sum(l.startswith('+') and not l.startswith('+++') for l in d)}")
print("\n".join(l[:150] for l in d if l[:1] in "+-" and l[:3] not in ("+++", "---")))
