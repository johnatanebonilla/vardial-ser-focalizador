## Tarea 2. Configuraciones frente a la etiqueta humana

### test + test_geo: n = 115, SF humanos 19, SF de consenso 37

Media de semillas; IC bootstrap estratificado por grupo de auditoría. *cons*: lo mismo contra el consenso en estos tuits. *F1 pond.*: F1 ponderada contra el consenso en test_geo (main.tex:145-149).

| config | P humano | R humano | F1 humano | P cons | R cons | F1 cons | F1 pond. |
|---|---|---|---|---|---|---|---|
| v2 | 0.20 [0.13, 0.28] | 0.95 [0.83, 1.00] | 0.33 [0.22, 0.43] | 0.32 | 0.78 | 0.45 | 0.63 |
| COL only | 0.20 [0.13, 0.29] | 0.91 [0.78, 1.00] | 0.33 [0.23, 0.44] | 0.36 | 0.83 | 0.50 | 0.64 |
| +negatives | 0.65 [0.46, 0.84] | 0.70 [0.50, 0.90] | 0.67 [0.49, 0.82] | 0.79 | 0.44 | 0.57 | 0.78 |
| full | 0.44 [0.30, 0.60] | 0.86 [0.71, 0.98] | 0.58 [0.43, 0.71] | 0.75 | 0.76 | 0.75 | 0.80 |
| full, BETO | 0.41 [0.26, 0.57] | 0.74 [0.56, 0.91] | 0.53 [0.36, 0.67] | 0.75 | 0.69 | 0.72 | 0.74 |
| LOCO (seed 42) | 0.40 [0.26, 0.55] | 0.84 [0.67, 1.00] | 0.54 [0.38, 0.69] | 0.78 | 0.84 | 0.81 |  |

Orden por F1 humano: +negatives > full > LOCO (seed 42) > full, BETO > COL only > v2.
Orden por F1 contra el consenso (mismos tuits): LOCO (seed 42) > full > full, BETO > +negatives > COL only > v2.
Orden por F1 ponderada del paper: full > +negatives > full, BETO > COL only > v2.

Diferencias pareadas (media de semillas, IC bootstrap pareado):

| par                   | métrica   |    dif |     lo |     hi |
|:----------------------|:----------|-------:|-------:|-------:|
| full − +negatives     | P         | -0.209 | -0.347 | -0.1   |
| full − +negatives     | R         |  0.158 |  0.021 |  0.316 |
| full − +negatives     | F1        | -0.092 | -0.218 |  0.031 |
| full − v2             | P         |  0.24  |  0.151 |  0.345 |
| full − v2             | R         | -0.088 | -0.204 |  0     |
| full − v2             | F1        |  0.253 |  0.164 |  0.336 |
| +negatives − v2       | P         |  0.45  |  0.301 |  0.612 |
| +negatives − v2       | R         | -0.246 | -0.44  | -0.062 |
| +negatives − v2       | F1        |  0.345 |  0.189 |  0.492 |
| COL only − v2         | P         |  0.007 | -0.02  |  0.03  |
| COL only − v2         | R         | -0.035 | -0.158 |  0.048 |
| COL only − v2         | F1        |  0.007 | -0.035 |  0.04  |
| full − full, BETO     | P         |  0.029 | -0.063 |  0.113 |
| full − full, BETO     | R         |  0.123 | -0.07  |  0.302 |
| full − full, BETO     | F1        |  0.054 | -0.059 |  0.163 |
| full − COL only       | P         |  0.233 |  0.15  |  0.331 |
| full − COL only       | R         | -0.053 | -0.111 |  0     |
| full − COL only       | F1        |  0.246 |  0.172 |  0.324 |
| LOCO (seed 42) − full | P         | -0.038 | -0.101 |  0.016 |
| LOCO (seed 42) − full | R         | -0.018 | -0.103 |  0.053 |
| LOCO (seed 42) − full | F1        | -0.038 | -0.1   |  0.021 |

Cada modelo (Wilson para P y R; bootstrap para F1):

| modelo | pred SF | TP | P | R | F1 |
|---|---|---|---|---|---|
| v2 | 91 | 18 | 0.20 [0.13, 0.29] | 0.95 [0.75, 0.99] | 0.33 [0.22, 0.43] |
| solo_col_robertuito_seed42 | 94 | 18 | 0.19 [0.12, 0.28] | 0.95 [0.75, 0.99] | 0.32 [0.22, 0.42] |
| solo_col_robertuito_seed1337 | 78 | 17 | 0.22 [0.14, 0.32] | 0.89 [0.69, 0.97] | 0.35 [0.24, 0.46] |
| solo_col_robertuito_seed2024 | 83 | 17 | 0.20 [0.13, 0.30] | 0.89 [0.69, 0.97] | 0.33 [0.22, 0.44] |
| solo_neg_robertuito_seed42 | 20 | 13 | 0.65 [0.43, 0.82] | 0.68 [0.46, 0.85] | 0.67 [0.48, 0.83] |
| solo_neg_robertuito_seed1337 | 19 | 13 | 0.68 [0.46, 0.85] | 0.68 [0.46, 0.85] | 0.68 [0.50, 0.84] |
| solo_neg_robertuito_seed2024 | 23 | 14 | 0.61 [0.41, 0.78] | 0.74 [0.51, 0.88] | 0.67 [0.48, 0.82] |
| robertuito_seed42 | 40 | 17 | 0.42 [0.29, 0.58] | 0.89 [0.69, 0.97] | 0.58 [0.42, 0.71] |
| robertuito_seed1337 | 37 | 16 | 0.43 [0.29, 0.59] | 0.84 [0.62, 0.94] | 0.57 [0.41, 0.72] |
| robertuito_seed2024 | 35 | 16 | 0.46 [0.30, 0.62] | 0.84 [0.62, 0.94] | 0.59 [0.43, 0.73] |
| beto_seed42 | 37 | 14 | 0.38 [0.24, 0.54] | 0.74 [0.51, 0.88] | 0.50 [0.33, 0.65] |
| beto_seed1337 | 34 | 14 | 0.41 [0.26, 0.58] | 0.74 [0.51, 0.88] | 0.53 [0.35, 0.69] |
| beto_seed2024 | 32 | 14 | 0.44 [0.28, 0.61] | 0.74 [0.51, 0.88] | 0.55 [0.38, 0.70] |
| LOCO | 40 | 16 | 0.40 [0.26, 0.55] | 0.84 [0.62, 0.94] | 0.54 [0.38, 0.69] |

### test + test_geo + val (main.tex:199): n = 132, SF humanos 25, SF de consenso 42

Media de semillas; IC bootstrap estratificado por grupo de auditoría. *cons*: lo mismo contra el consenso en estos tuits. *F1 pond.*: F1 ponderada contra el consenso en test_geo (main.tex:145-149).

| config | P humano | R humano | F1 humano | P cons | R cons | F1 cons | F1 pond. |
|---|---|---|---|---|---|---|---|
| v2 | 0.22 [0.16, 0.30] | 0.96 [0.87, 1.00] | 0.36 [0.27, 0.46] | 0.32 | 0.81 | 0.46 | 0.63 |
| full | 0.47 [0.33, 0.61] | 0.81 [0.66, 0.94] | 0.59 [0.45, 0.72] | 0.71 | 0.74 | 0.72 | 0.80 |

Orden por F1 humano: full > v2.
Orden por F1 contra el consenso (mismos tuits): full > v2.
Orden por F1 ponderada del paper: full > +negatives > full, BETO > COL only > v2.

Diferencias pareadas (media de semillas, IC bootstrap pareado):

| par       | métrica   |    dif |     lo |     hi |
|:----------|:----------|-------:|-------:|-------:|
| full − v2 | P         |  0.242 |  0.154 |  0.34  |
| full − v2 | R         | -0.147 | -0.282 | -0.035 |
| full − v2 | F1        |  0.229 |  0.135 |  0.312 |

Cada modelo (Wilson para P y R; bootstrap para F1):

| modelo | pred SF | TP | P | R | F1 |
|---|---|---|---|---|---|
| v2 | 107 | 24 | 0.22 [0.16, 0.31] | 0.96 [0.80, 0.99] | 0.36 [0.27, 0.46] |
| robertuito_seed42 | 46 | 21 | 0.46 [0.32, 0.60] | 0.84 [0.65, 0.94] | 0.59 [0.45, 0.72] |
| robertuito_seed1337 | 44 | 20 | 0.45 [0.32, 0.60] | 0.80 [0.61, 0.91] | 0.58 [0.43, 0.71] |
| robertuito_seed2024 | 41 | 20 | 0.49 [0.34, 0.64] | 0.80 [0.61, 0.91] | 0.61 [0.46, 0.73] |

