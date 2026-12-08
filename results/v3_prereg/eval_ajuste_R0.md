# Evaluación ajuste R0 (n = 100)

κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a la anotadora.

| anotador | κ v3 | κ anterior |
|---|---|---|
| claude | 0.503 | 0.498 |
| gemma | 0.174 | 0.040 |
| mistral | 0.091 | -0.030 |
| **consenso** | **0.250** | 0.401 |

Diferencia pareada consenso v3 − anterior: -0.151 [IC 95 % -0.313, +0.007] (bootstrap pareado, 10.000 réplicas).

| SF del consenso | precisión | IC | exhaustividad | IC |
|---|---|---|---|---|
| cons_v3 | 14/43 | [0.20, 0.47] | 14/21 | [0.45, 0.83] |
| cons_viejo | 16/35 | [0.30, 0.62] | 16/21 | [0.55, 0.89] |

SF unánime confirmado por la anotadora: v3 9/16; anterior 12/25.

## Matriz del consenso v3 (filas: anotadora; columnas: consenso v3)

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    0 |    0 |     2 |         2 |
| SF       |    0 |    0 |   14 |     5 |         2 |
| COP      |    0 |    0 |   27 |    37 |         5 |
| NINGUNA  |    0 |    0 |    2 |     0 |         3 |

## Matriz de claude v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    2 |    0 |     2 |         0 |
| SF       |    0 |    0 |   16 |     4 |         1 |
| COP      |    0 |    0 |    9 |    53 |         7 |
| NINGUNA  |    0 |    0 |    2 |     1 |         2 |

## Matriz de gemma v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    0 |    1 |     3 |         0 |
| SF       |    0 |    0 |   11 |     8 |         2 |
| COP      |    0 |    0 |   27 |    40 |         2 |
| NINGUNA  |    0 |    0 |    3 |     0 |         2 |

## Matriz de mistral v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    1 |    0 |    1 |     2 |         0 |
| SF       |    0 |    0 |   17 |     3 |         1 |
| COP      |    0 |    1 |   45 |    14 |         9 |
| NINGUNA  |    1 |    0 |    2 |     0 |         2 |