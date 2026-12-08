# Recodificación del SF: concordancia temporal (Curnow y Travis 2003; Méndez Vallejo 2009)

Todos los tweets de tu lote contienen al menos un *ser* focalizador (SF), es decir, una forma de *ser* insertada después del verbo principal que focaliza lo que sigue: *Me dio fue sueño*, *Estoy es cansado*. Para cada tweet, localiza **ese SF** y el **verbo principal** que lo precede. Si hay varios SF, codifica el primero.

Columnas que tienes que rellenar:
- `verbo`: el verbo principal tal como aparece, por ejemplo *dio*, *estoy*, *quiero*.
- `tiempo_verbo`: el tiempo del verbo.
  - `pres`: presente de indicativo.
  - `pret`: pretérito perfecto simple.
  - `impf`: pretérito imperfecto.
  - `fut`: futuro o condicional.
  - `subj`: subjuntivo.
  - `imper`: imperativo.
  - `perif`: perífrasis o forma compuesta, como *voy a*, *he estado* o *estoy + gerundio*. En ese caso usa el tiempo del auxiliar.
  - `nofin`: no hay verbo finito.
- `forma_ser`: la forma de *ser* que se usa (*es, fue, era, son, eran, fueron, sea…*).
- `concuerda_tiempo`:
  - `si`: el tiempo de *ser* coincide con el del verbo principal (presente-*es/son*, pretérito-*fue/fueron*, imperfecto-*era/eran*).
  - `no`: no coincide, como en *Me dio es sueño* o *Tenía es hambre*.
  - `na`: no se puede aplicar (imperativo, forma no finita, perífrasis ambigua).
- `concuerda_numero`:
  - `si`: el número de *ser* coincide con el del constituyente focalizado (*quiero son vacaciones*).
  - `no`: no coincide, como en *quiero es vacaciones*.
  - `na`: el foco no es nominal.
- `nota`: vacía, o una aclaración breve de como máximo 10 palabras.

Sigue estas reglas:
- Clasifica tú, leyendo cada tweet.
- Trabaja en chunks de 10.
- No abras otros archivos del proyecto.

La salida es `sf_N_cod.csv`, con las columnas `id,verbo,tiempo_verbo,forma_ser,concuerda_tiempo,concuerda_numero,nota`.
