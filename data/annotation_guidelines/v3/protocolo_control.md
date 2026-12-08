# Protocolo de anotación v3 (VarDial 2027)

Complementa `guía_categorización.txt`, que manda ante cualquier conflicto. Reúne en un solo documento lo que antes estaba repartido en tres protocolos: las aclaraciones 1–10 del 25 sep. 2026, A–F y G1–G4. Añade la etiqueta ERRATA. Es el mismo texto para todos los anotadores, humanos o modelos.

## Etiquetas
`EC`, `SH`, `SF`, `COP`, `SIN_SER`, `ERRATA`, `OTRA_LENGUA`.

## Orden de decisión: EC → SH → SF → COP
- **EC**: *Si… es/fue/será (por)que…*, *Si… es por…*; *Si hay algo/alguien que… es…*; *Si de algo… es…*; *Si en alguien… es en…*. *Si…* seguido de *es* + adjetivo, sin *porque* ni *por*, no es EC.
- **SH**: relativa libre, sin antecedente (*lo que, el que, la que, los que, quien, lo único que, el único que, lo primero que*), + verbo conjugado + *ser* + foco que da un valor o una identificación. *Lo que pasa/ocurre/sucede es que* es SH. También cuenta el orden inverso (*Plata es lo que necesito*).
- **SF**: una forma de *ser* insertada tras el verbo principal que focaliza lo que sigue (*Me dio fue sueño*). Si se quita, la oración conserva el sentido.
- **COP**: todo lo demás que contenga *ser*.

Un tuit con varias oraciones recibe la construcción marcada que contenga, con la prioridad EC > SH > SF > COP. La etiqueta no se decide por el país ni por la variedad: se aplica la guía al texto.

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
13. El foco puede ser un pronombre o un adverbio y sigue siendo SF (*Me gusta es usted*, *Lo vi fue a él*).
14. *Se fue fue pa' Bogotá* es SF por el segundo *fue*; el primero es el verbo *ir*.
15. Una cópula sin verbo principal delante es COP (*Hoy es mi cumpleaños*).
16. **Voseo y otras formas regionales.** *sos*, *vos sos*, *querés*, *tenés* son formas de *ser* y de los verbos como cualquier otra (*Vos querés es dormir*: SF; *Vos sos lo más*: COP).
17. **Texto que no está en español** (catalán, gallego, portugués, inglés…) → `OTRA_LENGUA`. Un tuit en español con una cita breve en otra lengua se anota normal.

## Duda
Si un caso es genuinamente dudoso, elige la etiqueta más probable y escribe `DUDA: <motivo>` en la nota (15 palabras como máximo).
