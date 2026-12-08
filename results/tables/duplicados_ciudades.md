# Tuits duplicados entre ciudades (círculos solapados)

`filas_sobrantes` = filas que sobran si cada tuit (texto + fecha) se cuenta una sola vez por país.

| pais                 |   tuits_con_ser |   tuits_distintos |   tuits_en_varias_ciudades |   filas_sobrantes |   sobrantes_% |
|:---------------------|----------------:|------------------:|---------------------------:|------------------:|--------------:|
| costa_rica           |          631564 |            389138 |                     209096 |            209098 |         33.11 |
| republica_dominicana |         1593549 |           1093494 |                     493713 |            494227 |         31.01 |
| venezuela            |         3762677 |           3136733 |                     562549 |            595635 |         15.83 |
| honduras             |          355961 |            287884 |                      42758 |             42767 |         12.01 |
| guatemala            |          611380 |            534807 |                      66988 |             69694 |         11.4  |
| mexico               |         7523663 |           6646717 |                     672217 |            678082 |          9.01 |
| chile                |         1993553 |           1831436 |                     144871 |            144904 |          7.27 |
| colombia             |         4221067 |           3897089 |                     280363 |            283632 |          6.72 |
| nicaragua            |          218445 |            195298 |                      14144 |             14147 |          6.48 |
| usa                  |          906297 |            854446 |                      42411 |             46425 |          5.12 |
| puerto_rico          |          669977 |            626120 |                      33027 |             33038 |          4.93 |
| argentina            |         4235570 |           4033426 |                     182136 |            183123 |          4.32 |
| el_salvador          |          368556 |            358447 |                       9986 |              9991 |          2.71 |
| spain                |         8125091 |           7843008 |                     190370 |            192328 |          2.37 |
| panama               |          565187 |            546807 |                       2654 |              2658 |          0.47 |
| ecuador              |          922347 |            885677 |                       1572 |              1594 |          0.17 |
| paraguay             |          597833 |            596713 |                        406 |               406 |          0.07 |
| uruguay              |          615123 |            614727 |                        194 |               215 |          0.03 |
| peru                 |          582660 |            581538 |                         96 |               100 |          0.02 |
| bolivia              |           44891 |             41792 |                          0 |                 0 |          0    |
| cuba                 |            1042 |              1038 |                          0 |                 0 |          0    |

## Pares de ciudades con más tuits compartidos (8 por país)

| pais                 | city_A                     | city_B                     |   tuits_compartidos |
|:---------------------|:---------------------------|:---------------------------|--------------------:|
| argentina            | Ciudad de Santa Fe         | Parana                     |              167764 |
| argentina            | Buenos Aires               | La Plata                   |               10256 |
| argentina            | Buenos Aires               | Cordoba                    |                 113 |
| argentina            | Ciudad de Corrientes       | San Miguel de Tucuman      |                 106 |
| argentina            | Cordoba                    | La Plata                   |                  85 |
| argentina            | Ciudad de Santa Fe         | Cordoba                    |                  83 |
| argentina            | Cordoba                    | San Miguel de Tucuman      |                  83 |
| argentina            | Ciudad de Corrientes       | Ciudad de Santa Fe         |                  81 |
| chile                | Quillota                   | Valparaiso                 |               77711 |
| chile                | La Serena                  | Puerto Mont                |               65155 |
| chile                | Los Andes                  | Quillota                   |                1853 |
| chile                | Linares                    | Talca                      |                  43 |
| chile                | Concepcion                 | Santiago                   |                   7 |
| chile                | Chillan                    | Santiago                   |                   6 |
| chile                | Santiago                   | Talca                      |                   5 |
| chile                | Concepcion                 | Valparaiso                 |                   5 |
| colombia             | Armenia                    | Ibague                     |              100126 |
| colombia             | Magangue                   | Sincelejo                  |               61520 |
| colombia             | Barrancabermeja            | Bucaramanga                |               51363 |
| colombia             | Buenaventura               | Tulua                      |               38727 |
| colombia             | Manizales                  | Pereira                    |               18524 |
| colombia             | Armenia                    | Pereira                    |                4342 |
| colombia             | Ibague                     | Pereira                    |                1845 |
| colombia             | Barranquilla               | Bogota                     |                 280 |
| costa_rica           | Limon                      | San Jose                   |              198471 |
| costa_rica           | Punta Arenas               | San Jose                   |               10623 |
| costa_rica           | Limon                      | Punta Arenas               |                   2 |
| costa_rica           | Liberia                    | Limon                      |                   1 |
| costa_rica           | Liberia                    | San Jose                   |                   1 |
| costa_rica           | Liberia                    | Punta Arenas               |                   1 |
| costa_rica           | Limon                      | Perez Zeledon              |                   1 |
| ecuador              | Cuenca                     | Machala                    |                 478 |
| ecuador              | Ambato                     | Riobamba                   |                 438 |
| ecuador              | Guayaquil                  | Quito                      |                  84 |
| ecuador              | Guayaquil                  | Manta                      |                  81 |
| ecuador              | Guayaquil                  | Machala                    |                  67 |
| ecuador              | Guayaquil                  | Riobamba                   |                  67 |
| ecuador              | Cuenca                     | Guayaquil                  |                  51 |
| ecuador              | Ambato                     | Guayaquil                  |                  36 |
| el_salvador          | San Salvador               | Santa Ana                  |                9943 |
| el_salvador          | San Miguel                 | San Salvador               |                  43 |
| el_salvador          | San Miguel                 | Santa Ana                  |                  10 |
| guatemala            | Escuintla                  | Guatemala                  |               27377 |
| guatemala            | Escuintla                  | Jutiapa                    |               15856 |
| guatemala            | Guatemala                  | Mazatenango                |               12674 |
| guatemala            | Mazatenango                | Quetzaltenango             |                8815 |
| guatemala            | Escuintla                  | Mazatenango                |                4333 |
| guatemala            | Guatemala                  | Quetzaltenango             |                2397 |
| guatemala            | Guatemala                  | Jutiapa                    |                 893 |
| guatemala            | Escuintla                  | Quetzaltenango             |                  21 |
| honduras             | Danli                      | Tegucigalpa                |               42704 |
| honduras             | San Pedro Sula             | Tegucigalpa                |                  29 |
| honduras             | Choluteca                  | Tegucigalpa                |                   9 |
| honduras             | Danli                      | San Pedro Sula             |                   8 |
| honduras             | Choluteca                  | San Pedro Sula             |                   7 |
| honduras             | Choluteca                  | Danli                      |                   3 |
| honduras             | Juticalpa                  | Tegucigalpa                |                   3 |
| honduras             | Siguatepeque               | Tegucigalpa                |                   3 |
| mexico               | Ciudad de Mexico           | Toluca                     |              342678 |
| mexico               | San Cristobal de las Casas | Tuxtla Gutierrez           |              100464 |
| mexico               | Pachuca de Soto            | Tulancingo de Bravo        |               77789 |
| mexico               | Cordoba                    | Orizaba                    |               54315 |
| mexico               | Salamanca                  | Santiago de Queretaro      |               35122 |
| mexico               | Irapuato                   | Salamanca                  |               32929 |
| mexico               | San Juan del Rio           | Santiago de Queretaro      |               22066 |
| mexico               | Irapuato                   | Santiago de Queretaro      |                4217 |
| nicaragua            | Esteli                     | Matagalpa                  |               14135 |
| nicaragua            | Chinandega                 | Managua                    |                   8 |
| nicaragua            | Chinandega                 | Esteli                     |                   2 |
| nicaragua            | Chinandega                 | Matagalpa                  |                   2 |
| nicaragua            | Esteli                     | Managua                    |                   2 |
| nicaragua            | Managua                    | Matagalpa                  |                   1 |
| panama               | Colon                      | Panama                     |                2512 |
| panama               | Penonome                   | Santiago                   |                  43 |
| panama               | David                      | Panama                     |                  33 |
| panama               | Panama                     | Santiago                   |                  33 |
| panama               | Panama                     | Penonome                   |                  17 |
| panama               | David                      | Santiago                   |                   9 |
| panama               | Colon                      | David                      |                   7 |
| panama               | Colon                      | Santiago                   |                   5 |
| paraguay             | Caaguazu                   | Villarrica                 |                 232 |
| paraguay             | Asuncion                   | Ciudad del Este            |                  56 |
| paraguay             | Asuncion                   | Caaguazu                   |                  51 |
| paraguay             | Asuncion                   | Villarrica                 |                  23 |
| paraguay             | Asuncion                   | Pedro Juan Caballero       |                  14 |
| paraguay             | Asuncion                   | Concepcion                 |                   9 |
| paraguay             | Caaguazu                   | Ciudad del Este            |                   6 |
| paraguay             | Pedro Juan Caballero       | Villarrica                 |                   5 |
| peru                 | Lima                       | Trujillo                   |                  26 |
| peru                 | Arequipa                   | Lima                       |                  13 |
| peru                 | Chiclayo                   | Lima                       |                  11 |
| peru                 | Chimbote                   | Lima                       |                   6 |
| peru                 | Arequipa                   | Trujillo                   |                   4 |
| peru                 | Cusco                      | Lima                       |                   4 |
| peru                 | Cusco                      | Trujillo                   |                   4 |
| peru                 | Iquitos                    | Lima                       |                   4 |
| puerto_rico          | Mayaguez                   | Ponce                      |               31354 |
| puerto_rico          | Ponce                      | San Juan                   |                 960 |
| puerto_rico          | Mayaguez                   | San Juan                   |                 735 |
| republica_dominicana | San Pedro de Macoris       | Santo Domingo              |              403523 |
| republica_dominicana | San Francisco de Macoris   | Santiago de los Caballeros |               79715 |
| republica_dominicana | Higuey                     | San Pedro de Macoris       |               10465 |
| republica_dominicana | Santiago de los Caballeros | Santo Domingo              |                 268 |
| republica_dominicana | San Pedro de Macoris       | Santiago de los Caballeros |                 256 |
| republica_dominicana | San Francisco de Macoris   | Santo Domingo              |                 203 |
| republica_dominicana | San Francisco de Macoris   | San Pedro de Macoris       |                 185 |
| republica_dominicana | Higuey                     | Santo Domingo              |                 107 |
| spain                | Gijon                      | Oviedo                     |              181420 |
| spain                | Malaga                     | Sevilla                    |                 292 |
| spain                | Sevilla                    | Valencia                   |                 196 |
| spain                | Madrid                     | Sevilla                    |                 184 |
| spain                | Murcia                     | Sevilla                    |                 169 |
| spain                | Malaga                     | Valencia                   |                 165 |
| spain                | Malaga                     | Murcia                     |                 148 |
| spain                | Madrid                     | Malaga                     |                 131 |
| uruguay              | Montevideo                 | Salto                      |                  49 |
| uruguay              | Maldonado                  | Montevideo                 |                  38 |
| uruguay              | Montevideo                 | Paysandu                   |                  31 |
| uruguay              | Maldonado                  | Salto                      |                  22 |
| uruguay              | Montevideo                 | Rivera                     |                  18 |
| uruguay              | Maldonado                  | Paysandu                   |                  17 |
| uruguay              | Montevideo                 | Tucuarembo                 |                  12 |
| uruguay              | Melo                       | Montevideo                 |                  11 |
| usa                  | Arlington                  | Dallas                     |               16661 |
| usa                  | Oakland                    | San Francisco              |               16636 |
| usa                  | Dallas                     | Plano                      |               12431 |
| usa                  | Arlington                  | Plano                      |                4450 |
| usa                  | Houston                    | San Antonio                |                   7 |
| usa                  | Houston                    | Orlando                    |                   6 |
| usa                  | Houston                    | Los Angeles                |                   6 |
| usa                  | Miami                      | New York                   |                   6 |
| venezuela            | Maracay                    | Valencia                   |              181244 |
| venezuela            | Barquisimeto               | Carora                     |              118252 |
| venezuela            | Barinas                    | Merida                     |               71109 |
| venezuela            | Cabimas                    | Ciudad Ojeda               |               54250 |
| venezuela            | Puerto Cabello             | Valencia                   |               53798 |
| venezuela            | Caracas                    | Maracay                    |               52661 |
| venezuela            | Maracay                    | Puerto Cabello             |               46911 |
| venezuela            | Cabimas                    | Maracaibo                  |               43379 |
