## Tarea 4. Sensibilidad DUDOSO

Candidatas: 270 filas (188 DUDOSO reales). En la mitad de test_geo: 143. Por estrato: E0 216, S2 21, S1 17, S3 14, SH 1, S4 1.

Tasas por diseño (‰):

| pais                 |   sin corregir, fuera (paper) |   sin corregir, como SF |   sin corregir, como no SF |   corregida, fuera (paper) |   corregida, como SF |   corregida, como no SF |   corregida, como celda D |
|:---------------------|------------------------------:|------------------------:|---------------------------:|---------------------------:|---------------------:|------------------------:|--------------------------:|
| venezuela            |                          6.32 |                    6.33 |                       6.27 |                       4.18 |                 4.22 |                    4.15 |                      4.16 |
| panama               |                          5.42 |                    5.46 |                       5.29 |                       3.53 |                 3.62 |                    3.45 |                      3.47 |
| republica_dominicana |                          1.36 |                    1.42 |                       1.33 |                       0.94 |                 1.01 |                    0.92 |                      0.93 |
| ecuador              |                          1.52 |                    1.57 |                       1.47 |                       1.06 |                 1.12 |                    1.03 |                      1.04 |
| usa                  |                          1.26 |                    9.73 |                       1.23 |                       0.85 |                 9.33 |                    0.83 |                      0.84 |
| cuba                 |                          1.08 |                    1.08 |                       1.08 |                       0.23 |                 0.23 |                    0.23 |                      0.23 |
| puerto_rico          |                          0.69 |                    0.75 |                       0.67 |                       0.32 |                 0.39 |                    0.31 |                      0.32 |
| argentina            |                          0.49 |                    0.6  |                       0.46 |                       0.26 |                 0.38 |                    0.24 |                      0.26 |
| honduras             |                          0.42 |                    0.49 |                       0.4  |                       0.21 |                 0.29 |                    0.2  |                      0.22 |
| uruguay              |                          0.56 |                    0.72 |                       0.52 |                       0.32 |                 0.49 |                    0.29 |                      0.32 |
| bolivia              |                          0.2  |                    0.33 |                       0.18 |                       0.12 |                 0.26 |                    0.11 |                      0.13 |
| costa_rica           |                          0.55 |                    0.62 |                       0.53 |                       0.25 |                 0.33 |                    0.24 |                      0.25 |
| guatemala            |                          0.4  |                    0.49 |                       0.37 |                       0.19 |                 0.3  |                    0.17 |                      0.19 |
| el_salvador          |                          0.31 |                    0.37 |                       0.29 |                       0.17 |                 0.24 |                    0.16 |                      0.17 |
| chile                |                          0.4  |                    0.62 |                       0.38 |                       0.2  |                 0.43 |                    0.18 |                      0.2  |
| nicaragua            |                          0.44 |                    0.55 |                       0.4  |                       0.18 |                 0.3  |                    0.16 |                      0.18 |
| mexico               |                          0.33 |                    0.38 |                       0.32 |                       0.16 |                 0.21 |                    0.15 |                      0.16 |
| paraguay             |                          0.5  |                    0.58 |                       0.47 |                       0.26 |                 0.35 |                    0.24 |                      0.26 |
| peru                 |                          0.46 |                    0.53 |                       0.44 |                       0.3  |                 0.38 |                    0.29 |                      0.3  |
| spain                |                          0.31 |                    0.36 |                       0.29 |                       0.14 |                 0.2  |                    0.13 |                      0.14 |

Candidatas en estratos de peso alto (una sola fila mueve la tasa del país): chile SH (1/pi = 204); usa S4 (1/pi = 5,847).

Métricas ponderadas en test_geo (predicciones de las candidatas tomadas del corpus clasificado):

| version       | modelo         |    n |     P |     R |    F1 |
|:--------------|:---------------|-----:|------:|------:|------:|
| fuera (paper) | v2             | 8146 | 0.491 | 0.876 | 0.63  |
| fuera (paper) | full (seed 42) | 8146 | 0.788 | 0.801 | 0.795 |
| como SF       | v2             | 8289 | 0.507 | 0.873 | 0.642 |
| como SF       | full (seed 42) | 8289 | 0.797 | 0.791 | 0.794 |
| como no SF    | v2             | 8289 | 0.476 | 0.876 | 0.617 |
| como no SF    | full (seed 42) | 8289 | 0.756 | 0.801 | 0.778 |

