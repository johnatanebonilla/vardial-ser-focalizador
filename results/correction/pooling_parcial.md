## Tarea 8. Agrupación parcial de las tasas de confirmación del SF unánime

Beta-binomial con Bayes empírico sobre los tres niveles. Hiperparámetros: MV: mu = 0.534, M = a + b = 9.40 (a = 5.01, b = 4.38); momentos: mu = 0.480, M = a + b = 3.72 (a = 1.79, b = 1.94).

| celda | k/n | cruda (Wilson) | encogida MV [IC bootstrap] | peso propio MV | encogida momentos [IC] | común |
|---|---|---|---|---|---|---|
| U_core | 9/13 | 0.692 [0.424, 0.873] | 0.626 [0.413, 0.871] | 0.58 | 0.645 [0.420, 0.900] | 0.480 |
| U_secondary | 7/10 | 0.700 [0.397, 0.892] | 0.619 [0.407, 0.945] | 0.52 | 0.640 [0.400, 0.945] | 0.480 |
| U_floor | 8/27 | 0.296 [0.159, 0.485] | 0.358 [0.177, 0.540] | 0.74 | 0.319 [0.151, 0.520] | 0.480 |

M en las réplicas (MV): mediana 7.3, percentiles 2.5 y 97.5 1.8 y 10000; 7.2 % de las réplicas en el límite superior (tasa común) y 0.0 % en el inferior (sin agrupar).

M en las réplicas (momentos): mediana 3.0, percentiles 2.5 y 97.5 0.4 y 10000; 3.9 % de las réplicas en el límite superior (tasa común) y 0.1 % en el inferior (sin agrupar).

Identificación de M (MV): intervalo de verosimilitud perfilada [1.0, sin límite superior]; razón de verosimilitudes de la tasa común frente a la beta-binomial 2.49, p = 0.057.

Tasas corregidas por país (‰, IC 95 %). *regla*: nivel con los umbrales antiguos (límite inferior ≥ 4 y ≥ 1 ‰).

| país | nivel | tasa por nivel (principal) | encogida MV | encogida momentos | PPV único | encogida MV − España | regla principal / MV |
|---|---|---|---|---|---|---|---|
| Venezuela | core | 4.18 [2.77, 5.61] | 3.85 [2.64, 5.34] | 3.95 [2.65, 5.47] | 3.12 [2.23, 4.15] | 3.69 [2.48, 5.20] | secondary / secondary |
| Panama | core | 3.53 [2.34, 4.68] | 3.21 [2.18, 4.38] | 3.31 [2.20, 4.52] | 2.51 [1.85, 3.25] | 3.06 [2.02, 4.23] | secondary / secondary |
| Dominican Rep. | secondary | 0.94 [0.53, 1.49] | 0.88 [0.51, 1.43] | 0.89 [0.51, 1.44] | 0.77 [0.45, 1.27] | 0.72 [0.36, 1.28] | floor / floor |
| Ecuador | secondary | 1.06 [0.61, 1.61] | 0.97 [0.58, 1.53] | 1.00 [0.59, 1.56] | 0.82 [0.52, 1.31] | 0.82 [0.43, 1.39] | floor / floor |
| United States | secondary | 0.85 [0.52, 1.17] | 0.77 [0.53, 1.11] | 0.79 [0.52, 1.13] | 0.62 [0.46, 0.82] | 0.61 [0.37, 0.97] | floor / floor |
| Cuba | floor | 0.23 [0.08, 0.40] | 0.23 [0.08, 0.40] | 0.23 [0.08, 0.40] | 0.23 [0.08, 0.40] | 0.08 [-0.07, 0.24] | floor / floor |
| Puerto Rico | floor | 0.32 [0.20, 0.47] | 0.36 [0.22, 0.51] | 0.33 [0.20, 0.49] | 0.43 [0.31, 0.57] | 0.20 [0.12, 0.30] | floor / floor |
| Argentina | floor | 0.26 [0.16, 0.37] | 0.28 [0.18, 0.40] | 0.27 [0.16, 0.38] | 0.33 [0.24, 0.43] | 0.12 [0.07, 0.19] | floor / floor |
| Honduras | floor | 0.21 [0.14, 0.30] | 0.23 [0.15, 0.32] | 0.22 [0.14, 0.32] | 0.27 [0.20, 0.36] | 0.08 [0.03, 0.13] | floor / floor |
| Uruguay | floor | 0.32 [0.20, 0.45] | 0.34 [0.22, 0.48] | 0.33 [0.21, 0.46] | 0.40 [0.28, 0.51] | 0.19 [0.11, 0.27] | floor / floor |
| Bolivia | floor | 0.12 [0.07, 0.19] | 0.13 [0.07, 0.20] | 0.13 [0.07, 0.20] | 0.14 [0.08, 0.22] | -0.03 [-0.09, 0.03] | floor / floor |
| Costa Rica | floor | 0.25 [0.16, 0.36] | 0.27 [0.17, 0.38] | 0.26 [0.16, 0.37] | 0.33 [0.24, 0.43] | 0.12 [0.06, 0.19] | floor / floor |
| Guatemala | floor | 0.19 [0.12, 0.26] | 0.20 [0.13, 0.28] | 0.19 [0.12, 0.28] | 0.24 [0.18, 0.32] | 0.05 [0.01, 0.09] | floor / floor |
| El Salvador | floor | 0.17 [0.11, 0.24] | 0.19 [0.12, 0.26] | 0.18 [0.11, 0.25] | 0.21 [0.15, 0.28] | 0.03 [-0.01, 0.07] | floor / floor |
| Chile | floor | 0.20 [0.12, 0.28] | 0.21 [0.13, 0.30] | 0.20 [0.13, 0.29] | 0.25 [0.18, 0.33] | 0.06 [0.02, 0.10] | floor / floor |
| Nicaragua | floor | 0.18 [0.11, 0.26] | 0.20 [0.12, 0.28] | 0.18 [0.11, 0.27] | 0.23 [0.17, 0.31] | 0.04 [0.00, 0.08] | floor / floor |
| Mexico | floor | 0.16 [0.10, 0.23] | 0.18 [0.11, 0.25] | 0.16 [0.10, 0.24] | 0.21 [0.15, 0.28] | 0.02 [-0.01, 0.06] | floor / floor |
| Paraguay | floor | 0.26 [0.15, 0.38] | 0.28 [0.17, 0.41] | 0.26 [0.16, 0.40] | 0.32 [0.22, 0.44] | 0.12 [0.05, 0.23] | floor / floor |
| Peru | floor | 0.30 [0.11, 0.60] | 0.31 [0.12, 0.62] | 0.30 [0.11, 0.61] | 0.35 [0.17, 0.65] | 0.16 [-0.01, 0.45] | floor / floor |
| Spain | floor | 0.14 [0.09, 0.21] | 0.16 [0.10, 0.22] | 0.15 [0.09, 0.22] | 0.19 [0.13, 0.25] | — | floor / floor |

Brechas entre niveles (‰; piso sin Cuba ni Bolivia (13)):

| contraste | estadístico | tasa por nivel (principal) | encogida MV | encogida momentos | PPV único |
|---|---|---|---|---|---|
| core − secondary | mínimo − máximo | 2.47 [1.05, 3.68] | 2.24 [1.13, 3.38] | 2.31 [1.08, 3.52] | 1.70 [0.90, 2.27] |
| core − secondary | diferencia de medias | 2.91 [1.57, 4.18] | 2.66 [1.65, 3.88] | 2.73 [1.62, 4.03] | 2.08 [1.42, 2.78] |
| core − secondary | diferencia de medianas | 2.92 [1.57, 4.22] | 2.66 [1.68, 3.94] | 2.73 [1.63, 4.07] | 2.04 [1.46, 2.81] |
| core − secondary | razón de medias | 4.07 [2.40, 6.98] | 4.05 [2.71, 6.05] | 4.07 [2.58, 6.43] | 3.82 [2.83, 5.05] |
| secondary − floor | mínimo − máximo | 0.53 [0.06, 0.77] | 0.41 [0.03, 0.69] | 0.45 [0.04, 0.73] | 0.19 [-0.07, 0.28] |
| secondary − floor | diferencia de medias | 0.72 [0.38, 1.07] | 0.62 [0.35, 0.99] | 0.66 [0.36, 1.03] | 0.45 [0.26, 0.69] |
| secondary − floor | diferencia de medianas | 0.72 [0.35, 1.09] | 0.64 [0.33, 1.01] | 0.67 [0.34, 1.04] | 0.50 [0.26, 0.76] |
| secondary − floor | razón de medias | 4.19 [2.47, 7.11] | 3.53 [2.23, 6.20] | 3.81 [2.32, 6.74] | 2.56 [1.95, 3.44] |

Brechas entre niveles (‰; piso todos (15)):

| contraste | estadístico | tasa por nivel (principal) | encogida MV | encogida momentos | PPV único |
|---|---|---|---|---|---|
| secondary − floor | mínimo − máximo | 0.53 [0.06, 0.76] | 0.41 [0.03, 0.68] | 0.45 [0.04, 0.73] | 0.19 [-0.07, 0.28] |
| secondary − floor | diferencia de medias | 0.73 [0.39, 1.07] | 0.63 [0.37, 0.99] | 0.66 [0.37, 1.03] | 0.46 [0.28, 0.70] |
| secondary − floor | diferencia de medianas | 0.72 [0.36, 1.09] | 0.64 [0.34, 1.02] | 0.67 [0.35, 1.05] | 0.52 [0.27, 0.77] |
| secondary − floor | razón de medias | 4.31 [2.56, 7.24] | 3.65 [2.35, 6.39] | 3.93 [2.40, 6.88] | 2.68 [2.02, 3.62] |

Qué cambia frente a la corrección principal (tasa por nivel):

- **encogida MV**. Orden núcleo > secundario > piso en la estimación puntual: se mantiene (ρ de Spearman con la principal 1.000). Nivel con la regla de umbrales: ningún país cambia. Diferencia con España: ningún país cambia. Brechas que cambian de signo: ninguna. Brechas cuyo intervalo cambia respecto de cero: ninguna.
- **encogida momentos**. Orden núcleo > secundario > piso en la estimación puntual: se mantiene (ρ de Spearman con la principal 1.000). Nivel con la regla de umbrales: ningún país cambia. Diferencia con España: ningún país cambia. Brechas que cambian de signo: ninguna. Brechas cuyo intervalo cambia respecto de cero: ninguna.

