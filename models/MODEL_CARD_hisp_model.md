---
language:
- es
library_name: transformers
pipeline_tag: text-classification
base_model: pysentimiento/robertuito-base-cased
tags:
- spanish
- dialectology
- language-variation
- twitter
- ser-focalizador
metrics:
- f1
---

# hisp-model

Clasificador de construcciones con *ser* en tuits de 21 países hispanohablantes. Amplía [COL-model-v2](https://huggingface.co/ANONYMOUS/COL-model-v2), entrenado solo con datos de Colombia, para estudiar la distribución del *ser* focalizador (SF) en todo el dominio hispánico (*Me dio fue sueño*, *Estoy es cansado*). El modelo asigna a cada tuit una de estas cuatro clases:

| etiqueta | construcción | ejemplo |
|---|---|---|
| `SF` | *ser* focalizador | *Me estoy **es** muriendo* |
| `SH` | seudohendida | *Lo que yo quiero **es** estar contigo* |
| `EC` | enfática condicional | *Si me caí **es** porque estaba caminando* |
| `COP` | cópula ordinaria y demás usos de *ser* | *La vida **es** dura* |

## Por qué un modelo nuevo

El SF es frecuente en Colombia, Venezuela y Panamá, y raro o ausente en el resto. Entrenado solo con Colombia, COL-model-v2 conserva la exhaustividad fuera del país, pero pierde precisión donde la construcción es rara. Allí, la mayoría de sus SF predichos son cópulas o *es que* explicativos. Este modelo añade al entrenamiento tuits anotados de otros 20 países. En una ablación, los tuits sin SF de esas variedades suben la precisión del SF fuera de Colombia de 0,51 a 0,90 y bajan la exhaustividad de 0,85 a 0,68. Con sus SF también, que es la configuración de este modelo, la precisión es 0,79, la exhaustividad 0,80 y la F1 0,795, frente a 0,49, 0,88 y 0,630 de COL-model-v2. Son medias de tres semillas en la prueba geográfica sin Colombia (8.146 tuits), ponderadas por la probabilidad de inclusión de cada tuit y medidas frente al consenso de los modelos de lenguaje. La semilla publicada (42) da 0,79, 0,80 y 0,795. Sin ponderar, la F1 pasa de 0,51 a 0,72.

Frente a las etiquetas humanas de la auditoría (115 tuits de las particiones de prueba, sin ponderar), la precisión es 0,20 para COL-model-v2, 0,65 con solo los tuits sin SF y 0,44 para este modelo, y la F1 es 0,33, 0,67 y 0,58. Las etiquetas humanas respaldan la ganancia que dan los tuits sin SF, pero no la de los SF añadidos.

## Modelo

Es un ajuste fino de [RoBERTuito](https://huggingface.co/pysentimiento/robertuito-base-cased) (semilla 42, el mejor de 3 semillas, por delante de BETO). Los textos se preprocesan con `pysentimiento.preprocessing.preprocess_tweet`, igual que en el entrenamiento.

## Datos

- **Corpus.** Tuits geolocalizados de dos colecciones recogidas en trabajos anteriores, que no se mezclan. La de 21 países (Jiménez et al., 2018), con 216,7 millones de tuits de 2010 a 2016, se usa para comparar países, y de ella sale la muestra de los otros 20 países. La colombiana (Rodríguez-Díaz et al., 2018) se usa solo para Colombia. Los textos no se redistribuyen; el acceso se solicita a sus compiladores.
- **Subcorpus con *ser*.** Son 38,5 millones de tuits. Se extrajeron con una expresión regular y spaCy (`es_dep_news_trf`), este último solo para las formas ambiguas (*fue*, *era*, *son*).
- **Datos de entrenamiento.** Son 27.519 tuits:
  - **Colombia.** El conjunto de referencia de COL-model-v2, 11.449 tuits, con sus mismas particiones.
  - **Otros 20 países.** 16.070 tuits de una muestra estratificada por la probabilidad de SF. Se etiquetaron con la misma guía, por mayoría de tres modelos de lenguaje de familias distintas (Claude, Gemma y Mistral), con revisión de los casos sin consenso.
- **Particiones.** Hay 12.769 tuits de entrenamiento y 2.563 de validación. Para evaluar, hay 2.548 de prueba y otros 9.639 de prueba geográfica, una mitad de la muestra de cada país reservada para evaluar.

## Evaluación

Prueba geográfica (9.639 tuits, semilla 42, sin ponderar), comparado con COL-model-v2:

| conjunto | macro-F1 hisp | macro-F1 COL-model-v2 | F1 SF hisp | F1 SF COL-model-v2 |
|---|---|---|---|---|
| todos los países | 0,886 | 0,764 | 0,830 | 0,664 |
| sin Colombia | 0,857 | 0,711 | 0,724 | 0,510 |
| Colombia | 0,853 | 0,919 | 0,956 | 0,946 |

En la partición de prueba de Colombia (1.416 tuits), los dos modelos dan una macro-F1 de 0,984. Al excluir un país del entrenamiento (leave-one-country-out, tres semillas), la F1 de SF en el conjunto de los 20 países sin Colombia cambia en +0,004 [−0,006, +0,014]. Por país, la diferencia media va de −0,07 en Paraguay a +0,06 en Uruguay, y en 17 de los 21 países el rango de las tres semillas incluye el cero. Sin Colombia en el entrenamiento, la F1 en Colombia baja de 0,964 a 0,941. Frente a las etiquetas humanas, los modelos entrenados sin el país puntúan algo menos (F1 0,54 frente a 0,58). La mejora conjunta no depende, por tanto, de tener datos del propio país, al menos frente al consenso.

## Uso

```python
from transformers import pipeline
from pysentimiento.preprocessing import preprocess_tweet

clf = pipeline("text-classification", model="ANONYMOUS/hisp-model")
clf(preprocess_tweet("Me estoy es muriendo"))
```

## Limitaciones

- **Datos.** Solo se ha validado con tuits de 2010 a 2016. No se ha probado en otros registros ni épocas.
- **Países con SF raro.** El modelo sigue sobrestimando la tasa de SF en los países donde la construcción es rara. Allí su tasa llega al doble de la estimada por diseño con la anotación. Las tasas corregidas con la auditoría humana son aún menores, de 0,14 a 0,32 ‰ frente a 0,38 a 1,05 ‰ del modelo (sin Bolivia ni Cuba). Para comparar países conviene calibrar con una muestra anotada.
- **Una etiqueta por tuit.** Si un tuit contiene varias construcciones, gana la que aparece primero en el orden EC > SH > SF > COP.
- **SH restringida.** Solo cuentan las seudohendidas especificativas, las que tienen correlato con SF. Las que caracterizan al sujeto se etiquetan como COP.
- **Anotación automática.** La anotación de los 20 países nuevos la hicieron modelos de lenguaje. En Colombia se calibraron con 600 tuits etiquetados a mano por dos lingüistas (κ de 0,74 a 0,88 según el modelo). Fuera de Colombia, dos lingüistas auditaron a ciegas 200 tuits, primero por separado (κ de Cohen = 0,94) y después acordando los casos restantes. Frente a esas etiquetas, el consenso de los modelos tiene κ = 0,44 [0,33, 0,54]. La auditoría confirma 24 de los 50 SF en que coinciden los tres modelos (8 de 27 en los países donde el SF es más raro) y encuentra SF en 4 de 50 tuits que el consenso rechaza. Los SF de fuera de Colombia con que se entrenó el modelo arrastran ese error.
- **Clases sin `SIN_SER`.** El modelo supone que el tuit contiene *ser*. Aplicado a tuits sin *ser*, sus etiquetas no tienen sentido.

## Referencias del corpus

Jiménez et al. (2018). Automatic detection of regional words for Pan-Hispanic Spanish on Twitter. En *Advances in Artificial Intelligence, IBERAMIA 2018*, Lecture Notes in Computer Science 11238, 404–416. Springer.

Rodríguez-Díaz et al. (2018). Dialectones: Finding statistically significant dialectal boundaries using Twitter data. *Computación y Sistemas*, *22*(4), 1213–1222.
