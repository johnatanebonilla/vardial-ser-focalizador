## Tarea 6. Brecha entre niveles

Tasas en ‰, IC percentil del bootstrap en dos fases (2.000 réplicas, las mismas de `tasas_corregidas.csv`). *p > 0* es la proporción de réplicas con brecha positiva (razón > 1 en la razón de medias). `min_max` reproduce `separacion_niveles.csv`: sí.

Nivel de abajo, sin Cuba ni Bolivia (13):

| contraste | estadístico | sin corregir | corregida | PPV único | p > 0 (corr. / PPV único) |
|---|---|---|---|---|---|
| core − secondary | mínimo − máximo (publicado) | 3.90 [3.25, 4.35] | 2.47 [1.05, 3.68] | 1.70 [0.90, 2.27] | 1.000 / 1.000 |
| core − secondary | diferencia de medias | 4.48 [4.02, 4.97] | 2.91 [1.57, 4.18] | 2.08 [1.42, 2.78] | 1.000 / 1.000 |
| core − secondary | diferencia de medianas | 4.50 [4.01, 5.02] | 2.92 [1.57, 4.22] | 2.04 [1.46, 2.81] | 1.000 / 1.000 |
| core − secondary | razón de medias | 4.24 [3.58, 4.99] | 4.07 [2.40, 6.98] | 3.82 [2.83, 5.05] | 1.000 / 1.000 |
| secondary − floor | mínimo − máximo (publicado) | 0.57 [0.26, 0.72] | 0.53 [0.06, 0.77] | 0.19 [-0.07, 0.28] | 0.991 / 0.938 |
| secondary − floor | diferencia de medias | 0.93 [0.75, 1.16] | 0.72 [0.38, 1.07] | 0.45 [0.26, 0.69] | 1.000 / 1.000 |
| secondary − floor | diferencia de medianas | 0.92 [0.71, 1.24] | 0.72 [0.35, 1.09] | 0.50 [0.26, 0.76] | 1.000 / 1.000 |
| secondary − floor | razón de medias | 3.07 [2.60, 3.64] | 4.19 [2.47, 7.11] | 2.56 [1.95, 3.44] | 1.000 / 1.000 |

Nivel de abajo, todos (15):

| contraste | estadístico | sin corregir | corregida | PPV único | p > 0 (corr. / PPV único) |
|---|---|---|---|---|---|
| secondary − floor | mínimo − máximo (publicado) | 0.18 [-1.10, 0.65] | 0.53 [0.06, 0.76] | 0.19 [-0.07, 0.28] | 0.991 / 0.937 |
| secondary − floor | diferencia de medias | 0.91 [0.69, 1.17] | 0.73 [0.39, 1.07] | 0.46 [0.28, 0.70] | 1.000 / 1.000 |
| secondary − floor | diferencia de medianas | 0.92 [0.72, 1.24] | 0.72 [0.36, 1.09] | 0.52 [0.27, 0.77] | 1.000 / 1.000 |
| secondary − floor | razón de medias | 2.90 [2.26, 3.85] | 4.31 [2.56, 7.24] | 2.68 [2.02, 3.62] | 1.000 / 1.000 |

Nivel de abajo, resto (los 18 países fuera del núcleo):

| contraste | estadístico | sin corregir | corregida | PPV único | p > 0 (corr. / PPV único) |
|---|---|---|---|---|---|
| core − resto | mínimo − máximo (publicado) | 3.90 [2.98, 4.31] | 2.47 [1.05, 3.68] | 1.70 [0.90, 2.27] | 1.000 / 1.000 |
| core − resto | diferencia de medias | 5.24 [4.82, 5.71] | 3.52 [2.23, 4.73] | 2.46 [1.78, 3.21] | 1.000 / 1.000 |
| core − resto | diferencia de medianas | 5.39 [5.00, 5.87] | 3.62 [2.32, 4.85] | 2.52 [1.83, 3.28] | 1.000 / 1.000 |
| core − resto | razón de medias | 9.35 [8.01, 11.07] | 11.29 [6.97, 17.17] | 8.00 [6.33, 9.94] | 1.000 / 1.000 |

Países que dan el mínimo y el máximo con la tasa corregida (piso de 13):

- core − secondary: mínimo de arriba = panama, máximo de abajo = ecuador; son los mismos dos países en el 61 % de las réplicas (3 países distintos dan el máximo de abajo).
- secondary − floor: mínimo de arriba = usa, máximo de abajo = puerto_rico; son los mismos dos países en el 19 % de las réplicas (5 países distintos dan el máximo de abajo).

