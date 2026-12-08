# Gold hisp (E5)

## Consenso de los 20 países

Decisión:

```
decision
unanime        8684
mayoria        5836
revisores_5    2748
```

Etiqueta final antes de filtrar:

```
etiqueta
COP            8222
EC             3391
SH             3190
SF             1681
SIN_SER         557
DUDOSO          188
OTRA_LENGUA      39
```

Excluidas (cada criterio cuenta sobre las que siguen dentro):

- etiqueta fuera de las 4 clases: 784
- errata (aclaración 11): 38
- fila fusionada: 91
- retuit con cita: 11

Gold v2 de Colombia: 11449 filas, con sus splits. Filas hisp quitadas por plantilla del gold v2 o texto duplicado: 274.

## Gold por país y clase

| pais                 |   COP |   EC |   SF |   SH |   All |
|:---------------------|------:|-----:|-----:|-----:|------:|
| Argentina            |   485 |  178 |   69 |  159 |   891 |
| Bolivia              |   208 |   78 |    6 |  164 |   456 |
| Chile                |   473 |  183 |   69 |  149 |   874 |
| Colombia             |  4137 | 2003 | 3436 | 1873 | 11449 |
| Costa Rica           |   431 |  171 |   78 |  171 |   851 |
| Cuba                 |    95 |    2 |    1 |   28 |   126 |
| Ecuador              |   417 |  169 |  143 |  148 |   877 |
| El Salvador          |   445 |  168 |   50 |  160 |   823 |
| Guatemala            |   451 |  177 |   67 |  156 |   851 |
| Honduras             |   412 |  175 |   59 |  167 |   813 |
| Mexico               |   475 |  174 |   61 |  163 |   873 |
| Nicaragua            |   356 |  177 |   62 |  162 |   757 |
| Panama               |   340 |  164 |  205 |  174 |   883 |
| Paraguay             |   450 |  169 |   83 |  167 |   869 |
| Peru                 |   444 |  183 |   64 |  158 |   849 |
| Puerto Rico          |   468 |  165 |   73 |  187 |   893 |
| Republica Dominicana |   439 |  172 |  100 |  148 |   859 |
| Spain                |   465 |  172 |   61 |  157 |   855 |
| USA                  |   430 |  167 |  119 |  171 |   887 |
| Uruguay              |   477 |  174 |   61 |  172 |   884 |
| Venezuela            |   341 |  175 |  217 |  166 |   899 |
| All                  | 12239 | 5196 | 5084 | 5000 | 27519 |

## Splits

| split    |   COP |   EC |   SF |   SH |   All |
|:---------|------:|-----:|-----:|-----:|------:|
| test     |  1060 |  498 |  511 |  479 |  2548 |
| test_geo |  4807 | 1657 | 1554 | 1621 |  9639 |
| train    |  5305 | 2533 | 2524 | 2407 | 12769 |
| val      |  1067 |  508 |  495 |  493 |  2563 |
| All      | 12239 | 5196 | 5084 | 5000 | 27519 |

## Train por país y clase

| pais                 |   COP |   EC |   SF |   SH |
|:---------------------|------:|-----:|-----:|-----:|
| Argentina            |   159 |   61 |   25 |   50 |
| Bolivia              |    71 |   30 |    1 |   63 |
| Chile                |   174 |   66 |   22 |   51 |
| Colombia             |  2466 | 1423 | 1917 | 1302 |
| Costa Rica           |   146 |   52 |   28 |   59 |
| Cuba                 |    40 |    0 |    0 |    9 |
| Ecuador              |   141 |   61 |   50 |   54 |
| El Salvador          |   151 |   56 |   18 |   51 |
| Guatemala            |   159 |   66 |   25 |   60 |
| Honduras             |   132 |   63 |   21 |   64 |
| Mexico               |   170 |   58 |   23 |   52 |
| Nicaragua            |   119 |   63 |   26 |   54 |
| Panama               |   124 |   55 |   84 |   60 |
| Paraguay             |   174 |   65 |   28 |   55 |
| Peru                 |   154 |   58 |   23 |   57 |
| Puerto Rico          |   170 |   55 |   25 |   72 |
| Republica Dominicana |   161 |   54 |   37 |   56 |
| Spain                |   164 |   66 |   20 |   54 |
| USA                  |   151 |   75 |   48 |   56 |
| Uruguay              |   170 |   47 |   24 |   66 |
| Venezuela            |   109 |   59 |   79 |   62 |
