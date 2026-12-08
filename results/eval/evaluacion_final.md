# Evaluación final (E6e): test_geo fuera de Colombia, ponderado por 1/π

## 1. Configuraciones (n = 8,146 tuits de 20 países; media ± DT entre semillas)

`_w` = ponderado por 1/π (población); `_raw` = sin ponderar (muestra enriquecida en SF predichos por v2).

| config                             | P_SF_w        | R_SF_w        | F1_SF_w       | macro_F1_w    | F1_SF_raw     | macro_F1_raw   | SF_pred_%_w   |   semillas |
|:-----------------------------------|:--------------|:--------------|:--------------|:--------------|:--------------|:---------------|:--------------|-----------:|
| v2 (COL only, original)            | 0.491 ± 0.0   | 0.876 ± 0.0   | 0.63 ± 0.0    | 0.819 ± 0.0   | 0.51 ± 0.0    | 0.711 ± 0.0    | 0.216 ± 0.0   |          1 |
| solo_col (COL only, hisp recipe)   | 0.514 ± 0.032 | 0.852 ± 0.015 | 0.64 ± 0.021  | 0.811 ± 0.009 | 0.504 ± 0.028 | 0.715 ± 0.013  | 0.202 ± 0.016 |          3 |
| solo_neg (COL + non-COL negatives) | 0.896 ± 0.014 | 0.683 ± 0.013 | 0.775 ± 0.007 | 0.884 ± 0.001 | 0.654 ± 0.013 | 0.844 ± 0.004  | 0.093 ± 0.003 |          3 |
| completo (hisp)                    | 0.788 ± 0.005 | 0.801 ± 0.009 | 0.795 ± 0.002 | 0.88 ± 0.008  | 0.72 ± 0.003  | 0.855 ± 0.003  | 0.123 ± 0.002 |          3 |
| completo BETO                      | 0.758 ± 0.021 | 0.724 ± 0.014 | 0.74 ± 0.008  | 0.859 ± 0.011 | 0.678 ± 0.017 | 0.838 ± 0.006  | 0.116 ± 0.005 |          3 |

### Colombia, test_geo por clase (n = 1,493; SF 747, COP 693, SH 49, EC 4)

| config                             | F1_COP        | F1_EC         | F1_SF         | F1_SH         |
|:-----------------------------------|:--------------|:--------------|:--------------|:--------------|
| v2 (COL only, original)            | 0.933 ± 0.0   | 0.889 ± 0.0   | 0.946 ± 0.0   | 0.907 ± 0.0   |
| solo_col (COL only, hisp recipe)   | 0.934 ± 0.002 | 0.711 ± 0.077 | 0.948 ± 0.001 | 0.878 ± 0.029 |
| solo_neg (COL + non-COL negatives) | 0.938 ± 0.006 | 0.761 ± 0.115 | 0.944 ± 0.007 | 0.884 ± 0.024 |
| completo (hisp)                    | 0.948 ± 0.005 | 0.781 ± 0.198 | 0.954 ± 0.004 | 0.884 ± 0.006 |
| completo BETO                      | 0.929 ± 0.002 | 0.676 ± 0.156 | 0.93 ± 0.003  | 0.836 ± 0.039 |

La macro-F1 de Colombia depende de 4 casos de EC; se informa por clase.

Matriz de confusión, v2 (COL only, original) (filas: referencia):

| label   |   COP |   EC |   SF |   SH |
|:--------|------:|-----:|-----:|-----:|
| COP     |   623 |    0 |   66 |    4 |
| EC      |     0 |    4 |    0 |    0 |
| SF      |    15 |    1 |  731 |    0 |
| SH      |     4 |    0 |    1 |   44 |

Matriz de confusión, completo (hisp) (filas: referencia):

| label   |   COP |   EC |   SF |   SH |
|:--------|------:|-----:|-----:|-----:|
| COP     |   669 |    1 |   20 |    3 |
| EC      |     0 |    4 |    0 |    0 |
| SF      |    38 |    4 |  703 |    2 |
| SH      |     6 |    0 |    0 |   43 |

## 2. Robustez a la fuente de etiquetas (ponderado; media de semillas)

| referencia            | config                             |   P_SF |   R_SF |   F1_SF |   macro_F1 |    n |
|:----------------------|:-----------------------------------|-------:|-------:|--------:|-----------:|-----:|
| consenso final        | v2 (COL only, original)            |  0.491 |  0.876 |   0.63  |      0.819 | 8146 |
| consenso final        | solo_neg (COL + non-COL negatives) |  0.896 |  0.683 |   0.775 |      0.884 | 8146 |
| consenso final        | completo (hisp)                    |  0.788 |  0.801 |   0.795 |      0.88  | 8146 |
| Claude                | v2 (COL only, original)            |  0.479 |  0.91  |   0.628 |      0.848 | 8127 |
| Claude                | solo_neg (COL + non-COL negatives) |  0.885 |  0.72  |   0.794 |      0.895 | 8127 |
| Claude                | completo (hisp)                    |  0.776 |  0.839 |   0.806 |      0.895 | 8127 |
| Gemma                 | v2 (COL only, original)            |  0.658 |  0.739 |   0.697 |      0.789 | 7986 |
| Gemma                 | solo_neg (COL + non-COL negatives) |  0.925 |  0.449 |   0.605 |      0.784 | 7986 |
| Gemma                 | completo (hisp)                    |  0.868 |  0.559 |   0.68  |      0.806 | 7986 |
| Mistral               | v2 (COL only, original)            |  0.796 |  0.354 |   0.49  |      0.686 | 6882 |
| Mistral               | solo_neg (COL + non-COL negatives) |  0.944 |  0.196 |   0.324 |      0.655 | 6882 |
| Mistral               | completo (hisp)                    |  0.916 |  0.247 |   0.39  |      0.67  | 6882 |
| SF estricto (3 votos) | v2 (COL only, original)            |  0.431 |  0.969 |   0.596 |      0.81  | 8146 |
| SF estricto (3 votos) | solo_neg (COL + non-COL negatives) |  0.823 |  0.794 |   0.808 |      0.892 | 8146 |
| SF estricto (3 votos) | completo (hisp)                    |  0.708 |  0.909 |   0.796 |      0.881 | 8146 |
| SF laxo (>= 2 votos)  | v2 (COL only, original)            |  0.645 |  0.797 |   0.713 |      0.839 | 8146 |
| SF laxo (>= 2 votos)  | solo_neg (COL + non-COL negatives) |  0.948 |  0.502 |   0.656 |      0.854 | 8146 |
| SF laxo (>= 2 votos)  | completo (hisp)                    |  0.881 |  0.621 |   0.728 |      0.863 | 8146 |

Tasa de SF por diseño (‰) según la fuente de etiquetas:

|                      |   consenso final |   Claude |   Gemma |   Mistral |   SF estricto (3 votos) |   SF laxo (>= 2 votos) |
|:---------------------|-----------------:|---------:|--------:|----------:|------------------------:|-----------------------:|
| argentina            |             0.48 |     0.44 |    9.42 |      2.91 |                    0.39 |                   1.14 |
| bolivia              |             0.21 |     0.3  |    0.75 |      2.61 |                    0.1  |                   0.73 |
| chile                |             0.39 |     0.34 |    1.14 |     20.17 |                    0.27 |                   1.02 |
| costa_rica           |             0.55 |     0.52 |    1.28 |      2.77 |                    0.41 |                   1.2  |
| cuba                 |             1.08 |     1.08 |    1.07 |      0    |                    0    |                   1.08 |
| ecuador              |             1.5  |     1.49 |    1.68 |     34.37 |                    1.09 |                   1.83 |
| el_salvador          |             0.32 |     0.29 |    0.85 |     29.18 |                    0.23 |                   0.75 |
| guatemala            |             0.41 |     0.43 |    1.16 |      2.66 |                    0.3  |                   0.85 |
| honduras             |             0.42 |     0.41 |    1.14 |      2.24 |                    0.3  |                   0.88 |
| mexico               |             0.35 |     0.35 |    0.76 |      2.81 |                    0.28 |                   0.71 |
| nicaragua            |             0.43 |     0.4  |    1.15 |      2.65 |                    0.3  |                   1    |
| panama               |             5.42 |     5.36 |    6    |     25.08 |                    4.81 |                   6.14 |
| paraguay             |             0.5  |     0.51 |    0.93 |     28.58 |                    0.37 |                   0.9  |
| peru                 |             0.45 |     0.44 |    0.98 |      2.4  |                    0.4  |                   0.76 |
| puerto_rico          |             0.7  |     0.69 |    2.29 |      8.11 |                    0.58 |                   1.79 |
| republica_dominicana |             1.42 |     1.34 |    2.48 |     20.81 |                    0.79 |                   2.29 |
| spain                |             0.31 |     0.31 |   13.32 |     20.92 |                    0.25 |                   0.56 |
| uruguay              |             0.56 |     0.49 |    1.86 |     40.46 |                    0.44 |                   1.44 |
| usa                  |             1.3  |     1.29 |   10.59 |     15.72 |                    1.07 |                   9.91 |
| venezuela            |             6.29 |     5.98 |    8.94 |     27.32 |                    5    |                   8    |
| ρ con consenso       |             1    |     0.98 |    0.53 |      0.32 |                    0.83 |                   0.92 |

## 3. ¿Basta con recalibrar v2?

- AUPRC ponderada de SF fuera de Colombia: v2 0.616; hisp 0.801.
- v2 con umbral 0.990 elegido en val fuera de Colombia: P 0.58, R 0.84, F1 0.69 (sin umbral: P 0.49, R 0.88, F1 0.63).
- v2 con corrección de prior por país (EM): P 0.65, R 0.82, F1 0.72.
- Mediana de p(SF) de los falsos positivos de v2: 0.998.

## 4. LOCO agregado (test + test_geo fuera de Colombia, mismos ítems)

- F1 SF con el modelo LOCO de cada país: 0.722; con el completo (semilla 42): 0.721; Δ = +0.002 [-0.013, +0.016] (bootstrap pareado, 1000 réplicas, n = 9,278).
- Ruido entre las 3 semillas del completo en el mismo conjunto: F1 SF 0.718 ± 0.002.

## 5. Qué hace hisp con los errores de v2 que caen en test_geo

| categoria                    |   n |   corregidos |
|:-----------------------------|----:|-------------:|
| yuxtaposición sin puntuación |  27 |         0.74 |
| errata u otra palabra        |  16 |         0.88 |
| formas de ir / otros valores |   5 |         0.8  |
| homografía a la izquierda    |   5 |         0.8  |
| otra construcción con ser    |  13 |         0.69 |
| otra lengua / ilegible       |   5 |         0.8  |
| verbo dentro del sujeto      |  11 |         0.82 |
| total                        |  82 |         0.78 |

