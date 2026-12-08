# Análisis geográficos (E7b)

## 1. Niveles por país

`tasa_A`: clasificador hisp, SF por 1.000 tuits con *ser* (IC bootstrap de hablantes). `tasa_diseno`: solo anotación (Horvitz-Thompson por estrato). Nivel: *core* si el límite inferior del diseño ≥ 4 ‰ (Colombia, sin diseño, por el clasificador); *secondary* si ≥ 1 ‰; *floor* en el resto. `SF_pref_%` = SF/(SF+SH) × 100.

| country        | tier      |   hablantes |   tasa_A |   boot_lo |   boot_hi |   tasa_diseno |   diseno_lo |   diseno_hi |   tasa_SH_A |   SF_pref_% |   SH_por_SF |
|:---------------|:----------|------------:|---------:|----------:|----------:|--------------:|------------:|------------:|------------:|------------:|------------:|
| Colombia       | core      |      395132 |     8.14 |      7.99 |      8.29 |        nan    |      nan    |      nan    |       42.02 |       16.23 |        5.16 |
| Venezuela      | core      |      337837 |     5.78 |      5.64 |      5.91 |          6.29 |        5.61 |        7.12 |       45.07 |       11.36 |        7.8  |
| Panama         | core      |       49315 |     4.88 |      4.57 |      5.19 |          5.42 |        5.04 |        5.81 |       38.81 |       11.17 |        7.95 |
| Dominican Rep. | secondary |      102370 |     1.59 |      1.47 |      1.72 |          1.42 |        1.06 |        1.93 |       38.4  |        3.98 |       24.11 |
| Ecuador        | secondary |       89784 |     1.52 |      1.4  |      1.66 |          1.5  |        1.21 |        2.01 |       34.53 |        4.23 |       22.65 |
| USA            | secondary |      170489 |     1.52 |      1.4  |      1.64 |          1.3  |        1.12 |        1.48 |       34.45 |        4.22 |       22.67 |
| Cuba           | floor     |         643 |     1.12 |      0    |      3.6  |          1.08 |        0    |        2.24 |       39.15 |        2.78 |       35    |
| Puerto Rico    | floor     |       39300 |     1.05 |      0.89 |      1.21 |          0.7  |        0.56 |        0.84 |       55.03 |        1.87 |       52.47 |
| Argentina      | floor     |      400801 |     0.75 |      0.71 |      0.79 |          0.48 |        0.37 |        0.58 |       31.51 |        2.32 |       42.03 |
| Honduras       | floor     |       30153 |     0.74 |      0.59 |      0.91 |          0.42 |        0.33 |        0.52 |       37.99 |        1.92 |       51.06 |
| Uruguay        | floor     |       43328 |     0.7  |      0.58 |      0.81 |          0.56 |        0.44 |        0.7  |       30.55 |        2.23 |       43.75 |
| Bolivia        | floor     |        7682 |     0.7  |      0.37 |      1.07 |          0.21 |        0.07 |        0.35 |       28.06 |        2.43 |       40.2  |
| Costa Rica     | floor     |       31721 |     0.69 |      0.54 |      0.85 |          0.55 |        0.44 |        0.66 |       31.44 |        2.16 |       45.25 |
| Guatemala      | floor     |       61368 |     0.67 |      0.56 |      0.78 |          0.41 |        0.32 |        0.49 |       38.69 |        1.7  |       57.76 |
| El Salvador    | floor     |       33812 |     0.61 |      0.48 |      0.74 |          0.32 |        0.24 |        0.4  |       37.1  |        1.62 |       60.64 |
| Chile          | floor     |      198220 |     0.58 |      0.52 |      0.64 |          0.39 |        0.31 |        0.47 |       24.21 |        2.34 |       41.79 |
| Nicaragua      | floor     |       11126 |     0.55 |      0.35 |      0.77 |          0.43 |        0.35 |        0.52 |       30.96 |        1.76 |       55.82 |
| Mexico         | floor     |      779063 |     0.55 |      0.52 |      0.58 |          0.35 |        0.27 |        0.43 |       32.15 |        1.69 |       58.25 |
| Paraguay       | floor     |       52257 |     0.5  |      0.41 |      0.6  |          0.5  |        0.4  |        0.62 |       37.25 |        1.33 |       74.08 |
| Peru           | floor     |       71825 |     0.48 |      0.4  |      0.57 |          0.45 |        0.26 |        0.78 |       27.37 |        1.73 |       56.78 |
| Spain          | floor     |      677029 |     0.38 |      0.35 |      0.4  |          0.31 |        0.24 |        0.38 |       38.07 |        0.99 |      100.52 |

ρ de Spearman entre la tasa del clasificador y la de diseño (20 países): 0.79; entre SF y SH: 0.55.

## 2. Transectos fronterizos (ciudades; `fiable` = ≥ 10.000 tuits con *ser* tras el tope)

| city_A       | country_A   |   rate_A |    n_A | fiable_A   | city_B        | country_B   |   rate_B |    n_B | fiable_B   |     km |   ratio |
|:-------------|:------------|---------:|-------:|:-----------|:--------------|:------------|---------:|-------:|:-----------|-------:|--------:|
| Riohacha     | Colombia    |    13.83 |  42813 | False      | Maracaibo     | Venezuela   |     4.36 | 233188 | True       | 163.16 |    3.17 |
| Barranquilla | Colombia    |    13.22 | 329356 | True       | Maracaibo     | Venezuela   |     4.36 | 233188 | True       | 343.86 |    3.03 |
| Cucuta       | Colombia    |     5.88 | 188128 | True       | San Cristobal | Venezuela   |     6.26 | 206493 | True       |  34.1  |    0.94 |
| Pasto        | Colombia    |     3.6  |  23048 | False      | Quito         | Ecuador     |     1.22 | 125909 | True       | 208.79 |    2.96 |
| Quibdo       | Colombia    |    19.82 |  28945 | False      | Esmeraldas    | Ecuador     |     2.59 |  11248 | False      | 625.88 |    7.65 |
| David        | Panama      |     5.74 |  44527 | False      | San Jose      | Costa Rica  |     0.62 | 216603 | True       | 246.7  |    9.21 |
| Arauca       | Colombia    |     8.72 |   6677 | False      | Barinas       | Venezuela   |     5.56 | 116632 | True       | 177.04 |    1.57 |

## 3. Sobredispersión dentro de cada país (unidades fiables)

`overdisp` = varianza observada entre unidades / varianza esperada por el error de muestreo (IC bootstrap por hablante para SF; binomial por tuit con el mismo efecto de diseño para SH y EC). `chi2_df` ≈ 1 si no hay variación real; > 2 indica variación por encima del ruido.

| country        |   units |   SF_CV |   SF_overdisp |   SF_chi2_df |   SH_CV |   SH_overdisp |   SH_chi2_df |   EC_CV |   EC_overdisp |   EC_chi2_df |
|:---------------|--------:|--------:|--------------:|-------------:|--------:|--------------:|-------------:|--------:|--------------:|-------------:|
| Colombia       |      24 |    0.47 |         38.14 |        73.66 |    0.07 |          4.1  |         6.7  |    0.14 |          2.21 |         3    |
| Venezuela      |      13 |    0.2  |          9.95 |        17.25 |    0.04 |          2.62 |         5.5  |    0.09 |          1.57 |         1.81 |
| USA            |       9 |    0.62 |          7.22 |        19.56 |    0.08 |          2.8  |        13.72 |    0.1  |          0.68 |         1.41 |
| Ecuador        |      10 |    0.44 |          3.73 |         5.76 |    0.05 |          1.18 |         1.26 |    0.15 |          2.08 |         3.48 |
| Paraguay       |       5 |    0.54 |          1.89 |         6.25 |    0.07 |          2.42 |         3.3  |    0.12 |          1.22 |         2.27 |
| Panama         |       5 |    0.14 |          1.78 |         2.17 |    0.03 |          0.82 |         0.83 |    0.06 |          0.35 |         1.07 |
| Spain          |      35 |    0.32 |          1.56 |         2.05 |    0.1  |         16.8  |        30.92 |    0.14 |          4.46 |         7.59 |
| Costa Rica     |       3 |    0.45 |          1.55 |         2.21 |    0.01 |          0.05 |         0.07 |    0.27 |          2.29 |         3.62 |
| Dominican Rep. |       4 |    0.14 |          1.38 |         1.11 |    0.03 |          2.05 |         1.92 |    0.06 |          0.87 |         1.06 |
| Argentina      |      19 |    0.25 |          1.26 |         3.4  |    0.06 |          4.01 |         9.88 |    0.09 |          1.35 |         1.95 |
| Nicaragua      |       3 |    0.5  |          1.19 |         1.23 |    0.05 |          0.72 |         2.39 |    0.17 |          1.13 |         1.22 |
| Peru           |       6 |    0.48 |          1.09 |         2.74 |    0.04 |          0.59 |         0.61 |    0.18 |          1.63 |         1.97 |
| Mexico         |      31 |    0.22 |          1.07 |         1.56 |    0.06 |          4.12 |         5.96 |    0.15 |          5.03 |         5.74 |
| Uruguay        |       5 |    0.27 |          0.83 |         1.73 |    0.1  |          5.01 |         4.5  |    0.11 |          1.07 |         3.06 |
| Chile          |      14 |    0.24 |          0.61 |         1.7  |    0.04 |          0.57 |         0.95 |    0.14 |          1.37 |         2.13 |
| Honduras       |       4 |    0.26 |          0.45 |         0.72 |    0.08 |          2.19 |         3.57 |    0.09 |          0.52 |         1.4  |
| El Salvador    |       3 |    0.11 |          0.18 |         0.18 |    0.01 |          0.07 |         0.18 |    0.08 |          1.18 |         2.27 |
| Guatemala      |       4 |    0.09 |          0.11 |         0.18 |    0.04 |          1.3  |         1.08 |    0.08 |          1.25 |         2.04 |

## 4. Círculos de geolocalización solapados (tuits idénticos en texto y fecha)

| country        | city_A               |    n_A | city_B        |    n_B |   shared_tweets |   share_of_A_% |   share_of_B_% |
|:---------------|:---------------------|-------:|:--------------|-------:|----------------:|---------------:|---------------:|
| Venezuela      | Carora               | 184334 | Barquisimeto  | 174958 |          118252 |          64.15 |          67.59 |
| Dominican Rep. | San Pedro de Macoris | 536113 | Santo Domingo | 536170 |          403523 |          75.27 |          75.26 |

