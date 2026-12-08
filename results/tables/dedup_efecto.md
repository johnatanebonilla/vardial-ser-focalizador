# Efecto de la deduplicación en la tasa del clasificador por país (colección de 21 países)

Recalculado el 8 dic. 2026 con `07_agregar.py` con y sin deduplicación (`07i_dedup_efecto.py`), porque las tablas del 22 oct. 2026 que usaba `06f_cifras_paper.py` no se conservaron. La corrida con deduplicación reproduce los hablantes y los tuits tras el tope de `tasas_pais.csv`.

La tasa esperada es la tasa tras el tope de 10 tuits por hablante en esperanza sobre el sorteo del tope, así que la diferencia no lleva ruido de muestreo.

| cifra | valor |
|---|---|
| países | 21 |
| cambio máximo de la tasa esperada por país (‰) | 0.10 (honduras) |
| cambio mediano de la tasa esperada (‰) | 0.005 |
| ρ de Spearman entre países, tasa esperada con y sin deduplicación | 0.996 |
| cambio máximo con un solo sorteo del tope en cada condición (‰) | 0.16 (costa_rica) |
| diferencia máxima entre dos sorteos del tope con deduplicación, tabla publicada frente a esta corrida (‰) | 0.11 (colombia) |

| país | esperada con dedup. | esperada sin dedup. | diferencia |
|---|---|---|---|
| argentina | 0.745 | 0.743 | +0.002 |
| bolivia | 0.685 | 0.652 | +0.033 |
| chile | 0.574 | 0.584 | -0.009 |
| colombia | 8.205 | 8.179 | +0.025 |
| costa_rica | 0.706 | 0.666 | +0.040 |
| cuba | 1.119 | 1.116 | +0.002 |
| ecuador | 1.471 | 1.468 | +0.003 |
| el_salvador | 0.638 | 0.623 | +0.015 |
| guatemala | 0.699 | 0.695 | +0.004 |
| honduras | 0.742 | 0.839 | -0.097 |
| mexico | 0.551 | 0.546 | +0.005 |
| nicaragua | 0.631 | 0.642 | -0.011 |
| panama | 4.872 | 4.876 | -0.003 |
| paraguay | 0.515 | 0.514 | +0.000 |
| peru | 0.495 | 0.495 | +0.000 |
| puerto_rico | 1.058 | 1.054 | +0.004 |
| republica_dominicana | 1.609 | 1.633 | -0.024 |
| spain | 0.393 | 0.391 | +0.002 |
| uruguay | 0.738 | 0.738 | +0.000 |
| usa | 1.485 | 1.477 | +0.008 |
| venezuela | 5.730 | 5.738 | -0.008 |
