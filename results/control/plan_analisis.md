# Plan de análisis de los controles de la ablación y del LOCO con tres semillas (VarDial 2027)

Escrito el 20 nov. 2026, antes de entrenar ningún modelo de este bloque. Responde a una revisión previa al envío (debilidad 2). Si algo se desvía, se anota al final con fecha.

## Pregunta
En la ablación del paper, añadir a Colombia los tuits no SF de los otros 20 países (`solo_neg`) sube la precisión de SF fuera de Colombia de .51 a .90. Esos negativos se eligieron con el propio modelo colombiano y además bajan la proporción de SF en el entrenamiento (del 27,0 % al 15,8 %). La mejora puede deberse a tres cosas distintas:
1. al cambio de la proporción de clases;
2. a ver negativos de otras variedades, sean cuales sean;
3. a ver negativos de otras variedades que contienen la secuencia verbo + *es* + sintagma (negativos difíciles).

## Configuraciones
Todas con RoBERTuito, los hiperparámetros de `06_train.py` y las semillas 42, 1337 y 2024. Test y test_geo no cambian.

| Configuración | train (SF %) | Qué añade a Colombia | Estado |
|---|---|---|---|
| `solo_col` | 7.108 (27,0) | nada | ya entrenada |
| `col_prior` | 12.162 (15,8) | 5.054 tuits colombianos no SF repetidos, con las mismas etiquetas que los negativos de `solo_neg` | nueva |
| `neg_faciles` | 8.498 (22,6) | 1.390 no SF de otros países de los estratos SH, EC, S3, S4 y C0 (probabilidad de SF < .05), con las mismas etiquetas que los difíciles | nueva |
| `neg_dificiles` | 8.498 (22,6) | los 1.390 no SF de otros países de los estratos E0, S1 y S2 (probabilidad de SF ≥ .05) | nueva |
| `solo_neg` | 12.162 (15,8) | los 5.054 no SF de otros países | ya entrenada |

El muestreo de `neg_faciles` y `col_prior` usa la semilla 0 y es el mismo para las tres semillas de entrenamiento (`06g_control.py`).

No se puede añadir un conjunto nuevo de negativos difíciles colombianos, como pide el revisor: los que existen ya están en el entrenamiento colombiano y no hay más tuits colombianos etiquetados. `col_prior` y `neg_faciles` son los controles posibles con las etiquetas que existen.

## Métrica principal
Precisión, exhaustividad y F1 de SF en test_geo fuera de Colombia (8.146 tuits), ponderadas por 1/π, frente al consenso. Es la misma medida de la tabla 2 del paper. Se da la media de las tres semillas, con intervalos del bootstrap bayesiano estratificado de `03_ic_ponderadas.py` (2.000 réplicas) y diferencias pareadas:
- `col_prior` − `solo_col` (efecto de la proporción de clases);
- `neg_faciles` − `solo_col` (efecto de otras variedades sin la secuencia);
- `neg_dificiles` − `neg_faciles` (efecto de la secuencia, con tamaño, etiquetas y proporción iguales);
- `solo_neg` − `neg_dificiles` (lo que añaden los demás negativos).

## Métrica secundaria
Precisión, exhaustividad y F1 de SF frente a las etiquetas humanas de la auditoría que caen en test y test_geo (115 tuits, 19 SF), sin ponderar, como en `02_modelos_vs_humano.py`.

## LOCO
Para cada uno de los 21 países, el modelo completo sin ese país, con las semillas 1337 y 2024 (la 42 existe). Se informa, por país y en conjunto, la diferencia de F1 de SF entre LOCO y el modelo completo de la misma semilla, con media, mínimo y máximo de las tres semillas y un intervalo bootstrap de la diferencia conjunta.

## Qué se informa
Todas las configuraciones y todas las diferencias, salgan como salgan, en la tabla 2 o en un apéndice. No se añaden configuraciones después de ver los resultados. Si `neg_dificiles` no supera a `neg_faciles`, el paper dirá que la mejora viene de los negativos de otras variedades en general y no de la secuencia.

## Desviaciones
- 20 nov.: las tres corridas de `col_prior` fallaron al arrancar por la línea que imprime el resumen de filas añadidas (`pd.crosstab` no admite índices repetidos en el pandas del clúster). Se cambió esa línea por un `groupby` y se reenviaron. El muestreo (semilla 0) y el entrenamiento no cambian; por eso el hash de `06g_control.py` es distinto del registrado.
- 20 nov., después de ver los resultados: se añadieron a `09_evaluar_control.py` dos salidas que el plan no preveía, la fila de LOCO frente a las etiquetas humanas (pedida para la tabla del paper) y la tabla por semilla `control_semillas.csv`. No usan números aleatorios nuevos y las salidas anteriores no cambian. La tabla por semilla muestra que el efecto de la proporción de clases (+.07) no es estable entre semillas (en la semilla 1337 es cero); el paper lo dice.
