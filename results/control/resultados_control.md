# Controles de la ablación y LOCO con tres semillas

Según `plan_analisis.md` (20 nov. 2026). RoBERTuito, semillas 42, 1337 y 2024.

## A. Frente al consenso, ponderado (test_geo fuera de Colombia, n = 8,146, SF = 807)

Media de tres semillas; IC 95 % del bootstrap bayesiano estratificado por país × estrato (2.000 réplicas); DT = desviación típica entre semillas.

| configuración | P | R | F1 | DT (P/R/F1) |
|---|---|---|---|---|
| COL only | 0.514 [0.484, 0.542] | 0.852 [0.743, 0.923] | 0.640 [0.599, 0.674] | 0.026/0.012/0.017 |
| COL + repeated COL negatives | 0.585 [0.554, 0.615] | 0.833 [0.725, 0.903] | 0.686 [0.639, 0.721] | 0.045/0.018/0.024 |
| COL + easy negatives | 0.654 [0.621, 0.685] | 0.824 [0.718, 0.893] | 0.729 [0.679, 0.766] | 0.026/0.007/0.015 |
| COL + hard negatives | 0.906 [0.879, 0.928] | 0.672 [0.580, 0.740] | 0.772 [0.707, 0.817] | 0.005/0.010/0.007 |
| +negatives | 0.896 [0.866, 0.920] | 0.683 [0.591, 0.750] | 0.775 [0.710, 0.820] | 0.011/0.010/0.006 |
| full | 0.788 [0.755, 0.818] | 0.801 [0.699, 0.872] | 0.795 [0.738, 0.835] | 0.004/0.008/0.002 |

Cada semilla (42, 1337, 2024), frente al consenso. Los intervalos de arriba y los de las diferencias pareadas remuestrean tuits y no incluyen la variación entre semillas.

| configuración | P | R | F1 |
|---|---|---|---|
| COL only | 0.482, 0.546, 0.513 | 0.870, 0.843, 0.844 | 0.621, 0.663, 0.638 |
| COL + repeated COL negatives | 0.559, 0.547, 0.649 | 0.842, 0.848, 0.808 | 0.672, 0.665, 0.719 |
| COL + easy negatives | 0.622, 0.654, 0.685 | 0.823, 0.833, 0.817 | 0.708, 0.732, 0.745 |
| COL + hard negatives | 0.910, 0.910, 0.898 | 0.685, 0.661, 0.672 | 0.781, 0.765, 0.769 |
| +negatives | 0.906, 0.901, 0.880 | 0.669, 0.693, 0.688 | 0.770, 0.783, 0.772 |
| full | 0.788, 0.784, 0.794 | 0.801, 0.810, 0.791 | 0.795, 0.797, 0.793 |

Diferencias pareadas frente al consenso:

| par                                         | métrica   |    dif |     lo |     hi |
|:--------------------------------------------|:----------|-------:|-------:|-------:|
| COL + repeated COL negatives − COL only     | P         |  0.072 |  0.062 |  0.082 |
| COL + repeated COL negatives − COL only     | R         | -0.02  | -0.031 | -0.01  |
| COL + repeated COL negatives − COL only     | F1        |  0.045 |  0.034 |  0.055 |
| COL + easy negatives − COL only             | P         |  0.14  |  0.125 |  0.156 |
| COL + easy negatives − COL only             | R         | -0.028 | -0.039 | -0.019 |
| COL + easy negatives − COL only             | F1        |  0.088 |  0.075 |  0.103 |
| COL + hard negatives − COL + easy negatives | P         |  0.252 |  0.224 |  0.282 |
| COL + hard negatives − COL + easy negatives | R         | -0.152 | -0.186 | -0.12  |
| COL + hard negatives − COL + easy negatives | F1        |  0.043 |  0.013 |  0.071 |
| +negatives − COL + hard negatives           | P         | -0.01  | -0.022 |  0.001 |
| +negatives − COL + hard negatives           | R         |  0.011 | -0.003 |  0.027 |
| +negatives − COL + hard negatives           | F1        |  0.003 | -0.007 |  0.015 |
| +negatives − COL only                       | P         |  0.382 |  0.353 |  0.411 |
| +negatives − COL only                       | R         | -0.169 | -0.203 | -0.136 |
| +negatives − COL only                       | F1        |  0.135 |  0.1   |  0.169 |
| full − +negatives                           | P         | -0.107 | -0.131 | -0.086 |
| full − +negatives                           | R         |  0.118 |  0.094 |  0.144 |
| full − +negatives                           | F1        |  0.019 |  0     |  0.04  |

## B. Frente a las etiquetas humanas (auditoría en test y test_geo, n = 115, SF humanos = 19)

Sin ponderar; media de tres semillas; IC del bootstrap estratificado por grupo de auditoría.

| configuración | P | R | F1 |
|---|---|---|---|
| COL only | 0.20 [0.13, 0.29] | 0.91 [0.78, 1.00] | 0.33 [0.22, 0.44] |
| COL + repeated COL negatives | 0.25 [0.16, 0.35] | 0.88 [0.75, 0.98] | 0.39 [0.26, 0.50] |
| COL + easy negatives | 0.32 [0.20, 0.44] | 0.84 [0.68, 0.98] | 0.46 [0.32, 0.58] |
| COL + hard negatives | 0.62 [0.43, 0.80] | 0.72 [0.53, 0.90] | 0.67 [0.50, 0.80] |
| +negatives | 0.65 [0.44, 0.83] | 0.70 [0.51, 0.89] | 0.67 [0.50, 0.81] |
| full | 0.44 [0.29, 0.58] | 0.86 [0.71, 0.98] | 0.58 [0.42, 0.71] |
| LOCO | 0.41 [0.26, 0.55] | 0.82 [0.67, 0.96] | 0.54 [0.39, 0.68] |

En la fila LOCO cada tuit auditado se puntúa con el modelo de esa semilla que no vio su país. La fila se añadió después de los primeros resultados y no figura en el plan. Por semilla (42, 1337, 2024), SF predichos 40, 39, 37, aciertos 16, 16, 15 y F1 0.54, 0.55, 0.54.

Diferencias pareadas frente a las etiquetas humanas:

| par                                         | métrica   |    dif |     lo |     hi |
|:--------------------------------------------|:----------|-------:|-------:|-------:|
| COL + repeated COL negatives − COL only     | P         |  0.045 |  0.021 |  0.073 |
| COL + repeated COL negatives − COL only     | R         | -0.035 | -0.088 |  0     |
| COL + repeated COL negatives − COL only     | F1        |  0.053 |  0.024 |  0.083 |
| COL + easy negatives − COL only             | P         |  0.115 |  0.061 |  0.174 |
| COL + easy negatives − COL only             | R         | -0.07  | -0.167 |  0     |
| COL + easy negatives − COL only             | F1        |  0.127 |  0.067 |  0.184 |
| COL + hard negatives − COL + easy negatives | P         |  0.302 |  0.182 |  0.431 |
| COL + hard negatives − COL + easy negatives | R         | -0.123 | -0.233 | -0.024 |
| COL + hard negatives − COL + easy negatives | F1        |  0.205 |  0.094 |  0.312 |
| +negatives − COL + hard negatives           | P         |  0.026 | -0.027 |  0.087 |
| +negatives − COL + hard negatives           | R         | -0.018 | -0.058 |  0     |
| +negatives − COL + hard negatives           | F1        |  0.006 | -0.032 |  0.048 |
| +negatives − COL only                       | P         |  0.443 |  0.29  |  0.594 |
| +negatives − COL only                       | R         | -0.211 | -0.389 | -0.053 |
| +negatives − COL only                       | F1        |  0.338 |  0.193 |  0.474 |
| full − +negatives                           | P         | -0.209 | -0.338 | -0.094 |
| full − +negatives                           | R         |  0.158 |  0.021 |  0.333 |
| full − +negatives                           | F1        | -0.092 | -0.215 |  0.03  |
| LOCO − full                                 | P         | -0.033 | -0.083 |  0.01  |
| LOCO − full                                 | R         | -0.035 | -0.091 |  0     |
| LOCO − full                                 | F1        | -0.037 | -0.086 |  0.004 |

## C. LOCO con las semillas 42, 1337, 2024

Conjunto de los 20 países sin Colombia (test + test_geo, n = 9,278, SF = 934): F1 de LOCO − F1 del modelo completo = +0.004 [IC 95 % -0.006, +0.014] (media de 3 semillas; por semilla: +0.002, -0.001, +0.011).

Por país (media de las semillas; mín. y máx. entre semillas):

| pais                 |    n |   n_SF |   F1_full |   F1_loco |    dif |   dif_min |   dif_max |
|:---------------------|-----:|-------:|----------:|----------:|-------:|----------:|----------:|
| Paraguay             |  500 |     51 |     0.662 |     0.595 | -0.067 |    -0.122 |     0.001 |
| Bolivia              |  264 |      4 |     0.752 |     0.694 | -0.057 |    -0.112 |     0     |
| Argentina            |  523 |     39 |     0.645 |     0.617 | -0.028 |    -0.056 |     0     |
| Honduras             |  463 |     32 |     0.705 |     0.681 | -0.025 |    -0.083 |     0.008 |
| Colombia             | 2909 |   1131 |     0.964 |     0.941 | -0.023 |    -0.029 |    -0.015 |
| Spain                |  492 |     37 |     0.746 |     0.732 | -0.014 |    -0.06  |     0.031 |
| Peru                 |  489 |     34 |     0.514 |     0.5   | -0.014 |    -0.041 |     0     |
| Ecuador              |  513 |     82 |     0.858 |     0.852 | -0.007 |    -0.027 |     0.007 |
| Mexico               |  499 |     31 |     0.556 |     0.55  | -0.006 |    -0.038 |     0.037 |
| Chile                |  507 |     43 |     0.581 |     0.576 | -0.005 |    -0.057 |     0.029 |
| Panama               |  506 |    108 |     0.896 |     0.895 | -0.001 |    -0.004 |     0.001 |
| Cuba                 |   68 |      1 |     1     |     1     |  0     |     0     |     0     |
| Costa Rica           |  498 |     45 |     0.691 |     0.695 |  0.005 |    -0.069 |     0.119 |
| Republica Dominicana |  491 |     59 |     0.663 |     0.668 |  0.005 |    -0.017 |     0.022 |
| El Salvador          |  485 |     28 |     0.525 |     0.535 |  0.01  |    -0.033 |     0.055 |
| Venezuela            |  525 |    122 |     0.893 |     0.906 |  0.014 |    -0.004 |     0.023 |
| USA                  |  501 |     63 |     0.81  |     0.826 |  0.016 |    -0.02  |     0.055 |
| Nicaragua            |  442 |     36 |     0.604 |     0.626 |  0.023 |     0.012 |     0.035 |
| Puerto Rico          |  514 |     44 |     0.563 |     0.593 |  0.03  |    -0.016 |     0.082 |
| Guatemala            |  486 |     40 |     0.665 |     0.699 |  0.035 |     0.006 |     0.063 |
| Uruguay              |  512 |     35 |     0.54  |     0.603 |  0.063 |     0.045 |     0.083 |

