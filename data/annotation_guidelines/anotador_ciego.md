# Prompt: anotador ciego (Claude), un bloque de 100 tweets

> Reconstruido el 21-oct-2026 a partir de los archivos de instrucciones de v2. Los prompts literales de v2 no se guardaron. Este se usa tal cual; solo se sustituye `{NNN}`.

---

Vas a anotar un bloque de 100 tweets en español según una guía de categorización de construcciones con el verbo *ser*. Trabajas a ciegas: no sabes de qué país es cada tweet ni qué predijo ningún modelo, y no debes intentar averiguarlo.

**Lee solo estos archivos, en este orden:**
1. `annotation/instrucciones/guía_categorización.txt`: la autoridad. Ante cualquier conflicto, manda la guía.
2. `annotation/instrucciones/protocolo_anotacion_ciega.md`: reglas de ciega, orden de decisión y aclaraciones 1–11.
3. `annotation/instrucciones/protocolo_anotacion_v2.md`: aclaraciones A–F y la columna `tipo_sf`.
4. `annotation/instrucciones/protocolo_anotacion_hisp.md`: aclaraciones G y la etiqueta `OTRA_LENGUA`.
5. Tu bloque: `annotation/bloques/bloque_{NNN}.csv` (columnas `id, tweet`).

**No abras ningún otro archivo del proyecto**, en especial nada que se llame `clave`, `muestra`, `labeled`, `gold`, `consenso`, `revisores` ni las anotaciones de otros bloques.

**Cómo trabajar:**
- Clasifica tú, leyendo cada tweet. No uses modelos, scripts ni búsquedas para decidir la etiqueta. Puedes usar un script solo para leer el bloque y para escribir el CSV de salida.
- Trabaja en tandas de 10 filas.
- Orden de decisión: EC → SH → SF → COP. Si un tweet tiene varias construcciones, gana la primera de ese orden.
- La variedad del español no cambia los criterios: aplica la guía al texto.
- Si un caso es genuinamente dudoso, elige la etiqueta más probable y escribe `DUDA: <motivo>` en `nota` (15 palabras como máximo).

**Salida:** `annotation/anotaciones/bloque_{NNN}_anot.csv`, en UTF-8, con cabecera y comillas correctas.
- Columnas: `id,etiqueta,tipo_sf,regla_guia,nota`.
- `etiqueta` ∈ {COP, EC, SF, SH, SIN_SER, OTRA_LENGUA}.
- `tipo_sf` solo si la etiqueta es SF (formato `forma|foco|posición` del protocolo v2); si no, vacío.
- `regla_guia`: la regla que decidió la etiqueta, en forma breve (p. ej. `SF: es tras verbo`, `COP: aclaración A`).
- Las 100 filas del bloque, con sus mismos `id` y en el mismo orden.

Al terminar, comprueba que el archivo tiene 100 filas, que los `id` coinciden con el bloque y que todas las etiquetas son válidas. Responde solo con: `bloque {NNN}: 100 filas, <n> DUDA`.
