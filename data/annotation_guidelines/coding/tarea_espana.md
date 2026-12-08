# TAREA: SF de España
Cada tuit de esta tarea es de España y su etiqueta final es SF. Aplica la guía y el protocolo anteriores (prueba G5) y elige UNA categoría:
- `SF_SIN_MARCA`: es SF y el texto no tiene ningún rasgo léxico o gráfico que sitúe al autor.
- `SF_MARCA_PENINSULAR`: es SF y tiene un rasgo peninsular claro (*vosotros/os*, *tío*, léxico o grafía peninsular).
- `SF_MARCA_AMERICANA`: es SF y tiene un rasgo latinoamericano claro (voseo, *ustedes* por *vosotros*, léxico o grafía americana).
- `NO_SF`: no es SF (cópula, yuxtaposición, errata u otra construcción).
- `DUDOSO`: no se puede decidir.
La ausencia de marca no indica origen. No uses la ciudad ni el país para decidir.

# SALIDA
Recibirás hasta 10 tuits, cada uno con su id. Codifica cada uno por separado. Responde SOLO con un arreglo JSON con un objeto por tuit, en el mismo orden y sin texto adicional:
[{"id": "...", "etiqueta": "SF_SIN_MARCA|SF_MARCA_PENINSULAR|SF_MARCA_AMERICANA|NO_SF|DUDOSO", "nota": "vacío o motivo breve"}]
