# Auditoría humana fuera de Colombia

Etiquetados: 200 de 200.

## Acuerdo humano–consenso final

- Global: acuerdo 0.753, κ = 0.482 (n = 186).
- SF binario: κ = 0.477.
- disputado: acuerdo 0.815 (n = 92).
- no_sf_consenso_E0: acuerdo 0.837 (n = 49).
- sf_consenso: acuerdo 0.533 (n = 45).

Matriz (filas: humana; columnas: consenso):

| humana   |   COP |   EC |   SF |   SH |
|:---------|------:|-----:|-----:|-----:|
| COP      |   103 |    1 |   27 |    1 |
| EC       |     0 |    4 |    1 |    0 |
| SF       |    10 |    0 |   31 |    0 |
| SH       |     5 |    0 |    1 |    2 |

## Disputados: ¿con quién coincide la persona?

- Coincide con Claude en el 82 %; con Gemma o Mistral en el 12 %.
- La persona ve SF en el 14 % de los disputados (Claude en el 9 %; Gemma y Mistral en el 91 %).

## Precisión de los grupos de consenso

- SF de consenso: la persona confirma SF en el 48 % (n = 50).
- No SF de consenso (estrato E0): la persona confirma no SF en el 92 % (n = 50).

## Modelos frente a la referencia humana (lote estratificado, sin ponderar)

| modelo         |   n |   P_SF |   R_SF |   F1_SF |
|:---------------|----:|-------:|-------:|--------:|
| v2             | 132 |  0.224 |   0.96 |   0.364 |
| hisp (seed 42) | 132 |  0.457 |   0.84 |   0.592 |

## Por nivel de país

| grupo | nivel | n | humana SF | consenso SF |
|---|---|---|---|---|
| disputado | core | 7 | 3 | 4 |
| disputado | floor | 79 | 9 | 10 |
| disputado | secondary | 14 | 2 | 4 |
| no_sf_consenso_E0 | core | 2 | 1 | 0 |
| no_sf_consenso_E0 | floor | 41 | 2 | 0 |
| no_sf_consenso_E0 | secondary | 7 | 1 | 0 |
| sf_consenso | core | 13 | 9 | 13 |
| sf_consenso | floor | 27 | 8 | 27 |
| sf_consenso | secondary | 10 | 7 | 10 |

## Notas de la anotadora

- Tuits con nota: 0; mencionan errata: 0.

| id | grupo | humana | consenso | nota |
|---|---|---|---|---|

## Relectura a ciegas de Claude frente a la anotadora

- Acuerdo 0.774, κ = 0.515 (n = 186).
- SF de consenso: la anotadora confirma 24 de 44; la relectura de Claude, 29; coinciden en 33.

