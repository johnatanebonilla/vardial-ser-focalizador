# Evaluación sellado FINAL (n = 100)

κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a la anotadora.

| anotador | κ v3 | κ anterior |
|---|---|---|
| claude | 0.554 | 0.450 |
| gemma | 0.388 | 0.111 |
| mistral | 0.182 | 0.089 |
| **consenso** | **0.477** | 0.479 |

Diferencia pareada consenso v3 − anterior: -0.003 [IC 95 % -0.143, +0.142] (bootstrap pareado, 10.000 réplicas).

| SF del consenso | precisión | IC | exhaustividad | IC |
|---|---|---|---|---|
| cons_v3 | 17/33 | [0.35, 0.67] | 17/21 | [0.60, 0.92] |
| cons_viejo | 15/33 | [0.30, 0.62] | 15/21 | [0.50, 0.86] |

SF unánime confirmado por la anotadora: v3 10/15; anterior 12/25.

## Matriz del consenso v3 (filas: anotadora; columnas: consenso v3)

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    3 |    0 |    1 |     0 |         0 |
| SH       |    0 |    0 |    1 |     2 |         1 |
| SF       |    0 |    0 |   17 |     2 |         2 |
| COP      |    0 |    0 |   12 |    46 |         8 |
| NINGUNA  |    0 |    0 |    2 |     0 |         3 |

## Matriz de claude v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    3 |    0 |    0 |     1 |         0 |
| SH       |    0 |    1 |    1 |     2 |         0 |
| SF       |    0 |    0 |   12 |     6 |         3 |
| COP      |    0 |    0 |    6 |    57 |         3 |
| NINGUNA  |    0 |    0 |    1 |     0 |         4 |

## Matriz de gemma v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    3 |    0 |    1 |     0 |         0 |
| SH       |    0 |    0 |    2 |     2 |         0 |
| SF       |    0 |    0 |   18 |     2 |         1 |
| COP      |    0 |    1 |   23 |    38 |         4 |
| NINGUNA  |    0 |    0 |    2 |     0 |         3 |

## Matriz de mistral v3

| humano   |   EC |   SH |   SF |   COP |   NINGUNA |
|:---------|-----:|-----:|-----:|------:|----------:|
| EC       |    3 |    0 |    1 |     0 |         0 |
| SH       |    0 |    0 |    2 |     2 |         0 |
| SF       |    0 |    0 |   16 |     5 |         0 |
| COP      |    1 |    0 |   26 |    25 |        14 |
| NINGUNA  |    0 |    0 |    3 |     1 |         1 |