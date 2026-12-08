# Tabla 3 con la mayoría de tres modelos

| mayoria          |   tuits |   n |   corregidos |   % |
|:-----------------|--------:|----:|-------------:|----:|
| total            |     150 |  93 |         0.8  | 100 |
| YUXTAPOSICION    |      50 |  28 |         0.89 |  33 |
| SIN_MAYORIA      |      42 |  30 |         0.73 |  28 |
| SF_REAL          |      14 |  11 |         0.45 |   9 |
| OTRA_SER         |      12 |   4 |         0.75 |   8 |
| ERRATA           |      11 |   9 |         1    |   7 |
| HOMOGRAFIA       |       7 |   3 |         0.67 |   5 |
| SUJETO_CON_VERBO |       6 |   4 |         1    |   4 |
| ERROR            |       6 |   3 |         1    |   4 |
| DUDOSO           |       1 |   0 |       nan    |   1 |
| IR_U_OTRO        |       1 |   1 |         1    |   1 |

## Proporción corregida por grupo

n: tuits con predicción del modelo completo (validación, test y test_geo). corregidos: el modelo completo no predice SF. Las columnas tuits, n, corregidos y proporción son de la corrida publicada (semilla 42).

| grupo                                            |   tuits |   n |   corregidos |   proporción | semilla 1337   | semilla 2024   |   media de las tres |
|:-------------------------------------------------|--------:|----:|-------------:|-------------:|:---------------|:---------------|--------------------:|
| errores por mayoría (sin SF_REAL ni SIN_MAYORIA) |      94 |  52 |           47 |        0.904 | 42/52 = 0.808  | 44/52 = 0.846  |               0.853 |
| SF_REAL (SF según la mayoría)                    |      14 |  11 |            5 |        0.455 | 4/11 = 0.364   | 6/11 = 0.545   |               0.455 |
| SIN_MAYORIA                                      |      42 |  30 |           22 |        0.733 | 21/30 = 0.700  | 22/30 = 0.733  |               0.722 |
| total                                            |     150 |  93 |           74 |        0.796 | 67/93 = 0.720  | 72/93 = 0.774  |               0.763 |

## Solo test y test_geo (semilla 42)

De los 93 tuits con predicción, 12 son de validación.

| grupo                                            |   n |   corregidos |   proporción |
|:-------------------------------------------------|----:|-------------:|-------------:|
| errores por mayoría (sin SF_REAL ni SIN_MAYORIA) |  46 |           41 |        0.891 |
| SF_REAL (SF según la mayoría)                    |  10 |            5 |        0.5   |
| SIN_MAYORIA                                      |  25 |           19 |        0.76  |
| total                                            |  81 |           65 |        0.802 |

## Recuentos por categoría (semilla 42)

| mayoria          |   n |   corregidos |
|:-----------------|----:|-------------:|
| SIN_MAYORIA      |  30 |           22 |
| YUXTAPOSICION    |  28 |           25 |
| SF_REAL          |  11 |            5 |
| ERRATA           |   9 |            9 |
| OTRA_SER         |   4 |            3 |
| SUJETO_CON_VERBO |   4 |            4 |
| ERROR            |   3 |            3 |
| HOMOGRAFIA       |   3 |            2 |
| IR_U_OTRO        |   1 |            1 |
