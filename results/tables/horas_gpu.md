# Horas de GPU (reconstruidas de los logs de Slurm)

| etapa | tareas con tiempo | horas de GPU |
|---|---|---|
| spaCy sobre las formas ambiguas de ser | 41 | 17.0 |
| anotación con modelos abiertos (vLLM) | 22 | 5.8 |
| clasificación del corpus (v2 y modelo completo) | 52 | 5.7 |
| entrenamiento (RoBERTuito, BETO, LOCO, ablación) | 33 | 1.3 |
| **total (cota inferior)** | 148 | **30** |

Nodos del clúster universitario (A100, L40 y H100). No incluye colas, arranque, carga de modelos ni reintentos sin log; la cifra exacta sale de sacct en lustre.
