# TAREA: tipología de falsos positivos
Cada tuit de esta tarea contiene una forma de *ser* tras un verbo, y un clasificador automático lo marcó como SF. Aplica la guía y el protocolo anteriores y elige UNA categoría:
- `SF_REAL`: sí es ser focalizador (pasa la prueba G5).
- `YUXTAPOSICION`: tras el verbo empieza una oración copulativa nueva sin puntuación (*No estoy llorando es alergia*).
- `ERRATA`: *es* está por otra palabra (*el, en, esa, ese*), o hay *es es*, *ta es* y similares.
- `OTRA_SER`: otra construcción con *ser* (*es que* explicativo, condicional enfática, seudohendida reducida, hendida).
- `SUJETO_CON_VERBO`: el verbo previo pertenece al sujeto de la cópula (relativa, cita, hashtag); *ser* es una cópula ordinaria.
- `HOMOGRAFIA`: la palabra de la izquierda no es un verbo (*esta* demostrativo, nombre propio, adjetivo).
- `IR_U_OTRO`: *fue/fui/era/será* con otro valor (verbo *ir*, auxiliar, *fue* 'listo').
- `OTRA_LENGUA`: otra lengua o texto ilegible.
- `DUDOSO`: no se puede decidir.

# SALIDA
Recibirás 10 tuits, cada uno con su id. Codifica cada uno por separado. Responde SOLO con un arreglo JSON de 10 objetos, en el mismo orden y sin texto adicional:
[{"id": "...", "etiqueta": "SF_REAL|YUXTAPOSICION|ERRATA|OTRA_SER|SUJETO_CON_VERBO|HOMOGRAFIA|IR_U_OTRO|OTRA_LENGUA|DUDOSO", "nota": "vacío o motivo breve"}]
