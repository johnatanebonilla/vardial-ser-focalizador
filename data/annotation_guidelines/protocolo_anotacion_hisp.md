# Protocolo de anotación hisp: muestra de 20 países (VarDial)

Es el mismo protocolo de `protocolo_anotacion_ciega.md` y `protocolo_anotacion_v2.md`: las mismas reglas de ciega, el orden EC → SH → SF → COP, las aclaraciones 1–11 y A–F, la columna `tipo_sf` y la guía como autoridad. Este documento solo añade lo que cambia al pasar de Colombia a 20 países.

> Aclaraciones G1–G4 aprobadas por el investigador el 21-oct-2026.

Los tweets vienen de 20 países (todos menos Colombia) y en su mayoría **no** son construcciones marcadas. En varios países el SF es raro o no existe: lo esperable es que muchos candidatos sean COP. **No se decide la etiqueta por la variedad**: se aplica la guía al texto, sea de donde sea.

## Aclaraciones G
- **G1. Voseo y otras formas regionales.** *sos*, *vos sos*, *querés*, *tenés*… son formas de *ser* y de los verbos, como cualquier otra. *Vos querés es dormir* es **SF**; *Vos sos lo más* es **COP**.
- **G2. Texto que no está en español** (catalán, gallego, portugués, inglés…; p. ej. catalán *es diu*, *és*) → `OTRA_LENGUA`. Se elimina del gold. Un tweet en español con una cita breve en otra lengua se anota normal.
- **G3. *Es que* explicativo peninsular o rioplatense** (*Es que no puedo*, *Pero es que tú no entiendes*) es **COP**, como en la aclaración A.
- **G4. Hendidas con *que* galicado** frecuentes en el Caribe y en México (*Fue ayer que llegó*, *Es por eso que vine*) son **COP**, como en la aclaración B.

## Salida
`annotation/anotaciones/bloque_NNN_anot.csv` con las columnas `id,etiqueta,tipo_sf,regla_guia,nota`.
- `etiqueta` ∈ {COP, EC, SF, SH, SIN_SER, OTRA_LENGUA}.
- Debe tener el mismo número de filas y los mismos `id` que el bloque de entrada.
