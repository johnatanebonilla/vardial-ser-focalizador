# Tasas de SF (E7, con respuestas)

SF por cada 1.000 tuits con *ser*; esquema A (tope de 10 tweets por hablante), IC bootstrap de hablantes. `bruta_tweet`: modelo sobre todos los tweets sin RT/Replying (población del diseño). `tasa_diseno`: solo anotación, estimador estratificado. `tasa_A_cal` = tasa_A × factor_cal del país (sensibilidad).

## País

| fuente   | country              |   hablantes |   tweets_A |   tasa_A |   boot_lo |   boot_hi |   hablantes_con_SF_% |   bruta_tweet |
|:---------|:---------------------|------------:|-----------:|---------:|----------:|----------:|---------------------:|--------------:|
| hisp     | Colombia             |      412828 |    1616982 |     8.43 |      8.28 |      8.58 |                 3.08 |          9.42 |
| hisp     | Venezuela            |      366582 |    1396556 |     6.18 |      6.05 |      6.32 |                 2.25 |          5.76 |
| hisp     | Panama               |       52280 |     207217 |     5.04 |      4.75 |      5.35 |                 1.91 |          5.51 |
| hisp     | Republica Dominicana |      107283 |     428295 |     1.75 |      1.62 |      1.89 |                 0.69 |          1.55 |
| hisp     | USA                  |      189226 |     473901 |     1.61 |      1.5  |      1.74 |                 0.39 |          1.58 |
| hisp     | Ecuador              |       94286 |     363775 |     1.6  |      1.47 |      1.74 |                 0.6  |          1.45 |
| hisp     | Puerto Rico          |       41257 |     180735 |     1.22 |      1.05 |      1.39 |                 0.53 |          1.1  |
| hisp     | Cuba                 |         665 |        933 |     1.07 |      0    |      3.48 |                 0.15 |          1.01 |
| hisp     | Honduras             |       32123 |     126374 |     0.86 |      0.7  |      1.02 |                 0.34 |          0.71 |
| hisp     | Uruguay              |       45084 |     202212 |     0.78 |      0.66 |      0.9  |                 0.35 |          0.8  |
| hisp     | El Salvador          |       35468 |     154335 |     0.77 |      0.63 |      0.91 |                 0.34 |          0.64 |
| hisp     | Nicaragua            |       11592 |      53391 |     0.75 |      0.52 |      0.97 |                 0.35 |          0.59 |
| hisp     | Guatemala            |       64546 |     251167 |     0.74 |      0.64 |      0.85 |                 0.29 |          0.68 |
| hisp     | Argentina            |      414914 |    1699524 |     0.74 |      0.7  |      0.78 |                 0.3  |          0.77 |
| hisp     | Costa Rica           |       33344 |     131208 |     0.71 |      0.57 |      0.85 |                 0.28 |          0.75 |
| hisp     | Chile                |      211642 |     740012 |     0.63 |      0.57 |      0.69 |                 0.22 |          0.56 |
| hisp     | Mexico               |      820891 |    2857055 |     0.61 |      0.58 |      0.64 |                 0.21 |          0.52 |
| hisp     | Peru                 |       75829 |     255910 |     0.56 |      0.47 |      0.66 |                 0.19 |          0.46 |
| hisp     | Bolivia              |        8170 |      23654 |     0.55 |      0.29 |      0.89 |                 0.16 |          0.64 |
| hisp     | Paraguay             |       53992 |     235642 |     0.54 |      0.45 |      0.63 |                 0.23 |          0.63 |
| hisp     | Spain                |      723743 |    2824240 |     0.44 |      0.42 |      0.47 |                 0.17 |          0.38 |
| col      | Colombia             |      567347 |    2085346 |     8.4  |      8.27 |      8.52 |                 2.88 |          9.33 |

## Provincia / estado / departamento (tweet_hisp)

| country              | adm1                                  |   hablantes |   tasa_A |   boot_lo |   boot_hi | pocos_hablantes   | fiable   | evidencia   |
|:---------------------|:--------------------------------------|------------:|---------:|----------:|----------:|:------------------|:---------|:------------|
| Argentina            | La Pampa                              |        4336 |     1.27 |      0.8  |      1.76 | False             | True     | A           |
| Argentina            | Buenos Aires                          |       64804 |     1.02 |      0.91 |      1.14 | False             | True     | A           |
| Argentina            | Neuquén                               |       11174 |     0.85 |      0.61 |      1.09 | False             | True     | A           |
| Argentina            | Santa Fe                              |       47571 |     0.85 |      0.73 |      0.97 | False             | True     | A           |
| Argentina            | Entre Ríos                            |       14258 |     0.8  |      0.56 |      1.03 | False             | True     | A           |
| Argentina            | Santiago del Estero                   |        4247 |     0.77 |      0.43 |      1.16 | False             | True     | A           |
| Argentina            | Córdoba                               |       45066 |     0.68 |      0.56 |      0.8  | False             | True     | A           |
| Argentina            | San Juan                              |        5747 |     0.68 |      0.38 |      1.03 | False             | True     | A           |
| Argentina            | Salta                                 |        8557 |     0.68 |      0.43 |      0.98 | False             | True     | A           |
| Argentina            | Chubut                                |        4220 |     0.67 |      0.38 |      1.02 | False             | True     | A           |
| Argentina            | Ciudad de Buenos Aires                |      132197 |     0.67 |      0.6  |      0.75 | False             | True     | A           |
| Argentina            | Catamarca                             |        3898 |     0.66 |      0.35 |      1.05 | False             | True     | B           |
| Argentina            | La Rioja                              |        2374 |     0.66 |      0.22 |      1.22 | False             | True     | C           |
| Argentina            | Misiones                              |       12137 |     0.58 |      0.38 |      0.79 | False             | True     | A           |
| Argentina            | Jujuy                                 |        3299 |     0.56 |      0.23 |      1.01 | False             | True     | B           |
| Argentina            | Formosa                               |        3884 |     0.56 |      0.26 |      0.89 | False             | True     | B           |
| Argentina            | Corrientes                            |       14243 |     0.54 |      0.37 |      0.73 | False             | True     | A           |
| Argentina            | Mendoza                               |       17795 |     0.53 |      0.38 |      0.69 | False             | True     | A           |
| Argentina            | Tucumán                               |       14958 |     0.38 |      0.24 |      0.53 | False             | True     | A           |
| Argentina            | San Luis                              |         149 |     0    |      0    |      0    | False             | False    |             |
| Bolivia              | Chuquisaca                            |         342 |     1.35 |      0    |      4.48 | False             | False    |             |
| Bolivia              | Santa Cruz                            |        3343 |     0.69 |      0.2  |      1.21 | False             | True     | B           |
| Bolivia              | La Paz                                |        2540 |     0.5  |      0.12 |      1.02 | False             | True     | C           |
| Bolivia              | Cochabamba                            |        1209 |     0.31 |      0    |      0.97 | False             | False    |             |
| Bolivia              | Oruro                                 |         218 |     0    |      0    |      0    | False             | False    |             |
| Bolivia              | Potosí                                |         160 |     0    |      0    |      0    | False             | False    |             |
| Bolivia              | Tarija                                |         358 |     0    |      0    |      0    | False             | False    |             |
| Chile                | Atacama                               |        2821 |     1.04 |      0.43 |      1.75 | False             | True     | C           |
| Chile                | Tarapacá                              |        5788 |     0.98 |      0.55 |      1.46 | False             | True     | A           |
| Chile                | Los Lagos                             |       12011 |     0.89 |      0.63 |      1.21 | False             | False    | A           |
| Chile                | Libertador General Bernardo O'Higgins |        8028 |     0.89 |      0.55 |      1.24 | False             | True     | A           |
| Chile                | Arica y Parinacota                    |        3287 |     0.88 |      0.35 |      1.46 | False             | True     | B           |
| Chile                | Los Ríos                              |        3905 |     0.83 |      0.34 |      1.44 | False             | True     | B           |
| Chile                | Coquimbo                              |        4441 |     0.8  |      0.33 |      1.32 | False             | True     | B           |
| Chile                | La Araucanía                          |        6373 |     0.74 |      0.42 |      1.1  | False             | True     | A           |
| Chile                | Magallanes y Antártica Chilena        |        3280 |     0.73 |      0.35 |      1.18 | False             | True     | B           |
| Chile                | Valparaíso                            |       47370 |     0.69 |      0.56 |      0.83 | False             | True     | A           |
| Chile                | Antofagasta                           |       10142 |     0.67 |      0.41 |      0.94 | False             | True     | A           |
| Chile                | Ñuble                                 |        5091 |     0.61 |      0.28 |      1.01 | False             | True     | B           |
| Chile                | Bío-Bío                               |       17777 |     0.52 |      0.36 |      0.69 | False             | True     | A           |
| Chile                | Maule                                 |       13016 |     0.49 |      0.28 |      0.69 | False             | True     | A           |
| Chile                | Región Metropolitana de Santiago      |       68312 |     0.47 |      0.39 |      0.56 | False             | True     | A           |
| Colombia             | Chocó                                 |        2008 |    21.29 |     18.19 |     24.79 | False             | True     | C           |
| Colombia             | Cesar                                 |       12869 |    16.09 |     14.94 |     17.16 | False             | True     | A           |
| Colombia             | La Guajira                            |        4758 |    13.58 |     11.96 |     15.27 | False             | True     | B           |
| Colombia             | Atlántico                             |       32740 |    13.03 |     12.43 |     13.64 | False             | True     | A           |
| Colombia             | Risaralda                             |       14890 |    11.79 |     10.94 |     12.69 | False             | True     | A           |
| Colombia             | Córdoba                               |        8924 |    11.02 |      9.94 |     12.06 | False             | True     | A           |
| Colombia             | Magdalena                             |       13679 |    10.62 |      9.7  |     11.6  | False             | True     | A           |
| Colombia             | Sucre                                 |        8292 |    10.6  |      9.5  |     11.75 | False             | False    | A           |
| Colombia             | Arauca                                |        1298 |    10.32 |      7.28 |     13.63 | False             | False    |             |
| Colombia             | Quindío                               |       10009 |    10.15 |      9.15 |     11.15 | False             | True     | A           |
| Colombia             | Caldas                                |       10502 |     9.55 |      8.66 |     10.49 | False             | True     | A           |
| Colombia             | Tolima                                |       21977 |     9.09 |      8.5  |      9.74 | False             | True     | A           |
| Colombia             | Antioquia                             |       34873 |     8.44 |      7.93 |      8.97 | False             | True     | A           |
| Colombia             | Bolívar                               |       23769 |     8.11 |      7.49 |      8.71 | False             | True     | A           |
| Colombia             | Santander                             |       26652 |     7.25 |      6.7  |      7.76 | False             | True     | A           |
| Colombia             | Norte de Santander                    |       24285 |     6.74 |      6.19 |      7.3  | False             | True     | A           |
| Colombia             | Valle del Cauca                       |       36693 |     6.63 |      6.23 |      7.08 | False             | True     | A           |
| Colombia             | Cauca                                 |        4221 |     6.37 |      5.16 |      7.65 | False             | True     | B           |
| Colombia             | San Andrés y Providencia              |        2642 |     5.82 |      4.01 |      7.84 | False             | True     | C           |
| Colombia             | Casanare                              |        2825 |     5.8  |      4.33 |      7.39 | False             | True     | C           |
| Colombia             | Meta                                  |       11505 |     5.5  |      4.77 |      6.29 | False             | True     | A           |
| Colombia             | Huila                                 |        6052 |     5.34 |      4.41 |      6.27 | False             | True     | A           |
| Colombia             | Bogota                                |       85997 |     5.22 |      4.96 |      5.48 | False             | True     | A           |
| Colombia             | Boyacá                                |        6052 |     4.84 |      3.77 |      5.95 | False             | True     | B           |
| Colombia             | Caquetá                               |        1720 |     4.34 |      2.81 |      6.07 | False             | True     | C           |
| Colombia             | Nariño                                |        3596 |     3.79 |      2.68 |      4.96 | False             | True     | B           |
| Costa Rica           | Puntarenas                            |        2863 |     0.92 |      0.35 |      1.58 | False             | True     | C           |
| Costa Rica           | Limón                                 |        8829 |     0.88 |      0.59 |      1.2  | False             | True     | A           |
| Costa Rica           | San José                              |       19462 |     0.64 |      0.48 |      0.82 | False             | False    | A           |
| Costa Rica           | Guanacaste                            |        2190 |     0.5  |      0    |      1.13 | False             | True     | C           |
| Cuba                 | Ciudad de la Habana                   |         665 |     1.07 |      0    |      4.03 | False             | False    |             |
| Ecuador              | Esmeraldas                            |        2060 |     2.21 |      1.14 |      3.45 | False             | True     | C           |
| Ecuador              | Chimborazo                            |        5412 |     2.05 |      1.4  |      2.75 | False             | True     | B           |
| Ecuador              | Manabi                                |        7475 |     2.01 |      1.51 |      2.56 | False             | True     | A           |
| Ecuador              | Guayas                                |       37346 |     1.83 |      1.62 |      2.06 | False             | True     | A           |
| Ecuador              | Santo Domingo de los Tsáchilas        |        2516 |     1.64 |      0.81 |      2.66 | False             | True     | C           |
| Ecuador              | Tungurahua                            |        4660 |     1.52 |      0.92 |      2.19 | False             | True     | B           |
| Ecuador              | El Oro                                |        5843 |     1.32 |      0.92 |      1.79 | False             | True     | A           |
| Ecuador              | Pichincha                             |       19893 |     1.24 |      0.98 |      1.5  | False             | True     | A           |
| Ecuador              | Azuay                                 |        6396 |     0.84 |      0.48 |      1.23 | False             | True     | A           |
| Ecuador              | Loja                                  |        2685 |     0.83 |      0.35 |      1.43 | False             | True     | B           |
| El Salvador          | San Salvador                          |       25189 |     0.8  |      0.65 |      0.97 | False             | True     | A           |
| El Salvador          | Santa Ana                             |        5915 |     0.71 |      0.4  |      1.09 | False             | True     | A           |
| El Salvador          | San Miguel                            |        4364 |     0.66 |      0.33 |      1.05 | False             | True     | B           |
| Guatemala            | Jutiapa                               |        3535 |     1.29 |      0.72 |      1.93 | False             | True     | B           |
| Guatemala            | Suchitepéquez                         |        6564 |     0.78 |      0.42 |      1.2  | False             | True     | A           |
| Guatemala            | Guatemala                             |       33425 |     0.77 |      0.63 |      0.92 | False             | True     | A           |
| Guatemala            | Alta Verapaz                          |        1242 |     0.69 |      0    |      1.52 | False             | False    |             |
| Guatemala            | Escuintla                             |        9182 |     0.62 |      0.37 |      0.89 | False             | False    | A           |
| Guatemala            | Quezaltenango                         |       10598 |     0.61 |      0.38 |      0.87 | False             | True     | A           |
| Honduras             | Comayagua                             |        1585 |     1.15 |      0.36 |      2.2  | False             | True     | C           |
| Honduras             | Cortés                                |        8604 |     1.1  |      0.76 |      1.47 | False             | True     | A           |
| Honduras             | Choluteca                             |        2323 |     0.83 |      0.31 |      1.4  | False             | True     | C           |
| Honduras             | Atlántida                             |        1902 |     0.82 |      0.16 |      1.61 | False             | True     | C           |
| Honduras             | Francisco Morazán                     |       12363 |     0.8  |      0.58 |      1.03 | False             | False    | A           |
| Honduras             | El Paraíso                            |        4340 |     0.72 |      0.3  |      1.21 | False             | True     | B           |
| Honduras             | Olancho                               |        1006 |     0    |      0    |      0    | False             | False    |             |
| Mexico               | Tabasco                               |       18917 |     0.83 |      0.64 |      1.02 | False             | True     | A           |
| Mexico               | Baja California                       |       18781 |     0.75 |      0.53 |      0.96 | False             | True     | A           |
| Mexico               | Yucatán                               |       22984 |     0.74 |      0.58 |      0.91 | False             | True     | A           |
| Mexico               | Quintana Roo                          |       40383 |     0.73 |      0.59 |      0.89 | False             | True     | A           |
| Mexico               | Guerrero                              |       18703 |     0.7  |      0.49 |      0.94 | False             | True     | A           |
| Mexico               | Aguascalientes                        |        7918 |     0.69 |      0.39 |      1.02 | False             | True     | A           |
| Mexico               | Baja California Sur                   |        2916 |     0.67 |      0.19 |      1.19 | False             | True     | B           |
| Mexico               | Veracruz                              |       52071 |     0.65 |      0.53 |      0.77 | False             | True     | A           |
| Mexico               | Coahuila                              |       23707 |     0.64 |      0.46 |      0.83 | False             | True     | A           |
| Mexico               | Distrito Federal                      |      126660 |     0.64 |      0.57 |      0.73 | False             | True     | A           |
| Mexico               | Jalisco                               |       46738 |     0.63 |      0.51 |      0.77 | False             | True     | A           |
| Mexico               | Tamaulipas                            |       33265 |     0.63 |      0.49 |      0.77 | False             | True     | A           |
| Mexico               | Sinaloa                               |       19744 |     0.62 |      0.44 |      0.8  | False             | True     | A           |
| Mexico               | México                                |       70541 |     0.61 |      0.5  |      0.72 | False             | True     | A           |
| Mexico               | Morelos                               |       18331 |     0.61 |      0.4  |      0.86 | False             | True     | A           |
| Mexico               | Hidalgo                               |       19620 |     0.6  |      0.43 |      0.79 | False             | True     | A           |
| Mexico               | Chiapas                               |       28525 |     0.6  |      0.46 |      0.75 | False             | True     | A           |
| Mexico               | Guanajuato                            |       29804 |     0.6  |      0.46 |      0.75 | False             | True     | A           |
| Mexico               | Oaxaca                                |       10828 |     0.58 |      0.37 |      0.84 | False             | True     | A           |
| Mexico               | Nuevo León                            |       47951 |     0.55 |      0.45 |      0.65 | False             | True     | A           |
| Mexico               | Chihuahua                             |       15978 |     0.55 |      0.36 |      0.74 | False             | True     | A           |
| Mexico               | Campeche                              |       12262 |     0.54 |      0.34 |      0.74 | False             | True     | A           |
| Mexico               | Zacatecas                             |        5520 |     0.53 |      0.21 |      0.89 | False             | True     | B           |
| Mexico               | Colima                                |        3221 |     0.5  |      0.16 |      0.92 | False             | True     | B           |
| Mexico               | Puebla                                |       34466 |     0.49 |      0.38 |      0.61 | False             | True     | A           |
| Mexico               | Sonora                                |       27038 |     0.48 |      0.35 |      0.61 | False             | True     | A           |
| Mexico               | Durango                               |        4891 |     0.47 |      0.21 |      0.82 | False             | True     | B           |
| Mexico               | San Luis Potosí                       |       11588 |     0.42 |      0.26 |      0.62 | False             | True     | A           |
| Mexico               | Nayarit                               |        3062 |     0.41 |      0.1  |      0.9  | False             | True     | C           |
| Mexico               | Querétaro                             |       31131 |     0.41 |      0.29 |      0.54 | False             | True     | A           |
| Mexico               | Michoacán                             |       13347 |     0.29 |      0.16 |      0.47 | False             | True     | A           |
| Nicaragua            | Estelí                                |         614 |     1.03 |      0    |      2.68 | False             | False    |             |
| Nicaragua            | Matagalpa                             |        1424 |     0.87 |      0.17 |      1.65 | False             | True     | C           |
| Nicaragua            | Managua                               |        8032 |     0.76 |      0.51 |      1.02 | False             | True     | A           |
| Nicaragua            | Chinandega                            |        1522 |     0.49 |      0    |      1.12 | False             | True     | C           |
| Panama               | Chiriquí                              |        4696 |     6.11 |      5.04 |      7.23 | False             | True     | B           |
| Panama               | Veraguas                              |        5627 |     5.57 |      4.68 |      6.53 | False             | True     | A           |
| Panama               | Panama                                |       32476 |     4.93 |      4.55 |      5.31 | False             | True     | A           |
| Panama               | Coclé                                 |        5344 |     4.89 |      3.71 |      6.09 | False             | True     | B           |
| Panama               | Colón                                 |        4137 |     4.14 |      3.07 |      5.27 | False             | True     | B           |
| Paraguay             | Amambay                               |        1244 |     0.98 |      0.32 |      1.81 | False             | True     | C           |
| Paraguay             | Concepción                            |         846 |     0.87 |      0    |      1.88 | False             | False    |             |
| Paraguay             | Guairá                                |        1968 |     0.61 |      0.12 |      1.16 | False             | True     | C           |
| Paraguay             | Alto Paraná                           |        8266 |     0.59 |      0.34 |      0.9  | False             | True     | A           |
| Paraguay             | Asunción                              |       38978 |     0.53 |      0.42 |      0.64 | False             | True     | A           |
| Paraguay             | Caaguazú                              |        2690 |     0.17 |      0    |      0.43 | False             | True     | B           |
| Peru                 | Ucayali                               |         690 |     2.21 |      0    |      4.48 | False             | False    |             |
| Peru                 | Puno                                  |         307 |     1.77 |      0    |      5.61 | False             | False    |             |
| Peru                 | Tacna                                 |        1288 |     0.91 |      0    |      2.12 | False             | False    |             |
| Peru                 | Piura                                 |        2714 |     0.89 |      0.26 |      1.6  | False             | True     | C           |
| Peru                 | Ica                                   |        1941 |     0.77 |      0.19 |      1.64 | False             | True     | C           |
| Peru                 | Áncash                                |        1609 |     0.66 |      0    |      1.55 | False             | False    |             |
| Peru                 | Lambayeque                            |        3377 |     0.62 |      0.18 |      1.08 | False             | True     | B           |
| Peru                 | Cusco                                 |        3127 |     0.6  |      0.15 |      1.32 | False             | True     | C           |
| Peru                 | Lima Province                         |       47187 |     0.57 |      0.45 |      0.69 | False             | True     | A           |
| Peru                 | Loreto                                |        1238 |     0.52 |      0    |      1.32 | False             | False    |             |
| Peru                 | Arequipa                              |        4058 |     0.5  |      0.17 |      0.92 | False             | True     | B           |
| Peru                 | La Libertad                           |        6413 |     0.28 |      0.12 |      0.53 | False             | True     | A           |
| Peru                 | Cajamarca                             |         936 |     0    |      0    |      0    | False             | False    |             |
| Peru                 | Junín                                 |         944 |     0    |      0    |      0    | False             | False    |             |
| Puerto Rico          | Puerto Rico                           |       41257 |     1.22 |      1.07 |      1.38 | False             | True     | A           |
| Republica Dominicana | Duarte                                |       11328 |     1.99 |      1.57 |      2.44 | False             | True     | A           |
| Republica Dominicana | Distrito Nacional                     |       47634 |     1.82 |      1.63 |      2    | False             | False    | A           |
| Republica Dominicana | Santiago                              |       15024 |     1.78 |      1.46 |      2.09 | False             | True     | A           |
| Republica Dominicana | San Pedro de Macorís                  |       23159 |     1.54 |      1.25 |      1.86 | False             | True     | A           |
| Republica Dominicana | La Altagracia                         |       10138 |     1.41 |      1.02 |      1.85 | False             | True     | A           |
| Spain                | Santa Cruz de Tenerife                |       11083 |     0.78 |      0.54 |      1.04 | False             | True     | A           |
| Spain                | Baleares                              |       13157 |     0.67 |      0.46 |      0.91 | False             | True     | A           |
| Spain                | Almería                               |       14673 |     0.66 |      0.49 |      0.86 | False             | True     | A           |
| Spain                | Bizkaia                               |       21299 |     0.66 |      0.5  |      0.84 | False             | True     | A           |
| Spain                | Badajoz                               |       10518 |     0.64 |      0.42 |      0.87 | False             | True     | A           |
| Spain                | Las Palmas                            |        3617 |     0.54 |      0.23 |      0.97 | False             | True     | B           |
| Spain                | Burgos                                |        6540 |     0.53 |      0.28 |      0.82 | False             | True     | A           |
| Spain                | Lérida                                |        4393 |     0.52 |      0.15 |      0.94 | False             | True     | B           |
| Spain                | Álava                                 |        6788 |     0.51 |      0.25 |      0.81 | False             | True     | A           |
| Spain                | Cádiz                                 |       29292 |     0.51 |      0.39 |      0.65 | False             | True     | A           |
| Spain                | Salamanca                             |       11900 |     0.51 |      0.34 |      0.72 | False             | True     | A           |
| Spain                | Málaga                                |       39026 |     0.5  |      0.39 |      0.62 | False             | True     | A           |
| Spain                | Cantabria                             |       14102 |     0.47 |      0.3  |      0.65 | False             | True     | A           |
| Spain                | Córdoba                               |       16803 |     0.46 |      0.3  |      0.62 | False             | True     | A           |
| Spain                | Alicante                              |       26363 |     0.46 |      0.33 |      0.58 | False             | True     | A           |
| Spain                | Huelva                                |       16341 |     0.45 |      0.3  |      0.63 | False             | True     | A           |
| Spain                | Barcelona                             |       62196 |     0.44 |      0.36 |      0.54 | False             | True     | A           |
| Spain                | Murcia                                |       25034 |     0.44 |      0.32 |      0.58 | False             | True     | A           |
| Spain                | Asturias                              |       31986 |     0.43 |      0.33 |      0.54 | False             | True     | A           |
| Spain                | Madrid                                |      109034 |     0.43 |      0.37 |      0.49 | False             | True     | A           |
| Spain                | Castellón                             |       13302 |     0.43 |      0.25 |      0.62 | False             | True     | A           |
| Spain                | Orense                                |        5346 |     0.41 |      0.18 |      0.7  | False             | True     | A           |
| Spain                | La Rioja                              |        6361 |     0.4  |      0.16 |      0.64 | False             | True     | A           |
| Spain                | Albacete                              |        7954 |     0.39 |      0.19 |      0.63 | False             | True     | A           |
| Spain                | Granada                               |       26354 |     0.39 |      0.27 |      0.51 | False             | True     | A           |
| Spain                | Zaragoza                              |       17776 |     0.36 |      0.23 |      0.5  | False             | True     | A           |
| Spain                | Valencia                              |       41989 |     0.36 |      0.27 |      0.45 | False             | True     | A           |
| Spain                | León                                  |        8304 |     0.35 |      0.18 |      0.56 | False             | True     | A           |
| Spain                | Tarragona                             |       14975 |     0.35 |      0.18 |      0.54 | False             | True     | A           |
| Spain                | Sevilla                               |       53398 |     0.33 |      0.25 |      0.4  | False             | True     | A           |
| Spain                | Navarra                               |        9287 |     0.32 |      0.16 |      0.51 | False             | True     | A           |
| Spain                | Valladolid                            |       14150 |     0.32 |      0.18 |      0.47 | False             | True     | A           |
| Spain                | La Coruña                             |       14985 |     0.31 |      0.19 |      0.45 | False             | True     | A           |
| Spain                | Gipuzkoa                              |       11519 |     0.29 |      0.12 |      0.46 | False             | True     | A           |
| Spain                | Lugo                                  |        3898 |     0.14 |      0    |      0.36 | False             | True     | B           |
| USA                  | Alabama                               |         214 |     5.22 |      0    |     15.63 | False             | False    |             |
| USA                  | Pennsylvania                          |        3426 |     3.71 |      2.35 |      5.2  | False             | True     | C           |
| USA                  | Georgia                               |        3299 |     3.03 |      1.72 |      4.4  | False             | True     | C           |
| USA                  | Louisiana                             |        1474 |     2.8  |      0.95 |      4.93 | False             | False    |             |
| USA                  | Florida                               |       48363 |     2.42 |      2.16 |      2.69 | False             | True     | A           |
| USA                  | New York                              |       24967 |     1.9  |      1.5  |      2.25 | False             | True     | A           |
| USA                  | New Mexico                            |         841 |     1.76 |      0    |      4.16 | False             | False    |             |
| USA                  | District of Columbia                  |        8420 |     1.14 |      0.71 |      1.61 | False             | True     | A           |
| USA                  | Texas                                 |       44103 |     1.05 |      0.87 |      1.25 | False             | True     | A           |
| USA                  | California                            |       43785 |     1.03 |      0.82 |      1.25 | False             | True     | A           |
| USA                  | Arizona                               |        6355 |     0.98 |      0.53 |      1.52 | False             | True     | B           |
| USA                  | Illinois                              |        3979 |     0.84 |      0.31 |      1.38 | False             | True     | C           |
| Uruguay              | Rivera                                |        1077 |     1.35 |      0.4  |      2.45 | False             | True     | C           |
| Uruguay              | Paysandú                              |        6081 |     1.01 |      0.66 |      1.38 | False             | True     | A           |
| Uruguay              | Tacuarembó                            |         716 |     0.9  |      0    |      1.98 | False             | False    |             |
| Uruguay              | Cerro Largo                           |         727 |     0.88 |      0    |      2.04 | False             | False    |             |
| Uruguay              | Montevideo                            |       23683 |     0.77 |      0.61 |      0.92 | False             | True     | A           |
| Uruguay              | Maldonado                             |        7322 |     0.67 |      0.4  |      1    | False             | True     | A           |
| Uruguay              | Salto                                 |        5478 |     0.53 |      0.26 |      0.82 | False             | True     | A           |
| Venezuela            | Lara                                  |       31509 |     9.06 |      8.48 |      9.63 | False             | True     | A           |
| Venezuela            | Mérida                                |        6478 |     7.66 |      6.51 |      8.89 | False             | True     | A           |
| Venezuela            | Carabobo                              |       42391 |     7.3  |      6.83 |      7.78 | False             | True     | A           |
| Venezuela            | Portuguesa                            |        8675 |     7.12 |      6.19 |      8.1  | False             | True     | A           |
| Venezuela            | Aragua                                |       54190 |     6.69 |      6.33 |      7.07 | False             | True     | A           |
| Venezuela            | Táchira                               |       25331 |     6.67 |      6.16 |      7.18 | False             | True     | A           |
| Venezuela            | Falcón                                |       12794 |     6.36 |      5.67 |      7.08 | False             | True     | A           |
| Venezuela            | Barinas                               |       16120 |     6.05 |      5.47 |      6.69 | False             | False    | A           |
| Venezuela            | Bolívar                               |       19118 |     5.44 |      4.97 |      5.94 | False             | True     | A           |
| Venezuela            | Distrito Capital                      |       67421 |     5.27 |      4.99 |      5.55 | False             | True     | A           |
| Venezuela            | Anzoátegui                            |       18154 |     5.19 |      4.65 |      5.74 | False             | True     | A           |
| Venezuela            | Zulia                                 |       52256 |     4.95 |      4.63 |      5.25 | False             | True     | A           |
| Venezuela            | Monagas                               |        7987 |     4.7  |      4    |      5.53 | False             | True     | A           |
| Venezuela            | Sucre                                 |        4158 |     4.43 |      3.38 |      5.55 | False             | True     | B           |

## Departamentos de Colombia (tweet_col_new, 234 ciudades)

| country   | adm1                     |   hablantes |   tasa_A |   boot_lo |   boot_hi | pocos_hablantes   | fiable   | evidencia   |
|:----------|:-------------------------|------------:|---------:|----------:|----------:|:------------------|:---------|:------------|
| Colombia  | Chocó                    |        2309 |    20.5  |     17.7  |     23.52 | False             | True     | C           |
| Colombia  | Cesar                    |       17925 |    15.44 |     14.51 |     16.37 | False             | True     | A           |
| Colombia  | Vichada                  |         107 |    15.23 |      0    |     33.98 | False             | False    |             |
| Colombia  | La Guajira               |        7702 |    13.7  |     12.3  |     15.17 | False             | True     | A           |
| Colombia  | Atlántico                |       38855 |    13.27 |     12.7  |     13.87 | False             | True     | A           |
| Colombia  | Risaralda                |       15468 |    12.19 |     11.3  |     13.05 | False             | True     | A           |
| Colombia  | Guaviare                 |         528 |    12.05 |      7.44 |     17.55 | False             | False    |             |
| Colombia  | Córdoba                  |       14055 |    11.04 |     10.15 |     11.89 | False             | True     | A           |
| Colombia  | Magdalena                |       18434 |    10.79 |     10.04 |     11.57 | False             | True     | A           |
| Colombia  | Sucre                    |        8785 |    10.58 |      9.47 |     11.73 | False             | False    | A           |
| Colombia  | Putumayo                 |         554 |    10.45 |      5.27 |     16.11 | False             | False    |             |
| Colombia  | Quindío                  |       10025 |     9.56 |      8.59 |     10.59 | False             | True     | A           |
| Colombia  | Caldas                   |       11853 |     9.29 |      8.41 |     10.18 | False             | True     | A           |
| Colombia  | Arauca                   |        1862 |     9.04 |      6.77 |     11.57 | False             | True     | C           |
| Colombia  | Bolívar                  |       26749 |     8.69 |      8.1  |      9.28 | False             | True     | A           |
| Colombia  | Tolima                   |       29689 |     8.63 |      8.06 |      9.19 | False             | False    | A           |
| Colombia  | Antioquia                |       73832 |     8.51 |      8.13 |      8.9  | False             | True     | A           |
| Colombia  | Vaupés                   |          59 |     8.2  |      0    |     24.8  | True              | False    |             |
| Colombia  | Amazonas                 |         306 |     7.27 |      1.64 |     14.54 | False             | False    |             |
| Colombia  | Norte de Santander       |       30651 |     7.21 |      6.73 |      7.68 | False             | True     | A           |
| Colombia  | Santander                |       31301 |     6.9  |      6.43 |      7.4  | False             | True     | A           |
| Colombia  | Valle del Cauca          |       54143 |     6.88 |      6.52 |      7.26 | False             | True     | A           |
| Colombia  | Cauca                    |        6322 |     6.67 |      5.61 |      7.84 | False             | True     | A           |
| Colombia  | Cundinamarca             |       22800 |     6.43 |      5.78 |      7.1  | False             | True     | A           |
| Colombia  | Casanare                 |        3745 |     6.42 |      4.98 |      7.92 | False             | True     | B           |
| Colombia  | San Andrés y Providencia |        2735 |     6.28 |      4.37 |      8.24 | False             | True     | C           |
| Colombia  | Caquetá                  |        2031 |     5.9  |      4.05 |      7.91 | False             | True     | C           |
| Colombia  | Meta                     |       13679 |     5.82 |      5.11 |      6.59 | False             | True     | A           |
| Colombia  | Bogotá D.C.              |       86859 |     5.13 |      4.88 |      5.4  | False             | True     | A           |
| Colombia  | Huila                    |       10608 |     5.09 |      4.36 |      5.84 | False             | True     | A           |
| Colombia  | Boyacá                   |       15996 |     4.78 |      4.18 |      5.37 | False             | True     | A           |
| Colombia  | Nariño                   |        6638 |     4.64 |      3.7  |      5.6  | False             | True     | A           |
| Colombia  | Guainía                  |         110 |     3.8  |      0    |     13.04 | False             | False    |             |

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
