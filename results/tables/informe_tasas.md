# Tasas de SF (E7)

SF por cada 1.000 tuits con *ser*; esquema A (tope de 10 tweets por hablante), IC bootstrap de hablantes. `bruta_tweet`: modelo sobre todos los tweets sin RT/Replying (población del diseño). `tasa_diseno`: solo anotación, estimador estratificado. `tasa_A_cal` = tasa_A × factor_cal del país (sensibilidad).

## País

| fuente   | country              |   hablantes |   tweets_A |   tasa_A |   boot_lo |   boot_hi |   hablantes_con_SF_% |   bruta_tweet |   tasa_diseno |   diseno_lo |   diseno_hi |   factor_cal |
|:---------|:---------------------|------------:|-----------:|---------:|----------:|----------:|---------------------:|--------------:|--------------:|------------:|------------:|-------------:|
| hisp     | Colombia             |      395132 |    1521197 |     8.14 |      7.99 |      8.29 |                 2.93 |          9.42 |        nan    |      nan    |      nan    |       nan    |
| hisp     | Venezuela            |      337837 |    1242883 |     5.78 |      5.64 |      5.91 |                 2.03 |          5.76 |          6.29 |        5.61 |        7.12 |         1.09 |
| hisp     | Panama               |       49315 |     191184 |     4.88 |      4.57 |      5.19 |                 1.83 |          5.51 |          5.42 |        5.04 |        5.81 |         0.98 |
| hisp     | Republica Dominicana |      102370 |     401811 |     1.59 |      1.47 |      1.72 |                 0.62 |          1.55 |          1.42 |        1.06 |        1.93 |         0.92 |
| hisp     | Ecuador              |       89784 |     338482 |     1.52 |      1.4  |      1.66 |                 0.56 |          1.45 |          1.5  |        1.21 |        2.01 |         1.04 |
| hisp     | USA                  |      170489 |     410769 |     1.52 |      1.4  |      1.64 |                 0.35 |          1.58 |          1.3  |        1.12 |        1.48 |         0.82 |
| hisp     | Cuba                 |         643 |        894 |     1.12 |      0    |      3.6  |                 0.16 |          1.01 |          1.08 |        0    |        2.24 |         1.07 |
| hisp     | Puerto Rico          |       39300 |     168774 |     1.05 |      0.89 |      1.21 |                 0.45 |          1.1  |          0.7  |        0.56 |        0.84 |         0.63 |
| hisp     | Argentina            |      400801 |    1615672 |     0.75 |      0.71 |      0.79 |                 0.3  |          0.77 |          0.48 |        0.37 |        0.58 |         0.63 |
| hisp     | Honduras             |       30153 |     115585 |     0.74 |      0.59 |      0.91 |                 0.29 |          0.71 |          0.42 |        0.33 |        0.52 |         0.6  |
| hisp     | Uruguay              |       43328 |     191940 |     0.7  |      0.58 |      0.81 |                 0.31 |          0.8  |          0.56 |        0.44 |        0.7  |         0.7  |
| hisp     | Bolivia              |        7682 |      21493 |     0.7  |      0.37 |      1.07 |                 0.2  |          0.64 |          0.21 |        0.07 |        0.35 |         0.32 |
| hisp     | Costa Rica           |       31721 |     122324 |     0.69 |      0.54 |      0.85 |                 0.27 |          0.75 |          0.55 |        0.44 |        0.66 |         0.73 |
| hisp     | Guatemala            |       61368 |     234378 |     0.67 |      0.56 |      0.78 |                 0.26 |          0.68 |          0.41 |        0.32 |        0.49 |         0.6  |
| hisp     | El Salvador          |       33812 |     143817 |     0.61 |      0.48 |      0.74 |                 0.26 |          0.64 |          0.32 |        0.24 |        0.4  |         0.49 |
| hisp     | Chile                |      198220 |     671372 |     0.58 |      0.52 |      0.64 |                 0.2  |          0.56 |          0.39 |        0.31 |        0.47 |         0.69 |
| hisp     | Nicaragua            |       11126 |      50479 |     0.55 |      0.35 |      0.77 |                 0.25 |          0.59 |          0.43 |        0.35 |        0.52 |         0.72 |
| hisp     | Mexico               |      779063 |    2644890 |     0.55 |      0.52 |      0.58 |                 0.19 |          0.52 |          0.35 |        0.27 |        0.43 |         0.68 |
| hisp     | Paraguay             |       52257 |     224709 |     0.5  |      0.41 |      0.6  |                 0.21 |          0.63 |          0.5  |        0.4  |        0.62 |         0.8  |
| hisp     | Peru                 |       71825 |     236485 |     0.48 |      0.4  |      0.57 |                 0.16 |          0.46 |          0.45 |        0.26 |        0.78 |         0.98 |
| hisp     | Spain                |      677029 |    2553474 |     0.38 |      0.35 |      0.4  |                 0.14 |          0.38 |          0.31 |        0.24 |        0.38 |         0.82 |
| col      | Colombia             |      538307 |    1948264 |     8.06 |      7.93 |      8.19 |                 2.73 |          9.33 |        nan    |      nan    |      nan    |       nan    |

## Provincia / estado / departamento (tweet_hisp)

| country              | adm1                                  |   hablantes |   tasa_A |   boot_lo |   boot_hi |   tasa_A_cal | pocos_hablantes   | fiable   | evidencia   |
|:---------------------|:--------------------------------------|------------:|---------:|----------:|----------:|-------------:|:------------------|:---------|:------------|
| Argentina            | Buenos Aires                          |       62552 |     1.03 |      0.92 |      1.15 |         0.65 | False             | True     | A           |
| Argentina            | Neuquén                               |       10848 |     1.01 |      0.74 |      1.29 |         0.63 | False             | True     | A           |
| Argentina            | La Pampa                              |        4211 |     0.98 |      0.57 |      1.41 |         0.62 | False             | True     | A           |
| Argentina            | Santiago del Estero                   |        4131 |     0.94 |      0.56 |      1.44 |         0.59 | False             | True     | A           |
| Argentina            | Entre Ríos                            |       13775 |     0.92 |      0.68 |      1.18 |         0.58 | False             | True     | A           |
| Argentina            | La Rioja                              |        2258 |     0.83 |      0.24 |      1.44 |         0.52 | False             | True     | C           |
| Argentina            | Catamarca                             |        3780 |     0.79 |      0.42 |      1.24 |         0.5  | False             | True     | B           |
| Argentina            | Córdoba                               |       43690 |     0.76 |      0.62 |      0.89 |         0.48 | False             | True     | A           |
| Argentina            | Santa Fe                              |       46056 |     0.72 |      0.6  |      0.84 |         0.46 | False             | True     | A           |
| Argentina            | Salta                                 |        8216 |     0.69 |      0.42 |      0.96 |         0.43 | False             | True     | A           |
| Argentina            | Jujuy                                 |        3145 |     0.68 |      0.25 |      1.22 |         0.43 | False             | True     | B           |
| Argentina            | Ciudad de Buenos Aires                |      127378 |     0.68 |      0.6  |      0.75 |         0.42 | False             | True     | A           |
| Argentina            | Chubut                                |        4070 |     0.6  |      0.31 |      0.97 |         0.38 | False             | True     | B           |
| Argentina            | San Juan                              |        5547 |     0.59 |      0.31 |      0.93 |         0.37 | False             | True     | A           |
| Argentina            | Misiones                              |       11829 |     0.58 |      0.38 |      0.8  |         0.37 | False             | True     | A           |
| Argentina            | Corrientes                            |       13871 |     0.56 |      0.39 |      0.74 |         0.35 | False             | True     | A           |
| Argentina            | Formosa                               |        3748 |     0.53 |      0.22 |      0.92 |         0.33 | False             | True     | B           |
| Argentina            | Mendoza                               |       17065 |     0.5  |      0.34 |      0.68 |         0.32 | False             | True     | A           |
| Argentina            | Tucumán                               |       14488 |     0.47 |      0.32 |      0.63 |         0.3  | False             | True     | A           |
| Argentina            | San Luis                              |         143 |     0    |      0    |      0    |         0    | False             | False    |             |
| Bolivia              | Chuquisaca                            |         323 |     1.49 |      0    |      4.87 |         0.48 | False             | False    |             |
| Bolivia              | La Paz                                |        2387 |     0.83 |      0.27 |      1.54 |         0.27 | False             | True     | C           |
| Bolivia              | Santa Cruz                            |        3151 |     0.76 |      0.22 |      1.38 |         0.24 | False             | True     | C           |
| Bolivia              | Cochabamba                            |        1133 |     0.34 |      0    |      1.05 |         0.11 | False             | False    |             |
| Bolivia              | Oruro                                 |         204 |     0    |      0    |      0    |         0    | False             | False    |             |
| Bolivia              | Potosí                                |         146 |     0    |      0    |      0    |         0    | False             | False    |             |
| Bolivia              | Tarija                                |         338 |     0    |      0    |      0    |         0    | False             | False    |             |
| Chile                | Los Lagos                             |       11116 |     0.84 |      0.57 |      1.14 |         0.58 | False             | False    | A           |
| Chile                | Coquimbo                              |        4025 |     0.83 |      0.28 |      1.4  |         0.57 | False             | True     | B           |
| Chile                | Tarapacá                              |        5350 |     0.78 |      0.39 |      1.23 |         0.54 | False             | True     | B           |
| Chile                | Antofagasta                           |        9398 |     0.75 |      0.44 |      1.06 |         0.52 | False             | True     | A           |
| Chile                | Maule                                 |       11861 |     0.71 |      0.47 |      1.01 |         0.49 | False             | True     | A           |
| Chile                | Libertador General Bernardo O'Higgins |        7358 |     0.71 |      0.41 |      1.09 |         0.49 | False             | True     | A           |
| Chile                | La Araucanía                          |        5915 |     0.67 |      0.35 |      1.09 |         0.46 | False             | True     | A           |
| Chile                | Los Ríos                              |        3591 |     0.66 |      0.19 |      1.23 |         0.46 | False             | True     | B           |
| Chile                | Valparaíso                            |       44057 |     0.62 |      0.5  |      0.74 |         0.43 | False             | True     | A           |
| Chile                | Atacama                               |        2570 |     0.59 |      0.12 |      1.14 |         0.41 | False             | True     | C           |
| Chile                | Arica y Parinacota                    |        3064 |     0.59 |      0.19 |      1.12 |         0.4  | False             | True     | B           |
| Chile                | Región Metropolitana de Santiago      |       65499 |     0.48 |      0.4  |      0.58 |         0.33 | False             | True     | A           |
| Chile                | Magallanes y Antártica Chilena        |        3061 |     0.48 |      0.15 |      0.89 |         0.33 | False             | True     | B           |
| Chile                | Bío-Bío                               |       16741 |     0.42 |      0.26 |      0.58 |         0.29 | False             | True     | A           |
| Chile                | Ñuble                                 |        4614 |     0.31 |      0.06 |      0.63 |         0.22 | False             | True     | B           |
| Colombia             | Chocó                                 |        1913 |    19.82 |     16.69 |     23.14 |       nan    | False             | True     | C           |
| Colombia             | Cesar                                 |       12300 |    14.38 |     13.33 |     15.48 |       nan    | False             | True     | A           |
| Colombia             | La Guajira                            |        4492 |    13.83 |     12.16 |     15.62 |       nan    | False             | True     | B           |
| Colombia             | Atlántico                             |       31530 |    13.22 |     12.59 |     13.84 |       nan    | False             | True     | A           |
| Colombia             | Risaralda                             |       14345 |    11.69 |     10.81 |     12.59 |       nan    | False             | True     | A           |
| Colombia             | Magdalena                             |       13062 |    10.18 |      9.3  |     11.11 |       nan    | False             | True     | A           |
| Colombia             | Sucre                                 |        7848 |     9.94 |      8.91 |     11.12 |       nan    | False             | False    | A           |
| Colombia             | Caldas                                |       10092 |     9.79 |      8.85 |     10.79 |       nan    | False             | True     | A           |
| Colombia             | Córdoba                               |        8499 |     9.76 |      8.8  |     10.82 |       nan    | False             | True     | A           |
| Colombia             | Quindío                               |        9673 |     9.74 |      8.63 |     10.9  |       nan    | False             | True     | A           |
| Colombia             | Arauca                                |        1232 |     8.72 |      6.06 |     11.63 |       nan    | False             | False    |             |
| Colombia             | Tolima                                |       21194 |     8.67 |      8.04 |      9.29 |       nan    | False             | True     | A           |
| Colombia             | Antioquia                             |       33395 |     8.46 |      7.94 |      9.03 |       nan    | False             | True     | A           |
| Colombia             | Bolívar                               |       22558 |     8.06 |      7.47 |      8.65 |       nan    | False             | True     | A           |
| Colombia             | Santander                             |       25438 |     6.97 |      6.45 |      7.48 |       nan    | False             | True     | A           |
| Colombia             | San Andrés y Providencia              |        2490 |     6.56 |      4.5  |      9.06 |       nan    | False             | True     | C           |
| Colombia             | Valle del Cauca                       |       34952 |     6.55 |      6.08 |      7.01 |       nan    | False             | True     | A           |
| Colombia             | Norte de Santander                    |       22869 |     5.88 |      5.34 |      6.34 |       nan    | False             | True     | A           |
| Colombia             | Cauca                                 |        4028 |     5.47 |      4.34 |      6.65 |       nan    | False             | True     | B           |
| Colombia             | Casanare                              |        2621 |     5.34 |      3.84 |      7.05 |       nan    | False             | True     | C           |
| Colombia             | Meta                                  |       10874 |     5.24 |      4.51 |      6.07 |       nan    | False             | True     | A           |
| Colombia             | Bogota                                |       83274 |     4.96 |      4.7  |      5.23 |       nan    | False             | True     | A           |
| Colombia             | Boyacá                                |        5712 |     4.78 |      3.88 |      5.82 |       nan    | False             | True     | B           |
| Colombia             | Caquetá                               |        1598 |     4.76 |      2.92 |      6.54 |       nan    | False             | True     | C           |
| Colombia             | Huila                                 |        5761 |     4.64 |      3.75 |      5.5  |       nan    | False             | True     | A           |
| Colombia             | Nariño                                |        3382 |     3.6  |      2.51 |      4.71 |       nan    | False             | True     | B           |
| Costa Rica           | Limón                                 |        8307 |     0.96 |      0.63 |      1.32 |         0.7  | False             | True     | A           |
| Costa Rica           | Puntarenas                            |        2657 |     0.63 |      0.13 |      1.25 |         0.47 | False             | True     | C           |
| Costa Rica           | San José                              |       18689 |     0.63 |      0.45 |      0.8  |         0.46 | False             | False    | A           |
| Costa Rica           | Guanacaste                            |        2068 |     0.37 |      0    |      0.94 |         0.27 | False             | True     | C           |
| Cuba                 | Ciudad de la Habana                   |         643 |     1.12 |      0    |      4.15 |         1.2  | False             | False    |             |
| Ecuador              | Esmeraldas                            |        1930 |     2.59 |      1.36 |      3.96 |         2.69 | False             | True     | C           |
| Ecuador              | Chimborazo                            |        5084 |     2.09 |      1.37 |      2.88 |         2.17 | False             | True     | B           |
| Ecuador              | Manabi                                |        7056 |     1.99 |      1.47 |      2.56 |         2.07 | False             | True     | A           |
| Ecuador              | Guayas                                |       35918 |     1.73 |      1.52 |      1.95 |         1.8  | False             | True     | A           |
| Ecuador              | Santo Domingo de los Tsáchilas        |        2378 |     1.28 |      0.52 |      2.11 |         1.33 | False             | True     | C           |
| Ecuador              | El Oro                                |        5552 |     1.25 |      0.82 |      1.71 |         1.3  | False             | True     | A           |
| Ecuador              | Pichincha                             |       18905 |     1.22 |      0.95 |      1.51 |         1.26 | False             | True     | A           |
| Ecuador              | Tungurahua                            |        4397 |     1.2  |      0.66 |      1.81 |         1.24 | False             | True     | B           |
| Ecuador              | Azuay                                 |        6010 |     0.77 |      0.42 |      1.19 |         0.8  | False             | True     | A           |
| Ecuador              | Loja                                  |        2554 |     0.5  |      0.1  |      0.97 |         0.52 | False             | True     | B           |
| El Salvador          | San Miguel                            |        4131 |     0.66 |      0.3  |      1.08 |         0.32 | False             | True     | B           |
| El Salvador          | San Salvador                          |       24131 |     0.62 |      0.48 |      0.77 |         0.31 | False             | True     | A           |
| El Salvador          | Santa Ana                             |        5550 |     0.53 |      0.24 |      0.85 |         0.26 | False             | True     | A           |
| Guatemala            | Alta Verapaz                          |        1187 |     0.96 |      0.21 |      2    |         0.58 | False             | False    |             |
| Guatemala            | Suchitepéquez                         |        6141 |     0.74 |      0.36 |      1.15 |         0.45 | False             | True     | A           |
| Guatemala            | Jutiapa                               |        3314 |     0.7  |      0.26 |      1.25 |         0.42 | False             | True     | B           |
| Guatemala            | Guatemala                             |       31946 |     0.68 |      0.54 |      0.82 |         0.41 | False             | True     | A           |
| Guatemala            | Escuintla                             |        8667 |     0.64 |      0.38 |      0.93 |         0.38 | False             | False    | A           |
| Guatemala            | Quezaltenango                         |       10113 |     0.6  |      0.4  |      0.85 |         0.36 | False             | True     | A           |
| Honduras             | Comayagua                             |        1488 |     1.24 |      0.41 |      2.37 |         0.74 | False             | False    |             |
| Honduras             | Atlántida                             |        1783 |     0.91 |      0.18 |      1.79 |         0.54 | False             | True     | C           |
| Honduras             | Cortés                                |        8025 |     0.83 |      0.5  |      1.17 |         0.5  | False             | True     | A           |
| Honduras             | Francisco Morazán                     |       11747 |     0.75 |      0.54 |      1    |         0.45 | False             | False    | A           |
| Honduras             | Choluteca                             |        2185 |     0.67 |      0.21 |      1.23 |         0.4  | False             | True     | C           |
| Honduras             | El Paraíso                            |        3982 |     0.49 |      0.16 |      0.9  |         0.29 | False             | True     | B           |
| Honduras             | Olancho                               |         943 |     0    |      0    |      0    |         0    | False             | False    |             |
| Mexico               | Baja California                       |       17299 |     0.71 |      0.49 |      0.93 |         0.48 | False             | True     | A           |
| Mexico               | Yucatán                               |       22000 |     0.71 |      0.55 |      0.88 |         0.48 | False             | True     | A           |
| Mexico               | Tabasco                               |       18127 |     0.71 |      0.53 |      0.91 |         0.48 | False             | True     | A           |
| Mexico               | Quintana Roo                          |       38172 |     0.71 |      0.54 |      0.88 |         0.48 | False             | True     | A           |
| Mexico               | Coahuila                              |       21826 |     0.68 |      0.49 |      0.87 |         0.46 | False             | True     | A           |
| Mexico               | Guerrero                              |       17586 |     0.64 |      0.43 |      0.89 |         0.43 | False             | True     | A           |
| Mexico               | Baja California Sur                   |        2717 |     0.63 |      0.21 |      1.18 |         0.43 | False             | True     | C           |
| Mexico               | Distrito Federal                      |      121718 |     0.6  |      0.52 |      0.68 |         0.41 | False             | True     | A           |
| Mexico               | Chiapas                               |       27092 |     0.6  |      0.48 |      0.76 |         0.41 | False             | True     | A           |
| Mexico               | Jalisco                               |       44531 |     0.6  |      0.47 |      0.73 |         0.4  | False             | True     | A           |
| Mexico               | Nayarit                               |        2864 |     0.58 |      0.11 |      1.07 |         0.39 | False             | True     | C           |
| Mexico               | Hidalgo                               |       18594 |     0.58 |      0.4  |      0.76 |         0.39 | False             | True     | A           |
| Mexico               | Tamaulipas                            |       31209 |     0.55 |      0.42 |      0.69 |         0.37 | False             | True     | A           |
| Mexico               | Sinaloa                               |       18685 |     0.55 |      0.39 |      0.72 |         0.37 | False             | True     | A           |
| Mexico               | Chihuahua                             |       14936 |     0.54 |      0.35 |      0.74 |         0.36 | False             | True     | A           |
| Mexico               | San Luis Potosí                       |       10949 |     0.54 |      0.33 |      0.78 |         0.36 | False             | True     | A           |
| Mexico               | Veracruz                              |       49235 |     0.52 |      0.43 |      0.64 |         0.35 | False             | True     | A           |
| Mexico               | Nuevo León                            |       45945 |     0.52 |      0.41 |      0.62 |         0.35 | False             | True     | A           |
| Mexico               | Zacatecas                             |        5237 |     0.51 |      0.22 |      0.87 |         0.35 | False             | True     | B           |
| Mexico               | México                                |       67149 |     0.51 |      0.41 |      0.62 |         0.35 | False             | True     | A           |
| Mexico               | Morelos                               |       17299 |     0.48 |      0.29 |      0.69 |         0.33 | False             | True     | A           |
| Mexico               | Guanajuato                            |       28101 |     0.47 |      0.35 |      0.6  |         0.32 | False             | True     | A           |
| Mexico               | Aguascalientes                        |        7490 |     0.47 |      0.24 |      0.76 |         0.32 | False             | True     | A           |
| Mexico               | Puebla                                |       33028 |     0.47 |      0.35 |      0.58 |         0.31 | False             | True     | A           |
| Mexico               | Sonora                                |       25697 |     0.45 |      0.33 |      0.57 |         0.31 | False             | True     | A           |
| Mexico               | Oaxaca                                |       10232 |     0.4  |      0.2  |      0.63 |         0.27 | False             | True     | A           |
| Mexico               | Querétaro                             |       29527 |     0.4  |      0.28 |      0.53 |         0.27 | False             | True     | A           |
| Mexico               | Campeche                              |       11610 |     0.38 |      0.24 |      0.56 |         0.26 | False             | True     | A           |
| Mexico               | Colima                                |        3009 |     0.37 |      0.09 |      0.75 |         0.25 | False             | True     | B           |
| Mexico               | Michoacán                             |       12584 |     0.32 |      0.15 |      0.51 |         0.22 | False             | True     | A           |
| Mexico               | Durango                               |        4615 |     0.29 |      0.06 |      0.54 |         0.19 | False             | True     | B           |
| Nicaragua            | Estelí                                |         572 |     1.12 |      0    |      3.07 |         0.81 | False             | False    |             |
| Nicaragua            | Matagalpa                             |        1378 |     0.92 |      0.19 |      1.76 |         0.67 | False             | True     | C           |
| Nicaragua            | Managua                               |        7747 |     0.51 |      0.29 |      0.75 |         0.37 | False             | True     | A           |
| Nicaragua            | Chinandega                            |        1429 |     0.35 |      0    |      0.86 |         0.25 | False             | True     | C           |
| Panama               | Chiriquí                              |        4375 |     5.74 |      4.71 |      6.9  |         5.66 | False             | True     | B           |
| Panama               | Veraguas                              |        5253 |     5.6  |      4.61 |      6.71 |         5.52 | False             | True     | B           |
| Panama               | Coclé                                 |        4960 |     5.02 |      3.77 |      6.34 |         4.95 | False             | True     | B           |
| Panama               | Panama                                |       30898 |     4.73 |      4.35 |      5.12 |         4.66 | False             | True     | A           |
| Panama               | Colón                                 |        3829 |     4.04 |      3.07 |      5.09 |         3.98 | False             | True     | B           |
| Paraguay             | Guairá                                |        1898 |     1.02 |      0.38 |      1.76 |         0.82 | False             | True     | C           |
| Paraguay             | Concepción                            |         810 |     0.92 |      0    |      1.99 |         0.74 | False             | False    |             |
| Paraguay             | Amambay                               |        1216 |     0.85 |      0.17 |      1.59 |         0.68 | False             | True     | C           |
| Paraguay             | Alto Paraná                           |        7894 |     0.56 |      0.32 |      0.83 |         0.45 | False             | True     | A           |
| Paraguay             | Asunción                              |       37840 |     0.47 |      0.37 |      0.58 |         0.38 | False             | True     | A           |
| Paraguay             | Caaguazú                              |        2599 |     0.17 |      0    |      0.43 |         0.14 | False             | True     | B           |
| Peru                 | Ucayali                               |         644 |     1.23 |      0    |      3.17 |         1.21 | False             | False    |             |
| Peru                 | Tacna                                 |        1170 |     1.01 |      0    |      2.22 |         1    | False             | False    |             |
| Peru                 | Arequipa                              |        3818 |     0.74 |      0.27 |      1.34 |         0.73 | False             | True     | B           |
| Peru                 | Áncash                                |        1490 |     0.73 |      0    |      1.68 |         0.71 | False             | False    |             |
| Peru                 | Ica                                   |        1815 |     0.64 |      0    |      1.45 |         0.63 | False             | False    |             |
| Peru                 | Piura                                 |        2526 |     0.57 |      0.14 |      1.14 |         0.56 | False             | True     | C           |
| Peru                 | Lima Province                         |       45075 |     0.51 |      0.41 |      0.62 |         0.5  | False             | True     | A           |
| Peru                 | Cusco                                 |        2946 |     0.33 |      0    |      0.95 |         0.32 | False             | True     | C           |
| Peru                 | Lambayeque                            |        3110 |     0.3  |      0    |      0.69 |         0.29 | False             | True     | B           |
| Peru                 | Loreto                                |        1159 |     0.28 |      0    |      0.91 |         0.28 | False             | False    |             |
| Peru                 | La Libertad                           |        6069 |     0.17 |      0.04 |      0.38 |         0.17 | False             | True     | A           |
| Peru                 | Cajamarca                             |         858 |     0    |      0    |      0    |         0    | False             | False    |             |
| Peru                 | Junín                                 |         866 |     0    |      0    |      0    |         0    | False             | False    |             |
| Peru                 | Puno                                  |         279 |     0    |      0    |      0    |         0    | False             | False    |             |
| Puerto Rico          | Puerto Rico                           |       39300 |     1.05 |      0.89 |      1.21 |         0.66 | False             | True     | A           |
| Republica Dominicana | Distrito Nacional                     |       45780 |     1.73 |      1.55 |      1.94 |         1.59 | False             | False    | A           |
| Republica Dominicana | Duarte                                |       10766 |     1.7  |      1.27 |      2.08 |         1.57 | False             | True     | A           |
| Republica Dominicana | San Pedro de Macorís                  |       21856 |     1.48 |      1.2  |      1.77 |         1.36 | False             | True     | A           |
| Republica Dominicana | Santiago                              |       14415 |     1.38 |      1.09 |      1.68 |         1.27 | False             | True     | A           |
| Republica Dominicana | La Altagracia                         |        9553 |     1.22 |      0.87 |      1.6  |         1.12 | False             | True     | A           |
| Spain                | Santa Cruz de Tenerife                |       10347 |     0.72 |      0.49 |      0.97 |         0.59 | False             | True     | A           |
| Spain                | Baleares                              |       12275 |     0.66 |      0.43 |      0.91 |         0.54 | False             | True     | A           |
| Spain                | Bizkaia                               |       19991 |     0.59 |      0.42 |      0.77 |         0.48 | False             | True     | A           |
| Spain                | Almería                               |       13796 |     0.57 |      0.4  |      0.78 |         0.47 | False             | True     | A           |
| Spain                | Cantabria                             |       13134 |     0.5  |      0.32 |      0.69 |         0.41 | False             | True     | A           |
| Spain                | Salamanca                             |       11107 |     0.49 |      0.29 |      0.71 |         0.4  | False             | True     | A           |
| Spain                | Álava                                 |        6241 |     0.44 |      0.18 |      0.75 |         0.36 | False             | True     | A           |
| Spain                | La Rioja                              |        5868 |     0.44 |      0.22 |      0.71 |         0.36 | False             | True     | A           |
| Spain                | Lérida                                |        3895 |     0.44 |      0.09 |      0.87 |         0.36 | False             | True     | B           |
| Spain                | Málaga                                |       36791 |     0.44 |      0.34 |      0.55 |         0.36 | False             | True     | A           |
| Spain                | Córdoba                               |       15708 |     0.43 |      0.27 |      0.6  |         0.35 | False             | True     | A           |
| Spain                | León                                  |        7650 |     0.43 |      0.2  |      0.67 |         0.35 | False             | True     | A           |
| Spain                | Navarra                               |        8456 |     0.42 |      0.24 |      0.67 |         0.35 | False             | True     | A           |
| Spain                | Badajoz                               |        9818 |     0.42 |      0.23 |      0.63 |         0.34 | False             | True     | A           |
| Spain                | Alicante                              |       24868 |     0.41 |      0.29 |      0.54 |         0.34 | False             | True     | A           |
| Spain                | Castellón                             |       12408 |     0.41 |      0.24 |      0.59 |         0.33 | False             | True     | A           |
| Spain                | Barcelona                             |       57797 |     0.38 |      0.29 |      0.47 |         0.31 | False             | True     | A           |
| Spain                | Cádiz                                 |       27660 |     0.38 |      0.27 |      0.5  |         0.31 | False             | True     | A           |
| Spain                | Murcia                                |       23632 |     0.37 |      0.26 |      0.49 |         0.31 | False             | True     | A           |
| Spain                | Madrid                                |      102378 |     0.37 |      0.31 |      0.43 |         0.3  | False             | True     | A           |
| Spain                | Asturias                              |       29749 |     0.37 |      0.26 |      0.48 |         0.3  | False             | True     | A           |
| Spain                | Burgos                                |        6013 |     0.36 |      0.13 |      0.64 |         0.3  | False             | True     | A           |
| Spain                | Granada                               |       24769 |     0.33 |      0.22 |      0.45 |         0.27 | False             | True     | A           |
| Spain                | La Coruña                             |       14056 |     0.33 |      0.2  |      0.48 |         0.27 | False             | True     | A           |
| Spain                | Valladolid                            |       13196 |     0.32 |      0.18 |      0.47 |         0.26 | False             | True     | A           |
| Spain                | Tarragona                             |       13350 |     0.3  |      0.14 |      0.47 |         0.25 | False             | True     | A           |
| Spain                | Sevilla                               |       50687 |     0.3  |      0.23 |      0.38 |         0.24 | False             | True     | A           |
| Spain                | Las Palmas                            |        3382 |     0.26 |      0    |      0.61 |         0.22 | False             | True     | B           |
| Spain                | Huelva                                |       15382 |     0.26 |      0.14 |      0.38 |         0.21 | False             | True     | A           |
| Spain                | Albacete                              |        7292 |     0.25 |      0.07 |      0.46 |         0.21 | False             | True     | A           |
| Spain                | Valencia                              |       39556 |     0.25 |      0.17 |      0.33 |         0.2  | False             | True     | A           |
| Spain                | Gipuzkoa                              |       10668 |     0.24 |      0.11 |      0.43 |         0.2  | False             | True     | A           |
| Spain                | Zaragoza                              |       16539 |     0.24 |      0.12 |      0.36 |         0.2  | False             | True     | A           |
| Spain                | Lugo                                  |        3583 |     0.23 |      0    |      0.56 |         0.19 | False             | True     | B           |
| Spain                | Orense                                |        4987 |     0.2  |      0.05 |      0.41 |         0.16 | False             | True     | B           |
| USA                  | Pennsylvania                          |        3053 |     3.99 |      2.43 |      5.65 |         3.28 | False             | True     | C           |
| USA                  | Louisiana                             |        1311 |     3.26 |      1.05 |      5.69 |         2.68 | False             | False    |             |
| USA                  | Georgia                               |        2900 |     2.87 |      1.55 |      4.25 |         2.36 | False             | True     | C           |
| USA                  | Alabama                               |         196 |     2.82 |      0    |      9.35 |         2.32 | False             | False    |             |
| USA                  | Florida                               |       43991 |     2.26 |      1.96 |      2.59 |         1.86 | False             | True     | A           |
| USA                  | New Mexico                            |         750 |     2.01 |      0    |      4.28 |         1.66 | False             | False    |             |
| USA                  | New York                              |       22634 |     1.75 |      1.43 |      2.13 |         1.44 | False             | True     | A           |
| USA                  | District of Columbia                  |        7533 |     1.27 |      0.79 |      1.81 |         1.05 | False             | True     | B           |
| USA                  | Illinois                              |        3557 |     0.97 |      0.37 |      1.72 |         0.8  | False             | True     | C           |
| USA                  | Texas                                 |       39560 |     0.97 |      0.77 |      1.18 |         0.8  | False             | True     | A           |
| USA                  | California                            |       39319 |     0.94 |      0.73 |      1.17 |         0.77 | False             | True     | A           |
| USA                  | Arizona                               |        5685 |     0.83 |      0.38 |      1.33 |         0.68 | False             | True     | B           |
| Uruguay              | Paysandú                              |        5924 |     1.04 |      0.67 |      1.41 |         0.72 | False             | True     | A           |
| Uruguay              | Tacuarembó                            |         693 |     0.94 |      0    |      2.11 |         0.66 | False             | False    |             |
| Uruguay              | Rivera                                |        1044 |     0.79 |      0.19 |      1.68 |         0.55 | False             | True     | C           |
| Uruguay              | Maldonado                             |        6966 |     0.72 |      0.41 |      1.07 |         0.5  | False             | True     | A           |
| Uruguay              | Montevideo                            |       22685 |     0.64 |      0.5  |      0.8  |         0.45 | False             | True     | A           |
| Uruguay              | Cerro Largo                           |         704 |     0.61 |      0    |      1.54 |         0.42 | False             | False    |             |
| Uruguay              | Salto                                 |        5312 |     0.51 |      0.27 |      0.81 |         0.35 | False             | True     | A           |
| Venezuela            | Lara                                  |       28831 |     8.48 |      7.85 |      9.06 |         9.26 | False             | True     | A           |
| Venezuela            | Mérida                                |        5794 |     6.77 |      5.62 |      7.94 |         7.39 | False             | True     | B           |
| Venezuela            | Carabobo                              |       37682 |     6.66 |      6.2  |      7.17 |         7.28 | False             | True     | A           |
| Venezuela            | Táchira                               |       23892 |     6.26 |      5.74 |      6.76 |         6.84 | False             | True     | A           |
| Venezuela            | Falcón                                |       11895 |     6.22 |      5.48 |      7    |         6.8  | False             | True     | A           |
| Venezuela            | Aragua                                |       49752 |     6.21 |      5.85 |      6.61 |         6.79 | False             | True     | A           |
| Venezuela            | Portuguesa                            |        8078 |     6.21 |      5.28 |      7.17 |         6.79 | False             | True     | A           |
| Venezuela            | Barinas                               |       14877 |     5.56 |      4.96 |      6.21 |         6.07 | False             | False    | A           |
| Venezuela            | Bolívar                               |       17776 |     5.18 |      4.65 |      5.7  |         5.66 | False             | True     | A           |
| Venezuela            | Distrito Capital                      |       62801 |     5    |      4.71 |      5.32 |         5.47 | False             | True     | A           |
| Venezuela            | Anzoátegui                            |       16605 |     4.97 |      4.36 |      5.5  |         5.43 | False             | True     | A           |
| Venezuela            | Monagas                               |        7255 |     4.68 |      3.89 |      5.57 |         5.11 | False             | True     | A           |
| Venezuela            | Zulia                                 |       48807 |     4.63 |      4.32 |      4.95 |         5.05 | False             | True     | A           |
| Venezuela            | Sucre                                 |        3792 |     4.39 |      3.3  |      5.6  |         4.8  | False             | True     | B           |

## Departamentos de Colombia (tweet_col_new, 234 ciudades)

| country   | adm1                     |   hablantes |   tasa_A |   boot_lo |   boot_hi |   tasa_A_cal | pocos_hablantes   | fiable   | evidencia   |
|:----------|:-------------------------|------------:|---------:|----------:|----------:|-------------:|:------------------|:---------|:------------|
| Colombia  | Chocó                    |        2193 |    19.17 |     16.29 |     22.25 |          nan | False             | True     | C           |
| Colombia  | Cesar                    |       16931 |    13.82 |     12.93 |     14.66 |          nan | False             | True     | A           |
| Colombia  | Atlántico                |       37258 |    13.29 |     12.67 |     13.87 |          nan | False             | True     | A           |
| Colombia  | La Guajira               |        7194 |    13.25 |     11.74 |     14.55 |          nan | False             | True     | A           |
| Colombia  | Guaviare                 |         493 |    11.91 |      7.03 |     17.94 |          nan | False             | False    |             |
| Colombia  | Risaralda                |       14892 |    11.7  |     10.88 |     12.62 |          nan | False             | True     | A           |
| Colombia  | Córdoba                  |       13181 |    10.01 |      9.23 |     10.84 |          nan | False             | True     | A           |
| Colombia  | Magdalena                |       17509 |     9.85 |      9.07 |     10.64 |          nan | False             | True     | A           |
| Colombia  | Sucre                    |        8307 |     9.83 |      8.76 |     10.9  |          nan | False             | False    | A           |
| Colombia  | Quindío                  |        9688 |     9.79 |      8.7  |     10.91 |          nan | False             | True     | A           |
| Colombia  | Vaupés                   |          54 |     9.71 |      0    |     27.98 |          nan | True              | False    |             |
| Colombia  | Caldas                   |       11356 |     9.46 |      8.5  |     10.39 |          nan | False             | True     | A           |
| Colombia  | Putumayo                 |         490 |     9.31 |      3.78 |     14.81 |          nan | False             | False    |             |
| Colombia  | Amazonas                 |         276 |     8.47 |      1.81 |     15.9  |          nan | False             | False    |             |
| Colombia  | Tolima                   |       28404 |     8.47 |      7.94 |      9.02 |          nan | False             | False    | A           |
| Colombia  | Arauca                   |        1745 |     8.33 |      5.97 |     10.72 |          nan | False             | True     | C           |
| Colombia  | Antioquia                |       68970 |     8.19 |      7.78 |      8.56 |          nan | False             | True     | A           |
| Colombia  | Bolívar                  |       25282 |     8.05 |      7.45 |      8.64 |          nan | False             | True     | A           |
| Colombia  | Santander                |       29856 |     6.95 |      6.44 |      7.45 |          nan | False             | True     | A           |
| Colombia  | Valle del Cauca          |       51143 |     6.65 |      6.26 |      7.04 |          nan | False             | True     | A           |
| Colombia  | Norte de Santander       |       28932 |     6.63 |      6.12 |      7.14 |          nan | False             | True     | A           |
| Colombia  | San Andrés y Providencia |        2580 |     6.35 |      4.23 |      8.58 |          nan | False             | True     | C           |
| Colombia  | Cundinamarca             |       21422 |     6.28 |      5.67 |      6.94 |          nan | False             | True     | A           |
| Colombia  | Vichada                  |          95 |     5.85 |      0    |     18.76 |          nan | True              | False    |             |
| Colombia  | Cauca                    |        5888 |     5.65 |      4.63 |      6.81 |          nan | False             | True     | A           |
| Colombia  | Casanare                 |        3459 |     5.48 |      4.05 |      7.02 |          nan | False             | True     | B           |
| Colombia  | Meta                     |       12847 |     5.12 |      4.39 |      5.85 |          nan | False             | True     | A           |
| Colombia  | Bogotá D.C.              |       84128 |     5.02 |      4.77 |      5.31 |          nan | False             | True     | A           |
| Colombia  | Huila                    |       10023 |     4.99 |      4.29 |      5.73 |          nan | False             | True     | A           |
| Colombia  | Boyacá                   |       15022 |     4.97 |      4.3  |      5.71 |          nan | False             | True     | A           |
| Colombia  | Caquetá                  |        1864 |     4.88 |      3.3  |      6.62 |          nan | False             | True     | C           |
| Colombia  | Guainía                  |          96 |     4.37 |      0    |     16.6  |          nan | True              | False    |             |
| Colombia  | Nariño                   |        6138 |     3.67 |      2.76 |      4.61 |          nan | False             | True     | B           |

## Exclusiones por limpieza

| fuente   | country              |   tweets_ser |   fuera_RT |   fuera_Retweeted |   fuera_fusion |   fuera_otro_tab |   fuera_Replying |   fuera_dup_sobrantes |   fuera_dup_lejos_conservados |
|:---------|:---------------------|-------------:|-----------:|------------------:|---------------:|-----------------:|-----------------:|----------------------:|------------------------------:|
| col      | Colombia             |      5982446 |       8748 |              4542 |              0 |            16315 |           565818 |               1196121 |                        303933 |
| hisp     | Argentina            |      4235570 |       3487 |              3721 |          18662 |                0 |           309295 |                201691 |                          4603 |
| hisp     | Bolivia              |        44891 |        131 |                92 |            477 |                0 |             6645 |                  3077 |                             0 |
| hisp     | Chile                |      1993553 |       6171 |              4442 |          17952 |                0 |           334988 |                161003 |                         65273 |
| hisp     | Colombia             |      4221067 |       7225 |              3686 |          27059 |                0 |           386751 |                323207 |                         70345 |
| hisp     | Costa Rica           |       631564 |       5253 |               717 |           2494 |                0 |           100377 |                239128 |                        209096 |
| hisp     | Cuba                 |         1042 |          1 |                 1 |             43 |                0 |               44 |                     4 |                             0 |
| hisp     | Ecuador              |       922347 |       7529 |              1571 |           9075 |                0 |           105193 |                 34668 |                          1135 |
| hisp     | El Salvador          |       368556 |       1042 |               204 |           2845 |                0 |            42588 |                 10080 |                            48 |
| hisp     | Guatemala            |       611380 |        955 |               408 |           4430 |                0 |            66290 |                 76409 |                         33494 |
| hisp     | Honduras             |       355961 |       1682 |               235 |           2992 |                0 |            49627 |                 67517 |                         42758 |
| hisp     | Mexico               |      7523663 |      45249 |              8520 |          48523 |                0 |          1006831 |                867180 |                         46006 |
| hisp     | Nicaragua            |       218445 |        704 |               174 |            908 |                0 |            24258 |                 22940 |                            12 |
| hisp     | Panama               |       565187 |       2911 |               463 |           4799 |                0 |            81955 |                 17251 |                           144 |
| hisp     | Paraguay             |       597833 |        464 |               395 |           5493 |                0 |            47665 |                  1118 |                           174 |
| hisp     | Peru                 |       582660 |       1927 |              2643 |           3666 |                0 |            68923 |                  1114 |                            96 |
| hisp     | Puerto Rico          |       669977 |       2114 |               608 |           1706 |                0 |            86703 |                 43603 |                             0 |
| hisp     | Republica Dominicana |      1593549 |      20990 |              3912 |          21386 |                0 |           151424 |                492514 |                        414123 |
| hisp     | Spain                |      8125091 |      13996 |             14997 |          57379 |                0 |          1467319 |                280440 |                          9486 |
| hisp     | Uruguay              |       615123 |        263 |               311 |           1612 |                0 |            47480 |                   395 |                           194 |
| hisp     | USA                  |       906297 |       4104 |               888 |           6365 |                0 |           175864 |                 51512 |                           145 |
| hisp     | Venezuela            |      3762677 |      52579 |              8113 |          41285 |                0 |           591775 |                611004 |                        173496 |
