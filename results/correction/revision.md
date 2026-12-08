# Final revision: checks on existing files (8 Dec. 2026)

## A. Gaps between levels without the zero assumption in S4 and C0

The replicates reproduce the differences from Spain of `tabla_paises.csv` (Venezuela and Panama, independent draw).

| S4 and C0 | contrast | statistic | median | 95% interval | share of replicates above zero |
|---|---|---|---|---|---|
| cero | core − secondary | minmax | 2.42 | [1.05, 3.68] | 1.000 |
| cero | core − secondary | medias | 2.93 | [1.57, 4.18] | 1.000 |
| cero | secondary − floor | minmax | 0.42 | [0.06, 0.77] | 0.991 |
| cero | secondary − floor | medias | 0.73 | [0.38, 1.07] | 1.000 |
| jeffreys_comun | core − secondary | minmax | 2.41 | [1.03, 3.66] | 1.000 |
| jeffreys_comun | core − secondary | medias | 2.93 | [1.58, 4.18] | 1.000 |
| jeffreys_comun | secondary − floor | minmax | 0.41 | [0.04, 0.76] | 0.986 |
| jeffreys_comun | secondary − floor | medias | 0.73 | [0.37, 1.07] | 1.000 |
| jeffreys_pais | core − secondary | minmax | 2.10 | [0.11, 3.80] | 0.982 |
| jeffreys_pais | core − secondary | medias | 2.91 | [1.36, 4.59] | 1.000 |
| jeffreys_pais | secondary − floor | minmax | -0.62 | [-2.27, 0.35] | 0.108 |
| jeffreys_pais | secondary − floor | medias | 0.70 | [0.11, 1.54] | 0.991 |

- Above Spain, cero: 14 (venezuela, panama, republica_dominicana, ecuador, usa, puerto_rico, argentina, honduras, uruguay, costa_rica, guatemala, chile, nicaragua, paraguay).
- Above Spain, jeffreys_comun: 12 (venezuela, panama, republica_dominicana, ecuador, usa, puerto_rico, argentina, honduras, uruguay, costa_rica, chile, paraguay).
- Above Spain, jeffreys_pais: 2 (venezuela, panama).
- independent draw, venezuela − republica_dominicana: [1.25, 5.29]
- independent draw, venezuela − ecuador: [1.11, 5.22]
- independent draw, venezuela − usa: [1.24, 5.52]
- independent draw, panama − republica_dominicana: [0.71, 4.56]
- independent draw, panama − ecuador: [0.53, 4.43]
- independent draw, panama − usa: [0.82, 4.57]

## B. Rows of E0-S3 outside the audited cells

Rows of E0-S3 in the reference set outside the cells: 2467; with a single SF vote from Gemma or Mistral: 1251; of these, consensus SF: 10.
By stratum (all rows outside the cells / single-vote rows):
- E0: 727 / 725
- S1: 626 / 186
- S2: 594 / 184
- S3: 520 / 156

### Variant un_voto: 1241 rows receive the share of cell N (4/50)

| country | corrected (main) | variant | 95% interval |
|---|---|---|---|
| venezuela | 4.18 | 4.22 | [2.75, 5.59] |
| panama | 3.53 | 3.57 | [2.24, 4.73] |
| republica_dominicana | 0.94 | 0.99 | [0.57, 1.54] |
| ecuador | 1.06 | 1.10 | [0.63, 1.63] |
| usa | 0.85 | 0.90 | [0.56, 1.22] |
| cuba | 0.23 | 0.23 | [0.08, 0.40] |
| puerto_rico | 0.32 | 0.37 | [0.22, 0.54] |
| argentina | 0.26 | 0.29 | [0.19, 0.42] |
| honduras | 0.21 | 0.25 | [0.16, 0.35] |
| uruguay | 0.32 | 0.38 | [0.24, 0.54] |
| bolivia | 0.12 | 0.16 | [0.09, 0.24] |
| costa_rica | 0.25 | 0.29 | [0.18, 0.41] |
| guatemala | 0.19 | 0.22 | [0.13, 0.31] |
| el_salvador | 0.17 | 0.20 | [0.12, 0.29] |
| chile | 0.20 | 0.22 | [0.14, 0.31] |
| nicaragua | 0.18 | 0.21 | [0.13, 0.30] |
| mexico | 0.16 | 0.20 | [0.12, 0.28] |
| paraguay | 0.26 | 0.28 | [0.17, 0.41] |
| peru | 0.30 | 0.32 | [0.13, 0.65] |
| spain | 0.14 | 0.17 | [0.10, 0.25] |

| S4 and C0 | contrast | statistic | median | 95% interval | share above zero |
|---|---|---|---|---|---|
| B_un_voto | core − secondary | minmax | 2.39 | [1.03, 3.68] | 1.000 |
| B_un_voto | core − secondary | medias | 2.88 | [1.51, 4.19] | 1.000 |
| B_un_voto | secondary − floor | minmax | 0.42 | [0.06, 0.75] | 0.986 |
| B_un_voto | secondary − floor | medias | 0.74 | [0.39, 1.07] | 1.000 |

Point estimates: core 3.57-4.22, secondary 0.90-1.10, floor 0.17-0.38; core − secondary gap 2.47, secondary − floor gap 0.52.
Above Spain: 14 (venezuela, panama, republica_dominicana, ecuador, usa, puerto_rico, argentina, honduras, uruguay, costa_rica, guatemala, chile, nicaragua, paraguay).
Rise of the corrected rate: 0.00 to 0.07 ‰ (median 0.03).

### Variant todas: 2455 rows receive the share of cell N (4/50)

| country | corrected (main) | variant | 95% interval |
|---|---|---|---|
| venezuela | 4.18 | 4.25 | [2.89, 5.57] |
| panama | 3.53 | 3.60 | [2.43, 4.77] |
| republica_dominicana | 0.94 | 1.04 | [0.59, 1.64] |
| ecuador | 1.06 | 1.12 | [0.64, 1.68] |
| usa | 0.85 | 0.93 | [0.58, 1.27] |
| cuba | 0.23 | 0.32 | [0.12, 0.54] |
| puerto_rico | 0.32 | 0.41 | [0.24, 0.61] |
| argentina | 0.26 | 0.32 | [0.19, 0.46] |
| honduras | 0.21 | 0.27 | [0.16, 0.39] |
| uruguay | 0.32 | 0.42 | [0.25, 0.61] |
| bolivia | 0.12 | 0.17 | [0.09, 0.26] |
| costa_rica | 0.25 | 0.31 | [0.19, 0.45] |
| guatemala | 0.19 | 0.24 | [0.15, 0.35] |
| el_salvador | 0.17 | 0.22 | [0.13, 0.32] |
| chile | 0.20 | 0.24 | [0.15, 0.35] |
| nicaragua | 0.18 | 0.23 | [0.14, 0.34] |
| mexico | 0.16 | 0.21 | [0.13, 0.32] |
| paraguay | 0.26 | 0.30 | [0.18, 0.45] |
| peru | 0.30 | 0.34 | [0.14, 0.68] |
| spain | 0.14 | 0.19 | [0.11, 0.29] |

| S4 and C0 | contrast | statistic | median | 95% interval | share above zero |
|---|---|---|---|---|---|
| B_todas | core − secondary | minmax | 2.43 | [1.10, 3.65] | 0.999 |
| B_todas | core − secondary | medias | 2.92 | [1.57, 4.11] | 1.000 |
| B_todas | secondary − floor | minmax | 0.43 | [0.08, 0.76] | 0.988 |
| B_todas | secondary − floor | medias | 0.74 | [0.38, 1.10] | 1.000 |

Point estimates: core 3.60-4.25, secondary 0.93-1.12, floor 0.19-0.42; core − secondary gap 2.49, secondary − floor gap 0.51.
Above Spain: 14 (venezuela, panama, republica_dominicana, ecuador, usa, puerto_rico, argentina, honduras, uruguay, costa_rica, guatemala, chile, nicaragua, paraguay).
Rise of the corrected rate: 0.05 to 0.10 ‰ (median 0.06).

## C. Spain with the confirmation rate of the hand coding

Spanish consensus SF in the reference set: 61 ({'U_floor': 49, 'D_sf': 12}).
- mano_44 (44/61 = 0.72): Spain 0.28 ‰ [0.21, 0.35] (main 0.14); countries above Spain 5 (venezuela, panama, republica_dominicana, ecuador, usa), of them at the floor 0.
- mano_49 (49/61 = 0.80): Spain 0.31 ‰ [0.24, 0.39] (main 0.14); countries above Spain 5 (venezuela, panama, republica_dominicana, ecuador, usa), of them at the floor 0.
- Of the 61, unanimous SF: 49; by cell: {'U_floor': 49, 'D': 12}.

## D. Threshold and base-rate correction of the Colombian model against the human labels

On test_geo outside Colombia (n = 8,146), weighted, against the consensus: no change P 0.49 R 0.88 F1 0.63; threshold 0.990 chosen on the validation set P 0.58 R 0.84 F1 0.69; base-rate correction (EM per country) P 0.65 R 0.82 F1 0.72.
Estimated prior of SF per country (EM): 0.000 to 0.006, against .30 in training.

On the 115 audit tweets of test and test_geo (19 human SF), unweighted:

| Colombian model | accepted / predicted | P | R | F1 |
|---|---|---|---|---|
| base | 18/91 | 0.20 | 0.95 | 0.33 |
| umbral | 16/71 | 0.23 | 0.84 | 0.36 |
| em | 16/52 | 0.31 | 0.84 | 0.45 |

## E. SF precision and recall of each family in the guideline control

| part | annotator | without the test (acc./pred., found/human) | with the test |
|---|---|---|---|
| held-out | claude | 13/28, 13/21 | 12/20, 12/21 |
| held-out | gemma | 17/49, 17/21 | 18/46, 18/21 |
| held-out | mistral | 19/74, 19/21 | 16/48, 16/21 |
| held-out | majority | 18/52, 18/21 | 17/33, 17/21 |
| tuning | claude | 16/32, 16/21 | 16/28, 16/21 |
| tuning | gemma | 12/53, 12/21 | 11/43, 11/21 |
| tuning | mistral | 16/73, 16/21 | 10/40, 10/21 |
| tuning | majority | 14/54, 14/21 | 12/30, 12/21 |

## F. Composition of the audit against the cells it was drawn from

Monte Carlo test of a simple random draw without replacement from the cell (20,000 draws; the statistic is the chi-square distance between the audited counts and their expectation).

| audit group | cell rows | audited | by country, p | by stratum, p | by level, p |
|---|---|---|---|---|---|
| sf_consenso | 1,286 | 50 | 0.98 | 0.04 | 0.92 |
| no_sf_consenso_E0 | 1,076 | 50 | 0.26 | 1.00 | 1.00 |
| disputado | 1,226 | 100 | 1.00 | 0.35 | 0.98 |

Contested cell without the 154 tweets backed by Claude and one open model: 1124 with SF from both open models and 102 with SF from Claude alone; audited 91 and 9.

## G. Audit tweets that contain a form covered by the four clarifications

| form | audit tweets | human and consensus differ | of these, on SF |
|---|---|---|---|
| voseo (sos) | 0 | 0 | 0 |
| es que | 8 | 6 | 4 |
| es por eso que | 0 | 0 | 0 |
| other language (any label) | 0 | 0 | 0 |
| any | 8 | 6 | 4 |
| none | 192 | 54 | 44 |

Labels of the tweets with a form and a disagreement (human / consensus): COP/SF 3, SH/COP 2, SIN_SER/SF 1.

