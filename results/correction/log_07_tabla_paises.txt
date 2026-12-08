## Tarea 7. Tabla por país con intervalos

Tasas en ‰ con IC 95 %. *sup. Jeffreys*: límite superior de la corregida si S4 y C0 reciben una tasa de Jeffreys agrupada en lugar de cero. Coincide con `tasas_corregidas.csv`: sí.

| país | clasificador | diseño | corregida | sup. Jeffreys | corregida − España |
|---|---|---|---|---|---|
| Colombia | 8.14 [7.99, 8.29] | — | — | — | — |
| Venezuela | 5.78 [5.64, 5.91] | 6.29 [5.61, 7.12] | 4.18 [2.77, 5.61] | 6.46 | 4.04 [2.64, 5.47] |
| Panama | 4.88 [4.57, 5.19] | 5.42 [5.04, 5.81] | 3.53 [2.34, 4.68] | 5.59 | 3.39 [2.20, 4.53] |
| Dominican Rep. | 1.59 [1.47, 1.72] | 1.42 [1.06, 1.93] | 0.94 [0.53, 1.49] | 2.68 | 0.80 [0.39, 1.35] |
| Ecuador | 1.52 [1.40, 1.66] | 1.50 [1.21, 2.01] | 1.06 [0.61, 1.61] | 2.92 | 0.92 [0.46, 1.47] |
| United States | 1.52 [1.40, 1.64] | 1.30 [1.12, 1.48] | 0.85 [0.52, 1.17] | 2.55 | 0.71 [0.37, 1.04] |
| Puerto Rico | 1.05 [0.89, 1.21] | 0.70 [0.56, 0.84] | 0.32 [0.20, 0.47] | 2.01 | 0.18 [0.11, 0.28] |
| Argentina | 0.75 [0.71, 0.79] | 0.48 [0.37, 0.58] | 0.26 [0.16, 0.37] | 1.96 | 0.12 [0.07, 0.18] |
| Honduras | 0.74 [0.59, 0.91] | 0.42 [0.33, 0.52] | 0.21 [0.14, 0.30] | 1.92 | 0.07 [0.04, 0.12] |
| Uruguay | 0.70 [0.58, 0.81] | 0.56 [0.44, 0.70] | 0.32 [0.20, 0.45] | 2.02 | 0.18 [0.10, 0.25] |
| Bolivia | 0.70 [0.37, 1.07] | 0.21 [0.07, 0.35] | 0.12 [0.07, 0.19] | 1.89 | -0.02 [-0.08, 0.04] |
| Costa Rica | 0.69 [0.54, 0.85] | 0.55 [0.44, 0.66] | 0.25 [0.16, 0.36] | 1.99 | 0.11 [0.05, 0.18] |
| Guatemala | 0.67 [0.56, 0.78] | 0.41 [0.32, 0.49] | 0.19 [0.12, 0.26] | 1.86 | 0.05 [0.01, 0.08] |
| El Salvador | 0.61 [0.48, 0.74] | 0.32 [0.24, 0.40] | 0.17 [0.11, 0.24] | 1.88 | 0.03 [-0.00, 0.07] |
| Chile | 0.58 [0.52, 0.64] | 0.39 [0.31, 0.47] | 0.20 [0.12, 0.28] | 1.95 | 0.05 [0.02, 0.09] |
| Nicaragua | 0.55 [0.35, 0.77] | 0.43 [0.35, 0.52] | 0.18 [0.11, 0.26] | 1.91 | 0.04 [0.00, 0.08] |
| Mexico | 0.55 [0.52, 0.58] | 0.35 [0.27, 0.43] | 0.16 [0.10, 0.23] | 1.89 | 0.02 [-0.01, 0.05] |
| Paraguay | 0.50 [0.41, 0.60] | 0.50 [0.40, 0.62] | 0.26 [0.15, 0.38] | 1.97 | 0.12 [0.05, 0.22] |
| Peru | 0.48 [0.40, 0.57] | 0.45 [0.26, 0.78] | 0.30 [0.11, 0.60] | 2.07 | 0.16 [-0.01, 0.44] |
| Spain | 0.38 [0.35, 0.40] | 0.31 [0.24, 0.38] | 0.14 [0.09, 0.21] | 1.86 | — |
| Cuba | 1.12 [0.00, 3.60] | 1.08 [0.00, 2.24] | 0.23 [0.08, 0.40] | 1.95 | 0.09 [-0.06, 0.25] |

Diferencia con España sin el supuesto de cero en S4 y C0 (IC 95 % de corregida − España):

| país | cero en S4 y C0 (principal) | Jeffreys agrupado, mismo sorteo | Jeffreys agrupado, sorteo por país | sup. con Jeffreys por país |
|---|---|---|---|---|
| Venezuela | [2.64, 5.47] | [2.63, 5.48] | [2.16, 6.03] | 37.8 |
| Panama | [2.20, 4.53] | [2.19, 4.54] | [1.57, 5.18] | 37.3 |
| Dominican Rep. | [0.39, 1.35] | [0.39, 1.36] | [-0.70, 2.29] | 34.9 |
| Ecuador | [0.46, 1.47] | [0.47, 1.48] | [-0.51, 2.44] | 38.8 |
| United States | [0.37, 1.04] | [0.37, 1.04] | [-0.73, 2.25] | 39.3 |
| Puerto Rico | [0.11, 0.28] | [0.09, 0.29] | [-1.22, 1.53] | 31.5 |
| Argentina | [0.07, 0.18] | [0.02, 0.20] | [-1.28, 1.66] | 35.5 |
| Honduras | [0.04, 0.12] | [0.03, 0.13] | [-1.38, 1.59] | 33.9 |
| Uruguay | [0.10, 0.25] | [0.07, 0.28] | [-1.28, 1.62] | 34.6 |
| Bolivia | [-0.08, 0.04] | [-0.08, 0.11] | [-1.43, 1.56] | 35.2 |
| Costa Rica | [0.05, 0.18] | [0.05, 0.21] | [-1.27, 1.56] | 34.2 |
| Guatemala | [0.01, 0.08] | [-0.05, 0.11] | [-1.29, 1.43] | 33.0 |
| El Salvador | [-0.00, 0.07] | [-0.01, 0.08] | [-1.39, 1.45] | 34.5 |
| Chile | [0.02, 0.09] | [0.02, 0.15] | [-1.37, 1.60] | 33.0 |
| Nicaragua | [0.00, 0.08] | [-0.01, 0.09] | [-1.36, 1.47] | 35.8 |
| Mexico | [-0.01, 0.05] | [-0.02, 0.07] | [-1.40, 1.47] | 36.6 |
| Paraguay | [0.05, 0.22] | [0.03, 0.23] | [-1.31, 1.49] | 35.0 |
| Peru | [-0.01, 0.44] | [-0.01, 0.48] | [-1.24, 1.60] | 34.1 |
| Spain | — | — | — | 36.4 |
| Cuba | [-0.06, 0.25] | [-0.07, 0.32] | [-1.31, 1.57] | 43.1 |

Por encima de España (límite inferior > 0), cero en S4 y C0: 14 países (Venezuela, Panama, Dominican Rep., Ecuador, United States, Puerto Rico, Argentina, Honduras, Uruguay, Costa Rica, Guatemala, Chile, Nicaragua, Paraguay).

Por encima de España (límite inferior > 0), Jeffreys agrupado, mismo sorteo: 12 países (Venezuela, Panama, Dominican Rep., Ecuador, United States, Puerto Rico, Argentina, Honduras, Uruguay, Costa Rica, Chile, Paraguay).

Por encima de España (límite inferior > 0), Jeffreys agrupado, sorteo por país: 2 países (Venezuela, Panama).

Desplazamiento del límite superior con Jeffreys agrupado: de 0.85 a 1.70 ‰ (mediana 1.59).

