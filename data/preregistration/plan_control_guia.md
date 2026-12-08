# Plan del control de la guía (VarDial 2027)

Escrito el 21 nov. 2026, antes de correr ninguna anotación con la guía de control. Si algo se desvía, se anota al final con fecha.

## Pregunta
En noviembre, la guía revisada acercó a cada familia de modelos a las etiquetas de las dos lingüistas. Pero entre la anotación de octubre y la de noviembre cambiaron a la vez la guía, el modelo de Claude, el formato de entrada y la regla de voto. Este control aísla un solo factor, la prueba de eliminación (sección G5 de la guía revisada).

## Condiciones
| | Guía revisada (ya corrida) | Control (nuevo) |
|---|---|---|
| Texto de sistema | `b_prereg/sistema_v3_congelado.txt` | `e_guia_control/sistema_control.txt` |
| Prueba de eliminación | sección G5 (cinco pasos, seis ejemplos) y campo `prueba` en la salida | ausente; la definición de SF lleva la frase del protocolo anterior («Si se quita, la oración conserva el sentido») |
| Etiquetas, aclaraciones, orden de decisión | iguales | iguales |
| Entrada | bloques de 10 tuits, `bloques_v3_ajuste.jsonl` y `bloques_v3_sellado.jsonl` | los mismos archivos |
| Modelos | claude-opus-5-5 (agente de Claude Code), gemma-4-31B-it, Mistral-Medium-3.5-128B, sin razonamiento, temperatura 0, semilla 42 | los mismos |
| Consenso | mayoría de tres | mayoría de tres |

Las diferencias exactas entre los dos textos están en `diferencias.txt` (18 líneas quitadas, 6 cambiadas), generadas por `00_armar_control.py`. Hash del texto de control: f3af678dd29270b403af03f00fe42b159cfe16cc34e8ed6bd05bd80cf8c7241f.

El agente de Claude se lanza fijado en el modelo opus, y debe informar de su identificador. Si no es `claude-opus-5-5`, la condición de Claude se declara no comparable y se informa solo de Gemma y Mistral.

## Datos
Los 200 tuits de la auditoría humana, con la partición sorteada el 19 nov. (`b_prereg/ids_ajuste.txt` e `ids_sellado.txt`).
- **Sellados (100):** la guía revisada se corrió en ellos una sola vez, ya congelada. Son el conjunto principal.
- **Ajuste (100):** la guía revisada se ajustó con ellos, así que la comparación ahí favorece a la guía revisada. Se informa como secundaria, y también el conjunto de los 200.

## Métricas
- **Principal:** κ de Cohen de cinco clases (EC, SH, SF, COP, NINGUNA) frente a las etiquetas humanas, por familia y para el consenso, en los 100 sellados. Diferencia pareada entre guía revisada y control, con bootstrap pareado de 10.000 réplicas (semilla 1) e IC del 95 %.
- **Secundarias:** precisión y exhaustividad de SF del consenso y de cada familia (Wilson); número de SF unánimes y cuántos confirman las lingüistas; todo ello también en los 100 de ajuste y en los 200.

## Reglas
- Una sola corrida por modelo y parte. Sin rondas de ajuste del texto de control.
- Se publica el resultado, salga como salga.
- **Lectura acordada de antemano:**
  - Si el IC de la diferencia de κ de una familia en los sellados excluye el cero, la prueba de eliminación tiene un efecto propio en esa familia.
  - Si lo incluye en las tres, el paper dirá que la mejora de noviembre se debe al conjunto del protocolo y no a la prueba.

## Desviaciones
(ninguna por ahora)

## Resultado (21 nov. 2026, corrida única)
Detalle en `resultados_control_guia.md`. Los dos agentes de Claude informaron `claude-opus-5-5`. El script reproduce primero los κ publicados de la guía revisada en los sellados (.554, .388, .182 y .477).

κ de cinco clases frente a las etiquetas humanas, 100 tuits sellados:

| anotador | sin la prueba | con la prueba | diferencia [IC 95 %] |
|---|---|---|---|
| Claude | .499 | .554 | +.055 [−.032, +.142] |
| Gemma | .220 | .388 | +.167 [+.030, +.307] |
| Mistral | .095 | .182 | +.087 [−.014, +.186] |
| consenso (mayoría de tres) | .272 | .477 | +.205 [+.089, +.320] |

- Según la lectura acordada, la prueba de eliminación tiene efecto propio en Gemma y en el consenso. En Claude y Mistral la diferencia va en el mismo sentido, pero el intervalo incluye el cero.
- Precisión de SF del consenso en los sellados: 18/52 sin la prueba y 17/33 con ella. La exhaustividad casi no cambia (18/21 y 17/21).
- En los 200 tuits, el consenso pasa de .204 a .379 (+.175 [+.098, +.252]).
- No hubo respuestas no válidas.
