## Tarea 5. Auditoría: confirmación, falsos negativos y κ

Tasa = tuits que la anotadora etiqueta SF / tuits del grupo; Wilson 95 %. Nivel del país como en main.tex:216.

| grupo | nivel | k/n | tasa [Wilson 95 %] |
|---|---|---|---|
| SF unánime: confirmación (PPV) | core | 9/13 | 0.69 [0.42, 0.87] |
| SF unánime: confirmación (PPV) | secondary | 7/10 | 0.70 [0.40, 0.89] |
| SF unánime: confirmación (PPV) | floor | 8/27 | 0.30 [0.16, 0.48] |
| SF unánime: confirmación (PPV) | total | 24/50 | 0.48 [0.35, 0.61] |
| Disputado, consenso SF: confirmación (PPV) | core | 3/4 | 0.75 [0.30, 0.95] |
| Disputado, consenso SF: confirmación (PPV) | secondary | 1/4 | 0.25 [0.05, 0.70] |
| Disputado, consenso SF: confirmación (PPV) | floor | 3/10 | 0.30 [0.11, 0.60] |
| Disputado, consenso SF: confirmación (PPV) | total | 7/18 | 0.39 [0.20, 0.61] |
| Disputado, consenso no SF: falsos negativos (1 − NPV) | core | 0/3 | 0.00 [0.00, 0.56] |
| Disputado, consenso no SF: falsos negativos (1 − NPV) | secondary | 1/10 | 0.10 [0.02, 0.40] |
| Disputado, consenso no SF: falsos negativos (1 − NPV) | floor | 6/69 | 0.09 [0.04, 0.18] |
| Disputado, consenso no SF: falsos negativos (1 − NPV) | total | 7/82 | 0.09 [0.04, 0.17] |
| Disputado, todos: SF humano | core | 3/7 | 0.43 [0.16, 0.75] |
| Disputado, todos: SF humano | secondary | 2/14 | 0.14 [0.04, 0.40] |
| Disputado, todos: SF humano | floor | 9/79 | 0.11 [0.06, 0.20] |
| Disputado, todos: SF humano | total | 14/100 | 0.14 [0.09, 0.22] |
| E0 no SF de consenso: falsos negativos (1 − NPV) | core | 1/2 | 0.50 [0.09, 0.91] |
| E0 no SF de consenso: falsos negativos (1 − NPV) | secondary | 1/7 | 0.14 [0.03, 0.51] |
| E0 no SF de consenso: falsos negativos (1 − NPV) | floor | 2/41 | 0.05 [0.01, 0.16] |
| E0 no SF de consenso: falsos negativos (1 − NPV) | total | 4/50 | 0.08 [0.03, 0.19] |

En los disputados la anotadora coincide con Claude en 82% (82/100).

κ de Cohen, cinco clases (COP, EC, SF, SH, NONE = SIN_SER, OTRA_LENGUA, empates y erratas), los 200 tuits; IC bootstrap estratificado por grupo:

| anotador | κ 5 clases | κ SF binario | acuerdo |
|---|---|---|---|
| Claude | 0.47 [0.35, 0.58] | 0.44 [0.29, 0.57] | 0.73 |
| Gemma | 0.08 [0.01, 0.15] | 0.05 [-0.02, 0.13] | 0.35 |
| Mistral | 0.03 [-0.03, 0.09] | 0.05 [-0.02, 0.13] | 0.27 |
| consenso | 0.44 [0.33, 0.54] | 0.41 [0.27, 0.54] | 0.70 |

