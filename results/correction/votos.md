## Tarea 10. Patrones de voto SF de las tres familias

Patrón en el orden Claude, Gemma, Mistral (S = voto SF, N = otra etiqueta, ? = voto de Claude que no se puede reconstruir). Los votos de Gemma y de Mistral son registros originales en toda la muestra. El de Claude es un registro original solo en los 200 tuits auditados, y en el resto está reconstruido a partir de la etiqueta final, el tipo de decisión y la regla de envío a revisores (cabecera de `10_votos.py`).

### Origen del voto de Claude

| origen | filas | voto S | voto N | en la auditoría | coincide con el registro |
|---|---|---|---|---|---|
| tipo_sf | 1,648 | 1,529 | 119 | 68 | 68/68 |
| sin_revision | 12,584 | 0 | 12,584 | 46 | 46/46 |
| revisada_GM | 1,028 | 0 | 1,028 | 76 | 76/76 |
| revisada_solo | 20 | 20 | 0 | 1 | 1/1 |
| desconocido | 1,988 | 0 | 0 | 9 | — |

El voto reconstruido coincide con el registro en 191 de los 191 tuits auditados en los que se puede reconstruir (9 auditados quedan sin reconstruir: 5 excluidos del oro y el resto revisados sin motivo deducible). Desconocido en el oro: 790 filas; fuera del oro: 1,198.

### Patrones en la muestra y en el conjunto de referencia

*SF final*: filas del patrón con etiqueta final SF de consenso (total 1,648). *cuota*: parte del SF final que viene del patrón. *SF / oro*: parte de las filas del patrón en el oro que acaban SF.

| patrón | lectura | muestra (17.268) | oro (16.070) | excluidas | SF final | cuota del SF final | SF / oro |
|---|---|---|---|---|---|---|---|
| SSS | SF unánime | 1,287 | 1,287 | 0 | 1,287 | 0.781 | 1.00 |
| SSN | Claude y Gemma | 73 | 73 | 0 | 73 | 0.044 | 1.00 |
| SNS | Claude y Mistral | 81 | 81 | 0 | 81 | 0.049 | 1.00 |
| SNN | solo Claude | 108 | 108 | 0 | 88 | 0.053 | 0.81 |
| NSS | Gemma y Mistral | 1,134 | 1,134 | 0 | 106 | 0.064 | 0.09 |
| NSN | solo Gemma | 150 | 150 | 0 | 7 | 0.004 | 0.05 |
| NNS | solo Mistral | 861 | 861 | 0 | 3 | 0.002 | 0.00 |
| NNN | ningún voto SF | 11,586 | 11,586 | 0 | 3 | 0.002 | 0.00 |
| ?SS | Gemma y Mistral, Claude desconocido | 289 | 0 | 289 | 0 | 0.000 | 0.00 |
| ?SN | Gemma, Claude desconocido | 286 | 187 | 99 | 0 | 0.000 | 0.00 |
| ?NS | Mistral, Claude desconocido | 324 | 167 | 157 | 0 | 0.000 | 0.00 |
| ?NN | ni Gemma ni Mistral, Claude desconocido | 1,089 | 436 | 653 | 0 | 0.000 | 0.00 |
| total | | 17,268 | 16,070 | 1,198 | 1,648 | 1.000 | |

SF final por número de votos SF de las tres familias: 3 votos 1,287 (78.1%), 2 votos 260 (15.8%), 1 votos 98 (5.9%), 0 votos 3 (0.2%). Por tipo de decisión: unanime 1,287, revisores_5 361. De los 1,287 SF unánimes del oro, 1,286 están en los estratos E0–S3 (las celdas U de la auditoría) y el resto en otro estrato.

### Patrones en los 200 tuits auditados (los tres votos son registros originales)

*humano SF*: tuits del patrón que los lingüistas etiquetan SF, con Wilson 95 %.

| patrón | lectura | auditados | consenso SF | humano SF | núcleo | secundario | piso |
|---|---|---|---|---|---|---|---|
| SSS | SF unánime | 50 | 50 | 24/50 = 0.48 [0.35, 0.61] | 9/13 | 7/10 | 8/27 |
| SSN | Claude y Gemma | 0 | 0 | — | 0/0 | 0/0 | 0/0 |
| SNS | Claude y Mistral | 0 | 0 | — | 0/0 | 0/0 | 0/0 |
| SNN | solo Claude | 9 | 8 | 5/9 = 0.56 [0.27, 0.81] | 3/4 | 1/3 | 1/2 |
| NSS | Gemma y Mistral | 91 | 10 | 9/91 = 0.10 [0.05, 0.18] | 0/3 | 1/11 | 8/77 |
| NSN | solo Gemma | 0 | 0 | — | 0/0 | 0/0 | 0/0 |
| NNS | solo Mistral | 0 | 0 | — | 0/0 | 0/0 | 0/0 |
| NNN | ningún voto SF | 50 | 0 | 4/50 = 0.08 [0.03, 0.19] | 1/2 | 1/7 | 2/41 |
| total | | 200 | 68 | 42/200 | 13/22 | 10/31 | 19/147 |

Comprobación de la reconstrucción en la auditoría (origen × voto reconstruido y registro):

| origen        |   ('?', 'registro N') |   ('N', 'registro N') |   ('S', 'registro S') |
|:--------------|----------------------:|----------------------:|----------------------:|
| desconocido   |                     9 |                     0 |                     0 |
| revisada_GM   |                     0 |                    76 |                     0 |
| revisada_solo |                     0 |                     0 |                     1 |
| sin_revision  |                     0 |                    46 |                     0 |
| tipo_sf       |                     0 |                    10 |                    58 |

SF final por patrón y tipo de decisión:

| patron   |   revisores_5 |   unanime |
|:---------|--------------:|----------:|
| SSS      |             0 |      1287 |
| SSN      |            73 |         0 |
| SNS      |            81 |         0 |
| SNN      |            88 |         0 |
| NSS      |           106 |         0 |
| NSN      |             7 |         0 |
| NNS      |             3 |         0 |
| NNN      |             3 |         0 |

