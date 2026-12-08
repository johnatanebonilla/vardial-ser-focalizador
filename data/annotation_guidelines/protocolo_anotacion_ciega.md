# Protocolo de anotación ciega (v2)

Complementa `guía_categorización.txt`. **No la sustituye**: ante cualquier conflicto entre los dos documentos, manda la guía. Las aclaraciones de este protocolo fueron decididas por el investigador el 25-sep-2026, a partir del piloto de 500 textos.

## Reglas de ciega
- Lee solo la guía, este protocolo y tu bloque (`id, tweet`).
- No abras ningún otro archivo del proyecto, en especial nada que se llame `clave`, `revisada.xlsx`, `goldstandard`, `splits`, `labeled_corpus`, `errores` o `ciega_anotaciones` de otros bloques.
- Clasifica tú, leyendo cada tweet. No uses modelos ni scripts para clasificar.
- Trabaja en chunks de 10 filas.

## Orden de decisión: EC → SH → SF → COP
- **EC**: *Si… es/fue/será (por)que…*, *Si… es por…*; *Si hay algo/alguien que… es…*; *Si de algo… es…*; *Si en alguien… es en…*.
  - *Si…* seguido de *es* + adjetivo, sin *porque/por*, **no** es EC.
- **SH**: relativa **libre**, sin antecedente (*lo que, el que, la que, los que, quien, lo único que, el único que, lo primero que*) + VERBO CONJUGADO + *ser* + foco que da un **valor** o una identificación.
  - *Lo que pasa/ocurre/sucede es que* es SH.
  - También cuenta el orden inverso (*Plata es lo que necesito*).
- **SF**: *es/fue/era/son* insertado tras el verbo principal que focaliza lo que sigue (*Me dio fue sueño*). Si se quita, la oración conserva el sentido.
- **COP**: todo lo demás que contenga *ser*.

## Aclaraciones del piloto (decisión del investigador)
1. **Relativa libre + ATRIBUTO → COP.** Si lo que sigue a la cópula es una propiedad y el relativo se puede sustituir por *eso* sin cambiar el sentido, es COP. Ejemplos: *Lo que te digo es la pura verdad*, *Todo lo que yo digo es verdad*, *Lo poco que tengo es tan poco que…*, *Todo lo que siento es especial*, *No todo lo que brilla es oro*.
   - Si el constituyente postcópula es un valor o una identificación que no se puede predicar de *eso*, es SH: *Lo que quiero es descansar*, *Lo que necesito es que me llames*.
2. **Relativa con sustantivo antecedente explícito → COP**, aunque la construcción sea especificacional. Ejemplos: *El único amor que no falla es el de madre*, *La única lucha que se pierde es la que se abandona*, *El único defecto que te veo es que no estás*, *La persona que llegó primero es mi hermana*.
   - *El único que llegó fue Juan* y *La única que me ayudó fue mi mamá* (sin sustantivo) siguen siendo SH.
3. **Sin ninguna forma de *ser*** (es, fue, era, son, soy, eres, somos, sea, será, sería, fuera, siendo, sido, ser…) → `SIN_SER`.
   - *Se fue* (del verbo ir) y *Sí* no cuentan como *ser*.
4. Un tweet con varias oraciones recibe la construcción marcada que contenga, con prioridad EC > SH > SF > COP.
5. Si un caso es genuinamente dudoso, elige la etiqueta más probable y escribe `DUDA: <motivo>` en la nota.

## Salida
Un CSV por bloque en `data_2026/ciega_anotaciones/bloque_NNN_anot.csv` (UTF-8, con cabecera y comillas correctas).
- Columnas: `id,etiqueta,regla_guia,nota`.
- `etiqueta` ∈ {COP, EC, SF, SH, SIN_SER}.
- `regla_guia` es la regla que decidió la etiqueta, en forma breve.
- `nota` va vacía, salvo cuando hay duda (15 palabras como máximo).
- El archivo debe tener las 100 filas del bloque con sus mismos `id`.

## Aclaraciones de la adjudicación (decididas por el investigador el 25-sep-2026)
6. ***Cuando… es cuando…*** es **COP**. Es una hendida adverbial, como *Ahí es donde…* o *Cuando… es porque…*.
7. ***Lo más/lo mejor/lo peor + ADJ + que + verbo conjugado*** (*Lo más hermoso que tengo es mi sobri*, *Es lo peor que le puedes hacer*) es **COP**. Se aplica la regla *lo + adjetivo* de la guía.
8. **Relativa libre + sustantivo abstracto.** Si el sustantivo califica (*verdad, mentira, locura, un favor, candela*), es **COP**. Si nombra lo que llena el hueco de la relativa (*lo que siento es amor*, *lo que me da es risa*, *todo lo que veo es oscuridad*, *lo que leía era el típico chat*), es **SH**.
9. **Sustantivo con relativa a la izquierda y relativa libre a la derecha** (*Gente que solo piensa en sí misma es lo que abunda*, *Esos besitos que me dan son los que me enamoran*) es **SH en orden inverso**. La aclaración 2 solo se aplica cuando el sustantivo es el antecedente de la relativa que acompaña a la cópula.
10. **Relativa libre + *es porque / es por algo / es para*** (*Lo que llega es por algo*) es **COP**. Fue el criterio unánime de los revisores.
11. **Si la etiqueta depende de interpretar una errata** (*es* por *ese* o por *en*, *está* por *esta*), el texto se **elimina** del gold.
