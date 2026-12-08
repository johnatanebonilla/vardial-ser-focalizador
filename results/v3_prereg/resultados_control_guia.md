# Control de la guía: con y sin la prueba de eliminación

Según `plan_control_guia.md` (21 nov. 2026). κ de Cohen de cinco clases frente a las etiquetas de las dos lingüistas; diferencia = guía revisada − control, bootstrap pareado de 10.000 réplicas. P y R de SF como aciertos/predichos y aciertos/SF humanos.

## Sellados (principal) (n = 100, SF humanos = 21)

| anotador | κ control | κ guía revisada | diferencia [IC 95 %] | SF control (P; R) | SF revisada (P; R) |
|---|---|---|---|---|---|
| claude | 0.499 | 0.554 | +0.055 [-0.032, +0.142] | 13/28; 13/21 | 12/20; 12/21 |
| gemma | 0.220 | 0.388 | +0.167 [+0.030, +0.307] | 17/49; 17/21 | 18/46; 18/21 |
| mistral | 0.095 | 0.182 | +0.087 [-0.014, +0.186] | 19/74; 19/21 | 16/48; 16/21 |
| consenso | 0.272 | 0.477 | +0.205 [+0.089, +0.320] | 18/52; 18/21 | 17/33; 17/21 |

SF unánimes confirmados por las lingüistas: control 12/19; guía revisada 10/15.
Etiquetas ERRATA: claude control 10, revisada 10; gemma control 3, revisada 7; mistral control 3, revisada 11.
Respuestas no válidas (ERROR): claude control 0, revisada 0; gemma control 0, revisada 0; mistral control 0, revisada 0.

## Ajuste (n = 100, SF humanos = 21)

| anotador | κ control | κ guía revisada | diferencia [IC 95 %] | SF control (P; R) | SF revisada (P; R) |
|---|---|---|---|---|---|
| claude | 0.371 | 0.457 | +0.086 [-0.038, +0.211] | 16/32; 16/21 | 16/28; 16/21 |
| gemma | 0.096 | 0.157 | +0.061 [-0.022, +0.146] | 12/53; 12/21 | 11/43; 11/21 |
| mistral | 0.002 | 0.042 | +0.040 [-0.071, +0.150] | 16/73; 16/21 | 10/40; 10/21 |
| consenso | 0.131 | 0.279 | +0.148 [+0.052, +0.250] | 14/54; 14/21 | 12/30; 12/21 |

SF unánimes confirmados por las lingüistas: control 11/23; guía revisada 8/15.
Etiquetas ERRATA: claude control 7, revisada 10; gemma control 2, revisada 6; mistral control 3, revisada 10.
Respuestas no válidas (ERROR): claude control 0, revisada 0; gemma control 0, revisada 0; mistral control 0, revisada 0.

## Los 200 (n = 200, SF humanos = 42)

| anotador | κ control | κ guía revisada | diferencia [IC 95 %] | SF control (P; R) | SF revisada (P; R) |
|---|---|---|---|---|---|
| claude | 0.437 | 0.505 | +0.068 [-0.008, +0.146] | 29/60; 29/42 | 28/48; 28/42 |
| gemma | 0.159 | 0.277 | +0.118 [+0.037, +0.200] | 29/102; 29/42 | 29/89; 29/42 |
| mistral | 0.048 | 0.113 | +0.065 [-0.011, +0.139] | 35/147; 35/42 | 26/88; 26/42 |
| consenso | 0.204 | 0.379 | +0.175 [+0.098, +0.252] | 32/106; 32/42 | 29/63; 29/42 |

SF unánimes confirmados por las lingüistas: control 23/42; guía revisada 18/30.
Etiquetas ERRATA: claude control 17, revisada 20; gemma control 5, revisada 13; mistral control 6, revisada 21.
Respuestas no válidas (ERROR): claude control 0, revisada 0; gemma control 0, revisada 0; mistral control 0, revisada 0.

