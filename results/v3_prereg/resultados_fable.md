# Claude Fable 5.2 como anotador adicional (exploratorio, 8 dic. 2026)

Mismos prompts de sistema y mismos bloques de 10 tuits que las tres familias. Una sola pasada, esfuerzo `high`, sin modelo de respaldo. No estaba en el prerregistro: es una comprobación posterior.

## 1. Guía revisada, parte sellado (n = 100; ronda de las familias: FINAL)

κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a las etiquetas humanas.

| anotador | κ | acuerdo | SF: precisión | SF: exhaustividad |
|---|---|---|---|---|
| fable | 0.582 | 78/100 | 13/21 | 13/21 |
| claude_opus | 0.554 | 77/100 | 12/20 | 12/21 |
| gemma | 0.388 | 62/100 | 18/46 | 18/21 |
| mistral | 0.182 | 45/100 | 16/48 | 16/21 |
| consenso_v3 | 0.477 | 69/100 | 17/33 | 17/21 |
| consenso_con_fable | 0.499 | 70/100 | 18/33 | 18/21 |

Etiquetas de Fable: {'COP': 64, 'SF': 21, 'ERRATA': 11, 'EC': 3, 'SH': 1}

Fable (filas) por humano (columnas):

| fable   |   COP |   EC |   NINGUNA |   SF |   SH |
|:--------|------:|-----:|----------:|-----:|-----:|
| COP     |    57 |    0 |         0 |    5 |    2 |
| EC      |     0 |    3 |         0 |    0 |    0 |
| NINGUNA |     4 |    0 |         4 |    3 |    0 |
| SF      |     5 |    1 |         1 |   13 |    1 |
| SH      |     0 |    0 |         0 |    0 |    1 |

Fable frente a Claude Opus: coinciden 94/100, κ = 0.885.

## 1. Guía revisada, parte ajuste (n = 100; ronda de las familias: R1)

κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a las etiquetas humanas.

| anotador | κ | acuerdo | SF: precisión | SF: exhaustividad |
|---|---|---|---|---|
| fable | 0.539 | 77/100 | 15/22 | 15/21 |
| claude_opus | 0.457 | 72/100 | 16/28 | 16/21 |
| gemma | 0.157 | 51/100 | 11/43 | 11/21 |
| mistral | 0.042 | 37/100 | 10/40 | 10/21 |
| consenso_v3 | 0.279 | 58/100 | 12/30 | 12/21 |
| consenso_con_fable | 0.307 | 60/100 | 12/29 | 12/21 |

Etiquetas de Fable: {'COP': 65, 'SF': 22, 'ERRATA': 12, 'EC': 1}

Fable (filas) por humano (columnas):

| fable   |   COP |   EC |   NINGUNA |   SF |   SH |
|:--------|------:|-----:|----------:|-----:|-----:|
| COP     |    57 |    0 |         0 |    4 |    4 |
| EC      |     0 |    1 |         0 |    0 |    0 |
| NINGUNA |     6 |    0 |         4 |    2 |    0 |
| SF      |     6 |    0 |         1 |   15 |    0 |

Fable frente a Claude Opus: coinciden 90/100, κ = 0.811.

## 1b. Las dos partes juntas (n = 200)

| anotador | κ | acuerdo | SF: precisión | SF: exhaustividad |
|---|---|---|---|---|
| fable | 0.561 | 155/200 | 28/43 | 28/42 |
| claude_opus | 0.505 | 149/200 | 28/48 | 28/42 |
| gemma | 0.277 | 113/200 | 29/89 | 29/42 |
| mistral | 0.113 | 82/200 | 26/88 | 26/42 |
| consenso_v3 | 0.379 | 127/200 | 29/63 | 29/42 |
| consenso_con_fable | 0.405 | 130/200 | 30/62 | 30/42 |

SF unánimes de la primera anotación: 50; humanas los rechazan en 26. Fable da SF en 31, de ellos 22 SF humanos; de los 26 rechazados, Fable rechaza 17.

España en la auditoría (id_aud, humano, Fable): A018 COP COP; A026 COP COP; A069 COP COP; A084 COP COP; A128 COP COP; A149 SH SH; A036 COP SF; A175 SH COP; A179 COP COP

## 2. Codificación: tipologia (n = 150), acuerdo con la codificación a mano

| fuente | coinciden | κ de Cohen |
|---|---|---|
| fable | 100/150 | 0.576 |
| claude | 99/150 | 0.564 |
| gemma | 64/150 | 0.318 |
| mistral | 51/150 | 0.200 |
| mayoria | 66/150 | 0.333 |

Mano (filas) por Fable (columnas):

| manual           |   DUDOSO |   ERRATA |   HOMOGRAFIA |   IR_U_OTRO |   OTRA_SER |   SF_REAL |   SUJETO_CON_VERBO |   YUXTAPOSICION |
|:-----------------|---------:|---------:|-------------:|------------:|-----------:|----------:|-------------------:|----------------:|
| DUDOSO           |        0 |        2 |            7 |           0 |          2 |         0 |                  0 |               1 |
| ERRATA           |        0 |       15 |            2 |           1 |          0 |         0 |                  2 |               1 |
| HOMOGRAFIA       |        0 |        0 |            7 |           0 |          0 |         0 |                  0 |               0 |
| IR_U_OTRO        |        0 |        0 |            0 |           1 |          0 |         0 |                  0 |               0 |
| OTRA_SER         |        0 |        0 |            0 |           1 |         14 |         2 |                  1 |               3 |
| SF_REAL          |        0 |        1 |            1 |           0 |          0 |         0 |                  1 |               2 |
| SUJETO_CON_VERBO |        1 |        0 |            4 |           0 |          0 |         0 |                 18 |               3 |
| YUXTAPOSICION    |        0 |        4 |            3 |           1 |          0 |         0 |                  4 |              45 |

Distribución de Fable: {'YUXTAPOSICION': 55, 'SUJETO_CON_VERBO': 26, 'HOMOGRAFIA': 24, 'ERRATA': 22, 'OTRA_SER': 16, 'IR_U_OTRO': 4, 'SF_REAL': 2, 'DUDOSO': 1}

## 2. Codificación: espana (n = 61), acuerdo con la codificación a mano

| fuente | coinciden | κ de Cohen |
|---|---|---|
| fable | 38/61 | 0.471 |
| claude | 42/61 | 0.554 |
| gemma | 33/61 | 0.260 |
| mistral | 33/61 | 0.288 |
| mayoria | 36/61 | 0.382 |

Mano (filas) por Fable (columnas):

| manual              |   DUDOSO |   NO_SF |   SF_MARCA_AMERICANA |   SF_MARCA_PENINSULAR |   SF_SIN_MARCA |
|:--------------------|---------:|--------:|---------------------:|----------------------:|---------------:|
| DUDOSO              |        1 |       1 |                    0 |                     0 |              3 |
| NO_SF               |        1 |       9 |                    0 |                     1 |              1 |
| SF_MARCA_AMERICANA  |        0 |       1 |                    5 |                     0 |              0 |
| SF_MARCA_PENINSULAR |        1 |       3 |                    0 |                     4 |              1 |
| SF_SIN_MARCA        |        0 |       8 |                    0 |                     2 |             19 |

SF frente al resto (binario), acuerdo con la mano: fable 43/61 (da SF en 36); claude 46/61 (da SF en 43); gemma 39/61 (da SF en 48); mistral 41/61 (da SF en 54); mayoria 41/61 (da SF en 48). La mano da SF en 44.

