# Acuerdo entre anotadores (E4c)

## 1. Calibración: 600 tweets de Colombia (150 por clase) frente a la anotadora humana

| anotador | n | acuerdo | κ | F1 SF | SIN_SER | ERROR |
|---|---|---|---|---|---|---|
| claude | 600 | 0.910 | 0.880 | 0.970 | 4 | 0 |
| gemma_nothink | 600 | 0.902 | 0.869 | 0.953 | 4 | 0 |
| mistral_nothink | 600 | 0.800 | 0.740 | 0.933 | 47 | 0 |

Confusión humana (filas) × claude (columnas):

```
     COP   EC   SF   SH  SIN_SER
COP  138    0    3    6        3
EC     2  148    0    0        0
SF     3    0  145    2        0
SH    32    1    1  115        1
```

Confusión humana (filas) × gemma_nothink (columnas):

```
     COP   EC   SF   SH  SIN_SER
COP  133    0    6    8        3
EC     1  149    0    0        0
SF     3    2  142    3        0
SH    32    0    0  117        1
```

Confusión humana (filas) × mistral_nothink (columnas):

```
     COP   EC   SF   SH  OTRA_LENGUA  SIN_SER
COP   90    3    8    5            1       43
EC     1  149    0    0            0        0
SF     5    3  140    2            0        0
SH    42    1    2  101            0        4
```

## 2. hisp (17.268 tweets de 20 países)

Distribución de etiquetas:

```
             claude  gemma_nothink  mistral_nothink
COP            7987           6655             4530
SH             3566           3403             2299
EC             3407           3321             3537
SF             1662           3219             3976
SIN_SER         608            637             2815
OTRA_LENGUA      38             33              111
```

κ de Cohen por pares, Fleiss de 3 familias y número de SF por anotador:

| pais                 |     n |   κ claude–gemma_ |   κ claude–mistra |   κ gemma_–mistra |   Fleiss 3 |   SF claude |   SF gemma_ |   SF mistra |
|:---------------------|------:|------------------:|------------------:|------------------:|-----------:|------------:|------------:|------------:|
| TOTAL                | 17268 |             0.665 |             0.439 |             0.567 |      0.55  |        1662 |        3219 |        3976 |
| argentina            |   940 |             0.641 |             0.429 |             0.608 |      0.55  |          65 |         191 |         244 |
| bolivia              |   481 |             0.693 |             0.39  |             0.471 |      0.509 |           9 |          26 |          36 |
| chile                |   940 |             0.642 |             0.405 |             0.579 |      0.534 |          64 |         190 |         220 |
| costa_rica           |   908 |             0.656 |             0.432 |             0.579 |      0.549 |          74 |         169 |         218 |
| cuba                 |   143 |             0.773 |             0.237 |             0.241 |      0.356 |           1 |           1 |           0 |
| ecuador              |   940 |             0.687 |             0.465 |             0.572 |      0.569 |         144 |         198 |         254 |
| el_salvador          |   903 |             0.645 |             0.397 |             0.557 |      0.525 |          51 |         150 |         199 |
| guatemala            |   935 |             0.641 |             0.418 |             0.588 |      0.542 |          69 |         180 |         218 |
| honduras             |   885 |             0.641 |             0.429 |             0.563 |      0.537 |          62 |         143 |         183 |
| mexico               |   940 |             0.641 |             0.406 |             0.537 |      0.519 |          68 |         156 |         241 |
| nicaragua            |   816 |             0.67  |             0.468 |             0.582 |      0.568 |          59 |         146 |         162 |
| panama               |   940 |             0.748 |             0.56  |             0.633 |      0.644 |         204 |         241 |         267 |
| paraguay             |   934 |             0.65  |             0.43  |             0.571 |      0.542 |          83 |         185 |         226 |
| peru                 |   923 |             0.66  |             0.429 |             0.562 |      0.543 |          66 |         158 |         193 |
| puerto_rico          |   940 |             0.651 |             0.423 |             0.56  |      0.536 |          77 |         161 |         204 |
| republica_dominicana |   940 |             0.63  |             0.411 |             0.539 |      0.518 |         102 |         172 |         199 |
| spain                |   940 |             0.636 |             0.4   |             0.516 |      0.509 |          63 |         148 |         188 |
| uruguay              |   940 |             0.615 |             0.396 |             0.551 |      0.509 |          55 |         172 |         237 |
| usa                  |   940 |             0.706 |             0.45  |             0.537 |      0.555 |         127 |         177 |         220 |
| venezuela            |   940 |             0.744 |             0.578 |             0.638 |      0.651 |         219 |         255 |         267 |

## 3. Consenso por mayoría (Claude, Gemma sin razonamiento, Mistral; SIN_SER de Mistral = abstención)

```
tipo
unanime        8684
mayoria        7534
sin_mayoria    1050
```

Filas para R-CL / R-SOC (sin mayoría o SF discutido): **3858** (sin mayoría 1050, SF discutido 3330).

Etiqueta de mayoría (sin las filas que van a revisores) por país:

| pais                 |   COP |   EC |   OTRA_LENGUA |   SF |   SH |   SIN_SER |
|:---------------------|------:|-----:|--------------:|-----:|-----:|----------:|
| argentina            |   305 |  181 |             0 |   57 |  155 |        10 |
| bolivia              |   177 |   80 |             0 |    3 |  162 |         4 |
| chile                |   321 |  188 |             1 |   50 |  144 |         6 |
| costa_rica           |   289 |  174 |             0 |   59 |  159 |        13 |
| cuba                 |    99 |    3 |             3 |    0 |   29 |         2 |
| ecuador              |   285 |  179 |             2 |  115 |  140 |         9 |
| el_salvador          |   293 |  181 |             0 |   37 |  158 |        10 |
| guatemala            |   303 |  189 |             0 |   49 |  152 |         8 |
| honduras             |   285 |  189 |             0 |   42 |  160 |        10 |
| mexico               |   307 |  178 |             1 |   51 |  157 |         3 |
| nicaragua            |   262 |  181 |             0 |   45 |  155 |         6 |
| panama               |   261 |  182 |             0 |  177 |  164 |        10 |
| paraguay             |   295 |  179 |             0 |   65 |  165 |         7 |
| peru                 |   313 |  192 |             0 |   54 |  155 |        11 |
| puerto_rico          |   325 |  169 |             0 |   59 |  165 |         5 |
| republica_dominicana |   313 |  182 |             0 |   64 |  139 |        13 |
| spain                |   327 |  175 |            22 |   49 |  141 |        12 |
| uruguay              |   287 |  177 |             0 |   47 |  160 |        12 |
| usa                  |   305 |  165 |             6 |   97 |  159 |         7 |
| venezuela            |   263 |  179 |             0 |  181 |  153 |         6 |

Votos SF por país (0–3 anotadores que dicen SF):

| pais                 |   0 |   1 |   2 |   3 |
|:---------------------|----:|----:|----:|----:|
| argentina            | 672 |  93 | 118 |  57 |
| bolivia              | 438 |  18 |  22 |   3 |
| chile                | 687 |  82 | 121 |  50 |
| costa_rica           | 658 |  98 |  93 |  59 |
| cuba                 | 142 |   0 |   1 |   0 |
| ecuador              | 648 | 103 |  74 | 115 |
| el_salvador          | 672 |  99 |  95 |  37 |
| guatemala            | 676 | 100 | 110 |  49 |
| honduras             | 669 |  86 |  88 |  42 |
| mexico               | 668 | 130 |  91 |  51 |
| nicaragua            | 621 |  68 |  82 |  45 |
| panama               | 647 |  51 |  65 | 177 |
| paraguay             | 673 |  93 | 103 |  65 |
| peru                 | 698 |  87 |  84 |  54 |
| puerto_rico          | 699 |  99 |  83 |  59 |
| republica_dominicana | 683 | 105 |  88 |  64 |
| spain                | 715 | 100 |  76 |  49 |
| uruguay              | 673 | 117 | 103 |  47 |
| usa                  | 678 |  97 |  68 |  97 |
| venezuela            | 620 |  80 |  59 | 181 |
