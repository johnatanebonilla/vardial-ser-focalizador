# Codificaciones con tres modelos (19 nov. 2026)

Misma entrada para los tres: guía + protocolo v3 + tarea (`sistema_<tarea>.txt`), bloques de 10 tuits barajados.
Claude: claude-opus-5-5 como agente ciego de Claude Code. Gemma: gemma-4-31B-it. Mistral: Mistral-Medium-3.5-128B
(los dos con vLLM, sin razonamiento, temperatura 0, semilla 42).

## tipologia (n = 150)

|                  |   claude |   gemma |   mistral |   mayoria |   % mayoría |
|:-----------------|---------:|--------:|----------:|----------:|------------:|
| YUXTAPOSICION    |       59 |      44 |        47 |        50 |          33 |
| SIN_MAYORIA      |        0 |       0 |         0 |        42 |          28 |
| SF_REAL          |        0 |      35 |        23 |        14 |           9 |
| OTRA_SER         |       12 |      16 |        31 |        12 |           8 |
| ERRATA           |       19 |      15 |        16 |        11 |           7 |
| HOMOGRAFIA       |       25 |       5 |         7 |         7 |           5 |
| ERROR            |        0 |      23 |        15 |         6 |           4 |
| SUJETO_CON_VERBO |       27 |       7 |         4 |         6 |           4 |
| DUDOSO           |        4 |       3 |         0 |         1 |           1 |
| IR_U_OTRO        |        4 |       2 |         5 |         1 |           1 |
| OTRA_LENGUA      |        0 |       0 |         2 |         0 |           0 |

κ de Fleiss (3 modelos) = 0.29. Pares (Cohen): claude–gemma 0.32; claude–mistral 0.22; gemma–mistral 0.36. Unánimes: 39 de 150.

## espana (n = 61)

|                     |   claude |   gemma |   mistral |   mayoria |   % mayoría |
|:--------------------|---------:|--------:|----------:|----------:|------------:|
| SF_SIN_MARCA        |       28 |      43 |        39 |        38 |          62 |
| SIN_MAYORIA         |        0 |       0 |         0 |         7 |          11 |
| NO_SF               |       14 |      11 |         6 |         6 |          10 |
| SF_MARCA_PENINSULAR |       10 |       1 |        10 |         6 |          10 |
| SF_MARCA_AMERICANA  |        5 |       4 |         5 |         4 |           7 |
| ERROR               |        0 |       2 |         1 |         0 |           0 |
| DUDOSO              |        4 |       0 |         0 |         0 |           0 |

κ de Fleiss (3 modelos) = 0.23. Pares (Cohen): claude–gemma 0.27; claude–mistral 0.19; gemma–mistral 0.28. Unánimes: 23 de 61.

SF por mayoría: 48 de 61 (79 %, Wilson [67, 87]).
