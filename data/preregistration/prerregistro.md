# Prerregistro de la opción b (VarDial 2027), 19 nov. 2026

Se escribe antes de correr ninguna anotación con la guía v3. No se cambia después; si algo se desvía, se anota al final con fecha.

## Datos
- Son los 200 tuits de la auditoría humana (`human_audit_labels.csv`). La anotadora es la misma del artículo A y siguió las instrucciones del artículo A (`guía_categorización.txt`, `protocolo_anotacion_ciega.md`, `protocolo_anotacion_v2.md`).
- **Sorteo** (`01_split.py`): 100 de ajuste y 100 sellados, estratificado por grupo de auditoría × (humano = SF), semilla 20261120.
  - `ids_ajuste.txt`, sha256 be88ec63e2ae5e4611a124dfed74d2c0c52ef9ae054e98f50fd03072c112a8ba
  - `ids_sellado.txt`, sha256 4c33872df34d6bcb80ac3e0628037bab86d8c3d84259ba8d32e84440c68aa7ca

## Anotadores y entrada
- Claude (agentes de Claude Code), gemma-4-31B-it y Mistral-Medium-3.5-128B, todos sin razonamiento. Los modelos abiertos corren con temperatura 0 y semilla 42.
- **Entrada:** la misma para los tres. El sistema es `sistema_v3.txt` (guía + protocolo v3 + salida). El mensaje es un bloque de 10 tuits barajados (semilla 7), con id y texto.
- **Consenso v3:** mayoría de 3. Si no hay mayoría, la etiqueta es «sin mayoría».

## Métrica principal
- Es el κ de Cohen de cinco clases entre el consenso y la anotadora, sobre los 100 sellados.
- Las clases son EC, SH, SF, COP y NINGUNA. NINGUNA reúne SIN_SER, ERRATA, OTRA_LENGUA, DUDOSO y «sin mayoría».
- Se compara el consenso v3 con el consenso anterior (columna `consensus`) sobre los mismos 100, con bootstrap pareado (10.000 réplicas, semilla 1) e IC 95 % de la diferencia.

## Métricas secundarias (sellados)
- κ de cada anotador frente a la anotadora.
- Precisión y exhaustividad de SF del consenso, con IC de Wilson.
- Confirmación de los SF unánimes, es decir, la proporción de tuits con SF de los tres anotadores que la anotadora etiqueta SF.

## Rondas
- **R0:** la guía v3 tal como está (`sistema_v3.txt`, sha256 016668dd969314c0cbc0b2443e96fbd04b456e5d1795c3c368b9eb8d7e06642c) sobre los 100 de ajuste.
- **R1:** como máximo una ronda más sobre los mismos 100. Solo puede corregir reglas de la guía a la vista de errores sistemáticos de R0, nunca ejemplos copiados de tuits concretos del ajuste.
- **Congelación:** tras R1 (o tras R0, si no hace falta R1) se congela la guía v3 y se registra su sha256.
- **Sellado:** se corre una sola vez con la guía congelada.

## Qué se informa
- El resultado del sellado, sea cual sea: los κ con sus IC y la diferencia pareada, también si es nula o negativa.
- No se hace ninguna ronda más después del sellado.
- No se reetiqueta el gold de 17.268 tuits antes del envío (la opción c queda como trabajo futuro).
- Lo que se espera: con n = 100, el IC del κ mide unos ±0,15, así que solo una diferencia de unos 0,10 o más será visible.

## Desviaciones
- 19 nov., R1 (permitida): tras R0, G5 gana el punto 4 (verbo completo o predicación nueva → COP) y la salida pide el campo `prueba` (oración sin *ser* y función de X). Son cambios de regla y de formato, sin ejemplos del ajuste. Motivo: en R0, Gemma y Mistral dieron SF en 27 y 45 tuits que la anotadora etiqueta COP.
- 19 nov., congelación tras R1, como manda el prerregistro: `sistema_v3.txt` sha256 53a6713168492a35ad7b71a7a6cd241c0e952fb1857d3e7e8266dd56fa1f400c. Ajuste R1: κ consenso 0,279 (R0 0,250; anterior 0,401); Claude 0,457, Gemma 0,157, Mistral 0,042. Se corre el sellado una sola vez.
- Nota sobre los hashes: los de `00_armar_prompts.py` (016668…, a728bc…) se calculan sobre el texto en memoria; el del archivo en disco y en Lustre (53a671…) incluye los saltos de línea de Windows. Son el mismo contenido.
- 19 nov., sellado de Claude: el agente listó (sin abrir ningún archivo) su carpeta temporal tras un error de comillas al escribir el CSV. No vio etiquetas; se deja constancia.

## Resultado del sellado (19 nov., corrida única con la guía congelada)
Detalle en `eval_sellado_FINAL.md`. κ de cinco clases frente a la anotadora, n = 100:

| anotador | guía v3 | antes |
|---|---|---|
| Claude | 0,554 | 0,450 |
| Gemma | 0,388 | 0,111 |
| Mistral | 0,182 | 0,089 |
| consenso | 0,477 | 0,479 |

- La diferencia pareada del consenso es −0,003, con IC 95 % [−0,143, +0,142]. Es la métrica principal, y es nula.
- La guía v3 mejora a cada anotador por separado, sobre todo a Gemma. El consenso no cambia.
- El SF unánime confirmado por la anotadora pasa de 12/25 a 10/15: con la guía v3 hay menos SF unánimes, y una mayor parte de ellos se confirma.
- Se informa tal cual. No hay más rondas.
