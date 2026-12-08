# Evaluación ajuste R1 (n = 100)

κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a la anotadora.

| anotador | κ v3 | κ anterior |
|---|---|---|
| claude | 0.457 | 0.498 |
| gemma | 0.157 | 0.040 |
| mistral | 0.042 | -0.030 |
| **consenso** | **0.279** | 0.401 |

Diferencia pareada consenso v3 − anterior: -0.122 [IC 95 % -0.283, +0.039] (bootstrap pareado, 10.000 réplicas).

| SF del consenso | precisión | IC | exhaustividad | IC |
|---|---|---|---|---|
| cons_v3 | 12/30 | [0.25, 0.58] | 12/21 | [0.37, 0.76] |
| cons_viejo | 16/35 | [0.30, 0.62] | 16/21 | [0.55, 0.89] |

SF unánime confirmado por la anotadora: v3 8/15; anterior 12/25.

## Matriz del consenso v3 (filas: anotadora; columnas: consenso v3)

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    0 |    0 |     3 |         1 |
| SF       |    0 |    0 |   12 |     5 |         4 |
| COP      |    0 |    0 |   16 |    42 |        11 |
| NINGUNA  |    0 |    0 |    2 |     0 |         3 |

## Matriz de claude v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    0 |    0 |     4 |         0 |
| SF       |    0 |    0 |   16 |     5 |         0 |
| COP      |    0 |    0 |   10 |    52 |         7 |
| NINGUNA  |    0 |    0 |    2 |     0 |         3 |

## Matriz de gemma v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    0 |    0 |    1 |     3 |         0 |
| SF       |    1 |    0 |   11 |     7 |         2 |
| COP      |    0 |    1 |   28 |    37 |         3 |
| NINGUNA  |    0 |    0 |    3 |     0 |         2 |

## Matriz de mistral v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    1 |    0 |    0 |     0 |         0 |
| SH       |    1 |    0 |    1 |     2 |         0 |
| SF       |    0 |    0 |   10 |     9 |         2 |
| COP      |    2 |    0 |   26 |    25 |        16 |
| NINGUNA  |    1 |    0 |    3 |     0 |         1 |