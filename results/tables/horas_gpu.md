# Horas de GPU (reconstruidas de los logs de Slurm)

| etapa | tareas con tiempo | horas de GPU |
|---|---|---|
| spaCy sobre las formas ambiguas de ser | 41 | 17.0 |
| anotación con modelos abiertos (vLLM) | 22 | 5.8 |
| clasificación del corpus (v2 y modelo completo) | 52 | 5.7 |
| entrenamiento (RoBERTuito, BETO, LOCO, ablación) | 33 | 1.3 |
| **total (cota inferior)** | 148 | **30** |

Nodos del clúster universitario (A100, L40 y H100). No incluye colas, arranque, carga de modelos ni reintentos sin log; la cifra exacta sale de sacct en lustre.

## Control de la guía (21 nov. 2026)

Cuatro tareas de los modelos abiertos (dos modelos, dos partes). Salida de `sacct -j 1678929,1678930,1678931,1678932 -X -o JobID,ElapsedRaw,AllocTRES` del 21 nov. 2026, añadida a mano (no la escribe `11_horas_gpu.py`).

| tarea | segundos | GPU | GPU-segundos |
|---|---|---|---|
| 1678929 | 358 | 1 (H100) | 358 |
| 1678930 | 340 | 2 (H100) | 680 |
| 1678931 | 272 | 1 (A100) | 272 |
| 1678932 | 337 | 2 (A100) | 674 |
| **total** | 1307 | | **1984** |

1984 GPU-segundos son 0,55 horas de GPU.
