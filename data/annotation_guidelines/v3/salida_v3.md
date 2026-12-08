# SALIDA
Recibirás 10 tuits, cada uno con su id. Clasifica cada tuit por separado, según la guía y el protocolo v3 (orden EC → SH → SF → COP y prueba G5 para SF). No uses el país ni los otros tuits para decidir.
Para cada tuit con una forma de *ser* tras un verbo, escribe en `prueba` la oración que queda al borrar esa forma de *ser* y la función de X respecto de V (complemento, atributo, adjunto o «ninguna»). La etiqueta SF solo es posible si la prueba da una sola oración gramatical y X tiene una función de V. Si no hace falta la prueba, deja `prueba` vacía.
Responde SOLO con un arreglo JSON de 10 objetos, en el mismo orden y sin texto adicional:
[{"id": "...", "prueba": "oración sin ser; función de X", "etiqueta": "EC|SH|SF|COP|SIN_SER|ERRATA|OTRA_LENGUA", "nota": "vacío o DUDA: motivo"}]
