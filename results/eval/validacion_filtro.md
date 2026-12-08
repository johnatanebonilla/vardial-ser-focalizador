# Validación del filtro de *ser* frente a spaCy trf (2024)

Filtro nuevo: regex de formas finitas (+ sido/siendo, sin infinitivo) y spaCy `es_dep_news_trf` 3.8 con regla de POS solo en las formas ambiguas (scripts/01b_spacy.py).
Corpus: `tweet_col_new` (Colombia, 27.934.523 tweets).

| medida | valor |
|---|---|
| tweets con ser, spaCy trf | 5,836,626 |
| tweets con ser, filtro nuevo | 5,982,446 |
| en ambos | 5,753,262 |
| recall frente a spaCy | 0.9857 |
| precisión frente a spaCy | 0.9617 |
| cobertura de la regex sobre spaCy | 1.0000 |

## Solo spaCy (el filtro nuevo no los recoge)

| motivo | n |
|---|---|
| spacy_gpu_descarta | 83,364 |

Infinitivos en los que la regex no detecta (excluidos a propósito):

| forma | n |
|---|---|

Formas ambiguas que spaCy en GPU descarta y spaCy 2024 aceptó:

| forma | n |
|---|---|
| fuera | 23,204 |
| fuimos | 16,976 |
| fuiste | 15,545 |
| fui | 14,722 |
| son | 6,403 |
| era | 3,690 |
| fue | 1,819 |
| fueras | 822 |
| fueron | 204 |
| eras | 184 |
| eran | 139 |
| fueran | 80 |
| seria | 26 |
| fuisteis | 23 |
| fuéramos | 10 |

## Solo filtro nuevo (spaCy no los recogió)

| vía | n |
|---|---|
| directo | 186,096 |
| ambiguo | 43,088 |

Formas en los tweets que solo recoge el filtro nuevo:

| forma | n |
|---|---|
| sera | 105,686 |
| seria | 38,395 |
| sería | 34,429 |
| sos | 22,347 |
| seras | 6,324 |
| sere | 5,824 |
| seran | 4,604 |
| fuese | 3,710 |
| eramos | 2,030 |
| serían | 1,913 |
| serian | 1,726 |
| serias | 793 |
| seriamos | 592 |
| serías | 577 |
| seríamos | 481 |
