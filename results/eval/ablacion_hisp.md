# Ablación: SF frente a negativos de los otros países (E6c)

RoBERTuito con la receta de `06_train.py`; media ± desviación típica entre 3 semillas (v2: un solo modelo). Evaluación en test + test_geo. Fuera de Colombia hay 934 SF de referencia.

|                                   | macro_F1      | P_SF          | R_SF          | F1_SF         | SF_predichos_%   |   semillas |
|:----------------------------------|:--------------|:--------------|:--------------|:--------------|:-----------------|-----------:|
| ('fuera de Colombia', 'v2')       | 0.712 ± 0.0   | 0.362 ± 0.0   | 0.894 ± 0.0   | 0.515 ± 0.0   | 24.865 ± 0.0     |          1 |
| ('Colombia', 'v2')                | 0.969 ± 0.0   | 0.934 ± 0.0   | 0.981 ± 0.0   | 0.957 ± 0.0   | 40.873 ± 0.0     |          1 |
| ('fuera de Colombia', 'solo_col') | 0.716 ± 0.014 | 0.359 ± 0.031 | 0.883 ± 0.021 | 0.509 ± 0.029 | 24.916 ± 2.731   |          3 |
| ('Colombia', 'solo_col')          | 0.965 ± 0.001 | 0.935 ± 0.005 | 0.98 ± 0.003  | 0.957 ± 0.002 | 40.747 ± 0.312   |          3 |
| ('fuera de Colombia', 'solo_neg') | 0.842 ± 0.004 | 0.799 ± 0.013 | 0.546 ± 0.018 | 0.649 ± 0.011 | 6.887 ± 0.296    |          3 |
| ('Colombia', 'solo_neg')          | 0.963 ± 0.004 | 0.984 ± 0.002 | 0.926 ± 0.011 | 0.954 ± 0.005 | 36.588 ± 0.487   |          3 |
| ('fuera de Colombia', 'completo') | 0.854 ± 0.003 | 0.672 ± 0.004 | 0.771 ± 0.006 | 0.718 ± 0.002 | 11.536 ± 0.146   |          3 |
| ('Colombia', 'completo')          | 0.969 ± 0.003 | 0.977 ± 0.003 | 0.95 ± 0.003  | 0.964 ± 0.003 | 37.802 ± 0.02    |          3 |


- `solo_col`: train/val solo de Colombia.
- `solo_neg`: Colombia + COP/EC/SH de los otros 20 países, sin sus SF (714 SF menos en train/val).
- `completo`: hisp-model y sus dos semillas hermanas.
