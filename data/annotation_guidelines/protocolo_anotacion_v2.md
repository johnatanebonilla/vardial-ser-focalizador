# Protocolo de anotación ciega v2: muestra por ciudad (Tarea 3)

Es el mismo protocolo de `protocolo_anotacion_ciega.md`: las mismas reglas de ciega, el orden EC → SH → SF → COP, las aclaraciones 1 a 5 y la guía como autoridad. Este documento le añade las aclaraciones A–F, propuestas por R-SOC (`revisiones/tarea2_soc.md`), y la columna `tipo_sf`.

Estos tweets vienen de todo el país y en su mayoría **no** son construcciones marcadas. Lo esperable es que muchos sean COP.

## Aclaraciones A–F
- **A.** El *es que* explicativo, al inicio o justo tras el sujeto, es **COP**: *Es que no tengo plata*, *Yo es que no entiendo*. En cambio, si el *es* va entre el verbo y su complemento, es **SF**: *Tengo es que estudiar*, *Dijo fue que no venía*.
- **B.** Las hendidas con *que* galicado o con relativo son **COP**: *Fue en Cali que lo conocí*, *¿Dónde fue que lo dejaste?*, *¿Qué es lo que quieres?*. Una interrogativa con *es* tras el verbo es **SF**: *¿Te dio fue miedo?*, *¿Vos querés es qué?*.
- **C.** El SF admite cualquier forma y concordancia: *Quiero son vacaciones*, *Llegué es ayer*, *Quería era dormir*.
- **D.** El foco puede ser un pronombre o un adverbio y sigue siendo **SF**: *Me gusta es usted*, *Lo vi fue a él*, *Llegó fue tarde*.
- **E.** *Se fue fue pa' Bogotá* es **SF** por el segundo *fue*. El primero es el verbo *ir*.
- **F.** Una cópula sin verbo principal delante es **COP**: *Hoy es mi cumpleaños*.
- Los casos de la piloto, en el mismo sentido:
  - *Cuando… es porque…* es **COP**, porque la EC exige *Si…*.
  - *Si… fue sin querer* es **COP**, porque no lleva *por* ni *porque*.
  - Si hay una relativa libre a cada lado (*El que menos hace es el que más habla*), es **SH**.
  - *Ahí es donde…* y *Porque te conozco es que…* son **COP** (hendidas).

## Columna `tipo_sf` (solo si la etiqueta es SF; si no, se deja vacía)
Tiene tres rasgos separados por `|`:
1. **Forma de ser.** `es` cuando es la forma invariable. `conc` cuando concuerda en tiempo o número con el verbo (*fue, era, son, eran, fueron, sea*).
2. **Tipo de foco.**
   - `obj`: objeto directo.
   - `sp`: sintagma preposicional.
   - `adv`: adverbio o locución adverbial.
   - `inf`: infinitivo.
   - `que`: cláusula con *que*.
   - `pron`: pronombre.
   - `atr`: atributo o predicativo.
   - `suj`: sujeto pospuesto.
   - `otro`.
3. **Posición.** `posv` cuando va tras el verbo, que es lo normal. `prev` cuando va antes del verbo, como en *Es mañana que viene*, si se da.

Ejemplos: *Me dio fue sueño* → `conc|obj|posv`. *Estoy es cansado* → `es|atr|posv`. *Tengo es que estudiar* → `es|que|posv`. *Lo vi fue a él* → `conc|pron|posv`.

## Salida
`anotacion_v2/anotaciones/bloque_NNN_anot.csv` con las columnas `id,etiqueta,tipo_sf,regla_guia,nota`. Debe tener el mismo número de filas y los mismos `id` que el bloque de entrada.
