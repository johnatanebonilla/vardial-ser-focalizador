## Tarea 9. Precisión del modelo colombiano frente a la etiqueta humana, ponderada por el diseño

Comprobación previa: las réplicas de `DosFases` reproducen las 9 columnas de tasas de `out/tasas_corregidas.csv` (diferencia máxima 4.4e-16), y el estimador de este script coincide con `comun.estimar` en E0 país por país. Variante del descuento sin *ser*: `C_excl_resto_sin_dudoso`.

Población: E0 = tuits que el modelo colombiano etiqueta SF en el corpus de los 20 países, 64,809 tuits (4,501 en la muestra, 3,998 en el oro, 250 descontados como sin *ser*, 253 excluidos y tratados como ausentes).

### Estimación principal y contraste con el consenso

Precisión de SF del modelo colombiano con IC 95 % (bootstrap en dos fases, 2.000 réplicas; contra el consenso solo se remuestrea la fase 1). *Toda la muestra*: filas de E0 de todas las particiones, pesos N/n. *test_geo*: solo las filas de E0 de test_geo, pesos 1/π.

| ámbito | humano, toda la muestra | consenso, toda la muestra | humano, test_geo | consenso, test_geo |
|---|---|---|---|---|
| 20 países | **0.301 [0.223, 0.373]** | 0.500 [0.479, 0.521] | 0.308 [0.227, 0.382] | 0.491 [0.463, 0.520] |
| núcleo (VE, PA) | **0.523 [0.343, 0.693]** | 0.819 [0.776, 0.860] | 0.536 [0.350, 0.711] | 0.821 [0.758, 0.877] |
| secundario (RD, EC, EE. UU.) | **0.297 [0.187, 0.397]** | 0.452 [0.415, 0.490] | 0.302 [0.187, 0.406] | 0.431 [0.376, 0.486] |
| piso (15 países) | **0.123 [0.077, 0.175]** | 0.255 [0.231, 0.279] | 0.121 [0.077, 0.171] | 0.235 [0.202, 0.268] |

Numerador y denominador de la estimación principal (20 países): 18,541 tuits SF estimados entre 61,615 tuits con *ser* de E0 (ponderados); en la muestra, 823.9 SF esperados en 3,998 filas del oro (0.206 sin ponderar).

| ámbito | numerador ponderado (SF humanos estimados) | denominador ponderado (tuits de E0 con *ser*) | filas del oro | SF esperados en la muestra | sin ponderar |
|---|---|---|---|---|---|
| 20 países | 18,541 | 61,615 | 3,998 | 823.9 | 0.206 |
| núcleo (VE, PA) | 12,656 | 24,198 | 474 | 249.0 | 0.525 |
| secundario (RD, EC, EE. UU.) | 2,182 | 7,354 | 679 | 212.9 | 0.314 |
| piso (15 países) | 3,704 | 30,063 | 2,845 | 361.9 | 0.127 |

### La cifra .49 del paper (Tabla 2)

Con la definición del paper (test_geo fuera de Colombia, pesos 1/π, predicción guardada `pred_v2`), la precisión contra el consenso es 0.491 [0.462, 0.520] (`out/ic_ponderadas.csv`), sobre 2,019 tuits predichos SF. Con las tasas humanas de celda en esos mismos tuits sale 0.308. En test_geo el estrato E0 tiene 2,012 filas; 16 tuits predichos SF por `pred_v2` están fuera de E0 y 9 filas de E0 no son SF para `pred_v2` (la predicción guardada se hizo sobre el texto del oro, y el estrato, sobre el corpus). Por estrato, la precisión contra el consenso en test_geo es 0.491 y en toda la muestra 0.500.

### Composición de E0 por celda (toda la muestra, 20 países)

*cuota*: parte del denominador ponderado. *valor*: lo que cuenta cada fila del tipo en el numerador (tasa humana de la celda, o la etiqueta de consenso fuera de celda). *aporte*: parte de la precisión que viene del tipo.

| tipo | filas de E0 | cuota ponderada | consenso SF | auditoría (celda entera) | valor | auditoría (solo E0) | aporte a la precisión |
|---|---|---|---|---|---|---|---|
| U núcleo | 338 | 0.277 | 1.00 | 9/13 | 0.692 | 9/12 | 0.192 |
| U secundario | 255 | 0.041 | 1.00 | 7/10 | 0.700 | 6/8 | 0.029 |
| U piso | 590 | 0.099 | 1.00 | 8/27 | 0.296 | 8/22 | 0.029 |
| D (SF discutido revisado) | 1,012 | 0.229 | 0.35 | 13/95 | 0.137 | 10/66 | 0.031 |
| N (sin ningún voto SF) | 1,076 | 0.211 | 0.00 | 4/50 | 0.080 | 4/50 | 0.017 |
| fuera de celda, consenso SF | 12 | 0.002 | 1.00 | — | 1.000 | — | 0.002 |
| fuera de celda, consenso no SF | 715 | 0.140 | 0.00 | — | 0.000 | — | 0.000 |

### Sensibilidades (toda la muestra, contra la etiqueta humana)

| variante | 20 países | núcleo (VE, PA) | secundario (RD, EC, EE. UU.) | piso (15 países) |
|---|---|---|---|---|
| principal (tasas de celda de 01) | 0.301 [0.223, 0.373] | 0.523 [0.343, 0.693] | 0.297 [0.187, 0.397] | 0.123 [0.077, 0.175] |
| sens. un único PPV para U (fijada en 01) | 0.251 [0.192, 0.317] | 0.373 [0.278, 0.479] | 0.221 [0.166, 0.281] | 0.160 [0.120, 0.207] |
| sens. tasas de celda solo con auditados de E0 | 0.329 [0.249, 0.402] | 0.566 [0.387, 0.726] | 0.318 [0.204, 0.421] | 0.141 [0.089, 0.195] |
| sens. sin ser de E0 como falsos positivos | 0.286 [0.212, 0.354] | 0.513 [0.335, 0.680] | 0.275 [0.174, 0.370] | 0.115 [0.072, 0.162] |
| sens. no SF fuera de celda con la tasa de N | 0.312 [0.235, 0.389] | 0.526 [0.345, 0.694] | 0.310 [0.198, 0.413] | 0.140 [0.085, 0.202] |

### Pesos por país (toda la muestra)

*peso*: tuits del corpus que representa cada fila (N/n). *cuota*: parte del denominador ponderado.

| país | N de E0 | filas con tipo | sin *ser* | filas del oro | peso | cuota | U | D | N | fuera SF | fuera no SF | P consenso | P humano |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| venezuela | 21,467 | 244 | 4 | 240 | 87.98 | 0.343 | 169 | 43 | 18 | 1 | 9 | 0.82 [0.77, 0.87] | 0.52 [0.34, 0.69] |
| panama | 3,188 | 242 | 8 | 234 | 13.17 | 0.050 | 169 | 30 | 20 | 1 | 14 | 0.81 [0.76, 0.86] | 0.53 [0.35, 0.70] |
| republica_dominicana | 4,137 | 241 | 24 | 217 | 17.17 | 0.060 | 57 | 66 | 61 | 1 | 32 | 0.39 [0.33, 0.46] | 0.25 [0.17, 0.34] |
| ecuador | 1,859 | 240 | 9 | 231 | 7.75 | 0.029 | 107 | 45 | 38 | 0 | 41 | 0.55 [0.49, 0.61] | 0.36 [0.22, 0.50] |
| usa | 1,935 | 243 | 12 | 231 | 7.96 | 0.030 | 91 | 48 | 47 | 0 | 45 | 0.48 [0.41, 0.54] | 0.32 [0.19, 0.45] |
| cuba | 2 | 2 | 0 | 2 | 1.00 | 0.000 | 0 | 1 | 1 | 0 | 0 | 0.50 [0.00, 1.00] | 0.11 [0.04, 0.19] |
| puerto_rico | 1,349 | 242 | 14 | 228 | 5.57 | 0.021 | 52 | 48 | 91 | 0 | 37 | 0.28 [0.22, 0.33] | 0.13 [0.08, 0.19] |
| argentina | 6,829 | 238 | 7 | 231 | 28.69 | 0.108 | 44 | 76 | 76 | 0 | 35 | 0.24 [0.19, 0.30] | 0.13 [0.08, 0.18] |
| honduras | 510 | 234 | 15 | 219 | 2.18 | 0.008 | 42 | 64 | 72 | 1 | 40 | 0.25 [0.20, 0.31] | 0.13 [0.08, 0.18] |
| uruguay | 1,347 | 230 | 8 | 222 | 5.86 | 0.021 | 38 | 56 | 67 | 3 | 58 | 0.21 [0.16, 0.27] | 0.12 [0.08, 0.17] |
| bolivia | 52 | 41 | 6 | 35 | 1.27 | 0.001 | 3 | 13 | 8 | 0 | 11 | 0.17 [0.06, 0.30] | 0.09 [0.05, 0.14] |
| costa_rica | 905 | 240 | 18 | 222 | 3.77 | 0.014 | 52 | 64 | 53 | 0 | 53 | 0.29 [0.24, 0.35] | 0.13 [0.08, 0.18] |
| guatemala | 763 | 230 | 18 | 212 | 3.32 | 0.011 | 46 | 62 | 67 | 0 | 37 | 0.28 [0.22, 0.34] | 0.13 [0.08, 0.18] |
| el_salvador | 468 | 232 | 19 | 213 | 2.02 | 0.007 | 36 | 62 | 75 | 1 | 39 | 0.22 [0.17, 0.28] | 0.12 [0.08, 0.17] |
| chile | 2,376 | 230 | 10 | 220 | 10.33 | 0.037 | 41 | 74 | 69 | 0 | 36 | 0.25 [0.20, 0.31] | 0.13 [0.08, 0.18] |
| nicaragua | 248 | 182 | 10 | 172 | 1.36 | 0.004 | 43 | 54 | 42 | 0 | 33 | 0.35 [0.28, 0.42] | 0.14 [0.08, 0.20] |
| mexico | 8,623 | 237 | 20 | 217 | 36.38 | 0.128 | 44 | 56 | 59 | 0 | 58 | 0.25 [0.19, 0.31] | 0.12 [0.07, 0.17] |
| paraguay | 752 | 234 | 10 | 224 | 3.21 | 0.012 | 56 | 60 | 68 | 3 | 37 | 0.32 [0.26, 0.38] | 0.15 [0.09, 0.21] |
| peru | 616 | 227 | 15 | 212 | 2.71 | 0.009 | 47 | 45 | 70 | 1 | 49 | 0.26 [0.20, 0.32] | 0.13 [0.08, 0.18] |
| spain | 7,383 | 239 | 23 | 216 | 30.89 | 0.108 | 46 | 45 | 74 | 0 | 51 | 0.26 [0.21, 0.32] | 0.12 [0.07, 0.17] |

### Proporciones crudas en la auditoría (sin ponderar)

TP / predichos SF, con Wilson 95 %. Para los modelos de tres semillas, las tres proporciones y su media (la cifra del paper). Coinciden con `out/modelos_vs_humano.csv` y con `control_humano.csv`.

| modelo | conjunto | 20 países | núcleo | secundario | piso |
|---|---|---|---|---|---|
| Colombian (v2) | test + test_geo (115) | 18/91 = 0.20 [0.13, 0.29] | 9/12 = 0.75 [0.47, 0.91] | 3/10 = 0.30 [0.11, 0.60] | 6/69 = 0.09 [0.04, 0.18] |
| Colombian (v2), por estrato | auditados de E0 en el oro, todas las particiones | 37/158 = 0.23 [0.17, 0.31] | 13/17 = 0.76 [0.53, 0.90] | 8/24 = 0.33 [0.18, 0.53] | 16/117 = 0.14 [0.09, 0.21] |
| COL only | test + test_geo (115) | 18/94, 17/78, 17/83; media 0.20 | 8/12, 8/13, 8/14; media 0.62 | 3/9, 3/10, 3/11; media 0.30 | 7/73, 6/55, 6/58; media 0.10 |
| Repeated (col_prior) | test + test_geo (115) | 18/71, 16/78, 16/55; media 0.25 | 8/10, 8/11, 8/10; media 0.78 | 3/10, 3/10, 3/9; media 0.31 | 7/51, 5/57, 5/36; media 0.12 |
| Easy (neg_faciles) | test + test_geo (115) | 17/58, 16/52, 15/42; media 0.32 | 8/10, 8/10, 8/10; media 0.80 | 3/8, 3/9, 3/8; media 0.36 | 6/40, 5/33, 4/24; media 0.16 |
| Hard (neg_dificiles) | test + test_geo (115) | 14/22, 13/21, 14/23; media 0.62 | 8/10, 7/9, 7/9; media 0.79 | 3/4, 3/5, 3/5; media 0.65 | 3/8, 3/7, 4/9; media 0.42 |
| +negatives | test + test_geo (115) | 13/20, 13/19, 14/23; media 0.65 | 7/9, 7/9, 7/9; media 0.78 | 3/4, 3/4, 3/5; media 0.70 | 3/7, 3/6, 4/9; media 0.46 |
| full | test + test_geo (115) | 17/40, 16/37, 16/35; media 0.44 | 8/11, 8/11, 7/9; media 0.74 | 3/6, 3/6, 3/6; media 0.50 | 6/23, 5/20, 6/20; media 0.27 |
| full, BETO | test + test_geo (115) | 14/37, 14/34, 14/32; media 0.41 | 7/9, 6/8, 7/9; media 0.77 | 3/5, 3/4, 3/5; media 0.65 | 4/23, 5/22, 4/18; media 0.21 |
| LOCO | test + test_geo (115) | 16/40, 16/39, 15/37; media 0.41 | 8/10, 8/10, 7/9; media 0.79 | 3/6, 3/6, 3/6; media 0.50 | 5/24, 5/23, 5/22; media 0.22 |

### Predicción y etiqueta humana dentro de una celda

Tuits auditados de cada celda según la predicción del modelo: humanos SF / auditados. Si la predicción fuera independiente de la etiqueta humana dentro de la celda, las dos proporciones serían iguales. *cuota*: parte de los predichos SF del modelo en test_geo (pesos 1/π) que cae en la celda.

| modelo | celda | auditados | predichos SF: humanos SF | predichos no SF: humanos SF | cuota |
|---|---|---|---|---|---|
| Colombian (v2): E0 frente a S1–S3, auditados en el oro (195) | U (las tres) | 50 | 23/42 | 1/8 | — |
| Colombian (v2): E0 frente a S1–S3, auditados en el oro (195) | D | 95 | 10/66 | 3/29 | — |
| Colombian (v2): E0 frente a S1–S3, auditados en el oro (195) | N | 50 | 4/50 | 0/0 | — |
| Colombian (v2), test + test_geo (115) | U (las tres) | 28 | 10/23 | 0/5 | 0.431 |
| Colombian (v2), test + test_geo (115) | D | 57 | 6/38 | 1/19 | 0.211 |
| Colombian (v2), test + test_geo (115) | N | 30 | 2/30 | 0/0 | 0.216 |
| Colombian (v2), test + test_geo (115) | fuera de celda (sin auditar) | 0 | 0/0 | 0/0 | 0.142 |
| +negatives, semilla 42, test + test_geo (115) | U (las tres) | 28 | 9/14 | 1/14 | 0.828 |
| +negatives, semilla 42, test + test_geo (115) | D | 57 | 3/5 | 4/52 | 0.126 |
| +negatives, semilla 42, test + test_geo (115) | N | 30 | 1/1 | 1/29 | 0.020 |
| +negatives, semilla 42, test + test_geo (115) | fuera de celda (sin auditar) | 0 | 0/0 | 0/0 | 0.025 |
| full, semilla 42, test + test_geo (115) | U (las tres) | 28 | 10/24 | 0/4 | 0.708 |
| full, semilla 42, test + test_geo (115) | D | 57 | 6/14 | 1/43 | 0.170 |
| full, semilla 42, test + test_geo (115) | N | 30 | 1/2 | 1/28 | 0.059 |
| full, semilla 42, test + test_geo (115) | fuera de celda (sin auditar) | 0 | 0/0 | 0/0 | 0.064 |

