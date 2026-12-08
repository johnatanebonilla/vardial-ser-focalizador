# Codificación a mano de uno de los autores (8 dic. 2026)

## 1. Tipología de los 150 falsos positivos del modelo colombiano

tuits: los 150. n fuera de train: con predicción del modelo completo (validación, test, test_geo). no SF: el modelo completo no los etiqueta SF (semilla 42 = modelo publicado).

| categoría        |   tuits |    % |   n fuera de train |   no SF, semilla 42 |   no SF, semilla 1337 |   no SF, semilla 2024 |
|:-----------------|--------:|-----:|-------------------:|--------------------:|----------------------:|----------------------:|
| YUXTAPOSICION    |      57 | 38   |                 34 |                  28 |                    26 |                    25 |
| SUJETO_CON_VERBO |      26 | 17.3 |                 19 |                  15 |                    14 |                    17 |
| ERRATA           |      21 | 14   |                 16 |                  12 |                     9 |                    11 |
| OTRA_SER         |      21 | 14   |                 10 |                   8 |                     7 |                     9 |
| DUDOSO           |      12 |  8   |                  6 |                   5 |                     5 |                     4 |
| HOMOGRAFIA       |       7 |  4.7 |                  4 |                   4 |                     4 |                     4 |
| SF_REAL          |       5 |  3.3 |                  3 |                   1 |                     2 |                     1 |
| IR_U_OTRO        |       1 |  0.7 |                  1 |                   1 |                     0 |                     1 |

### Proporción que el modelo completo deja de etiquetar SF, por grupo

| grupo                                  |   tuits |   n | semilla 42    | semilla 1337   | semilla 2024   |   media |
|:---------------------------------------|--------:|----:|:--------------|:---------------|:---------------|--------:|
| tipos de error (sin SF_REAL ni DUDOSO) |     133 |  84 | 68/84 = 0.810 | 60/84 = 0.714  | 67/84 = 0.798  |   0.774 |
| SF_REAL                                |       5 |   3 | 1/3 = 0.333   | 2/3 = 0.667    | 1/3 = 0.333    |   0.444 |
| DUDOSO                                 |      12 |   6 | 5/6 = 0.833   | 5/6 = 0.833    | 4/6 = 0.667    |   0.778 |
| total                                  |     150 |  93 | 74/93 = 0.796 | 67/93 = 0.720  | 72/93 = 0.774  |   0.763 |

### Acuerdo con la codificación de los tres modelos (19 nov.)

| fuente   |   coinciden |   de |   kappa de Cohen |
|:---------|------------:|-----:|-----------------:|
| claude   |          99 |  150 |            0.564 |
| gemma    |          64 |  150 |            0.318 |
| mistral  |          51 |  150 |            0.2   |
| mayoria  |          66 |  150 |            0.333 |

Mayoría: SIN_MAYORIA cuenta como categoría propia (nunca coincide).

Cruce manual (filas) por mayoría de los modelos (columnas):

| manual           |   DUDOSO |   ERRATA |   ERROR |   HOMOGRAFIA |   IR_U_OTRO |   OTRA_SER |   SF_REAL |   SIN_MAYORIA |   SUJETO_CON_VERBO |   YUXTAPOSICION |
|:-----------------|---------:|---------:|--------:|-------------:|------------:|-----------:|----------:|--------------:|-------------------:|----------------:|
| DUDOSO           |        1 |        2 |       0 |            1 |           0 |          0 |         2 |             6 |                  0 |               0 |
| ERRATA           |        0 |        6 |       0 |            0 |           1 |          1 |         2 |            11 |                  0 |               0 |
| HOMOGRAFIA       |        0 |        0 |       3 |            2 |           0 |          0 |         0 |             2 |                  0 |               0 |
| IR_U_OTRO        |        0 |        0 |       0 |            0 |           0 |          0 |         0 |             0 |                  0 |               1 |
| OTRA_SER         |        0 |        0 |       1 |            0 |           0 |          8 |         3 |             6 |                  0 |               3 |
| SF_REAL          |        0 |        0 |       1 |            1 |           0 |          1 |         1 |             1 |                  0 |               0 |
| SUJETO_CON_VERBO |        0 |        0 |       1 |            2 |           0 |          1 |         2 |            10 |                  6 |               4 |
| YUXTAPOSICION    |        0 |        3 |       0 |            1 |           0 |          1 |         4 |             6 |                  0 |              42 |

Entre los 108 tuits con mayoría: coinciden 66, kappa = 0.474.

## 2. Los 61 SF de consenso de España

| manual              |   tuits |
|:--------------------|--------:|
| SF_SIN_MARCA        |      29 |
| NO_SF               |      12 |
| SF_MARCA_PENINSULAR |       9 |
| SF_MARCA_AMERICANA  |       6 |
| DUDOSO              |       5 |

SF según el autor: 44 de 61. Sin marca latinoamericana: 38. No SF: 12. Dudoso: 5.

### Acuerdo con los tres modelos

| fuente   |   coinciden |   de |   kappa de Cohen |
|:---------|------------:|-----:|-----------------:|
| claude   |          42 |   61 |            0.554 |
| gemma    |          33 |   61 |            0.26  |
| mistral  |          33 |   61 |            0.288 |
| mayoria  |          36 |   61 |            0.382 |

SF o no SF (binario) frente a la mayoría de los modelos: los modelos dan SF en 48, el autor en 44, coinciden en 41 de 61.

### Por región

tweets: tuits con *ser* de España tras el tope de 10 por hablante (tasas_ciudad.csv). classifier rate: modelo completo.

| region         |   cities |          tweets |   SF_clasif |   share of tweets % |   classifier rate (per 1,000) |   consensus SF |   SF by hand |   of them without Latin American mark |   share of hand SF % |
|:---------------|---------:|----------------:|------------:|--------------------:|------------------------------:|---------------:|-------------:|--------------------------------------:|---------------------:|
| Andalusia      |        7 | 731003          |         270 |                28.6 |                          0.37 |             17 |           10 |                                    10 |                 22.7 |
| Canary Islands |        2 |  51667          |          32 |                 2   |                          0.62 |              3 |            3 |                                     3 |                  6.8 |
| Rest of Spain  |       27 |      1.7708e+06 |         665 |                69.3 |                          0.38 |             41 |           31 |                                    25 |                 70.5 |

Andalusia: 10 de 44 SF a mano (23 %), frente a 28.6 % de los tuits; binomial exacta p = 0.505.
Canary Islands: 3 de 44 SF a mano (7 %), frente a 2.0 % de los tuits; binomial exacta p = 0.059.
Andalucía y Canarias juntas: 13 de 44 (30 %), frente a 30.7 % de los tuits; p = 1.000.

Por ciudad (SF a mano / SF de consenso):

|                                              |   consenso |   a_mano |
|:---------------------------------------------|-----------:|---------:|
| ('Andalusia', 'Almeria')                     |          2 |        1 |
| ('Andalusia', 'Cadiz')                       |          3 |        1 |
| ('Andalusia', 'Cordoba')                     |          3 |        2 |
| ('Andalusia', 'Granada')                     |          2 |        2 |
| ('Andalusia', 'Malaga')                      |          6 |        4 |
| ('Andalusia', 'Sevilla')                     |          1 |        0 |
| ('Canary Islands', 'Santa Cruz de Tenerife') |          3 |        3 |
| ('Rest of Spain', 'Albacete')                |          1 |        0 |
| ('Rest of Spain', 'Alicante')                |          2 |        1 |
| ('Rest of Spain', 'Badajoz')                 |          1 |        1 |
| ('Rest of Spain', 'Barcelona')               |          3 |        3 |
| ('Rest of Spain', 'Bilbao')                  |          1 |        0 |
| ('Rest of Spain', 'Burgos')                  |          1 |        1 |
| ('Rest of Spain', 'Gijon')                   |          5 |        5 |
| ('Rest of Spain', 'La Coruña')               |          3 |        2 |
| ('Rest of Spain', 'Leon')                    |          3 |        2 |
| ('Rest of Spain', 'Lerida')                  |          1 |        1 |
| ('Rest of Spain', 'Madrid')                  |          6 |        4 |
| ('Rest of Spain', 'Murcia')                  |          1 |        1 |
| ('Rest of Spain', 'Pamplona')                |          1 |        1 |
| ('Rest of Spain', 'Salamanca')               |          1 |        1 |
| ('Rest of Spain', 'San Sebastian')           |          2 |        1 |
| ('Rest of Spain', 'Valencia')                |          2 |        2 |
| ('Rest of Spain', 'Valladolid')              |          1 |        0 |
| ('Rest of Spain', 'Zaragoza')                |          6 |        5 |

## 3. Claves para la comprobación de cifras

|                               | valor                                                |
|:------------------------------|:-----------------------------------------------------|
| tipologia_tuits               | 150                                                  |
| tipologia_errores             | 133                                                  |
| tipologia_errores_fuera       | 84                                                   |
| tipologia_errores_noSF_42     | 68                                                   |
| tipologia_errores_noSF_1337   | 60                                                   |
| tipologia_errores_noSF_2024   | 67                                                   |
| tipologia_erratas             | 21                                                   |
| tipologia_erratas_duplicacion | 8                                                    |
| espana_tuits                  | 61                                                   |
| espana_sf                     | 44                                                   |
| espana_no_sf                  | 12                                                   |
| espana_no_sf_erratas          | 8                                                    |
| espana_dudoso                 | 5                                                    |
| espana_sin_marca              | 29                                                   |
| espana_peninsular             | 9                                                    |
| espana_americana              | 6                                                    |
| espana_sf_modelos             | 48                                                   |
| espana_binario_coinciden      | 41                                                   |
| espana_ciudades_con_sf        | 21                                                   |
| espana_ciudades               | 36                                                   |
| ciudades_americana            | Barcelona, Gijon, Lerida, Madrid, Pamplona, Zaragoza |
| andalucia_sf                  | 10                                                   |
| andalucia_pct_sf              | 22.727272727272727                                   |
| andalucia_pct_tuits           | 28.62778316912567                                    |
| andalucia_tasa                | 0.3693555293206731                                   |
| resto_tasa                    | 0.37553563240200494                                  |
| tenerife_sf                   | 3                                                    |
| tenerife_pct_tuits            | 1.5753831838507069                                   |
| tenerife_tasa                 | 0.720908842319835                                    |
| tenerife_tasa_es_maxima       | True                                                 |
| laspalmas_tasa                | 0.2622377622377622                                   |
| laspalmas_sf                  | 3                                                    |
| laspalmas_tuits               | 11440                                                |
| espana_tasa_media             | 0.3786997635378312                                   |

