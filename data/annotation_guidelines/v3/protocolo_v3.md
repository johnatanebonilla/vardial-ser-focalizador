# Protocolo de anotación v3 (VarDial 2027)

Complementa `guía_categorización.txt`, que manda ante cualquier conflicto. Reúne en un solo documento lo que antes estaba repartido en tres protocolos: las aclaraciones 1–10 del 25 sep. 2026, A–F y G1–G4. Añade la prueba de dependencia (G5) y la etiqueta ERRATA. Es el mismo texto para todos los anotadores, humanos o modelos.

## Etiquetas
`EC`, `SH`, `SF`, `COP`, `SIN_SER`, `ERRATA`, `OTRA_LENGUA`.

## Orden de decisión: EC → SH → SF → COP
- **EC**: *Si… es/fue/será (por)que…*, *Si… es por…*; *Si hay algo/alguien que… es…*; *Si de algo… es…*; *Si en alguien… es en…*. *Si…* seguido de *es* + adjetivo, sin *porque* ni *por*, no es EC.
- **SH**: relativa libre, sin antecedente (*lo que, el que, la que, los que, quien, lo único que, el único que, lo primero que*), + verbo conjugado + *ser* + foco que da un valor o una identificación. *Lo que pasa/ocurre/sucede es que* es SH. También cuenta el orden inverso (*Plata es lo que necesito*).
- **SF**: una forma de *ser* insertada tras el verbo principal que focaliza lo que sigue (*Me dio fue sueño*). Además debe pasar la prueba G5.
- **COP**: todo lo demás que contenga *ser*.

Un tuit con varias oraciones recibe la construcción marcada que contenga, con la prioridad EC > SH > SF > COP. La etiqueta no se decide por el país ni por la variedad: se aplica la guía al texto.

## G5. Prueba de dependencia (tuits sin puntuación)
Una secuencia V + *ser* + X es SF solo si X es un constituyente de la misma oración que V: complemento, atributo o predicativo, o adjunto del verbo o de la perífrasis.
1. Borra la forma de *ser*. Si queda una sola oración gramatical con el mismo significado y X cumple una función de V, es **SF**.
2. Si al borrarla X no encaja como complemento ni como adjunto de V, y delante de *ser* se puede reponer un sujeto (*eso*, *la razón*, *lo que pasa*) o un punto, son dos oraciones yuxtapuestas. Es **COP**.
3. Si al borrarla solo falta un determinante o una preposición que X necesita (*me duele pie*, *vivo Madrid*), y *es* se lee como *el, en, ese, esa, este, esta* con un cambio de una o dos letras, es una errata. La etiqueta es **ERRATA**. El SF conserva el determinante y la preposición (*me duele es el pie*, *vivo es en Madrid*). Un nombre sin determinante que V admite (*me da risa*, *tengo hambre*, *quiero café*) no es errata.
4. Si V ya tiene todos sus complementos o no admite ninguno más, o si lo que sigue a *ser* es una predicación nueva sobre alguien o algo (*es un…*, *es* + adjetivo, *es* + oración con su propio verbo), X no es un constituyente de V. Es **COP**.
5. La falta de puntuación no cuenta ni a favor ni en contra. Si X es una causal (*me fui es porque…*) o un adverbio que puede ser comentario (*llegué es tardísimo*), y no hay concordancia temporal (*fue porque*) ni contraste correctivo, elige la etiqueta más probable y escribe `DUDA` en la nota.

Son SF: *ahora me dio fue por dormir todo el dia* (*me dio por dormir*); *yo vivo es en la 80 no en la 30* (*vivo en la 80*); *tengo es que estudiar pa el parcial* (*tengo que estudiar*).
No son SF: *no estoy llorando es alergia* (cabe *Es alergia*: COP); *me duele es pie desde ayer* (*es* por *el*: ERRATA); *me encanta esa cancion es lo maximo* (el sujeto de *es* es *esa canción*: COP).

## Aclaraciones
1. **Relativa libre + atributo → COP.** Si lo que sigue a la cópula es una propiedad y el relativo se puede sustituir por *eso* sin cambiar el sentido, es COP (*Lo que te digo es la pura verdad*, *No todo lo que brilla es oro*). Si es un valor o una identificación que no se puede predicar de *eso*, es SH (*Lo que quiero es descansar*).
2. **Relativa con sustantivo antecedente explícito → COP** (*El único amor que no falla es el de madre*, *La persona que llegó primero es mi hermana*). *El único que llegó fue Juan*, sin sustantivo, sigue siendo SH.
3. **Sin ninguna forma de *ser*** (es, fue, era, son, soy, eres, somos, sea, será, sería, fuera, siendo, sido, ser…) → `SIN_SER`. *Se fue* (del verbo *ir*) y *Sí* no cuentan como *ser*.
4. ***Cuando… es cuando…*** es COP, como *Ahí es donde…* o *Cuando… es porque…*.
5. ***Lo más/lo mejor/lo peor + adjetivo + que + verbo conjugado*** (*Lo más hermoso que tengo es mi sobri*) es COP.
6. **Relativa libre + sustantivo abstracto.** Si el sustantivo califica (*verdad, mentira, locura, un favor*), es COP. Si nombra lo que llena el hueco de la relativa (*lo que siento es amor*, *lo que me da es risa*), es SH.
7. **Sustantivo con relativa a la izquierda y relativa libre a la derecha** (*Gente que solo piensa en sí misma es lo que abunda*) es SH en orden inverso.
8. **Relativa libre + *es porque*, *es por algo* o *es para*** (*Lo que llega es por algo*) es COP.
9. **Errata.** Si la etiqueta depende de interpretar una errata (*es* por *ese* o por *en*, *está* por *esta*), la etiqueta es `ERRATA`.
10. ***Es que* explicativo**, al inicio o justo tras el sujeto, es COP (*Es que no tengo plata*, *Yo es que no entiendo*, *Pero es que tú no entiendes*). Si el *es* va entre el verbo y su complemento, es SF (*Tengo es que estudiar*, *Dijo fue que no venía*).
11. **Hendidas con *que* galicado o con relativo** son COP (*Fue en Cali que lo conocí*, *Es por eso que vine*, *¿Qué es lo que quieres?*). Una interrogativa con *es* tras el verbo es SF (*¿Te dio fue miedo?*).
12. El SF admite cualquier forma y concordancia (*Quiero son vacaciones*, *Llegué es ayer*, *Quería era dormir*).
13. El foco puede ser un pronombre o un adverbio y sigue siendo SF (*Me gusta es usted*, *Lo vi fue a él*), siempre que pase G5.
14. *Se fue fue pa' Bogotá* es SF por el segundo *fue*; el primero es el verbo *ir*.
15. Una cópula sin verbo principal delante es COP (*Hoy es mi cumpleaños*).
16. **Voseo y otras formas regionales.** *sos*, *vos sos*, *querés*, *tenés* son formas de *ser* y de los verbos como cualquier otra (*Vos querés es dormir*: SF; *Vos sos lo más*: COP).
17. **Texto que no está en español** (catalán, gallego, portugués, inglés…) → `OTRA_LENGUA`. Un tuit en español con una cita breve en otra lengua se anota normal.

## Duda
Si un caso es genuinamente dudoso, elige la etiqueta más probable y escribe `DUDA: <motivo>` en la nota (15 palabras como máximo).
