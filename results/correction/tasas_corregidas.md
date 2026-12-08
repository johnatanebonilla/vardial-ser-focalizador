## Tarea 1. Tasas por país corregidas con la auditoría

Reconstrucción del estimador sin corregir: se elige la variante `C_excl_resto_sin_dudoso` del descuento sin *ser* (diferencia máxima con `tasa_diseno` publicada 0.062 ‰, media 0.012 ‰).

| variante                |   max_abs_dif |   media_abs_dif |
|:------------------------|--------------:|----------------:|
| C_excl_resto_sin_dudoso |         0.062 |           0.012 |
| A_sin_descuento         |         0.125 |           0.027 |
| B_excl_resto            |         0.134 |           0.034 |

Tasas humanas por celda (tuits auditados que están en el oro):

| celda | k | n | tasa humana de SF | Wilson 95 % |
|---|---|---|---|---|
| U_core | 9 | 13 | 0.692 | [0.424, 0.873] |
| U_secondary | 7 | 10 | 0.700 | [0.397, 0.892] |
| U_floor | 8 | 27 | 0.296 | [0.159, 0.485] |
| D | 13 | 95 | 0.137 | [0.082, 0.220] |
| N | 4 | 50 | 0.080 | [0.032, 0.188] |
| U agrupado (sensibilidad) | 24 | 50 | 0.480 | [0.348, 0.615] |

Tamaño de cada celda en la fase 1 (filas del oro):

| celda       |   filas |
|:------------|--------:|
| fuera       |   12333 |
| D           |    1375 |
| N           |    1076 |
| U_floor     |     658 |
| U_core      |     355 |
| U_secondary |     273 |

Tasas por país (‰). *pub*: `tasa_diseno` de `results/tables/tasas_pais.csv`; *rec*: la misma, reconstruida aquí; *corr*: corregida con la auditoría; *pool*: corregida con un único PPV; *hi0*: límite superior si S4 y C0 no se fijan en cero (Jeffreys agrupado). Nivel con la regla de main.tex:216.

| país | nivel paper | pub | rec | corr | hi0 | pool | corr/rec | corr − España | nivel rec | nivel corr | nivel pool |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Venezuela | core | 6.29 [5.61, 7.12] | 6.32 [5.65, 7.12] | 4.18 [2.77, 5.61] | 6.46 | 3.12 [2.23, 4.15] | 0.66 | 4.04 [2.64, 5.47] | core | secondary | secondary |
| Panama | core | 5.42 [5.04, 5.81] | 5.42 [5.02, 5.80] | 3.53 [2.34, 4.68] | 5.59 | 2.51 [1.85, 3.25] | 0.65 | 3.39 [2.20, 4.53] | core | secondary | secondary |
| Republica Dominicana | secondary | 1.42 [1.06, 1.93] | 1.36 [1.02, 1.88] | 0.94 [0.53, 1.49] | 2.68 | 0.77 [0.45, 1.27] | 0.69 | 0.80 [0.39, 1.35] | secondary | floor | floor |
| Ecuador | secondary | 1.50 [1.21, 2.01] | 1.52 [1.21, 1.97] | 1.06 [0.61, 1.61] | 2.92 | 0.82 [0.52, 1.31] | 0.70 | 0.92 [0.46, 1.47] | secondary | floor | floor |
| USA | secondary | 1.30 [1.12, 1.48] | 1.26 [1.09, 1.44] | 0.85 [0.52, 1.17] | 2.55 | 0.62 [0.46, 0.82] | 0.67 | 0.71 [0.37, 1.04] | secondary | floor | floor |
| Cuba | floor | 1.08 [0.00, 2.24] | 1.08 [0.00, 2.24] | 0.23 [0.08, 0.40] | 1.95 | 0.23 [0.08, 0.40] | 0.22 | 0.09 [-0.06, 0.25] | floor | floor | floor |
| Puerto Rico | floor | 0.70 [0.56, 0.84] | 0.69 [0.56, 0.84] | 0.32 [0.20, 0.47] | 2.01 | 0.43 [0.31, 0.57] | 0.46 | 0.18 [0.11, 0.28] | floor | floor | floor |
| Argentina | floor | 0.48 [0.37, 0.58] | 0.49 [0.39, 0.59] | 0.26 [0.16, 0.37] | 1.96 | 0.33 [0.24, 0.43] | 0.53 | 0.12 [0.07, 0.18] | floor | floor | floor |
| Honduras | floor | 0.42 [0.33, 0.52] | 0.42 [0.33, 0.51] | 0.21 [0.14, 0.30] | 1.92 | 0.27 [0.20, 0.36] | 0.51 | 0.07 [0.04, 0.12] | floor | floor | floor |
| Uruguay | floor | 0.56 [0.44, 0.70] | 0.56 [0.43, 0.69] | 0.32 [0.20, 0.45] | 2.02 | 0.40 [0.28, 0.51] | 0.56 | 0.18 [0.10, 0.25] | floor | floor | floor |
| Bolivia | floor | 0.21 [0.07, 0.35] | 0.20 [0.07, 0.37] | 0.12 [0.07, 0.19] | 1.89 | 0.14 [0.08, 0.22] | 0.61 | -0.02 [-0.08, 0.04] | floor | floor | floor |
| Costa Rica | floor | 0.55 [0.44, 0.66] | 0.55 [0.45, 0.66] | 0.25 [0.16, 0.36] | 1.99 | 0.33 [0.24, 0.43] | 0.45 | 0.11 [0.05, 0.18] | floor | floor | floor |
| Guatemala | floor | 0.41 [0.32, 0.49] | 0.40 [0.32, 0.48] | 0.19 [0.12, 0.26] | 1.86 | 0.24 [0.18, 0.32] | 0.47 | 0.05 [0.01, 0.08] | floor | floor | floor |
| El Salvador | floor | 0.32 [0.24, 0.40] | 0.31 [0.23, 0.38] | 0.17 [0.11, 0.24] | 1.88 | 0.21 [0.15, 0.28] | 0.56 | 0.03 [-0.00, 0.07] | floor | floor | floor |
| Chile | floor | 0.39 [0.31, 0.47] | 0.40 [0.32, 0.49] | 0.20 [0.12, 0.28] | 1.95 | 0.25 [0.18, 0.33] | 0.49 | 0.05 [0.02, 0.09] | floor | floor | floor |
| Nicaragua | floor | 0.43 [0.35, 0.52] | 0.44 [0.35, 0.54] | 0.18 [0.11, 0.26] | 1.91 | 0.23 [0.17, 0.31] | 0.40 | 0.04 [0.00, 0.08] | floor | floor | floor |
| Mexico | floor | 0.35 [0.27, 0.43] | 0.33 [0.26, 0.41] | 0.16 [0.10, 0.23] | 1.89 | 0.21 [0.15, 0.28] | 0.48 | 0.02 [-0.01, 0.05] | floor | floor | floor |
| Paraguay | floor | 0.50 [0.40, 0.62] | 0.50 [0.39, 0.63] | 0.26 [0.15, 0.38] | 1.97 | 0.32 [0.22, 0.44] | 0.51 | 0.12 [0.05, 0.22] | floor | floor | floor |
| Peru | floor | 0.45 [0.26, 0.78] | 0.46 [0.27, 0.76] | 0.30 [0.11, 0.60] | 2.07 | 0.35 [0.17, 0.65] | 0.64 | 0.16 [-0.01, 0.44] | floor | floor | floor |
| Spain | floor | 0.31 [0.24, 0.38] | 0.31 [0.24, 0.38] | 0.14 [0.09, 0.21] | 1.86 | 0.19 [0.13, 0.25] | 0.46 | 0.00 [0.00, 0.00] | floor | floor | floor |

Por nivel del paper (rango de los países):

| nivel                       |   paises |   rec_min |   rec_max |   corr_min |   corr_max |   corr_pool_min |   corr_pool_max |   razon_media |
|:----------------------------|---------:|----------:|----------:|-----------:|-----------:|----------------:|----------------:|--------------:|
| core                        |        2 |      5.42 |      6.32 |       3.53 |       4.18 |            2.51 |            3.12 |          0.66 |
| secondary                   |        3 |      1.26 |      1.52 |       0.85 |       1.06 |            0.62 |            0.82 |          0.69 |
| floor (sin Cuba ni Bolivia) |       13 |      0.31 |      0.69 |       0.14 |       0.32 |            0.19 |            0.43 |          0.5  |

Separación entre niveles (‰, IC bootstrap; piso sin Cuba ni Bolivia):

| contraste                     | tasa         |   dif |    lo |   hi |
|:------------------------------|:-------------|------:|------:|-----:|
| min(núcleo) − max(secundario) | sin corregir |  3.9  |  3.25 | 4.35 |
| min(núcleo) − max(secundario) | corregida    |  2.47 |  1.05 | 3.68 |
| min(núcleo) − max(secundario) | PPV único    |  1.7  |  0.9  | 2.27 |
| min(secundario) − max(piso)   | sin corregir |  0.57 |  0.26 | 0.72 |
| min(secundario) − max(piso)   | corregida    |  0.53 |  0.06 | 0.77 |
| min(secundario) − max(piso)   | PPV único    |  0.19 | -0.07 | 0.28 |

Países cuya tasa corregida supera a España (límite inferior de la diferencia > 0): Venezuela, Panama, Republica Dominicana, Ecuador, USA, Puerto Rico, Argentina, Honduras, Uruguay, Costa Rica, Guatemala, Chile, Nicaragua, Paraguay.

Países que cambian de nivel (regla de main.tex:216) entre la tasa publicada y la corregida: Venezuela (core → secondary), Panama (core → secondary), Republica Dominicana (secondary → floor), Ecuador (secondary → floor), USA (secondary → floor).

