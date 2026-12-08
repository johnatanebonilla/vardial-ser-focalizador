# Umbral de fiabilidad: estabilidad entre mitades según el umbral

Tuits con *ser* tras el tope de 10 por hablante; 30 repartos al azar de los hablantes en dos mitades; ρ de Spearman entre las tasas de las dos mitades en las unidades que superan el umbral. `anchura_IC_relativa` = anchura del IC 95 % dividida por la tasa (bootstrap de hablantes). `col` = departamentos de Colombia (234 ciudades); `hisp` = unidades de primer nivel de los 21 países. Con la deduplicación aplicada.

| fuente   |   umbral |   unidades |   rho_mitades_media |   rho_mitades_min |   anchura_IC_relativa_mediana |   unidades_IC_mas_ancho_que_tasa |
|:---------|---------:|-----------:|--------------------:|------------------:|------------------------------:|---------------------------------:|
| col      |     5000 |         27 |                0.92 |              0.83 |                          0.19 |                                0 |
| col      |    10000 |         23 |                0.94 |              0.9  |                          0.16 |                                0 |
| col      |    15000 |         22 |                0.95 |              0.93 |                          0.16 |                                0 |
| col      |    20000 |         21 |                0.94 |              0.91 |                          0.16 |                                0 |
| col      |    30000 |         19 |                0.94 |              0.91 |                          0.15 |                                0 |
| hisp     |     5000 |        207 |                0.76 |              0.69 |                          0.69 |                               60 |
| hisp     |    10000 |        181 |                0.8  |              0.76 |                          0.61 |                               40 |
| hisp     |    15000 |        160 |                0.84 |              0.8  |                          0.57 |                               23 |
| hisp     |    20000 |        143 |                0.84 |              0.8  |                          0.56 |                               16 |
| hisp     |    30000 |        118 |                0.87 |              0.84 |                          0.5  |                                6 |
