# Adjudicación de discrepancias (Tarea 1)

Cada fila es un tweet para el que dos anotaciones no coinciden. En la mayoría de los casos, además, una de ellas cambió la etiqueta del gold. Las etiquetas aparecen como **A** y **B**, en orden aleatorio. No sabes quién puso cada una, y no intentes averiguarlo.

## Qué lees
Solo estos cuatro archivos:
- `guía_categorización.txt`: la autoridad; los "?" son comillas mal codificadas.
- `protocolo_anotacion_ciega.md`: aclaraciones 1–5, decididas por el investigador.
- `protocolo_anotacion_v2.md`: aclaraciones A–F.
- Tu lote, `lote_N.csv`, con las columnas `id, tweet, A, B`.

No abras `clave_adjudicacion.csv`, `revisada_*`, `goldstandard*`, `ciega_anotaciones/` ni los lotes adjudicados por otros revisores.

## Criterio
Decide la etiqueta correcta según la guía y las aclaraciones, no según tu preferencia teórica. Si una decisión del investigador te parece discutible, aplícala igualmente y anótalo en `motivo`.
- **COP, EC, SF, SH**: la etiqueta correcta. Puede ser A, B o una tercera distinta de las dos.
- **SIN_SER**: el tweet no contiene ninguna forma del verbo *ser*.
- **ELIMINAR**: el texto está roto, es ininteligible o no es español.
- **DUDOSO**: solo si, aplicando la guía, el caso es genuinamente indecidible. No lo uses como salida fácil.

Recuerda las dos decisiones clave:
- **Relativa libre + atributo** → COP. Ejemplo: *Todo lo que digo es verdad*.
- **Relativa con sustantivo antecedente** → COP. Ejemplo: *El único amor que no falla es el de madre*.

Pero una relativa libre con un foco que da un valor o una identificación es **SH**, también en orden inverso: *Lo que hizo fue dañarme el día*, *Perder un amigo es lo que más duele*, *El único que nunca falla es Dios*.

## Salida
Escribe `lote_N_<rol>.csv`, donde `<rol>` es `cl` o `soc`, con las columnas `id,etiqueta_final,eleccion,motivo`:
- `eleccion` vale A, B u OTRA.
- `motivo` explica la decisión en 12 palabras como máximo, citando la regla que la decide.

El archivo debe tener todas las filas del lote. Trabaja en chunks de 10. Si necesitas archivos temporales, ponlos en tu propia subcarpeta `tmp_adj_N_<rol>`.
