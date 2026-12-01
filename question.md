# Pregunta de investigación

**¿Entiende un modelo de IA multilingüe igual de bien las reseñas de Amazon en los 6 idiomas del dataset? Es decir, ¿acierta igual las estrellas leyendo solo el texto, o hay idiomas, puntuaciones, longitudes y categorías en las que falla de forma sistemática?**

- Datos: `srvmishra832/multilingual-amazon-reviews-6-languages`, partición `train` completa (1.200.000 reseñas: de, en, es, fr, ja, zh).
- Modelo: `nlptown/bert-base-multilingual-uncased-sentiment`, que predice de 1 a 5 estrellas. Se aplica a **todas** las reseñas, no a una muestra.
- Las estrellas reales que puso el cliente son la referencia para medir el error.

## Por qué esta pregunta y no «¿en qué país se puntúa mejor?»

El dataset está **equilibrado a propósito**: hay exactamente 40.000 reseñas de cada estrella en cada idioma. La media de estrellas es 3,0 en todos los idiomas **por construcción**, no porque los clientes opinen igual. Comparar satisfacción entre idiomas o categorías con estos datos sería medir el diseño del dataset, no a los clientes. En cambio, el texto y las estrellas de cada reseña sí son reales, así que se puede medir si un modelo lee bien ese texto.

## Subpreguntas

1. **Datos:** ¿cómo está construido el dataset (reparto por idioma y estrella, nulos, vacíos, duplicados, longitud del texto) y qué no se puede concluir por ello?
2. **Acierto por idioma:** ¿qué porcentaje de aciertos exactos, aciertos a ±1 estrella y error medio absoluto consigue el modelo en cada idioma? ¿Hay diferencia entre los 4 idiomas con los que se entrenó (de, en, es, fr) y los 2 que no vio (ja, zh)?
3. **Acierto por estrella:** ¿en qué estrellas reales se equivoca más y hacia dónde (matriz de confusión)? ¿Se confunden más las intermedias (2, 3, 4) que los extremos?
4. **Longitud:** ¿cambia el acierto según la longitud de la reseña medida en *tokens* del modelo, no en caracteres, porque un carácter japonés no equivale a uno alemán? ¿Cuántas reseñas se truncan?
5. **Categoría:** ¿hay categorías de producto en las que el modelo falla bastante más que la media de su mismo idioma?
6. **Confianza:** cuando el modelo está muy seguro (probabilidad alta), ¿acierta más? ¿Sirve la confianza para saber cuándo fiarse?
